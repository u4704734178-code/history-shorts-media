"""Procedural score for the bombardier-beetle short (23:00, 2026-12-10): playful-tense groove in D minor at 100 bpm
(plucked marimba-like bass + offbeat shaker + soft pads Dm-Bb-C-A), pulsed 'pff' puffs under the hook, a steam hiss on
BOILING, pops on BOMBARDIER / TWO / BLAST CHAMBER, bubbles while the storage chamber fills, a two-tone alarm on
ATTACKED, a rising whoosh as the chemicals rush in, a rising glide + ticks under the 100 C counter, a boom + crackle on
BURST OUT, accelerating crackle for HUNDREDS / MACHINE GUN, three pew blips on AIM, a dropout + low swell + thud on
WILDEST PART, a tongue slurp + gulp, muffled thumps from inside the stomach, counter blips + four 'boing' spits on
4 IN 10 / BACK UP, a sand hiss under the hourglass, a stamp thud + lift on ALIVE, and a D-major chord on EVERY DAY.
Usage: python3 music_2026_12_10_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 52.7
N = int(SR * DUR)
rng = np.random.default_rng(1223)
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
def bp(x, lo, hi): b, a = butter(2, [lo / (SR / 2), hi / (SR / 2)], 'band'); return lfilter(b, a, x)
def env(n, att, dec): t = np.arange(n) / SR; return np.minimum(1, t / max(att, 1e-4)) * np.exp(-t / dec)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)


def pad(notes, dur, amp=0.05):
    n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for m in notes:
        f = mtof(m)
        for det in (-0.12, 0.0, 0.13):
            ff = f * 2 ** (det / 12)
            y += np.sin(2 * np.pi * ff * t + rng.uniform(0, 6)) + 0.3 * np.sin(4 * np.pi * ff * t)
    y = lp(y, 1300)
    a = np.minimum(1, t / 1.2) * np.minimum(1, (dur - t) / 1.2)
    return y * a * amp / len(notes)


def celesta(m, amp=0.05, dec=0.9):
    n = int(2.2 * SR); t = np.arange(n) / SR; f = mtof(m)
    y = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t * 4) + 0.15 * np.sin(2 * np.pi * f * 4.2 * t) * np.exp(-t * 8)
    return y * env(n, 0.003, dec) * amp


def sub(amp=0.18):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 55 * (1 + 0.5 * np.exp(-t * 30))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.18) * amp


def bubble(amp=0.05, f0=None):
    n = int(0.09 * SR); t = np.arange(n) / SR
    f0 = f0 or rng.uniform(500, 1100)
    f = f0 * (1 + 2.2 * t / 0.09)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.03) * amp


def popsnd(amp=0.25, f0=420):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.5 * np.exp(-t * 40))
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.06) * amp


def thud(amp=0.5, f0=60, dec=0.35):
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.2 * np.exp(-t * 18))
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, dec)
    y += lp(rng.normal(0, 1, n), 500) * env(n, 0.001, 0.05) * 0.4
    return y * amp


def glide(f0, f1, dur, amp=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.3 * np.sin(4 * np.pi * np.cumsum(f) / SR)
    return y * np.sin(np.pi * t / dur) * amp


def swell(dur, amp=0.12, up=True, fc0=300, fc1=4000):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.normal(0, 1, n)
    y = np.zeros(n); seg = 2400
    for k in range(0, n, seg):
        u = k / n if up else 1 - k / n
        fc = fc0 * (fc1 / fc0) ** u
        y[k:k + seg] = bp(x[max(0, k - 4800):k + seg], fc * 0.7, min(fc * 1.4, 20000))[-len(x[k:k + seg]):]
    a = (t / dur) ** 2 if up else (1 - t / dur) ** 2
    return y * a * amp


def tick(amp=0.08):
    n = int(0.03 * SR)
    return hp(rng.normal(0, 1, n), 3000) * env(n, 0.0005, 0.006) * amp


def chomp(amp=0.4):
    n = int(0.3 * SR); t = np.arange(n) / SR
    y = lp(rng.normal(0, 1, n), 900) * env(n, 0.001, 0.05)
    y += np.sin(2 * np.pi * 90 * t) * env(n, 0.002, 0.08)
    return y * amp




def pluck(m, amp=0.08, dec=0.25):
    n = int(0.8 * SR); t = np.arange(n) / SR; f = mtof(m)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 3.98 * t) * np.exp(-t * 18) + 0.2 * np.sin(2 * np.pi * f * 2 * t)
    return y * env(n, 0.002, dec) * amp


def shaker(amp=0.03):
    n = int(0.07 * SR)
    return hp(rng.normal(0, 1, n), 5000) * env(n, 0.01, 0.02) * amp


def puff(amp=0.06, fc=1800):
    n = int(0.12 * SR)
    return bp(rng.normal(0, 1, n), fc * 0.6, fc * 1.6) * env(n, 0.002, 0.035) * amp


def hiss(dur, amp=0.05):
    n = int(dur * SR); t = np.arange(n) / SR
    return hp(rng.normal(0, 1, n), 3500) * np.sin(np.pi * t / dur) * amp


def pew(amp=0.08, f0=1600):
    n = int(0.16 * SR); t = np.arange(n) / SR
    f = f0 * np.exp(-t * 9)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.08) * amp


def alarm(amp=0.07):
    n = int(0.5 * SR); t = np.arange(n) / SR
    f = np.where((t * 8).astype(int) % 2 == 0, 880, 660)
    return np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * env(n, 0.005, 0.3) * amp * 0.5


# ---------- groove: Dm Bb C A, 4 beats of 0.6 s ----------
BEAT = 0.6
PROG = [(50, 53, 57), (46, 50, 53), (48, 52, 55), (45, 49, 52)]
BASS = [[38, 38, 45, 38], [34, 34, 41, 34], [36, 36, 43, 36], [33, 33, 40, 37]]
MEL = [[62, 65, 69, 65], [62, 65, 70, 65], [64, 67, 72, 67], [61, 64, 69, 64]]
t0 = 0.0; k = 0
while t0 < 50.8:
    c = k % 4
    add(pad(PROG[c], 2.8, 0.07), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 30.4 < tt < 32.6: continue          # dropout for WILDEST PART
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.22), tt)
        add(shaker(0.025), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.6:
            g = 0.035 if 3.5 < tt < 47.5 else 0.05
            add(pluck(MEL[c][j] + 12, g, 0.18), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
for i in range(34): add(puff(0.05 + 0.02 * (i % 2)), 0.3 + i / 11, pan=-0.5)          # hook jet
add(popsnd(0.26, 500), 1.3); add(hiss(1.6, 0.06), 1.3)                                     # BOILING + steam
add(popsnd(0.22, 420), 1.8)
add(popsnd(0.28, 460), 3.9)                                                                # BOMBARDIER
add(celesta(81, 0.06, 1.0), 5.9)                                                           # fingernail
add(pluck(74, 0.12, 0.3), 8.25); add(pluck(77, 0.12, 0.3), 8.6)                            # TWO chambers
for i in range(14): add(bubble(0.05, 500 + 40 * i), 9.5 + i * 0.12, pan=0.2)               # storage fills
add(popsnd(0.18, 380), 11.3)
add(thud(0.45, 70, 0.3), 14.2)                                                             # BLAST CHAMBER
add(alarm(0.08), 15.75)                                                                    # attacked
add(swell(1.6, 0.12, up=True, fc0=300, fc1=3000), 16.9)                                    # rush in
add(glide(200, 900, 2.0, 0.05), 19.4)                                                      # heating
for i in range(18): add(tick(0.07), 19.45 + i * 0.1)
add(popsnd(0.26, 560), 21.05)
add(thud(0.6, 55, 0.45), 21.6); add(swell(0.6, 0.1, up=False, fc0=600, fc1=6000), 21.6)    # BURST OUT
for i in range(12): add(puff(0.07, 1500), 21.65 + i / 13, pan=0.4)
add(popsnd(0.28, 440), 24.2); add(swell(0.3, 0.08, up=True), 24.5)                        # ONCE + strike
tt = 25.2; r = 6.0
while tt < 28.9:                                                                           # pulses accelerating
    add(puff(0.05, 2200), tt, pan=rng.uniform(-0.3, 0.6)); add(tick(0.04), tt)
    r = min(24.0, r * 1.06); tt += 1 / r
for i, tt in enumerate((29.3, 29.7, 30.1)): add(pew(0.09, 1500 + 200 * i), tt)             # AIM
add(swell(1.8, 0.12, up=True, fc0=80, fc1=800), 30.5); add(thud(0.55, 45, 0.5), 31.4)      # WILDEST
add(glide(900, 300, 0.35, 0.06), 33.2); add(chomp(0.45), 33.9)                              # slurp + gulp
add(glide(220, 120, 0.6, 0.05), 34.1)
for i in range(14): add(lp(thud(0.3, 90, 0.12), 400), 35.05 + i * 0.25 + rng.uniform(-0.03, 0.03))  # muffled pops
add(popsnd(0.25, 480), 37.9)                                                               # STOMACH
for i in range(4): add(celesta(74 + 3 * i, 0.05, 0.3), 41.0 + i * 0.1)                     # 4 in 10
for i in range(4): add(glide(500, 150, 0.35, 0.07), 43.15 + i * 0.08)                      # spit back up
add(hiss(3.0, 0.02), 44.0)                                                                 # sand
add(popsnd(0.28, 520), 45.75)                                                              # 2 HOURS
add(thud(0.5, 80, 0.2), 47.05); add(celesta(86, 0.06, 1.2), 47.15)                         # ALIVE stamp
for tt in (48.9, 50.0, 51.1): add(puff(0.06), tt); add(puff(0.05), tt + 0.09)              # CTA puffs
add(pad((50, 54, 57, 62), 2.6, 0.11), 50.9); add(pad((38,), 2.6, 0.08), 50.9)              # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.2), 51.15 + j * 0.1)
add(sub(0.2), 51.15)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
