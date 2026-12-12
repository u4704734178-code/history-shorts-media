"""Procedural score for the tardigrade short (23:00, 2026-12-12): dreamy E-minor space groove at 84 bpm (soft pads
Em-C-G-D, plucked bass, celesta melody), a low space swell under the hook, a buzzer on the crossed-out spacesuit, eight
rising plinks as the legs light up, a falling glide as the water bear shrinks to salt-grain size, warm swell + steam
hiss as the moss dries, a creaking down-glide as it curls into a tun, draining water plinks and a falling needle into a
thud, a rocket rumble + arrival chime, hatch click and ten day ticks, a drop + splash as a tun revives, egg-crack ticks,
a dropout + thud on THE TWIST, ice crackle, rolling year ticks, a thaw glide, baby blips, and an E-major lift.
Usage: python3 music_2026_12_12_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 47.1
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


def rumble(dur, amp=0.15):
    n = int(dur * SR); t = np.arange(n) / SR
    y = lp(rng.normal(0, 1, n), 180) * 3
    return y * np.minimum(1, t / 0.3) * np.minimum(1, (dur - t) / 0.6) * amp


# ---------- groove: Em C G D, 4 beats of 0.714 s ----------
BEAT = 60 / 84
PROG = [(52, 55, 59), (48, 52, 55), (55, 59, 62), (50, 54, 57)]
BASS = [[40, 40, 47, 40], [36, 36, 43, 36], [43, 43, 50, 43], [38, 38, 45, 42]]
MEL = [[64, 67, 71, 67], [64, 67, 72, 67], [62, 67, 71, 74], [62, 66, 69, 66]]
t0 = 0.0; k = 0
while t0 < 45.3:
    c = k % 4
    add(pad(PROG[c], 3.2, 0.07), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 32.55 < tt < 33.9: continue           # dropout for THE TWIST
        if tt < 2.4 and j % 2: continue           # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.07, 0.22), tt)
        add(shaker(0.018), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.55 and tt > 5.2:
            add(celesta(MEL[c][j] + 12, 0.022 if tt < 42.7 else 0.04, 0.6), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(swell(1.3, 0.06, up=True, fc0=60, fc1=500), 0.0); add(sub(0.16), 1.32)
add(popsnd(0.22, 460), 1.32); add(popsnd(0.24, 520), 2.42)
for j, m in enumerate((76, 79, 83, 88)): add(celesta(m, 0.04, 0.9), 2.5 + j * 0.08)     # OUTER SPACE
add(blip(900, 0.05, 0.12), 4.2); add(alarm(0.035), 4.75)                                 # helmet + cross
add(popsnd(0.24, 480), 5.86); add(celesta(83, 0.04), 7.11); add(popsnd(0.2, 600), 7.11)  # TARDIGRADE / water bear
for i in range(8): add(plink(600 * 2 ** (i * 2 / 12), 0.06), 8.42 + i * 0.15, pan=-0.3 + i * 0.08)  # legs
add(glide(900, 300, 0.9, 0.04), 9.9)                                                     # shrink
add(blip(1500, 0.05, 0.1), 11.11); add(popsnd(0.2, 560), 11.66)                          # salt grain
add(popsnd(0.22, 460), 12.44); add(popsnd(0.24, 420), 13.09)                             # DRIES OUT
add(swell(1.4, 0.05, up=True, fc0=300, fc1=2000), 13.0); add(hiss(1.6, 0.03), 13.3)       # sun + steam
add(glide(500, 220, 1.1, 0.045), 14.09)                                                  # legs retract
add(popsnd(0.22, 480), 15.54); add(popsnd(0.24, 400), 16.29)                             # CURLS / DRY BALL
add(glide(400, 150, 1.4, 0.04), 15.6); add(celesta(79, 0.045), 16.74)                    # tun chip
add(popsnd(0.22, 470), 17.54); add(popsnd(0.24, 430), 18.69)                             # LOSES / ALL ITS WATER
for i in range(10): add(plink(1200 * 2 ** (-i / 12), 0.045), 17.8 + i * 0.19, pan=-0.3)  # tank drains
add(glide(700, 120, 1.9, 0.045), 20.14); add(popsnd(0.24, 380), 20.99)                    # needle falls / SHUTS DOWN
add(thud(0.45, 50, 0.4), 21.69)                                                          # pause
add(popsnd(0.26, 440), 22.57); add(sub(0.2), 22.57); add(popsnd(0.2, 600), 23.27)        # 2007 / ESA
add(rumble(2.2, 0.2), 23.92); add(swell(2.0, 0.07, up=True, fc0=100, fc1=3000), 23.92)   # launch
for j, m in enumerate((71, 76, 79)): add(celesta(m, 0.05, 0.9), 26.02 + j * 0.08)       # in orbit
add(tick(0.1), 26.72); add(popsnd(0.22, 520), 26.72)                                     # hatch opens
for i in range(10): add(tick(0.07), 27.77 + i * 0.07)                                    # ten days
add(popsnd(0.24, 460), 28.5)
add(popsnd(0.2, 560), 28.85); add(plink(1100, 0.07), 29.15); add(splash(0.16), 29.55)     # drop on tun
add(glide(250, 700, 0.8, 0.04), 29.65); add(popsnd(0.24, 480), 29.8)                      # MANY WOKE UP
add(popsnd(0.22, 520), 31.3); add(popsnd(0.22, 440), 32.1)                                # EGGS / HATCHED
for i in range(3): add(tick(0.09), 32.05 + i * 0.08); add(blip(1600 + 200 * i, 0.04, 0.08), 32.35 + i * 0.08)
add(thud(0.5, 45, 0.5), 32.83); add(swell(0.9, 0.07, up=True, fc0=80, fc1=600), 32.0)    # THE TWIST
for i in range(6): add(tick(0.06), 33.73 + i * 0.05 + rng.uniform(0, 0.03), pan=rng.uniform(-0.5, 0.5))  # ice
add(popsnd(0.2, 560), 35.13); add(popsnd(0.2, 600), 35.68)                                # chips
for i in range(24): add(tick(0.05), 36.68 + i * 0.05)                                     # year roll
add(popsnd(0.22, 500), 37.43)
add(glide(300, 900, 0.9, 0.04), 38.08)                                                    # thaw
for i in range(5): add(plink(800 + 120 * i, 0.04), 38.15 + i * 0.22, pan=0.3)
for j, m in enumerate((83, 88)): add(celesta(m, 0.05, 0.9), 39.03 + j * 0.08)             # the one
for i in range(3): add(blip(1800 + 300 * i, 0.05, 0.08), 39.88 + i * 0.15)                # babies
add(popsnd(0.24, 480), 39.83)
add(pad((52, 55, 59, 64), 1.9, 0.08), 40.82)                                              # question
add(popsnd(0.22, 500), 40.92); add(popsnd(0.24, 440), 41.67)
add(popsnd(0.24, 440), 42.86)                                                             # FOLLOW
add(pad((52, 56, 59, 64), 2.4, 0.11), 45.3); add(pad((40,), 2.4, 0.08), 45.3)              # E major lift
for j, m in enumerate((64, 68, 71, 76)): add(celesta(m, 0.06, 1.2), 45.49 + j * 0.1)
add(popsnd(0.24, 500), 45.49); add(sub(0.2), 45.49)

fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
