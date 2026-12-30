"""High-energy electronic bed for WHAT IF #2 (1,000 hp car; adds engine rev + tyre screech) (128 bpm): kick, clap, hats, bass pulse, riser into the
brake, silence + boom on the stop, hard drop on "You don't!", whooshes and a sonic crack.
Usage: python3 music_2026_12_30_whatif.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR, DUR = 48000, 36.2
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
SECTIONS = [(1.6, 8.8, 0.75, True), (9.8, 18.9, 1.0, True), (18.9, 27.2, 1.0, True), (27.2, 31.6, 0.55, False), (31.7, 35.9, 0.65, True)]
for s0, s1, g, full in SECTIONS:
    k = 0; t = s0
    while t < s1:
        add(kick(0.9 * g), t)
        if full and k % 2 == 1: add(clap(0.35 * g), t)
        add(hat(0.18 * g), t + BEAT / 2)
        if full: add(hat(0.1 * g), t + BEAT / 4); add(hat(0.1 * g), t + 3 * BEAT / 4)
        add(bass(ROOT[(k // 4) % 4], BEAT * 0.9, 0.45 * g), t + BEAT / 2)
        k += 1; t += BEAT
# pad under the calm north-pole part
pad = sum(np.sin(2 * np.pi * f * tt) for f in (220.0, 261.6, 329.6)) * 0.08
out += lp(pad, 1500) * np.interp(tt, [27.0, 27.6, 31.4, 31.9], [0, 1, 1, 0])
# riser into the brake
r_n = int(1.4 * SR); rt = np.arange(r_n) / SR
add(hp(rng.normal(0, 1, r_n), 2000) * (rt / 1.4) ** 2 * 0.35, 22.5 - 1.4)
for tb, a in ((1.6, 0.9), (16.37, 1.0)):
    add(boom(a), tb)
add(kick(1.0), 9.84); add(crack(0.5), 14.5)
add(crack(1.0), 16.37)
add(whoosh(1.2, 0.6), 21.9); add(whoosh(0.8, 0.4), 3.6); add(whoosh(0.8, 0.4, up=False), 27.2)
# engine rev (rising sawtooth) + tyre screech (band noise) when the throttle is floored
rn = int(2.8 * SR); rtt = np.arange(rn) / SR; fr = 60 + 140 * (1 - np.exp(-rtt / 0.8))
ph = 2 * np.pi * np.cumsum(fr) / SR; rev = lp(((ph / (2 * np.pi)) % 1.0 - 0.5) * 2, 1800) * np.minimum(1, rtt / 0.05) * np.exp(-np.maximum(0, rtt - 2.2) / 0.3)
add(rev * 0.35, 8.9)
sn = int(2.4 * SR); scr = lfilter(*butter(2, [2500 / (SR / 2), 4200 / (SR / 2)], 'band'), rng.normal(0, 1, sn)) * np.sin(np.pi * np.arange(sn) / sn) ** 0.5
add(scr * 0.25, 9.1)
for k in range(8): add(hat(0.25), 29.7 + k * 0.18)  # fuel-gauge ticks
out *= np.minimum(1, tt / 0.01) * np.clip((DUR - tt) / 0.8, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 200)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
