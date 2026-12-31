"""Electronic bed for WHAT IF: hole through the Earth (140 bpm, from the giant-mosquito bed): drill whir on the
borehole, boom on SUN, riser + drop into the fall, wind rush, boom on SECOND, timer ticks, pop on the far side,
pendulum whooshes on FOREVER.
Usage: python3 music_2026_12_31_whatif_hole_through_earth.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR, DUR = 48000, 37.18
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
SECTIONS = [(0.3, 8.9, 0.8, True), (8.97, 13.3, 0.9, True), (13.39, 16.0, 0.45, False), (16.11, 25.7, 1.0, True), (25.82, 29.3, 0.55, False), (29.37, 36.6, 0.8, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
# airy pad under the vacuum tunnel and the pendulum twist
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220.0, 261.6, 329.6)) * 0.08
out += lp(pad, 1500) * np.interp(tt, [13.2, 13.6, 15.9, 16.2, 25.7, 26.0, 29.2, 29.5], [0, 1, 1, 0, 0, 0.8, 0.8, 0])
# riser into the fall
r_n = int(1.4 * SR); rt = np.arange(r_n) / SR
add(hp(rng.normal(0, 1, r_n), 2000) * (rt / 1.4) ** 2 * 0.35, 16.11 - 1.4)
for tb, a in ((0.05, 0.8), (12.82, 1.0), (19.16, 1.0), (28.6, 0.7)):
    add(boom(a), tb)
add(crack(0.6), 19.16)
# drill whir while the borehole goes down
d_n = int(2.6 * SR); dt = np.arange(d_n) / SR
saw = ((dt * (90 + 30 * dt)) % 1.0) * 2 - 1
add(lp(saw * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * dt)), 900) * np.minimum(1, dt / 0.2) * np.minimum(1, (2.6 - dt) / 0.3) * 0.12, 3.6)
# falling wind rush
add(whoosh(3.2, 0.5), 16.11)
# timer ticks on the way to the far side
t = 20.45
while t < 25.2:
    n = int(0.02 * SR); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * 2400 * x) * np.exp(-x / 0.004) * 0.25, t); t += 0.25
# pop on the far side
p_n = int(0.18 * SR); px = np.arange(p_n) / SR
add(np.sin(2 * np.pi * np.cumsum(300 + 1500 * px / 0.18) / SR) * np.exp(-px / 0.06) * 0.5, 23.16)
# pendulum whooshes (each pass through the centre)
for k in range(4):
    add(whoosh(0.5, 0.3, up=k % 2 == 0), 25.82 + 0.1 + k * 0.98)
for tw in (2.84, 8.97, 13.39, 20.39, 29.37, 33.64):
    add(whoosh(0.6, 0.35), tw - 0.3)
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
