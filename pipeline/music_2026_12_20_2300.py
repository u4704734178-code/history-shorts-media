"""Procedural score for the pistol shrimp short (23:00, 2026-12-20): tense E-minor reef groove at 100 bpm
(Em-C-Am-B pads, plucked bass, shaker, sparse celesta, bubbles), claw-snap pops + thuds on every BANG, a rising swell
for the slow-motion bubble and a dropout before its collapse, a counter-roll of blips up to 200 dB, a sizzling hiss for
the sun + a bright chime for the flash, a sonar ping and crackle under WWII, a falling glide when the claw drops,
an up-chime when the small claw grows, and an E-major lift on EVERY DAY.
Usage: python3 music_2026_12_20_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 48.2
N = int(SR * DUR)
rng = np.random.default_rng(2012)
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


# ---------- groove: E minor, Em - C - Am - B, 100 bpm ----------
BEAT = 60 / 100
PROG = [(52, 55, 59), (48, 52, 55), (45, 48, 52), (47, 51, 54)]
BASS = [[40, 40, 47, 40], [36, 36, 43, 36], [33, 33, 40, 45], [35, 35, 42, 47]]
MEL = [[76, 79, 83, 79], [76, 79, 84, 79], [72, 76, 81, 76], [75, 78, 83, 78]]
t0 = 0.0; k = 0
while t0 < 47.0:
    c = k % 4
    add(pad(PROG[c], 2.6, 0.055), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 16.0 < tt < 18.3: continue           # dropout before the collapse
        if tt < 3.4 and j % 2: continue         # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.2), tt)
        add(shaker(0.018), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.4 and tt > 3.5:
            add(celesta(MEL[c][j], 0.02 if tt < 44.9 else 0.045, 0.5), tt + BEAT / 2, pan=-0.4)
        if rng.random() < 0.35:
            add(bubble(0.03), tt + rng.uniform(0, BEAT), pan=rng.uniform(-0.6, 0.6))
    t0 += 4 * BEAT; k += 1


def snapbang(t, amp=1.0):
    add(popsnd(0.3 * amp, 900), t); add(thud(0.45 * amp, 55, 0.35), t + 0.02); add(hiss(0.25, 0.05 * amp), t + 0.02)


# ---------- hits ----------
add(popsnd(0.22, 460), 0.88)                                                                 # FIRE A BUBBLE
add(swell(0.45, 0.04, up=True, fc0=300, fc1=2500), 0.9)
snapbang(1.35, 0.8); add(popsnd(0.24, 520), 1.68)                                           # snap / LOUDER
snapbang(1.85, 1.0)                                                                          # BANG
add(popsnd(0.24, 480), 3.87)                                                                 # PISTOL SHRIMP
for j in range(4): add(bubble(0.05, 500 + 140 * j), 3.9 + j * 0.07)
add(popsnd(0.2, 560), 5.25); add(popsnd(0.24, 440), 6.4)                                    # thumb / GIANT CLAW
add(popsnd(0.22, 470), 8.48)                                                                 # WHEN IT SNAPS
snapbang(9.38, 0.9)                                                                          # snap
add(swell(0.6, 0.05, up=True, fc0=500, fc1=5000), 9.8)                                      # jet
add(glide(200, 900, 1.0, 0.04), 11.7); add(popsnd(0.24, 560), 12.78)                       # needle / MPH
add(popsnd(0.22, 470), 13.85); add(popsnd(0.24, 520), 14.8)                                 # JET / BUBBLE
add(swell(1.7, 0.07, up=True, fc0=120, fc1=1800), 14.1)                                     # bubble grows
add(glide(900, 150, 1.6, 0.05), 16.5)                                                        # collapse
snapbang(18.25, 1.2); add(sub(0.22), 18.3)                                                   # BANG
add(popsnd(0.22, 470), 19.6)                                                                 # ONE SNAP
for j in range(18): add(blip(700 + 45 * j, 0.03, 0.05), 20.47 + j * 0.08)                  # counter roll
add(thud(0.4, 65, 0.3), 21.97); add(popsnd(0.26, 520), 21.97)                               # 200
add(popsnd(0.22, 440), 22.72); add(popsnd(0.22, 600), 23.32)                                # DECIBELS / UNDERWATER
add(popsnd(0.22, 470), 24.04); add(popsnd(0.24, 520), 25.02)                                # INSTANT / HOT AS
add(hiss(2.2, 0.035), 24.9)                                                                  # sizzling thermometer
add(popsnd(0.26, 420), 26.42); add(sub(0.18), 26.42)                                         # SUN
add(popsnd(0.24, 560), 27.82)                                                                # FLASH
for j, m in enumerate((88, 91, 95)): add(celesta(m, 0.06, 1.0), 28.2 + j * 0.05)
snapbang(29.95, 0.7); add(popsnd(0.26, 400), 30.38)                                         # SHOCK WAVE / STUNS
add(glide(700, 300, 0.4, 0.04), 30.75); add(glide(650, 280, 0.4, 0.04), 31.0)             # fish / crab flip
add(popsnd(0.22, 500), 32.77); add(popsnd(0.24, 460), 33.77)                                # WWII / COLONIES
for j in range(3): add(blip(1250, 0.05, 0.25), 33.1 + j * 1.2)                              # sonar ping
for j in range(int((37.6 - 34.6) / 0.05)):                                                   # crackle
    add(tick(0.03 * rng.uniform(0.4, 1.0) * min(1, j / 20)), 34.6 + j * 0.05 + rng.uniform(0, 0.04), pan=rng.uniform(-0.7, 0.7))
add(popsnd(0.22, 470), 37.73); add(popsnd(0.24, 400), 38.73)                                # LOSES / GUN CLAW
add(glide(600, 180, 0.8, 0.05), 39.25)                                                       # claw drops
for j, m in enumerate((71, 76, 79, 83, 88)): add(celesta(m, 0.035, 0.6), 41.3 + j * 0.1)   # new claw grows
add(popsnd(0.24, 540), 41.5)
add(pad((52, 55, 59, 64), 1.8, 0.08), 42.9)                                                  # question
add(popsnd(0.22, 500), 42.98); add(popsnd(0.24, 440), 43.58); add(popsnd(0.24, 560), 44.05)
add(popsnd(0.24, 440), 44.98)                                                                # FOLLOW
snapbang(47.34, 0.6)
add(pad((52, 56, 59, 64), 1.5, 0.11), 47.26); add(pad((40,), 1.4, 0.08), 47.26)            # E major lift
for j, m in enumerate((64, 68, 71, 76)): add(celesta(m, 0.06, 1.0), 47.3 + j * 0.08)

# fade
fade = np.ones(N); fl = int(0.7 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
