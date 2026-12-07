"""Procedural score for the Defenestration of Prague short (18:00, 2026-12-07): D-minor string pad, plucked
harpsichord arpeggios at 100 bpm (baroque colour for 1618), whooshes for the throws and falls, soft landing thuds,
a sword clash, a small 'aah' choir for the angels, a comic splat for the manure, a brass-like fanfare for the
ennoblement, war drums for the spreading war, ending on D major.
Usage: python3 music_2026_12_07_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 57.3
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(1618)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# chord plan (root-position triads, bass + upper voices), one per scene
CH = [(0.0, (73.42, 146.83, 174.61, 220.0)),          # Dm
      (4.3, (58.27, 116.54, 146.83, 174.61)),         # Bb
      (7.1, (87.31, 174.61, 220.0, 261.63)),          # F
      (9.55, (73.42, 146.83, 174.61, 220.0)),         # Dm
      (13.6, (49.0, 98.0, 116.54, 146.83)),           # Gm
      (17.25, (55.0, 110.0, 138.59, 164.81)),         # A
      (22.9, (73.42, 146.83, 174.61, 220.0)),         # Dm
      (29.65, (87.31, 174.61, 220.0, 261.63)),        # F
      (33.6, (65.41, 130.81, 164.81, 196.0)),         # C
      (37.6, (58.27, 116.54, 146.83, 174.61)),        # Bb
      (40.9, (87.31, 174.61, 220.0, 261.63)),         # F
      (44.55, (73.42, 146.83, 174.61, 220.0)),        # Dm
      (48.7, (58.27, 116.54, 146.83, 174.61)),        # Bb
      (50.6, (55.0, 110.0, 138.59, 164.81)),          # A
      (53.45, (73.42, 146.83, 185.0, 220.0))]         # D major


def chord_at(t):
    c = CH[0][1]
    for t0, fr in CH:
        if t >= t0: c = fr
    return c


# string pad: detuned saws, low-passed
pad = np.zeros(N)
for k, (t0, fr) in enumerate(CH):
    t1 = CH[k + 1][0] if k + 1 < len(CH) else DUR
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    s = np.zeros(len(seg))
    for f in fr:
        for det in (-0.004, 0.004):
            ph = (f * (1 + det) * seg) % 1
            s += (2 * ph - 1) * 0.5
    env = np.minimum(1, seg / 0.35) * np.minimum(1, (seg[-1] - seg) / 0.25 + 0.0001)
    pad[i0:i1] += s * env
pad = lp(pad, 900, 2)
pg = np.interp(tt, [0, 0.8, 9.5, 17, 22.9, 29.6, 37.6, 44.5, 50, 53.4, 55, DUR],
               [0, .5, .45, .55, .6, .4, .5, .55, .75, .8, .7, 0])
out += pad / 10 * pg


# harpsichord pluck: bright decaying harmonics
def pluck(f, amp, dur=0.7):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((0.9 ** h) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (3 + h * 1.6)) for h in range(1, 9))
    s *= np.minimum(1, t / 0.002)
    return s * amp


BEAT = 60 / 100 / 2      # eighth notes at 100 bpm
b = 0.0
k = 0
while b < 53.4:
    if not (44.55 <= b < 47.0):   # a breath before the war drums
        fr = chord_at(b)
        pat = [fr[1], fr[2], fr[3], fr[2] * 2, fr[3], fr[2], fr[1] * 2, fr[3]]
        f = pat[k % 8]
        add(pluck(f * 2 if f < 200 else f, 0.16 if k % 4 else 0.22), b)
    b += BEAT
    k += 1
add(pluck(293.66, 0.3, 2.0), 53.45)
add(pluck(369.99, 0.25, 2.0), 53.5)
add(pluck(440.0, 0.25, 2.0), 53.55)


def whoosh(dur, amp, up=False):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    lo = np.linspace(300, 2500, n) if up else np.linspace(2500, 300, n)
    y = np.zeros(n)
    for i in range(0, n, 2400):
        j = min(n, i + 2400)
        y[i:j] = bp(x[i:j], max(100, lo[i] * 0.6), lo[i] * 1.6)
    return y * np.sin(np.pi * t / t[-1]) ** 2 * amp


def thud(amp):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 50 + 60 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.1)
    s += 0.4 * lp(rng.normal(0, 1, n), 900) * np.exp(-t / 0.04)
    return s * amp


def clang(amp):
    n = int(1.6 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((1250, 0.5), (2010, 0.35), (3170, 0.25), (4430, 0.15)))
    s += bp(rng.normal(0, 1, n), 2000, 9000) * np.exp(-t / 0.015) * 3
    return s * amp * 0.2


# hook: glass tinkle + three whooshes as the men are thrown
for i in range(14):
    f = rng.uniform(2500, 6000)
    n = int(0.4 * SR); t = np.arange(n) / SR
    add(np.sin(2 * np.pi * f * t) * np.exp(-t / 0.08) * 0.08, 2.55 + rng.uniform(0, 0.35))
for i, t0 in enumerate((2.55, 2.83, 3.11)):
    add(whoosh(0.7, 0.5), t0)
add(clang(1.0), 4.3 + 1.35)                    # crossed swords
add(thud(0.6), 9.55 + 5.85)                    # storming
add(whoosh(1.1, 0.4, up=True), 9.55 + 5.6)     # portcullis
for k in range(3):                             # medallions drop
    add(whoosh(0.55, 0.35), 17.25 + 3.6 + k * 0.2)
for k in range(3):                             # the fall + landing
    add(whoosh(1.25, 0.55), 22.9 + 0.9 + k * 0.3)
    add(thud(0.8), 22.9 + 2.15 + k * 0.3)
add(pluck(587.33, 0.3, 1.2), 22.9 + 5.8)       # survived: bright pluck
add(pluck(880.0, 0.25, 1.2), 22.9 + 5.95)

# angel choir: vowel-ish formants on an F chord
n = int(2.4 * SR); t = np.arange(n) / SR
ch = np.zeros(n)
for f in (349.23, 440.0, 523.25):
    ph = (f * t * (1 + 0.004 * np.sin(2 * np.pi * 5 * t))) % 1
    ch += 2 * ph - 1
ch = bp(ch, 600, 1300) + 0.6 * bp(ch, 250, 450)
ch *= np.minimum(1, t / 0.4) * np.minimum(1, (t[-1] - t) / 0.8)
add(ch, 29.65 + 0.5, 0.35)

# manure splat
n = int(0.6 * SR); t = np.arange(n) / SR
spl = lp(rng.normal(0, 1, n), 700, 2) * np.exp(-t / 0.09) * 2
spl += np.sin(2 * np.pi * (140 * np.exp(-t / 0.1) + 40) * t) * np.exp(-t / 0.12)
add(spl, 29.65 + 6.9, 0.5)


# fanfare: brass-like (odd/even harmonics, slow attack) on Bb then F
def brass(f, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    s = sum((1 / h) * np.sin(2 * np.pi * f * h * t) for h in range(1, 7))
    return lp(s, 2200) * np.minimum(1, t / 0.05) * np.minimum(1, (t[-1] - t) / 0.2) * amp


for f, d0 in ((233.08, 0.0), (293.66, 0.18), (349.23, 0.36)):
    add(brass(f, 0.9 - d0, 0.12), 37.6 + 1.4 + d0)
for f in (349.23, 440.0, 523.25):
    add(brass(f, 1.2, 0.1), 37.6 + 3.35)


# war drums
def drum(amp, f0=70):
    n = int(0.7 * SR); t = np.arange(n) / SR
    f = f0 + 40 * np.exp(-t / 0.04)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.22)
    s += 0.3 * bp(rng.normal(0, 1, n), 150, 1200) * np.exp(-t / 0.03)
    return s * amp


tb = 44.55 + 1.3
step = 0.6
while tb < 53.3:
    add(drum(0.55), tb)
    tb += step
    step = max(0.3, step * 0.95)
add(drum(1.0, 55), 44.55 + 7.6)                # "eight million"
add(drum(0.8, 50), 53.45)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.5, 0, 1)
out = hp(out, 35)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
