#!/usr/bin/env python3
"""Musique originale (synthèse) pour « La nuit NBA en 1 minute ».
Usage : python3 audio_recap.py timeline.json sortie.wav
120 battements par minute, la mineur (La – Fa – Do – Sol), souffle à chaque changement de scène.
"""
import json, sys
import numpy as np
from scipy import signal
from scipy.io import wavfile

SR = 44100
tl = json.load(open(sys.argv[1]))
DUR = tl[-1][2]
N = int(DUR * SR) + SR
BPM = 120.0
BEAT = 60.0 / BPM
rng = np.random.default_rng(42)
mix = np.zeros((N, 2))


def put(sig, t, gain=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= N or i < 0:
        return
    sig = sig[: N - i]
    l, r = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    mix[i:i + len(sig), 0] += sig * gain * l
    mix[i:i + len(sig), 1] += sig * gain * r


def env(n, a=0.002, d=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)


def kick():
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.16) * 1.1


def clap():
    n = int(0.3 * SR)
    s = rng.standard_normal(n) * env(n, 0.001, 0.07)
    b, a = signal.butter(2, [900 / (SR / 2), 4000 / (SR / 2)], "band")
    return signal.lfilter(b, a, s) * 1.6


def hat(open_=False):
    n = int((0.25 if open_ else 0.06) * SR)
    s = rng.standard_normal(n) * env(n, 0.0005, 0.08 if open_ else 0.018)
    b, a = signal.butter(2, 7000 / (SR / 2), "high")
    return signal.lfilter(b, a, s) * 0.5


def note_hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def bass(m, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * note_hz(m) * t) + 0.35 * np.sin(4 * np.pi * note_hz(m) * t)
    return s * env(n, 0.005, d * 0.6) * 0.55


def pad(ms, d):
    n = int(d * SR); t = np.arange(n) / SR
    s = sum(signal.sawtooth(2 * np.pi * note_hz(m) * t * (1 + det)) for m in ms for det in (-0.003, 0.003))
    b, a = signal.butter(2, 1800 / (SR / 2), "low")
    s = signal.lfilter(b, a, s)
    e = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.15)
    return s * e * 0.045


def whoosh():
    n = int(0.5 * SR); t = np.arange(n) / SR
    s = rng.standard_normal(n)
    out = np.zeros(n)
    for k in range(0, n, 512):  # filtre qui monte
        fc = 300 + 6000 * (k / n) ** 2
        b, a = signal.butter(2, min(fc, 15000) / (SR / 2), "low")
        out[k:k + 512] = signal.lfilter(b, a, s[k:k + 512])
    return out * np.sin(np.pi * t / 0.5) * 0.35


CHORDS = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [67, 72, 76]), (55, [67, 71, 74])]  # Am F C G
K, C, Ho, Hc = kick(), clap(), hat(True), hat()
bar = 4 * BEAT
nbar = int(np.ceil(DUR / bar))
for bi in range(nbar):
    t0 = bi * bar
    root, ch = CHORDS[bi % 4]
    put(pad(ch, bar), t0, 1.0)
    for st in range(16):  # doubles croches
        t = t0 + st * BEAT / 4
        if st in (0, 6, 8, 11) and not (bi == 0 and st > 0):
            put(K, t, 0.9)
        if st in (4, 12) and bi > 0:
            put(C, t, 0.55, 0.05)
        if st % 2 == 0:
            put(Hc, t + (0.012 if st % 4 == 2 else 0), 0.35 if st % 4 else 0.5, -0.3)
        if st == 14:
            put(Ho, t, 0.25, 0.3)
    for b8 in (0, 3, 6):
        put(bass(root - 12 if b8 != 3 else root - 12 + 12, BEAT * 1.4), t0 + b8 * BEAT / 2, 1.0)
for s in tl[1:]:
    put(whoosh(), max(0, s[1] - 0.35), 0.8)

mix = mix[: int(DUR * SR)]
fade = int(1.5 * SR)
mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
mix[: int(0.05 * SR)] *= np.linspace(0, 1, int(0.05 * SR))[:, None]
mix /= max(1e-9, np.abs(mix).max()) / 0.85
wavfile.write(sys.argv[2], SR, (mix * 32767).astype(np.int16))
print("ok", sys.argv[2], round(DUR, 2), "s")
