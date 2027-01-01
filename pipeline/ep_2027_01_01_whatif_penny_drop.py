"""WHAT IF (2027-01-01, 23:00): What if you dropped a penny off the Empire State Building?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2, one take, tightened 0.22/0.10/1.10 -> 36.8 s.
Facts: observation deck ~1,050 ft (86th floor), roof ~1,250 ft; with no air a penny would hit at roughly 200 mph
(Bloomfield: ~208 mph; Today I Found Out: ~190 mph from 1,250 ft); a US cent weighs 2.5 g (US Mint); a penny reaches
terminal velocity after ~50 ft and flutters down at ~25 mph (Louis Bloomfield, Univ. of Virginia, via Live Science /
Scientific American; other estimates 30-50 mph); Bloomfield: it feels like a flick, one bounced off his face; a falling
ballpoint pen that drops point-first "might well come down at 200 mph" (Bloomfield) -> hedged "maybe near".
Usage: python3 ep_2027_01_01_whatif_penny_drop.py <workdir> stills t... | scene i | cuts
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
WORDS = load_words(os.path.join(WD, 'words.json'))
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
YEL = (255, 214, 64); RED = (255, 64, 52); CYAN = (90, 220, 255); MINT = (110, 230, 150)
COP = (196, 116, 60); COP_D = (140, 78, 36); COP_L = (235, 165, 105)
KEY = {'KILL', 'THOUSAND', 'TWO', 'HUNDRED', 'air', 'grams', 'flat', 'gravity', 'FLUTTERS', 'leaf',
       'twenty-five', 'FLICK', 'bullet', 'Twist', 'PEN', 'dart', 'NOTHING', 'YOU', 'Yes', 'no', 'WHAT', 'IF'}


def T(i): return WORDS[i][1]


END = WORDS[-1][2] + 0.6
CUT_W = [11, 15, 20, 33, 49, 63, 73, 80, 94, 100, 113, 117]
CUTS = [0.0] + [T(i) - 0.05 for i in CUT_W] + [END]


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


def P(x, y): return (int(round(x)), int(round(y)))


def alpha_draw(f, a, fn):
    if a <= 0.01: return
    ov = f.copy(); fn(ov); cv2.addWeighted(ov, a, f, 1 - a, 0, f)


def arrow(f, x0, y0, x1, y1, col, th=10, tip=0.25):
    cv2.arrowedLine(f, P(x0, y0), P(x1, y1), col, th, cv2.LINE_AA, tipLength=tip)


def tag(f, txt='Illustration, not to scale', dark=False):
    put_text(f, txt, W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS,
             fill=(40, 40, 50) if dark else (235, 235, 240), shadow=not dark)


# ---------------- objects (original drawings) ----------------
def penny(f, x, y, r, phi=0.0, rot=0.0, a=1.0, glint=0.0):
    """Copper coin; phi = flip angle (0 face-on, 90 edge-on), rot = in-plane angle (deg)."""
    if a <= 0.01: return
    ry = max(4, r * abs(math.cos(math.radians(phi))))
    def d(o):
        cv2.ellipse(o, P(x, y + max(3, r * 0.06)), (int(r), int(ry)), rot, 0, 360, COP_D, -1, cv2.LINE_AA)  # edge
        cv2.ellipse(o, P(x, y), (int(r), int(ry)), rot, 0, 360, COP, -1, cv2.LINE_AA)
        cv2.ellipse(o, P(x, y), (int(r * 0.84), int(ry * 0.84)), rot, 0, 360, COP_D, max(2, int(r * 0.04)), cv2.LINE_AA)
        cv2.ellipse(o, P(x - r * 0.25, y - ry * 0.3), (int(r * 0.35), int(ry * 0.18)), rot - 25, 0, 360, COP_L, -1, cv2.LINE_AA)
    alpha_draw(f, a, d) if a < 0.99 else d(f)
    if ry > r * 0.55 and r > 30:
        put_text(f, '1¢', x, y, int(r * 0.75), alpha=a * clamp((ry / r - 0.55) * 4), weight=900, fill=(120, 64, 28), shadow=False)
    if glint > 0: add_glow(f, x - r * 0.3, y - ry * 0.3, r * 1.2, (255, 230, 170), glint)


def pen(f, x, y, L, ang, a=1.0):
    """Ballpoint pen centred at x,y; ang = direction of the tip in degrees (90 = straight down)."""
    dx, dy = math.cos(math.radians(ang)), math.sin(math.radians(ang)); nx, ny = -dy, dx
    wd = L * 0.055
    back = (x - dx * L / 2, y - dy * L / 2); cone0 = (x + dx * L * 0.33, y + dy * L * 0.33); tip = (x + dx * L / 2, y + dy * L / 2)
    def d(o):
        body = [P(back[0] + nx * wd, back[1] + ny * wd), P(cone0[0] + nx * wd, cone0[1] + ny * wd),
                P(cone0[0] - nx * wd, cone0[1] - ny * wd), P(back[0] - nx * wd, back[1] - ny * wd)]
        cv2.fillPoly(o, [np.int32(body)], (40, 90, 210), cv2.LINE_AA)
        cv2.line(o, P(back[0] + nx * wd * 0.4, back[1] + ny * wd * 0.4), P(cone0[0] + nx * wd * 0.4, cone0[1] + ny * wd * 0.4), (120, 160, 240), max(2, int(wd * 0.3)), cv2.LINE_AA)
        cone = [P(cone0[0] + nx * wd, cone0[1] + ny * wd), P(tip[0] - dx * L * 0.03, tip[1] - dy * L * 0.03), P(cone0[0] - nx * wd, cone0[1] - ny * wd)]
        cv2.fillPoly(o, [np.int32(cone)], (200, 205, 215), cv2.LINE_AA)
        cv2.circle(o, P(*tip), max(2, int(wd * 0.25)), (30, 30, 40), -1, cv2.LINE_AA)
        cap0 = (back[0] + dx * L * 0.02, back[1] + dy * L * 0.02); cap1 = (back[0] + dx * L * 0.3, back[1] + dy * L * 0.3)
        cv2.line(o, P(cap0[0] + nx * wd * 1.25, cap0[1] + ny * wd * 1.25), P(cap1[0] + nx * wd * 1.25, cap1[1] + ny * wd * 1.25), (25, 50, 140), max(3, int(wd * 0.5)), cv2.LINE_AA)  # clip
        cv2.circle(o, P(*back), int(wd), (25, 50, 140), -1, cv2.LINE_AA)
    alpha_draw(f, a, d) if a < 0.99 else d(f)


TIERS = [(1.0, 0.30), (0.78, 0.22), (0.6, 0.25), (0.42, 0.10), (0.3, 0.06), (0.2, 0.05)]


def tower(f, cx, base, s, col=(28, 30, 48), lit=1.0):
    """Stepped Art Deco skyscraper drawn with rectangles; returns (deck_x, deck_y) = right edge of the deck tier."""
    y = base; deck = None; rr = random.Random(3)
    for k, (wf, hf) in enumerate(TIERS):
        hw, hh = wf * 180 * s, hf * 1400 * s
        cv2.rectangle(f, P(cx - hw, y - hh), P(cx + hw, y), col, -1)
        cv2.line(f, P(cx - hw * 0.2, y - hh), P(cx - hw * 0.2, y), tuple(min(255, c + 14) for c in col), max(1, int(3 * s)))
        nx_ = max(2, int(hw * 2 / (22 * s))); ny_ = max(1, int(hh / (30 * s)))
        for i in range(nx_):
            for j in range(ny_):
                if rr.random() < 0.45 * lit:
                    wx = cx - hw + (i + 0.5) * hw * 2 / nx_; wy = y - hh + (j + 0.5) * hh / ny_
                    cv2.rectangle(f, P(wx - 4 * s, wy - 6 * s), P(wx + 4 * s, wy + 6 * s), (255, 214, 120), -1)
        if k == 3: deck = (cx + hw, y - hh)
        y -= hh
    cv2.line(f, P(cx, y), P(cx, y - 170 * s), col, max(2, int(10 * s)), cv2.LINE_AA)
    cv2.circle(f, P(cx, y - 170 * s), max(2, int(6 * s)), (255, 90, 80), -1, cv2.LINE_AA)
    return deck


def person(f, x, ground, h, col=(12, 12, 20), look_up=True):
    cv2.circle(f, P(x + h * 0.03, ground - h * 0.9), int(h * 0.1), col, -1, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - h * 0.12, ground - h * 0.78), P(x + h * 0.12, ground - h * 0.78), P(x + h * 0.1, ground - h * 0.4), P(x - h * 0.1, ground - h * 0.4)])], col, cv2.LINE_AA)
    cv2.line(f, P(x - h * 0.05, ground - h * 0.42), P(x - h * 0.08, ground), col, int(h * 0.08), cv2.LINE_AA)
    cv2.line(f, P(x + h * 0.05, ground - h * 0.42), P(x + h * 0.08, ground), col, int(h * 0.08), cv2.LINE_AA)
    if look_up:
        cv2.line(f, P(x + h * 0.1, ground - h * 0.74), P(x + h * 0.26, ground - h * 0.98), col, int(h * 0.06), cv2.LINE_AA)


def gauge(f, cx, cy, r, v, vmax=200, col=YEL, ghost=None):
    """Speedometer: 135 deg (lower left) .. 405 deg (lower right) through the top."""
    def ang(val): return 135 + 270 * clamp(val / vmax)
    cv2.circle(f, P(cx, cy), int(r * 1.08), (14, 16, 26), -1, cv2.LINE_AA)
    cv2.ellipse(f, P(cx, cy), (int(r), int(r)), 0, 135, 405, (60, 64, 84), int(r * 0.09), cv2.LINE_AA)
    if v > 0.5: cv2.ellipse(f, P(cx, cy), (int(r), int(r)), 0, 135, ang(v), col, int(r * 0.09), cv2.LINE_AA)
    for k in range(0, vmax + 1, 25):
        a = math.radians(ang(k)); c, s = math.cos(a), math.sin(a)
        cv2.line(f, P(cx + c * r * 0.8, cy + s * r * 0.8), P(cx + c * r * 0.9, cy + s * r * 0.9), (230, 230, 240), 4 if k % 50 == 0 else 2, cv2.LINE_AA)
        if k % 50 == 0:
            put_text(f, str(k), cx + c * r * 0.64, cy + s * r * 0.64, int(r * 0.13), weight=800, shadow=False)
    if ghost is not None:
        a = math.radians(ang(ghost)); c, s = math.cos(a), math.sin(a)
        cv2.line(f, P(cx, cy), P(cx + c * r * 0.85, cy + s * r * 0.85), (150, 60, 60), int(r * 0.03), cv2.LINE_AA)
    a = math.radians(ang(v)); c, s = math.cos(a), math.sin(a)
    cv2.line(f, P(cx, cy), P(cx + c * r * 0.86, cy + s * r * 0.86), RED, int(r * 0.045), cv2.LINE_AA)
    cv2.circle(f, P(cx, cy), int(r * 0.09), (230, 230, 240), -1, cv2.LINE_AA)
    put_text(f, 'MPH', cx, cy + r * 0.45, int(r * 0.14), weight=800, fill=(200, 200, 215), shadow=False)


def streaks(f, x, y, n, length, col=(255, 255, 255), g=0.0, spread=40):
    rr = random.Random(int(g * 30))
    for k in range(n):
        xx = x + rr.uniform(-spread, spread); ln = length * rr.uniform(0.5, 1.0); yy = y - rr.uniform(20, 60)
        alpha_draw(f, 0.5, lambda o: cv2.line(o, P(xx, yy), P(xx, yy - ln), col, 3, cv2.LINE_AA))


def starburst(f, x, y, r, col=YEL, n=12):
    pts = []
    for k in range(2 * n):
        rad = r if k % 2 == 0 else r * 0.55; a = k * math.pi / n
        pts.append(P(x + math.cos(a) * rad, y + math.sin(a) * rad))
    cv2.fillPoly(f, [np.int32(pts)], col, cv2.LINE_AA)
    cv2.polylines(f, [np.int32(pts)], True, (20, 16, 0), 5, cv2.LINE_AA)


def crack(f, x, y, a, seed=21, n=6, ln=120):
    rr = random.Random(seed)
    for i in range(n):
        ang = -math.pi + i * math.pi / (n - 1) + rr.uniform(-0.2, 0.2)
        pts = [P(x, y)]
        for s_ in range(4):
            pts.append(P(pts[-1][0] + math.cos(ang) * ln * 0.3 + rr.randint(-14, 14), pts[-1][1] + abs(math.sin(ang)) * 8 + rr.randint(-6, 10)))
        alpha_draw(f, a, lambda o: cv2.polylines(o, [np.int32(pts)], False, (30, 30, 34), 5, cv2.LINE_AA))


def no_sign(f, x, y, r, a):
    def d(o):
        cv2.circle(o, P(x, y), int(r), RED, int(r * 0.13), cv2.LINE_AA)
        c = math.cos(math.radians(45)) * r
        cv2.line(o, P(x - c, y - c), P(x + c, y + c), RED, int(r * 0.13), cv2.LINE_AA)
    alpha_draw(f, a, d)


# ---------------- backgrounds ----------------
def skyline(a, y0, col, seed):
    rr = random.Random(seed); x = -20
    while x < W:
        w = rr.randint(60, 140); h = rr.randint(120, 380)
        cv2.rectangle(a, (x, y0 - h), (x + w, H), col, -1); x += w + rr.randint(0, 12)


def dusk_bg():
    a = vgrad(W, H, [(0, (26, 20, 60)), (0.5, (110, 50, 100)), (0.8, (240, 130, 90)), (1, (255, 180, 110))])
    skyline(a, 1720, (70, 40, 80), 7); skyline(a, 1820, (44, 28, 60), 9)
    return a


def vac_bg():
    a = vgrad(W, H, [(0, (10, 12, 22)), (1, (22, 26, 44))])
    for x in range(0, W, 60): cv2.line(a, (x, 0), (x, H), (30, 36, 58), 1)
    for y in range(0, H, 60): cv2.line(a, (0, y), (W, y), (30, 36, 58), 1)
    return a


def sky_bg():
    return vgrad(W, H, [(0, (40, 110, 200)), (0.7, (130, 190, 240)), (1, (190, 225, 250))])


def street_bg():
    a = vgrad(W, H, [(0, (60, 90, 150)), (0.75, (150, 170, 200)), (1, (150, 170, 200))])
    cv2.rectangle(a, (0, 1700), (W, H), (90, 90, 100), -1)
    cv2.rectangle(a, (0, 1700), (W, 1716), (170, 170, 180), -1)
    return a


def gauge_bg():
    a = vgrad(W, H, [(0, (12, 40, 36)), (1, (20, 80, 64))])
    add_glow(a, W / 2, 800, 600, (80, 255, 180), 0.15)
    return a


def lab_bg():
    a = vgrad(W, H, [(0, (230, 236, 244)), (1, (190, 200, 216))])
    for y in range(0, H, 80): cv2.line(a, (0, y), (W, y), (205, 212, 226), 2)
    return a


def twist_bg():
    a = vgrad(W, H, [(0, (34, 14, 52)), (0.6, (70, 24, 80)), (1, (24, 10, 40))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (60, 30, 80), 1)
    return a


def red_bg():
    a = vgrad(W, H, [(0, (70, 14, 20)), (1, (140, 30, 30))])
    for k in range(-H, W, 120):
        cv2.line(a, (k, H), (k + H, 0), (120, 26, 30), 30)
    return a


DUSK, VAC, SKY, STREET, GAUGE, LAB, TWIST, REDB = dusk_bg(), vac_bg(), sky_bg(), street_bg(), gauge_bg(), lab_bg(), twist_bg(), red_bg()
AIR = [(random.Random(i).uniform(0, W), random.Random(i + 50).uniform(350, 1800), random.Random(i + 9).uniform(0.5, 1.5)) for i in range(90)]


def air_dots(f, g, a=1.0, up=0.0):
    for x, y, s in AIR:
        yy = (y - g * 60 * s * (1 + up) - 350) % 1450 + 350
        xx = x + math.sin(g * 2 + y) * 14
        alpha_draw(f, 0.55 * a, lambda o: cv2.circle(o, P(xx, yy), int(5 * s + 2), (200, 240, 255), -1, cv2.LINE_AA))


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: penny on the deck of a giant tower, dropped
        f = DUSK.copy()
        dk = tower(f, W / 2, 1900, 1.0)
        td = T(3)
        u = clamp((g - td - 0.25) / 2.0)
        px, py = dk[0] + 46, dk[1] - 26 + 900 * u * u
        if u > 0: streaks(f, px, py - 30, 4, 90 * u + 10, g=g, spread=18)
        penny(f, px, py, 30, phi=40 + 300 * u, rot=20, glint=0.6 * (1 - u))
        if u <= 0:  # a hand (simple) holding it
            cv2.ellipse(f, P(px + 40, py + 8), (40, 22), -15, 0, 360, (230, 180, 150), -1, cv2.LINE_AA)
        if g > T(5):
            label_line(f, px + 20, py, 880, dk[1] - 160, '1 PENNY', alpha=clamp((g - T(5)) * 4), size=38)
        if g > T(8):
            small(f, 'EMPIRE STATE BUILDING', W / 2, 1560, 46, a=clamp((g - T(8)) * 3), col=YEL)
        kicker(f)
    elif si == 1:  # could it KILL someone? pedestrians below
        f = STREET.copy()
        cv2.rectangle(f, (0, 0), (300, 1700), (36, 38, 56), -1)
        rr = random.Random(2)
        for j in range(0, 1700, 70):
            for i in range(4):
                if rr.random() < 0.5: cv2.rectangle(f, (30 + i * 66, j + 20), (62 + i * 66, j + 48), (255, 214, 120), -1)
        for k, x in enumerate((480, 640, 820)):
            person(f, x + math.sin(g * 3 + k) * 6, 1700, 210 - k * 10, look_up=(k == 1))
        tk = T(13)
        u = clamp((g - CUTS[1]) / 1.4)
        penny(f, 660, 380 + 700 * u, 24, phi=g * 500, rot=10)
        for yy in range(400, 1440, 40):
            cv2.line(f, P(660, yy), P(660, yy + 18), (255, 255, 255), 3, cv2.LINE_AA)
        if g > tk - 0.1:
            a = clamp((g - tk + 0.1) * 4)
            pts = np.int32([P(W / 2, 760), P(W / 2 - 110, 950), P(W / 2 + 110, 950)])
            alpha_draw(f, a, lambda o: (cv2.fillPoly(o, [pts], YEL, cv2.LINE_AA), cv2.polylines(o, [pts], True, (20, 16, 0), 8, cv2.LINE_AA)))
            put_text(f, '!', W / 2, 885, 110, alpha=a, weight=900, fill=(20, 16, 0), shadow=False)
            big(f, 'DEADLY?', 560, a, 150, RED, sc=1.25 - 0.25 * eo(a))
        flash(f, 0.5 * clamp(1 - abs(g - tk) * 6), RED)
        f = shake(f, g, 14 * clamp(1 - abs(g - tk - 0.05) * 3))
        kicker(f)
    elif si == 2:  # over a THOUSAND feet: ruler + counter
        f = DUSK.copy()
        dk = tower(f, 330, 1800, 0.78)
        top, base = dk[1], 1800
        cv2.line(f, P(640, base), P(640, top), (255, 255, 255), 6, cv2.LINE_AA)
        for k in range(11):
            yy = base - (base - top) * k / 10
            cv2.line(f, P(640, yy), P(680 if k % 5 else 710, yy), (255, 255, 255), 4, cv2.LINE_AA)
        u = ease((g - T(16)) / max(0.3, T(19) - T(16)))
        yy = base - (base - top) * u
        arrow(f, 760, base, 760, yy, YEL, 10, 0.08)
        cv2.line(f, P(dk[0], top), P(700, top), (255, 255, 255), 2, cv2.LINE_AA)
        val = int(round(1000 * u / 10) * 10)
        big(f, f'{val:,} FT' + ('+' if u >= 1 else ''), 560, 1.0, 120, YEL if u >= 1 else (255, 255, 255), cx=W / 2 + 60)
        small(f, '(~300 m)', W / 2 + 60, 680, 40, a=clamp((g - T(19)) * 4))
        kicker(f)
    elif si == 3:  # no air: ~200 mph, in theory
        f = VAC.copy()
        small(f, 'NO AIR (IN THEORY)', W / 2, 420, 50, col=CYAN)
        th = T(29)
        v = 200 * ease((g - T(23)) / max(0.3, th - T(23) + 0.2))
        py = 560 + ((g * 900) % 500)
        streaks(f, 230, py - 40, 6, 160, g=g, spread=20)
        penny(f, 230, py, 40, phi=70, rot=0)
        gauge(f, 680, 800, 260, v)
        if g > th - 0.1:
            a = clamp((g - th + 0.1) * 4)
            big(f, '~200 MPH', 1520, a, 140, YEL, sc=1.25 - 0.25 * eo(a))
            small(f, 'ROUGHLY', W / 2, 1640, 40, a=a)
        flash(f, 0.55 * clamp(1 - abs(g - th) * 6))
        f = shake(f, g, 16 * clamp(1 - abs(g - th - 0.05) * 3))
        kicker(f)
    elif si == 4:  # but we have air / 2.5 g / flat
        f = SKY.copy(); air_dots(f, g)
        small(f, 'AIR', 160, 440, 56, a=clamp(l * 4), col=(255, 255, 255))
        tf = T(48)
        phi = 84 * ease((g - tf + 0.2) / 0.5)
        sc_in = eo((g - T(37)) / 0.35)
        penny(f, W / 2, 760, 230 * sc_in + 1, phi=phi, rot=0, glint=0.3)
        tg = T(44)
        if g > tg - 0.1:
            a = clamp((g - tg + 0.1) * 4)
            big(f, '2.5 g', 1520, a, 150, YEL, sc=1.25 - 0.25 * eo(a))
        if g > tf - 0.1:
            label_line(f, W / 2 + 200, 760, 800, 1000, 'THIN & FLAT', alpha=clamp((g - tf + 0.1) * 4), size=40)
        kicker(f)
    elif si == 5:  # after ~50 ft the air pushes up as hard as gravity pulls down
        f = SKY.copy()
        te = T(62); tu = T(55)
        air_dots(f, g, 1.0, up=1.5 * clamp((g - tu) * 2))
        small(f, 'AFTER ~50 FT', W / 2, 440, 50, a=clamp((g - CUTS[5]) * 4 + 0.3))
        cx, cy = W / 2, 800
        penny(f, cx, cy, 120, phi=78 + 6 * math.sin(g * 4), rot=8 * math.sin(g * 2))
        arrow(f, cx + 140, cy + 20, cx + 140, cy + 20 + 240, RED, 18, 0.2)
        small(f, 'GRAVITY', cx + 330, cy + 170, 42, a=clamp((g - T(60)) * 4 + 0.4), col=RED)
        up = 240 * ease((g - tu) / max(0.3, te - tu))
        if up > 5:
            arrow(f, cx - 140, cy - 20, cx - 140, cy - 20 - up, CYAN, 18, 0.2)
            small(f, 'AIR', cx - 290, cy - 150, 42, col=CYAN)
        if g > te - 0.1:
            a = clamp((g - te + 0.1) * 4)
            big(f, 'BALANCED!', 1520, a, 120, YEL, sc=1.25 - 0.25 * eo(a))
        kicker(f)
    elif si == 6:  # stops speeding up and FLUTTERS like a leaf
        f = SKY.copy()
        cv2.rectangle(f, (0, 0), (230, H), (36, 38, 56), -1)
        off = (g * 500) % 90
        for j in range(-1, 24):
            for i in range(3):
                cv2.rectangle(f, P(26 + i * 66, j * 90 - off + 20), P(60 + i * 66, j * 90 - off + 60), (255, 214, 120), -1)
        sw = math.sin(g * 5.5)
        px, py = 560 + 180 * sw, 780 + 40 * math.sin(g * 11)
        for k in range(1, 7):  # trail
            gg = g - k * 0.07; sx = 560 + 180 * math.sin(gg * 5.5)
            alpha_draw(f, 0.5 - k * 0.07, lambda o: cv2.circle(o, P(sx, 780 + 40 * math.sin(gg * 11) - k * 40), 10, (255, 230, 190), -1, cv2.LINE_AA))
        penny(f, px, py, 90, phi=55 + 30 * math.cos(g * 5.5), rot=-30 * sw)
        tl = T(72)
        if g > tl - 0.2:
            a = clamp((g - tl + 0.2) * 4)
            lx, ly = 820, 520 + 20 * math.sin(g * 4); ang = 20 * math.sin(g * 5)
            def leaf(o):
                cv2.ellipse(o, P(lx, ly), (70, 34), ang, 0, 360, (90, 180, 70), -1, cv2.LINE_AA)
                cv2.line(o, P(lx - 70 * math.cos(math.radians(ang)), ly - 70 * math.sin(math.radians(ang))),
                         P(lx + 80 * math.cos(math.radians(ang)), ly + 80 * math.sin(math.radians(ang))), (50, 110, 40), 4, cv2.LINE_AA)
            alpha_draw(f, a, leaf)
            big(f, 'LIKE A LEAF', 1520, a, 110, YEL, sc=1.2 - 0.2 * eo(a))
        small(f, 'NO MORE SPEEDING UP', W / 2 + 110, 440, 40, a=clamp((g - T(65)) * 4))
        kicker(f)
    elif si == 7:  # only ~25 mph
        f = GAUGE.copy()
        t25 = T(76)
        v = 200 - 175 * ease((g - CUTS[7]) / max(0.3, t25 - CUTS[7] + 0.3))
        gauge(f, W / 2, 800, 300, v, col=MINT, ghost=200)
        small(f, 'NO AIR: ~200', 780, 440, 40, col=(255, 140, 130))
        cv2.line(f, P(640, 440), P(920, 440), (255, 140, 130), 5)
        if g > t25 - 0.1:
            a = clamp((g - t25 + 0.1) * 4)
            big(f, '~25 MPH', 1520, a, 150, YEL, sc=1.25 - 0.25 * eo(a))
            small(f, 'ABOUT (ESTIMATES VARY)', W / 2, 1640, 38, a=a)
        kicker(f)
    elif si == 8:  # physicist: feels like a FLICK, not a bullet
        f = LAB.copy()
        hx, hy = 400, 860
        cv2.rectangle(f, P(hx - 190, hy + 150), P(hx + 190, 1180), (250, 250, 252), -1)   # lab coat
        cv2.line(f, P(hx, hy + 150), P(hx, 1180), (200, 200, 210), 4)
        cv2.rectangle(f, P(hx - 50, hy + 110), P(hx + 50, hy + 170), (220, 170, 140), -1)  # neck
        cv2.circle(f, P(hx, hy), 160, (230, 180, 150), -1, cv2.LINE_AA)
        cv2.ellipse(f, P(hx - 20, hy - 60), (165, 120), 0, 180, 360, (70, 50, 40), -1, cv2.LINE_AA)  # hair
        cv2.circle(f, P(hx + 90, hy + 10), 38, (30, 30, 40), 6, cv2.LINE_AA)  # glasses
        cv2.line(f, P(hx + 52, hy + 6), P(hx - 40, hy - 4), (30, 30, 40), 5, cv2.LINE_AA)
        cv2.circle(f, P(hx + 96, hy + 12), 8, (30, 30, 40), -1, cv2.LINE_AA)
        cv2.ellipse(f, P(hx + 100, hy + 80), (30, 10), 0, 0, 180, (120, 60, 50), 5, cv2.LINE_AA)
        put_text(f, 'PHYSICIST TEST', 760, 450, 46, weight=900, fill=(30, 60, 140), shadow=False)
        tk = T(90)
        hitx, hity = hx + 130, hy - 80
        if g < tk:
            u = clamp((g - CUTS[8]) / max(0.2, tk - CUTS[8]))
            penny(f, hitx + 40, 380 + (hity - 380) * u, 40, phi=g * 600, rot=0)
        else:
            u = g - tk
            penny(f, hitx + 40 + 420 * u, hity - 500 * u + 900 * u * u, 40, phi=g * 700, rot=0)
        if g > tk - 0.05:
            a = clamp((g - tk + 0.05) * 5) * clamp(1.6 - (g - tk))
            if a > 0:
                starburst(f, hitx + 120, hity - 60, 130 * (0.8 + 0.2 * eo(a)))
                put_text(f, 'FLICK!', hitx + 120, hity - 60, 54, alpha=a, weight=900, fill=(20, 16, 0), shadow=False)
        tb = T(91)
        if g > tb - 0.1:
            a = clamp((g - tb + 0.1) * 4)
            bx, by = 560, 1560
            def bullet(o):
                cv2.rectangle(o, P(bx - 110, by - 34), P(bx + 40, by + 34), (200, 150, 60), -1)
                cv2.ellipse(o, P(bx + 40, by), (80, 34), 0, -90, 90, (170, 120, 60), -1, cv2.LINE_AA)
            alpha_draw(f, a, bullet)
            cv2.line(f, P(bx - 150, by - 90), P(bx + 150, by + 90), RED, 16, cv2.LINE_AA)
            cv2.line(f, P(bx - 150, by + 90), P(bx + 150, by - 90), RED, 16, cv2.LINE_AA)
            small(f, 'NOT A BULLET', W / 2, 1700, 52, a=a, col=RED)
        flash(f, 0.35 * clamp(1 - abs(g - tk) * 6))
        f = shake(f, g, 10 * clamp(1 - abs(g - tk - 0.05) * 3))
        kicker(f)
    elif si == 9:  # twist: a falling PEN is different
        f = TWIST.copy()
        tt = T(94)
        a = clamp((g - tt + 0.1) * 4)
        big(f, 'TWIST', 520, a, 170, YEL, sc=1.3 - 0.3 * eo(a))
        tp = T(97)
        sc = eo((g - tp + 0.15) / 0.3)
        if sc > 0:
            pen(f, W / 2, 860, 560 * (0.6 + 0.4 * sc), 25 + 5 * math.sin(g * 3), a=clamp(sc * 2))
            penny(f, 230, 1520, 60, phi=30, rot=0, a=0.9)
            small(f, 'vs', W / 2, 1520, 60, a=clamp((g - T(99)) * 4))
            pen(f, 850, 1520, 240, 0, a=clamp((g - T(99)) * 4))
        flash(f, 0.4 * clamp(1 - abs(g - tt) * 6))
        kicker(f)
    elif si == 10:  # it can dive like a dart, maybe near 200 mph; hits the sidewalk
        f = STREET.copy()
        cv2.rectangle(f, (0, 0), (260, 1700), (36, 38, 56), -1)
        off = (g * 1400) % 90
        for j in range(-1, 22):
            for i in range(3):
                cv2.rectangle(f, P(28 + i * 72, j * 90 - off + 20), P(64 + i * 72, j * 90 - off + 60), (255, 214, 120), -1)
        thit = T(112)
        u = clamp((g - CUTS[10] - 0.2) / max(0.3, thit - CUTS[10] - 0.2))
        tipy = 500 + (1700 - 500) * u ** 1.6
        if g < thit:
            streaks(f, 620, tipy - 260, 7, 320, g=g, spread=30)
            pen(f, 620, tipy - 150, 300, 90)
        else:
            pen(f, 620, 1700 - 120, 300, 88)
            crack(f, 620, 1705, clamp((g - thit) * 6), n=7, ln=160)
        td = T(105)
        if g > td - 0.1:
            a = clamp((g - td + 0.1) * 4); dx_, dy_ = 860, 560
            def dart(o):
                cv2.line(o, P(dx_, dy_ - 120), P(dx_, dy_ + 80), (230, 230, 240), 10, cv2.LINE_AA)
                cv2.fillPoly(o, [np.int32([P(dx_ - 16, dy_ + 80), P(dx_ + 16, dy_ + 80), P(dx_, dy_ + 130)])], (200, 205, 215), cv2.LINE_AA)
                cv2.fillPoly(o, [np.int32([P(dx_, dy_ - 80), P(dx_ - 40, dy_ - 140), P(dx_, dy_ - 120)])], RED, cv2.LINE_AA)
                cv2.fillPoly(o, [np.int32([P(dx_, dy_ - 80), P(dx_ + 40, dy_ - 140), P(dx_, dy_ - 120)])], RED, cv2.LINE_AA)
            alpha_draw(f, a, dart)
            small(f, 'LIKE A DART', dx_, dy_ + 190, 40, a=a)
        t2 = T(108)
        if g > t2 - 0.1:
            a = clamp((g - t2 + 0.1) * 4)
            big(f, '~200 MPH?', 1500, a, 130, YEL, sc=1.2 - 0.2 * eo(a))
            small(f, 'ROUGH ESTIMATE', W / 2, 1610, 38, a=a)
        flash(f, 0.6 * clamp(1 - abs(g - thit) * 6))
        f = shake(f, g, 20 * clamp(1 - abs(g - thit - 0.05) * 3))
        kicker(f)
    elif si == 11:  # please drop NOTHING
        f = REDB.copy()
        penny(f, 360, 800, 130, phi=20, rot=0)
        pen(f, 740, 800, 380, 60)
        tn = T(116)
        a = clamp((g - T(115) + 0.1) * 4)
        no_sign(f, W / 2, 800, 380 * (1.15 - 0.15 * eo(a)), a)
        if g > tn - 0.1:
            a2 = clamp((g - tn + 0.1) * 4)
            big(f, 'DROP NOTHING!', 1520, a2, 110, YEL, sc=1.25 - 0.25 * eo(a2))
        flash(f, 0.4 * clamp(1 - abs(g - tn) * 6))
        f = shake(f, g, 14 * clamp(1 - abs(g - tn - 0.05) * 3))
        kicker(f)
    else:  # ending: would YOU stand under the penny? YES / NO pills
        f = DUSK.copy()
        dk = tower(f, 380, 1900, 0.9)
        person(f, 800, 1900, 230)
        py = 500 + ((g - CUTS[12]) * 160) % 700
        penny(f, 780, py, 26, phi=g * 400, rot=0)
        u1 = clamp((g - T(123)) / 0.3); u2 = clamp((g - T(125)) / 0.3)
        for x, txt, col, u in ((280, 'YES', (40, 150, 80), u1), (800, 'NO', (190, 50, 50), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 200, 1520), (x + 200, 1620), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1570, 60, alpha=u, weight=900, shadow=False)
        kicker(f)
    return f


def frame(si, g):
    l = g - CUTS[si]
    f = draw(si, g, l)
    if si > 0 and l < 0.1: flash(f, 0.25 * (1 - l / 0.1))
    for txt, a, b in CHUNKS:
        if a - 0.02 <= g < b:
            uu = clamp((g - a) / 0.1)
            hot = any(w.strip('.,!?…:') in KEY for w in txt.split())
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
