#!/usr/bin/env python3
"""Assemble la page « La nuit NBA en 1 minute ».
Usage : python3 build_recap.py data.json sortie.html
Écrit aussi sortie.timeline.json (scènes, pour la musique).

data.json :
{
 "date_label": "Nuit du 7 au 8 déc.",
 "hook": {"big": "54 PTS", "small": "Scottie Barnes a mis le feu 🤯"},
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
FIXED = {"intro": 4.0, "top": 8.0, "french": 7.0, "tonight": 8.0, "outro": 4.0}
TARGET, MIN_TOTAL, MAX_GAMES = 68.0, 62.0, 8

tools = pathlib.Path(__file__).resolve().parent
data = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
out = pathlib.Path(sys.argv[2])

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

# Durées des scènes : plus d'une minute au total, toujours.
parts = ["intro"] + (["top"] if data.get("top") else []) + (["french"] if data.get("french") else []) \
    + (["tonight"] if tn.get("games") else []) + ["outro"]
dur = {k: FIXED[k] for k in parts}
n = len(data["games"])
g_dur = max(5.5, min(10.0, round(((TARGET - sum(dur.values())) / max(n, 1)) * 2) / 2))
total = sum(dur.values()) + n * g_dur
for k in ("top", "french", "tonight", "outro", "intro"):
    if total >= MIN_TOTAL:
        break
    if k in dur:
        add = min(3.0, MIN_TOTAL - total + 0.5)
        dur[k] += add
        total += add

timeline, t = [], 0.0
def add(name, d, typ, idx=-1):
    global t
    timeline.append([name, round(t, 3), round(t + d, 3), typ, idx])
    t += d
add("s00_intro", dur["intro"], "intro")
for i in range(n):
    add(f"s{i + 1:02d}_match", g_dur, "game", i)
for k in ("top", "french", "tonight"):
    if k in dur:
        add(f"s{len(timeline):02d}_{k}", dur[k], k)
add(f"s{len(timeline):02d}_outro", dur["outro"], "outro")
data["timeline"] = timeline
assert timeline[-1][2] > 60.0, "la vidéo doit durer plus d'une minute"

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
