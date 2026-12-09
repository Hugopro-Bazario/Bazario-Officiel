"""Plein écran 9:16 qui suit l'action, à partir d'une vidéo 16:9 (1920x1080).

Pour chaque segment :
  1. coupes de plan (changement durable de l'image ; les flashs d'une image sont ignorés) ;
  2. où est l'action, image par image, en combinant :
       - le BALLON détecté (YOLOX, le plus fort),
       - le SUJET d'un gros plan (grande silhouette),
       - les JOUEURS sur le terrain (pas le public),
       - le MOUVEMENT des joueurs (flux optique, mouvement de caméra retiré),
       - un petit appel du centre (la réalisation TV garde l'action au milieu),
       - des repères manuels facultatifs (« keys ») si le contrôle visuel montre un raté ;
  3. trajet de caméra virtuelle lisse (Viterbi : max d'action, déplacement pénalisé, saut libre aux coupes) ;
  4. rendu 1080x1920 (recadrage sous-pixel, coup de zoom à la coupe, lente poussée).

Détecteur : YOLOX-S (OpenCV Zoo, licence Apache-2.0), fichier models/yolox_s.onnx, lu par cv2.dnn.
Test : python3 reframe.py src.mp4 a b sortie.mp4|- [planche.jpg]
"""
import os, subprocess, sys, urllib.request
import numpy as np
import cv2

FPS = 30
SW, SH = 1920, 1080            # source
OW, OH = 1080, 1920            # sortie
AW, AH = 480, 270              # analyse du mouvement
K = SW / AW
CW = SH * 9 / 16               # largeur gardée à zoom 1 (607,5 px source)
GRID = 16                      # pas des positions possibles (px source)
CENTERS = np.arange(CW / 2, SW - CW / 2 + 1e-6, GRID)
DET_EVERY = 3                  # détection 10 fois par seconde (le ballon va vite)
LEAD = 9                       # le cadre ANTICIPE l'action de 0,3 s (on voit le panier au moment où il est marqué)
HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.path.join(HERE, "models", "yolox_s.onnx")
MODEL_URL = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
             "object_detection_yolox/object_detection_yolox_2022nov.onnx")
W_BALL, W_SUBJ, W_PLAY, W_MOT, W_MID, W_KEY, W_PRO = 2.4, 1.3, 0.6, 0.5, 0.25, 3.0, 1.8


# ---------------------------------------------------------------- lecture
def _frames(src, a, d, w, h, fmt):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-t", f"{d:.3f}", "-i", src,
           "-vf", f"fps={FPS},scale={w}:{h}:flags=area" if (w, h) != (SW, SH) else f"fps={FPS}",
           "-f", "rawvideo", "-pix_fmt", fmt, "-"]
    return subprocess.Popen(cmd, stdout=subprocess.PIPE)


def read_gray(src, a, d):
    p = _frames(src, a, d, AW, AH, "gray")
    buf = p.stdout.read()
    p.wait()
    n = len(buf) // (AW * AH)
    return np.frombuffer(buf[:n * AW * AH], np.uint8).reshape(n, AH, AW)


def pro_path(vsrc, a, d, g):
    """Version VERTICALE fournie par la campagne (608x1080) = un recadrage de l'image TV.
    On retrouve, image par image, où elle cadre (centre en px source) : c'est l'avis d'un monteur."""
    vw, vh = 152, 270
    p = _frames(vsrc, a, d, vw, vh, "gray")
    buf = p.stdout.read(); p.wait()
    n = min(len(buf) // (vw * vh), len(g))
    v = np.frombuffer(buf[:n * vw * vh], np.uint8).reshape(n, vh, vw)
    xs = np.full(len(g), np.nan)
    for t in range(n):
        r = cv2.matchTemplate(g[t], v[t], cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if mx >= 0.80:
            xs[t] = (loc[0] + vw / 2) * K
    return xs


def iter_full(src, a, d):
    p = _frames(src, a, d, SW, SH, "bgr24")
    fs = SW * SH * 3
    while True:
        buf = p.stdout.read(fs)
        if len(buf) < fs:
            break
        yield np.frombuffer(buf, np.uint8).reshape(SH, SW, 3)
    p.wait()


# ---------------------------------------------------------------- coupes
def find_cuts(g):
    """Renvoie (coupes, images_flash). Coupe = changement qui dure ; flash = image isolée différente."""
    small = [cv2.GaussianBlur(cv2.resize(f, (120, 68), interpolation=cv2.INTER_AREA), (3, 3), 0) for f in g]
    hs = []
    for f in small:
        h = cv2.calcHist([f], [0], None, [32], [0, 256]); cv2.normalize(h, h, 1, 0, cv2.NORM_L1); hs.append(h)
    bh = lambda i, j: cv2.compareHist(hs[i], hs[j], cv2.HISTCMP_BHATTACHARYYA)
    n = len(g)
    cuts, flash = [], set()
    for i in range(1, n):
        d1 = bh(i - 1, i)
        if d1 < 0.18:
            continue
        # vraie coupe = le changement dure (on compare au-delà d'un flash de photographe, jusqu'à 4 images)
        lasting = bh(max(0, i - 2), min(n - 1, i + 4)) > 0.18 and bh(i - 1, min(n - 1, i + 6)) > 0.18
        if lasting:
            if not cuts or i - cuts[-1] > 6:
                cuts.append(i)
        else:
            flash.add(i)
    return cuts, flash


# ---------------------------------------------------------------- mouvement
def motion_profile(g, cuts, flash):
    n = len(g)
    ys, xs = np.mgrid[0:AH, 0:AW].astype(np.float32)
    mask = np.zeros((AH, AW), np.float32)
    mask[int(AH * 0.10):int(AH * 0.80), :] = 1.0
    cw = CW / K
    box = int(round(cw))
    c = CENTERS / K
    lo = np.clip(np.round(c - cw / 2).astype(int), 0, AW)
    hi = np.clip(lo + box, 0, AW)
    prof = np.zeros((n, len(c)), np.float32)
    energy = np.zeros(n, np.float32)
    valid = np.zeros(n, bool)
    grid = np.stack(np.meshgrid(np.arange(8, AW, 16), np.arange(8, AH, 16)), -1).reshape(-1, 2).astype(np.float32)
    gi = grid.astype(int)
    bad = set(cuts) | flash | {i + 1 for i in flash}
    for t in range(1, n):
        if t in bad:
            continue
        fl = cv2.calcOpticalFlowFarneback(g[t - 1], g[t], None, 0.5, 3, 15, 3, 5, 1.2, 0)
        dst = grid + fl[gi[:, 1], gi[:, 0]]
        M, _ = cv2.estimateAffinePartial2D(grid, dst, method=cv2.RANSAC, ransacReprojThreshold=1.0)
        if M is None:
            continue
        rx = fl[..., 0] - (M[0, 0] * xs + M[0, 1] * ys + M[0, 2] - xs)
        ry = fl[..., 1] - (M[1, 0] * xs + M[1, 1] * ys + M[1, 2] - ys)
        res = np.sqrt(rx * rx + ry * ry)
        if np.hypot(M[0, 2], M[1, 2]) > 1.5:        # incrustations fixes pendant un panoramique
            res[np.hypot(fl[..., 0], fl[..., 1]) < 0.35] = 0
        res = np.where(res > 0.9, res, 0) * mask
        cs = np.concatenate([[0], np.cumsum(res.sum(0))])
        prof[t] = cs[hi] - cs[lo]
        energy[t] = cs[-1]
        valid[t] = True
    # images sans mesure : on reprend la plus proche du même plan
    bounds = [0] + cuts + [n]
    for s, e in zip(bounds[:-1], bounds[1:]):
        ok = [t for t in range(s, e) if valid[t]]
        for t in range(s, e):
            if not valid[t] and ok:
                j = min(ok, key=lambda k: abs(k - t))
                prof[t], energy[t] = prof[j], energy[j]
    sm = np.zeros_like(prof)
    for s, e in zip(bounds[:-1], bounds[1:]):
        for t in range(s, e):
            sm[t] = prof[max(s, t - 4):min(e, t + 5)].mean(0)
    mx = sm.max(1, keepdims=True)
    ref = np.percentile(energy[energy > 0], 60) if np.any(energy > 0) else 1.0
    conf = np.clip(energy / (ref + 1e-6), 0, 1)[:, None]
    return np.where(mx > 0, sm / (mx + 1e-6), 0) * conf


# ---------------------------------------------------------------- détection
class Yolox:
    def __init__(self, path=MODEL, size=640):
        if not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True)
            urllib.request.urlretrieve(MODEL_URL, path)
        self.net = cv2.dnn.readNetFromONNX(path)
        self.size = size
        gr, st = [], []
        for s in (8, 16, 32):
            h = size // s
            xv, yv = np.meshgrid(np.arange(h), np.arange(h))
            gr.append(np.stack((xv, yv), 2).reshape(-1, 2)); st.append(np.full((h * h, 1), s))
        self.grid = np.concatenate(gr).astype(np.float32)
        self.stride = np.concatenate(st).astype(np.float32)

    def __call__(self, img, conf=0.25):
        h, w = img.shape[:2]
        r = min(self.size / h, self.size / w)
        pad = np.full((self.size, self.size, 3), 114, np.uint8)
        pad[:int(h * r), :int(w * r)] = cv2.resize(img, (int(w * r), int(h * r)))
        self.net.setInput(cv2.dnn.blobFromImage(pad))
        out = self.net.forward()[0]
        xy = (out[:, :2] + self.grid) * self.stride
        wh = np.exp(out[:, 2:4]) * self.stride
        sc = out[:, 4:5] * out[:, 5:]
        res = []
        for c in (0, 32):                      # 0 = personne, 32 = ballon
            s = sc[:, c]; k = s > conf
            if not k.any():
                continue
            b = np.concatenate([xy[k] - wh[k] / 2, wh[k]], 1) / r
            for i in np.array(cv2.dnn.NMSBoxes(b.tolist(), s[k].tolist(), conf, 0.45)).reshape(-1):
                res.append((c, float(s[k][i]), *map(float, b[i])))
        return res


def detect(model, fr):
    """Image entière ; si pas de gros plan, en plus 2 carrés (gauche, droite) pour les petits joueurs et le ballon."""
    out = model(fr)
    if max([o[5] for o in out if o[0] == 0] or [0]) < 0.45 * SH:
        for x0 in (0, SW - SH):
            out += [(c, s, x + x0, y, w, h) for c, s, x, y, w, h in model(fr[:, x0:x0 + SH])]
    fin = []
    for c in (0, 32):
        L = [o for o in out if o[0] == c]
        if L:
            keep = cv2.dnn.NMSBoxes([list(o[2:]) for o in L], [o[1] for o in L], 0.25, 0.5)
            fin += [L[i] for i in np.array(keep).reshape(-1)]
    return fin


def det_terms(dets, prev_subj=None):
    """Vecteurs (sur CENTERS) : ballon, sujet de gros plan, joueurs ; + position du sujet."""
    z = np.zeros(len(CENTERS), np.float32)
    ball, subj, play = z.copy(), z.copy(), z.copy()
    balls = [d for d in dets if d[0] == 32 and d[1] >= 0.35 and 0.05 * SH < d[3] + d[5] / 2 < 0.80 * SH]
    if balls:
        c, s, x, y, w, h = max(balls, key=lambda d: d[1])
        ball = np.exp(-0.5 * ((CENTERS - (x + w / 2)) / (CW * 0.22)) ** 2) * min(1.0, s / 0.5)
    pers = [d for d in dets if d[0] == 0]
    big = [d for d in pers if d[5] >= 0.62 * SH and d[4] < 0.6 * SW]
    bx = None
    if balls:
        b0 = max(balls, key=lambda d: d[1])
        if b0[1] >= 0.45:
            bx = b0[2] + b0[4] / 2
    sx = None
    if big:
        if prev_subj is not None:
            best = max(big, key=lambda d: d[4] * d[5] / (1 + abs(d[2] + d[4] / 2 - prev_subj) / 300))
        else:
            best = max(big, key=lambda d: d[4] * d[5])
        sx = best[2] + best[4] / 2
        subj = np.exp(-0.5 * ((CENTERS - sx) / (CW * 0.20)) ** 2)
    court = [d for d in pers if d not in big and 0.40 * SH < d[3] + d[5] < 0.98 * SH
             and 0.08 * SH <= d[5] < 0.62 * SH and d[3] + d[5] / 2 > 0.35 * SH]
    if court:
        cx = np.array([d[2] + d[4] / 2 for d in court]); wt = np.array([d[5] for d in court])
        inside = np.abs(CENTERS[:, None] - cx[None, :]) < CW / 2 - 20
        play = (inside * wt[None, :]).sum(1)
        play = play / (play.max() + 1e-6)
    return ball, subj, play, sx, bool(balls), bool(big), bx


# ---------------------------------------------------------------- trajet
def plan(n, cuts, mot, terms, keys, pro=None):
    bounds = [0] + cuts + [n]
    m = len(CENTERS)
    D = np.zeros((n, m), np.float32)
    dt = sorted(terms)
    for s, e in zip(bounds[:-1], bounds[1:]):     # interpolation des détections dans chaque plan
        pts = [t for t in dt if s <= t < e]
        for t in range(s, e):
            if not pts:
                continue
            lo = max([p for p in pts if p <= t], default=pts[0]); hi = min([p for p in pts if p >= t], default=pts[-1])
            f = 0 if hi == lo else (t - lo) / (hi - lo)
            D[t] = (1 - f) * terms[lo] + f * terms[hi]
    score = D + W_MOT * mot + W_MID * np.exp(-0.5 * ((CENTERS - SW / 2) / (SW * 0.22)) ** 2)[None, :]
    if pro is not None:                              # cadrage du monteur de la campagne (version verticale)
        ok = ~np.isnan(pro)
        score[ok] += W_PRO * np.exp(-0.5 * ((CENTERS[None, :] - pro[ok][:, None]) / (CW * 0.18)) ** 2)
    for (tk, xk) in keys or []:                     # repères manuels (secondes depuis le début du segment, 0..1)
        t0 = int(round(tk * FPS))
        for t in range(max(0, t0 - 12), min(n, t0 + 13)):
            score[t] += W_KEY * np.exp(-0.5 * ((CENTERS - xk * SW) / (CW * 0.2)) ** 2)
    idx = np.arange(m)
    pen = 0.012 * (idx[:, None] - idx[None, :]) ** 2
    pen[np.abs(idx[:, None] - idx[None, :]) > 3] = 1e9
    cutset = set(cuts)
    acc = score[0].copy()
    back = np.zeros((n, m), np.int32)
    for t in range(1, n):
        if t in cutset:
            j = int(acc.argmax()); back[t] = j; acc = acc[j] + score[t]
            continue
        tot = acc[None, :] - pen
        back[t] = tot.argmax(1)
        acc = tot.max(1) + score[t]
    path = np.zeros(n, int); path[-1] = int(acc.argmax())
    for t in range(n - 1, 0, -1):
        path[t - 1] = back[t, path[t]]
    x = CENTERS[path].astype(np.float64)
    out = x.copy()
    k = cv2.getGaussianKernel(25, 4).ravel()
    for s, e in zip(bounds[:-1], bounds[1:]):
        if e - s > 3:
            sm = np.convolve(np.pad(x[s:e], 12, mode="edge"), k, mode="same")[12:-12]
            # anticipation : le cadre part vers l'action 0,3 s avant (dans le même plan)
            out[s:e] = np.concatenate([sm[LEAD:], np.repeat(sm[-1:], min(LEAD, e - s))])[:e - s]
    return out


_MODEL = None
def analyze(src, a, b, keys=None, log=None, vsrc=None, voff=0.0):
    global _MODEL
    if _MODEL is None:
        _MODEL = Yolox()
    g = read_gray(src, a, b - a)
    n = len(g)
    cuts, flash = find_cuts(g)
    mot = motion_profile(g, cuts, flash)
    todo = set(range(0, n, DET_EVERY)) | set(cuts) | {n - 1}
    todo -= flash
    terms, info, prev = {}, {}, None
    for i, fr in enumerate(iter_full(src, a, b - a)):
        if i not in todo or i >= n:
            continue
        if i in cuts:
            prev = None
        ball, subj, play, sx, hb, hs, bx = det_terms(detect(_MODEL, fr), prev)
        prev = sx if sx is not None else prev
        terms[i] = W_BALL * ball + W_SUBJ * subj + W_PLAY * play
        info[i] = (hb, hs, bx)
    pro = pro_path(vsrc, a + voff, b - a, g) if vsrc else None  # voff : version verticale décalée (build.py)
    xs = plan(n, cuts, mot, terms, keys, pro)
    # contrôle : ballon bien visible détecté HORS du cadre gardé ?
    out_of_frame = []
    for i, (hb, hs, bx) in sorted(info.items()):
        if bx is None:
            continue
        x0, _, w, _ = crop_rect(xs[i], zoom_at(i, n))
        lo_ok = bx >= x0 + 25 or xs[i] <= CENTERS[0] + 1     # cadre déjà au bord : rien de mieux possible
        hi_ok = bx <= x0 + w - 25 or xs[i] >= CENTERS[-1] - 1
        if not (lo_ok and hi_ok):
            out_of_frame.append(i)
    if log is not None:
        log.update(cuts=cuts, flash=sorted(flash), ball=[i for i, v in info.items() if v[0]],
                   close=[i for i, v in info.items() if v[1]], out=out_of_frame,
                   balls={i: v[2] for i, v in info.items() if v[2] is not None},
                   pro=(int(np.sum(~np.isnan(pro))) if pro is not None else 0))
    return xs, cuts


# ---------------------------------------------------------------- rendu
def zoom_at(i, n, punch=True):
    """Coup de zoom 1,12 -> 1,00 en 7 images, puis lente poussée jusqu'à 1,05."""
    if not punch:
        return 1.0
    if i < 7:
        return 1.12 - 0.12 * i / 7
    return 1.0 + 0.05 * (i - 7) / max(1, n - 8)


def crop_rect(xc, z):
    w, h = CW / z, SH / z
    x0 = min(max(xc - w / 2, 0), SW - w)
    return x0, (SH - h) / 2, w, h


def render(src, a, b, xs, out, punch=True, crf=14):
    n = len(xs)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                            "-s", f"{OW}x{OH}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast",
                            "-crf", str(crf), "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    i = 0
    for fr in iter_full(src, a, b - a):
        x0, y0, w, h = crop_rect(xs[min(i, n - 1)], zoom_at(i, n, punch))
        s = OW / w
        M = np.array([[s, 0, -x0 * s], [0, s, -y0 * s]], np.float32)
        enc.stdin.write(cv2.warpAffine(fr, M, (OW, OH), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).tobytes())
        i += 1
    enc.stdin.close(); enc.wait()
    if enc.returncode:
        raise RuntimeError("encodage du segment raté")
    return i


def sheet(src, a, b, xs, cuts, path, cols=8, log=None):
    """Planche de contrôle : en haut l'image TV avec la fenêtre gardée (jaune) et le ballon détecté (rouge),
    en bas le rendu vertical. Les moments où le ballon sort du cadre sont ajoutés et marqués HORS CADRE."""
    n = len(xs)
    log = log or {}
    out_set = set(log.get("out", []))
    idx = set(np.linspace(0, n - 1, cols).round().astype(int).tolist()) | set(list(out_set)[:4])
    tops, bots = [], []
    for i, fr in enumerate(iter_full(src, a, b - a)):
        if i not in idx:
            continue
        x0, y0, w, h = crop_rect(xs[min(i, n - 1)], 1.0)
        v = cv2.resize(fr[int(y0):int(y0 + h), int(x0):int(x0 + w)], (216, 384))
        sm = cv2.resize(fr, (480, 270))
        cv2.rectangle(sm, (int(x0 / 4), 0), (int((x0 + w) / 4), 269), (0, 255, 255), 3)
        bx = log.get("balls", {}).get(i)
        if bx is not None:
            cv2.circle(sm, (int(bx / 4), 135), 9, (0, 0, 255), -1)
        cv2.putText(sm, f"{a + i / FPS:.2f}s" + (" HORS CADRE" if i in out_set else ""), (8, 28),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255) if i in out_set else (0, 255, 255), 2)
        tops.append(sm)
        bots.append(cv2.copyMakeBorder(v, 0, 0, 132, 132, cv2.BORDER_CONSTANT, value=(30, 30, 30)))
    cells = [np.vstack([t, bt]) for t, bt in zip(tops, bots)]       # grille de 5 colonnes, lisible
    while len(cells) % 5:
        cells.append(np.full_like(cells[0], 30))
    rows = [np.hstack(cells[i:i + 5]) for i in range(0, len(cells), 5)]
    cv2.imwrite(path, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 82])


if __name__ == "__main__":
    src, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    vsrc = sys.argv[6] if len(sys.argv) > 6 else None
    log = {}
    xs, cuts = analyze(src, a, b, log=log, vsrc=vsrc)
    print({k: [round(a + i / FPS, 2) for i in v] for k, v in log.items() if k not in ("balls", "pro")}, "| images calées sur la version verticale :", log.get("pro"))
    print("x:", np.round(xs[::15]).astype(int).tolist())
    if len(sys.argv) > 5:
        sheet(src, a, b, xs, cuts, sys.argv[5], log=log)
    if out != "-":
        print("images:", render(src, a, b, xs, out))
