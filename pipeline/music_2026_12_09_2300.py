"""Procedural score for the lyrebird short (23:00, 2026-12-09): soft lo-fi 'tape' groove in D major at 92 bpm
(FM electric-piano chords D-Bm-G-A, plucked bass, soft kick + brushed noise hats, tape-wow start), synthetic
birdsong chirps through the forest scenes, a buzzing two-stroke 'chainsaw' on the hook and on CHAINSAWS, double
shutter clicks, a quiet two-tone car-alarm, drill whirr + hammer knocks, cassette-reel ticks, a playlist blip per
copied song, a spotlight swell, a burst of panicked chirps for the fake flock over a low tension drone, a held breath
when she stops, ends on D major.
Usage: python3 music_2026_12_09_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 47.5
N = int(SR * DUR)
rng = np.random.default_rng(1223)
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



def epiano(f, dur=1.6, amp=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    m = np.sin(2 * np.pi * f * 1.0 * t) * 1.6 * np.exp(-t / 0.4)
    y = np.sin(2 * np.pi * f * t + m) * env(n, 0.004, 0.7)
    return y * amp


def kick(amp=0.35):
    return drum(55, amp)


def hat(amp=0.03):
    n = int(0.06 * SR)
    return hp(rng.normal(0, 1, n), 6000) * env(n, 0.002, 0.02) * amp


def chirp(f0=3000, f1=4500, dur=0.09, amp=0.05):
    return glide(f0, f1, dur, amp)


def birdsong(t0, n=5, base=2600, amp=0.04):
    for k in range(n):
        f = base * (1 + 0.25 * rng.random())
        add(chirp(f, f * (1.3 + 0.4 * rng.random()), 0.07 + 0.05 * rng.random(), amp), t0 + k * 0.13)


def saw_engine(dur, amp=0.06, f0=95):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.25 * np.sin(2 * np.pi * 3.0 * t)) + 30 * (t / dur)
    ph = np.cumsum(f) / SR
    sw = 2 * (ph % 1) - 1
    y = lp(sw + 0.3 * rng.normal(0, 1, n), 2600)
    am = 0.7 + 0.3 * np.sin(2 * np.pi * 18 * t)
    return y * am * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.12) * amp


def click(amp=0.18):
    n = int(0.05 * SR)
    return hp(rng.normal(0, 1, n), 2500) * env(n, 0.0003, 0.008) * amp


def alarm(dur, amp=0.035):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.where((t * 2.5) % 1 < 0.5, 880, 660)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * amp * np.minimum(1, (dur - t) / 0.1) * 0.6


def whirr(dur, amp=0.05):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 380 + 120 * np.minimum(1, t / 0.3)
    return lp(np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)), 1800) * amp * np.minimum(1, (dur - t) / 0.1)


# D major progression
D2, B1, G1, A1 = 73.42, 61.74, 49.0, 55.0
CH = {'D': (D2, 293.66, 369.99, 440.0), 'Bm': (B1 * 2, 293.66, 369.99, 493.88),
      'G': (G1 * 2, 293.66, 392.0, 493.88), 'A': (A1 * 2, 277.18, 329.63, 440.0),
      'Em': (82.41, 246.94, 329.63, 392.0), 'F#m': (92.5, 277.18, 369.99, 440.0)}
SECT = [(0.0, 'D'), (2.7, 'D'), (5.3, 'Bm'), (8.6, 'G'), (11.75, 'A'), (14.4, 'D'), (17.0, 'Bm'), (20.0, 'G'),
        (23.0, 'A'), (26.0, 'D'), (28.5, 'Bm'), (30.85, 'F#m'), (32.9, 'Em'), (36.0, 'Bm'), (39.5, 'G'),
        (40.8, 'A'), (42.25, 'D')]


def chord_at(t):
    c = SECT[0][1]
    for s0, k in SECT:
        if t >= s0: c = k
    return CH[c]


BEAT = 60 / 92
b = 0.0; k = 0
while b < DUR - 1.2:
    ch = chord_at(b + 0.01)
    tense = 30.85 <= b < 39.5
    if k % 4 == 0 and not (30.85 <= b < 33.0):
        for j, f in enumerate(ch[1:]):
            add(epiano(f, 2.6, 0.045), b + j * 0.012)
    if k % 2 == 0: add(pluck(ch[0], 1.3, 0.18, 0.2), b)
    if not (30.85 <= b < 32.9):
        if k % 2 == 0: add(kick(0.3 if not tense else 0.2), b)
        add(hat(0.03), b + BEAT / 2)
        if k % 4 == 3: add(hat(0.02), b + BEAT * 0.75)
    b += BEAT; k += 1

# tape wow at the start: pitch-bent pad
n = int(1.2 * SR); tt = np.arange(n) / SR
add(np.sin(2 * np.pi * np.cumsum(146.83 * (0.6 + 0.4 * np.minimum(1, tt / 0.8))) / SR) * 0.05 * np.exp(-tt / 0.8), 0.0)
# forest bed: soft wind + random far chirps
wind = lp(rng.normal(0, 1, N), 400) * 0.025
out += wind
for t0 in np.arange(3.0, 30.0, 1.7):
    if 11.75 < t0 < 26.0: continue
    birdsong(t0 + rng.random() * 0.5, n=3, base=2400 + 800 * rng.random(), amp=0.025)

# hook: chainsaw buzz from the beak
add(saw_engine(0.9, 0.07), 0.15)
add(saw_engine(0.8, 0.09, 105), 1.85)
# lyre: pluck run when the tail rises / instrument appears
for k_, f in enumerate((587.33, 739.99, 880.0, 1174.66)):
    add(pluck(f, 1.2, 0.07, 0.7), 2.7 + 5.3 + k_ * 0.09)
# cassette: reel ticks + counter
for k_ in range(10):
    add(wood(1800, 0.03), 8.8 + k_ * 0.1)
add(blip(1320, 0.06, 0.2), 9.85)
# camera shutter double clicks
for t0 in (14.6, 16.2):
    add(click(0.16), t0); add(click(0.12), t0 + 0.07)
# car alarm
add(alarm(1.2), 16.0)
# chainsaws
add(saw_engine(1.0, 0.09, 110), 19.0)
# name tag ding
add(blip(1046.5, 0.06, 0.4), 21.4)
# stamp
add(drum(120, 0.2), 22.45)
# drill + hammers
add(whirr(1.6, 0.04), 23.5)
for k_ in range(4):
    add(drum(180, 0.18), 24.0 + k_ * 0.32); add(click(0.08), 24.0 + k_ * 0.32)
# wild: playlist blips + chirps per song
for k_ in range(5):
    t0 = 26.0 + (1.2 if k_ == 0 else 3.4 + (k_) * 0.32)
    add(blip(880 + 110 * k_, 0.04, 0.08), t0)
    birdsong(t0 + 0.02, n=2, base=2000 + 500 * k_, amp=0.035)
# spotlight swell
add(whoosh(1.0, 0.18, True), 30.7)
add(drum(50, 0.4), 31.7)
# tension drone through the fake flock
n = int(6.0 * SR); tt = np.arange(n) / SR
add((np.sin(2 * np.pi * 61.74 * tt) + 0.5 * np.sin(2 * np.pi * 92.5 * tt)) * 0.05 * np.sin(np.pi * tt / 6.0), 34.0)
# panicked flock chirps
for k_ in range(26):
    t0 = 35.7 + k_ * 0.085 + rng.random() * 0.05
    f = 2800 + 1800 * rng.random()
    add(chirp(f, f * 1.5, 0.06, 0.045), t0)
add(drum(120, 0.25), 35.4)
# predator: low glide
add(glide(400, 250, 1.2, 0.05), 37.9)
# she stops: held breath, then resolve
add(blip(587.33, 0.05, 0.5), 38.5)
# CTA: D major arpeggio + a last chainsaw rev
for k_, f in enumerate((293.66, 369.99, 440.0, 587.33)):
    add(pluck(f, 3.0, 0.1, 0.5), 45.4 + k_ * 0.06)
add(saw_engine(0.5, 0.05, 100), 46.2)

out = np.tanh(out * 1.1) * 0.8
fo = int(0.9 * SR); out[-fo:] *= np.linspace(1, 0, fo)
pk = np.max(np.abs(out)); out = out / pk * 0.89
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
