"""Electronic bed for WHAT IF: a billion dollars in $1 bills (140 bpm, from the giant-mosquito / hole beds):
cash-register ding on BILLION, paper flutter, rising wind on the climb, riser + boom on SPACE, crack on THOUSAND,
clock ticks speeding up on the counting, boom on YEARS, down-whoosh on the twist (divide by 100).
Usage: python3 music_2026_12_31_whatif_billion_dollar_stack.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR, DUR = 48000, 37.93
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
SECTIONS = [(0.3, 7.5, 0.8, True), (7.55, 12.0, 0.9, True), (12.04, 15.0, 1.0, True), (15.11, 21.3, 0.9, True),
            (21.37, 22.95, 0.6, False), (22.99, 27.6, 0.5, False), (27.7, 37.3, 0.85, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
def ding(a=1.0):
    n = int(0.9 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 1975 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t / 0.25) * a
def flutter(d=0.6, a=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * t))) * np.sin(np.pi * t / d) * a
add(ding(0.35), 1.02); add(ding(0.25), 8.24)
for tf in (0.4, 1.6, 2.8): add(flutter(0.5, 0.18), tf)
# pad under the "one bill" lab scene
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220.0, 261.6, 329.6)) * 0.07
out += lp(pad, 1500) * np.interp(tt, [3.3, 3.6, 7.3, 7.6], [0, 1, 1, 0])
# rising wind on the climb (12 -> 21 s), riser into SPACE
add(whoosh(3.0, 0.45), 12.04)
r_n = int(2.0 * SR); rt = np.arange(r_n) / SR
add(hp(rng.normal(0, 1, r_n), 2000) * (rt / 2.0) ** 2 * 0.35, 20.62 - 2.0)
for tb, a in ((0.05, 0.8), (20.62, 1.0), (21.87, 1.0), (26.93, 0.8)):
    add(boom(a), tb)
add(crack(0.7), 21.87)
# clock ticks, speeding up on "nonstop"
t = 23.1
while t < 26.9:
    n = int(0.02 * SR); x = np.arange(n) / SR
    add(np.sin(2 * np.pi * 2400 * x) * np.exp(-x / 0.004) * 0.25, t)
    t += 0.5 if t < 24.4 else max(0.06, 0.5 - (t - 24.4) * 0.35)
# twist: falling whoosh as the stack shrinks
add(whoosh(0.9, 0.5, up=False), 28.4)
for tw in (3.39, 7.55, 12.04, 15.11, 22.99, 27.7, 33.11):
    add(whoosh(0.6, 0.35), tw - 0.3)
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
