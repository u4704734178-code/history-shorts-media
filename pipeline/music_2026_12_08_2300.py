"""Procedural score for the wood frog short (23:00, 2026-12-08): glassy B-minor music-box waltz (3/4, 84 bpm)
over a cold wind bed, ice creaks, crack + shatter on the hook, a thump of life, leaf rustles, frost shimmer, a rising
freeze creak, vital-signs beeps that end in a flatline and a beat of silence, a pumping liver thump and a sugar
sparkle glissando, crystal 'tings', month ticks and a falling thermometer tone; at spring the key turns to B major
with birdsong, drips, a returning heartbeat, hop boings and wood-frog clucks, ending on a B major chord.
Usage: python3 music_2026_12_08_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 52.6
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


def bell(f, amp=0.15, dur=1.2):
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) + 0.45 * np.sin(2 * np.pi * f * 3.01 * t) * np.exp(-t / 0.25) + 0.2 * np.sin(2 * np.pi * f * 5.2 * t) * np.exp(-t / 0.08)
    return s * env(n, 0.002, dur / 3) * amp


def blip(f, amp=0.12, dur=0.12, up=1.5):
    n = int(dur * SR); t = np.arange(n) / SR
    ff = f * (1 + up * t / dur)
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * env(n, 0.002, dur / 3) * amp


def thump(amp=0.6, f0=60):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = f0 + 50 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.12) * amp


def crack(amp=0.6):
    n = int(0.3 * SR); s = np.zeros(n)
    for k in range(6):
        i = int(k * 0.02 * SR); m = int(0.03 * SR)
        s[i:i + m] += bp(rng.normal(0, 1, m), 1500, 7000) * env(m, 0.0003, 0.006) * (1 - k * 0.12)
    return s * amp


def shatter(amp=0.5):
    s = np.zeros(int(1.4 * SR)); s[:int(0.3 * SR)] += crack(1.2)
    for k in range(24):
        b = bell(rng.uniform(2500, 7500), 0.12, 0.35); i = int(rng.uniform(0.02, 0.9) * SR)
        s[i:i + len(b)] += b[:len(s) - i]
    return s * amp


def creak(dur=1.3, amp=0.12, lo=200, hi=900):
    s = np.zeros(int(dur * SR)); n_t = 24
    for k in range(n_t):
        u = k / (n_t - 1); b = blip(lo + (hi - lo) * u, 0.6, 0.03)
        i = int(u * (dur - 0.05) * SR); s[i:i + len(b)] += b
    return s * amp


def rustle(dur=0.4, amp=0.1):
    n = int(dur * SR)
    return bp(rng.normal(0, 1, n), 1200, 5000) * np.sin(np.pi * np.arange(n) / n) ** 3 * amp


def chirp(f=3200, amp=0.05):
    n = int(0.09 * SR); t = np.arange(n) / SR
    ff = f * (1 + 0.35 * np.sin(np.pi * t / 0.09))
    return np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.sin(np.pi * t / 0.09) * amp


def croak(amp=0.2):
    n = int(0.22 * SR); t = np.arange(n) / SR
    s = np.sign(np.sin(2 * np.pi * 180 * t)) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 28 * t)))
    return bp(s, 250, 1400) * env(n, 0.01, 0.1) * amp


def boing(amp=0.12):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = 220 + 500 * t / 0.35 + 40 * np.sin(2 * np.pi * 14 * t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.12) * amp


# wind bed (winter part), swelling
n = N; w = lp(rng.normal(0, 1, n), 700) - lp(rng.normal(0, 1, n), 150)
tt = np.arange(n) / SR
wenv = (0.5 + 0.5 * np.sin(tt * 0.9) * np.sin(tt * 0.37 + 1)) * np.clip((37.9 - tt) / 0.8, 0, 1)
wenv[(tt > 20.4) & (tt < 21.6)] *= 0.2
out += w * wenv * 0.05

# music box waltz: B minor (winter) -> B major (spring)
BEAT = 60 / 84
CH = [(0.0, [246.94, 293.66, 369.99]), (5.3, [196.0, 246.94, 293.66]), (9.8, [164.81, 196.0, 246.94]),
      (14.0, [185.0, 233.08, 277.18]), (17.55, [246.94, 293.66, 369.99]), (21.6, [196.0, 246.94, 293.66]),
      (25.55, [164.81, 196.0, 246.94]), (31.45, [185.0, 233.08, 277.18]), (37.6, [246.94, 311.13, 369.99]),
      (39.35, [164.81, 207.65, 246.94]), (46.25, [185.0, 233.08, 277.18]), (49.05, [246.94, 311.13, 369.99])]


def chord_at(t):
    c = CH[0][1]
    for s0, cc in CH:
        if t >= s0: c = cc
    return c


b = 0.0; k = 0
while b < DUR - 1.0:
    silent = 20.4 <= b < 21.6
    if not silent:
        c = chord_at(b + 0.01)
        if k % 3 == 0:
            add(bell(c[0] * 0.5, 0.09, 1.6), b)
        notes = [c[1] * 2, c[2] * 2, c[0] * 4]
        nb = notes[k % 3] if (k // 3) % 2 == 0 else notes[(2 - k % 3)]
        add(bell(nb, 0.055 if b < 37.6 else 0.06, 1.0), b + (BEAT / 2 if k % 3 == 2 else 0))
        if b >= 37.6:  # spring: light pizz pulse
            add(blip(c[0], 0.05, 0.15, 0.0), b + BEAT / 2)
    b += BEAT; k += 1

# hook: creaks, cracks, shatter, thump of life
add(creak(1.6, 0.08, 120, 400), 0.4)
for k, t0 in enumerate((3.05, 3.4, 3.75, 4.0)): add(crack(0.35 + 0.1 * k), t0)
add(shatter(0.6), 4.15)
add(thump(0.7), 4.45); add(thump(0.5), 4.7)
# map: dot sparkle, pin ding
for k in range(12): add(bell(1500 + k * 90, 0.025, 0.3), 6.8 + k * 0.12)
add(bell(1975.5, 0.09, 1.0), 8.55)
# leaves rustle, frost shimmer
for k in range(9): add(rustle(0.35, 0.08), 10.7 + k * 0.22)
for f in (2349.3, 2793.8, 2960.0, 3729.3): add(bell(f, 0.05, 1.5), 12.8 + rng.uniform(0, 0.25))
# freezing creak while ice fills to 2/3
add(creak(2.0, 0.1, 150, 700), 15.0)
add(bell(1174.7, 0.08, 1.0), 16.35)
# eyes go white: glassy tone; monitor beeps then flatline
add(bell(2489.0, 0.05, 1.2), 18.05)
for t0 in (18.6, 19.46, 20.37):
    n_ = int(0.09 * SR); add(np.sin(2 * np.pi * 1000 * np.arange(n_) / SR) * env(n_, 0.002, 0.05) * 0.07, t0)
n_ = int(1.15 * SR); tf = np.arange(n_) / SR
add(np.sin(2 * np.pi * 1000 * tf) * np.minimum(1, tf / 0.01) * np.minimum(1, (1.15 - tf) / 0.05) * 0.04, 20.42)
# why doesn't it die? question blips; liver pump; sugar glissando
add(blip(500, 0.06, 0.2), 22.0); add(blip(620, 0.06, 0.25), 22.6)
for k in range(5): add(thump(0.35, 70), 23.45 + k / 2.2)
for k in range(18): add(bell(1200 * 2 ** (k / 12), 0.03, 0.4), 24.2 + k * 0.06)
# antifreeze: sugar ticks, ice tings around the cells, ding / buzzer
for k in range(10): add(blip(1800 + 60 * k, 0.025, 0.04), 25.9 + k * 0.12)
for k in range(14): add(bell(rng.uniform(3000, 5200), 0.035, 0.4), 28.8 + k * 0.09)
add(bell(1318.5, 0.09, 0.8), 28.85)
n_ = int(0.3 * SR); add(np.sign(np.sin(2 * np.pi * 110 * np.arange(n_) / SR)) * env(n_, 0.005, 0.12) * 0.04, 30.55)
# Alaska: month ticks, thermometer falling tone, thud on -18
for j in range(7): add(blip(700 + 50 * j, 0.06, 0.06, 0.2), 31.45 + 1.0 + j * 0.33)
n_ = int(1.6 * SR); tf = np.arange(n_) / SR
add(np.sin(2 * np.pi * np.cumsum(900 - 500 * tf / 1.6) / SR) * np.sin(np.pi * tf / 1.6) * 0.035, 35.15)
add(thump(0.5, 50), 35.3)
# spring: birds, drips
for k in range(7): add(chirp(rng.uniform(2800, 4200), 0.045), 37.85 + k * 0.17 + rng.uniform(0, 0.05))
for k in range(8): add(blip(rng.uniform(900, 1500), 0.05, 0.06, 2.0), 38.2 + k * 0.17)
# thaw: warm swell, heartbeat returns, brain shimmer, leg kicks
n_ = int(2.0 * SR); tf = np.arange(n_) / SR
add(lp(rng.normal(0, 1, n_), 400) * np.sin(np.pi * tf / 2.0) * 0.05, 39.4)
for k in range(9):
    t0 = 41.9 + k / 1.3
    add(thump(0.45, 55), t0); add(thump(0.3, 50), t0 + 0.18)
for f in (1479.98, 1864.66, 2217.46): add(bell(f, 0.05, 1.2), 43.55)
for k in range(3): add(boing(0.08), 44.6 + k * 0.55)
# hops + clucks
for t0 in (46.25, 47.05, 47.85): add(boing(0.12), t0)
for k in range(4): add(croak(0.12), 47.9 + k * 0.3)
# end chord B major
for f in (123.47, 246.94, 311.13, 369.99, 493.88):
    n_ = int(2.6 * SR); tf = np.arange(n_) / SR
    add(np.sin(2 * np.pi * f * tf) * env(n_, 0.03, 1.0) * 0.06, 49.95)
add(bell(987.77, 0.08, 1.5), 51.5)

out = np.tanh(out * 1.1) * 0.8
fo = int(0.8 * SR); out[-fo:] *= np.linspace(1, 0, fo)
out = out / np.max(np.abs(out)) * 0.89
with wave.open(sys.argv[1], 'wb') as w_:
    w_.setnchannels(1); w_.setsampwidth(2); w_.setframerate(SR)
    w_.writeframes((out * 32767).astype(np.int16).tobytes())
