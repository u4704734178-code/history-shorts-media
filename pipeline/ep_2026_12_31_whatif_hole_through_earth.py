"""WHAT IF (2026-12-31, 13:00): What if you dug a hole through the Earth and jumped in?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2, tightened 0.22/0.10/1.10 (tighten_voice.py) -> 36.7 s.
Facts: Kola Superdeep Borehole 12,262 m (deepest ever drilled; ~0.19% of the way to the centre, Earth radius
6,371 km); ESRF 2013: ~6,000 C at the inner-core boundary, "as hot as the surface of the Sun"; gravity tunnel
(no air): uniform Earth 42 min 12 s, realistic density 38 min 11 s (Klotz 2015, Am. J. Phys., via Live Science),
top speed over 8 km/s in the middle; without friction you oscillate back and forth like a pendulum; in a
uniform-density model any straight (chord) tunnel takes the same ~42 min (gravity train).
Usage: python3 ep_2026_12_31_whatif_hole_through_earth.py <workdir> stills t... | scene i | cuts
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
WORDS = load_words(os.path.join(WD, 'words.json'))
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
YEL = (255, 214, 64); RED = (255, 64, 52); CYAN = (90, 220, 255); INK = (26, 24, 26)
KEY = {'JUMPED', '12', '1%', '6,000°', 'SUN', 'magic', '8', 'second', 'back', '40', 'forever', 'any', 'short',
       'jump', 'Earth', 'WHAT', 'IF', 'core', 'twist'}


def wt(word, n=1):
    k = 0
    for t, a, b in WORDS:
        if t.strip('.,!?…').lower() == word.lower():
            k += 1
            if k == n: return a
    raise KeyError(word)


END = WORDS[-1][2] + 0.6
CUTS = [0.0, wt('First') - 0.05, wt('and', 2) - 0.05, wt('But') - 0.05, wt('fall') - 0.14, wt('then') - 0.05,
        wt("Here's") - 0.05, wt('theory') - 0.32, wt('Would') - 0.05, END]


def kicker(f, a=1.0):
    put_text(f, 'WHAT IF?', W / 2, 300, 58, alpha=a, weight=900, fill=YEL, stroke=4, stroke_fill=(20, 16, 0))


def big(f, txt, cy, a=1.0, size=150, col=(255, 255, 255), sc=1.0, cx=None):
    put_text(f, txt, W / 2 if cx is None else cx, cy, size, alpha=a, scale=sc, weight=900, fill=col, stroke=6, stroke_fill=(10, 10, 14))


def small(f, txt, cx, cy, size=40, a=1.0, col=(255, 255, 255)):
    put_text(f, txt, cx, cy, size, alpha=a, weight=800, fill=col, stroke=4, stroke_fill=(10, 10, 14))


def flash(f, a, col=(255, 255, 255)):
    if a > 0: cv2.addWeighted(f, 1 - a, np.full_like(f, col), a, 0, f)


def shake(f, t, amp):
    if amp <= 0.2: return f
    M = np.float32([[1.03, 0, -W * 0.015 + math.sin(t * 61) * amp], [0, 1.03, -H * 0.015 + math.cos(t * 47) * amp]])
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def zoom(f, z, cx=W / 2, cy=H / 2):
    if abs(z - 1) < 1e-3: return f
    M = np.float32([[z, 0, cx - z * cx], [0, z, cy - z * cy]])
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def P(x, y): return (int(round(x)), int(round(y)))


def alpha_draw(f, a, fn):
    if a <= 0.01: return
    ov = f.copy(); fn(ov); cv2.addWeighted(ov, a, f, 1 - a, 0, f)


# ---------------- figures (original drawings) ----------------
def person(f, cx, gy, h, col=(240, 240, 245), up=1, arms_up=False):
    """gy = feet line; up=+1 standing, -1 upside down (feet at gy, head below)."""
    u = h / 8.0
    Y = lambda k: gy - up * k * u
    cv2.circle(f, P(cx, Y(7.3)), max(1, int(0.62 * u)), col, -1, cv2.LINE_AA)
    cv2.rectangle(f, P(cx - 0.9 * u, Y(6.5)), P(cx + 0.9 * u, Y(3.6)), col, -1, cv2.LINE_AA)
    for sx in (-1, 1):
        if arms_up:
            cv2.line(f, P(cx + sx * 0.8 * u, Y(6.3)), P(cx + sx * 1.9 * u, Y(8.6)), col, max(1, int(0.42 * u)), cv2.LINE_AA)
        else:
            cv2.line(f, P(cx + sx * 0.9 * u, Y(6.2)), P(cx + sx * 1.3 * u, Y(3.4)), col, max(1, int(0.42 * u)), cv2.LINE_AA)
        cv2.line(f, P(cx + sx * 0.45 * u, Y(3.7)), P(cx + sx * (0.9 if arms_up else 0.6) * u, Y(0.1)), col, max(1, int(0.55 * u)), cv2.LINE_AA)


LAYERS = [(1.0, (126, 96, 66)), (0.965, (186, 72, 40)), (0.80, (204, 92, 44)), (0.546, (240, 146, 46)), (0.19, (255, 228, 130))]


def earth_cut(f, cx, cy, R, glow=0.0, hole=0.0, tube=0.0, outline=True):
    """Cross-section of the Earth: crust, mantle, outer and inner core (radii to scale)."""
    add_glow(f, cx, cy, R * 1.12, (80, 150, 255), 0.35)
    for r, col in LAYERS:
        cv2.circle(f, P(cx, cy), int(R * r), col, -1, cv2.LINE_AA)
    if glow > 0:
        add_glow(f, cx, cy, R * 0.45, (255, 200, 90), glow)
    if outline:
        cv2.circle(f, P(cx, cy), int(R), (70, 170, 120), max(3, int(R * 0.018)), cv2.LINE_AA)
    if hole > 0:
        y1 = cy - R + 2 * R * hole
        cv2.line(f, P(cx, cy - R - 4), P(cx, y1), (14, 12, 16), max(4, int(R * 0.04)), cv2.LINE_AA)
    if tube > 0:
        a = tube
        alpha_draw(f, a, lambda o: cv2.line(o, P(cx, cy - R - 6), P(cx, cy + R + 6), (20, 40, 60), int(R * 0.09), cv2.LINE_AA))
        alpha_draw(f, a, lambda o: cv2.line(o, P(cx, cy - R - 6), P(cx, cy + R + 6), CYAN, 4, cv2.LINE_AA))
        add_glow(f, cx, cy, R * 0.12, CYAN, 0.5 * a)


def infinity(f, cx, cy, s, col, th, prog=1.0):
    pts = []
    n = int(200 * prog)
    for k in range(max(2, n)):
        t = 2 * math.pi * k / 200
        d = 1 + math.sin(t) ** 2
        pts.append(P(cx + s * math.cos(t) / d, cy + s * math.sin(t) * math.cos(t) / d))
    cv2.polylines(f, [np.array(pts, np.int32)], False, col, th, cv2.LINE_AA)


def sun(f, cx, cy, r, a=1.0):
    alpha_draw(f, a, lambda o: cv2.circle(o, P(cx, cy), int(r), (255, 190, 60), -1, cv2.LINE_AA))
    add_glow(f, cx, cy, r * 1.8, (255, 150, 40), 0.8 * a)


# ---------------- backgrounds ----------------
def space_bg():
    a = vgrad(W, H, [(0, (8, 10, 26)), (0.6, (14, 18, 40)), (1, (6, 8, 18))])
    rr = random.Random(5)
    for _ in range(260):
        x, y = rr.randrange(W), rr.randrange(H); b = rr.randint(90, 230)
        cv2.circle(a, (x, y), rr.choice((1, 1, 1, 2)), (b, b, min(255, b + 20)), -1, cv2.LINE_AA)
    return a


def ground_bg():
    a = vgrad(W, H, [(0, (120, 168, 214)), (0.30, (200, 220, 230)), (0.31, (96, 74, 52)), (1, (52, 34, 26))])
    rr = random.Random(2)
    y = 600
    while y < H:  # rock strata
        hh = rr.randint(60, 180); col = rr.choice([(110, 86, 62), (90, 80, 74), (120, 100, 80), (76, 60, 50), (100, 92, 86)])
        cv2.rectangle(a, (0, y), (W, y + hh), col, -1)
        y += hh
    n = noise_tex(W, H, 30, 3)[..., None]
    a[600:] = np.clip(a[600:] * (0.85 + 0.3 * n[600:]), 0, 255).astype(np.uint8)
    cv2.line(a, (0, 598), (W, 598), (60, 120, 60), 10)
    return a


def heat_bg():
    return vgrad(W, H, [(0, (40, 10, 6)), (0.5, (80, 24, 10)), (1, (24, 6, 4))])


def rock_tex():
    rr = random.Random(8)
    a = np.zeros((H * 2, W, 3), np.uint8)
    y = 0
    while y < H * 2:
        hh = rr.randint(40, 160); c = rr.randint(50, 110)
        cv2.rectangle(a, (0, y), (W, y + hh), (c + 20, c, c - 15), -1)
        y += hh
    return a


SPACE, GROUND, HEAT, ROCK = space_bg(), ground_bg(), heat_bg(), rock_tex()
EC = (540, 800)


def derrick(f, x, base, h):
    col = (40, 40, 48)
    cv2.line(f, P(x - 90, base), P(x, base - h), col, 8, cv2.LINE_AA)
    cv2.line(f, P(x + 90, base), P(x, base - h), col, 8, cv2.LINE_AA)
    for k in range(1, 5):
        y = base - h * k / 5; w = 90 * (1 - k / 5)
        cv2.line(f, P(x - w, y), P(x + w, y), col, 5, cv2.LINE_AA)
        y2 = base - h * (k - 1) / 5; w2 = 90 * (1 - (k - 1) / 5)
        cv2.line(f, P(x - w2, y2), P(x + w, y), col, 3, cv2.LINE_AA)


SPEED = [(random.Random(i).uniform(120, 960), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(80, 260)) for i in range(40)]


# ---------------- scenes ----------------
def draw(si, g, l):
    cx, cy = EC
    if si == 0:  # hook: hole straight through the Earth, a person jumps in
        f = SPACE.copy()
        R = 400
        earth_cut(f, cx, 860, R, hole=ease(l / 1.4))
        tj = wt('JUMPED')
        top = 860 - R
        if g < tj:
            person(f, cx + 34, top, 70)
        else:
            k = clamp((g - tj) / 0.6)
            person(f, cx, top + 30 + 320 * k * k, 70, arms_up=True)
            for i in range(4):
                cv2.line(f, P(cx - 30 + 20 * i, top - 10 + 320 * k * k - 40), P(cx - 30 + 20 * i, top - 10 + 320 * k * k - 120), (200, 220, 255), 2, cv2.LINE_AA)
        kicker(f)
        f = zoom(f, 1.0 + 0.05 * l, cx, top + 200)
    elif si == 1:  # deepest hole ever drilled: 12 km = 0.2% of the way
        tn = wt('Not')
        f = GROUND.copy()
        derrick(f, 540, 598, 260)
        u = ease((g - wt('deepest')) / max(0.5, wt('km') - wt('deepest')))
        depth = 12262 * u
        cv2.line(f, (540, 598), (540, int(598 + 1150 * u)), (16, 14, 14), 10, cv2.LINE_AA)
        if u > 0:
            add_glow(f, 540, 598 + 1150 * u, 30, (255, 220, 160), 0.6)
        big(f, f'{int(depth):,} m', 780, clamp((g - wt('deepest') + 0.2) * 4), 112, YEL)
        small(f, 'DEEPEST HOLE EVER DRILLED', W / 2, 890, 42, a=clamp((g - wt('deepest')) * 3))
        if g > tn - 0.3:  # zoom out to the whole planet
            v = ease((g - tn + 0.3) / 0.6)
            e = SPACE.copy()
            earth_cut(e, cx, 800, 380)
            cv2.line(e, P(cx, 800 - 380 - 2), P(cx, 800 - 380 + 3), RED, 10, cv2.LINE_AA)
            label_line(e, cx + 8, 800 - 380, cx + 170, 800 - 470, '12 km', alpha=1.0, size=40)
            cv2.circle(e, P(cx, 800), 8, (255, 255, 255), -1, cv2.LINE_AA)
            small(e, 'CENTER', cx + 90, 800, 34)
            # progress bar: way to the centre
            x0, x1, yb = 140, 940, 1520
            cv2.rectangle(e, (x0, yb - 22), (x1, yb + 22), (60, 64, 80), -1, cv2.LINE_AA)
            fill = max(4, int((x1 - x0) * 0.0019 * clamp((g - wt('1%')) * 3)))
            cv2.rectangle(e, (x0, yb - 22), (x0 + fill, yb + 22), RED, -1, cv2.LINE_AA)
            small(e, 'WAY TO THE CENTER (6,371 km)', W / 2, yb + 62, 36)
            if g > wt('1%') - 0.1:
                big(e, '0.2%', 1660, clamp((g - wt('1%') + 0.1) * 4), 110, RED)
            cv2.addWeighted(e, v, f, 1 - v, 0, f)
        kicker(f)
    elif si == 2:  # the core: ~6,000 C, as hot as the surface of the Sun
        f = HEAT.copy()
        pulse = 0.5 + 0.5 * math.sin(g * 8)
        earth_cut(f, cx, 790, 400, glow=0.5 + 0.5 * pulse * clamp((g - wt('core')) * 2))
        label_line(f, cx - 300, 640, cx - 330, 500, 'MANTLE', size=34, side='right')
        label_line(f, cx + 40, 800, cx + 260, 1040, 'CORE', size=40)
        tr, ts = wt('Roughly'), wt('SUN')
        if g > tr - 0.1:
            u = ease((g - tr) / 0.9)
            big(f, f'~{int(6000 * u):,}°C', 1480, clamp((g - tr + 0.1) * 5), 124, YEL)
        if g > ts - 0.25:
            a = clamp((g - ts + 0.25) * 4)
            sun(f, 880, 470, 90, a)
            small(f, "= SUN'S SURFACE", W / 2, 1600, 48, a=a, col=(255, 200, 120))
        flash(f, 0.4 * clamp(1 - abs(g - ts) * 6), (255, 220, 160))
        f = shake(f, g, 10 * clamp(1 - abs(g - ts - 0.05) * 3))
        kicker(f)
    elif si == 3:  # magic tunnel with the air pumped out
        f = SPACE.copy()
        earth_cut(f, cx, 820, 380, tube=ease(l / 0.5))
        put_text(f, 'Illustration, not to scale', W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)
        tp = wt('air')
        if g > tp - 0.3:  # air molecules leaving the tube
            for i in range(50):
                ph = (g * 0.9 + i * 0.173) % 1.0
                yy = 820 + 360 - ph * 900
                xx = cx + math.sin(i * 2.1 + g * 3) * (16 + 160 * clamp((820 - 380 - yy) / 300))
                a = clamp(1 - ph) * clamp((g - tp + 0.3) * 2)
                alpha_draw(f, a, lambda o: cv2.circle(o, P(xx, yy), 7, (200, 230, 255), -1, cv2.LINE_AA))
            label_line(f, cx + 10, 820 - 400, cx + 190, 820 - 500, 'AIR OUT', alpha=clamp((g - tp) * 3), size=38)
        tm = wt('magic')
        if g > tm - 0.1:
            small(f, 'MAGIC TUNNEL', W / 2, 1450, 60, a=clamp((g - tm + 0.1) * 4), col=CYAN)
        if g > wt('pumped'):
            big(f, 'VACUUM', 1580, clamp((g - wt('pumped')) * 4), 96, YEL)
        kicker(f)
    elif si == 4:  # falling: speed counter to 8 km/s
        ts = wt('second')
        off = (l * (300 + 900 * l)) % H
        f = np.ascontiguousarray(ROCK[int(H - off):int(2 * H - off)]) if off > 0 else ROCK[:H].copy()
        if f.shape[0] != H: f = ROCK[:H].copy()
        hot = clamp(l / 4.0)
        cv2.addWeighted(f, 1 - 0.45 * hot, np.full_like(f, (255, 110, 30)), 0.45 * hot, 0, f)
        cv2.rectangle(f, (200, 0), (880, H), (12, 14, 20), -1)  # tunnel shaft
        cv2.line(f, (200, 0), (200, H), CYAN, 4); cv2.line(f, (880, 0), (880, H), CYAN, 4)
        for x, y0, ln in SPEED:
            yy = (y0 - g * 2400 * (0.3 + hot)) % H
            cv2.line(f, P(x, yy), P(x, yy + ln), (150, 190, 230), 2, cv2.LINE_AA)
        person(f, 540, 1090 + 12 * math.sin(g * 9), 290, arms_up=True)
        v = 8.0 * ease((g - CUTS[4]) / max(0.5, ts + 0.15 - CUTS[4]))
        big(f, f'{v:.1f} km/s', 520, 1.0, 140, YEL if v < 7.95 else RED)
        if g > ts:
            small(f, '~29,000 KM/H (IN THEORY)', W / 2, 640, 44, a=clamp((g - ts) * 4))
            small(f, 'TOP SPEED: THE MIDDLE', W / 2, 1520, 46, a=clamp((g - ts - 0.2) * 4), col=YEL)
        flash(f, 0.5 * clamp(1 - abs(g - ts) * 6))
        f = shake(f, g, 6 + 16 * clamp(1 - abs(g - ts - 0.08) * 3))
        kicker(f)
    elif si == 5:  # gravity pulls back, pop out on the other side in ~40 minutes
        f = SPACE.copy()
        R = 330; ccy = 760
        earth_cut(f, cx, ccy, R, tube=1.0)
        tb, tp, tmn = wt('back'), wt('pop'), wt('minutes')
        k = clamp((g - CUTS[5]) / max(0.5, tp - CUTS[5]))
        y = ccy + (R + 40) * math.sin(k * math.pi / 2)  # slowing down towards the far end
        if g < tp:
            person(f, cx, y + 40, 80, arms_up=True)
        else:
            q = eo((g - tp) / 0.4)
            person(f, cx, ccy + R + 6 + 10 * (1 - q), 80, up=-1)
            small(f, 'OTHER SIDE!', cx + 220, ccy + R + 50, 44, a=clamp((g - tp) * 4), col=YEL)
        if tb - 0.2 < g < tp + 0.25:  # gravity now points back to the centre
            a = clamp((g - tb + 0.2) * 4) * clamp((tp + 0.25 - g) * 4)
            alpha_draw(f, a, lambda o: cv2.arrowedLine(o, P(cx + 120, y + 40), P(cx + 120, max(ccy + 20, y - 110)), RED, 10, cv2.LINE_AA, tipLength=0.3))
            small(f, 'GRAVITY', cx + 250, y - 10, 38, a=a, col=RED)
        flash(f, 0.4 * clamp(1 - abs(g - tp) * 6))
        mins = 40 * ease((g - CUTS[5]) / max(0.5, tmn - CUTS[5]))
        big(f, f'{int(mins):02d}:00', 1500, 1.0, 130, YEL if g >= tmn else (255, 255, 255))
        small(f, 'MINUTES (ROUGHLY 38–42)', W / 2, 1610, 40, a=clamp((g - tmn + 0.2) * 4))
        f = shake(f, g, 10 * clamp(1 - abs(g - tp - 0.05) * 3))
        kicker(f)
    elif si == 6:  # twist: back and forth forever
        f = SPACE.copy()
        R = 330; ccy = 760
        earth_cut(f, cx, ccy, R, tube=1.0)
        for j in range(6):  # trail
            gg = g - j * 0.05
            yj = ccy + (R + 30) * math.cos(gg * 3.2)
            alpha_draw(f, 0.5 * (1 - j / 6), lambda o: cv2.circle(o, P(cx, yj), 16, YEL, -1, cv2.LINE_AA))
        y = ccy + (R + 30) * math.cos(g * 3.2)
        cv2.circle(f, P(cx, y), 20, (255, 255, 255), -1, cv2.LINE_AA)
        small(f, 'MISS THE EDGE...', W / 2, 1440, 50, a=clamp((g - wt('Miss')) * 4))
        tf = wt('forever')
        if g > tf - 0.2:
            u = clamp((g - tf + 0.2) / 0.5)
            infinity(f, W / 2, 1600, 210, YEL, 22, u)
            small(f, 'NO AIR = NO FRICTION', W / 2, 1760, 38, a=clamp((g - tf - 0.2) * 3), col=(200, 220, 255))
        kicker(f)
    elif si == 7:  # in theory any straight tunnel takes ~the same time
        f = SPACE.copy()
        R = 380; ccy = 800
        cv2.circle(f, P(cx, ccy), R, (40, 90, 170), -1, cv2.LINE_AA)
        rr = random.Random(4)
        for _ in range(7):  # simple land blobs
            a0 = rr.uniform(0, 2 * math.pi); d = rr.uniform(0, R * 0.7)
            cv2.ellipse(f, P(cx + math.cos(a0) * d, ccy + math.sin(a0) * d), (rr.randint(40, 110), rr.randint(30, 80)), rr.randint(0, 180), 0, 360, (70, 150, 90), -1, cv2.LINE_AA)
        cv2.circle(f, P(cx, ccy), R, (120, 200, 255), 4, cv2.LINE_AA)
        ta, tsh = wt('any'), wt('short')
        chords = [(-90, 90, 0.0), (-150, 10, 0.35), (-118, -62, 0.7)]  # angles (deg) of endpoints, appear order
        for i, (a1, a2, d) in enumerate(chords):
            u = ease((g - ta - d) / 0.4)
            if u <= 0: continue
            p1 = (cx + R * math.cos(math.radians(a1)), ccy + R * math.sin(math.radians(a1)))
            p2 = (cx + R * math.cos(math.radians(a2)), ccy + R * math.sin(math.radians(a2)))
            pe = (p1[0] + (p2[0] - p1[0]) * u, p1[1] + (p2[1] - p1[1]) * u)
            hi = i == 2 and g > tsh - 0.1
            cv2.line(f, P(*p1), P(*pe), RED if hi else YEL, 12 if hi else 8, cv2.LINE_AA)
            for p in (p1, pe): cv2.circle(f, P(*p), 12, (255, 255, 255), -1, cv2.LINE_AA)
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
            if u > 0.9:
                ox = -70 if i == 1 else (120 if i == 0 else 0)
                oy = 0 if i != 2 else -70
                small(f, '~42 MIN', mx + ox, my + oy, 36, col=RED if hi else YEL)
        if g > ta + 0.3:
            big(f, 'SAME TIME!', 1480, clamp((g - ta - 0.3) * 4), 110, YEL)
        small(f, 'IN THEORY (EVEN-DENSITY EARTH)', W / 2, 1600, 34, a=clamp(l * 3), col=(200, 220, 255))
        kicker(f)
    else:  # ending: would you jump? two pills
        f = SPACE.copy()
        R = 520
        earth_cut(f, cx, 1100 + 120, R, hole=1.0)
        top = 1220 - R
        person(f, cx + 60, top, 150)
        tq = wt('Would'); tj = wt('jump', 1) if False else wt('jump')
        u1 = clamp((g - tq) / 0.3); u2 = clamp((g - tq - 0.25) / 0.3)
        for x, txt, col, u in ((280, 'YES, JUMP!', (40, 150, 90), u1), (800, 'NO WAY', (200, 60, 60), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 210, 1790), (x + 210, 1890), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1840, 54, alpha=u, weight=900, shadow=False)
        kicker(f)
    return f


def frame(si, g):
    l = g - CUTS[si]
    f = draw(si, g, l)
    if si > 0 and l < 0.1: flash(f, 0.25 * (1 - l / 0.1))
    for txt, a, b in CHUNKS:
        if a - 0.02 <= g < b:
            uu = clamp((g - a) / 0.1)
            hot = any(w.strip('.,!?…') in KEY for w in txt.split())
            put_text(f, txt, W / 2, 1250, 92, alpha=clamp(uu * 3), scale=1.14 - 0.14 * eo(uu), weight=850,
                     fill=YEL if hot else (255, 255, 255), stroke=7, stroke_fill=(10, 10, 14))
            break
    post(f, g)
    return f


def scene_at(g):
    for i in range(len(CUTS) - 1):
        if g < CUTS[i + 1]: return i
    return len(CUTS) - 2


if __name__ == '__main__':
    mode = sys.argv[2]
    if mode == 'stills':
        for g in map(float, sys.argv[3:]):
            Image.fromarray(frame(scene_at(g), g)).save(os.path.join(WD, f'still_{g:05.2f}.jpg'), quality=88)
    elif mode == 'scene':
        i = int(sys.argv[3]); os.makedirs(os.path.join(WD, 'scenes'), exist_ok=True)
        render_scene(lambda g, t: frame(i, g), CUTS[i], CUTS[i + 1], os.path.join(WD, 'scenes', f's{i:02d}.mp4'), WD)
    elif mode == 'cuts':
        print([round(c, 2) for c in CUTS])
