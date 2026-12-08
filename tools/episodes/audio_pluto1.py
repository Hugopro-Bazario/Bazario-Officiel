#!/usr/bin/env python3
"""Bande-son originale (synthèse) de « Pluton veut être sur la photo » : 120 battements par minute, bruitages calés sur l'image."""
import sys, numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
DUR = 24.0
N = int(DUR * SR)
rng = np.random.default_rng(7)
BUS = {k: np.zeros((N, 2)) for k in ("drums", "bass", "music", "fx", "rev")}
E8 = 0.25                                       # croche
DRIVE = float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
# mêmes repères que l'animation (pluto1.js)
T = dict(pull=0.5, dash=2.1, in1=2.45, bump1=3.0, land1=3.75, sad1=4.5, idea=5.25, exit1=5.6, in2=6.25, pose2=7.25, slip=8.5, must=9.0, flick=10.25, land2=11.0,
         sad2=11.5, spark=12.75, heart=13.5, notice=14.5, boss=15.25, ok=16.0, hop=16.25, in3=17.25, flash=19.0, pola=19.1, nine=19.5, push=20.5, strike=20.75, eight=21.25, freeze=22.25, pill=22.75)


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
    n = len(sig); na, nr = max(1, int(a * SR)), max(1, int(r * SR))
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


def sweep(f, t):                                 # phase d'une fréquence qui varie
    return 2 * np.pi * np.cumsum(f) / SR


# ---------- instruments ----------
def kick(amp=1.0):
    t = tt(0.42)
    f = 46 + 110 * np.exp(-t / 0.035)
    body = np.sin(sweep(f, t)) * np.exp(-t / 0.16)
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


def pluck(f, d=0.5):
    t = tt(d)
    out = np.zeros_like(t)
    nh = max(1, min(22, int(6500 / f)))
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * k * f * t) / k * (1 if k % 2 else -1) * np.exp(-t * (5.0 + 1.6 * k))
    return fade(out * 0.7, 0.002, 0.02)


def pizz(f, d=0.42):                             # contrebasse pincée
    t = tt(d); out = np.zeros_like(t)
    nh = max(2, min(14, int(3600 / f)))
    for k in range(1, nh + 1):
        out += np.sin(2 * np.pi * k * f * t) / k ** 1.2 * np.exp(-t * (6.5 + 2.4 * k))
    return fade(np.tanh(out * 1.5) * 0.8, 0.002, 0.03)


def marimba(f, d=0.5):
    t = tt(d)
    out = np.sin(2 * np.pi * f * t) * np.exp(-t / 0.17) + 0.35 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / 0.035) + 0.12 * np.sin(2 * np.pi * 10 * f * t) * np.exp(-t / 0.012)
    return fade(out * 0.7, 0.001, 0.03)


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


def put_pad(notes, t0, d, gain=1.0, rev=0.5):
    i0 = int(t0 * SR); pd = pad(notes, d)[: N - i0] * gain
    BUS["music"][i0:i0 + len(pd)] += pd
    BUS["rev"][i0:i0 + len(pd)] += pd * rev


def bell(f, d=1.1):
    t = tt(d)
    mod = np.sin(2 * np.pi * f * 2.01 * t) * 2.2 * np.exp(-t / 0.25)
    return fade(np.sin(2 * np.pi * f * t + mod) * np.exp(-t / 0.33), 0.001, 0.05)


def boom(d=1.6, f0=95, f1=30, drive=2.2):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t / 0.11)
    return fade(np.tanh(np.sin(sweep(f, t)) * drive) * np.exp(-t / (d / 3.2)), 0.001, 0.08)


def crash(d=1.6):
    t = tt(d)
    return fade(hp_noise(d, 3800, 2) * np.exp(-t / (d / 4.0)) * 0.5, 0.001, 0.1)


def whoosh(d=0.4, lo=500, hi=6000):
    t = tt(d)
    return fade(bp_noise(d, lo, hi) * (t / d) ** 2.6 * 0.5, 0.01, 0.012)


def tick(f):
    t = tt(0.014)
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.004) * 0.6


def beep(f, d=0.11):                             # minuteur de l'appareil photo
    t = tt(d)
    return fade(np.sin(2 * np.pi * f * t) * 0.5 + 0.18 * np.sin(2 * np.pi * 2 * f * t), 0.003, 0.02)


def boing(f0=260, f1=520, d=0.26):               # ressort
    t = tt(d); x = t / d
    f = f0 + (f1 - f0) * x ** 0.7 + 28 * np.sin(2 * np.pi * 22 * t) * (1 - x)
    ph = sweep(f, t)
    return fade((np.sin(ph) + 0.3 * np.sin(2 * ph)) * np.exp(-t / (d * 0.6)) * 0.7, 0.002, 0.02)


def slide(f0, f1, d, vib=0.0):                   # sifflet à coulisse
    t = tt(d); x = t / d
    f = f0 * (f1 / f0) ** x * (1 + vib * np.sin(2 * np.pi * 6.5 * t))
    ph = sweep(f, t)
    env = np.minimum(1, t / 0.02) * np.minimum(1, (d - t) / 0.05)
    return (np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)) * env * 0.55


def buzzer(d=0.34):                              # raté
    t = tt(d); s = np.sign(np.sin(2 * np.pi * 155 * t)) * 0.5 + np.sign(np.sin(2 * np.pi * 116 * t)) * 0.4
    sos = signal.butter(2, 1700, btype="low", fs=SR, output="sos"); s = signal.sosfilt(sos, s)
    gate = ((t < 0.13) | (t > 0.17)).astype(float)
    return fade(s * gate * 0.6, 0.004, 0.03)


def pop_s(f=520, d=0.09):
    t = tt(d); fr = f * (1 + 1.4 * np.exp(-t / 0.012))
    return fade(np.sin(sweep(fr, t)) * np.exp(-t / 0.03), 0.001, 0.01)


def bonk():                                      # coup creux
    t = tt(0.22); w = np.sin(2 * np.pi * 640 * t) * np.exp(-t / 0.03) + 0.6 * np.sin(2 * np.pi * 1010 * t) * np.exp(-t / 0.018)
    return fade(w * 0.7, 0.0005, 0.02)


def tweet(d=0.6):                                # petits oiseaux du vertige
    t = tt(d); f = 2300 + 500 * np.sign(np.sin(2 * np.pi * 9 * t)) + 150 * np.sin(2 * np.pi * 31 * t)
    gate = (np.sin(2 * np.pi * 9 * t) > -0.3).astype(float)
    return fade(np.sin(sweep(f, t)) * gate * 0.22 * np.minimum(1, (d - t) / 0.2), 0.005, 0.03)


def wah(f, d=0.5):                               # trompette bouchée triste
    t = tt(d); fr = f * (1 - 0.035 * (t / d)) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * t)); ph = sweep(fr, t)
    s = np.zeros_like(t)
    for k in range(1, 9):
        s += np.sin(k * ph) / k
    sos = signal.butter(2, [450, 1500], btype="band", fs=SR, output="sos"); s = signal.sosfilt(sos, s)
    return fade(s * np.minimum(1, t / 0.04) * np.exp(-t / (d * 0.9)) * 1.6, 0.005, 0.05)


def flute(f, d):
    t = tt(d); fr = f * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 0.2)); ph = sweep(fr, t)
    env = np.minimum(1, t / 0.06) * np.minimum(1, (d - t) / 0.14)
    return (np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + bp_noise(d, 1500, 5000) * 0.03) * env * 0.6


def heartbeat(amp=1.0):
    t = tt(0.42); a = np.sin(2 * np.pi * 58 * t) * np.exp(-t / 0.05)
    b = np.zeros_like(t); m = t >= 0.17; b[m] = np.sin(2 * np.pi * 50 * (t[m] - 0.17)) * np.exp(-(t[m] - 0.17) / 0.045) * 0.7
    return fade(np.tanh((a + b) * 2.0) * amp, 0.002, 0.03)


def shutter():
    a = hp_noise(0.03, 2000) * np.exp(-tt(0.03) / 0.006)
    b = hp_noise(0.05, 1200) * np.exp(-tt(0.05) / 0.012)
    out = np.zeros(int(0.16 * SR)); out[:len(a)] += a; i = int(0.07 * SR); out[i:i + len(b)] += b * 0.9
    return out * 0.8


def clatter():
    out = np.zeros(int(0.5 * SR))
    for k, (dt, fq) in enumerate(((0.0, 1900), (0.07, 2400), (0.13, 1700), (0.2, 2700), (0.26, 2100))):
        tk = tt(0.09); s = (np.sin(2 * np.pi * fq * tk) + 0.5 * np.sin(2 * np.pi * fq * 1.52 * tk)) * np.exp(-tk / 0.02) * (0.8 ** k)
        i = int(dt * SR); out[i:i + len(s)] += s
    return out * 0.35


def tapestop(d=0.45):                            # la musique déraille
    t = tt(d); x = t / d; f = 420 * (1 - x) ** 2 + 40
    ph = sweep(f, t); s = np.zeros_like(t)
    for k in range(1, 7):
        s += np.sin(k * ph) / k
    return fade(s * (1 - x) ** 0.5 * 0.5, 0.003, 0.03)


def stab(notes, d=0.9, bright=1.1):              # accord cuivré
    t = tt(d); out = np.zeros_like(t)
    for n in notes:
        out += saw(midi(n), d, bright=bright)
    return fade(out * np.minimum(1, t / 0.012) * np.exp(-t / (d * 0.45)) * 0.3, 0.002, 0.06)


def roll(d, f=65, rate=13):                      # roulement de timbale qui monte
    t = tt(d); x = t / d
    s = np.sin(2 * np.pi * f * t) * (0.55 + 0.45 * np.sin(2 * np.pi * rate * t)) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * rate * t + 1))
    return fade(s * x ** 1.5 * 0.8, 0.02, 0.03)


def growl(d=0.3, f=70):
    t = tt(d); s = saw(f, d, nh=12, bright=1.0) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return fade(s * np.minimum(1, t / 0.03) * np.exp(-t / (d * 0.7)) * 0.7, 0.005, 0.03)


# ---------- la musique : « oum-pa » joyeux ----------
kicks = []
C, G, F = (48, [60, 64, 67]), (43, [59, 62, 67]), (41, [57, 60, 65])


def groove(t0, t1, chord, drums="light", level=1.0):
    root, notes = chord
    for k in range(int(round(t0 / E8)), int(round(t1 / E8))):
        t = k * E8
        if k % 2 == 0:
            b = (k // 2) % 4
            put("bass", pizz(midi(root if b % 2 == 0 else root - 5)), t, 0.62 * level)
            if b % 2 == 0:
                kicks.append(t); put("drums", kick(0.8 if drums == "light" else 1.0), t, 0.55 if drums == "light" else 0.85)
            elif drums == "full":
                put("drums", clap(), t, 0.42, rev=0.3)
        else:
            for j, n in enumerate(notes):
                put("music", pluck(midi(n), 0.3), t, 0.1 * level, pan=(j - 1) * 0.45, rev=0.35)
        put("drums", hat(0.028 if k % 2 else 0.04, 0.7 if k % 2 else 1.0), t, 0.28 if drums == "light" else 0.4, pan=0.2 if k % 2 else -0.2)


def melody(t0, notes, gain=0.3):
    for i, n in enumerate(notes):
        if n:
            put("music", marimba(midi(n)), t0 + i * E8, gain, pan=(-0.3, 0.3)[i % 2], rev=0.45)


# 0 → 3 s : la famille pose, Pluton veut entrer
groove(0.0, 2.0, C); groove(2.0, 3.0, G)
melody(0.0, [64, 67, 72, 67, 64, 67, 72, 76, 74, 71, 67, 62], 0.26)
put("fx", pop_s(700), 0.0, 0.4)
put("fx", boing(300, 520, 0.22), 0.1, 0.22)
put("fx", whoosh(0.4, 400, 5000), T["pull"], 0.4)
for t0, f in ((1.0, 880), (1.5, 880), (2.0, 1175)):
    put("fx", beep(f, 0.16 if f > 1000 else 0.11), t0, 0.34)
for t0 in (1.0, 1.5):
    put("fx", boing(280, 480, 0.2), t0, 0.14, pan=0.4)
put("fx", slide(500, 1600, 0.3), T["dash"], 0.26); put("fx", whoosh(0.3), T["dash"], 0.3)
put("fx", pop_s(520), T["in1"], 0.5); put("fx", boom(0.3, 110, 50, 1.6), T["in1"], 0.25)
put("fx", growl(0.3), 2.6, 0.3, pan=0.2)
# 3 s : Mars le pousse dehors
put("fx", bonk(), T["bump1"], 0.8); put("drums", clap(), T["bump1"], 0.6, rev=0.3); put("fx", boom(0.5, 120, 45, 1.8), T["bump1"], 0.6)
put("fx", slide(1300, 300, 0.7), T["bump1"] + 0.02, 0.26, pan=0.3)
put("fx", buzzer(), T["bump1"] + 0.25, 0.42)
put("fx", boom(0.5, 120, 45, 1.8), T["land1"], 0.7); put("fx", tweet(0.6), T["land1"] + 0.1, 0.5)
put("fx", wah(midi(63), 0.25), T["sad1"], 0.5, rev=0.3); put("fx", wah(midi(62), 0.45), T["sad1"] + 0.25, 0.5, rev=0.3)
# 5,25 s : une idée
put("fx", bell(midi(96), 0.8), T["idea"], 0.3, rev=0.6); put("fx", bell(midi(91), 0.8), T["idea"], 0.18, rev=0.6)
put("fx", slide(400, 1500, 0.3), T["exit1"], 0.24); put("fx", whoosh(0.3), T["exit1"] - 0.05, 0.3)
# 5,75 → 8,5 s : à pas de loup
SNEAK = [48, 51, 52, 55, 57, 55, 52, 51]
for k in range(23, 34):
    t = k * E8
    put("bass", pizz(midi(SNEAK[(k - 23) % 8]), 0.3), t, 0.55)
    if k % 2:
        put("drums", hat(0.02, 0.7), t, 0.3, pan=0.25)
for i, n in enumerate((72, 75, 76, 79, 84)):
    put("music", marimba(midi(n)), T["in2"] + i * E8, 0.3, rev=0.4)
for t0 in (7.5, 8.0):
    put("fx", beep(880), t0, 0.34)
# 8,5 s : le déguisement tombe
put("fx", slide(1500, 350, 0.65), T["slip"], 0.3, pan=0.3)
put("fx", clatter(), 9.2, 0.5, pan=0.3, rev=0.3)
put("fx", pop_s(900, 0.07), T["must"], 0.35); put("fx", slide(1100, 520, 0.55), T["must"] + 0.03, 0.13, pan=0.3)
put("fx", pop_s(380), T["must"] + 0.6, 0.45, pan=0.3); put("fx", boing(300, 380, 0.2), T["must"] + 0.62, 0.2, pan=0.3)
put("fx", roll(0.82, 65), 9.4, 0.42)
put("fx", whoosh(0.12), T["flick"] - 0.12, 0.4)
put("fx", bonk(), T["flick"], 0.85); put("drums", clap(), T["flick"], 0.7, rev=0.3); put("fx", boom(0.6, 120, 45, 2.0), T["flick"], 0.7)
put("fx", boing(520, 180, 0.35), T["flick"], 0.4); put("fx", slide(1400, 300, 0.68), T["flick"] + 0.05, 0.24, pan=0.3)
put("fx", buzzer(), T["flick"] + 0.25, 0.42)
put("fx", boom(0.5, 120, 45, 1.8), T["land2"], 0.7); put("fx", tweet(0.4), T["land2"] + 0.08, 0.45)
# 11,5 s : tout seul
put_pad([57, 60, 64], 11.4, 1.7, 0.8)
for t0, n, d in ((11.5, 76, 0.5), (12.0, 72, 0.5), (12.5, 69, 0.65)):
    put("music", flute(midi(n), d), t0, 0.2, rev=0.7)
# 12,75 s : la larme touche son cœur
put("fx", bell(midi(100), 0.6), T["spark"], 0.24, rev=0.8)
for i, n in enumerate((91, 96, 100, 103)):
    put("fx", bell(midi(n), 0.7), T["spark"] + 0.08 + i * 0.1, 0.13, pan=(-0.4, 0.4)[i % 2], rev=0.8)
# 13,5 s : le cœur s'allume
for t0, a in ((13.5, 0.8), (14.0, 0.8), (14.5, 0.6), (15.0, 0.45)):
    put("fx", heartbeat(), t0, a)
put_pad([53, 57, 60, 65], 13.45, 1.25, 0.9)
for t0, n, a in ((13.5, 84, 0.26), (13.75, 88, 0.22), (14.0, 91, 0.22), (14.25, 96, 0.2)):
    put("fx", bell(midi(n)), t0, a, rev=0.8)
put("fx", whoosh(0.4), 14.4, 0.3)
put_pad([48, 55, 60, 64, 67], 14.5, 1.75, 0.9); put("fx", bell(midi(96)), T["notice"], 0.16, rev=0.8)
# 15,25 s : Jupiter réfléchit
for i in range(6):
    put("fx", tick(1900), T["boss"] + i * 0.125, 0.24, pan=(-0.4, 0.4)[i % 2])
put("fx", roll(0.72, 55, 11), T["boss"] + 0.02, 0.34)
# 16 s : oui !
for dt, n, a in ((0.0, 79, 0.3), (0.12, 84, 0.34), (0.24, 88, 0.3)):
    put("fx", bell(midi(n)), T["ok"] + dt, a, rev=0.7)
put("fx", crash(1.0), T["ok"], 0.14, rev=0.5)
groove(16.0, 18.0, C, "full"); groove(18.0, 19.0, G, "full")
melody(16.0, [76, 79, 84, 79, 76, 79, 84, 88, 86, 83, 86, 91], 0.3)
for i, (f0, f1) in enumerate(((260, 520), (330, 660), (390, 780))):
    put("fx", boing(f0, f1), T["hop"] + i / 3, 0.3, pan=0.3 - 0.2 * i)
put("fx", pop_s(600), T["in3"], 0.5); put("fx", boom(0.3, 110, 50, 1.6), T["in3"], 0.3)
for t0, f in ((17.5, 880), (18.0, 880), (18.5, 1175)):
    put("fx", beep(f, 0.16 if f > 1000 else 0.11), t0, 0.34)
put("fx", whoosh(0.25), 18.75, 0.4)
# 19 s : la photo
put("fx", shutter(), T["flash"], 0.9); put("fx", crash(1.4), T["flash"], 0.4, rev=0.6); put("fx", boom(0.9, 100, 40, 2.0), T["flash"], 0.5)
put("music", stab([48, 55, 60, 64, 67, 72], 1.2), T["flash"], 0.5, rev=0.6); put("fx", bell(midi(96)), T["flash"], 0.26, rev=0.8)
groove(19.5, 20.0, C, "full"); groove(20.0, 20.75, F, "full")
melody(19.25, [84, 88, 91, 93, 91, 89], 0.3)
put("fx", bell(midi(96), 0.8), T["nine"], 0.26, rev=0.7); put("fx", bell(midi(100), 0.8), T["nine"] + 0.08, 0.2, rev=0.7)
put("fx", whoosh(0.3), T["push"] - 0.05, 0.3)
# 20,75 s : la musique déraille, le 9 est barré
put("fx", tapestop(), T["strike"], 0.5)
sc = bp_noise(0.12, 800, 3200) * np.exp(-tt(0.12) / 0.04)
for dt in (0.0, 0.16, 0.32):
    put("fx", sc, T["strike"] + dt, 0.28, pan=0.2)
# 21,25 s : 8. Pluton s'efface
put("fx", boom(1.6, 80, 28, 2.4), T["eight"], 0.75, rev=0.3); put("fx", tick(700), T["eight"], 0.4)
put_pad([38, 45, 50, 53, 56], 21.25, 2.7, 1.0, rev=0.7)
put("fx", slide(990, 660, 0.9, vib=0.012), 21.32, 0.12, rev=0.9)
for t0 in (21.35, 21.68, 21.98):
    put("fx", heartbeat(), t0, 0.7)
# 22,25 s : à suivre…
put("music", stab([38, 50, 53, 57, 62], 0.45, 1.0), T["freeze"], 0.55, rev=0.4); put("fx", boom(0.7, 110, 40, 2.0), T["freeze"], 0.6)
put("music", stab([39, 51, 54, 58, 63], 1.3, 1.0), T["freeze"] + 0.25, 0.65, rev=0.6); put("fx", boom(1.5, 95, 30, 2.4), T["freeze"] + 0.25, 0.75, rev=0.3)
put("fx", crash(1.5), T["freeze"] + 0.25, 0.3, rev=0.7)
put("fx", pop_s(880), T["pill"], 0.3); put("fx", bell(midi(93), 0.6), T["pill"], 0.16, rev=0.7)

# ---------- mixage ----------
tn = np.arange(N) / SR
# la musique s'arrête net quand le 9 est barré
cut = np.clip((T["strike"] + 0.03 - tn) / 0.03, 0, 1) + (tn >= T["eight"] - 0.01)
for k in ("drums", "bass", "music"):
    BUS[k] *= np.clip(cut, 0, 1)[:, None]
duck = np.ones(N)
for tk in kicks:
    m = (tn >= tk) & (tn < tk + 0.45)
    duck[m] = np.minimum(duck[m], 1 - 0.45 * np.exp(-(tn[m] - tk) / 0.11))
for k in ("bass", "music"):
    BUS[k] *= duck[:, None]

dl = int(0.375 * SR); echo = np.zeros_like(BUS["music"])           # écho stéréo (croche pointée)
src = BUS["music"].copy(); src[tn >= T["strike"]] = 0
for rep_i in range(1, 3):
    sh = dl * rep_i
    echo[sh:, 0] += src[:-sh, 1 if rep_i % 2 else 0] * 0.28 ** rep_i
    echo[sh:, 1] += src[:-sh, 0 if rep_i % 2 else 1] * 0.28 ** rep_i
BUS["music"] += echo * 0.7

irn = int(1.5 * SR); ti = np.arange(irn) / SR                       # réverbération
ir = rng.standard_normal((irn, 2)) * np.exp(-ti / 0.36)[:, None]
sos = signal.butter(2, [300, 7000], btype="band", fs=SR, output="sos")
ir = signal.sosfilt(sos, ir, axis=0); ir /= np.sqrt((ir ** 2).sum(axis=0))
wet = np.stack([signal.fftconvolve(BUS["rev"][:, c], ir[:, c])[:N] for c in range(2)], axis=1)

mix = BUS["drums"] * 0.9 + BUS["bass"] * 0.95 + BUS["music"] * 1.0 + BUS["fx"] * 1.0 + wet * 0.22
sos = signal.butter(2, 28, btype="high", fs=SR, output="sos")
mix = signal.sosfilt(sos, mix, axis=0)
raw_peak = np.abs(mix).max(); p999 = np.percentile(np.abs(mix), 99.9)
mix = mix * (0.92 / p999) * DRIVE              # seuls les plus gros coups touchent le limiteur
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
print(f"brut: pic={raw_peak:.2f}  p99.9={p999:.2f}  gain x{DRIVE}")
nf = int(0.35 * SR); mix[-nf:] *= np.linspace(1, 0, nf)[:, None] ** 1.5
mix[: int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))[:, None]
sos = signal.butter(4, 15500, btype="low", fs=SR, output="sos"); mix = signal.sosfiltfilt(sos, mix, axis=0)
tp = np.abs(signal.resample_poly(mix, 4, 1, axis=0)).max()          # crête réelle (entre les échantillons)
mix = mix / tp * 10 ** (-1.6 / 20)
wavfile.write(sys.argv[1], SR, (mix * 32767).astype(np.int16))
win = int(0.5 * SR)
env = [20 * np.log10(np.sqrt((mix[i:i + win] ** 2).mean()) + 1e-9) for i in range(0, N - win + 1, win)]
print("RMS par 0,5 s:", " ".join(f"{e:.0f}" for e in env))
print(f"ok {sys.argv[1]}  durée={N / SR:.2f}s  pic={20 * np.log10(np.abs(mix).max()):.1f} dBFS  rms={20 * np.log10(np.sqrt((mix ** 2).mean())):.1f} dBFS")
