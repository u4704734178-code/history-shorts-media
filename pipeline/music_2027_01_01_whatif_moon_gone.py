"""Electronic bed for WHAT IF: the Moon disappears (140 bpm, from the billion-dollar / mosquito beds):
reverse "poof" + boom on GONE, drums drop out while the night goes dark, ocean swell under the tide scenes,
boom + crack on 1/3, low wobble tone + boom on MORE, boom on TWIST, laser pings on the Apollo mirrors.
Cue times come from words.json. Usage: python3 music_2027_01_01_whatif_moon_gone.py out.wav words.json"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

import json
WJ = json.load(open(sys.argv[2]))
def T(i): return WJ[i][1] / 1000
SR, DUR = 48000, WJ[-1][2] / 1000 + 0.6
N = int(SR * DUR); tt = np.arange(N) / SR
rng = np.random.default_rng(2)
out = np.zeros(N)
BEAT = 60 / 140


def lp(x, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def add(sig, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if 0 <= i < N: out[i:j] += sig[:j - i] * g


def kick(a=1.0):
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t / 0.02)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.11) * a
def clap(a=1.0):
    n = int(0.2 * SR); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 900) * np.exp(-t / 0.05) * a
def hat(a=1.0):
    n = int(0.06 * SR); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 6000) * np.exp(-t / 0.015) * a
def bass(f, d, a=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * f * t)) * 0.6 + np.sin(2 * np.pi * f * t)
    return lp(s, 500) * np.minimum(1, t / 0.005) * np.exp(-t / 0.18) * a
def boom(a=1.0):
    n = int(2.0 * SR); t = np.arange(n) / SR
    f = 32 + 40 * np.exp(-t / 0.08)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.7) + 0.4 * lp(rng.normal(0, 1, n), 500) * np.exp(-t / 0.25)) * a
def whoosh(d=0.8, a=1.0, up=True):
    n = int(d * SR); t = np.arange(n) / SR
    env = np.sin(np.pi * t / d) ** 2
    s = rng.normal(0, 1, n)
    k = np.linspace(400, 5000, n) if up else np.linspace(5000, 400, n)
    out_ = np.zeros(n); blk = 2400
    for i in range(0, n, blk):
        out_[i:i + blk] = lp(s[i:i + blk], float(k[i]))
    return out_ * env * a
def crack(a=1.0):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return (hp(rng.normal(0, 1, n), 1500) * np.exp(-t / 0.03) + np.sin(2 * np.pi * 60 * t) * np.exp(-t / 0.2)) * a



CUTS = [T(i) - 0.05 for i in (11, 20, 26, 36, 44, 55, 62, 73, 76, 83, 98, 105)]
ROOT = [55.0, 55.0, 43.65, 49.0]  # A, A, F, G
SECTIONS = [(0.3, T(10), 0.7, False), (T(10) + 0.4, CUTS[0], 0.5, False), (CUTS[1], CUTS[4], 0.9, True), (CUTS[4], CUTS[5], 0.85, True),
            (CUTS[5], CUTS[7], 0.6, False), (CUTS[7], CUTS[8], 0.4, False), (CUTS[8], DUR - 0.8, 0.9, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
# night pad (hook + dark night + ending)
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220.0, 261.6, 329.6)) * 0.08
out += lp(pad, 1400) * np.interp(tt, [0, 0.3, CUTS[1] - 0.3, CUTS[1], CUTS[11], CUTS[11] + 0.3, DUR], [0, 1, 1, 0, 0, 1, 1])
# reverse poof on GONE
add(whoosh(0.5, 0.5, up=True), T(10) - 0.45)
# ocean swell under the tide scenes
sw = lp(rng.normal(0, 1, N), 700) * (0.6 + 0.4 * np.sin(2 * np.pi * tt / 2.0)) * 0.25
out += sw * np.interp(tt, [CUTS[1], CUTS[1] + 0.3, CUTS[5] - 0.3, CUTS[5]], [0, 1, 1, 0])
# low wobble tone while the axis wobbles
wob = np.sin(2 * np.pi * 70 * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 4 * tt)) * 0.22
out += wob * np.interp(tt, [CUTS[6], CUTS[6] + 0.3, T(72), T(72) + 0.2], [0, 0.4, 1, 0])
# laser pings
t = T(83)
while t < CUTS[10] - 0.2:
    n = int(0.12 * SR); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * (2600 - 9000 * x) * x) * np.exp(-x / 0.03) * 0.2, t); t += 0.36
for tb, a in ((0.05, 0.8), (T(10), 1.0), (T(43), 1.0), (T(72), 0.9), (T(78), 0.8)):
    add(boom(a), tb)
add(crack(0.6), T(43))
add(whoosh(0.9, 0.5, up=False), T(82) - 0.2)
for tw in CUTS:
    add(whoosh(0.6, 0.35), tw - 0.3)
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', DUR)
