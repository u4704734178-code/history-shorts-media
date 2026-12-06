"""Procedural score for the Project Pigeon short (18:00, 2026-12-06): filtered brass-like march chords, a light
snare march at 112 bpm, missile whooshes, typewriter clicks + carriage bell on the contract, wooden peck ticks
synced to the pecking bird, a rapid tick-run under the dot grid, sonar pings on the target scope, an archive-box
thud, an electronic blip for the vacuum tube, ending on a major chord.
Usage: python3 music_2026_12_06_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 55.6
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(1943)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# brass-ish chords (detuned saws, low-passed): Cm - Ab - Eb - Bb - Cm - G - Ab - Fm - Cm - Ab - C
CH = [(0.0, (65.41, 130.81, 155.56, 196.0)), (4.25, (51.91, 103.83, 130.81, 155.56)),
      (11.07, (77.78, 155.56, 196.0, 233.08)), (15.9, (58.27, 116.54, 146.83, 174.61)),
      (19.85, (65.41, 130.81, 155.56, 196.0)), (29.33, (49.0, 98.0, 123.47, 146.83)),
      (32.97, (51.91, 103.83, 130.81, 155.56)), (38.23, (43.65, 87.31, 130.81, 174.61)),
      (43.2, (65.41, 130.81, 155.56, 196.0)), (46.96, (51.91, 103.83, 130.81, 155.56)),
      (51.28, (65.41, 130.81, 164.81, 196.0))]
pad = np.zeros(N)
for k, (t0, fr) in enumerate(CH):
    t1 = CH[k + 1][0] if k + 1 < len(CH) else DUR
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    s = np.zeros(len(seg))
    for f in fr:
        for det in (-0.004, 0.004):
            ph = (f * (1 + det) * seg) % 1.0
            s += (2 * ph - 1)
    env = np.minimum(1, seg / 0.35) * np.minimum(1, (seg[-1] - seg) / 0.3 + 0.0001)
    pad[i0:i1] += s * env
pad = lp(pad, 900, 2)
pg = np.interp(tt, [0, 0.8, 4, 11, 20, 29, 33, 38, 43.2, 44, 47, 51.3, 54, 55.6],
               [0, .5, .45, .5, .55, .55, .6, .5, .3, .35, .5, .7, .75, 0])
out += pad / 14 * pg


# snare march, 112 bpm: hit on beats, short roll every 4th bar
def snare(amp):
    n = int(0.18 * SR); t = np.arange(n) / SR
    s = bp(rng.normal(0, 1, n), 1500, 7000) * np.exp(-t / 0.045)
    s += 0.5 * np.sin(2 * np.pi * 190 * t) * np.exp(-t / 0.03)
    return s * amp


beat = 60 / 112
for t0, t1, amp in ((0.0, 43.0, 0.16), (47.2, 54.6, 0.12)):
    b = t0; k = 0
    while b < t1:
        add(snare(amp * (1.0 if k % 4 == 0 else 0.6)), b)
        if k % 16 == 14:
            for r in range(6):
                add(snare(amp * 0.35), b + beat / 2 + r * beat / 12)
        b += beat; k += 1


# low kick on downbeats
def kick(amp):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = 48 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.18) * amp


b = 0.0
while b < 43.0:
    add(kick(0.35), b); b += beat * 4


def whoosh(dur, amp):
    n = int(dur * SR); t = np.arange(n) / SR
    s = bp(rng.normal(0, 1, n), 400, 3500) * np.sin(np.pi * t / t[-1]) ** 2
    return s * amp


add(whoosh(1.4, 0.5), 0.3)
add(whoosh(1.2, 0.4), 51.5)
add(kick(0.9), 3.4)  # PIGEONS impact


# typewriter clicks on the contract (scene starts 11.07)
def click(amp, lo=2000, hi=8000, d=0.008):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), lo, hi) * np.exp(-t / d) * amp


for txt, st, du in (('U.S. GOVERNMENT', 0.5, 0.9), ('research contract', 0.9, 0.6), ('PROJECT:', 1.4, 0.4),
                    ('PIGEON', 1.75, 0.5), ('FUNDS:', 2.3, 0.4), ('$25,000', 2.95, 0.9)):
    for k in range(len(txt)):
        add(click(0.45 + 0.2 * rng.random()), 11.07 + st + du * (k + 1) / len(txt) - 0.02)
n = int(1.5 * SR); t = np.arange(n) / SR
ding = (np.sin(2 * np.pi * 2093 * t) + 0.4 * np.sin(2 * np.pi * 5230 * t) * np.exp(-t / 0.2)) * np.exp(-t / 0.5)
add(ding, 11.07 + 3.9, 0.18)


# wooden peck ticks synced to the pecking bird (scene 6 starts 24.07)
def tick(amp, f=1100):
    n = int(0.08 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.012) + 0.5 * bp(rng.normal(0, 1, n), 1500, 5000) * np.exp(-t / 0.006)) * amp


m = 0
while True:
    tl = 1.33 + (m + 0.25) / 2.2
    if tl >= 5.0: break
    add(tick(0.5), 24.07 + tl); m += 1

# tick-run under the dot grid (scene 8 starts 32.97, fill 1.43 -> 3.53)
tl = 1.43
while tl < 3.53:
    add(tick(0.18, 1500 + 400 * rng.random()), 32.97 + tl)
    tl += 0.045


# sonar pings (scene 9 starts 38.23)
def ping(f, amp, dur=1.6):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.45) * np.minimum(1, t / 0.005) * amp


add(ping(1320, 0.22), 38.23 + 0.35)
add(ping(1320, 0.16), 38.23 + 1.9)
add(ping(1760, 0.3), 38.23 + 3.77)


# archive box thud (folder lands 43.2 + 3.05)
def thud(amp):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 55 + 70 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    s += 0.5 * bp(rng.normal(0, 1, n), 200, 1500) * np.exp(-t / 0.03)
    return s * amp


add(thud(0.9), 43.2 + 3.0)
# electronic blips for the vacuum tube (scene 11 starts 46.96)
for k, f in enumerate((880, 1320, 1760)):
    n = int(0.12 * SR); t = np.arange(n) / SR
    sq = np.sign(np.sin(2 * np.pi * f * t)) * np.exp(-t / 0.05)
    add(lp(sq, 4000), 46.96 + 3.35 + k * 0.1, 0.12)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.5, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
