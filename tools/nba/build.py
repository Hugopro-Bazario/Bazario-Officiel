"""Clip NBA vertical 1080x1920 PLEIN ÉCRAN à partir de segments 16:9 + calques PNG.
Usage :
  python3 build.py spec.json out.mp4             -> rendu complet (+ planches de contrôle work/sheet<i>.jpg,
                                                    dossier « work » à côté de spec.json)
  python3 build.py spec.json prev.png 1.5,6,14   -> images d'aperçu (prev_1.png ...)
spec : {"src": chemin, "segs": [[a, b], ...], "ovl": dossier (base.png, title.png, lab<i>.png),
        "fx": true (coup de zoom, flash, étiquettes qui glissent),
        "keys": {"<i>": [[t, x], ...]}  (facultatif : repère manuel pour le segment i, t en s depuis le début
                                          du segment, x de 0 = bord gauche à 1 = bord droit de l'image TV),
        "title_s": 3.2 (durée du titre d'accroche avant qu'il s'efface),
        "vsrc": chemin de la version VERTICALE 608x1080 du même match fournie par la campagne (fortement conseillé :
                son cadrage de monteur guide le suivi ; le ballon et l'anticipation restent prioritaires),
        "voff": [o0, o1, ...] (facultatif, 1 par segment : décalage en s de la version verticale, temps vertical =
                temps TV + o ; utile quand les 2 versions n'ont pas la même durée, ex. 606 s contre 599 s :
                le monteur a coupé autrement. Le mesurer sur le son, voir README « Version verticale décalée »)}
Le recadrage qui suit l'action est dans reframe.py (ballon, joueurs, gros plans, mouvement).
"""
import hashlib, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import reframe as rf

spec = json.load(open(sys.argv[1]))
out = sys.argv[2]
times = [float(t) for t in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
segs, src, ovl = spec["segs"], spec["src"], spec["ovl"]
FX = spec.get("fx", True)
VSRC = spec.get("vsrc")
VOFF = [float(o) for o in spec.get("voff", [])] + [0.0] * len(segs)
TITLE_S = float(spec.get("title_s", 3.2))
work = spec.get("work") or os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), "work")
os.makedirs(work, exist_ok=True)

# 1) un fichier vertical par segment (suivi de l'action), avec cache
vsegs = []
for i, (a, b) in enumerate(segs):
    keys = spec.get("keys", {}).get(str(i))
    sig_parts = [os.path.abspath(src), a, b, keys, FX, VSRC, 6] + ([VOFF[i]] if VOFF[i] else [])
    sig = hashlib.md5(json.dumps(sig_parts).encode()).hexdigest()[:12]
    vp, tp = f"{work}/v{i}_{sig}.mp4", f"{work}/v{i}_{sig}.json"
    if not (os.path.exists(vp) and os.path.exists(tp)):
        log = {}
        xs, cuts = rf.analyze(src, a, b, keys=keys, log=log, vsrc=VSRC, voff=VOFF[i])
        rf.sheet(src, a, b, xs, cuts, f"{work}/sheet{i}.jpg", log=log)
        tmp = vp[:-4] + ".part.mp4"
        nfr = rf.render(src, a, b, xs, tmp, punch=FX)
        os.replace(tmp, vp)
        json.dump({"frames": nfr, "cuts": cuts, "x": np.round(xs).astype(int).tolist(),
                   "hors_cadre": [round(a + j / rf.FPS, 2) for j in log.get("out", [])]}, open(tp, "w"))
    info = json.load(open(tp))
    vsegs.append((vp, info["frames"]))
    print(f"segment {i} prêt ({vsegs[-1][1]} images)", flush=True)
    if info.get("hors_cadre"):
        print(f"⚠️ segment {i} : ballon détecté HORS DU CADRE à {info['hors_cadre']} s (temps de la vidéo TV) "
              f"→ regarder {work}/sheet{i}.jpg ; si c'est vrai (pas un faux ballon), ajouter des \"keys\" et relancer", flush=True)

# 2) montage : son d'origine, flash aux coupes, calques
n = len(segs)
args = ["ffmpeg", "-v", "error", "-y"]
for (a, b), (vp, nfr) in zip(segs, vsegs):
    args += ["-i", vp, "-ss", f"{a:.3f}", "-t", f"{nfr / rf.FPS:.3f}", "-i", src]
durs = [nfr / rf.FPS for _, nfr in vsegs]
total = sum(durs)
base_i = 2 * n
args += ["-i", f"{ovl}/base.png", "-loop", "1", "-t", f"{total:.3f}", "-i", f"{ovl}/title.png"]
for i in range(n):
    args += ["-i", f"{ovl}/lab{i}.png"]
SUBS = json.load(open(f"{ovl}/subs.json")) if os.path.exists(f"{ovl}/subs.json") else []
for k in range(len(SUBS)):
    args += ["-i", f"{ovl}/sub{k}.png"]

f = []
for i, d in enumerate(durs):
    f.append(f"[{2 * i}:v]setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    f.append(f"[{2 * i + 1}:a]aresample=48000,asetpts=PTS-STARTPTS,atrim=0:{d:.3f},afade=t=in:d=0.04,"
             f"afade=t=out:st={d - 0.06:.3f}:d=0.06[a{i}]")
f.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
f.append("[vc]unsharp=5:5:0.45:3:3:0[x00]")             # un peu de netteté après l'agrandissement
cuts, acc = [], 0.0
for d in durs[:-1]:
    acc += d; cuts.append(acc)
if FX and cuts:  # petit flash blanc à chaque coupe
    fl = ",".join(f"eq=brightness=0.30:enable='between(t,{c:.3f},{c + 0.05:.3f})',"
                  f"eq=brightness=0.13:enable='between(t,{c + 0.05:.3f},{c + 0.12:.3f})'" for c in cuts)
    f.append(f"[x00]{fl}[x0]")
else:
    f.append("[x00]null[x0]")
f.append(f"[x0][{base_i}:v]overlay=0:0[x1]")
# titre d'accroche visible dès la 1re image (09/12/2026 : avant, fondu d'entrée = 1re image sans texte)
f.append(f"[{base_i + 1}:v]format=rgba,fade=t=out:st={TITLE_S:.2f}:d=0.35:alpha=1[tt]")
f.append(f"[x1][tt]overlay=0:0:enable='lte(t,{TITLE_S + 0.4:.2f})'[x2]")
t0, cur = 0.0, "x2"
for i, d in enumerate(durs):
    t1 = t0 + d
    nxt = f"y{i}"
    xe = f"-W*pow(1-min(1\\,(t-{t0:.3f})/0.25)\\,3)" if FX else "0"  # l'étiquette glisse depuis la gauche
    f.append(f"[{cur}][{base_i + 2 + i}:v]overlay=x='{xe}':y=0:enable='between(t,{t0:.3f},{t1:.3f})'[{nxt}]")
    cur, t0 = nxt, t1
for k, (s0, s1) in enumerate(SUBS):   # mots du commentateur (sous-titres), au-dessus de l'étiquette
    nxt = f"s{k}"
    f.append(f"[{cur}][{base_i + 2 + n + k}:v]overlay=0:0:enable='between(t,{s0:.3f},{s1:.3f})'[{nxt}]")
    cur = nxt

if times:
    sel = "+".join(f"eq(n\\,{round(t * rf.FPS)})" for t in times)
    f.append(f"[{cur}]select='{sel}',format=rgb24[vout]")
    f.append("[ac]anullsink")
    base = os.path.splitext(out)[0]
    args += ["-filter_complex", ";".join(f), "-map", "[vout]", "-fps_mode", "passthrough", f"{base}_%d.png"]
    subprocess.run(args, check=True)
    print("aperçu ok", round(total, 2), "s")
    sys.exit()

f.append(f"[{cur}]format=yuv420p[vout]")
f.append("[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
tmp = out[:-4] + ".part.mp4"
args += ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-profile:v", "high",   # 09/12 : plus de détails pour TikTok
         "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", tmp]
subprocess.run(args, check=True)
os.replace(tmp, out)
print("ok", out, round(total, 2), "s")
