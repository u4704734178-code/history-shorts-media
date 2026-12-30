"""High-energy electronic bed for WHAT IF: giant mosquito (adds mosquito whine, crack on CRACK) (128 bpm): kick, clap, hats, bass pulse, riser into the
brake, silence + boom on the stop, hard drop on "You don't!", whooshes and a sonic crack.
Usage: python3 music_2026_12_30_whatif.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR, DUR = 48000, 37.2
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


ROOT = [55.0, 55.0, 65.41, 49.0]  # A, A, C, G
SECTIONS = [(0.4, 10.0, 0.8, True), (10.4, 12.5, 0.9, True), (12.6, 18.6, 0.5, False), (18.73, 31.6, 1.0, True), (31.73, 36.6, 0.7, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
# pad under the breathing cutaway
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220.0, 261.6, 329.6)) * 0.08
out += lp(pad, 1500) * np.interp(tt, [12.4, 13.0, 18.3, 18.8], [0, 1, 1, 0])
# riser into the twist
r_n = int(1.4 * SR); rt = np.arange(r_n) / SR
add(hp(rng.normal(0, 1, r_n), 2000) * (rt / 1.4) ** 2 * 0.35, 18.73 - 1.4)
for tb, a in ((0.05, 0.8), (10.11, 1.0), (18.73, 0.8)):
    add(boom(a), tb)
add(kick(1.0), 4.44); add(crack(1.0), 10.11); add(crack(0.5), 10.3)
add(whoosh(0.8, 0.4), 1.86); add(whoosh(0.8, 0.4), 6.09); add(whoosh(0.8, 0.4, up=False), 27.4); add(whoosh(0.8, 0.4), 31.73)
# mosquito whine (thin sine with fast vibrato) on the hook and the ending swarm
def whine(d, g):
    n = int(d * SR); x = np.arange(n) / SR
    fr = 560 + 40 * np.sin(2 * np.pi * 23 * x) + 30 * np.sin(2 * np.pi * 0.7 * x)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * g * np.minimum(1, x / 0.15) * np.minimum(1, (d - x) / 0.3)
add(whine(1.8, 0.05), 0.0); add(whine(4.6, 0.045), 31.8); add(whine(4.6, 0.03) * 0.8, 31.9)
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
