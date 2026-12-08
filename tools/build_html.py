#!/usr/bin/env python3
"""Assemble la page d'animation (polices intégrées en base64)."""
import base64, pathlib, sys

tools = pathlib.Path(__file__).resolve().parent
out = pathlib.Path(sys.argv[1])
fonts = [
    ("Anton", 400, "node_modules/@fontsource/anton/files/anton-latin-400-normal.woff2"),
    ("Space Grotesk", 500, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-500-normal.woff2"),
    ("Space Grotesk", 600, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-600-normal.woff2"),
    ("Space Grotesk", 700, "node_modules/@fontsource/space-grotesk/files/space-grotesk-latin-700-normal.woff2"),
]
css = ""
for fam, w, p in fonts:
    b64 = base64.b64encode((tools / p).read_bytes()).decode()
    css += f"@font-face{{font-family:'{fam}';font-weight:{w};font-style:normal;src:url(data:font/woff2;base64,{b64}) format('woff2');}}\n"
js = (tools / (sys.argv[2] if len(sys.argv) > 2 else "anim.js")).read_text(encoding="utf-8")
html = f"""<!doctype html><html><head><meta charset="utf-8"><style>
{css}
html,body{{margin:0;background:#000;}}canvas{{display:block;}}
</style></head><body><canvas id="c" width="1080" height="1920"></canvas>
<script>{js}</script></body></html>"""
out.write_text(html, encoding="utf-8")
print("ok", out, len(html) // 1024, "Ko")
