#!/usr/bin/env python3
"""Voix off naturelle + sous-titres mot par mot pour les vidéos originales (tous les formats).

  python3 tools/voix.py data.json sortie.mp4 [format] [--tempo 1.10] [--work dossier] [--voix-seule]
  format = nuit (défaut) | francais | cesoir | special | joueur, comme build_recap.py.

Installation (une fois par machine, ~1 Go avec les modèles) :
  pip install pocket-tts faster-whisper num2words piper-tts==1.9.0 --extra-index-url https://download.pytorch.org/whl/cpu
  (piper-tts sert seulement au contrôle : il donne les sons du français, via espeak-ng)
  (+ ffmpeg avec libass, Playwright comme render.py)

Voix : Kyutai Pocket TTS (modèle french_24l, voix « estelle »), gratuite, usage commercial OK
(poids CC BY 4.0, voix CC0). Pas de label IA sur TikTok : voix générique, elle n'imite personne.

TEXTE DE LA VOIX dans data.json
  nuit      : "nuit": {"voix": {...}}
  courts    : "shorts": {"<format>": {"voix": {...}}}
  {"intro": "Cooper Flagg. 38 points face au n°2 de la draft… et pourtant !",
   "game0": "…", "star": "…", "fact0": "…", "top": "…", "french": "…", "tonight": "…", "duel0": "…",
   "outro": "Team Flagg ou team Harper ? Dis-le en commentaire !",
   "_prononcer": {"Giannis": "Yannis"}}                       (facultatif : corrections de prononciation)
  Une clé = une scène (type + numéro, comme dans sortie.html.timeline.json) : intro, star (= la 1re scène
  « star »), star3, game0, game1…, fact0, fact1…, top, french, tonight, duel0…, outro.
  Une scène sans texte reste sans voix (musique seule).
  On écrit le texte normal (chiffres, noms anglais tels quels) : l'outil dit 38 « trente-huit »,
  n°2 « numéro deux », 129-122 « cent vingt-neuf à cent vingt-deux », 46% « quarante-six pour cent »,
  1er « premier », 2h00 « deux heures », NBA « N B A ». Les emojis sont ignorés.
  Une phrase courte par idée ; la voix doit tenir dans la scène (environ 2,5 mots par seconde).

CE QUE FAIT L'OUTIL
  1. Chaque scène est dite d'une traite. Contrôle par reconnaissance vocale (faster-whisper), en comparant
     les sons (pas l'orthographe) : si un nombre n'est pas entendu exactement, ou un mot pas compris, la
     scène est régénérée (4 essais, on garde le meilleur). Score par scène dans le rapport ;
     voix_ok = toutes les scènes ≥ 0,9.
  2. Les scènes s'allongent si la voix est plus longue (clé voix_durs passée à build_recap.py).
  3. Sous-titres mot par mot (3 mots max, le mot dit en jaune), à la place de la signature
     (qui ne reste que pendant l'accroche). Pas de sous-titres sur l'accroche (déjà écrite en grand),
     ni sur une scène trop remplie en bas (la voix reste) : voir « sans_sous_titres » dans le rapport.
  4. Image (render.py), musique (audio_recap.py), mixage (la musique baisse quand la voix parle),
     volume TikTok (-14 LUFS).
Rapport JSON sur la dernière ligne. Code de sortie 0 = vidéo faite (vérifier voix_ok), sinon échec.
« douteux » = mots mal compris à la réécoute (par scène) : si un mot important y est, le remplacer par un
mot plus simple (ex. « filent » → « vont ») et relancer une fois.
"""
import argparse, difflib, json, os, re, subprocess, sys, tempfile, unicodedata, wave
import numpy as np
from lettres import latin   # sous-titres : lettres absentes de la police Anton (lettres.py)

TOOLS = os.path.dirname(os.path.abspath(__file__))
SR = 24000
VOWELS = re.compile(r"[aeiouyàâäéèêëîïôöùûüœæ]+", re.I)
EMOJI = re.compile("[\U0001F000-\U0001FAFF←-⇿⌀-⏿─-➿⬀-⯿️‍⃣]+")
SIGLES = {"NBA", "WNBA", "MVP", "USA", "ESPN", "NCAA", "DPOY", "ROY"}
MOTS = {"vs": "contre", "pts": "points", "pt": "point", "rbds": "rebonds", "rbd": "rebond", "pds": "passes",
        "pd": "passe", "min": "minutes", "&": "et"}
SUB_Y, SUB_SIZE, SUB_MAX_CHARS = 1458, 84, 24    # bande de la signature (y 1418-1490), sous la zone de la légende TikTok

def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit(f"échec : {' '.join(map(str, cmd[:4]))}…\n{(r.stderr or r.stdout)[-1500:]}")
    return r

def syll(word):
    return max(1, len(VOWELS.findall(word)))

# ---------- texte -> mots affichés + mots prononcés ----------
def nombre(s):
    from num2words import num2words
    s = s.replace(" ", "").replace(" ", "")
    if re.fullmatch(r"\d+[.,]\d+", s):
        return num2words(float(s.replace(",", ".")), lang="fr")
    return num2words(int(s), lang="fr")

def parle(core, extra):
    if core in extra or core.lower() in extra:
        return extra.get(core, extra.get(core.lower()))
    m = re.fullmatch(r"[nN][°º]\s*(\d+)", core)
    if m:
        return "numéro " + nombre(m[1])
    m = re.fullmatch(r"(\d+)\s*[-–]\s*(\d+)", core)
    if m:
        return f"{nombre(m[1])} à {nombre(m[2])}"
    m = re.fullmatch(r"(\d+)(er|re|ère|e|ème|eme)", core)
    if m:
        from num2words import num2words
        n = int(m[1])
        if n == 1:
            return "premier" if m[2] == "er" else ("première" if m[2] in ("re", "ère") else "premier")
        return num2words(n, lang="fr", to="ordinal")
    m = re.fullmatch(r"(\d{1,2})h(\d{2})?", core)
    if m:
        h = int(m[1]); hs = "une heure" if h == 1 else ("minuit" if h == 0 else nombre(m[1]) + " heures")
        return hs + (" " + nombre(m[2]) if m[2] and int(m[2]) else "")
    m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*%", core)
    if m:
        return nombre(m[1]) + " pour cent"
    if re.fullmatch(r"\d+(?:[.,]\d+)?", core):
        return nombre(core)
    m = re.fullmatch(r"(\d+)([A-Za-zé]+)", core)
    if m:
        return nombre(m[1]) + " " + MOTS.get(m[2].lower(), m[2])
    if core in SIGLES:
        return " ".join(core.replace("-", " "))
    return MOTS.get(core.lower(), core)

def chunks_of(text, extra):
    """« Cooper Flagg. 38 points… » -> [[["Cooper", "Cooper"], ["Flagg.", "Flagg."]], [["38", "trente-huit"], …]]"""
    text = EMOJI.sub(" ", text).replace("%", "% ").replace(" %", "%")
    out, cur = [], []
    for w in text.split():
        m = re.fullmatch(r"([«»\"“”(\[]*)(.*?)([\"“”»)\],.;:!?…]*)", w)
        lead, core, trail = m[1], m[2], m[3]
        if not core:
            last = cur[-1] if cur else (out[-1][-1] if out else None)
            if last and trail:   # ponctuation isolée (« ! », « ? ») : avec le mot d'avant, et fin du groupe
                last[0] += " " + trail; last[1] += " " + trail
                if cur and re.search(r"[,.;:!?…]", trail):
                    out.append(cur); cur = []
            continue
        spoken = parle(core, extra) + re.sub(r"[\"“”»)\]]", "", trail)
        cur.append([lead.replace("(", "") + core + trail, spoken])
        if re.search(r"[,.;:!?…]", trail):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out

def groups_of(chunks, times):
    """Groupes de 3 mots au plus (et pas trop longs), sans jamais couper entre deux chunks."""
    groups, k = [], 0
    for ch in chunks:
        ct = [(d, *times[k + j]) for j, (d, _) in enumerate(ch)]; k += len(ch)
        n = len(ct); ng = -(-n // 3)                  # groupes équilibrés : 10 mots = 3+3+2+2, pas 3+3+3+1
        sizes = [n // ng + (1 if i < n % ng else 0) for i in range(ng)]
        i = 0
        for sz in sizes:
            g = []
            for w in ct[i:i + sz]:
                if g and len(" ".join(x[0] for x in g + [w])) > SUB_MAX_CHARS:
                    groups.append(g); g = []
                g.append(w)
            groups.append(g); i += sz
    return groups

# ---------- voix (Kyutai Pocket TTS) ----------
class Pocket:
    def __init__(self, voice="estelle", lang="french_24l"):
        from pocket_tts import TTSModel
        self.m = TTSModel.load_model(language=lang)
        self.st = self.m.get_state_for_audio_prompt(voice)
        self.sr = self.m.sample_rate

    def say(self, text):
        return self.m.generate_audio(self.st, text).numpy().astype(np.float32)

def trim(x, sr, pre=0.03, post=0.08):
    a = np.abs(x); idx = np.where(a > 0.03 * (a.max() or 1))[0]
    if not len(idx):
        return x
    return x[max(0, idx[0] - int(pre * sr)): min(len(x), idx[-1] + int(post * sr))]

def atempo(x, sr, tempo):
    if abs(tempo - 1.0) < 1e-3:
        return x
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0",
                        "-af", f"atempo={tempo}", "-f", "f32le", "pipe:1"],
                       input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).copy()

# ---------- contrôle par reconnaissance vocale ----------
_ASR = None
def asr_words(x, sr, prompt=None):
    global _ASR
    from scipy.signal import resample_poly
    if _ASR is None:
        from faster_whisper import WhisperModel
        _ASR = WhisperModel("small", device="cpu", compute_type="int8")
    y = resample_poly(x, 16000, sr).astype(np.float32)
    segs, _ = _ASR.transcribe(y, language="fr", word_timestamps=True, initial_prompt=prompt)
    out = []
    for s in segs:
        for w in s.words:
            t = w.word.strip()
            if not t:
                continue
            if out and (t[0] in "'’-" or out[-1][0][-1] in "'’"):   # « C » + « 'est », « Abonne » + « -toi » : un seul mot
                p = out[-1]; out[-1] = (p[0] + t, p[1], w.end)
            elif out and re.fullmatch(r"\d{1,3}", out[-1][0]) and re.fullmatch(r"\d{3}[.,;:!?…]*", t):
                # 11/12/2026 : la réécoute écrit « 2 880 » en 2 mots (« deux » + « huit cent quatre-vingts » : le
                # « mille » manquait, nombre refusé 4 fois) -> un seul nombre, 2880
                p = out[-1]; out[-1] = (p[0] + t, p[1], w.end)
            else:
                out.append((t, w.start, w.end))
    return out

STOP = {"en", "et", "mais", "c'est", "juste", "les", "le", "la", "dis-le", "qui", "un", "une", "il", "ils", "elle", "team"}
def names_prompt(toks):
    """Aide Whisper à écrire les noms propres. Les noms ne doivent PAS finir le prompt :
    si l'audio commence par les derniers mots du prompt, Whisper les saute."""
    seen = []
    for d, _ in toks:
        w = d.strip(".,:;!?…«»\"")
        if re.search(r"[A-Z]", w) and w.lower() not in STOP and not re.search(r"\d", w) and w not in seen:
            seen.append(w)
    return f"Noms cités : {', '.join(seen)}. Vidéo NBA commentée en français." if seen else None

def norm(s):
    """Mots en clair, nombres en mots, comme on les dit (« 2h » entendu = « deux heures » prévu)."""
    from num2words import num2words
    out = []
    # nombre à virgule : la réécoute écrit « 52 ,6 » pour « cinquante-deux virgule six » (10/12/2026) -> « 52,6 »
    # (une liste « 40, 38 » garde son espace après la virgule : pas touchée)
    s = re.sub(r"(\d) ?,(\d)", r"\1,\2", s)
    s = re.sub(r"(^|\s),(\d)", r"\1virgule \2", s)   # mot entendu seul « ,6 » (réécoute mot par mot)
    s = re.sub(r"(?<!\d)(\d{1,3})[   ](\d{3})(?!\d)", r"\1\2", s)   # « 2 880 » (espace des milliers) = 2880
    for w in s.replace("%", " pour cent ").split():
        core = w.strip(".,;:!?…«»\"'()[]")
        if re.search(r"\d", core):
            try:
                w = parle(core, {})
            except Exception:
                pass
        out.append(w)
    return re.sub(r"\d+", lambda m: num2words(int(m.group()), lang="fr"), " ".join(out))

_PH = None
PROCHES = {"w": "u", "j": "i", "ɥ": "y", "ə": "ø", "œ": "ø", "ɜ": "ø", "ɛ": "e", "ɔ": "o", "ɑ": "a", "ɐ": "a",
           "ɡ": "g", "r": "ʁ"}
NASALES = {"œ\u0303": "ɛ\u0303"}
def sons(s):
    """Suite de sons (phonèmes français d'espeak-ng, fourni par piper-tts) : on compare ce qui est
    DIT, pas l'orthographe (« quart-temps » entendu « carton », « bat » entendu « bah » = OK).
    Sans piper-tts : les lettres."""
    global _PH
    if _PH is None:
        try:
            import warnings
            warnings.filterwarnings("ignore")
            from piper_tts.phonemize_espeak import EspeakPhonemizer
            _PH = EspeakPhonemizer()
        except Exception:
            _PH = False
    t = re.sub(r"[.,;:!?…«»\"“”()\[\]]", " ", norm(s))   # la ponctuation n'est pas un son
    if _PH:
        try:
            seq = []
            for w in t.split():     # mot par mot, des deux côtés : pas de liaison (« deux‿heures ») d'un seul côté
                if w.lower() == "y":
                    w = "i"         # seul, « y » serait lu « i grec »
                for sent in _PH.phonemize("fr", w):
                    for c in sent:
                        if c in "ˈˌː- '":
                            continue
                        if c == "\u0303" and seq:
                            seq[-1] += c; continue
                        seq.append(c)
            # sons proches confondus (voyelles ouvertes/fermées, semi-voyelles) : seules les vraies différences comptent
            return [NASALES.get(c, c) if c.endswith("\u0303") else PROCHES.get(c, c) for c in seq]
        except Exception:
            pass
    t = unicodedata.normalize("NFD", t.lower())
    return [c for c in t if "a" <= c <= "z"]

def align(toks, ws, total):
    """Calage des mots prévus sur les mots entendus -> ([(t0, t1)], score, [mots douteux]).
    Comparaison sur les sons. Seuils : nombre 100 % (« trente-huit » entendu « rentre huit » = refusé) ;
    nom propre 60 % ; autre mot 80 % (« prennent » entendu « craignent » = refusé)."""
    heard, ct, half = [], [], []
    for w, t0, t1 in ws:
        n = sons(w)
        for k in range(len(n)):
            heard.append(n[k]); d = (t1 - t0) / len(n)
            ct.append(t0 + d * (k + 0.5)); half.append(d / 2)

    def hits(seqs):
        ours, own, size = [], [], []
        for i, n in enumerate(seqs):
            ours += n; own += [i] * len(n); size.append(len(n))
        sm = difflib.SequenceMatcher(None, ours, heard, autojunk=False)
        hit = [[] for _ in seqs]
        for a, b, size_ in sm.get_matching_blocks():
            if size_ < 2 and not (size_ == 1 and size[own[a]] == 1):
                continue   # un son isolé qui « colle » par hasard ne compte pas (sauf mot d'un seul son : « un »)
            for k in range(size_):
                hit[own[a + k]].append(b + k)
        return hit, [len(h) / max(1, n) for h, n in zip(hit, size)]

    spoken = [sons(s) for _, s in toks]
    hit, cover = hits(spoken)
    # 11/12/2026 : nom propre avec "_prononcer" (« Duncan » dit « Deunkeune ») ou sigle (« NBA ») : la réécoute
    # l'écrit sous son vrai nom (noms du prompt) -> on le compare aussi au vrai nom et on garde le meilleur
    alt = [i for i, (d, _) in enumerate(toks) if re.search(r"[A-Z]", d) and not re.search(r"\d", d) and sons(d) != spoken[i]]
    if alt:
        hit2, cover2 = hits([sons(toks[i][0]) if i in alt else spoken[i] for i in range(len(toks))])
        for i in alt:
            if cover2[i] > cover[i]:
                cover[i] = cover2[i]
                hit[i] = hit[i] or hit2[i]
    need = lambda d: 1.0 if re.search(r"\d", d) else (0.6 if re.search(r"[A-Z]", d) else 0.8)
    bad = [d for (d, _), c in zip(toks, cover) if c < need(d)]
    score = 1 - len(bad) / max(1, len(toks))
    if any(re.search(r"\d", d) for d in bad):
        score = min(score, 0.5)
    T = [(ct[h[0]] - half[h[0]], ct[h[-1]] + half[h[-1]]) if h else None for h in hit]
    i = 0
    while i < len(T):   # mots non retrouvés : on partage le trou entre voisins, au prorata des syllabes
        if T[i] is not None:
            i += 1; continue
        j = i
        while j < len(T) and T[j] is None:
            j += 1
        lo = T[i - 1][1] if i > 0 else 0.0
        hi = T[j][0] if j < len(T) else total
        hi = max(hi, lo + 0.12 * (j - i))
        wts = [sum(syll(w) for w in toks[k][1].split()) for k in range(i, j)]
        tot, acc = sum(wts), 0
        for k, wgt in zip(range(i, j), wts):
            a = lo + (hi - lo) * acc / tot; acc += wgt
            T[k] = (a, lo + (hi - lo) * acc / tot)
        i = j
    out, prev = [], 0.0
    for a, b in T:
        a = max(a, prev); b = max(b, a + 0.06); out.append((a, b)); prev = b
    return out, score, bad

def section(chunks, eng, tempo, name, tries=4, ok=0.95):
    toks = [tw for ch in chunks for tw in ch]
    text = " ".join(s for _, s in toks)
    prompt = names_prompt(toks)
    best = None
    for k in range(tries):
        x = trim(eng.say(text), eng.sr)
        ws = asr_words(x, eng.sr, prompt)       # contrôle à vitesse d'origine (plus fiable), accélération ensuite
        times, score, bad = align(toks, ws, len(x) / eng.sr)
        print(f"  {name} essai {k + 1} : {score:.0%} douteux={bad} | {' '.join(w for w, _, _ in ws)}",
              file=sys.stderr, flush=True)
        if best is None or score > best[0]:
            best = (score, x, times, bad)
        if score >= ok:
            break
    score, x, times, bad = best
    x = atempo(x, eng.sr, tempo)
    return x, groups_of(chunks, [(a / tempo, b / tempo) for a, b in times]), score, bad

# ---------- place des sous-titres ----------
def content_bottom(D, typ, idx):
    """Bas du contenu de la scène (px, zoom de fin de scène compris), d'après les positions de recap.js."""
    z = lambda y: 820 + (y - 820) * 1.052 + 6
    if typ == "game":
        return z(1360 if D["games"][idx].get("note") else 1225)
    if typ == "star":
        return z(1150)
    if typ == "fact":
        return z(1205)
    if typ == "duel":
        f = D["duels"][idx]; n = len(f.get("rows", []))
        return z(860 + 150 * n if f.get("question") else 814 + 150 * (n - 1))
    if typ == "top":
        n = len(D.get("top") or []); y0, step = (485, 205) if n >= 4 else (520, 250)
        b = y0 + (n - 1) * step + 200
        if D.get("top_note"):
            b = (y0 + (n - 1) * step + 212 + 84) if n >= 4 else (520 + n * 250 + 145)
        return z(b)
    if typ == "french":
        n = len(D.get("french") or [])
        b = 470 + 190 * n
        if D.get("french_note"):
            b = 645 + 190 * n
        if D.get("french_note2"):
            b = 785 + 190 * n
        return z(b)
    if typ == "tonight":
        T = D.get("tonight") or {}; n = len(T.get("games") or []); notes = len(T.get("notes") or [])
        return z(530 + 230 * n if not notes else 725 + 230 * n + 140 * (notes - 1))
    if typ == "outro":
        return z(1090)
    return 9999   # intro : pas de sous-titres

def ass_time(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); sec = s % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

def ass_file(groups_abs, path):
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Anton,{SUB_SIZE},&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,7,3,5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    for gi, g in enumerate(groups_abs):
        end_g = g[-1][2] + 0.18
        if gi + 1 < len(groups_abs):
            end_g = min(end_g, groups_abs[gi + 1][0][1])
        for wi, (disp, a, b) in enumerate(g):
            e = g[wi + 1][1] if wi + 1 < len(g) else end_g
            words = []
            for wj, (d2, _, _) in enumerate(g):
                d2 = latin(d2).upper().replace("{", "(").replace("}", ")")   # č, š… : sans accent à l'écran (lettres.py)
                words.append(r"{\c&H0AD6FF&\fscx112\fscy112}" + d2 + r"{\c&HFFFFFF&\fscx100\fscy100}" if wj == wi else d2)
            lines.append(f"Dialogue: 0,{ass_time(a)},{ass_time(e)},Sub,,0,0,0,,"
                         + r"{\an5\pos(540," + str(SUB_Y) + r")}" + " ".join(words))
    open(path, "w", encoding="utf-8").write(head + "\n".join(lines) + "\n")

# ---------- assemblage ----------
def key_of(e):
    return e[3] if e[4] is None or e[4] < 0 else f"{e[3]}{e[4]}"

def build(dj, page, fmt):
    run(["python3", f"{TOOLS}/build_recap.py", dj, page, fmt])
    tl = json.load(open(page + ".timeline.json"))
    return tl["timeline"] if isinstance(tl, dict) else tl

def page_data(page):
    h = open(page, encoding="utf-8").read()
    i = h.index("window.DATA = ") + len("window.DATA = ")
    return json.loads(h[i:h.index(";</script>", i)])

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data"); ap.add_argument("out"); ap.add_argument("format", nargs="?", default="nuit")
    ap.add_argument("--voice", default="estelle")
    ap.add_argument("--tempo", type=float, default=1.10, help="accélération de la voix (1.0 = vitesse d'origine)")
    ap.add_argument("--work", default=None)
    ap.add_argument("--voix-seule", action="store_true", help="test : écrit juste la voix (wav), sans vidéo")
    a = ap.parse_args()
    fmt = a.format
    data = json.load(open(a.data, encoding="utf-8"))
    conf = (data.get("nuit") or {}) if fmt == "nuit" else ((data.get("shorts") or {}).get(fmt) or {})
    V = conf.get("voix") or (data.get("voix") if fmt == "nuit" else None)
    if not V:
        sys.exit(f"pas de texte de voix pour le format {fmt} (clé voix, voir l'aide en haut de voix.py)")
    work = a.work or tempfile.mkdtemp(prefix="voix_")
    os.makedirs(work, exist_ok=True)
    data.pop("voix_durs", None)
    dj0 = os.path.join(work, "data0.json")
    json.dump(data, open(dj0, "w", encoding="utf-8"), ensure_ascii=False)
    tl0 = build(dj0, os.path.join(work, "page0.html"), fmt)
    keys = [key_of(e) for e in tl0]
    # textes -> scènes
    V = dict(V); extra = V.pop("_prononcer", None) or {}
    if "scenes" in V:     # ancien format (special) : liste dans l'ordre des scènes du milieu
        for k, c in zip(keys[1:-1], V.pop("scenes")):
            V[k] = c
    if "star" in V and "star" not in keys:
        first = next((k for k in keys if k.startswith("star")), None)
        if first:
            V[first] = V.pop("star")
    unknown = [k for k in V if k not in keys]
    if unknown:
        print(f"⚠️  clés de voix sans scène (ignorées) : {unknown} ; scènes : {keys}", file=sys.stderr)
    todo = [(k, V[k] if isinstance(V[k], list) else chunks_of(V[k], extra)) for k in keys if V.get(k)]
    # 1. voix de chaque scène
    eng = Pocket(a.voice)
    global SR
    SR = eng.sr
    audio, scores, doubt = {}, {}, {}
    for k, chunks in todo:
        x, g, scores[k], bad = section(chunks, eng, a.tempo, k)
        audio[k] = (x, g)
        if bad:
            doubt[k] = bad
    if a.voix_seule:
        gap = np.zeros(int(0.5 * SR), np.float32)
        y = np.concatenate([p for k, _ in todo for p in (audio[k][0], gap)])
        y = (y / (np.abs(y).max() or 1) * 0.89 * 32767).astype(np.int16)
        with wave.open(a.out, "w") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.tobytes())
        print(json.dumps({"out": a.out, "durées": {k: round(len(audio[k][0]) / SR, 2) for k, _ in todo},
                          "asr": {k: round(s, 2) for k, s in scores.items()}, "douteux": doubt}, ensure_ascii=False))
        return
    # 2. scènes allongées pour que la voix tienne
    LEAD, TAIL = {"intro": 0.06, "outro": 0.2}, {"intro": 0.35, "outro": 0.5}
    data["voix_durs"] = {k: round(LEAD.get(k, 0.3) + len(audio[k][0]) / SR + TAIL.get(k, 0.45), 2) for k in audio}
    data["voix_on"] = True     # recap.js : la signature ne reste que pendant l'accroche
    dj = os.path.join(work, "data.json")
    json.dump(data, open(dj, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    page = os.path.join(work, "page.html")
    try:
        tl = build(dj, page, fmt)
    except SystemExit as e:
        sys.exit(f"{e}\n→ voix trop longue pour ce format ? raccourcis le texte")
    D = page_data(page)
    total = tl[-1][2]
    # 3. piste voix + sous-titres
    track = np.zeros(int((total + 0.5) * SR), np.float32)
    groups_abs, no_subs = [], []
    for e in tl:
        k = key_of(e)
        if k not in audio:
            continue
        x, groups = audio[k]; s0 = e[1] + LEAD.get(k, 0.3); i0 = int(s0 * SR)
        track[i0:i0 + len(x)] += x[: max(0, len(track) - i0)]
        if e[3] == "intro":
            continue   # l'accroche est déjà écrite en grand
        if content_bottom(D, e[3], e[4]) > SUB_Y - 23:
            no_subs.append(k); continue   # scène trop remplie en bas : la voix sans sous-titres
        for g in groups:
            groups_abs.append([(d, s0 + t0, s0 + t1) for d, t0, t1 in g])
    track = (track / (np.abs(track).max() or 1) * 0.89 * 32767).astype(np.int16)
    vw = os.path.join(work, "voix.wav")
    with wave.open(vw, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(track.tobytes())
    ass = os.path.join(work, "subs.ass")
    ass_file(groups_abs, ass)
    # 4. image, musique, mixage, sous-titres
    run(["python3", f"{TOOLS}/render.py", "full", page, os.path.join(work, "render"), "2"])
    mus = os.path.join(work, "music.wav")
    run(["python3", f"{TOOLS}/audio_recap.py", page + ".timeline.json", mus])
    mix = os.path.join(work, "mix.wav")
    run(["ffmpeg", "-y", "-v", "error", "-i", mus, "-i", vw, "-filter_complex",
         "[1:a]aresample=44100,pan=stereo|c0=c0|c1=c0,volume=1.6,asplit=2[v1][v2];"
         "[0:a][v1]sidechaincompress=threshold=0.02:ratio=9:attack=15:release=350:makeup=1[duck];"
         "[duck][v2]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000",
         "-t", f"{total:.3f}", mix])
    tmp = re.sub(r"\.mp4$", "", a.out) + ".tmp.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(work, "render", "video_muette.mp4"), "-i", mix,
         "-vf", f"subtitles={ass}:fontsdir={TOOLS}/fonts", "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp])
    os.replace(tmp, a.out)
    print(json.dumps({"out": a.out, "format": fmt, "total_s": round(total, 2),
                      "asr": {k: round(s, 2) for k, s in scores.items()},
                      "voix_ok": all(s >= 0.9 for s in scores.values()), "douteux": doubt,
                      "sans_voix": [k for k in keys if k not in audio], "sans_sous_titres": no_subs,
                      "work": work}, ensure_ascii=False))

if __name__ == "__main__":
    main()
