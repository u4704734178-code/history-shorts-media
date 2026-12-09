"""Procedural score for the horned lizard short (18:00, 2026-12-09): dusty desert western in E minor at 96 bpm
(plucked Karplus-Strong 'guitar' arpeggios + low twang bass, shaker, woodblock on the off-beats, wind bed),
a squirt + splat on every blood jet, a coyote-approach drum roll, a ratchet while the clamp squeezes, a rising
pressure whine into a pop on BURST, a trajectory whistle, three 'blech' buzzes on the taste cards, head-shake
rattles + fizzing foam, ant footstep ticks + counter ticks, a hawk-like glide cry, sand shimmer on the camouflage,
an inflating whoosh on the puff-up, ends on E major.
Usage: python3 music_2026_12_09_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 57.4
N = int(SR * DUR)
rng = np.random.default_rng(1209)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def env(n, att, dec): t = np.arange(n) / SR; return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)


_PC = {}


def pluck(f, dur=1.2, amp=0.2, bright=0.5):
    key = (round(f, 2), dur, bright, int(rng.integers(3)))
    if key not in _PC: _PC[key] = _pluck(f, dur, bright)
    return _PC[key] * amp


def _pluck(f, dur, bright):
    n = int(dur * SR); L = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, L)
    buf = lp(buf, 2000 + 6000 * bright, 1)
    y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % L]
        buf[i % L] = 0.996 * 0.5 * (buf[i % L] + buf[(i + 1) % L])
    return y


def shaker(amp=0.05):
    n = int(0.08 * SR)
    return hp(rng.normal(0, 1, n), 5000) * env(n, 0.01, 0.025) * amp


def wood(f=900, amp=0.12):
    n = int(0.1 * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.0005, 0.02) * amp


def drum(f0=80, amp=0.5):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.6 * np.exp(-t / 0.03))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.15) * amp


def squirt(amp=0.4):
    n = int(0.45 * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    y = np.zeros(n); seg = n // 10
    for k in range(10):
        lo = 2500 - 180 * k
        y[k * seg:(k + 1) * seg] = bp(x[k * seg:(k + 1) * seg], lo, lo * 1.6)
    return y * env(n, 0.005, 0.18) * amp


def splat(amp=0.3):
    n = int(0.25 * SR)
    return (lp(rng.normal(0, 1, n), 700) * env(n, 0.001, 0.05) + drum(140, 0.4)[:n] * 0.5) * amp


def whine(dur, f0, f1, amp=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur) ** 2
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, t / 0.2) * amp


def pop_(amp=0.7):
    n = int(0.6 * SR)
    s = hp(rng.normal(0, 1, n), 800) * env(n, 0.0003, 0.015) * 1.2
    s += drum(60, 1.0)[:n] if n <= int(0.5 * SR) else np.pad(drum(60, 1.0), (0, n - int(0.5 * SR)))
    return s * amp


def blip(f, amp=0.1, dur=0.1):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.002, dur / 3) * amp


def buzz(amp=0.07):
    n = int(0.32 * SR); t = np.arange(n) / SR
    f = 160 - 60 * t / 0.32
    sq = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR))
    return lp(sq, 1400) * env(n, 0.01, 0.15) * amp


def glide(f0, f1, dur, amp=0.08):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * t / dur
    vib = 1 + 0.02 * np.sin(2 * np.pi * 7 * t)
    return np.sin(2 * np.pi * np.cumsum(f * vib) / SR) * np.sin(np.pi * t / dur) * amp


def whoosh(dur=0.6, amp=0.3, up=True):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n); y = np.zeros(n); seg = n // 12
    for k in range(12):
        q = k / 11 if up else 1 - k / 11
        lo = 250 + 2500 * q
        y[k * seg:(k + 1) * seg] = bp(x[k * seg:(k + 1) * seg], lo, lo * 1.8)
    return y * np.sin(np.pi * t / dur) ** 2 * amp


# E minor progression (Em C D Em ... E major at the CTA)
E2, G2, A2, B2, C3, D3 = 82.41, 98.0, 110.0, 123.47, 130.81, 146.83
SECT = [(0.0, 'Em'), (10.75, 'C'), (16.05, 'D'), (20.65, 'Em'), (25.7, 'C'), (30.5, 'D'), (35.65, 'Am'),
        (44.2, 'B'), (47.15, 'Em'), (52.7, 'E')]
CH = {'Em': (E2, 164.81, 196.0, 246.94), 'C': (C3, 196.0, 261.63, 329.63), 'D': (D3, 220.0, 293.66, 369.99),
      'Am': (A2, 164.81, 220.0, 261.63), 'B': (B2, 185.0, 246.94, 311.13), 'E': (E2, 164.81, 207.65, 246.94)}


def chord_at(t):
    c = SECT[0][1]
    for s0, k in SECT:
        if t >= s0: c = k
    return CH[c]


BEAT = 60 / 96
b = 0.0; k = 0
while b < DUR - 1.0:
    ch = chord_at(b + 0.01)
    quiet = 44.2 <= b < 47.0
    if k % 2 == 0:
        add(pluck(ch[0], 1.4, 0.22, 0.2), b)
    for e, idx in enumerate((1, 2, 3, 2)):
        if quiet and e % 2: continue
        add(pluck(ch[idx] * 2, 0.9, 0.07, 0.6), b + e * BEAT / 4 + 0.005 * e)
    add(shaker(0.045), b + BEAT / 2)
    if k % 2 == 1: add(wood(950, 0.07), b + BEAT * 0.75)
    b += BEAT; k += 1

# wind bed
wind = lp(rng.normal(0, 1, N), 500) * (0.5 + 0.5 * np.sin(2 * np.pi * np.arange(N) / SR / 7.0))
out += wind * 0.03

# hook: jet
add(squirt(0.45), 1.42); add(splat(0.3), 2.3)
# meet the lizard: chips
for k, t0 in enumerate((4.8, 5.4, 6.5, 7.8)):
    add(blip(880 * (1.12 ** k), 0.07, 0.15), t0)
add(blip(660, 0.06, 0.2), 9.0)
# coyote approach: drum roll + alarm
for k in range(12):
    add(drum(70 + k * 3, 0.15 + k * 0.02), 11.0 + k * 0.12)
add(glide(900, 700, 0.5, 0.05), 12.7)
# squeeze ratchet
for k in range(14):
    add(wood(1400 - k * 20, 0.06), 14.15 + k * 0.045)
# pressure whine into a pop
add(whine(3.4, 200, 900, 0.05), 16.35)
add(pop_(0.7), 19.8); add(splat(0.3), 19.85)
# jet + trajectory whistle + landing
add(squirt(0.5), 21.0); add(glide(1200, 600, 1.2, 0.05), 21.2); add(splat(0.35), 22.4)
for k in range(6): add(blip(1000 + 120 * k, 0.05, 0.08), 23.0 + k * 0.09)
add(drum(110, 0.3), 24.55)
# taste cards: three blechs
for t0 in (28.65, 29.35, 29.95):
    add(buzz(0.08), t0)
# head shake rattles + foam fizz
for k in range(10):
    add(drum(90, 0.12), 31.05 + k * 0.14)
fz = hp(rng.normal(0, 1, int(1.6 * SR)), 4000) * 0.03 * np.sin(np.linspace(0, np.pi, int(1.6 * SR)))
add(fz, 32.8)
add(glide(500, 300, 0.7, 0.05), 34.5)
# ants: tiny ticks + counter
for k in range(40):
    add(wood(2500, 0.025), 39.5 + k * 0.1)
for k in range(14):
    add(blip(700 + 40 * k, 0.05, 0.05), 41.0 + k * 0.1)
add(blip(1400, 0.08, 0.25), 42.5)
# hawk cry + short jet
add(glide(2200, 1500, 0.7, 0.06), 44.5); add(glide(2000, 1400, 0.5, 0.05), 45.4)
add(squirt(0.25), 45.2); add(buzz(0.06), 45.9)
# camouflage shimmer
for k in range(8):
    add(blip(1800 + 200 * k, 0.03, 0.4), 47.6 + k * 0.15)
# puff up
add(whoosh(1.4, 0.3, True), 50.1); add(drum(70, 0.4), 51.5)
# CTA, final E major
add(squirt(0.2), 55.3)
for f in (164.81, 207.65, 246.94, 329.63):
    add(pluck(f, 3.0, 0.12, 0.4), 55.9)

out = np.tanh(out * 1.1) * 0.8
fo = int(0.9 * SR); out[-fo:] *= np.linspace(1, 0, fo)
pk = np.max(np.abs(out)); out = out / pk * 0.89
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
