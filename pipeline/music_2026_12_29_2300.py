"""Procedural score for the bone chandelier short (23:00, 2026-12-29, first world-strange video): dark C-minor drone
(Cm-Ab-Fm-G pads, slow), a distant church bell every bar, a music-box motif, soft wind, a creak + low hit on the hook,
bone clacks when the skulls stack and the signature is spelled, a deep boom on BLACK DEATH, a door creak on the
question and a lift on EVERY DAY.
Usage: python3 music_2026_12_29_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 48.6
N = int(SR * DUR)
rng = np.random.default_rng(1229)
out = np.zeros((N, 2))


def add(sig, t0, gain=1.0, pan=0.0):
    i = int(t0 * SR)
    if i >= N or i < 0: return
    j = min(N, i + len(sig))
    l = np.sqrt(0.5 * (1 - pan)); r = np.sqrt(0.5 * (1 + pan))
    out[i:j, 0] += sig[:j - i] * gain * l * 1.41
    out[i:j, 1] += sig[:j - i] * gain * r * 1.41


def lp(x, fc, order=2): b, a = butter(order, fc / (SR / 2)); return lfilter(b, a, x)
def hp(x, fc, order=2): b, a = butter(order, fc / (SR / 2), 'high'); return lfilter(b, a, x)
def env(n, att, dec): t = np.arange(n) / SR; return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def pad(notes, dur, amp=0.05):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.1, 0.0, 0.11):
            ff = f * 2 ** (det / 12)
            y += np.sin(2 * np.pi * ff * t + rng.uniform(0, 6)) + 0.25 * np.sin(4 * np.pi * ff * t)
    y = lp(y, 900)
    e = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return y * e * amp / len(notes)


def bell(m, amp=0.09, dec=2.6):
    n = int(SR * (dec * 2)); t = np.arange(n) / SR; f = mtof(m)
    y = sum(w * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (dec / r ** 0.5)) for r, w in ((1, 1), (2.0, 0.5), (2.76, 0.35), (5.4, 0.15)))
    return y * amp


def box(m, amp=0.05):
    n = int(SR * 1.2); t = np.arange(n) / SR; f = mtof(m)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 3 * f * t)) * np.exp(-t / 0.4) * amp


def boom(amp=0.5, f0=48, dec=1.2):
    n = int(SR * dec * 3); t = np.arange(n) / SR
    f = f0 * (1 + 1.2 * np.exp(-t / 0.08))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / dec) * amp


def clack(amp=0.12):
    n = int(SR * 0.08); t = np.arange(n) / SR
    y = rng.normal(0, 1, n) * np.exp(-t / 0.012) + np.sin(2 * np.pi * 1900 * t) * np.exp(-t / 0.02)
    return hp(y, 900) * amp


def creak(dur=1.2, amp=0.05):
    n = int(SR * dur); t = np.arange(n) / SR
    f = 140 + 60 * np.sin(2 * np.pi * 0.7 * t)
    pulses = (np.sin(2 * np.pi * np.cumsum(f) / SR) > 0.97).astype(float)
    y = lp(pulses, 2500) * np.minimum(1, t / 0.1) * np.minimum(1, (dur - t) / 0.2)
    return y * amp * 6


def wind(dur, amp=0.025):
    n = int(SR * dur); t = np.arange(n) / SR
    y = lp(rng.normal(0, 1, n), 500) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.13 * t))
    return y * amp * np.minimum(1, t / 2) * np.minimum(1, (dur - t) / 2)


# harmony: Cm Ab Fm G, 4 s each
chords = [[48, 51, 55, 60], [44, 48, 51, 56], [41, 44, 48, 53], [43, 47, 50, 55]]
t0 = 0.0; k = 0
while t0 < DUR:
    dur = min(4.6, DUR - t0)
    add(pad(chords[k % 4], dur, 0.09), t0, pan=-0.2)
    add(pad([c + 12 for c in chords[k % 4][:2]], dur, 0.03), t0, pan=0.3)
    add(bell(chords[k % 4][0] + 12, 0.035), t0 + 0.05, pan=0.4)
    t0 += 4.0; k += 1
add(wind(DUR, 0.03), 0.0)
# music-box motif (sparse)
motif = [72, 75, 79, 78, 79, 75, 72, 71]
for bar in range(1, 11):
    for i, m in enumerate(motif[:4] if bar % 2 else motif[4:]):
        add(box(m - (0 if bar % 3 else 12), 0.035), bar * 4.0 + 0.5 + i * 0.75, pan=0.25)
# hits
add(creak(1.4, 0.05), 0.0, pan=-0.4)
add(boom(0.45, 46, 1.3), 2.75)       # chandelier
add(boom(0.35, 44, 1.0), 6.25)       # WHOSE
add(bell(60, 0.10), 9.0)             # chapel bell
add(boom(0.55, 40, 1.6), 17.7)       # BLACK DEATH
add(boom(0.35, 44, 1.0), 19.0)       # war
for i in range(21):                  # skull pyramid stacking
    add(clack(0.09), 19.9 + 0.9 + i * 0.09, pan=rng.uniform(-0.5, 0.5))
add(bell(67, 0.06), 30.1)            # 40,000
for i in range(11):                  # signature strokes
    add(clack(0.11), 37.5 + 1.0 + i * (1.5 / 11), pan=rng.uniform(-0.4, 0.4))
add(boom(0.45, 42, 1.4), 40.9)       # IN BONES
add(creak(1.4, 0.06), 41.9, pan=0.3) # door
add(bell(72, 0.07), 47.0)            # EVERY DAY
add(bell(79, 0.05), 47.0)

y = out / max(1e-9, np.abs(out).max()) * 0.8
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((y * 32767).astype(np.int16).tobytes())
