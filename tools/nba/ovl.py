"""Render transparent 1080x1920 overlay PNGs for a vertical NBA clip.
Usage: python3 ovl.py spec.json outdir
spec: {"badge": str, "title1": str, "title2": str, "labels": [str, ...]}
      "cta" (optional, empty by default since 08/12/2026: Prime Video stays in the caption only)
Writes outdir/base.png and outdir/lab0.png, lab1.png ...
"""
import json, os, sys, html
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
.pub{position:absolute;left:44px;top:196px;font:700 30px 'Montserrat','Noto Color Emoji';
 background:rgba(0,0,0,.55);border:2px solid rgba(255,255,255,.55);border-radius:12px;padding:6px 16px;letter-spacing:.5px}
.badge{position:absolute;left:0;right:0;top:300px;text-align:center}
.badge span{display:inline-block;font:800 34px 'Montserrat','Noto Color Emoji';letter-spacing:1px;
 background:#FFD60A;color:#111;border-radius:10px;padding:8px 20px;text-transform:uppercase}
.title{position:absolute;left:30px;right:30px;top:372px;text-align:center;
 font-family:'Anton','Noto Color Emoji';font-size:124px;line-height:1.02;text-transform:uppercase;
 -webkit-text-stroke:7px #000;paint-order:stroke fill;text-shadow:0 8px 22px rgba(0,0,0,.65)}
.title .y{color:#FFD60A}
.lab{position:absolute;left:44px;top:1276px;max-width:880px;font:800 40px 'Montserrat','Noto Color Emoji';
 background:rgba(0,0,0,.72);border-left:10px solid #FFD60A;border-radius:10px;padding:12px 22px 12px 20px}
.cta{position:absolute;left:44px;top:1378px;max-width:880px;font:700 34px 'Montserrat','Noto Color Emoji';
 color:rgba(255,255,255,.95);text-shadow:0 3px 10px rgba(0,0,0,.9)}
"""

def page_html(body):
    return f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{body}</body></html>"

base = (f"<div class='pub'>Publicité</div>"
        f"<div class='badge'><span>{E(spec['badge'])}</span></div>"
        f"<div class='title'>{E(spec['title1'])}<br><span class='y'>{E(spec['title2'])}</span></div>"
        + (f"<div class='cta'>{E(spec['cta'])}</div>" if spec.get("cta") else ""))

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1920})
    def shot(body, name):
        pg.set_content(page_html(body))
        pg.wait_for_timeout(150)
        pg.screenshot(path=f"{out}/{name}", omit_background=True)
    shot(base, "base.png")
    for i, l in enumerate(spec["labels"]):
        shot(f"<div class='lab'>{E(l)}</div>", f"lab{i}.png")
    b.close()
print("ok", out)
