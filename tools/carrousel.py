#!/usr/bin/env python3
"""Carrousel photo TikTok de Hugo (@cosmozoom.tv), même style que les vidéos (bleu nuit, jaune, Anton).
Test choisi par Hugo le 09/12/2026 : le dimanche à 16h00, « Classement des équipes » en carrousel au lieu d'une vidéo.

Usage : python3 tools/carrousel.py data.json dossier_sortie
Écrit slide-01.jpg, slide-02.jpg… (1080x1920, JPEG : TikTok refuse le PNG en photo, 20 Mo au plus par image)
et planche.jpg (toutes les images en petit, à regarder avant de publier). Dernière ligne : rapport JSON
{"ok", "slides", "fichiers", "planche", "alertes"}. ok = false → corriger data.json (texte trop long, trop de lignes…).

data.json :
{
 "header": "📈 CLASSEMENT NBA",            rubrique, en petit en haut de chaque image
 "date_label": "Au 13 déc.",               en haut à droite (toujours la date des chiffres)
 "signature": "@cosmozoom.tv",             facultatif (même signature que les vidéos)
 "slides": [
  {"type": "cover", "title": "Les Spurs n°1", "big": "20-5", "small": "Wemby et les Spurs en tête de l'Ouest 🇫🇷",
   "twist": "Glisse pour tout voir 👉"},                      1re image = l'accroche (comme « Accroche v3 »)
  {"type": "table", "title": "🏆 CONFÉRENCE OUEST", "sub": "Le top 8 · victoires - défaites",
   "rows": [{"abbr": "SAS", "value": "20-5", "sub": "Wembanyama 🇫🇷", "hl": true}, {"abbr": "HOU", "value": "18-5"}],
   "note": "…"},                                               2 à 8 lignes ; "rank" facultatif (sinon 1, 2, 3…) ;
                                                               "name" facultatif (sinon le surnom de l'équipe) ;
                                                               "hl": true = ligne en avant (Wemby, un Français)
  {"type": "fact", "label": "😱 LE PIRE BILAN", "big": "2-20", "small": "Les Sacramento Kings", "small2": "…"},
  {"type": "end", "question": "Qui finit n°1 de l'Ouest ? 👇", "outro": "Le classement NBA chaque dimanche 📈"}
 ]
}
Conseillé : 5 à 7 images (cover, tables, 1 ou 2 fact, end). Une idée par image, textes courts.
Les couleurs et les surnoms des équipes viennent de TEAMS dans build_recap.py.
"""
import ast, base64, glob, json, math, os, pathlib, sys, unicodedata

from PIL import Image

TOOLS = pathlib.Path(__file__).resolve().parent
W, H = 1080, 1920


def teams():
    """TEAMS de build_recap.py (lu sans l'exécuter) : abréviation -> (surnom, couleur)."""
    tree = ast.parse((TOOLS / "build_recap.py").read_text(encoding="utf-8"))
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "TEAMS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("TEAMS introuvable dans build_recap.py")


KEEP, EXTRA = set("ıŒœ"), {"Ł": "L", "ł": "l", "Đ": "D", "đ": "d", "Ħ": "H", "ħ": "h"}
CHANGED = {}


def latin(x):
    """Les polices (Anton, Space Grotesk) n'ont que les lettres du français : č, ć, š, ž… seraient mal dessinées.
    On les écrit sans accent (Dončić → Doncic, Jokić → Jokic), comme dans la presse française."""
    if isinstance(x, dict):
        return {k: latin(v) for k, v in x.items()}
    if isinstance(x, list):
        return [latin(v) for v in x]
    if not isinstance(x, str):
        return x
    out = "".join(c if not ("\u0100" <= c <= "\u024f") or c in KEEP else
                  EXTRA.get(c) or "".join(k for k in unicodedata.normalize("NFD", c) if not unicodedata.combining(k)) for c in x)
    if out != x:
        CHANGED[x] = out
    return out


def check(data, T):
    errs = []
    sl = data.get("slides") or []
    if not 2 <= len(sl) <= 35:
        errs.append(f"il faut 2 à 35 images (TikTok), ici {len(sl)}")
    for i, s in enumerate(sl, 1):
        typ = s.get("type")
        if typ not in ("cover", "table", "fact", "end"):
            errs.append(f"image {i} : type inconnu {typ!r} (cover, table, fact, end)")
        if typ == "table":
            rows = s.get("rows") or []
            if not 2 <= len(rows) <= 8:
                errs.append(f"image {i} : un tableau a 2 à 8 lignes, ici {len(rows)}")
            for r in rows:
                if not r.get("name") and r.get("abbr") not in T:
                    errs.append(f"image {i} : équipe inconnue {r.get('abbr')!r} (abréviation de TEAMS)")
                if not str(r.get("value", "")).strip():
                    errs.append(f"image {i} : une ligne sans valeur ({r.get('abbr') or r.get('name')})")
    if sl and sl[0].get("type") != "cover":
        errs.append("la 1re image doit être l'accroche (type cover)")
    if sl and sl[-1].get("type") != "end":
        errs.append("la dernière image doit être la fin (type end : question + abonne-toi)")
    return errs


def page_html(data, T):
    css = ""
    for fam, w, f in [("Anton", 400, "anton-latin-400-normal.woff2"), ("Space Grotesk", 500, "space-grotesk-latin-500-normal.woff2"),
                      ("Space Grotesk", 600, "space-grotesk-latin-600-normal.woff2"), ("Space Grotesk", 700, "space-grotesk-latin-700-normal.woff2")]:
        b64 = base64.b64encode((TOOLS / "fonts" / f).read_bytes()).decode()
        css += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;src:url(data:font/woff2;base64,{b64}) format('woff2');}}\n"
    for s in data["slides"]:
        for r in s.get("rows") or []:
            nick, col = T.get(r.get("abbr"), (None, None))
            if not r.get("name"):
                r["name"] = nick
            elif nick and "sub" not in r:
                r["sub"] = nick
            r.setdefault("color", col or "#FFD60A")
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8"><style>
{css}
html,body{{margin:0;background:#000;}}
#s{{position:relative;width:{W}px;height:{H}px;overflow:hidden;}}
#bg{{position:absolute;left:0;top:0;}}
.a{{position:absolute;box-sizing:border-box;}}
.A{{font-family:'Anton','Noto Color Emoji';font-weight:400;}}
.S{{font-family:'Space Grotesk','Noto Color Emoji';}}
.one{{white-space:nowrap;}}
.one > .in{{display:inline-block;white-space:nowrap;}}
.c{{text-align:center;}}
.up{{text-transform:uppercase;}}
.y{{color:#FFD60A;}} .w{{color:#fff;}} .g{{color:#9AA6C2;}}
.glow{{text-shadow:0 0 36px rgba(255,214,10,.8);}}
.glow2{{text-shadow:0 0 18px rgba(255,214,10,.6);}}
.card{{background:rgba(255,255,255,.07);border:4px solid rgba(255,214,10,.62);border-radius:36px;box-shadow:0 0 26px rgba(255,214,10,.35);}}
.pill{{background:rgba(0,0,0,.42);border:2px solid rgba(255,214,10,.35);border-radius:36px;}}
.row{{background:rgba(255,255,255,.06);border-radius:26px;overflow:hidden;}}
.row.hl{{background:rgba(255,214,10,.10);border:3px solid rgba(255,214,10,.85);box-shadow:0 0 22px rgba(255,214,10,.35);}}
.rk{{border-radius:50%;display:flex;align-items:center;justify-content:center;}}
</style></head><body><div id="s"><canvas id="bg" width="{W}" height="{H}"></canvas><div id="fg"></div></div>
<script>window.DATA = {json.dumps(data, ensure_ascii=False)};</script>
<script>{JS}</script></body></html>"""


JS = r"""
const W = 1080, H = 1920, D = window.DATA, YEL = '#FFD60A';
const cv = document.getElementById('bg'), ctx = cv.getContext('2d'), fg = document.getElementById('fg');
const rnd = i => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function hexA(hex, a) { const h = hex.replace('#', ''); const n = parseInt(h, 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; }
// fond des vidéos (recap.js), figé : dégradé bleu nuit, lueurs jaune et bleue, terrain, particules, vignette
function background(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, '#060A16'); g.addColorStop(.55, '#0E1730'); g.addColorStop(1, '#060A16');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  for (const [c, a, fx, fy, r] of [[YEL, .12, .25 + .12 * Math.sin(t * .35), .30 + .06 * Math.cos(t * .27), 700],
                                    ['#1E5BFF', .19, .80 + .10 * Math.cos(t * .31), .72 + .08 * Math.sin(t * .22), 800]]) {
    const rg = ctx.createRadialGradient(fx * W, fy * H, 0, fx * W, fy * H, r);
    rg.addColorStop(0, hexA(c, a)); rg.addColorStop(1, 'rgba(0,0,0,0)'); ctx.fillStyle = rg; ctx.fillRect(0, 0, W, H);
  }
  ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,0.05)'; ctx.lineWidth = 6;
  const dy = (t * 24) % 400;
  ctx.beginPath(); ctx.arc(W / 2, 1660 + dy * .2, 520, Math.PI, 2 * Math.PI); ctx.stroke();
  ctx.beginPath(); ctx.arc(W / 2, 1660 + dy * .2, 180, 0, 2 * Math.PI); ctx.stroke();
  ctx.strokeStyle = 'rgba(255,214,10,0.05)'; ctx.lineWidth = 3;
  for (let i = -2; i < 8; i++) { ctx.beginPath(); ctx.moveTo(-200, i * 400 + dy * 1.6); ctx.lineTo(W + 200, i * 400 + dy * 1.6 - 260); ctx.stroke(); }
  ctx.restore();
  for (let i = 0; i < 48; i++) {
    const sp = 40 + rnd(i + 99) * 150, x = rnd(i) * W + 30 * Math.sin(t * .8 + i);
    const y = H + 60 - ((t * sp + rnd(i + 7) * (H + 120)) % (H + 120)), r = 1.5 + rnd(i + 3) * 4.5, a = .12 + .35 * rnd(i + 5);
    ctx.fillStyle = i % 3 ? `rgba(255,255,255,${a})` : `rgba(255,214,10,${a})`; ctx.beginPath(); ctx.arc(x, y, r, 0, 2 * Math.PI); ctx.fill();
  }
  const vg = ctx.createRadialGradient(W / 2, H / 2, 500, W / 2, H / 2, 1250); vg.addColorStop(0, 'rgba(0,0,0,0)'); vg.addColorStop(1, 'rgba(0,0,0,0.55)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);
}
// le texte va dans un <span class="in"> : on mesure sa vraie largeur (pas de overflow:hidden, qui coupait la lueur jaune)
function put(e, text) { const s = document.createElement('span'); s.className = 'in'; s.textContent = text; e.textContent = ''; e.appendChild(s); return e; }
function el(cls, css, text) {
  const e = document.createElement('div'); e.className = 'a ' + cls; Object.assign(e.style, css);
  if (text !== undefined) put(e, text); fg.appendChild(e); return e;
}
function sub(parent, cls, css, text) {
  const e = document.createElement('div'); e.className = cls; Object.assign(e.style, css); put(e, text); parent.appendChild(e); return e;
}
const WARN = [];
// texte sur 1 ligne (ou « lines » lignes) : la taille baisse jusqu'à ce que tout rentre ; sinon alerte (ok = false)
function fit(e, max, min, what, lines = 1) {
  let px = max; e.style.fontSize = px + 'px';
  const cs = getComputedStyle(e), avail = () => e.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight);
  const over = () => {
    if (lines === 1) return e.firstChild.getBoundingClientRect().width > avail() + 1;
    const lh = parseFloat(getComputedStyle(e).lineHeight) || px * 1.15;
    return e.scrollHeight > Math.ceil(lines * lh) + 2 || e.scrollWidth > e.clientWidth + 1;
  };
  while (over() && px > min) { px -= 2; e.style.fontSize = px + 'px'; }
  if (over()) WARN.push(`texte trop long (${what}) : « ${e.textContent.slice(0, 60)} »`);
  return px;
}
function header(i, n) {
  el('', {left: '60px', top: '196px', width: (W - 120) + 'px', height: '10px', borderRadius: '5px', background: 'rgba(255,255,255,.15)'});
  el('', {left: '60px', top: '196px', width: ((W - 120) * (i + 1) / n) + 'px', height: '10px', borderRadius: '5px', background: YEL, boxShadow: '0 0 14px ' + YEL});
  el('S', {left: '58px', top: '226px', fontSize: '34px', fontWeight: 700, lineHeight: '44px'}, '🏀');
  const h = el('S w one', {left: '104px', top: '226px', width: '560px', fontWeight: 700, lineHeight: '44px'}, String(D.header || '🏀 NBA EN FRANÇAIS').replace(/^🏀\s*/, ''));
  fit(h, 34, 24, 'en-tête');
  el('S g one', {right: '60px', top: '226px', width: '330px', textAlign: 'right', fontSize: '34px', fontWeight: 500, lineHeight: '44px'}, D.date_label || '');
}
function signature() {
  const sig = '🏀 ' + (D.signature || '@cosmozoom.tv');
  el('S w pill one', {left: '50%', top: '1418px', height: '72px', transform: 'translateX(-50%)', padding: '0 32px', fontSize: '38px', fontWeight: 700, lineHeight: '68px'}, sig);
}
function cover(s) {
  // le nom ou la phrase choc, en énorme (comme l'accroche v3 des vidéos)
  let lines = String(s.title || '').split('\n').map(x => x.trim()).filter(Boolean).slice(0, 2);
  if (lines.length === 1) {
    const t = el('A w one c up', {left: '70px', top: '440px', width: '940px', lineHeight: '1.18'}, lines[0]);
    const n0 = WARN.length; fit(t, 190, 130, 'titre');
    if (WARN.length > n0) {   // trop long sur 1 ligne : 2 lignes équilibrées
      WARN.length = n0; t.remove();
      const w = lines[0].split(/\s+/), k = Math.ceil(w.length / 2);
      lines = [w.slice(0, k).join(' '), w.slice(k).join(' ')].filter(Boolean);
    }
  }
  if (lines.length === 2) lines.forEach((l, j) => fit(el('A w one c up', {left: '70px', top: (420 + j * 150) + 'px', width: '940px', lineHeight: '1.18'}, l), 136, 96, 'titre'));
  const card = el('card', {left: '60px', top: '800px', width: '960px', height: '450px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '18px'});
  fit(sub(card, 'A y glow one c', {width: '900px', lineHeight: '1.12'}, s.big || ''), 210, 120, 'gros chiffre');
  if (s.small) fit(sub(card, 'S w c', {width: '880px', fontWeight: 700, lineHeight: '1.18'}, s.small), 52, 38, 'contexte', 2);
  if (s.twist) fit(el('S y glow2 one c', {left: '60px', top: '1290px', width: '960px', fontWeight: 700, lineHeight: '1.2'}, s.twist), 58, 40, 'relance');
}
function table(s) {
  fit(el('A w one c up', {left: '60px', top: '300px', width: '960px', lineHeight: '1.2'}, s.title || ''), 96, 64, 'titre du tableau');
  if (s.sub) fit(el('S g one c', {left: '60px', top: '428px', width: '960px', fontWeight: 600, lineHeight: '1.2'}, s.sub), 36, 26, 'sous-titre');
  const rows = s.rows || [], n = rows.length, gap = n > 6 ? 12 : 16;
  const top = 500, bottom = s.note ? 1290 : 1392;
  const h = Math.min(160, Math.floor((bottom - top - (n - 1) * gap) / n));
  rows.forEach((r, j) => {
    const y = top + j * (h + gap), rank = r.rank || j + 1, big = Math.min(64, Math.round(h * .5));
    const row = el('row' + (r.hl ? ' hl' : ''), {left: '60px', top: y + 'px', width: '960px', height: h + 'px'});
    const bar = document.createElement('div'); Object.assign(bar.style, {position: 'absolute', left: 0, top: 0, width: '12px', height: '100%', background: r.color}); row.appendChild(bar);
    const d = Math.min(84, Math.round(h * .64));
    const rk = sub(row, 'rk A', {position: 'absolute', left: '34px', top: ((h - d) / 2) + 'px', width: d + 'px', height: d + 'px',
      background: rank === 1 ? YEL : 'rgba(255,255,255,.14)', color: rank === 1 ? '#111' : '#fff', fontSize: Math.round(d * .6) + 'px',
      boxShadow: rank === 1 ? '0 0 20px rgba(255,214,10,.7)' : 'none'}, String(rank));
    // la valeur d'abord, alignée à droite avant x = 900 (plus à droite, TikTok met ses boutons)
    const v = sub(row, 'A y one', {position: 'absolute', right: '120px', width: '260px', textAlign: 'right', lineHeight: '1.1', top: ((h - big * 1.1) / 2) + 'px',
      textShadow: rank === 1 || r.hl ? '0 0 20px rgba(255,214,10,.7)' : 'none'}, String(r.value));
    fit(v, big, 30, 'valeur');
    // puis le nom (et sa petite ligne) dans la place qui reste à gauche de la valeur
    const nx = 34 + d + 26, hasSub = !!r.sub, nw = 960 - 120 - Math.ceil(v.firstChild.getBoundingClientRect().width) - 28 - nx;
    fit(sub(row, 'A w one up', {position: 'absolute', left: nx + 'px', width: nw + 'px', lineHeight: '1.1',
      top: (hasSub ? h * .08 : (h - big * 1.1) / 2) + 'px'}, r.name), big, 30, 'nom');
    if (hasSub) fit(sub(row, 'S g one', {position: 'absolute', left: (nx + 2) + 'px', width: nw + 'px', top: (h * .60) + 'px',
      fontWeight: 600, lineHeight: '1.1'}, r.sub), Math.min(34, Math.round(h * .25)), 20, 'sous-ligne');
  });
  const noteTop = Math.min(1310, top + n * (h + gap) + 24);
  if (s.note) fit(el('S w one c', {left: '100px', top: noteTop + 'px', width: '880px', height: '84px', borderRadius: '26px', background: 'rgba(255,214,10,.14)',
    fontWeight: 700, lineHeight: '84px', padding: '0 24px'}, s.note), 42, 28, 'note');
}
function fact(s) {
  fit(el('A w one c up', {left: '60px', top: '318px', width: '960px', lineHeight: '1.2'}, s.label || ''), 104, 70, 'titre');
  const card = el('card', {left: '60px', top: '560px', width: '960px', height: '640px', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: '22px'});
  fit(sub(card, 'A y glow one c', {width: '900px', lineHeight: '1.16'}, s.big || ''), 220, 110, 'gros chiffre');
  if (s.small) fit(sub(card, 'S w c', {width: '880px', fontWeight: 600, lineHeight: '1.18'}, s.small), 52, 36, 'texte', 2);
  if (s.small2) fit(sub(card, 'S y glow2 c', {width: '900px', fontWeight: 700, lineHeight: '1.18'}, s.small2), 54, 36, 'texte 2', 2);
}
function end(s) {
  fit(el('A w c up', {left: '70px', top: '420px', width: '940px', lineHeight: '1.12'}, s.question || ''), 112, 64, 'question', 2);
  el('A y glow one c', {left: '60px', top: '690px', width: '960px', fontSize: '150px', lineHeight: '1.2'}, 'ABONNE-TOI 🔔');
  if (s.outro) fit(el('S w one c', {left: '60px', top: '922px', width: '960px', fontWeight: 600, lineHeight: '1.2'}, s.outro), 50, 34, 'phrase de fin');
  fit(el('A w one c', {left: '210px', top: '1050px', width: '660px', height: '130px', borderRadius: '65px', background: 'rgba(255,214,10,.16)',
    border: '3px solid rgba(255,214,10,.8)', boxShadow: '0 0 24px rgba(255,214,10,.45)', lineHeight: '124px', padding: '0 30px'}, D.signature || '@cosmozoom.tv'), 84, 56, 'signature');
}
window.renderSlide = function (i) {
  WARN.length = 0; fg.innerHTML = '';
  const S = D.slides, s = S[i];
  background(1.7 + i * 2.3);
  header(i, S.length);
  ({cover, table, fact, end})[s.type](s);
  if (s.type !== 'end') signature();
  return WARN.slice();
};
"""


def browser(pw):
    args = ["--disable-gpu", "--font-render-hinting=none"]
    try:
        return pw.chromium.launch(args=args)
    except Exception:  # navigateur fourni avec la machine, si celui de Playwright manque (comme render.py)
        cands = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux64/chrome"), reverse=True) + ["/usr/bin/google-chrome", "/usr/bin/chromium"]
        exe = next(c for c in cands if os.path.exists(c))
        return pw.chromium.launch(executable_path=exe, args=args + ["--no-sandbox"])


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    data = latin(json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")))
    out = pathlib.Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    T = teams()
    errs = check(data, T)
    if errs:
        print("\n".join("⚠️  " + e for e in errs))
        print(json.dumps({"ok": False, "slides": 0, "fichiers": [], "planche": None, "alertes": errs}, ensure_ascii=False))
        sys.exit(1)
    html = out / "carrousel.html"
    html.write_text(page_html(data, T), encoding="utf-8")
    from playwright.sync_api import sync_playwright
    files, alerts = [], []
    with sync_playwright() as pw:
        b = browser(pw)
        pg = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
        pg.goto(html.resolve().as_uri())
        pg.evaluate("""async () => { await document.fonts.load('400 100px "Anton"'); for (const w of [500, 600, 700]) await document.fonts.load(w + ' 40px "Space Grotesk"');
            await document.fonts.load('40px "Noto Color Emoji"', '🏀'); await document.fonts.ready; }""")
        assert pg.evaluate("document.fonts.check('400 100px \"Anton\"') && document.fonts.check('600 40px \"Space Grotesk\"')"), "polices non chargées"
        for i in range(len(data["slides"])):
            warns = pg.evaluate(f"window.renderSlide({i})")
            f = out / f"slide-{i + 1:02d}.jpg"
            pg.screenshot(path=str(f), type="jpeg", quality=92, clip={"x": 0, "y": 0, "width": W, "height": H})
            alerts += [f"image {i + 1} : {w}" for w in warns]
            files.append(f)
        b.close()
    for f in files:   # contrôles TikTok : JPEG, 1080x1920 au plus (1080p), 20 Mo au plus
        im = Image.open(f)
        if im.format != "JPEG" or im.size != (W, H) or f.stat().st_size > 20 * 1024 * 1024:
            alerts.append(f"{f.name} : format {im.format} {im.size} {f.stat().st_size} octets")
    # planche : toutes les images en petit, dans l'ordre
    cols = min(4, len(files)); rows_n = math.ceil(len(files) / cols); tw, th, m = 270, 480, 12
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * m, rows_n * th + (rows_n + 1) * m), (20, 20, 20))
    for k, f in enumerate(files):
        im = Image.open(f).convert("RGB").resize((tw, th), Image.LANCZOS)
        sheet.paste(im, (m + (k % cols) * (tw + m), m + (k // cols) * (th + m)))
    planche = out / "planche.jpg"
    sheet.save(planche, quality=88)
    for a in alerts:
        print("⚠️ ", a)
    for a, b in CHANGED.items():
        print(f"ℹ️  écrit sans accent étranger : « {a} » → « {b} »")
    print(json.dumps({"ok": not alerts, "slides": len(files), "fichiers": [str(f) for f in files], "planche": str(planche), "alertes": alerts,
                      "sans_accent": list(CHANGED.values())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
