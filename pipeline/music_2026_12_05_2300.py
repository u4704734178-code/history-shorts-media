"""Procedural score for the Cadaver Synod short (23:00, 2026-12-05): slow organ chords (additive pipes),
a low funeral bell, wooden gavel knocks, stamp thuds, a blade swish, a river splash, a clanging cell door,
a slow timpani pulse under the prison beat, resolving to a major chord at the end.
Usage: python3 music_2026_12_05_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 49.3
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(897)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# organ: D minor -> Bb -> G minor -> A -> D minor -> F -> D major at the end
CH = [(0.0, (73.42, 146.83, 174.61, 220.0)), (8.35, (58.27, 116.54, 146.83, 174.61)),
      (16.1, (49.0, 98.0, 116.54, 146.83)), (19.55, (55.0, 110.0, 138.59, 164.81)),
      (24.6, (73.42, 146.83, 174.61, 220.0)), (33.35, (55.0, 110.0, 130.81, 164.81)),
      (39.45, (87.31, 174.61, 220.0, 261.63)), (45.45, (73.42, 146.83, 185.0, 220.0))]
org = np.zeros(N)
for k, (t0, fr) in enumerate(CH):
    t1 = CH[k + 1][0] if k + 1 < len(CH) else DUR
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    s = np.zeros(len(seg))
    for f in fr:
        for h, g in ((1, 1.0), (2, 0.5), (3, 0.25), (4, 0.18), (6, 0.08)):
            s += g * np.sin(2 * np.pi * f * h * seg * (1 + 0.0008 * np.sin(2 * np.pi * 5.2 * seg)))
    env = np.minimum(1, seg / 0.5) * np.minimum(1, (seg[-1] - seg) / 0.35 + 0.0001)
    org[i0:i1] += s * env
org = lp(org, 1800, 2)
og = np.interp(tt, [0, 1.0, 4, 8, 16, 24, 27.6, 33, 35.2, 39.4, 45.4, 47, 49.3],
               [0, .55, .5, .55, .6, .5, .65, .55, .45, .55, .7, .75, 0])
out += org / 8 * og

# funeral bell
def bell(f, amp, dur=4.0):
    n = int(dur * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * t) + 0.6 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 1.2)
         + 0.4 * np.sin(2 * np.pi * f * 2.4 * t) * np.exp(-t / 0.6) + 0.3 * np.sin(2 * np.pi * f * 3.0 * t) * np.exp(-t / 0.4))
    return s * np.exp(-t / 1.6) * amp

for tb in (0.25, 4.3, 33.5):
    add(bell(146.83, 0.35), tb)

# wooden knock (gavel)
def knock(amp):
    n = int(0.25 * SR); t = np.arange(n) / SR
    s = bp(rng.normal(0, 1, n), 300, 2400) * np.exp(-t / 0.02)
    s += np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.05)
    return s * amp

add(knock(0.9), 3.4)
add(knock(0.6), 3.62)

# stamp thud
def thud(amp):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 55 + 70 * np.exp(-t / 0.03)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12)
    s += 0.5 * bp(rng.normal(0, 1, n), 200, 1500) * np.exp(-t / 0.03)
    return s * amp

add(thud(0.9), 19.55 + 3.85)   # GUILTY
add(thud(0.8), 24.6 + 2.4)     # VOID
add(thud(0.5), 39.45 + 4.05)   # BANNED

# blade swish then chop
n = int(0.35 * SR); t = np.arange(n) / SR
sw = bp(rng.normal(0, 1, n), 1500, 7000) * np.sin(np.pi * t / t[-1]) ** 2
add(sw, 27.6 + 1.3, 0.35)
add(knock(0.7), 27.6 + 1.65)

# splash
n = int(1.4 * SR); t = np.arange(n) / SR
spl = lp(rng.normal(0, 1, n), 2500, 2) * np.exp(-t / 0.35) * np.minimum(1, t / 0.01)
spl += 0.6 * np.sin(2 * np.pi * 70 * t) * np.exp(-t / 0.15)
add(spl, 27.6 + 4.55, 0.45)

# cell door clang
def clang(amp):
    n = int(2.0 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((233, 0.9), (587, 0.5), (911, 0.3), (1402, 0.2)))
    s += bp(rng.normal(0, 1, n), 800, 5000) * np.exp(-t / 0.02) * 2
    return s * amp * 0.25

add(clang(1.0), 35.15 + 1.75)

# timpani pulse under the prison beat
def timp(amp):
    n = int(0.9 * SR); t = np.arange(n) / SR
    f = 62 + 18 * np.exp(-t / 0.05)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35) * amp

b = 35.3
while b < 39.4:
    add(timp(0.45), b)
    b += 0.75

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.5, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
