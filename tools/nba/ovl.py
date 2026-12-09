"""Calques PNG transparents 1080x1920 pour un clip NBA vertical PLEIN ÉCRAN.
Usage : python3 ovl.py ovl.json dossier
ovl.json : {"badge": str, "title1": str, "title2": str, "labels": [str, ...]}
           "subs" (facultatif) : [[début s, fin s, "mots exacts du commentateur"], ...] en temps du clip final ;
           **mot** = en jaune. Écrit sub0.png… + subs.json (lu par build.py). Sous-titres pour ceux qui regardent sans le son.
           "cta" (facultatif, vide par défaut depuis le 08/12/2026 : Prime Video reste dans la légende)
Écrit :
  base.png   « Publicité » (toute la vidéo, obligatoire) + dégradé sombre en bas (09/12/2026 : cache le bandeau du score
             de la télé, coupé et agrandi par le plein écran, et rend la légende TikTok lisible)
  title.png  dégradé du haut + badge + titre 2 lignes (accroche : visible ~3 s au début, puis s'efface)
  lab0.png, lab1.png ...  une étiquette par segment (bas de l'écran, hors des icônes TikTok à droite)
"""
import json, os, re, sys, html
if os.path.isdir("/opt/pw-browsers"):
    os.environ.setdefault("PLAYWRIGHT_BROWSERS_PATH", "/opt/pw-browsers")
from playwright.sync_api import sync_playwright

spec = json.load(open(sys.argv[1]))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
E = html.escape

CSS = """
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1080px;height:1920px;background:transparent;overflow:hidden}
body{font-family:'Montserrat','Noto Color Emoji',sans-serif;color:#fff}
.gb{position:absolute;left:0;right:0;bottom:0;height:660px;
 background:linear-gradient(to bottom,rgba(0,0,0,0) 0%,rgba(0,0,0,.5) 30%,rgba(0,0,0,.82) 58%,rgba(0,0,0,.9) 100%)}
.gt{position:absolute;left:0;right:0;top:0;height:760px;
 background:linear-gradient(to bottom,rgba(0,0,0,.72) 0%,rgba(0,0,0,.45) 55%,rgba(0,0,0,0) 100%)}
.pub{position:absolute;left:44px;top:204px;font:700 22px 'Montserrat','Noto Color Emoji';
 background:rgba(0,0,0,.55);border:1.5px solid rgba(255,255,255,.5);border-radius:9px;padding:4px 11px;letter-spacing:.4px}
.badge{position:absolute;left:0;right:0;top:268px;text-align:center}
.badge span{display:inline-block;font:800 32px 'Montserrat','Noto Color Emoji';letter-spacing:1px;
 background:#FFD60A;color:#111;border-radius:10px;padding:7px 18px;text-transform:uppercase}
.title{position:absolute;left:30px;right:30px;top:338px;text-align:center;
 font-family:'Anton','Noto Color Emoji';font-size:116px;line-height:1.02;text-transform:uppercase;
 -webkit-text-stroke:8px #000;paint-order:stroke fill;text-shadow:0 8px 24px rgba(0,0,0,.7)}
.title .y{color:#FFD60A}
.lab{position:absolute;left:44px;top:1262px;max-width:820px;font:800 40px 'Montserrat','Noto Color Emoji';
 background:rgba(0,0,0,.74);border-left:10px solid #FFD60A;border-radius:10px;padding:12px 22px 12px 20px;
 box-shadow:0 6px 22px rgba(0,0,0,.45)}
.sub{position:absolute;left:56px;right:56px;bottom:700px;text-align:center;font:900 54px 'Montserrat','Noto Color Emoji';
 line-height:1.14;color:#fff;-webkit-text-stroke:8px #000;paint-order:stroke fill;text-shadow:0 6px 20px rgba(0,0,0,.85)}
.sub .y{color:#FFD60A}
.cta{position:absolute;left:44px;top:1362px;max-width:820px;font:700 34px 'Montserrat','Noto Color Emoji';
 color:rgba(255,255,255,.95);text-shadow:0 3px 10px rgba(0,0,0,.9)}
"""

def page_html(body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"

base = ("<div class='gb'></div><div class='pub'>Publicité</div>"
        + (f"<div class='cta'>{E(spec['cta'])}</div>" if spec.get("cta") else ""))
title = ("<div class='gt'></div>"
         f"<div class='badge'><span>{E(spec['badge'])}</span></div>"
         f"<div class='title'>{E(spec['title1'])}<br><span class='y'>{E(spec['title2'])}</span></div>")

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    def shot(body, name):
        pg.set_content(page_html(body))
        pg.wait_for_timeout(150)
        pg.screenshot(path=f"{out}/{name}", omit_background=True)
    shot(base, "base.png")
    shot(title, "title.png")
    for i, l in enumerate(spec["labels"]):
        shot(f"<div class='lab'>{E(l)}</div>", f"lab{i}.png")
    subs = []
    for k, (t0, t1, txt) in enumerate(spec.get("subs", [])):
        h = re.sub(r"\*\*(.+?)\*\*", r"<span class='y'>\1</span>", E(txt))
        shot(f"<div class='sub'>🎙️ « {h} »</div>", f"sub{k}.png")
        subs.append([float(t0), float(t1)])
    json.dump(subs, open(f"{out}/subs.json", "w"))
    b.close()
print("ok", out)
