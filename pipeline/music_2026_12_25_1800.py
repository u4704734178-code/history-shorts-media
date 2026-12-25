"""Procedural score for the pen-cap-hole short (18:00 everyday/cartoon slot, 2026-12-25): bubbly F-major groove at
112 bpm (F-C-Dm-Bb) with a plucked (Karplus-Strong) lead, marimba chord stabs, plucked bass, finger snaps on 2 and 4,
soft shaker; cartoon stings: a pop on every caption, a ding on the glowing vent, hair-dryer whirr +
THWACK on the X, a hero fanfare for SAVE A LIFE, chomps, a slide whistle down the tube + OOPS boing, air whooshes
through the vent, a stamp thwack, a sneaky glide for the secret hole, magnifier whoosh, pen scribble, gauge glides,
a buzzer on the NO sign and a sparkle lift on EVERY DAY.
Usage: python3 music_2026_12_25_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 48.4
N = int(SR * DUR)
rng = np.random.default_rng(1225)
out = np.zeros((N, 2))
BEAT = 60 / 116


def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    out[i:j, 0] += sig[:j - i] * gain * l * 1.41
    out[i:j, 1] += sig[:j - i] * gain * r * 1.41


def lp(x, fc): b, a = butter(2, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc): b, a = butter(2, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def env(n, att, dec): t = np.arange(n) / SR; return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def marimba(m, amp=0.08, dec=0.28):
    n = int(SR * 0.9); t = np.arange(n) / SR; f = mtof(m)
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.05)
    return y * env(n, 0.002, dec) * amp


def bass(m, amp=0.16):
    n = int(SR * 0.45); t = np.arange(n) / SR; f = mtof(m)
    y = np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)
    return y * env(n, 0.004, 0.16) * amp


def clap(amp=0.12):
    n = int(SR * 0.18); y = np.zeros(n)
    for k in range(3):
        i = int(k * 0.011 * SR); y[i:] += rng.normal(0, 1, n - i) * env(n - i, 0.001, 0.02 if k < 2 else 0.06)
    return bp(y, 900, 4000) * amp


def hat(amp=0.025):
    n = int(SR * 0.06); return hp(rng.normal(0, 1, n), 7000) * env(n, 0.001, 0.015) * amp


def kick(amp=0.35):
    n = int(SR * 0.3); t = np.arange(n) / SR
    f = 50 + 90 * np.exp(-t / 0.03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.12) * amp


def popsnd(amp=0.14, f0=500):
    n = int(SR * 0.12); t = np.arange(n) / SR
    f = f0 * (1 + 2.5 * np.exp(-t / 0.02))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.04) * amp


def glide(f0, f1, dur, amp=0.08, shape='sine'):
    n = int(SR * dur); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.sin(ph) if shape == 'sine' else np.sign(np.sin(ph)) * 0.5
    return y * np.minimum(1, t / 0.02) * np.minimum(1, (dur - t) / 0.05) * amp


def noise_sweep(dur, amp=0.1, lo=300, hi=5000, up=True):
    n = int(SR * dur); y = rng.normal(0, 1, n); out_ = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        q = i / n if up else 1 - i / n
        fc = lo * (hi / lo) ** q
        out_[i:i + blk] = bp(y[i:i + blk], fc * 0.7, min(fc * 1.4, SR / 2 - 100))
    t = np.arange(n) / SR
    return out_ * np.sin(np.pi * t / dur) * amp


def thwack(amp=0.4):
    n = int(SR * 0.25)
    return (bp(rng.normal(0, 1, n), 200, 2500) * env(n, 0.001, 0.04) + kick(1.0)[:n] * 0.8) * amp


def boing(amp=0.12, f0=180):
    n = int(SR * 0.6); t = np.arange(n) / SR
    f = f0 * (1 + 0.35 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.25)) * (1 + t)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.003, 0.25) * amp


def drip(amp=0.08, f0=900):
    n = int(SR * 0.12); t = np.arange(n) / SR
    f = f0 * (1 + 1.5 * t / 0.12)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.035) * amp


def splash(amp=0.18):
    n = int(SR * 0.7); return bp(rng.normal(0, 1, n), 500, 6000) * env(n, 0.005, 0.2) * amp


def chomp(amp=0.18):
    n = int(SR * 0.09); return bp(rng.normal(0, 1, n), 300, 1800) * env(n, 0.001, 0.025) * amp


def ding(m=96, amp=0.09):
    n = int(SR * 1.2); t = np.arange(n) / SR; f = mtof(m)
    return (np.sin(2 * np.pi * f * t) + 0.4 * np.sin(2 * np.pi * f * 2.76 * t)) * env(n, 0.002, 0.45) * amp


def zap(amp=0.06):
    return glide(2400, 600, 0.25, amp, 'square')


def whirr(dur, amp=0.035):
    n = int(SR * dur); t = np.arange(n) / SR
    y = np.sign(np.sin(2 * np.pi * 60 * t)) * (0.5 + 0.5 * np.sin(2 * np.pi * 12 * t))
    return lp(y, 1200) * np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.1) * amp


def pluck(m, amp=0.07, dur=0.5):
    f = mtof(m); n = int(SR * dur); p_ = max(2, int(SR / f))
    buf = rng.uniform(-1, 1, p_); y = np.zeros(n)
    for i in range(n):
        y[i] = buf[i % p_]
        buf[i % p_] = 0.5 * (buf[i % p_] + buf[(i + 1) % p_]) * 0.996
    return y * amp


def snap(amp=0.1):
    n = int(SR * 0.08); return bp(rng.normal(0, 1, n), 1800, 6000) * env(n, 0.0005, 0.012) * amp


def shaker(amp=0.02):
    n = int(SR * 0.07); return hp(rng.normal(0, 1, n), 5000) * env(n, 0.008, 0.02) * amp


def tick(amp=0.05):
    n = int(SR * 0.03); return hp(rng.normal(0, 1, n), 3000) * env(n, 0.0005, 0.004) * amp


# ---------- groove ----------
CH = [(65, 69, 72), (60, 64, 67), (62, 65, 69), (58, 62, 65)]  # F C Dm Bb
BASS = [41, 36, 38, 34]
MEL = [77, 79, 81, 77, 76, 72, 74, 76, 74, 77, 81, 79, 77, 74, 70, 74]
_pl = {}
t = 0.0
step = 0
while t < DUR - 0.6:
    bar = int(t / (4 * BEAT)) % 4
    b = step % 8
    if b % 2 == 0:
        beat = b // 2
        add(bass(BASS[bar] + (12 if beat == 3 else 0)), t, 0.9)
        if beat in (0, 2): add(kick(0.3), t, 0.7)
        if beat in (1, 3): add(snap(0.12), t, 0.9, 0.15)
    add(shaker(), t, 1.0, -0.3 if b % 2 else 0.3)
    if b in (0, 2, 3, 5, 6):
        m = MEL[(step * 3 // 2) % 16]
        if m not in _pl: _pl[m] = pluck(m, 0.06)
        add(_pl[m], t, 1.0, 0.25)
    if b in (1, 5):
        for k, m in enumerate(CH[bar]):
            add(marimba(m + 12, 0.028, 0.16), t + k * 0.01, 1.0, -0.25)
    t += BEAT / 2
    step += 1

# ---------- stings ----------
for tt in (0.05, 0.65, 1.7, 2.5, 2.75, 4.35, 6.25, 7.05, 7.85, 9.5, 11.95, 14.45, 15.3, 17.75, 18.55, 21.35, 22.25,
           22.95, 26.05, 26.85, 28.5, 29.05, 30.85, 31.2, 33.45, 34.6, 35.65, 37.0, 37.55, 40.75, 41.65, 43.85, 44.6,
           45.75, 46.55):
    add(popsnd(0.11, 520 + rng.uniform(-80, 120)), tt, 1.0, rng.uniform(-0.4, 0.4))
add(ding(96), 1.15, 1.0, 0.2)                                   # vent hole glows
add(whirr(0.9, 0.04), 2.5, 1.0, -0.3)                           # hair dryer
add(thwack(0.4), 3.3, 1.0)                                      # big X
for k, m in enumerate((72, 76, 79, 84)): add(marimba(m, 0.07, 0.4), 5.05 + k * 0.09, 1.0)  # hero fanfare
for k in range(4): add(chomp(0.15), 6.75 + k * 0.5, 1.0, (-1) ** k * 0.3)                # chomps
add(glide(1400, 400, 1.0, 0.05), 11.2, 1.0)                     # slide whistle down the tube
add(boing(0.12, 190), 11.3, 1.0)                                # OOPS
for k in range(5): add(noise_sweep(0.5, 0.05, 500, 5000), 15.3 + k * 0.9, 1.0, (-1) ** k * 0.3)  # air whooshes
add(glide(900, 1500, 0.35, 0.05), 15.9, 1.0)                    # squeeze squeak
add(ding(100), 19.4, 1.0, 0.3)                                  # check mark
add(thwack(0.35), 24.0, 1.0)                                    # stamp
add(glide(300, 900, 0.6, 0.04), 29.0, 1.0)                      # SECOND
add(glide(500, 350, 0.4, 0.04, 'square'), 29.6, 1.0, 0.3)       # sneaky
add(noise_sweep(0.6, 0.07, 400, 4000), 32.9, 1.0)               # magnifier
for k in range(10): add(tick(0.04), 34.6 + k * 0.22, 1.0, 0.3)  # scribble
add(glide(400, 800, 0.6, 0.04), 37.1, 1.0, -0.3)                # gauges
add(glide(800, 600, 0.5, 0.04), 37.6, 1.0, 0.3)
add(ding(96), 38.0, 1.0)
add(glide(200, 180, 0.4, 0.06, 'square'), 42.05, 1.0)           # NO buzzer
for k, m in enumerate((89, 93, 96, 101)): add(ding(m, 0.06), 47.3 + k * 0.07, 1.0, (k - 1.5) * 0.3)
for m in (53, 65, 69, 72, 77): add(marimba(m, 0.06, 0.9), 47.6, 1.0)

fi = int(0.05 * SR); fo = int(0.8 * SR)
out[:fi] *= np.linspace(0, 1, fi)[:, None]
out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = lp(out.T, 14000).T
out /= max(1e-6, np.max(np.abs(out))) / 0.8
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
