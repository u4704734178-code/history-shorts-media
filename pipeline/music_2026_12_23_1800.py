"""Procedural score for the onion-tears short (18:00 everyday/cartoon slot, 2026-12-23): bouncy C-major marimba groove
at 120 bpm (C-G-Am-F), plucked bass, claps on 2 and 4, soft hats; cartoon stings: pops on captions, a THWACK on the
chop, a rising swirl for MIX, a zap for the enzyme, a 'pfff' for the gas, a boing on STING, drips + splash for the
tears, chomps + boing for the mouth, a camera whirr, a slow-mo down-glide, a whoosh for the droplets, two dings for
the checklist and a sparkle lift on EVERY DAY.
Usage: python3 music_2026_12_23_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 49.4
N = int(SR * DUR)
rng = np.random.default_rng(1223)
out = np.zeros((N, 2))
BEAT = 0.5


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


# ---------- groove ----------
CH = [(60, 64, 67), (55, 59, 62), (57, 60, 64), (53, 57, 60)]  # C G Am F
BASS = [36, 43, 45, 41]
MEL = [72, 76, 79, 76, 74, 71, 74, 79, 76, 72, 69, 72, 77, 72, 69, 72]
t = 0.0
step = 0
while t < DUR - 0.6:
    bar = int(t / (4 * BEAT)) % 4
    b = step % 8  # eighth notes
    cut = 46.5 <= t < 48.0  # drop out briefly before the final lift? keep groove but lighter
    if b % 2 == 0:
        beat = b // 2
        add(bass(BASS[bar] + (12 if beat == 2 else 0)), t, 0.9)
        if beat in (0, 2): add(kick(), t, 0.7)
        if beat in (1, 3): add(clap(), t, 0.9, 0.1)
    add(hat(), t, 1.0, -0.3 if b % 2 else 0.3)
    if b in (0, 3, 4, 6):
        m = MEL[(step // 2) % 16] if b != 6 else CH[bar][2] + 12
        add(marimba(m, 0.055), t, 1.0, 0.25)
    if b in (2, 6):
        for k, m in enumerate(CH[bar]):
            add(marimba(m + 12, 0.03, 0.18), t + k * 0.012, 1.0, -0.25)
    t += BEAT / 2
    step += 1

# ---------- stings ----------
for tt in (0.8, 1.55, 2.65, 3.1, 4.45, 5.5, 7.65, 8.45, 9.45 + 4.4 - 4.4, 13.9, 17.4, 18.8, 19.1, 19.3, 19.7, 19.95,
           25.45, 26.05, 28.35, 33.25, 35.2, 37.0, 37.5, 39.45, 42.8, 44.15, 46.55, 48.05):
    add(popsnd(0.12, 450 + rng.uniform(-80, 120)), tt, 1.0, rng.uniform(-0.4, 0.4))
add(noise_sweep(0.5, 0.06, 400, 4000), 9.6, 1.0)            # knife comes down
add(thwack(0.45), 10.1, 1.0)                                  # CHOP
add(glide(300, 1500, 1.4, 0.05), 11.5, 1.0, -0.2)             # MIX swirl
add(glide(320, 1600, 1.4, 0.04), 11.55, 1.0, 0.2)
for k in range(4): add(zap(0.035), 12.7 + k * 0.28, 1.0, -0.5)  # enzyme zaps
add(noise_sweep(1.1, 0.12, 200, 1500, up=False), 13.2, 1.0)  # gas pfff
add(glide(500, 900, 0.5, 0.05), 16.3, 1.0)                    # tear factor reveal
add(noise_sweep(1.4, 0.05, 300, 2500), 17.4, 1.0)             # drifts up
add(boing(0.14, 160), 21.7, 1.0)                              # STING
for k in range(10): add(drip(0.06, 800 + 200 * (k % 3)), 22.8 + k * 0.22, 1.0, (-1) ** k * 0.5)
add(splash(0.16), 23.0, 1.0)
add(noise_sweep(0.9, 0.07, 500, 3000, up=False), 24.25, 1.0)  # wash away
for k in range(5): add(chomp(0.2), 26.45 + k * 0.17, 1.0, 0.4)
add(noise_sweep(0.4, 0.08, 300, 1800), 27.25, 1.0, 0.3)      # puff
add(boing(0.12, 220), 27.45, 1.0, 0.5)                        # YUCK
add(whirr(1.6), 29.75, 1.0, -0.3)                             # camera
add(glide(900, 180, 1.4, 0.05), 31.5, 1.0)                    # slow-mo
add(noise_sweep(0.9, 0.12, 400, 7000), 33.3, 1.0)             # droplets whoosh
add(glide(200, 1200, 1.3, 0.04, 'square'), 34.2, 1.0)         # needle climbs
add(glide(300, 900, 0.8, 0.04), 37.1, 1.0, -0.3)              # bars
add(glide(300, 600, 0.8, 0.04), 37.5, 1.0, 0.3)
add(ding(96), 40.45, 1.0, -0.2)
add(ding(100), 41.65, 1.0, 0.2)
add(ding(103, 0.1), 42.85, 1.0)
for k, m in enumerate((84, 88, 91, 96)): add(ding(m, 0.06), 48.1 + k * 0.07, 1.0, (k - 1.5) * 0.3)
for m in (48, 60, 64, 67, 72): add(marimba(m, 0.06, 0.9), 48.6, 1.0)

# fade in/out
fi = int(0.05 * SR); fo = int(0.8 * SR)
out[:fi] *= np.linspace(0, 1, fi)[:, None]
out[-fo:] *= np.linspace(1, 0, fo)[:, None]
out = lp(out.T, 14000).T
out /= max(1e-6, np.max(np.abs(out))) / 0.8
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype(np.int16).tobytes())
