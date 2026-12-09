#!/usr/bin/env python3
"""Filme la page d'animation.
  render.py preview <html> <outdir> t1 t2 ...      -> images JPEG pleine taille
  render.py full    <html> <outdir> [workers]      -> un fichier .mp4 par scène, puis concat
"""
import asyncio, base64, pathlib, subprocess, sys, os, time
from playwright.async_api import async_playwright

FPS = 30
SCENES = []  # lues dans la page (window.META.scenes)
ENC = ["-c:v", "libx264", "-preset", "medium", "-crf", "18",   # 09/12/2026 : 22 -> 18, texte plus net après TikTok
       "-pix_fmt", "yuv420p", "-r", str(FPS),
       "-g", "30", "-video_track_timescale", "15360", "-movflags", "+faststart"]


async def open_page(pw, html):
    args = ["--disable-gpu", "--font-render-hinting=none"]
    try:
        b = await pw.chromium.launch(args=args)
    except Exception:  # navigateur fourni avec la machine, si celui de Playwright manque
        import glob
        cands = sorted(glob.glob("/opt/pw-browsers/chromium-*/chrome-linux64/chrome"), reverse=True) + ["/usr/bin/google-chrome", "/usr/bin/chromium"]
        exe = next(c for c in cands if os.path.exists(c))
        b = await pw.chromium.launch(executable_path=exe, args=args + ["--no-sandbox"])
    pg = await b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    await pg.goto(pathlib.Path(html).resolve().as_uri())
    await pg.evaluate("""async () => { await document.fonts.load('400 100px "Anton"'); await document.fonts.load('600 40px "Space Grotesk"');
        await document.fonts.load('500 40px "Space Grotesk"'); await document.fonts.load('700 40px "Space Grotesk"'); await document.fonts.ready; }""")
    ok = await pg.evaluate("document.fonts.check('400 100px \"Anton\"') && document.fonts.check('600 40px \"Space Grotesk\"')")
    assert ok, "polices non chargées"
    return b, pg


async def avatar(html, out):
    async with async_playwright() as pw:
        b, pg = await open_page(pw, html)
        pathlib.Path(out).write_bytes(base64.b64decode(await pg.evaluate("window.avatarPNG()")))
        await b.close()
        print("photo", out)


async def preview(html, outdir, times):
    async with async_playwright() as pw:
        b, pg = await open_page(pw, html)
        for t in times:
            data = await pg.evaluate(f"window.frameJPEG({t})")
            p = pathlib.Path(outdir) / f"prev_{t:06.2f}.jpg"
            p.write_bytes(base64.b64decode(data))
            print("image", p)
        await b.close()


async def render_scene(pw, html, outdir, name, t0, t1):
    b, pg = await open_page(pw, html)
    tmp = pathlib.Path(outdir) / f"{name}.tmp.mp4"
    final = pathlib.Path(outdir) / f"{name}.mp4"
    n = round((t1 - t0) * FPS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           *ENC, str(tmp)], stdin=subprocess.PIPE)
    for i in range(n):
        t = t0 + i / FPS
        data = await pg.evaluate(f"window.frameJPEG({t:.6f})")
        ff.stdin.write(base64.b64decode(data))
    ff.stdin.close()
    rc = ff.wait()
    await b.close()
    if rc != 0:
        raise RuntimeError(f"ffmpeg a échoué pour {name}")
    os.replace(tmp, final)
    print("scène", name, n, "images")
    return final


async def full(html, outdir, workers, only=None):
    t_start = time.time()
    sem = asyncio.Semaphore(workers)
    async with async_playwright() as pw:
        b0, pg0 = await open_page(pw, html)
        SCENES[:] = [tuple(x) for x in await pg0.evaluate("window.META.scenes")]
        await b0.close()
        async def job(sc):
            async with sem:
                return await render_scene(pw, html, outdir, *sc)
        await asyncio.gather(*[job(sc) for sc in SCENES if not only or sc[0] in only])
    files = [pathlib.Path(outdir) / f"{sc[0]}.mp4" for sc in SCENES]
    assert all(f.exists() for f in files), "scène manquante"
    lst = pathlib.Path(outdir) / "list.txt"
    lst.write_text("".join(f"file '{f.name}'\n" for f in files))
    tmp = pathlib.Path(outdir) / "video_muette.tmp.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(tmp)], check=True)
    os.replace(tmp, pathlib.Path(outdir) / "video_muette.mp4")
    print("rendu terminé en", round(time.time() - t_start), "s")


if __name__ == "__main__":
    mode, html, outdir = sys.argv[1], sys.argv[2], sys.argv[3]
    if mode != "avatar":
        pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
    if mode == "avatar":
        asyncio.run(avatar(html, outdir))
        sys.exit(0)
    if mode == "preview":
        asyncio.run(preview(html, outdir, [float(x) for x in sys.argv[4:]]))
    else:
        asyncio.run(full(html, outdir, int(sys.argv[4]) if len(sys.argv) > 4 else 2, set(sys.argv[5:]) or None))
