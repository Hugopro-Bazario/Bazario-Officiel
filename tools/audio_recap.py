#!/usr/bin/env python3
"""Musique originale (100 % synthèse, libre de droits) pour les vidéos NBA de Hugo.
Usage : python3 audio_recap.py timeline.json sortie.wav
v2 (08/12/2026) : beat « hype » style trap à 140 BPM (demi-temps), la mineur (La – Fa – Do – Mi) :
808 qui glisse, grosse caisse, clap, charleston avec roulements, mélodie en cloches, nappe,
montée avant chaque changement de scène et « impact » pile dessus (les scènes sont calées sur le tempo
par build_recap.py). Intro plus calme, « drop » à la 1re scène, fin plus légère.
"""
import json, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
tl = json.load(open(sys.argv[1]))
DUR = tl[-1][2]
N = int(DUR * SR) + SR
BPM = 140.0
BEAT = 60.0 / BPM
STEP = BEAT / 4
BAR = 4 * BEAT
rng = np.random.default_rng(7)
drums = np.zeros((N, 2)); music = np.zeros((N, 2)); fx = np.zeros((N, 2)); sub = np.zeros((N, 2))
INTRO_END = tl[0][2] if len(tl) > 1 else 0.0
OUTRO_START = tl[-1][1] if len(tl) > 2 else DUR


HOOK0 = 0.55  # même valeur que HOOK0 dans recap.js (l'accroche est déjà là à la 1re image)

def put(buf, sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i < 0 or gain == 0:
        return
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    if sig.ndim == 1:
        buf[i:i + len(sig), 0] += sig * gain * l * 1.414
        buf[i:i + len(sig), 1] += sig * gain * r * 1.414
    else:
        buf[i:i + len(sig)] += sig * gain


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def lp(x, fc, order=2):
    b, a = signal.butter(order, min(fc, SR / 2 - 100) / (SR / 2), "low"); return signal.lfilter(b, a, x)


def hp(x, fc, order=2):
    b, a = signal.butter(order, fc / (SR / 2), "high"); return signal.lfilter(b, a, x)


# ---------- sons ----------
def kick():
    n = int(0.42 * SR); t = np.arange(n) / SR
    f = 46 + 170 * np.exp(-t * 38)
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.0008, 0.2)
    click = hp(rng.standard_normal(n), 3000) * env(n, 0.0002, 0.004) * 0.5
    return np.tanh(1.8 * (body + click)) * 0.95


def k808(m, d):
    n = int(d * SR); t = np.arange(n) / SR
    f0 = hz(m)
    f = f0 * (1 + 0.9 * np.exp(-t * 45))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR)
    s = np.tanh(2.4 * s) / np.tanh(2.4)
    e = np.minimum(1, t / 0.004) * np.exp(-t / max(0.25, d * 0.9)) * np.minimum(1, (d - t) / 0.03).clip(0, 1)
    return lp(s * e, 700) * 0.75


def clap():
    n = int(0.35 * SR); t = np.arange(n) / SR
    s = np.zeros(n)
    for k, dt in enumerate((0, 0.009, 0.019)):  # 3 claquements rapprochés
        i = int(dt * SR); m = n - i
        s[i:] += rng.standard_normal(m) * env(m, 0.0005, 0.012 if k < 2 else 0.11)
    b, a = signal.butter(2, [900 / (SR / 2), 7000 / (SR / 2)], "band")
    tone = np.sin(2 * np.pi * 185 * t) * env(n, 0.001, 0.06) * 0.4
    return (signal.lfilter(b, a, s) * 1.5 + tone) * 0.9


def hat(open_=False):
    n = int((0.28 if open_ else 0.05) * SR)
    s = hp(rng.standard_normal(n), 8000) * env(n, 0.0003, 0.09 if open_ else 0.014)
    return s * (0.45 if open_ else 0.55)


def bell(m, d):
    n = int(d * SR); t = np.arange(n) / SR; f = hz(m)
    s = (np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 9)
         + 0.22 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 14) + 0.12 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 20))
    return s * env(n, 0.002, 0.42) * 0.32


def pad(ms, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(signal.sawtooth(2 * np.pi * hz(m) * t * (1 + det)) for m in ms for det in (-0.004, 0.0, 0.004))
    s = lp(s, 1400)
    e = np.minimum(1, t / 0.25) * np.minimum(1, (d - t) / 0.2).clip(0, 1)
    return s * e * 0.032


def riser(d):
    n = int(d * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n); out = np.zeros(n)
    for k in range(0, n, 512):
        fc = 400 + 9000 * (k / n) ** 2
        out[k:k + 512] = lp(s[k:k + 512], fc)
    sweep = np.sin(2 * np.pi * np.cumsum(200 + 1400 * (t / d) ** 2) / SR) * 0.15
    return (out * 0.5 + sweep) * (t / d) ** 2.2 * 0.6


def impact(big=False):
    n = int((1.2 if big else 0.7) * SR); t = np.arange(n) / SR
    boom = np.sin(2 * np.pi * np.cumsum(38 + 40 * np.exp(-t * 18)) / SR) * env(n, 0.001, 0.55 if big else 0.3)
    crash = hp(rng.standard_normal(n), 2500) * env(n, 0.0005, 0.35 if big else 0.18) * 0.35
    return np.tanh(1.5 * (boom + crash)) * (0.9 if big else 0.6)


# ---------- partition ----------
# accords (fondamentale 808 en MIDI, notes de la nappe), mélodie de cloches par mesure (pas de 1/16 → note MIDI)
PROG = [(33, [57, 60, 64]), (29, [53, 57, 60]), (36, [55, 60, 64]), (28, [52, 56, 59])]   # Am F C E
MEL = [
    {0: 81, 3: 76, 6: 72, 8: 76, 11: 81, 14: 79},
    {0: 77, 3: 72, 6: 69, 8: 72, 11: 77, 14: 76},
    {0: 79, 3: 76, 6: 72, 8: 76, 11: 79, 13: 81},
    {0: 80, 3: 76, 6: 71, 8: 76, 10: 80, 12: 83, 14: 80},
]
KICKS = [{0, 7, 10}, {0, 3, 10, 14}]
K, C, HC, HO = kick(), clap(), hat(), hat(True)
nbar = int(np.ceil(DUR / BAR)) + 1
kick_times = []
for bi in range(nbar):
    t0 = bi * BAR
    if t0 >= DUR:
        break
    root, chord = PROG[bi % 4]
    put(music, pad(chord, BAR + 0.05), t0, 1.0)
    for st, m in MEL[bi % 4].items():  # cloches + écho
        tt = t0 + st * STEP
        put(music, bell(m, 0.9), tt, 0.9, -0.25 if st % 2 else 0.25)
        put(music, lp(bell(m, 0.9), 3000), tt + 3 * STEP, 0.28, 0.4 if st % 2 else -0.4)
    for st in range(16):
        tt = t0 + st * STEP
        if tt >= DUR:
            break
        if tt < INTRO_END - 1e-6:  # intro : charleston léger seulement, pas de basse
            if st % 4 == 0:
                put(drums, HC, tt, 0.3, -0.2)
            continue
        if tt >= OUTRO_START - 1e-6:  # fin : charleston + cloches, plus de basse
            if st % 2 == 0:
                put(drums, HC, tt, 0.25, -0.2)
            continue
        if st in KICKS[bi % 2]:
            put(drums, K, tt, 1.0); kick_times.append(tt)
            nxt = sorted(s for s in KICKS[bi % 2] if s > st)
            d = ((nxt[0] if nxt else 16) - st) * STEP
            glide = (st == 10 and bi % 2 == 1)
            put(sub, k808(root + (12 if glide else 0), max(d, 2 * STEP)), tt, 1.0)
        if st == 8:
            put(drums, C, tt, 0.8, 0.05)
        roll = (bi % 2 == 1 and st >= 12)
        if roll:  # roulement en triples croches
            for q in range(2):
                put(drums, HC, tt + q * STEP / 2, 0.22 + 0.06 * (st - 12) + 0.03 * q, -0.25)
        elif st % 2 == 0:
            put(drums, HC, tt + (0.006 if st % 4 == 2 else 0), 0.42 if st % 4 == 0 else 0.3, -0.25)
        if st == 14 and bi % 2 == 0:
            put(drums, HO, tt, 0.3, 0.3)

# montées et impacts sur chaque changement de scène
for k, s in enumerate(tl[1:], 1):
    ts = s[1]
    big = (k == 1)  # le « drop » après l'intro
    rd = (2 * BAR if big else 2 * BEAT)
    put(fx, riser(rd), max(0, ts - rd), 0.9 if big else 0.55)
    put(fx, impact(big), ts, 1.0 if big else 0.7)
# coups sourds synchronisés avec les chiffres qui claquent à l'écran
for s in tl:
    if s[3] == 'intro':
        put(fx, impact(False), s[1] + 0.7 - (HOOK0 if s[1] == 0 else 0), 0.55)  # calé sur le chiffre qui claque (recap.js)
    if s[3] == 'star':
        for j in range(3):
            put(fx, impact(False), s[1] + 1.05 + 0.22 * j, 0.45)
    if s[3] == 'duel':   # une ligne de stats qui claque (recap.js, drawDuel) ; nombre de lignes dans le nom « sNN_duelR »
        nr = int(s[0].rsplit('duel', 1)[1] or 3)
        for j in range(nr):
            put(fx, impact(False), s[1] + 0.6 + 0.5 * j, 0.5)

# ---------- mixage ----------
duck = np.ones(N)  # la musique s'efface un peu à chaque grosse caisse (pompe)
for tk in kick_times:
    i = int(tk * SR); m = min(N - i, int(0.25 * SR))
    if m > 0:
        duck[i:i + m] = np.minimum(duck[i:i + m], 1 - 0.55 * np.exp(-np.arange(m) / SR / 0.07))
mix = drums * 0.9 + music * duck[:, None] * 1.0 + sub * 0.85 + fx * 0.8
mix = mix[: int(DUR * SR)]
fade = int(1.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix[: int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))[:, None]
mix = np.tanh(1.4 * mix / max(1e-9, np.abs(mix).max())) / np.tanh(1.4)   # saturation douce (plus de punch)
mix *= 0.89 / max(1e-9, np.abs(mix).max())
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print("ok", sys.argv[2], round(DUR, 2), "s")
