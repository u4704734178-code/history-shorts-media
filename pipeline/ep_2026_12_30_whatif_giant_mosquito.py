"""WHAT IF (2026-12-30, 23:00): What if a mosquito was as big as you?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2; two sentences cut, tightened 0.22/0.10/1.10 (tighten_voice.py).
Facts: mosquito ~0.5 cm, ~2 mg; x350 length -> x350^3 ~ 43 million weight, x350^2 ~ 120,000 leg strength
(square-cube law); insects breathe through tracheae (diffusion-limited); Meganeura wingspan ~65-71 cm,
~300 million years ago, O2 ~35% (vs 21%); blood meal up to ~3x body weight -> ~250 L ~ 50 people (rough).
Usage: python3 ep_2026_12_30_whatif_giant_mosquito.py <workdir> stills t... | scene i | cuts
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
WORDS = load_words(os.path.join(WD, 'words.json'))
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
YEL = (255, 214, 64); RED = (255, 64, 52); INK = (26, 24, 26)
KEY = {'YOU', '350', '40', 'MILLION', '100,000', 'CRACK', 'breathe', 'middle', 'twist', '300', 'WAY', 'oxygen', '70', 'CM', 'three', 'blood', 'DOZENS', 'giant', 'thousand', 'WHAT', 'IF'}


def wt(word, n=1):
    k = 0
    for t, a, b in WORDS:
        if t.strip('.,!?…').lower() == word.lower():
            k += 1
            if k == n: return a
    raise KeyError(word)


END = WORDS[-1][2] + 0.6
CUTS = [0.0, wt('Make') - 0.05, wt('But') - 0.05, wt('So') - 0.05, wt('and', 3) - 0.05, wt('But', 2) - 0.05,
        wt('and', 6) - 0.05, wt('One') - 0.05, END]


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


# ---------------- mosquito (original drawing, side view, facing left) ----------------
LEGS = [(-80, -95, -215), (-55, 15, 45), (-30, 150, 290)]  # hip dx, knee dx, foot dx (units)


def mosquito(f, cx, cy, s, t, bend=0.0, fly=False, col=INK, wing_a=0.32, legs=True):
    """cx,cy = thorax centre; s = scale (1.0 ~ 330 px long). bend 0..1 buckles the legs (body drops)."""
    cy = cy + 170 * s * ease(bend)
    th = max(1, int(5 * s))
    gy = cy + 200 * s - 170 * s * ease(bend)  # ground line under the feet
    if legs:
        for i, (hx, kx, fx) in enumerate(LEGS):
            hip = (cx + hx * s, cy + 28 * s)
            if fly:
                knee = (cx + kx * 0.8 * s, cy + 40 * s + 10 * math.sin(t * 9 + i) * s)
                foot = (cx + fx * 0.7 * s, cy + 150 * s)
            else:
                knee = (cx + (kx + (40 if kx > 0 else -40) * bend) * s, cy - 55 * s + 230 * s * ease(bend))
                foot = (cx + (fx + (60 if fx > 0 else -60) * bend) * s, gy)
            cv2.line(f, P(*hip), P(*knee), col, th, cv2.LINE_AA)
            cv2.line(f, P(*knee), P(*foot), col, th, cv2.LINE_AA)
    # abdomen with pale bands
    cv2.ellipse(f, P(cx + 95 * s, cy + 18 * s), (int(115 * s), int(30 * s)), 12, 0, 360, col, -1, cv2.LINE_AA)
    for k in range(5):
        bx = cx + (40 + k * 30) * s
        by = cy + (6 + k * 6.3) * s
        cv2.ellipse(f, P(bx, by), (max(1, int(4 * s)), int(26 * s)), 12, 0, 360, (200, 200, 205), -1, cv2.LINE_AA)
    cv2.ellipse(f, P(cx - 40 * s, cy), (int(58 * s), int(46 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)  # thorax
    cv2.circle(f, P(cx - 112 * s, cy + 6 * s), int(24 * s), col, -1, cv2.LINE_AA)  # head
    cv2.circle(f, P(cx - 120 * s, cy + 2 * s), max(1, int(11 * s)), (150, 40, 40), -1, cv2.LINE_AA)  # eye
    cv2.line(f, P(cx - 130 * s, cy + 18 * s), P(cx - 245 * s, cy + 70 * s), col, max(1, int(4 * s)), cv2.LINE_AA)  # proboscis
    for dy in (-6, 4):
        cv2.line(f, P(cx - 125 * s, cy - 6 * s), P(cx - 190 * s, cy + (dy - 40) * s), col, max(1, int(3 * s)), cv2.LINE_AA)
    # wings (translucent, buzzing)
    ov = f.copy()
    fl = (math.sin(t * 90) * 22) if fly else 0
    cv2.ellipse(ov, P(cx + 70 * s, cy - 55 * s), (int(135 * s), int(26 * s)), -18 + fl, 0, 360, (225, 235, 245), -1, cv2.LINE_AA)
    cv2.addWeighted(ov, wing_a, f, 1 - wing_a, 0, f)


def person(f, cx, gy, h, col=(34, 38, 50)):
    u = h / 8.0
    cv2.circle(f, P(cx, gy - 7.3 * u), int(0.62 * u), col, -1, cv2.LINE_AA)
    cv2.rectangle(f, P(cx - 1.0 * u, gy - 6.5 * u), P(cx + 1.0 * u, gy - 3.6 * u), col, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx - 0.6 * u, gy - 6.3 * u), int(0.45 * u), col, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx + 0.6 * u, gy - 6.3 * u), int(0.45 * u), col, -1, cv2.LINE_AA)
    for sx in (-1, 1):
        cv2.line(f, P(cx + sx * 1.0 * u, gy - 6.2 * u), P(cx + sx * 1.35 * u, gy - 3.4 * u), col, int(0.42 * u), cv2.LINE_AA)
        cv2.line(f, P(cx + sx * 0.5 * u, gy - 3.7 * u), P(cx + sx * 0.6 * u, gy - 0.1 * u), col, int(0.55 * u), cv2.LINE_AA)


def griffinfly(f, cx, cy, s, t, col=(40, 56, 40)):
    cv2.ellipse(f, P(cx, cy), (int(230 * s), int(14 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx - 235 * s, cy), int(22 * s), col, -1, cv2.LINE_AA)
    ov = f.copy()
    fl = math.sin(t * 30) * 10
    for dx, ln, tilt in ((-170, 480, -14), (-70, 450, 16)):
        for sy in (-1, 1):
            cv2.ellipse(ov, P(cx + dx * s, cy + sy * (ln / 2 - 6) * s), (int(40 * s), int(ln / 2 * s)), sy * (tilt + fl), 0, 360, (225, 240, 225), -1, cv2.LINE_AA)
            cv2.ellipse(f, P(cx + dx * s, cy + sy * (ln / 2 - 6) * s), (int(40 * s), int(ln / 2 * s)), sy * (tilt + fl), 0, 360, (30, 44, 30), max(1, int(3 * s)), cv2.LINE_AA)
    cv2.addWeighted(ov, 0.5, f, 0.5, 0, f)


# ---------------- backgrounds ----------------
def dusk_bg():
    a = vgrad(W, H, [(0, (70, 92, 116)), (0.55, (150, 165, 175)), (0.78, (96, 104, 96)), (1, (44, 50, 44))])
    n = noise_tex(W, H, 40, 7)[..., None]
    return np.clip(a * (0.9 + 0.2 * n), 0, 255).astype(np.uint8)


def lab_bg():
    a = vgrad(W, H, [(0, (22, 30, 44)), (1, (12, 16, 26))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (30, 42, 60), 1)
    for y in range(0, H, 90): cv2.line(a, (0, y), (W, y), (30, 42, 60), 1)
    return a


def swamp_bg():
    a = vgrad(W, H, [(0, (120, 160, 120)), (0.5, (60, 100, 70)), (1, (18, 36, 24))])
    rr = random.Random(11)
    L = np.zeros_like(a)
    for k in range(14):  # fern / tree-fern silhouettes
        x = rr.randrange(-50, W + 50); top = rr.randrange(900, 1500)
        cv2.line(L, (x, H), (x + rr.randint(-40, 40), top), (1, 1, 1), 18)
        for j in range(9):
            ang = rr.uniform(-3.0, -0.1); ln = rr.randint(120, 260)
            cv2.line(L, (x, top + j * 10), (int(x + math.cos(ang) * ln), int(top + j * 10 + math.sin(ang) * ln * 0.5)), (1, 1, 1), 8)
    a = np.where(L > 0, (a * 0.35).astype(np.uint8), a)
    return cv2.GaussianBlur(a, (0, 0), 2)


def blood_bg():
    return vgrad(W, H, [(0, (60, 8, 14)), (1, (18, 2, 6))])


DUSK, LAB, SWAMP, BLOOD = dusk_bg(), lab_bg(), swamp_bg(), blood_bg()
GROUND = 1760


def ground(f):
    cv2.line(f, (0, GROUND), (W, GROUND), (30, 34, 30), 6, cv2.LINE_AA)


SWARM = [(random.Random(i).uniform(600, 1040), random.Random(i + 99).uniform(1350, 1720), random.Random(i + 7).random()) for i in range(140)]


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: a mosquito as tall as a person
        f = DUSK.copy(); ground(f)
        person(f, 300, GROUND, 760)
        q = eo(l / 0.7)
        mosquito(f, 660, GROUND - 200 * 1.6 * q - 40, 1.6 * q + 0.01, g, fly=False)
        small(f, 'YOU', 300, GROUND + 60, 40, a=clamp(l * 3))
        kicker(f)
        f = zoom(f, 1.0 + 0.06 * l)
    elif si == 1:  # scale x350 -> weight x40 million
        f = LAB.copy()
        t350, t40 = wt('350'), wt('40')
        q = ease((g - t350 + 0.3) / 1.0)
        s = 0.06 + 1.0 * q
        mosquito(f, 600, 1520 - 120 * q, s, g)
        cv2.line(f, (150, 1820), (930, 1820), (200, 200, 210), 4)
        small(f, '0.5 cm' if q < 0.5 else '~1.75 m', 540, 1870, 40, col=(200, 210, 220))
        if g > t350 - 0.1:
            big(f, '×350', 470, clamp((g - t350 + 0.1) * 5), 150, YEL, sc=1.15 - 0.15 * eo((g - t350) * 3))
            small(f, 'LONGER', W / 2, 580, 44, a=clamp((g - t350) * 5))
        if g > t40 - 0.1:
            u = ease((g - t40) / 0.9)
            v = int(40_000_000 * u)
            big(f, f'×{v:,}', 760, clamp((g - t40 + 0.1) * 5), 104, RED)
            small(f, 'HEAVIER', W / 2, 860, 44, a=clamp((g - t40) * 5))
        f = shake(f, g, 5 * clamp(1 - abs(g - t40 - 0.9) * 4))
    elif si == 2:  # weight vs leg strength bars
        f = LAB.copy()
        tw, ts = wt('legs'), wt('100,000')
        base = 1730
        u1 = ease((g - CUTS[2]) / 1.2)
        hw = int(2200 * u1)
        cv2.rectangle(f, (170, base - hw), (470, base), RED, -1, cv2.LINE_AA)
        small(f, 'WEIGHT', 320, base + 50, 44)
        small(f, '×40,000,000', 320, base + 100, 40, col=RED)
        u2 = ease((g - ts) / 0.6) if g > ts else 0
        hs = max(2, int(2200 * 100_000 / 40_000_000 * u2))
        cv2.rectangle(f, (610, base - hs), (910, base), YEL, -1, cv2.LINE_AA)
        small(f, 'LEG STRENGTH', 760, base + 50, 44)
        small(f, '×100,000', 760, base + 100, 40, col=YEL, a=clamp(u2 * 3) if g > ts else 0.35)
        if g > ts + 0.5:
            cv2.arrowedLine(f, (760, base - 160), (760, base - 30), YEL, 8, cv2.LINE_AA, tipLength=0.3)
            small(f, 'TINY!', 760, base - 210, 54, a=clamp((g - ts - 0.5) * 4), col=YEL)
        kicker(f)
    elif si == 3:  # lands -> CRACK
        f = DUSK.copy(); ground(f)
        tl, tc = wt('lands'), wt('CRACK')
        s = 1.7
        land = ease((g - CUTS[3]) / max(0.3, tl + 0.35 - CUTS[3]))
        b = ease((g - tc) / 0.35) if g > tc else 0
        y = GROUND - 200 * s - 500 * (1 - land)
        mosquito(f, 620, y, s, g, bend=b, fly=land < 0.98)
        if g > tc:
            for kx in (-95, 15, 150):
                crack(f, 620 + kx * s, GROUND - 40, 0.9, g, int(kx) % 7 + 1)
            small(f, 'EACH LEG ~350× OVERLOADED', W / 2, 520, 50, a=clamp((g - tc - 0.3) * 4), col=RED)
        flash(f, 0.55 * clamp(1 - abs(g - tc) * 6))
        f = shake(f, g, 16 * clamp(1 - abs(g - tc - 0.1) * 2.5))
        kicker(f)
    elif si == 4:  # can't breathe: tracheal tubes cutaway
        f = vgrad(W, H, [(0, (16, 22, 36)), (1, (30, 38, 58))])
        tag_not_to_scale(f)
        cx, cy, ax, ay = 540, 760, 400, 210
        cv2.ellipse(f, (cx, cy), (ax, ay), 0, 0, 360, (70, 62, 66), -1, cv2.LINE_AA)
        cv2.ellipse(f, (cx, cy), (ax, ay), 0, 0, 360, (150, 140, 150), 6, cv2.LINE_AA)
        tm = wt('middle')
        if g > tm - 0.2:
            pulse = 0.5 + 0.5 * math.sin(g * 10)
            add_glow(f, cx, cy, 170, (255, 40, 40), 0.6 + 0.4 * pulse)
        rr = random.Random(3)
        spir = []
        for k in range(10):
            a = 2 * math.pi * k / 10 + 0.3
            sx, sy = cx + math.cos(a) * ax, cy + math.sin(a) * ay
            spir.append((sx, sy))
            px, py = sx, sy
            for j in range(4):  # tube branching inwards
                nx = px + (cx - px) * 0.22 + rr.uniform(-18, 18); ny = py + (cy - py) * 0.22 + rr.uniform(-12, 12)
                cv2.line(f, P(px, py), P(nx, ny), (200, 190, 170), max(2, 8 - 2 * j), cv2.LINE_AA)
                cv2.line(f, P(nx, ny), P(nx + rr.uniform(-40, 40), ny + rr.uniform(-30, 30)), (170, 160, 145), 2, cv2.LINE_AA)
                px, py = nx, ny
            cv2.circle(f, P(sx, sy), 12, (230, 230, 240), -1, cv2.LINE_AA)
        ta = wt('Air')
        if g > ta - 0.3:
            for i in range(60):  # oxygen drifting in, fading before the middle
                k = i % 10; ph = (g * 0.35 + i * 0.137) % 1.0
                sx, sy = spir[k]
                d = ph * 0.75
                x, y = sx + (cx - sx) * d, sy + (cy - sy) * d
                al = clamp(1 - ph * 1.6) * clamp((g - ta + 0.3) * 2)
                if al > 0.02:
                    ov = f.copy(); cv2.circle(ov, P(x, y), 9, (120, 200, 255), -1, cv2.LINE_AA)
                    cv2.addWeighted(ov, al, f, 1 - al, 0, f)
            label_line(f, spir[2][0], spir[2][1], spir[2][0] + 120, spir[2][1] + 170, 'AIR HOLES', alpha=clamp((g - ta) * 3), size=36)
        tb = wt('breathe')
        if g > tb - 0.1: small(f, 'NO LUNGS', W / 2, 480, 64, a=clamp((g - tb + 0.1) * 4), col=YEL)
        if g > tm - 0.2: small(f, 'NO OXYGEN HERE', cx, cy, 46, a=clamp((g - tm + 0.2) * 4), col=(255, 255, 255))
        mosquito(f, 600, 1600, 0.9, g, wing_a=0.25)
        f = zoom(f, 1.0 + 0.02 * l)
    elif si == 5:  # twist: 300 million years ago, more oxygen, giant griffinflies
        f = SWAMP.copy()
        t3, tw, td, t70 = wt('300'), wt('WAY'), wt('dragonfly-like'), wt('70')
        if g < td - 0.15:
            if g > t3 - 0.1:
                big(f, '300,000,000', 470, clamp((g - t3 + 0.1) * 4), 118, YEL)
                small(f, 'YEARS AGO', W / 2, 580, 50, a=clamp((g - t3) * 4))
            if g > tw - 0.3:
                u = ease((g - tw + 0.3) / 0.8)
                for x, val, lab, col in ((330, 21, 'NOW', (190, 200, 210)), (750, 35 * u + 21 * (1 - u), 'THEN', YEL)):
                    h = int(val * 22)
                    cv2.rectangle(f, (x - 110, 1650 - h), (x + 110, 1650), col, -1, cv2.LINE_AA)
                    small(f, f'{"~" if lab == "THEN" else ""}{int(round(val))}%', x, 1650 - h - 45, 56, col=col)
                    small(f, lab, x, 1700, 44)
                small(f, 'OXYGEN IN THE AIR', W / 2, 760, 48, a=u)
        else:
            u = ease((g - td + 0.15) / 0.8)
            gx = 540 + 700 * (1 - u) + 30 * math.sin(g * 2)
            griffinfly(f, gx, 720, 1.0, g)
            # today's biggest dragonfly, for scale
            griffinfly(f, 820, 1560, 0.22, g + 1, col=(60, 70, 60))
            small(f, 'TODAY ~16 cm', 820, 1660, 36, a=u)
            if g > t70 - 0.1:
                a = clamp((g - t70 + 0.1) * 4)
                ov = f.copy()
                cv2.line(ov, P(gx - 150, 470), P(gx - 150, 970), YEL, 6, cv2.LINE_AA)
                for yy in (470, 970): cv2.line(ov, P(gx - 180, yy), P(gx - 120, yy), YEL, 6, cv2.LINE_AA)
                cv2.addWeighted(ov, a, f, 1 - a, 0, f)
                big(f, '70 CM', 1560, a, 120, YEL, cx=380)
                small(f, 'WINGSPAN', 380, 1660, 40, a=a)
        kicker(f)
    elif si == 6:  # blood: 3x its weight -> dozens of people
        f = BLOOD.copy()
        t3, tdz = wt('three'), wt('DOZENS')
        u = eo((g - CUTS[6]) / 0.6)
        r = int(150 * u)
        if r > 2:
            cv2.circle(f, (540, 640), r, (200, 20, 30), -1, cv2.LINE_AA)
            pts = np.array([P(540 - r * 0.86, 640 - r * 0.5), P(540, 640 - r * 2.1), P(540 + r * 0.86, 640 - r * 0.5)], np.int32)
            cv2.fillPoly(f, [pts], (200, 20, 30), cv2.LINE_AA)
            add_glow(f, 500, 600, 50 * u, (255, 160, 160), 0.6)
        if g > t3 - 0.1:
            big(f, '×3 ITS WEIGHT', 920, clamp((g - t3 + 0.1) * 4), 92, YEL)
        if g > tdz - 0.1:
            n = int(50 * ease((g - tdz + 0.1) / 0.9))
            for i in range(n):
                cx = 130 + (i % 10) * 92; gy = 1460 + (i // 10) * 86
                person(f, cx, gy, 80, col=(235, 225, 225))
            small(f, '~50 PEOPLE (ROUGH ESTIMATE)', W / 2, 1880, 38, a=clamp((g - tdz) * 3), col=(255, 200, 200))
        kicker(f)
    else:  # ending: one giant vs a thousand tiny
        f = DUSK.copy(); ground(f)
        mosquito(f, 300, GROUND - 330, 1.1, g, fly=True)
        for x, y, p in SWARM:
            xx = x + 30 * math.sin(g * 3 + p * 20); yy = y - 260 + 25 * math.cos(g * 4 + p * 13)
            mosquito(f, xx, yy, 0.09, g + p, fly=True, legs=False, wing_a=0.5)
        tq = wt('One')
        u1 = clamp((g - tq) / 0.3); u2 = clamp((g - wt('thousand')) / 0.3)
        for x, txt, col, u in ((280, '1 GIANT', (200, 60, 60), u1), (800, '1,000 TINY', (40, 120, 200), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 200, 1790), (x + 200, 1890), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1840, 54, alpha=u, weight=900, shadow=False)
        kicker(f)
    return f


def crack(f, x, y, s, t, seed=1):
    rr = random.Random(seed)
    for k in range(7):
        ang = rr.uniform(-3.1, 0.0); ln = rr.uniform(40, 120) * s
        px, py = x, y
        for j in range(4):
            nx = px + math.cos(ang) * ln / 4 + rr.uniform(-10, 10); ny = py + math.sin(ang) * ln / 4 + rr.uniform(-10, 10)
            cv2.line(f, P(px, py), P(nx, ny), (255, 240, 200), 5, cv2.LINE_AA)
            px, py = nx, ny
    add_glow(f, x, y, 60 * s, (255, 120, 40), 1.0)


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
