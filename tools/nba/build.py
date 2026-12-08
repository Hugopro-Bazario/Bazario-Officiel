"""Build a vertical 1080x1920 clip from 16:9 highlight segments + overlay PNGs.
Usage:
  python3 build.py spec.json out.mp4            -> full render
  python3 build.py spec.json prev.png 1.5,6,14  -> preview frames (prev_1.png ...)
spec: {"src": path, "segs": [[a, b], ...], "ovl": dir with base.png + lab{i}.png (one per seg)}
"""
import json, os, subprocess, sys

spec = json.load(open(sys.argv[1]))
out = sys.argv[2]
times = [float(t) for t in sys.argv[3].split(",")] if len(sys.argv) > 3 else None
segs, src, ovl = spec["segs"], spec["src"], spec["ovl"]
VY = spec.get("vy", 640)

args = ["ffmpeg", "-v", "error", "-y"]
for a, b in segs:
    args += ["-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", src]
n = len(segs)
args += ["-i", f"{ovl}/base.png"]
for i in range(n):
    args += ["-i", f"{ovl}/lab{i}.png"]

f = []
for i, (a, b) in enumerate(segs):
    d = b - a
    f.append(f"[{i}:v]fps=30,setpts=PTS-STARTPTS,scale=1920:1080,format=yuv420p[v{i}]")
    f.append(f"[{i}:a]aresample=48000,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,"
             f"afade=t=out:st={d - 0.06:.3f}:d=0.06[a{i}]")
f.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
f.append("[vc]split=2[bgs][fgs]")
f.append("[bgs]crop=608:1080:656:0,scale=216:384,boxblur=8:2,scale=1080:1920,"
         "eq=brightness=-0.20:saturation=1.15[bg]")
f.append("[fgs]scale=1080:608:flags=lanczos[fg]")
f.append(f"[bg][fg]overlay=0:{VY}[x0]")
f.append(f"[x0][{n}:v]overlay=0:0[x1]")
t0, cur = 0.0, "x1"
for i, (a, b) in enumerate(segs):
    t1 = t0 + (b - a)
    nxt = f"y{i}"
    f.append(f"[{cur}][{n + 1 + i}:v]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[{nxt}]")
    cur, t0 = nxt, t1
total = t0

if times:
    sel = "+".join(f"eq(n\\,{round(t * 30)})" for t in times)
    f.append(f"[{cur}]select='{sel}',format=rgb24[vout]")
    f.append("[ac]anullsink")
    base = os.path.splitext(out)[0]
    args += ["-filter_complex", ";".join(f), "-map", "[vout]", "-fps_mode", "passthrough",
             f"{base}_%d.png"]
    subprocess.run(args, check=True)
    print("frames ok", total)
    sys.exit()

f.append(f"[{cur}]format=yuv420p[vout]")
f.append("[ac]loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[aout]")
tmp = out[:-4] + ".part.mp4"
args += ["-filter_complex", ";".join(f), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-profile:v", "high",
         "-pix_fmt", "yuv420p", "-r", "30", "-g", "60", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{total:.3f}", tmp]
subprocess.run(args, check=True)
os.replace(tmp, out)
print("ok", out, round(total, 2), "s")
