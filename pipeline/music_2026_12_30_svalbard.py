"""Arctic ambient score for the Svalbard episode: low drone, wind, sparse bell plucks,
heartbeat pulse under the 'dark secret' part, low booms on the reveals.
Usage: python3 music_2026_12_30_svalbard.py out.wav"""
import sys, numpy as np, wave
from scipy.signal import butter, lfilter

SR, DUR = 48000, 51.0
N = int(SR * DUR); tt = np.arange(N) / SR
rng = np.random.default_rng(4)
out = np.zeros(N)


def lp(x, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)


def add(sig, t0, g=1.0):
    i = int(t0 * SR); j = min(N, i + len(sig))
    if i < N: out[i:j] += sig[:j - i] * g


# drone A1/E2/A2, slow swell, darker in the middle
dr = sum(np.sin(2 * np.pi * f * n * tt + n) / n ** 1.8 for f in (55.0, 82.41, 110.0) for n in range(1, 6))
dr = lp(dr, 600) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.07 * tt))
out += dr * np.interp(tt, [0, 1.5, 22, 24, 35, 38, 49, 51], [0, .09, .09, .12, .12, .08, .07, 0])

# wind
wind = bp(rng.normal(0, 1, N), 300, 1400) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.09 * tt + 1) ** 2)
out += wind * 0.035

# bell plucks (A minor pentatonic, high), sparse
NOTES = [880.0, 1046.5, 1174.7, 1318.5, 1568.0, 1760.0]
def bell(f, a):
    n = int(2.5 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / 0.4)
    return s * np.exp(-t / 0.9) * np.minimum(1, t / 0.004) * a
r = np.random.default_rng(7)
t = 0.4
while t < 50:
    if not (23.5 < t < 35.5):
        add(bell(r.choice(NOTES), 0.05 if t < 23 else 0.04), t)
    t += r.choice([1.1, 1.6, 2.2])

# heartbeat pulse under the dark part
def thump(a):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 45 + 60 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.12) * a
bt = 23.75
while bt < 35.0:
    add(thump(0.5), bt); add(thump(0.32), bt + 0.28); bt += 1.0

# booms on the reveals
def boom(a):
    n = int(1.8 * SR); t = np.arange(n) / SR
    f = 34 + 28 * np.exp(-t / 0.09)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.6) + 0.3 * lp(rng.normal(0, 1, n), 300) * np.exp(-t / 0.3)
    return s * a
for tb, a in ((0.15, 0.6), (23.7, 0.8), (27.07, 0.6), (29.6, 0.6), (39.7, 0.45)):
    add(boom(a), tb)

out *= np.minimum(1, tt / 0.03) * np.clip((DUR - tt) / 1.0, 0, 1)
out = out / np.max(np.abs(out)) * 0.89
st = np.stack([out, np.roll(out, 300)], 1)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype('<i2').tobytes())
print('ok')
