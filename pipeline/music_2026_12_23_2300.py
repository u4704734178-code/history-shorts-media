"""Procedural score for the octopus jar short (23:00, 2026-12-23): underwater D-minor groove at 96 bpm (Dm-Bb-Gm-A
pads, plucked bass, shaker, celesta bubbles), bubbles under the jar, ratchet ticks for the turning lid, a pop for the lid
coming off, a ticking stopwatch, a whoosh for the card flip, a clang + thud for NO BONES, a squeeze glide through the
hole, sparkly blips for the neurons, heartbeat thuds, a splash for the blue blood, and a D-major lift on EVERY DAY.
Usage: python3 music_2026_12_23_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 47.0
N = int(SR * DUR)
rng = np.random.default_rng(2312)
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



def hum(dur, amp=0.04, f0=60):
    n = int(dur * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f0 * h * t) / h for h in (1, 2, 3, 4, 5, 6))
    y += 0.3 * bp(rng.normal(0, 1, n), 2000, 6000) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 120 * t)))
    a = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.3)
    return y * a * amp


def zap(dur=0.35, amp=0.12):
    n = int(dur * SR); t = np.arange(n) / SR
    x = hp(rng.normal(0, 1, n), 1500)
    gate = (rng.random(n // 240 + 1) > 0.35).repeat(240)[:n]
    saw = 2 * ((t * 90) % 1) - 1
    y = x * gate * 0.8 + saw * 0.4 * gate
    return y * env(n, 0.002, dur * 0.45) * amp


def buzz(dur, amp=0.06):
    n = int(dur * SR); t = np.arange(n) / SR
    saw = 2 * ((t * 110) % 1) - 1
    cr = hp(rng.normal(0, 1, n), 2500) * (rng.random(n // 300 + 1) > 0.6).repeat(300)[:n]
    y = lp(saw, 1800) * 0.6 + cr * 0.6
    a = np.minimum(1, t / 0.05) * np.minimum(1, (dur - t) / 0.4)
    return y * a * amp


def blip(f=1200, amp=0.07, dur=0.09):
    n = int(dur * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * env(n, 0.001, dur * 0.4) * amp


def splash(amp=0.25):
    n = int(0.9 * SR)
    y = bp(rng.normal(0, 1, n), 400, 5000) * env(n, 0.004, 0.25)
    return y * amp



def plink(f=900, amp=0.07):
    n = int(0.18 * SR); t = np.arange(n) / SR
    fr = f * (1 + 0.9 * t / 0.18)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, 0.001, 0.05) * amp


def fly(dur, amp=0.025):
    n = int(dur * SR); t = np.arange(n) / SR
    f = 210 + 25 * np.sin(2 * np.pi * 3.1 * t) + 12 * np.sin(2 * np.pi * 7.3 * t)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    a = np.minimum(1, t / 0.2) * np.minimum(1, (dur - t) / 0.2) * (0.7 + 0.3 * np.sin(2 * np.pi * 1.3 * t))
    return lp(saw, 2500) * a * amp


def squirt(amp=0.1):
    return pew(amp * 0.8, 2200) + np.pad(hiss(0.25, amp * 0.6), (0, max(0, int(0.16 * SR) - int(0.25 * SR))))[:int(0.16 * SR)]




def thwip(amp=0.1):
    n = int(0.09 * SR); t = np.arange(n) / SR
    f = 300 * (2600 / 300) ** (t / 0.09)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.05)
    return (y + 0.6 * puff(1.0, 2500)[:n] if n <= int(0.12 * SR) else y) * amp


def twang(amp=0.2):
    n = int(1.2 * SR); t = np.arange(n) / SR
    f = 98 * (1 + 0.04 * np.exp(-t * 6) * np.sin(2 * np.pi * 7 * t))
    y = sum(np.sin(2 * np.pi * np.cumsum(f * h) / SR) / h for h in (1, 2, 3, 5)) * env(n, 0.001, 0.35)
    return y * amp


def creak(dur, amp=0.04):
    n = int(dur * SR); t = np.arange(n) / SR
    clicks = (rng.random(n) > 0.9993).astype(float)
    y = lp(clicks, 1200) * 30 + bp(rng.normal(0, 1, n), 200, 700) * 0.3
    return y * np.sin(np.pi * t / dur) * amp


def gloop(amp=0.08, f0=220):
    n = int(0.35 * SR); t = np.arange(n) / SR
    f = f0 * (1 + 1.5 * t / 0.35)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.02, 0.12) * amp



def knock(amp=0.2, f0=950):
    n = int(0.09 * SR); t = np.arange(n) / SR
    tone = np.sin(2 * np.pi * f0 * t) * np.exp(-t / 0.018) + 0.5 * np.sin(2 * np.pi * f0 * 2.7 * t) * np.exp(-t / 0.008)
    nz = bp(rng.standard_normal(n), 600, 3000) * np.exp(-t / 0.01) * 0.6
    return (tone + nz) * amp


def boing(amp=0.1):
    n = int(0.6 * SR); t = np.arange(n) / SR
    f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / 0.25) + 160 * t
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.25) * amp


def shutter(amp=0.12):
    n = int(0.07 * SR); t = np.arange(n) / SR
    return hp(rng.standard_normal(n), 2000) * (np.exp(-t / 0.006) + 0.6 * np.exp(-np.abs(t - 0.04) / 0.005)) * amp


def clang(amp=0.25):
    n = int(1.0 * SR); t = np.arange(n) / SR
    y = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, d in ((520, 0.5), (1310, 0.3), (2210, 0.18), (3170, 0.1)))
    return y * amp * 0.4


def pecks(t0, n, rate, amp=0.14):
    for j in range(n): add(knock(amp * rng.uniform(0.8, 1.0), 900 + rng.uniform(-60, 60)), t0 + j / rate, pan=-0.3)


def swish(amp=0.05):
    n = int(0.35 * SR); t = np.arange(n) / SR
    y = bp(rng.normal(0, 1, n), 500, 2500) * np.sin(np.pi * t / 0.35) ** 2
    return y * amp


# ---------- groove: D minor, Dm - Bb - Gm - A, 96 bpm ----------
BEAT = 60 / 96
PROG = [(50, 53, 57), (46, 50, 53), (43, 46, 50), (45, 49, 52)]
BASS = [[38, 38, 45, 38], [34, 34, 41, 34], [31, 31, 38, 31], [33, 33, 40, 37]]
MEL = [[74, 77, 81, 77], [74, 77, 82, 77], [74, 79, 82, 79], [73, 76, 81, 76]]
t0 = 0.0; k = 0
while t0 < 46.5:
    c = k % 4
    add(pad(PROG[c], 2.7, 0.05), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 16.1 < tt < 16.9: continue           # dropout on "How?"
        if tt < 4.2 and j % 2: continue         # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.25), tt)
        add(shaker(0.016), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.45 and tt > 4.3:
            add(celesta(MEL[c][j], 0.02 if tt < 44 else 0.045, 0.6), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
for j in range(6): add(bubble(0.04), 0.2 + j * 0.6, pan=-0.3)                            # bubbles in the jar
add(popsnd(0.22, 480), 0.3)                                                               # THIS ANIMAL CAN
add(popsnd(0.26, 540), 1.4); [add(tick(0.05), 1.5 + j * 0.12) for j in range(14)]         # OPEN A JAR + lid ratchet
add(sub(0.18), 3.0); add(popsnd(0.26, 420), 3.05)                                         # FROM THE INSIDE
add(popsnd(0.22, 500), 5.2); [add(tick(0.045), 6.0 + j * 0.12) for j in range(10)]        # CAMERA / UNSCREWING
add(chomp(0.25), 7.3); add(popsnd(0.24, 460), 7.15)                                       # GRAB A CRAB
add(popsnd(0.22, 520), 8.7); [add(tick(0.05), 8.8 + j * 0.25) for j in range(11)]        # NEW ZEALAND + stopwatch
add(knock(0.18, 1200), 10.9); add(popsnd(0.26, 420), 10.6)                                # UNDER A MINUTE
add(swish(0.08), 11.95); add(swell(0.6, 0.08, True), 11.7); add(popsnd(0.24, 500), 11.7)  # FLIP
add(popsnd(0.22, 470), 12.95); [add(tick(0.05), 13.6 + j * 0.12) for j in range(8)]       # LOCKED INSIDE + twist
add(popsnd(0.3, 620), 14.5); add(plink(1300, 0.07), 14.55)                                # LID OFF
add(gloop(0.1, 200), 15.3); add(popsnd(0.24, 440), 15.95)                                 # CRAWLS OUT
add(popsnd(0.26, 520), 16.35)                                                             # HOW?
add(clang(0.2), 17.35); add(thud(0.4, 65, 0.3), 17.85)                                     # NO BONES + X
add(celesta(81, 0.05, 0.9), 20.2); add(popsnd(0.24, 500), 20.35)                          # A BEAK
add(popsnd(0.22, 560), 20.95)                                                             # PARROT
add(popsnd(0.22, 500), 22.25); add(shutter(0.1), 22.5)                                    # NEW STUDY
add(popsnd(0.22, 470), 24.25); add(blip(900, 0.06), 25.3); add(blip(700, 0.06), 25.5)    # HOLE vs EYE GAP
add(popsnd(0.24, 520), 27.1); add(glide(300, 600, 0.8, 0.04), 27.2)                      # ARMS FIRST
add(popsnd(0.24, 440), 28.4); add(glide(200, 900, 1.2, 0.05), 28.5); add(gloop(0.12, 160), 29.7)  # PULL THE HEAD
add(sub(0.18), 30.5); add(popsnd(0.24, 480), 30.55)                                       # ITS ARMS THINK
for j in range(10): add(blip(1100 + 120 * (j % 4), 0.035), 30.9 + j * 0.18, pan=0.3)     # neurons
add(popsnd(0.24, 520), 32.35); add(swell(1.4, 0.06, True), 32.4)                          # 2/3 bar
add(popsnd(0.22, 400), 35.2)                                                              # NOT IN THE HEAD
add(popsnd(0.22, 480), 36.45)                                                             # PLUS
for j in range(3): add(thud(0.32, 58, 0.18), 37.35 + j * 0.15); add(thud(0.25, 52, 0.15), 37.45 + j * 0.15)  # hearts
add(splash(0.18), 38.55); add(popsnd(0.24, 560), 38.6)                                   # BLUE BLOOD
add(pad((50, 53, 57, 62), 2.0, 0.08), 39.6)                                               # question
add(popsnd(0.22, 500), 39.8); add(popsnd(0.24, 440), 40.65); add(swish(0.07), 40.8); add(popsnd(0.24, 560), 41.45)
add(popsnd(0.24, 440), 42.7)                                                              # FOLLOW
add(pad((50, 54, 57, 62), 1.6, 0.11), 45.25); add(pad((38,), 1.5, 0.08), 45.25)        # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.0), 45.3 + j * 0.08)

# fade
fade = np.ones(N); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
