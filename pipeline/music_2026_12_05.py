"""Procedural score for the Molasses Flood short: low string pad, ticking clock up to the burst,
burst boom, rolling rumble under the wave, heartbeat pulse under the cold/toll, soft resolve.
Usage: python3 music_2026_12_05.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 59.3
N = int(SR * DUR)
tt = np.arange(N) / SR
rng = np.random.default_rng(5)
out = np.zeros(N)


def add(sig, t0, gain=1.0):
    i = int(t0 * SR)
    if i >= N: return
    j = min(N, i + len(sig))
    out[i:j] += sig[:j - i] * gain


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


# pad: detuned saws, A minor -> F -> D minor -> E -> A minor
CH = [(0.0, (110.0, 130.81, 164.81)), (15.45, (87.31, 130.81, 174.61)), (24.35, (73.42, 110.0, 174.61)),
      (35.8, (82.41, 123.47, 164.81)), (47.1, (87.31, 110.0, 130.81)), (51.75, (110.0, 130.81, 164.81))]
pad = np.zeros(N)
for k, (t0, fr) in enumerate(CH):
    t1 = CH[k + 1][0] if k + 1 < len(CH) else DUR
    i0, i1 = int(t0 * SR), int(t1 * SR)
    seg = np.arange(i1 - i0) / SR
    s = np.zeros(len(seg))
    for f in fr:
        for det in (-0.6, 0.6):
            ph = (f + det) * seg
            s += 2 * (ph % 1) - 1
    env = np.minimum(1, seg / 0.4) * np.minimum(1, (seg[-1] - seg) / 0.4 + 0.0001)
    pad[i0:i1] += s * env
pad = lp(pad, 700, 3)
pg = np.interp(tt, [0, 1, 21, 24.3, 24.6, 32, 36, 43, 47, 52, 56, 59.3],
               [0, .05, .06, .07, .03, .05, .07, .08, .06, .07, .06, 0])
out += pad / 6 * pg * 6

# ticking clock: 2 ticks/s, quiet then louder into the burst
def tick(amp, hi=True):
    n = int(0.05 * SR); t = np.arange(n) / SR
    return bp(rng.normal(0, 1, n), 2500 if hi else 1500, 7000) * np.exp(-t / 0.006) * amp

k = 0
while True:
    b = 5.4 + k * 0.5
    if b >= 23.55: break
    amp = 0.12 if b < 21.35 else 0.28
    add(tick(amp, k % 2 == 0), b)
    k += 1

# booms
def boom(amp, dur=1.8):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 36 + 34 * np.exp(-t / 0.08)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.6)
    s += 0.4 * lp(rng.normal(0, 1, n), 500) * np.exp(-t / 0.3)
    return s * amp

for tb, a in ((0.3, 0.55), (3.5, 0.6), (23.6, 1.0), (43.2, 0.6), (49.6, 0.55)):
    add(boom(a), tb)

# crack at the burst: metal tearing
n = int(0.9 * SR); t = np.arange(n) / SR
crack = bp(rng.normal(0, 1, n), 600, 4000) * np.exp(-t / 0.18) * (1 + 0.6 * np.sin(2 * np.pi * 37 * t))
add(crack, 23.58, 0.35)

# rumble under the wave
i0, i1 = int(24.0 * SR), int(36.0 * SR)
rum = lp(np.cumsum(rng.normal(0, 1, i1 - i0)) * 0.02, 160, 2)
rum -= lp(rum, 20, 1)
seg = np.arange(i1 - i0) / SR
renv = np.interp(seg, [0, 0.8, 7.5, 9.5, 12], [0, 1, 0.9, 0.5, 0])
out[i0:i1] += rum / (np.max(np.abs(rum)) + 1e-9) * renv * 0.55

# heartbeat pulse, 66 bpm, cold -> toll
def thump(amp):
    n = int(0.3 * SR); t = np.arange(n) / SR
    f = 48 + 60 * np.exp(-t / 0.02)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.09) * amp

b = 36.1
while b < 47.0:
    add(thump(0.5), b); add(thump(0.32), b + 0.26)
    b += 60 / 66

# soft bell notes at the end (A minor arpeggio)
def bell(f, amp):
    n = int(2.5 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.3)
    return s * np.exp(-t / 0.9) * amp

for k, (tb, f) in enumerate(((51.8, 440.0), (52.7, 523.25), (53.6, 659.25), (55.6, 440.0), (57.9, 329.63))):
    add(bell(f, 0.12), tb)

out *= np.minimum(1, tt / 0.02) * np.clip((DUR - tt) / 1.5, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 240)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
