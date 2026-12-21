"""Procedural score for the woodpecker short (23:00, 2026-12-21): woody D-dorian groove at 104 bpm (Dm-G-C-Am pads,
plucked bass, shaker, marimba-like celesta), woodblock knocks on every peck burst, a drum-roll of knocks for 20 per
second, a rising blip counter to 1200 + a low thud, a deflating glide for "concussions", a spring boing for the
shock-absorber idea, a camera shutter run for the high-speed cameras, a hammer clang, a shrinking glide for the tiny
brain, and a D-major lift on EVERY DAY.
Usage: python3 music_2026_12_21_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 44.3
N = int(SR * DUR)
rng = np.random.default_rng(2112)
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


# ---------- groove: D dorian, Dm - G - C - Am, 104 bpm ----------
BEAT = 60 / 104
PROG = [(50, 53, 57), (55, 59, 62), (48, 52, 55), (45, 48, 52)]
BASS = [[38, 38, 45, 38], [43, 43, 50, 43], [36, 36, 43, 36], [33, 33, 40, 45]]
MEL = [[74, 77, 81, 77], [74, 79, 83, 79], [72, 76, 79, 76], [69, 72, 76, 72]]
t0 = 0.0; k = 0
while t0 < 43.5:
    c = k % 4
    add(pad(PROG[c], 2.5, 0.05), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 22.6 < tt < 23.6: continue           # dropout before "But in 2022"
        if tt < 3.6 and j % 2: continue         # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.2), tt)
        add(shaker(0.018), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.4 and tt > 3.8:
            add(celesta(MEL[c][j], 0.02 if tt < 40 else 0.045, 0.45), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
pecks(0.95, 6, 9, 0.16)                                                                   # SLAM ITS HEAD
add(popsnd(0.22, 480), 1.72)                                                              # INTO A TREE
pecks(2.75, 8, 14, 0.18); add(thud(0.35, 70, 0.25), 2.75)                                # JACKHAMMER
add(popsnd(0.24, 520), 4.5); add(celesta(81, 0.05, 0.8), 4.55)                           # WOODPECKER
add(popsnd(0.22, 470), 6.3)                                                               # UP TO ABOUT
pecks(6.9, 20, 20, 0.12)                                                                  # 20 per second roll
add(popsnd(0.26, 560), 7.95)                                                              # 20 / PECKS PER SECOND
add(popsnd(0.22, 470), 9.4)                                                               # SOME HITS
for j in range(20): add(blip(600 + 40 * j, 0.03, 0.05), 10.0 + j * 0.095)               # counter roll to 1200
add(thud(0.45, 60, 0.35), 11.9); add(popsnd(0.26, 420), 11.9)                            # 1200 G
add(popsnd(0.22, 500), 13.2)                                                              # FOOTBALL CONCUSSIONS
add(glide(500, 220, 0.5, 0.05), 14.9); add(popsnd(0.22, 380), 14.95)                    # 80
add(popsnd(0.22, 470), 15.75)                                                             # FOR YEARS
add(boing(0.12), 19.45); add(popsnd(0.24, 540), 19.45)                                   # SHOCK ABSORBER
add(popsnd(0.22, 470), 20.7); add(popsnd(0.24, 560), 22.0)                               # ENGINEERS / HELMETS
add(sub(0.2), 23.3); add(popsnd(0.28, 420), 23.3)                                         # 2022
for j in range(10): add(shutter(0.1), 24.7 + j * 0.11, pan=0.3)                         # high-speed cameras
add(thud(0.4, 65, 0.3), 26.1); add(popsnd(0.26, 400), 26.1)                              # THE OPPOSITE
add(clang(0.28), 28.8); add(knock(0.25, 820), 28.8)                                       # HAMMER
add(boing(0.07), 29.9); add(knock(0.08, 900), 30.4)                                       # soft head: weak tap
add(clang(0.22), 31.0); pecks(31.0, 3, 10, 0.2)                                           # stiff: full punch
add(popsnd(0.22, 470), 32.0)                                                              # THE SECRET?
add(popsnd(0.28, 440), 33.7); add(sub(0.15), 33.7)                                        # SIZE
add(glide(900, 1600, 0.5, 0.04), 35.0); add(popsnd(0.22, 600), 35.0)                     # TINY BRAIN
add(popsnd(0.24, 520), 36.4)                                                              # BIGGER HITS
add(pad((50, 53, 57, 62), 1.9, 0.08), 37.8)                                               # question
add(popsnd(0.22, 500), 38.0); add(popsnd(0.24, 440), 38.4); add(popsnd(0.24, 560), 39.2)
add(popsnd(0.24, 440), 40.3)                                                              # FOLLOW
pecks(42.95, 5, 10, 0.16)
add(pad((50, 54, 57, 62), 1.4, 0.11), 42.95); add(pad((38,), 1.3, 0.08), 42.95)        # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.0), 43.0 + j * 0.08)

# fade
fade = np.ones(N); fl = int(0.6 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
