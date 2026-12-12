"""Procedural score for the archerfish short (18:00, 2026-12-12): light, curious groove in D dorian at 96 bpm
(marimba-like plucked bass, offbeat shaker, soft pads Dm-G-C-Am), a fly buzz under the hook, a squirt 'pew' + splash on the
first shot, a rising glide as the tongue closes the barrel and a shimmer on GUN BARREL, a low squeeze swell and a FIRE
splash, a glassy arpeggio as the light ray bends, an eerie down-glide for the ghost bug, a lock-on blip + slide + chime
on WHERE IT REALLY IS, ten rising water plinks as the droplets launch and a splash-thud on BLOB, shooting-gallery
squirts with a ding per hit and a buzzer on the miss, a falling glide + gulp for lunch, a dropout + thud on THE TWIST,
face-grid ticks, a chime on the familiar face, a squirt + SPLAT, and a D-major lift on EVERY DAY.
Usage: python3 music_2026_12_12_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 46.4
N = int(SR * DUR)
rng = np.random.default_rng(1212)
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


# ---------- groove: Dm G C Am, 4 beats of 0.625 s ----------
BEAT = 0.625
PROG = [(50, 53, 57), (55, 59, 62), (48, 52, 55), (45, 48, 52)]
BASS = [[38, 38, 45, 38], [43, 43, 50, 43], [36, 36, 43, 36], [33, 33, 40, 35]]
MEL = [[62, 65, 69, 65], [62, 67, 71, 67], [64, 67, 72, 67], [60, 64, 69, 64]]
t0 = 0.0; k = 0
while t0 < 44.8:
    c = k % 4
    add(pad(PROG[c], 2.9, 0.065), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 31.45 < tt < 32.75: continue          # dropout for THE TWIST
        if tt < 2.5 and j % 2: continue          # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.2), tt)
        add(shaker(0.022), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.5 and tt > 3.8:
            g = 0.028 if tt < 42.0 else 0.05
            add(pluck(MEL[c][j] + 12, g, 0.16), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(fly(3.0, 0.03), 0.05, pan=0.4)                                                          # fly on the branch
add(popsnd(0.22, 460), 0.95); add(popsnd(0.2, 520), 1.5)                                    # SHOOT BUGS / OFF A BRANCH
add(squirt(0.12), 2.62); add(swell(0.4, 0.06, up=True, fc0=800, fc1=6000), 2.62)            # first shot
add(splash(0.2), 3.05); add(popsnd(0.22, 700), 3.05); add(glide(900, 300, 0.7, 0.04), 3.1)  # hit + bug falls
add(popsnd(0.24, 480), 4.4)                                                                 # ARCHERFISH
add(celesta(81, 0.04), 4.6)                                                                 # Greek chip
for tt in (5.54, 6.19, 6.54): add(tick(0.07), tt)                                           # labels
add(glide(200, 700, 1.2, 0.05), 5.74)                                                       # tongue rises
add(popsnd(0.22, 540), 7.3)
for j, m in enumerate((74, 78, 81, 86)): add(celesta(m, 0.04, 0.8), 7.35 + j * 0.1)         # GUN BARREL shimmer
add(swell(1.2, 0.08, up=True, fc0=90, fc1=600), 9.05); add(hum(1.4, 0.02, 70), 9.05)        # squeeze
add(squirt(0.14), 10.64); add(splash(0.22), 10.7); add(thud(0.42, 70, 0.25), 10.64)        # FIRE!
add(popsnd(0.22, 500), 10.7)
add(popsnd(0.22, 460), 11.7)                                                                # clever part
for j, m in enumerate((69, 72, 76, 79, 84)): add(celesta(m, 0.035, 0.7), 13.02 + j * 0.22)  # light ray bends
add(glide(700, 350, 0.9, 0.04), 14.42); add(swell(0.6, 0.04, up=False), 14.5)               # ghost bug
add(blip(1300, 0.06, 0.12), 16.42); add(blip(1700, 0.05, 0.1), 16.55)                      # crosshair
add(popsnd(0.22, 500), 16.45)
add(glide(400, 800, 0.7, 0.04), 17.47)                                                      # slide to the real bug
add(popsnd(0.22, 560), 17.52)
for j, m in enumerate((74, 77, 81)): add(celesta(m, 0.05, 1.0), 18.17 + j * 0.06)          # check
add(popsnd(0.22, 470), 18.82)                                                               # SHAPES THE SHOT
for i in range(10): add(plink(700 * 2 ** (i / 12), 0.06), 20.47 + i * 0.16, pan=0.2)       # droplets launch
add(swell(1.4, 0.06, up=True, fc0=400, fc1=5000), 22.2)
add(splash(0.24), 23.62); add(thud(0.5, 60, 0.35), 23.62)                                   # BLOB
add(popsnd(0.22, 520), 23.67); add(popsnd(0.26, 430), 23.92)
add(popsnd(0.2, 600), 25.0); add(popsnd(0.22, 480), 26.05); add(popsnd(0.24, 440), 26.55)  # REPORTEDLY / HITS / EVERY
for k, ts in enumerate((1.85, 2.35, 2.85, 3.35)):                                          # gallery hits
    add(squirt(0.08), 24.40 + ts, pan=-0.2)
    add(celesta(81 + 3 * k, 0.05, 0.5), 24.40 + ts + 0.32, pan=0.3)
add(squirt(0.08), 28.35); add(alarm(0.04), 28.67)                                          # miss
add(glide(250, 500, 0.5, 0.035), 27.6); add(popsnd(0.2, 620), 27.8)                         # range band
add(glide(800, 250, 0.6, 0.04), 29.2)                                                       # bug drops
add(chomp(0.35), 30.15); add(splash(0.15), 30.15)                                          # gulp
add(popsnd(0.24, 460), 30.3)
for j, m in enumerate((74, 78, 81)): add(celesta(m, 0.05, 0.9), 30.35 + j * 0.08)          # LUNCH IS SERVED
add(thud(0.5, 45, 0.5), 31.65); add(swell(1.0, 0.08, up=True, fc0=80, fc1=600), 31.0)    # THE TWIST
add(popsnd(0.22, 520), 32.93)                                                               # OXFORD STUDY
for i in range(45): add(tick(0.035), 34.23 + i * 0.022, pan=rng.uniform(-0.5, 0.5))         # face grid
for j, m in enumerate((81, 86, 89)): add(celesta(m, 0.06, 1.0), 35.43 + j * 0.08)          # familiar face
add(popsnd(0.2, 560), 35.53); add(popsnd(0.2, 420), 36.83)
add(squirt(0.12), 38.68); add(splash(0.24), 39.13); add(thud(0.45, 75, 0.22), 39.13)       # SPLAT
add(pad((50, 54, 57, 62), 1.8, 0.08), 39.73)                                               # question
add(popsnd(0.22, 500), 39.83); add(popsnd(0.24, 440), 40.38); add(popsnd(0.24, 560), 40.98)
for i in range(3): add(plink(600, 0.04), 41.35 + i * 0.7)                                  # pistol drips
add(popsnd(0.24, 440), 42.18)                                                               # FOLLOW
for tt in (42.38, 44.68): add(squirt(0.07), tt, pan=0.3)
add(pad((50, 54, 57, 62), 2.6, 0.11), 44.5); add(pad((38,), 2.6, 0.08), 44.5)              # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.2), 44.68 + j * 0.1)
add(sub(0.2), 44.68)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
