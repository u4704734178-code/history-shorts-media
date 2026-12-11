"""Procedural score for the peregrine-falcon short (23:00, 2026-12-11): airy driving groove in B minor at 112 bpm
(plucked bass, offbeat shaker, soft pads Bm-G-D-A), a wind swell + whoosh as the falcon dives past the race car, pops on
PEREGRINE / FALCON, a rising glide on the climb and a falling whoosh on the plunge, LED blips as the speed bar fills to
200+, radar pings while 242 MPH counts up, an air hiss through the nostril panel with a swish for each third-eyelid
sweep, a whoosh + thud + chomp on WHAM, a dropout + low thud on THE TWIST, a sinking glide as the curve falls, crackle
ticks on the eggshell, a stamp thud on NEARLY WIPED OUT, a D-major lift on BACK, and a B-major-to-D lift on EVERY DAY.
Usage: python3 music_2026_12_11_2300.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 47.2
N = int(SR * DUR)
rng = np.random.default_rng(12112300)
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


# ---------- groove: Bm G D A, 4 beats of 0.536 s ----------
BEAT = 60 / 112
PROG = [(47, 50, 54), (43, 47, 50), (50, 54, 57), (45, 49, 52)]
BASS = [[35, 35, 42, 35], [31, 31, 38, 31], [38, 38, 45, 38], [33, 33, 40, 37]]
MEL = [[66, 69, 71, 69], [67, 71, 74, 71], [66, 69, 74, 69], [64, 69, 73, 69]]
t0 = 0.0; k = 0
while t0 < 45.0:
    c = k % 4
    add(pad(PROG[c], 2.6, 0.065), max(0, t0 - 0.2))
    for j in range(4):
        tt = t0 + j * BEAT
        if 30.85 < tt < 31.8: continue          # dropout for THE TWIST
        if tt < 2.7 and j % 2: continue          # sparse under the hook
        add(pluck(BASS[c][j], 0.11 if j == 0 else 0.08, 0.22), tt)
        add(shaker(0.025), tt + BEAT / 2, pan=0.4)
        if rng.random() < 0.5 and tt > 3.0:
            g = 0.03 if tt < 42.5 else 0.05
            add(pluck(MEL[c][j] + 12, g, 0.18), tt + BEAT / 2, pan=-0.4)
    t0 += 4 * BEAT; k += 1

# ---------- hits ----------
add(swell(2.4, 0.1, up=True, fc0=300, fc1=5000), 0.9); add(hiss(1.6, 0.05), 2.4)           # dive past the car
add(popsnd(0.22, 440), 0.95); add(popsnd(0.22, 500), 1.5)                                  # FALL OUT / OF THE SKY
add(thud(0.45, 60, 0.3), 2.75)                                                             # RACE CAR
add(popsnd(0.24, 460), 4.25); add(popsnd(0.26, 540), 4.8)                                  # PEREGRINE / FALCON
add(celesta(78, 0.04, 0.8), 4.8)
add(popsnd(0.22, 480), 5.77)                                                               # CLIMBS HIGH
add(glide(220, 660, 1.4, 0.05), 5.52)                                                      # climb
add(popsnd(0.22, 560), 7.02); add(puff(0.08, 1200), 7.1)                                   # TUCKS ITS WINGS
add(swell(1.1, 0.12, up=True, fc0=400, fc1=6000), 8.22); add(glide(1200, 180, 1.1, 0.05), 8.22)  # plunge
add(popsnd(0.22, 460), 8.37); add(thud(0.5, 55, 0.35), 9.07)                               # DROPS / MISSILE
for i in range(20): add(blip(500 + 45 * i, 0.04, 0.06), 11.12 + i * 0.065, pan=-0.3 + 0.03 * i)  # LED bar
add(hiss(1.2, 0.05), 11.3)                                                                 # falcon streaks by
add(popsnd(0.26, 420), 12.92)                                                              # MILES PER HOUR
add(popsnd(0.24, 500), 15.62)                                                              # FRIGHTFUL
add(blip(900, 0.05, 0.1), 16.52)                                                           # radar box on
for i in range(8): add(blip(1500, 0.045, 0.07), 17.32 + i * 0.11)                          # counting
add(blip(2000, 0.07, 0.2), 18.25); add(thud(0.4, 70, 0.25), 18.25)                          # 242 lands
for tt in (18.6, 19.3, 20.0): add(blip(1400, 0.035, 0.12), tt, pan=0.3)                   # radar pings
add(swell(1.4, 0.06, up=False, fc0=600, fc1=3000), 18.8)                                   # skydiver wind
add(popsnd(0.22, 520), 21.85)                                                              # NOSTRIL CONES
add(hiss(3.2, 0.04), 21.6); add(glide(900, 500, 0.8, 0.03), 23.75)                          # air, deflected
add(popsnd(0.22, 560), 25.65)                                                              # THIRD EYELID
for tt in (25.65, 26.75, 27.85): add(puff(0.06, 2400), tt + 0.1)                           # membrane swishes
add(swell(1.3, 0.1, up=True, fc0=400, fc1=6000), 28.2)                                     # stoop
add(thud(0.6, 55, 0.4), 29.52); add(chomp(0.35), 29.52)                                     # WHAM
for i in range(6): add(puff(0.04, 3000), 29.6 + i * 0.07)                                  # feathers
add(popsnd(0.22, 480), 29.47); add(popsnd(0.24, 440), 30.32)                               # OUT OF THE AIR / FEET
add(thud(0.5, 45, 0.5), 30.95); add(swell(0.8, 0.06, up=True, fc0=100, fc1=800), 31.0)     # THE TWIST
add(popsnd(0.24, 420), 32.9)                                                               # DDT
add(glide(500, 120, 2.6, 0.04), 33.1)                                                      # curve falls
for i in range(8): add(tick(0.08), 33.3 + i * 0.12)                                        # eggshell cracks
add(thud(0.5, 60, 0.3), 34.6)                                                              # NEARLY WIPED OUT
add(pad((50, 54, 57, 62), 2.6, 0.09), 37.3)                                                # back: D major lift
add(popsnd(0.24, 520), 38.11)
for j, m in enumerate((74, 78, 81)): add(celesta(m, 0.045, 1.0), 38.2 + j * 0.13)
add(celesta(86, 0.04, 1.0), 38.9)                                                          # nest
add(popsnd(0.22, 480), 40.63); add(popsnd(0.26, 420), 40.98); add(popsnd(0.22, 540), 41.68)  # question
add(hiss(1.6, 0.04), 40.6)
add(popsnd(0.24, 440), 42.9)                                                               # FOLLOW
add(pad((47, 51, 54, 59), 1.6, 0.08), 43.8)
add(pad((50, 54, 57, 62), 2.4, 0.11), 45.2); add(pad((38,), 2.4, 0.08), 45.2)              # D major lift
for j, m in enumerate((62, 66, 69, 74)): add(celesta(m, 0.06, 1.2), 45.31 + j * 0.1)
add(sub(0.2), 45.31)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
