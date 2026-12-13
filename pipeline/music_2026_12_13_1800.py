"""Procedural score for the chameleon short (18:00, 2026-12-13): bouncy, playful groove in A minor at 104 bpm
(plucked marimba bass, offbeat shaker, pads Am-F-C-G), a tongue 'thwip' + thwack + stopwatch click on the hook, a colour
shimmer on CHAMELEON, a slow tension swell + creak while the spring is stretched and the bow drawn, a bow twang + whoosh
on LETS GO, a rising G-counter plink run and a thud on 264, a stretching glide along the ruler, gloopy mucus bubbles vs
quick spit plinks, a scale creak and catch, a dropout + thud on THE TWIST, an icy down-shimmer for the cold and a
sagging low glide for SLOW DOWN, question thwips, and an A-major lift on EVERY DAY.
Usage: python3 music_2026_12_13_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 44.6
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


# ---------- groove: Am F C G, 4 beats of 0.577 s ----------
BEAT = 60 / 104
PROG = [(57, 60, 64), (53, 57, 60), (48, 52, 55), (55, 59, 62)]
BASS = [[45, 45, 52, 45], [41, 41, 48, 41], [36, 36, 43, 40], [43, 43, 50, 47]]
MEL = [[69, 72, 76, 72], [69, 72, 77, 72], [67, 72, 76, 72], [67, 71, 74, 71]]
t0 = 0.0; k = 0
while t0 < 43.2:
    c = k % 4
    add(pad(PROG[c], 2.6, 0.06), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 32.2 < tt < 33.4: continue           # dropout for THE TWIST
        if tt < 4.2 and j % 2: continue         # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.18), tt)
        add(shaker(0.022), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.5 and tt > 5.8:
            g = 0.026 if tt < 40.6 else 0.05
            add(pluck(MEL[c][j] + 12, g, 0.15), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(popsnd(0.22, 460), 0.95); add(popsnd(0.24, 400), 1.95); add(popsnd(0.24, 520), 3.0)    # FIRE / 0 / 60 MPH
add(tick(0.1), 4.15); add(tick(0.1), 4.6)                                                    # stopwatch click
add(popsnd(0.24, 560), 4.35)                                                                 # 0.01 SEC
add(thwip(0.14), 4.36); add(chomp(0.3), 4.46); add(thud(0.35, 80, 0.18), 4.46)              # tongue + thwack
add(glide(1200, 300, 0.5, 0.04), 4.7)                                                        # reel back
add(popsnd(0.24, 480), 6.65)                                                                 # CHAMELEON
for j, m in enumerate((76, 79, 83, 88)): add(celesta(m, 0.04, 0.8), 6.7 + j * 0.09)         # colour shimmer
add(popsnd(0.22, 470), 7.67); add(popsnd(0.24, 540), 8.82)                                  # TONGUE / CATAPULT
for tt in (8.02, 10.5, 12.12): add(tick(0.07), tt)                                           # labels
add(swell(4.4, 0.07, up=True, fc0=90, fc1=900), 11.22); add(creak(3.8, 0.05), 11.4)         # stretching
add(glide(110, 260, 3.6, 0.03), 11.22)
add(creak(1.2, 0.06), 13.77)                                                                 # bow drawn
add(twang(0.22), 15.9); add(swell(0.5, 0.08, up=False, fc0=600, fc1=6000), 15.92)          # LETS GO
add(popsnd(0.26, 430), 15.88); add(thwip(0.1), 15.95)
add(popsnd(0.22, 520), 16.9)                                                                 # THUMB-SIZED
for i in range(12): add(plink(500 * 2 ** (i / 8), 0.05), 18.52 + i * 0.13, pan=0.2)         # G counter
add(thud(0.5, 55, 0.4), 20.12); add(popsnd(0.24, 440), 20.12)                               # 264 G
add(popsnd(0.22, 480), 20.9)                                                                 # TONGUE REACHED
add(glide(300, 1200, 1.1, 0.05), 21.75)                                                      # ruler stretch
for j, tt in enumerate((21.85, 22.3, 22.75)): add(celesta(76 + 4 * j, 0.05, 0.6), tt)
add(popsnd(0.24, 520), 22.85)
add(popsnd(0.22, 500), 23.95)                                                                # STICKY TIP
for j in range(4): add(gloop(0.07, 160 + 30 * j), 24.6 + j * 0.9)                           # mucus strand
add(popsnd(0.26, 430), 25.8)                                                                 # x400
for j in range(5): add(plink(1400, 0.04), 27.5 + j * 0.62, pan=-0.3)                        # spit drips
add(swell(0.6, 0.05, up=True, fc0=300, fc1=3000), 28.5); add(popsnd(0.22, 500), 28.75)      # scale in
add(creak(0.9, 0.05), 28.9)
add(thwip(0.12), 29.1); add(chomp(0.25), 29.22); add(popsnd(0.24, 460), 29.15)             # REEL IN PREY
add(popsnd(0.24, 560), 30.65)
for j, m in enumerate((76, 81, 84)): add(celesta(m, 0.05, 0.9), 30.7 + j * 0.08)           # 1/3
add(thud(0.5, 45, 0.5), 32.45); add(swell(0.9, 0.07, up=True, fc0=80, fc1=600), 31.6)     # THE TWIST
add(popsnd(0.22, 520), 33.45)                                                                # spring chip
add(twang(0.08), 33.6)
add(popsnd(0.24, 470), 34.95)                                                                # STAYS FAST
add(popsnd(0.24, 600), 36.25)                                                                # IN THE COLD
for j, m in enumerate((91, 88, 84, 81, 79)): add(celesta(m, 0.035, 0.7), 36.3 + j * 0.12)  # icy shimmer
add(hiss(1.2, 0.03), 36.3)
for j, m in enumerate((76, 81)): add(celesta(m, 0.05, 0.8), 37.3 + j * 0.08)               # STILL FAST
add(glide(420, 140, 1.1, 0.05), 37.75); add(popsnd(0.22, 360), 38.0)                       # MUSCLES SLOW DOWN
add(pad((57, 60, 64, 69), 1.8, 0.08), 38.85)                                                # question
add(popsnd(0.22, 500), 38.97); add(popsnd(0.24, 440), 39.5); add(popsnd(0.24, 560), 39.9)
add(thwip(0.08), 39.35); add(thwip(0.08), 40.05)
add(popsnd(0.24, 440), 40.75)                                                                # FOLLOW
add(thwip(0.1), 43.3); add(chomp(0.25), 43.4)                                                # catch
add(pad((57, 61, 64, 69), 1.5, 0.11), 43.1); add(pad((45,), 1.5, 0.08), 43.1)              # A major lift
for j, m in enumerate((69, 73, 76, 81)): add(celesta(m, 0.06, 1.2), 43.27 + j * 0.1)
add(sub(0.2), 43.27)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
