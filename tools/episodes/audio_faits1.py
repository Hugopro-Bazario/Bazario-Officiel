#!/usr/bin/env python3
"""Bande-son originale (synthèse) calée sur la vidéo : mesure = 3 s, impacts à +1,5 s."""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
DUR = 20.4
N = int(DUR * SR)
rng = np.random.default_rng(42)
BUS = {k: np.zeros((N, 2)) for k in ("drums", "bass", "music", "fx", "rev")}
S16 = 0.15  # double croche
BAR = 2.4

HIT = BAR / 2                                  # l'impact tombe sur le 3e temps
STOPS = [2.4, 4.8, 7.2, 9.6, 12.0]             # débuts des arrêts courts
PROX_T0, PROX_HIT, OUTRO, FINAL = 14.4, 16.8, 18.0, 19.2
DROP_T = PROX_T0 + HIT                         # les percussions se taisent jusqu'au grand impact
E8 = BAR / 8                                   # croche


def put(bus, sig, t, gain=1.0, pan=0.0, rev=0.0):
    i = int(round(t * SR))
    if i >= N or i < 0:
        return
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    BUS[bus][i:i + len(sig), 0] += sig * gain * l
    BUS[bus][i:i + len(sig), 1] += sig * gain * r
    if rev > 0:
        BUS["rev"][i:i + len(sig), 0] += sig * gain * rev * l
        BUS["rev"][i:i + len(sig), 1] += sig * gain * rev * r


def tt(d):
    return np.arange(int(d * SR)) / SR


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def saw(f, d, nh=None, bright=1.0):
    t = tt(d)
    nh = nh or max(1, min(28, int(7000 / f)))
    out = np.zeros_like(t)
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * k * f * t) / k ** bright * (1 if k % 2 else -1)
    return out * 0.6


def fade(sig, a=0.004, r=0.01):
    n = len(sig); na, nr = int(a * SR), int(r * SR)
    env = np.ones(n)
    env[:na] = np.linspace(0, 1, na)
    env[n - nr:] *= np.linspace(1, 0, nr)
    return sig * env


def bp_noise(d, lo, hi, order=2):
    x = rng.standard_normal(int(d * SR))
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


def hp_noise(d, lo, order=2):
    x = rng.standard_normal(int(d * SR))
    sos = signal.butter(order, lo, btype="high", fs=SR, output="sos")
    return signal.sosfilt(sos, x)


# ---------- instruments ----------
def kick(amp=1.0):
    t = tt(0.42)
    f = 46 + 110 * np.exp(-t / 0.035)
    ph = 2 * np.pi * np.cumsum(f) / SR
    body = np.sin(ph) * np.exp(-t / 0.16)
    click = hp_noise(0.012, 2500) * np.exp(-tt(0.012) / 0.003) * 0.5
    body[: len(click)] += click
    return fade(np.tanh(body * 1.8) * amp, 0.001, 0.03)


def clap(amp=1.0):
    d = 0.32; t = tt(d)
    n = bp_noise(d, 900, 5200)
    env = np.zeros_like(t)
    for off in (0.0, 0.011, 0.023):
        m = t >= off
        env[m] += np.exp(-(t[m] - off) / 0.012) * 0.6
    env += np.exp(-t / 0.09) * (t > 0.03)
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.05) * 0.5
    return fade((n * env * 0.5 + body) * amp, 0.0005, 0.02)


def hat(d=0.05, amp=1.0):
    t = tt(d * 4)
    return fade(hp_noise(d * 4, 7500, 4) * np.exp(-t / d) * 0.35 * amp, 0.0005, 0.005)


def bass_note(f, d=0.36):
    t = tt(d)
    s = saw(f, d, nh=max(2, int(520 / f)), bright=1.15) + 0.8 * np.sin(2 * np.pi * f * t)
    env = np.minimum(1, t / 0.006) * np.exp(-t / 0.24)
    return fade(np.tanh(s * env * 1.3), 0.002, 0.03)


def pluck(f, d=0.5):
    t = tt(d)
    out = np.zeros_like(t)
    nh = max(1, min(22, int(6500 / f)))
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * k * f * t) / k * (1 if k % 2 else -1) * np.exp(-t * (5.0 + 1.6 * k))
    return fade(out * 0.7, 0.002, 0.02)


def pad(notes, d):
    t = tt(d); out = np.zeros((len(t), 2))
    for i, n in enumerate(notes):
        f = midi(n)
        for j, det in enumerate((-0.07, 0.06)):
            v = saw(f * 2 ** (det / 12), d, nh=7, bright=1.5)
            pan = (-0.6, 0.6)[j] * (1 if i % 2 else -1)
            out[:, 0] += v * np.cos((pan + 1) * np.pi / 4)
            out[:, 1] += v * np.sin((pan + 1) * np.pi / 4)
    env = np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.35)
    return out * env[:, None] * 0.16


def bell(f, d=1.1):
    t = tt(d)
    mod = np.sin(2 * np.pi * f * 2.01 * t) * 2.2 * np.exp(-t / 0.25)
    return fade(np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 0.33), 0.001, 0.05)


def boom(d=1.6, f0=95, f1=30, drive=2.2):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.11)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return fade(np.tanh(np.sin(ph) * drive) * np.exp(-t / (d / 3.2)), 0.001, 0.08)


def crash(d=1.6):
    t = tt(d)
    return fade(hp_noise(d, 3800, 2) * np.exp(-t / (d / 4.0)) * 0.5, 0.001, 0.1)


def whoosh(d=0.4, lo=500, hi=6000):
    t = tt(d)
    return fade(bp_noise(d, lo, hi) * (t / d) ** 2.6 * 0.5, 0.01, 0.012)


def riser(d, f0=180, f1=1500, noise=0.5):
    t = tt(d); x = t / d
    f = f0 * (f1 / f0) ** (x ** 1.6)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.35 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.16
    nz = np.zeros_like(t)
    edges = np.linspace(0, len(t), 9).astype(int)
    for i in range(8):                                   # bruit dont le filtre s'ouvre par paliers
        seg = hp_noise((edges[i + 1] - edges[i]) / SR + 0.01, 500 + 900 * i, 2)[: edges[i + 1] - edges[i]]
        nz[edges[i]:edges[i + 1]] = seg
    return fade((tone + nz * noise * 0.6) * x ** 2.2, 0.02, 0.006)


def tick(f):
    t = tt(0.014)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.004) * 0.6


# ---------- harmonie ----------
CH = {"Am": (45, [57, 60, 64]), "F": (41, [53, 57, 60]), "C": (48, [60, 64, 67]), "G": (43, [55, 59, 62])}
BARS = [(0.0, "Am"), (2.4, "Am"), (4.8, "F"), (7.2, "C"), (9.6, "G"), (12.0, "Am"), (14.4, "F"), (16.8, "Am"), (19.2, "Am")]
ARP = [0, 2, 4, 2, 5, 2, 4, 2, 0, 2, 4, 2, 5, 4, 2, 1]


def muted(t):
    return DROP_T - 1e-6 <= t < PROX_HIT - 1e-6


# ---------- arrangement ----------
kicks = []
for b, name in BARS:
    root, notes = CH[name]
    full = b >= STOPS[0] - 1e-6
    for step in ((0, 3, 10) if full else (0, 6)):
        t = b + step * S16
        if t >= FINAL + 0.05 or muted(t):
            continue
        kicks.append(t); put("drums", kick(), t, 0.95)
    tc = b + 8 * S16                                   # clap = impact visuel
    if tc < FINAL and not (DROP_T + 0.05 <= tc < PROX_HIT):
        put("drums", clap(), tc, 0.55, rev=0.35)
    for step in range(16):
        t = b + step * S16
        if t >= FINAL or muted(t):
            continue
        if step % 2 == 0 or step in (13, 15):
            put("drums", hat(0.03 if step % 4 else 0.045, 1.0 if step % 4 == 0 else 0.6), t, 0.5, pan=0.25 if step % 4 else -0.2)
    if full:
        for i in range(8):
            t = b + i * E8
            if t >= FINAL or muted(t):
                continue
            put("bass", bass_note(midi(root - 12), min(0.36, E8 * 1.1)), t, 0.55)
    d = min(BAR, DUR - b) if abs(b - PROX_T0) > 1e-6 else (PROX_HIT - PROX_T0) - 0.2
    i0 = int(b * SR); pd = pad(notes, d + (0.3 if abs(b - PROX_T0) > 1e-6 else 0))[: N - i0]
    BUS["music"][i0:i0 + len(pd)] += pd
    BUS["rev"][i0:i0 + len(pd)] += pd * 0.5
    for step in range(16):
        t = b + step * S16
        if t >= FINAL or muted(t):
            continue
        tones = notes + [n + 12 for n in notes]
        level = 0.14 if not full else (0.2 if b < PROX_HIT else 0.26)
        put("music", pluck(midi(tones[ARP[step]] + 12)), t, level, pan=(-0.5, 0.5)[step % 2], rev=0.5)

# accroche : impact d'ouverture, petite cloche quand « Réponse à la fin » apparaît
put("fx", boom(1.4, 90, 34), 0.0, 0.75, rev=0.2)
put("fx", crash(1.2), 0.0, 0.3, rev=0.4)
put("fx", bell(midi(81)), 0.75, 0.2, rev=0.6)

# arrêts : montée, tic-tac qui accélère, impact
BELLS = [81, 84, 88, 91, 93]
for k, t0 in enumerate(STOPS):
    put("fx", whoosh(0.3), t0 - 0.3, 0.55)
    put("fx", riser(HIT - 0.12, 200 + 30 * k, 1300 + 250 * k), t0 + 0.12, 0.3 + 0.03 * k)
    t = t0 + 0.14; gap = 0.075
    while t < t0 + HIT - 0.03:
        x = (t - t0) / HIT
        put("fx", tick(1800 + 2600 * x), t, 0.26, pan=np.sin(t * 37) * 0.5)
        gap = max(0.022, gap * 0.92); t += gap
    hit = t0 + HIT
    put("fx", boom(1.0, 105, 38, 2.0), hit, 0.62)
    put("fx", crash(0.9), hit, 0.26, rev=0.5)
    put("fx", bell(midi(BELLS[k])), hit, 0.3, rev=0.7)
    put("fx", bell(midi(BELLS[k] - 12)), hit, 0.16, rev=0.5)

# étoile : longue montée, roulement, silence, grand impact
put("fx", whoosh(0.3), PROX_T0 - 0.3, 0.55)
put("fx", riser(PROX_HIT - PROX_T0 - 0.26, 150, 2600, 0.7), PROX_T0 + 0.12, 0.42)
t = PROX_T0 + 0.14; gap = 0.1
while t < PROX_HIT - 0.16:
    x = (t - PROX_T0) / (PROX_HIT - PROX_T0)
    put("fx", tick(1500 + 3600 * x), t, 0.26, pan=np.sin(t * 37) * 0.5)
    gap = max(0.018, gap * 0.95); t += gap
t = DROP_T; gap = S16
while t < PROX_HIT - 0.17:
    x = (t - DROP_T) / (PROX_HIT - DROP_T)
    put("drums", clap(0.5 + 0.5 * x), t, 0.36 + 0.2 * x, rev=0.2)
    gap = max(0.045, gap * 0.88); t += gap
put("fx", boom(2.4, 130, 27, 2.8), PROX_HIT, 0.95, rev=0.25)
put("fx", crash(2.2), PROX_HIT, 0.5, rev=0.7)
for n in (57, 64, 69, 72, 76):
    put("music", saw(midi(n), 1.6, bright=1.1) * np.exp(-tt(1.6) / 0.5), PROX_HIT, 0.1, pan=(n % 5 - 2) / 3, rev=0.7)
put("fx", bell(midi(93)), PROX_HIT, 0.3, rev=0.8)
put("fx", bell(midi(81)), PROX_HIT, 0.22, rev=0.8)

# mélodie après le grand impact (jusqu'au dernier accord)
LEAD = [(76, E8), (81, E8), (79, E8), (76, E8), (72, E8), (74, E8), (76, 2 * E8)]
t = PROX_HIT
for n, d in LEAD:
    tv = tt(d + 0.25); f = midi(n) * (1 + 0.004 * np.sin(2 * np.pi * 5.5 * tv))
    ph = 2 * np.pi * np.cumsum(f) / SR
    v = (np.sin(ph) + 0.33 * np.sin(3 * ph) + 0.2 * np.sin(5 * ph)) * np.minimum(1, tv / 0.01) * np.exp(-tv / 0.3)
    put("music", fade(v, 0.004, 0.05), t, 0.17, pan=0.15, rev=0.7)
    t += d

# fin : la question de l'épisode suivant arrive en 3 coups, dernier accord à FINAL
put("fx", whoosh(0.3), OUTRO - 0.3, 0.5)
for dt, n in ((0.1, 84), (0.22, 88), (0.36, 91)):
    put("fx", bell(midi(n)), OUTRO + dt, 0.24, rev=0.7)
put("fx", boom(1.5, 95, 32, 2.2), FINAL, 0.8, rev=0.25)
put("fx", crash(1.4), FINAL, 0.32, rev=0.7)
put("drums", kick(), FINAL, 0.95); kicks.append(FINAL)
for n in (45, 57, 64, 69, 72):
    put("music", saw(midi(n), 1.4, bright=1.25) * np.exp(-tt(1.4) / 0.5), FINAL, 0.11, pan=(n % 5 - 2) / 3, rev=0.7)

# ---------- mixage ----------
tn = np.arange(N) / SR
duck = np.ones(N)
for tk in kicks:
    m = (tn >= tk) & (tn < tk + 0.45)
    duck[m] = np.minimum(duck[m], 1 - 0.55 * np.exp(-(tn[m] - tk) / 0.11))
for k in ("bass", "music"):
    BUS[k] *= duck[:, None]

# écho stéréo sur la musique
dl = int(1.5 * S16 * SR); echo = np.zeros_like(BUS["music"])
src = BUS["music"].copy()
for rep_i in range(1, 4):
    sh = dl * rep_i
    echo[sh:, 0] += src[:-sh, 1 if rep_i % 2 else 0] * 0.34 ** rep_i
    echo[sh:, 1] += src[:-sh, 0 if rep_i % 2 else 1] * 0.34 ** rep_i
BUS["music"] += echo * 0.8

# réverbération (bruit décroissant)
irn = int(1.5 * SR); ti = np.arange(irn) / SR
ir = rng.standard_normal((irn, 2)) * np.exp(-ti / 0.36)[:, None]
sos = signal.butter(2, [300, 7000], btype="band", fs=SR, output="sos")
ir = signal.sosfilt(sos, ir, axis=0); ir /= np.sqrt((ir ** 2).sum(axis=0))
wet = np.stack([signal.fftconvolve(BUS["rev"][:, c], ir[:, c])[:N] for c in range(2)], axis=1)

mix = BUS["drums"] * 0.95 + BUS["bass"] * 0.9 + BUS["music"] * 1.0 + BUS["fx"] * 0.95 + wet * 0.22
# court silence dramatique avant le grand impact
i1, i2 = int((PROX_HIT - 0.15) * SR), int(PROX_HIT * SR)
mix[i1:i2] *= np.linspace(1, 0, i2 - i1)[:, None] ** 2
# filtre passe-haut de sécurité + limiteur doux
sos = signal.butter(2, 28, btype="high", fs=SR, output="sos")
mix = signal.sosfilt(sos, mix, axis=0)
raw_peak = np.abs(mix).max(); p999 = np.percentile(np.abs(mix), 99.9)
mix = mix * (0.92 / p999)                      # seuls les plus gros impacts touchent le limiteur
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
print(f"brut: pic={raw_peak:.2f}  p99.9={p999:.2f}")
# fondu final (boucle propre)
nf = int(0.5 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 1.5
mix[: int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))[:, None]
peak = np.abs(mix).max(); mix = mix / peak * 10 ** (-1.5 / 20)
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
rms = np.sqrt((mix ** 2).mean())
win = int(0.5 * SR)
env = [20 * np.log10(np.sqrt((mix[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, N - win + 1, win)]
print("RMS par 0,5 s:", " ".join(f"{e:.0f}" for e in env))
print(f"ok {sys.argv[1]}  durée={N / SR:.2f}s  pic={20 * np.log10(np.abs(mix).max()):.1f} dBFS  rms={20 * np.log10(rms):.1f} dBFS")
