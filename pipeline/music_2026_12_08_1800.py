"""Procedural score for the mantis shrimp short (18:00, 2026-12-08): driving A-minor fight groove at 128 bpm
(sub kick + low tom + pulsing filtered saw bass + muted hi-hat ticks), underwater bubble blips, sharp "snap" punch
hits on every strike, spring creak while the arm loads, latch click + whoosh on release, a counter tick-up on the
speed readout, shimmer on the cavitation flash, a boom on the second hit, shell crack and glass shatter, a 12-note
rising arpeggio for the receptors and 3 notes for ours, a held breath on the colour test, ends on A major.
Usage: python3 music_2026_12_08_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 50.2
N = int(SR * DUR)
rng = np.random.default_rng(1208)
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


def kick(amp=0.9):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 45 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12) * amp


def tom(f0=95, amp=0.5):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 0.5 * np.exp(-t / 0.04))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.18) + 0.2 * lp(rng.normal(0, 1, n), 900) * env(n, 0.001, 0.05)) * amp


def hat(amp=0.08):
    n = int(0.06 * SR)
    return hp(rng.normal(0, 1, n), 7000) * env(n, 0.0005, 0.015) * amp


def snap(amp=0.9):
    n = int(0.4 * SR)
    s = hp(rng.normal(0, 1, n), 1500) * env(n, 0.0003, 0.02)
    k_ = kick(1.0); s[:len(k_)] += k_ * 0.8
    s += bp(rng.normal(0, 1, n), 200, 900) * env(n, 0.001, 0.08) * 0.6
    return s * amp


def whoosh(dur=0.5, amp=0.4, up=True):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    y = np.zeros(n)
    seg = n // 12
    for k in range(12):
        q = k / 11 if up else 1 - k / 11
        lo = 300 + 3000 * q
        y[k * seg:(k + 1) * seg] = bp(x[k * seg:(k + 1) * seg], lo, lo * 1.8)
    return y * np.sin(np.pi * t / dur) ** 2 * amp


def blip(f, amp=0.12, dur=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    ff = f * (1 + 1.5 * t / dur)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.002, dur / 3) * amp


def bell(f, amp=0.15, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.2) + 0.25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.08)
    return s * env(n, 0.002, dur / 3) * amp


def boom(amp=0.8):
    n = int(1.6 * SR); t = np.arange(n) / SR
    f = 38 + 60 * np.exp(-t / 0.08)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.5) + lp(rng.normal(0, 1, n), 300) * env(n, 0.002, 0.3) * 0.5) * amp


def crack(amp=0.6):
    n = int(0.3 * SR)
    s = np.zeros(n)
    for k in range(6):
        i = int(k * 0.018 * SR)
        m = int(0.03 * SR)
        s[i:i + m] += bp(rng.normal(0, 1, m), 1500, 6000) * env(m, 0.0003, 0.006) * (1 - k * 0.12)
    return s * amp


def shatter(amp=0.5):
    s = np.zeros(int(1.4 * SR))
    s[:int(0.3 * SR)] += crack(1.2)
    for k in range(22):
        f = rng.uniform(2500, 7000); t0 = rng.uniform(0.02, 0.9)
        b = bell(f, 0.12, 0.35)
        i = int(t0 * SR); s[i:i + len(b)] += b[:len(s) - i]
    return s * amp


def creak(dur=1.3, amp=0.12):
    s = np.zeros(int(dur * SR))
    n_t = 22
    for k in range(n_t):
        u = k / (n_t - 1)
        b = blip(300 + 900 * u, 0.6, 0.03)
        i = int(u * (dur - 0.05) * SR); s[i:i + len(b)] += b
    return s * amp


# chord roots per section (A minor: Am F C G ... A major at the end)
SECT = [(0.0, 55.0), (4.55, 43.65), (9.5, 49.0), (14.15, 55.0), (20.5, 43.65), (28.9, 49.0), (31.15, 41.2),
        (36.5, 43.65), (41.25, 49.0), (45.8, 55.0)]


def root_at(t):
    r = SECT[0][1]
    for s0, f in SECT:
        if t >= s0: r = f
    return r


# groove
BEAT = 60 / 128
b = 0.0; k = 0
while b < DUR - 1.2:
    quiet = 41.25 <= b < 45.6
    intro = b < 3.7
    if k % 4 in (0, 2) and not quiet and not intro:
        add(kick(0.55), b)
    if k % 4 == 3 and not quiet and not intro:
        add(tom(110, 0.22), b + BEAT / 2)
    if not intro:
        add(hat(0.06 if quiet else 0.09), b + BEAT / 2)
    # pulsing bass: eighths
    for e in range(2):
        tt0 = b + e * BEAT / 2
        f = root_at(tt0 + 0.01)
        n = int(BEAT / 2 * SR * 0.9); t = np.arange(n) / SR
        saw = 2 * ((f * t) % 1) - 1
        sig = lp(saw, 420 if not quiet else 250) * env(n, 0.004, 0.12)
        add(sig, tt0, 0.13 if not intro else 0.07)
    b += BEAT; k += 1

# soft pad under everything (root + fifth + minor third)
tt = np.arange(N) / SR
pad = np.zeros(N)
for s_i, (s0, f) in enumerate(SECT):
    s1 = SECT[s_i + 1][0] if s_i + 1 < len(SECT) else DUR
    i0, i1 = int(s0 * SR), int(s1 * SR)
    t = tt[i0:i1] - s0
    third = 1.25 if s0 >= 45.8 else 1.2
    ch = sum(np.sin(2 * np.pi * f * 4 * m * t + m) for m in (1, third, 1.5)) / 3
    fade_in = np.minimum(1, t / 0.3); fade_out = np.minimum(1, (s1 - s0 - t) / 0.3)
    pad[i0:i1] = ch * fade_in * fade_out
pad = lp(pad, 1800) * 0.05
out += pad

# bubbles everywhere, quiet
for k in range(70):
    t0 = rng.uniform(0.3, DUR - 1.5)
    add(blip(rng.uniform(500, 1400), 0.035, 0.07), t0)

# hook: strike + boil
add(whoosh(0.35, 0.3), 3.38)
add(snap(0.9), 3.72)
for k in range(16):
    add(blip(rng.uniform(600, 1600), 0.08, 0.08), 3.8 + k * 0.045)
# meet the shrimp
add(bell(880, 0.08, 1.0), 5.0); add(bell(1320, 0.06, 1.0), 5.85)
# clubs + spring loading, latch click, release
add(tom(130, 0.3), 11.3)
add(creak(1.3, 0.14), 12.2)
add(crack(0.25), 15.1)
add(whoosh(0.25, 0.35), 14.95)
add(snap(1.0), 15.17)
for k in range(10):
    add(blip(900 + k * 80, 0.05, 0.03), 16.8 + k * 0.05)
add(bell(1760, 0.08, 0.5), 18.85)
# cavitation: bubbles grow, collapse, flash, second hit
for k in range(14):
    add(blip(rng.uniform(400, 1200), 0.07, 0.1), 22.7 + k * 0.12)
for k in range(8):
    add(blip(1800 - k * 150, 0.06, 0.05), 24.8 + k * 0.12)
sh = np.zeros(int(1.5 * SR))
for f in (2093, 2637, 3136, 4186):
    b_ = bell(f, 0.06, 1.4); sh[:len(b_)] += b_
add(sh, 26.2)
add(boom(0.8), 27.9); add(snap(0.6), 27.9)
# two hits
add(snap(0.8), 29.65); add(snap(0.7), 30.2)
# crab crack, glass shatter
add(crack(0.8), 32.0); add(tom(90, 0.4), 32.0)
add(whoosh(0.2, 0.25), 34.35); add(snap(0.7), 34.57); add(shatter(0.55), 34.6)
# eyes: 12-note rising arpeggio, then 3 notes
scale = [440.0, 493.88, 523.25, 587.33, 659.25, 698.46, 783.99, 880.0, 987.77, 1046.5, 1174.66, 1318.51]
for k, f in enumerate(scale):
    add(bell(f, 0.07, 0.6), 38.0 + k * 0.09)
for k, f in enumerate((440.0, 554.37, 659.25)):
    add(bell(f * 0.5, 0.1, 0.8), 40.25 + k * 0.12)
# colour test: question blips, buzzer, ding
add(blip(600, 0.08, 0.2), 41.6); add(blip(700, 0.08, 0.2), 41.9)
n = int(0.35 * SR); add(np.sign(np.sin(2 * np.pi * 110 * np.arange(n) / SR)) * env(n, 0.005, 0.15) * 0.05, 43.55)
add(bell(1318.5, 0.1, 0.8), 44.55)
# CTA strikes + final A major
add(snap(0.7), 47.1); add(snap(0.7), 48.8)
for f in (220.0, 277.18, 329.63, 440.0):
    n = int(2.5 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * f * t) * env(n, 0.02, 0.9) * 0.07, 48.3)

out = np.tanh(out * 1.1) * 0.8
fo = int(0.8 * SR); out[-fo:] *= np.linspace(1, 0, fo)
pk = np.max(np.abs(out)); out = out / pk * 0.89
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
