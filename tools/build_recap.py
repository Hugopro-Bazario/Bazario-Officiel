#!/usr/bin/env python3
"""Assemble la page d'une vidéo NBA originale (animation canvas, voir recap.js).
Usage : python3 build_recap.py data.json sortie.html [format]
  format = nuit (défaut : « La nuit NBA en 1 minute », plus de 60 s)
         | joueur (le joueur de la nuit, ~21 s) | francais (les Français cette nuit, ~12-14 s) | cesoir (les matchs de ce soir, ~12-14 s)
         | special (sujets NBA en plus : record, histoire, classement, débat ; scènes au choix, 12-45 s) :
           "shorts": {"special": {"long", "title1", "title2", "header", "hook", "outro", "date_label",
             "scenes": [{"type": "fact", "label", "big", "small", "small2", "count"},
                        {"type": "top", "title": "🏆 …", "unit": "pts", "list": [{"name", "abbr", "pts"}], "note"},
                        {"type": "duel", "label": "🔥 LE DUEL", "a": {"name", "abbr"}, "b": {...},
                         "rows": [["POINTS", "40", "33"], ...] (3 ou 4 lignes), "low": [false, ...], "question": "…"}]}}
           "long": true (depuis le 10/12/2026) = niche PAYABLE par TikTok : plus de 60 s obligatoire (vise 65 à 90 s,
           100 s au plus), avec beaucoup de scènes courtes (du nouveau toutes les 3 à 5 s ; alerte si une scène
           dépasse 8 s). Voir ORIGINAUX.md « Vidéos payables (plus d'1 min) ».
Écrit aussi sortie.timeline.json (scènes, pour la musique).
Signature « @cosmozoom.tv » sur toutes les images (clé "signature" pour la changer).
Voix off : tools/voix.py ajoute "voix_durs" (durée mini de chaque scène) et "voix_on" (la signature ne reste
que pendant l'accroche : les sous-titres prennent sa place).
Réglages facultatifs par format : "shorts": {"cesoir": {"hook": {...}, "title1": "...", "title2": "...", "header": "...", "outro": "...", "date_label": "..."}}

Accroche v3 (09/12/2026) : "hook": {"title", "big", "small", "twist"} — tout est lisible dès la 1re image.
  title = le nom du joueur ou la phrase choc (1 à 4 mots, le plus gros texte, en majuscules automatiquement ;
  "\\n" pour choisir la coupure) ; big = le chiffre fou ; small = le contexte ; twist (facultatif) = la relance vers 1,3 s.
  title1 / title2 ne s'affichent plus que si title manque. La rubrique va dans "header" (en petit, en haut).

data.json :
{
 "date_label": "Nuit du 7 au 8 déc.",
 "hook": {"title": "Scottie Barnes", "big": "54 PTS", "small": "46 % des points des Raptors 🤯", "twist": "à lui tout seul 😳"},
 "games": [{"away": {"abbr": "CHA", "score": 111}, "home": {"abbr": "TOR", "score": 117},
            "star": {"name": "Scottie Barnes", "line": "54 pts · 7 rbds · 7 pds", "extra": "23 tirs réussis sur 38"},
            "tag": "NBA Cup", "note": "Victoire d'1 point 😱"}],
 "top": [{"name": "Scottie Barnes", "abbr": "TOR", "pts": 54}],
 "french": [{"name": "Moussa Diabaté", "abbr": "CHA", "line": "19 pts · 11 rbds"}],
 "tonight": {"title": "Demi-finales NBA Cup", "games": [{"time": "1h00", "away": "BOS", "home": "ATL", "fav": "Favori : Celtics 66 %"}]},
 "outro": "La nuit NBA chaque matin à 8h30"
}
Les clés tag, note, extra, french, tonight, fav sont facultatives. Les noms et couleurs des équipes viennent de TEAMS.
"""
import base64, json, pathlib, sys

TEAMS = {  # abréviation : (surnom, couleur bien visible sur fond sombre)
    "ATL": ("Hawks", "#E03A3E"), "BOS": ("Celtics", "#007A33"), "BKN": ("Nets", "#BFBFBF"), "CHA": ("Hornets", "#00788C"),
    "CHI": ("Bulls", "#CE1141"), "CLE": ("Cavaliers", "#860038"), "DAL": ("Mavericks", "#00538C"), "DEN": ("Nuggets", "#FEC524"),
    "DET": ("Pistons", "#C8102E"), "GSW": ("Warriors", "#FFC72C"), "HOU": ("Rockets", "#CE1141"), "IND": ("Pacers", "#FDBB30"),
    "LAC": ("Clippers", "#C8102E"), "LAL": ("Lakers", "#FDB927"), "MEM": ("Grizzlies", "#5D76A9"), "MIA": ("Heat", "#98002E"),
    "MIL": ("Bucks", "#00471B"), "MIN": ("Timberwolves", "#78BE20"), "NOP": ("Pelicans", "#C8102E"), "NYK": ("Knicks", "#F58426"),
    "OKC": ("Thunder", "#007AC1"), "ORL": ("Magic", "#0077C0"), "PHI": ("76ers", "#006BB6"), "PHX": ("Suns", "#E56020"),
    "POR": ("Trail Blazers", "#E03A3E"), "SAC": ("Kings", "#5A2D81"), "SAS": ("Spurs", "#C4CED4"), "TOR": ("Raptors", "#CE1141"),
    "UTA": ("Jazz", "#F9A01B"), "WAS": ("Wizards", "#E31837"),
}
FIXED = {"intro": 4.0, "star": 5.0, "top": 8.0, "french": 7.0, "tonight": 8.0, "outro": 3.0}   # fin courte : on garde les gens jusqu'au bout
TARGET, MIN_TOTAL, MAX_GAMES = 66.0, 65.0, 8   # 10/12/2026 : au moins 1 min 05 (règle « vidéos payables » ; avant : 62 s)

tools = pathlib.Path(__file__).resolve().parent
data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
out = pathlib.Path(sys.argv[2])
FMT = sys.argv[3] if len(sys.argv) > 3 else "nuit"
assert FMT in ("nuit", "joueur", "francais", "cesoir", "special"), "format inconnu"
# niche longue, payable par TikTok (plus d'1 min) : "shorts": {"special": {"long": true, ...}} (10/12/2026)
LONG = FMT == "special" and bool(((data.get("shorts") or {}).get("special") or {}).get("long"))
# Prévu sans la voix : 50 à 95 s. Ensuite, si la vidéo (avec ou sans voix) fait moins de 65,5 s, toutes les scènes
# du milieu s'allongent un peu (x1,35 au plus) ; au-delà, refus → ajouter des scènes. Fin : 1 min 05 visé, plus de 61 s
# obligatoire, 100 s au plus.
LONG_MIN, LONG_MAX, LONG_TARGET, LONG_STRETCH = 50.0, 95.0, 65.5, 1.35
data.setdefault("signature", "@cosmozoom.tv")
if FMT == "nuit":
    # réglages propres à la vidéo de 8h30 (ex. "tonight" = la finale de vendredi quand il n'y a pas de match ce soir,
    # "durations" = durées des scènes) : les formats courts gardent les clés normales.
    data.update(data.get("nuit") or {})
    # accroche v3 : la rubrique (« LA NUIT NBA EN 1 MINUTE ⏱️ ») passe en petit dans l'en-tête ; le grand titre = hook.title
    data.setdefault("header", f"🏀 {data.get('title1') or 'LA NUIT NBA'} {data.get('title2') or 'EN 1 MINUTE ⏱️'}")
else:
    # réglages propres à un format court (clé "shorts") : remplacent les clés normales pour ce format seulement
    # (ex. "shorts": {"cesoir": {"tonight": <le prochain grand match>}} un soir sans match ; "french_note2" ; "top_note" ;
    #  "shorts": {"francais": {"french": [...]}} = les Français des derniers jours, une nuit sans match, 10/12/2026)
    _sh = (data.get("shorts") or {}).get(FMT) or {}
    for _k in ("tonight", "french", "french_note", "french_note2", "top_note"):
        if _k in _sh:
            data[_k] = _sh[_k]

data.setdefault("games", [])
for g in data["games"]:
    for side in ("away", "home"):
        t = g[side]
        t.setdefault("name", TEAMS[t["abbr"]][0])
        t.setdefault("color", TEAMS[t["abbr"]][1])
for p in data.get("top", []):
    p.setdefault("team", TEAMS[p["abbr"]][0])
    p.setdefault("color", TEAMS[p["abbr"]][1])
for p in data.get("french", []):
    p.setdefault("team", TEAMS[p["abbr"]][0])
tn = data.get("tonight") or {}
for g in tn.get("games", []):
    for side in ("away", "home"):
        if g[side] in TEAMS:
            g[side] = TEAMS[g[side]][0]
data["games"] = data["games"][:MAX_GAMES]

timeline, t = [], 0.0
def add(name, d, typ, idx=-1):
    global t
    timeline.append([name, round(t, 3), round(t + d, 3), typ, idx])
    t += d

if FMT == "nuit":
    # Durées des scènes : plus d'une minute au total, toujours.
    # le joueur de la nuit en grand juste après l'accroche (si son match est dans la liste)
    FIX = dict(FIXED, fact=4.0, game=0.0)
    FIX.update(data.get("durations") or {})          # facultatif (clé "nuit") : {"game": 7, "top": 6, "fact": 4, ...}
    top1 = (data.get("top") or [{}])[0].get("name")
    star_i = next((i for i, g in enumerate(data["games"]) if g.get("star", {}).get("name") == top1), None)
    data["star_gi"] = star_i if star_i is not None else -1
    n = len(data["games"])
    # petite nuit (3 matchs ou moins) : chaque star a aussi sa scène en grand, juste après son match (rythme)
    extra = [i for i, g in enumerate(data["games"]) if n <= 3 and i != star_i and g.get("star")]
    # "facts" (facultatif) : [{"label": "🤯 LE CHIFFRE FOU", "big": "20 > 19", "small": "...", "small2": "...",
    #   "after": "star" | n° du match (0, 1...) | "top" | "french"}] ; sans "after" : avant le top
    facts = data.get("facts") or []
    parts = ["intro"] + (["star"] if star_i is not None else []) + (["top"] if data.get("top") else []) \
        + (["french"] if data.get("french") else []) + (["tonight"] if tn.get("games") else []) + ["outro"]
    dur = {k: FIX[k] for k in parts}
    fixed = sum(dur.values()) + FIX["star"] * len(extra) + FIX["fact"] * len(facts)
    g_dur = FIX["game"] or max(5.5, min(10.0, round(((TARGET - fixed) / max(n, 1)) * 2) / 2))
    total = fixed + n * g_dur
    for k in ("top", "french", "tonight", "outro", "intro"):
        if total >= MIN_TOTAL:
            break
        if k in dur:
            add_s = min(3.0, MIN_TOTAL - total + 0.5)
            dur[k] += add_s
            total += add_s
    done = set()
    def add_facts(where):
        for fi, f in enumerate(facts):
            if fi not in done and (where is None or f.get("after", "fin") == where):
                done.add(fi)
                add(f"s{len(timeline):02d}_fact", FIX["fact"], "fact", fi)
    add("s00_intro", dur["intro"], "intro")
    if star_i is not None:
        add("s01_star", dur["star"], "star", star_i)
        add_facts("star")
    for i in range(n):
        add(f"s{len(timeline):02d}_match", g_dur, "game", i)
        add_facts(i)
        if i in extra:
            add(f"s{len(timeline):02d}_star", FIX["star"], "star", i)
    add_facts("fin")
    for k in ("top", "french", "tonight"):
        if k in dur:
            add(f"s{len(timeline):02d}_{k}", dur[k], k)
            add_facts(k)
    add_facts(None)   # un fait mal placé passe quand même, avant la fin
    add(f"s{len(timeline):02d}_outro", dur["outro"], "outro")
    assert timeline[-1][2] > 60.0, "la vidéo doit durer plus d'une minute"
else:
    import re
    SHORT = {
        "joueur": {"title1": "LE JOUEUR", "title2": "DE LA NUIT 🔥", "header": "🔥 LE JOUEUR DE LA NUIT"},
        "francais": {"title1": "LES FRANÇAIS", "title2": "CETTE NUIT 🇫🇷", "header": "🇫🇷 LES FRANÇAIS EN NBA"},
        "cesoir": {"title1": "CE SOIR", "title2": "EN NBA ⏰", "header": "⏰ CE SOIR EN NBA", "date_label": "Ce soir"},
        "special": {"title1": "LE DÉBAT", "title2": "DU JOUR 🔥", "header": "🔥 NBA EN FRANÇAIS"},
    }
    conf = dict(SHORT[FMT])
    conf.update((data.get("shorts") or {}).get(FMT) or {})
    for k in ("title1", "title2", "header", "date_label"):
        if k in conf:
            data[k] = conf[k]
    data["outro"] = conf.get("outro", "La team NBA FR, tous les jours 🇫🇷🏀")
    pts = lambda line: int((re.search(r"(\d+)\s*pts", line) or re.search(r"(\d+)", line) or [0, 0])[1])
    if FMT == "joueur":
        star = (data.get("top") or [{}])[0].get("name")
        g = next((g for g in data["games"] if g["star"]["name"] == star), data["games"][0])
        data["games"] = [g]
        s = g["star"]
        hk = conf.get("hook")
        if not hk:   # l'accroche de 8h30 seulement si elle parle de ce joueur, sinon une accroche sur lui
            nh = data.get("hook") or {}
            same = bool(nh.get("title")) and s["name"].split()[-1].lower() in nh["title"].lower()
            hk = nh if same else {"title": s["name"], "big": f"{pts(s['line'])} PTS", "count": False,
                                  "small": s.get("extra") or "Le joueur de la nuit 🔥"}
        data["hook"] = dict(hk)
        data["hook"].setdefault("title", s["name"])
        if conf.get("emotion"):
            data["emotion"] = conf["emotion"]
        add("s00_intro", 3.0, "intro")
        add("s01_match", 5.0, "game", 0)
        add("s02_star", 5.0, "star", 0)          # le joueur en grand : ses chiffres un par un
        if data.get("top"):
            add("s03_top", 6.0, "top")
    elif FMT == "francais":
        fr = sorted(data.get("french") or [], key=lambda p: -pts(p["line"]))
        assert fr, "aucun joueur français cette nuit"
        data["french"] = fr[:5]
        best = fr[0]
        data["hook"] = dict(conf.get("hook") or {"big": f"{pts(best['line'])} PTS", "count": False,
                                                 "small": "Le meilleur Français de la nuit 🇫🇷"})
        data["hook"].setdefault("title", best["name"])
        data["games"] = []
        add("s00_intro", 3.0, "intro")
        add("s01_french", max(7.0, min(8.0, 5.0 + 0.6 * len(data["french"]))), "french")
    elif FMT == "special":
        scenes = conf.get("scenes") or []
        assert scenes, "special : il faut au moins une scène (fact, top ou duel)"
        data["hook"] = conf.get("hook") or data.get("hook")
        assert data.get("hook"), "special : il faut une accroche (hook)"
        data["games"], data["facts"], data["duels"] = [], [], []
        add("s00_intro", 3.0, "intro")
        for sc in scenes:
            typ = sc.get("type")
            if typ == "fact":
                data["facts"].append(sc)
                add(f"s{len(timeline):02d}_fact", float(sc.get("dur", 5.0 if LONG else 4.0)), "fact", len(data["facts"]) - 1)
            elif typ == "top":
                for p in sc["list"]:
                    p.setdefault("team", TEAMS[p["abbr"]][0]); p.setdefault("color", TEAMS[p["abbr"]][1])
                data["top"], data["top_title"], data["top_unit"] = sc["list"][:4], sc.get("title"), sc.get("unit", "pts")
                if sc.get("note"):
                    data["top_note"] = sc["note"]
                add(f"s{len(timeline):02d}_top", float(sc.get("dur", 6.5)), "top")
            elif typ == "duel":
                for side in ("a", "b"):
                    pl = sc[side]
                    if pl.get("abbr") in TEAMS:
                        pl.setdefault("team", TEAMS[pl["abbr"]][0]); pl.setdefault("color", TEAMS[pl["abbr"]][1])
                assert 1 <= len(sc.get("rows", [])) <= 4, "duel : 1 à 4 lignes de stats"
                data["duels"].append(sc)
                add(f"s{len(timeline):02d}_duel{len(sc['rows'])}", float(sc.get("dur", 4.2 + 0.5 * len(sc["rows"]))), "duel", len(data["duels"]) - 1)
            else:
                raise SystemExit(f"special : type de scène inconnu {typ!r} (fact, top, duel)")
    else:  # cesoir
        assert tn.get("games"), "aucun match ce soir"
        n = len(tn["games"])
        first = tn["games"][0]
        data["hook"] = dict(conf.get("hook") or {"big": f"{n} MATCH{'S' if n > 1 else ''}", "small": tn.get("title") or "Ce soir, heure de Paris ⏰"})
        data["hook"].setdefault("title", f"{first['away']} 🆚 {first['home']}")
        data["games"] = []
        add("s00_intro", 3.0, "intro")
        add("s01_tonight", min(9.0, 6.0 + 0.7 * n), "tonight")
    add(f"s{len(timeline):02d}_outro", 2.5, "outro")
    if LONG:
        assert LONG_MIN <= timeline[-1][2] <= LONG_MAX, \
            f"format long (payable) : {timeline[-1][2]:.1f} s prévues sans la voix, il faut entre {LONG_MIN:.0f} et " \
            f"{LONG_MAX:.0f} s (vise 65 à 90 s avec la voix) → ajoute ou enlève des scènes courtes (fact 5 s, duel ~6 s)"
    else:
        assert 12.0 <= timeline[-1][2] <= 45.0, "format court : entre 12 et 45 s"
# Voix off (tools/voix.py) : chaque scène dure au moins le temps de sa voix.
# "voix_durs": {"intro": 3.9, "game0": 6.2, "top": 7.0, ...} (clé = type + numéro de la scène, sans numéro si -1)
_vd = data.get("voix_durs") or {}
if _vd:
    _tt = 0.0
    for _e in timeline:
        _k = _e[3] if _e[4] is None or _e[4] < 0 else f"{_e[3]}{_e[4]}"
        _d = max(_e[2] - _e[1], float(_vd.get(_k, 0)))
        _e[1], _e[2] = round(_tt, 3), round(_tt + _d, 3)
        _tt += _d
if LONG and timeline[-1][2] < LONG_TARGET:
    # format long trop court (souvent : sans voix) → les scènes du milieu s'allongent toutes un peu, jamais une seule
    _body = sum(e[2] - e[1] for e in timeline if e[3] not in ("intro", "outro"))
    _k = (_body + LONG_TARGET - timeline[-1][2]) / max(_body, 0.1)
    assert _k <= LONG_STRETCH, \
        f"format long (payable) : seulement {timeline[-1][2]:.1f} s → ajoute des scènes (il faut plus de 60 s)"
    _tt = 0.0
    for _e in timeline:
        _d = (_e[2] - _e[1]) * (1.0 if _e[3] in ("intro", "outro") else _k)
        _e[1], _e[2] = round(_tt, 3), round(_tt + _d, 3)
        _tt += _d
if not (data.get("hook") or {}).get("title"):
    print("⚠️  accroche sans hook.title : le grand titre sera la rubrique (title1 + title2). "
          "Ajoute \"title\" (nom du joueur ou phrase choc) dans l'accroche, voir ORIGINAUX.md « Accroche v3 ».")
# Calage sur le tempo de la musique (140 BPM) : chaque changement de scène tombe sur un temps, arrondi à l'image (30 i/s).
BPM = 140.0
BEAT = 60.0 / BPM
data["bpm"] = BPM
nbs = [max(2, round((b - a) / BEAT)) for (name, a, b, typ, idx) in timeline]
if FMT == "nuit" or LONG:   # au moins 1 min 05 : on allonge la scène AVANT la fin (la fin reste courte)
    j = max(0, len(nbs) - 2)
    while round(sum(nbs) * BEAT * 30) / 30 < 65.0:
        nbs[j] += 1
snapped, tt = [], 0.0
for (name, a, b, typ, idx), nb in zip(timeline, nbs):
    t0 = round(tt * 30) / 30
    tt += nb * BEAT
    snapped.append([name, t0, round(tt * 30) / 30, typ, idx])
timeline = snapped
if FMT == "nuit":
    assert timeline[-1][2] > 60.0, "la vidéo doit durer plus d'une minute"
elif LONG:
    assert 61.0 < timeline[-1][2] <= 100.0, \
        f"format long (payable) : {timeline[-1][2]:.1f} s, il faut plus de 61 s et 100 s au plus → raccourcis la voix ou enlève une scène"
    _lent = [f"{s[0]} ({s[2] - s[1]:.1f} s)" for s in timeline if s[3] != "intro" and s[2] - s[1] > 8.0]
    if _lent:
        print("⚠️  format long : scène de plus de 8 s → coupe-la en 2 ou raccourcis sa voix "
              "(du nouveau à l'écran toutes les 3 à 5 s) : " + ", ".join(_lent))
else:
    assert 12.0 <= timeline[-1][2] <= 45.0, "format court : entre 12 et 45 s"
data["timeline"] = timeline
# č, š, ž… (Dončić, Şengün) : nos polices ne les ont pas → sans accent À L'ÉCRAN seulement (voir lettres.py, 09/12/2026)
from lettres import latin
data = latin(data)

fonts = [
    ("Anton", 400, "node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2"),
    ("Space Grotesk", 500, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-500-normal.woff2"),
    ("Space Grotesk", 600, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-600-normal.woff2"),
    ("Space Grotesk", 700, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-700-normal.woff2"),
]
css = ""
for fam, w, p in fonts:
    f = tools / "fonts" / pathlib.Path(p).name      # polices rangées dans le dépôt (tools/fonts)
    if not f.exists():
        f = tools / p                                 # sinon : npm ci dans tools/
    b64 = base64.b64encode(f.read_bytes()).decode()
    css += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;src:url(data:font/woff2;base64,{b64}) format('woff2');}}\n"
js = (tools / "recap.js").read_text(encoding="utf-8")
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{css}
html,body{{margin:0;background:#000;}}canvas{{display:block;}}
</style></head><body><canvas id="c" width="1080" height="1920"></canvas>
<script>window.DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script>{js}</script></body></html>"""
out.write_text(html, encoding="utf-8")
pathlib.Path(str(out) + ".timeline.json").write_text(json.dumps(timeline), encoding="utf-8")
print("ok", out, "durée", timeline[-1][2], "s,", len(timeline), "scènes")
