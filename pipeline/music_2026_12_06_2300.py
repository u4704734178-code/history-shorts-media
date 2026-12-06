"""Procedural score for the Greenland shark short (23:00, 2026-12-06): deep cold drone in D minor (filtered saws +
sub), slow glassy celesta pulse at 66 bpm, whale-like low glides, bubble pops, ice-crack hits on the reveals
(EXISTED, NO BONY GROWTH RINGS, 392, LONGEST-LIVED), odometer clicks under the year/age counters, a soft lock click
on the lens core, ending on a D major chord.
Usage: python3 music_2026_12_06_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 50.4
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(1624)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# drone chords: Dm - Bb - Gm - A - Dm - F - Bb - Gm - A - D
CH = [(0.0, (36.71, 73.42, 87.31, 110.0)), (4.9, (29.14, 58.27, 73.42, 87.31)),
      (12.1, (49.0, 98.0, 116.54, 146.83)), (17.5, (55.0, 110.0, 138.59, 164.81)),
      (23.5, (36.71, 73.42, 87.31, 110.0)), (27.0, (43.65, 87.31, 110.0, 130.81)),
      (30.2, (29.14, 58.27, 73.42, 87.31)), (35.5, (49.0, 98.0, 116.54, 146.83)),
      (39.3, (55.0, 110.0, 138.59, 164.81)), (46.35, (36.71, 73.42, 92.5, 110.0))]
pad = np.zeros(N)
for k, (t0, fr) in enumerate(CH):
    t1 = CH[k + 1][0] if k + 1 < len(CH) else DUR
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    s = np.zeros(len(seg))
    for f in fr:
        for det in (-0.003, 0.003):
            ph = (f * (1 + det) * seg) % 1.0
            s += (2 * ph - 1)
        s += 1.5 * np.sin(2 * np.pi * f * seg) if f < 60 else 0
    env = np.minimum(1, seg / 0.6) * np.minimum(1, (seg[-1] - seg) / 0.4 + 0.0001)
    pad[i0:i1] += s * env
pad = lp(pad, 600, 2)
pg = np.interp(tt, [0, 1.0, 4.9, 12, 17.5, 27, 30.2, 35.5, 39.3, 46.35, 49, 50.4],
               [0, .6, .55, .55, .6, .6, .7, .65, .55, .75, .8, 0])
out += pad / 12 * pg


# glassy celesta pulse (D minor pentatonic arpeggio), 66 bpm eighths
def bell(f, amp, dur=1.4):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.15) + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.05)
    return s * np.exp(-t / 0.45) * np.minimum(1, t / 0.003) * amp


ARP = [587.33, 698.46, 880.0, 1046.5, 880.0, 698.46, 783.99, 698.46]
step = 60 / 66 / 2
b = 0.0; k = 0
while b < DUR - 1.2:
    if not (46.0 < b < 46.4):
        add(bell(ARP[k % 8], 0.055 if b < 46.35 else 0.07), b)
    b += step; k += 1


# whale-like low glides
def glide(f0, f1, dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 + (f1 - f0) * (t / dur) ** 1.5
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return lp(s, 1200) * np.sin(np.pi * t / dur) ** 2 * amp


for t0, f0, f1, du in ((5.2, 180, 320, 2.6), (12.4, 300, 200, 2.2), (27.2, 160, 260, 2.4), (39.6, 240, 330, 2.0), (46.6, 200, 360, 2.6)):
    add(glide(f0, f1, du, 0.12), t0)


# bubbles
def bubble(f, amp):
    n = int(0.12 * SR); t = np.arange(n) / SR
    fr = f * (1 + 2.5 * t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / 0.03) * amp


for c in (0.2, 4.85, 12.05, 17.45, 23.45, 26.95, 30.15, 35.45, 39.25, 46.3):
    for k in range(5):
        add(bubble(500 + 900 * rng.random(), 0.12), c + k * 0.05 + 0.03 * rng.random())


# ice-crack hits
def crack(amp):
    n = int(1.2 * SR); t = np.arange(n) / SR
    s = hp(rng.normal(0, 1, n), 1800) * np.exp(-t / 0.05)
    f = 45 + 60 * np.exp(-t / 0.04)
    s += 1.6 * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35)
    for k in range(6):
        i = int(rng.random() * 0.08 * SR)
        s[i:i + 200] += hp(rng.normal(0, 1, 200), 3000) * 0.8
    return s * amp


add(crack(0.75), 4.15)            # EXISTED
add(crack(0.5), 12.1 + 2.85)      # NO BONY GROWTH RINGS
add(crack(0.75), 30.2 + 2.5)      # 392
add(crack(0.6), 35.5 + 1.8)       # LONGEST-LIVED


# odometer clicks
def click(amp, lo=2000, hi=8000, d=0.006):
    n = int(0.04 * SR); t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), lo, hi) * np.exp(-t / d) * amp


def eio(x): return x * x * (3 - 2 * x)


prev = 2026
for i in range(1, 200):
    x = i / 199
    yr = int(round(2026 - 250 * eio(x)))
    if yr // 10 != prev // 10:
        add(click(0.35), 2.3 + 1.9 * x)
    prev = yr
prev = 0
for i in range(1, 200):
    x = i / 199
    n = int(round(392 * eio(x)))
    if n // 8 != prev // 8:
        add(click(0.3), 30.2 + 0.9 + 1.6 * x)
    prev = n

# lock click on the lens core (scene 5 at 23.5 + 1.95)
add(click(0.9, 800, 5000, 0.01), 23.5 + 2.0)
add(click(0.7, 1500, 6000, 0.008), 23.5 + 2.08)

# final D major chord swell
n = int(4.0 * SR); t = np.arange(n) / SR
ch = sum(np.sin(2 * np.pi * f * t) for f in (293.66, 369.99, 440.0, 587.33)) * np.minimum(1, t / 0.8) * np.exp(-t / 2.5)
add(ch, 46.4, 0.05)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.5, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
