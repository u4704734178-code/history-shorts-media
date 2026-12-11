"""Procedural score for the electric-eel short (18:00, 2026-12-11): tense-playful groove in E minor at 100 bpm
(plucked bass, offbeat shaker, soft pads Em-C-D-B), an electric mains hum under the hook, a rising glide as the
voltmeter needle sweeps, a crackling zap + thud on 860 VOLTS, a pop on EEL and a downward glide + stamp on NOT AN EEL,
a river shimmer + pin chime on AMAZON, a rising hum while the organ fills, battery clicks, a click cascade and a big zap
on FIRE THEM ALL, seven ascending blips for the outlets, underwater bubbles, paired sonar blips for the double pulses, a
ratchet on TWITCH and a lock-on beep + thud on FOUND, a dropout + low swell on CORNERED, a splash on the leap, a
sustained crackling buzz while the current runs, and an E-major lift on EVERY DAY.
Usage: python3 music_2026_12_11_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 42.0
N = int(SR * DUR)
rng = np.random.default_rng(1211)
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


# ---------- groove: Em C D B, 4 beats of 0.6 s ----------
BEAT = 0.6
PROG = [(52, 55, 59), (48, 52, 55), (50, 54, 57), (47, 51, 54)]
BASS = [[40, 40, 47, 40], [36, 36, 43, 36], [38, 38, 45, 38], [35, 35, 42, 39]]
MEL = [[64, 67, 71, 67], [64, 67, 72, 67], [66, 69, 74, 69], [63, 66, 71, 66]]
t0 = 0.0; k = 0
while t0 < 40.8:
    c = k % 4
    add(pad(PROG[c], 2.8, 0.07), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 28.0 < tt < 29.4: continue           # dropout for CORNERED
        if tt < 2.9 and j % 2: continue          # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.22), tt)
        add(shaker(0.025), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.55 and tt > 3.0:
            g = 0.03 if tt < 37.5 else 0.05
            add(pluck(MEL[c][j] + 12, g, 0.18), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(hum(3.0, 0.05), 0.0)                                                                   # mains hum under the hook
add(zap(0.25, 0.1), 1.0, pan=-0.3)                                                         # ZAP
add(glide(150, 900, 1.0, 0.06), 1.85)                                                      # needle sweep
for i in range(10): add(tick(0.05), 1.9 + i * 0.1)
add(zap(0.6, 0.16), 2.85); add(thud(0.5, 55, 0.4), 2.85)                                    # 860 VOLTS
add(swell(0.5, 0.08, up=True), 3.2)
add(popsnd(0.24, 460), 4.8)                                                                # EEL
add(glide(700, 180, 0.45, 0.06), 5.65)                                                     # strike-through
add(thud(0.45, 80, 0.2), 6.4)                                                              # NOT AN EEL stamp
add(popsnd(0.24, 520), 7.35)                                                               # KNIFEFISH
for j, m in enumerate((76, 79, 83)): add(celesta(m, 0.04, 0.8), 7.95 + j * 0.15)           # river shimmer
add(celesta(88, 0.06, 1.0), 8.45)                                                          # pin
add(popsnd(0.26, 480), 9.8)                                                                # 80%
add(glide(120, 480, 1.6, 0.05), 9.95); add(hum(1.6, 0.035, 80), 9.95)                      # organ fills
add(popsnd(0.22, 560), 11.05)                                                              # ELECTRIC ORGANS
for i in range(24): add(blip(900 + 25 * i, 0.035, 0.05), 12.75 + i * 0.085, pan=rng.uniform(-0.4, 0.4))  # batteries
add(popsnd(0.24, 440), 15.55)                                                              # FIRE THEM ALL
for i in range(18): add(tick(0.06), 15.85 + i * 0.045)                                     # cascade
add(zap(0.9, 0.18), 16.7); add(thud(0.6, 50, 0.45), 16.7)                                   # big bolt
add(popsnd(0.24, 500), 17.15)                                                              # RECORD JOLT
add(popsnd(0.26, 420), 18.4)                                                               # 7x
for i in range(7): add(blip(600 * 2 ** (i / 7), 0.06, 0.12), 18.4 + i * 0.12)              # outlets
for i in range(10): add(bubble(0.04), 21.1 + i * 0.13 + rng.uniform(0, 0.05), pan=0.3)     # underwater
for pt in (2.5, 2.62, 3.25, 3.37, 4.3, 4.42):                                              # double pulses
    add(blip(1800, 0.07, 0.07), 21.0 + pt, pan=-0.2); add(zap(0.08, 0.05), 21.0 + pt)
for i in range(12): add(tick(0.07), 25.4 + i * 0.06)                                       # TWITCH ratchet
add(blip(1300, 0.06, 0.12), 26.65); add(blip(1750, 0.06, 0.18), 26.8)                       # lock-on
add(thud(0.45, 80, 0.2), 27.0)                                                             # FOUND
add(swell(1.3, 0.1, up=True, fc0=80, fc1=700), 28.0); add(thud(0.5, 45, 0.5), 28.3)       # CORNERED
add(swell(0.5, 0.08, up=True, fc0=500, fc1=5000), 29.0); add(splash(0.22), 29.6)           # leap + splash
add(popsnd(0.22, 520), 29.45)
add(hum(1.7, 0.03, 90), 31.2)                                                              # chin press
add(buzz(2.4, 0.07), 33.0); add(zap(0.5, 0.14), 33.0); add(thud(0.4, 60, 0.3), 33.0)       # current through
add(zap(0.4, 0.1), 33.55, pan=0.4)
add(pad((52, 56, 59, 64), 1.6, 0.09), 35.4)                                                # question lift
add(popsnd(0.22, 500), 35.6); add(popsnd(0.24, 560), 36.2)
add(popsnd(0.24, 440), 37.15)                                                              # FOLLOW
for tt in (38.0, 39.0, 39.75): add(zap(0.2, 0.06), tt, pan=0.3)
add(pad((52, 56, 59, 64), 2.4, 0.11), 39.6); add(pad((40,), 2.4, 0.08), 39.6)              # E major lift
for j, m in enumerate((64, 68, 71, 76)): add(celesta(m, 0.06, 1.2), 39.75 + j * 0.1)
add(sub(0.2), 39.75)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
