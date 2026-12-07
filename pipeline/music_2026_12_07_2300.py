"""Procedural score for the wombat cube short (23:00, 2026-12-07): playful F-major bounce at 120 bpm (oom-pah
plucked bass + marimba-like plucks + soft woodblock), "plop" thuds when cubes land, wet squish sweeps on the squeeze,
droplet blips, counter ticks under the ~100 counter and the 14-day calendar, a question "boing" on the round-tube
question, a prize ding + little fanfare on the Ig Nobel, ending on F major.
Usage: python3 music_2026_12_07_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 51.2
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(2007)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


def pluck(f, amp, dur=0.5, bright=1.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * bright * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.03) + 0.25 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.08)
    return s * np.exp(-t / (0.18 if f > 300 else 0.25)) * np.minimum(1, t / 0.002) * amp


# chord per scene: F C Dm Bb Gm C F Dm Bb C F F
CUTS = [0.0, 4.1, 8.35, 14.05, 17.85, 21.15, 25.35, 32.2, 36.15, 37.6, 44.25, 47.0]
ROOT = [87.31, 65.41, 73.42, 58.27, 98.0, 65.41, 87.31, 73.42, 58.27, 65.41, 87.31, 87.31]
TRI = [(349.23, 440.0, 523.25), (329.63, 392.0, 523.25), (349.23, 440.0, 587.33), (349.23, 466.16, 587.33),
       (392.0, 466.16, 587.33), (329.63, 392.0, 523.25), (349.23, 440.0, 523.25), (349.23, 440.0, 587.33),
       (349.23, 466.16, 587.33), (329.63, 392.0, 466.16), (349.23, 440.0, 523.25), (349.23, 440.0, 523.25)]


def chord_at(t):
    k = max(i for i, c in enumerate(CUTS) if c <= t)
    return ROOT[k], TRI[k]


beat = 0.5
b = 0.0; k = 0
while b < DUR - 2.0:
    root, tri = chord_at(b + 0.01)
    quiet = 36.15 <= b < 37.6  # "But why cubes?" breath
    g = 0.5 if quiet else 1.0
    # oom-pah: root on beats 1/3, fifth on 2/4 an octave up
    add(pluck(root if k % 2 == 0 else root * 1.5, 0.32 * g, 0.45, 0.4), b)
    # marimba-ish off-beat plucks walking through the triad
    if not quiet:
        add(pluck(tri[k % 3], 0.07, 0.35), b + beat / 2)
        if k % 4 == 3:
            add(pluck(tri[(k + 1) % 3] * 2, 0.045, 0.3), b + beat * 0.75)
    # woodblock on every beat
    n = int(0.05 * SR); t = np.arange(n) / SR
    add(bp(rng.normal(0, 1, n), 900, 2400) * np.exp(-t / 0.012) * (0.12 * g), b)
    b += beat; k += 1


def plop(amp, f0=180):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = f0 * np.exp(-t / 0.06) + 50
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09)
    s += lp(rng.normal(0, 1, n), 600) * np.exp(-t / 0.02) * 0.5
    return s * amp


def blip(f, amp, d=0.08):
    n = int(d * SR); t = np.arange(n) / SR
    fr = f * (1 + 1.8 * t / d)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / (d / 3)) * amp


def tick(amp):
    n = int(0.03 * SR); t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 2500, 7000) * np.exp(-t / 0.005) * amp


def squish(t0, amp):
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = rng.normal(0, 1, n)
    fc = 300 + 1400 * np.sin(np.pi * t / 0.6)
    y = np.zeros(n)
    for i in range(0, n, 2400):
        y[i:i + 2400] = bp(s[i:i + 2400], max(150, fc[i] * 0.6), fc[i] * 1.4)
    add(lp(y, 2500) * np.sin(np.pi * t / 0.6) * amp, t0)


def boing(t0, amp):
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = 220 * (1 + 0.5 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.25)) * (1 + 0.6 * t)
    add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.25) * amp, t0)


# hook: cube lands at ~1.45, corner sparkles at 3.0
add(plop(0.9, 200), 1.42)
for k in range(6):
    add(pluck(1046.5 * (1.12 ** k), 0.06, 0.4), 3.0 + k * 0.08)
# wombat footsteps (s2, walking 4.1-6.7)
for k in range(10):
    add(plop(0.18, 120), 4.1 + 0.26 + k * 0.26)
# counter ticks to ~100 (8.35 + 1.2 .. +3.2), one per 4 cubes
def eio(x): return x * x * (3 - 2 * x)
prev = 0
for i in range(1, 300):
    x = i / 299
    n = int(round(100 * eio(x)))
    if n // 4 != prev // 4:
        add(tick(0.35), 8.35 + 1.2 + 2.0 * x)
    prev = n
add(plop(0.5, 160), 8.35 + 3.45)       # magnified cube pops up on the ruler
boing(14.05 + 2.45, 0.35)              # MAKE A SQUARE?
add(blip(700, 0.25, 0.15), 17.85 + 1.95)  # x-ray on
# droplets + squeeze
for k in range(8):
    add(blip(1200 + 500 * rng.random(), 0.12), 25.35 + 0.3 + k * 0.27)
for k in range(7):
    squish(25.35 + 1.45 + k * 0.9, 0.22)
for k in range(4):
    add(pluck(1396.9, 0.06, 0.4), 25.35 + 5.85 + k * 0.06)  # corners
# calendar stamps 32.2 + 1.3 .. +3.3 (14 days)
for i in range(14):
    add(tick(0.45), 32.2 + 1.3 + i * 2.0 / 14 + 0.01)
# cubes landing on rock and log
for st in (1.2, 1.35, 1.5, 1.75, 1.9):
    add(plop(0.35, 220), 37.6 + st + 0.3)
# ball rolls and drops
add(plop(0.5, 260), 37.6 + 4.75 + 0.8)
add(blip(500, 0.2, 0.2), 37.6 + 5.6)
# Ig Nobel: ding + mini fanfare
for k, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
    add(pluck(f, 0.12, 0.8, 1.5), 44.25 + 0.35 + k * 0.1)
add(pluck(2093.0, 0.08, 1.2, 2.0), 44.25 + 1.35)
# final F major chord
n = int(3.5 * SR); t = np.arange(n) / SR
ch = sum(np.sin(2 * np.pi * f * t) for f in (174.61, 349.23, 440.0, 523.25)) * np.minimum(1, t / 0.4) * np.exp(-t / 2.0)
add(ch, 47.0 + 2.75, 0.05)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.2, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
