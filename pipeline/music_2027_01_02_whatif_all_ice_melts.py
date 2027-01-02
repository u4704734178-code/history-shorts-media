"""Electronic bed for WHAT IF: all the ice on Earth melts (140 bpm, from the penny / mosquito beds):
ice ting + drips on the hook, rising water riser into a boom on SEVENTY, boom on 200, deep rumble under Antarctica,
splash + boom on each GONE / Swallowed, drums thin out for the slow 5,000 years (ticking clock), boom on TWIST,
ice clinks in the drink, crack + splash + boom when the land ice falls. Cue times come from words.json.
Usage: python3 music_2027_01_02_whatif_all_ice_melts.py out.wav words.json"""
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




def ting(a=1.0):
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) * g for f, d, g in ((3150, 0.5, 1.0), (4720, 0.3, 0.6), (6900, 0.18, 0.4), (2230, 0.7, 0.3)))
    return s * np.minimum(1, t / 0.002) * a



def splash(a=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    return (lp(rng.normal(0, 1, n), 2500) * np.exp(-t / 0.18) + 0.5 * hp(rng.normal(0, 1, n), 3000) * np.exp(-t / 0.08)) * a
def drip(a=1.0):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = 700 + 1400 * (t / 0.25)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.05) * a
def tick(a=1.0):
    n = int(0.04 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * 2200 * t) * np.exp(-t / 0.008) * a


def C(i): return T(i) - 0.05
CUTW = (12, 19, 27, 40, 49, 61, 65, 75, 83, 90)
ROOT = [55.0, 55.0, 43.65, 49.0]
SECTIONS = [(0.3, C(49), 0.85, True), (C(49), C(61), 0.4, False), (C(61), C(83), 0.75, True), (C(83), DUR - 0.8, 0.95, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
# rising-water riser into SEVENTY
r0, r1 = C(12), T(17)
n = int((r1 - r0) * SR); x = np.arange(n) / SR
fr = 150 + 900 * (x / max(x[-1], 1e-3)) ** 2
add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * (x / max(x[-1], 1e-3)) * 0.16, r0)
add(whoosh(r1 - r0, 0.35, up=True), r0)
# deep rumble under Antarctica
rb = lp(rng.normal(0, 1, N), 90) * 3.0
out += rb * np.interp(tt, [C(27), C(27) + 0.4, C(40) - 0.3, C(40)], [0, 0.5, 0.5, 0])
# ticking clock for 5,000 years
t = C(49)
while t < C(61):
    add(tick(0.25), t); t += BEAT
for td in (T(4), T(6), T(7) + 0.4, T(10)):
    add(drip(0.3), td)
add(ting(0.3), T(4))
for tb, a in ((0.05, 0.8), (T(17), 1.0), (T(21), 0.7), (T(37), 0.7), (T(41), 0.7), (T(43), 0.7), (T(45), 0.9), (T(64), 0.8), (T(89), 1.0)):
    add(boom(a), tb)
for ts in (T(41), T(43), T(45), T(89)):
    add(splash(0.5), ts)
add(crack(0.6), T(89) - 0.15)
for tc in (T(78), T(79) + 0.2, T(81)):
    add(ting(0.22), tc)
for i in CUTW:
    add(whoosh(0.6, 0.35), C(i) - 0.3)
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok', DUR)
