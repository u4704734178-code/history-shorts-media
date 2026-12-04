"""Procedural score: drone, frame drum on the dancers' beat (108 bpm), pipe tune, booms."""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR = 48000
DUR = 52.3
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(1)
BPS = 1.8
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# drone (D + A), swelling with the story
dr = np.zeros(N)
for f0, g in ((73.42, 1.0), (110.0, 0.7), (146.83, 0.35)):
    for n in range(1, 8):
        dr += g * np.sin(2 * np.pi * f0 * n * tt + n * 1.3) / n ** 1.6
dr = lp(dr, 900) * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * tt))
dg = np.interp(tt, [0, 0.6, 4.45, 18.85, 27.65, 34.0, 34.6, 40.2, 46.25, 51.0, 52.3], [0, .10, .08, .09, .10, .10, .14, .13, .10, .06, 0])
out += dr * dg

# frame drum
def thump(amp):
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 52 + 95 * np.exp(-t / 0.025)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.13)
    s += 0.25 * lp(rng.normal(0, 1, n), 1800) * np.exp(-t / 0.01)
    return s * amp

def tap(amp):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 1500, 5000) * np.exp(-t / 0.03) * amp

k = 0
while True:
    b = k / BPS
    if b >= DUR: break
    if 10.4 <= b < 18.85: add(thump(0.55 if k % 2 == 0 else 0.4), b)
    elif 18.85 <= b < 27.65:
        r = (b - 18.85) / 8.8
        add(thump(0.55 + 0.2 * r), b); add(tap(0.12 + 0.12 * r), b + 0.5 / BPS)
    elif 27.65 <= b < 33.9:
        add(thump(0.8 if k % 2 == 0 else 0.62), b); add(tap(0.26), b + 0.5 / BPS)
        add(tap(0.12), b + 0.75 / BPS)
    elif 48.0 <= b < 51.2: add(thump(0.32), b)
    k += 1

# pipe tune in D dorian, eighth notes
NT = {'D': 293.66, 'E': 329.63, 'F': 349.23, 'G': 392.0, 'A': 440.0, 'B': 493.88, 'C': 523.25, 'd': 587.33, '-': 0}
TUNE = 'AAGA dCAG FGAG FED- AAGA dCAd eCAG FEDD'.replace('e', 'd')
TUNE = [c for c in TUNE if c != ' ']
e8 = 0.5 / BPS

def pipe(f, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    s = np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph)
    s += 0.05 * bp(rng.normal(0, 1, n), 1500, 6000)
    env = np.minimum(1, t / 0.025) * np.minimum(1, (dur - t) / 0.06)
    return s * env * amp

start = round(18.85 * BPS) / BPS
i = 0
while True:
    t0 = start + i * e8
    if t0 >= 33.75 - e8: break
    c = TUNE[i % len(TUNE)]
    if c != '-':
        amp = 0.09 if t0 < 27.65 else 0.14
        add(pipe(NT[c], e8 * 0.95, amp), t0)
    i += 1

# booms on the big words
def boom(amp):
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 38 + 30 * np.exp(-t / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.55)
    s += 0.35 * lp(rng.normal(0, 1, n), 400) * np.exp(-t / 0.25)
    return s * amp

for tb, a in ((0.25, 0.55), (3.5, 0.75), (29.05, 0.8), (33.95, 0.9), (40.35, 0.6), (46.45, 0.5)):
    add(boom(a), tb)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.2, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
