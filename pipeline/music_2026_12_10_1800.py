"""Procedural score for the immortal-jellyfish short (18:00, 2026-12-10): slow underwater ambient in A minor at 80 bpm
(warm detuned pads Am-F-C-G, glassy celesta arpeggio, soft sub pulse, filtered-noise 'water' bed with bubble pops),
a reverse 'rewind' swell on BACK, a pop on A BABY / IMMORTAL / POLYP / GENES, a low thud on DIE, a falling glide while
the jellyfish sinks, clock ticks under the hour counter, rising bubbly blips for the new jellies, ten rising counter
blips for the 10x, a whoosh on the 2-year bar, a swell on FOREVER, a stamp thud on MAYBE, a chomp when it is eaten,
and a final A-major-lift chord on EVERY DAY.
Usage: python3 music_2026_12_10_1800.py out.wav"""
import sys, wave, numpy as np
from scipy.signal import butter, lfilter

SR = 48000
DUR = 58.4
N = int(SR * DUR)
rng = np.random.default_rng(1210)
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


# ---------- bed ----------
x = rng.normal(0, 1, N)
wbed = lp(x, 380) * 0.05
lfo = 0.75 + 0.25 * np.sin(2 * np.pi * np.arange(N) / SR * 0.11)
out[:, 0] += wbed * lfo
out[:, 1] += np.roll(wbed, 2400) * lfo
for k in range(70):
    add(bubble(rng.uniform(0.015, 0.04)), rng.uniform(0.5, DUR - 0.5), pan=rng.uniform(-0.8, 0.8))

# ---------- harmony: Am F C G, 4 beats of 0.75 s = 3 s each, pads slightly longer ----------
BEAT = 0.75
PROG = [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)]
ARP = [[69, 72, 76, 72, 81, 76, 72, 76], [65, 69, 72, 69, 77, 72, 69, 72], [67, 72, 76, 72, 79, 76, 72, 76], [67, 71, 74, 71, 79, 74, 71, 74]]
t0 = 0.0; k = 0
while t0 < DUR - 1.0:
    c = k % 4
    end_section = 55.5
    if t0 >= end_section: break
    add(pad(PROG[c], 3.6, 0.09), max(0, t0 - 0.3))
    add(pad((PROG[c][0] - 12,), 3.6, 0.07), max(0, t0 - 0.3))
    for j in range(8):
        tt = t0 + j * BEAT / 2
        # quieter arp under dense narration, a little brighter in the hook and the end
        g = 0.035 if 7 < tt < 53 else 0.05
        if rng.random() < 0.85:
            add(celesta(ARP[c][j], g), tt, pan=-0.5 + (j % 4) * 0.33)
    for j in range(4):
        tt = t0 + j * BEAT
        if tt > 1.0 and not (16.2 < tt < 17.0) and not (44.2 < tt < 45.0):
            add(sub(0.12 if j % 2 else 0.17), tt)
    t0 += 4 * BEAT; k += 1

# ---------- hits synced to the cuts ----------
add(swell(1.3, 0.16, up=False, fc0=500, fc1=5000), 1.9)           # rewind on BACK
for k in range(6): add(bubble(0.06, 700 + 120 * k), 2.0 + k * 0.12, pan=-0.3)
add(popsnd(0.3, 520), 3.45)                                        # A BABY
add(glide(330, 660, 1.6, 0.04), 4.7)                               # and again (up)
add(popsnd(0.28, 460), 8.5)                                        # IMMORTAL
add(celesta(88, 0.07, 1.4), 9.7)
add(celesta(81, 0.06, 1.2), 11.3)                                  # fingernail
add(popsnd(0.18, 380), 14.1); add(popsnd(0.18, 400), 15.2)          # ladder
add(thud(0.55, 50, 0.6), 16.3)                                     # DIE
for k, tt in enumerate((17.9, 18.6, 19.7)): add(popsnd(0.16, 300 - 30 * k), tt)
add(glide(520, 260, 0.8, 0.05), 20.5)                              # shrinks
add(glide(700, 180, 2.6, 0.05), 22.9)                              # sinks
add(thud(0.25, 70, 0.25), 25.1)                                    # blob lands
for k in range(16): add(tick(0.07 if k % 2 else 0.1), 25.6 + k * 0.1)  # hour counter
add(popsnd(0.3, 440), 28.65)                                       # POLYP
for k in range(10): add(bubble(0.07, 600 + 60 * k), 31.8 + k * 0.17, pan=0.3)  # new jellies
add(celesta(84, 0.06, 1.2), 32.3); add(celesta(88, 0.06, 1.2), 32.7)
for k in range(10): add(celesta(72 + k * 2 if k < 7 else 72 + 12 + (k - 7) * 2, 0.045, 0.3), 36.05 + k * 0.26)  # counter
add(popsnd(0.3, 560), 38.65)
add(swell(1.0, 0.1, up=True), 39.3)                                # 2-year bar
add(swell(1.4, 0.14, up=True, fc0=200, fc1=2500), 41.0)           # FOREVER
add(celesta(81, 0.07, 1.6), 42.3)
add(thud(0.45, 80, 0.2), 44.35)                                    # MAYBE stamp
add(glide(150, 110, 3.0, 0.05), 45.6)                              # predators
add(chomp(0.45), 48.95)                                            # eaten
add(popsnd(0.26, 480), 51.95)                                      # GENES
for k in range(6): add(celesta(76 + (k % 3) * 3, 0.035, 0.5), 52.2 + k * 0.2)
# ending: A major lift
add(pad((57, 61, 64, 69), 3.2, 0.11), 55.2)
add(pad((45,), 3.2, 0.09), 55.2)
for j, m in enumerate((69, 73, 76, 81)): add(celesta(m, 0.06, 1.5), 56.9 + j * 0.12)
add(sub(0.2), 56.9)

# fade
fade = np.ones(N); fl = int(0.8 * SR); fade[-fl:] = np.linspace(1, 0, fl)
out *= fade[:, None]
out /= max(1e-6, np.abs(out).max()) / 0.8
pcm = (out * 32767).astype(np.int16)
with wave.open(sys.argv[1], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', DUR)
