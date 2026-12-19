"""Procedural score for the cuttlefish short (23:00, 2026-12-19): watery D-dorian groove at 92 bpm (Dm7-G-Am7-C pads,
plucked bass, shaker, celesta, bubbles), TV switch-on, pixel blips on LIKE PIXELS, a swell + thud on SQUEEZE and a
falling glide on RELAX, nerve and flicker blips, a creak for the spikes, projector ticks under the movie, a tentacle
strike, a dropout + thud on THE TWIST, a draining celesta for COLORBLIND, a thud on HOW?, and a D-major lift on EVERY DAY.
Usage: python3 music_2026_12_19_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 47.21
N = int(SR * DUR)
rng = np.random.default_rng(1313)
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


# ---------- groove: D dorian, Dm7 - G - Am7 - C, 92 bpm, watery ----------
BEAT = 60 / 92
PROG = [(50, 53, 57, 60), (55, 59, 62), (57, 60, 64, 67), (48, 52, 55)]
BASS = [[38, 38, 45, 38], [43, 43, 50, 47], [45, 45, 52, 45], [36, 36, 43, 40]]
MEL = [[74, 77, 81, 77], [74, 79, 83, 79], [76, 81, 84, 81], [72, 76, 79, 76]]
t0 = 0.0; k = 0
while t0 < 46.0:
    c = k % 4
    add(pad(PROG[c], 2.9, 0.06), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 34.6 < tt < 35.9: continue           # dropout for THE TWIST
        if tt < 3.4 and j % 2: continue         # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.2), tt)
        add(shaker(0.018), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.45 and tt > 3.5:
            add(celesta(MEL[c][j], 0.022 if tt < 43.9 else 0.045, 0.5), tt + BEAT / 2, pan=-0.4)
        if rng.random() < 0.35:
            add(bubble(0.03), tt + rng.uniform(0, BEAT), pan=rng.uniform(-0.6, 0.6))
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(hiss(0.35, 0.04), 0.0)                                                                   # TV switches on
add(blip(900, 0.06), 0.05)
add(popsnd(0.22, 460), 0.95)                                                                 # TURN ITS SKIN
add(popsnd(0.24, 540), 2.15)                                                                 # LIVING TV SCREEN
for j, m in enumerate((74, 78, 81, 86)): add(celesta(m, 0.04, 0.8), 2.2 + j * 0.09)
add(popsnd(0.24, 480), 4.05)                                                                 # CUTTLEFISH
for j in range(5): add(bubble(0.05, 500 + 120 * j), 4.1 + j * 0.07)
add(popsnd(0.22, 520), 5.2); add(popsnd(0.18, 600), 5.85)                                   # cousin / not a fish
add(popsnd(0.22, 470), 6.98); add(popsnd(0.24, 540), 8.38)                                  # SKIN / MILLIONS
add(swell(0.5, 0.04, up=True, fc0=400, fc1=3000), 8.25)                                     # lens in
for j in range(8): add(blip(800 + 120 * j, 0.035, 0.06), 10.9 + j * 0.06)                  # dots -> pixels
add(popsnd(0.24, 560), 10.88)                                                                # LIKE PIXELS
add(popsnd(0.22, 460), 11.92); add(popsnd(0.24, 400), 13.1)                                 # EACH ONE / MUSCLES
for j in range(4): add(blip(1500, 0.03, 0.05), 14.2 + j * 0.2)                             # nerve
add(swell(0.6, 0.07, up=True, fc0=150, fc1=2500), 15.0); add(thud(0.4, 70, 0.3), 15.45)   # SQUEEZE
add(popsnd(0.24, 420), 15.45)
add(glide(700, 220, 0.8, 0.05), 17.87); add(popsnd(0.22, 520), 17.87)                       # RELAX
for j in range(10): add(blip(1100 + 200 * (j % 2), 0.035, 0.05), 20.0 + j * 0.13)          # flicker
add(popsnd(0.22, 470), 21.53); add(popsnd(0.24, 540), 22.33)                                # BUMPS & SPIKES
add(creak(0.8, 0.05), 22.4)
add(swell(0.8, 0.03, up=True, fc0=200, fc1=1500), 24.3)                                     # seaweed
add(popsnd(0.22, 500), 25.55); add(popsnd(0.24, 440), 26.37)                                # species / MOVIE
for j in range(int((33.4 - 26.5) / 0.125)): add(tick(0.018), 26.5 + j * 0.125, pan=-0.5)  # projector
add(swell(1.0, 0.05, up=True, fc0=200, fc1=1800), 28.4)                                     # stripes
add(glide(500, 900, 0.5, 0.03), 31.8); add(glide(900, 400, 0.5, 0.03), 32.3)               # confusion wobble
add(thwip(0.14), 33.45); add(chomp(0.3), 33.65); add(thud(0.35, 80, 0.2), 33.65)            # strike
add(popsnd(0.26, 520), 34.1)                                                                 # TOO LATE
add(thud(0.5, 45, 0.5), 34.82); add(swell(0.9, 0.07, up=True, fc0=80, fc1=600), 33.9)      # THE TWIST
add(popsnd(0.2, 480), 35.67)
add(popsnd(0.26, 500), 37.22)                                                                # COLORBLIND
for j, m in enumerate((86, 83, 79, 74, 71)): add(celesta(m, 0.035, 0.7), 37.3 + j * 0.12)  # colours drain
add(popsnd(0.22, 470), 38.27); add(popsnd(0.24, 540), 39.22)                                # MATCH / SURROUNDINGS
for j, m in enumerate((74, 77, 81, 84, 86)): add(celesta(m, 0.03, 0.6), 39.0 + j * 0.25)   # blending in
add(thud(0.4, 60, 0.3), 40.4); add(popsnd(0.24, 380), 40.4)                                 # HOW?
add(pad((50, 53, 57, 62), 1.8, 0.08), 42.12)                                                 # question
add(popsnd(0.22, 500), 42.22); add(popsnd(0.24, 440), 42.92); add(popsnd(0.24, 560), 43.14)
add(popsnd(0.24, 440), 44.0)                                                                 # FOLLOW
add(pad((50, 54, 57, 62), 1.5, 0.11), 46.05); add(pad((38,), 1.5, 0.08), 46.05)            # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.2), 46.22 + j * 0.1)
add(sub(0.2), 46.22)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
