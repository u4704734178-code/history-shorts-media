"""WHAT IF (2027-01-02, 13:00): What if all the ice on Earth melted?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2, one take; two weak sentences cut from the audio ("That ice alone could lift
the seas about fifty-eight meters", "Don't panic"), tightened 0.22/0.10/1.10 -> 36.6 s.
Facts: all glaciers and ice caps melting -> sea level up about 70 m / ~230 ft (USGS FAQ); National Geographic: 216 ft,
"more than 5,000 years to melt it all" (some scientists), Florida and the Gulf Coast vanish, "London? A memory.",
"Venice? Reclaimed by the Adriatic" (NatGeo 2013, also SciAm blog); Antarctic ice sheet nearly 4.9 km thick at its
thickest, ~58 m sea-level equivalent; Greenland ~7.4 m (NSIDC quick facts); melting floating sea ice adds only a little
(about 3% of the effect of grounded ice; NASA Sea Level Change, 2022) -> "barely counts".
Usage: python3 ep_2027_01_02_whatif_all_ice_melts.py <workdir> stills t... | scene i | cuts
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
SEA = (30, 110, 190); SEA_D = (14, 60, 120); SEA_L = (90, 170, 230)
ICE = (236, 248, 255); ICE_S = (170, 210, 235); ROCK = (96, 70, 52); ROCK_D = (60, 44, 34)
KEY = {'ALL', 'YOUR', 'survive', '70', 'meters', '200', '20-story', 'Antarctica', '5', 'km', 'Florida', 'Gone',
       'London', 'Venice', 'Swallowed', '5,000', 'years', 'twist', 'barely', 'drink', 'land', 'mountains', 'boat',
       'WHAT', 'IF', 'What', 'If'}


def T(i): return WORDS[i][1]


END = WORDS[-1][2] + 0.6
CUT_W = [12, 19, 27, 40, 49, 61, 65, 75, 83, 90]
CUTS = [0.0] + [T(i) - 0.05 for i in CUT_W] + [END]


def kicker(f, a=1.0):
    put_text(f, 'WHAT IF?', W / 2, 300, 58, alpha=a, weight=900, fill=YEL, stroke=4, stroke_fill=(20, 16, 0))


def big(f, txt, cy, a=1.0, size=150, col=(255, 255, 255), sc=1.0, cx=None):
    put_text(f, txt, W / 2 if cx is None else cx, cy, size, alpha=a, scale=sc, weight=900, fill=col, stroke=6, stroke_fill=(10, 10, 14))


def small(f, txt, cx, cy, size=40, a=1.0, col=(255, 255, 255)):
    put_text(f, txt, cx, cy, size, alpha=a, weight=800, fill=col, stroke=4, stroke_fill=(10, 10, 14))


def pop(f, txt, t0, g, cy, size=150, col=YEL, cx=None):
    if g > t0 - 0.1:
        a = clamp((g - t0 + 0.1) * 4)
        big(f, txt, cy, a, size, col, sc=1.25 - 0.25 * eo(a), cx=cx)


def flash(f, a, col=(255, 255, 255)):
    if a > 0: cv2.addWeighted(f, 1 - a, np.full_like(f, col), a, 0, f)


def hit(t0, g, k=6): return clamp(1 - abs(g - t0) * k)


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


def tag(f, txt='Illustration, not to scale'):
    put_text(f, txt, W / 2, 1860, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)


# ---------------- drawing helpers (original shapes) ----------------
def water(f, level, g, x0=0, x1=W, y1=H, col=SEA, amp=8, a=0.92, top=SEA_L):
    """Water body with a moving wave line at y=level between x0..x1."""
    xs = np.arange(x0, x1 + 8, 8)
    ys = level + amp * np.sin(xs / 55.0 + g * 3.2) + amp * 0.5 * np.sin(xs / 23.0 - g * 4.1)
    pts = np.int32([[x, y] for x, y in zip(xs, ys)] + [[x1, y1], [x0, y1]])
    def d(o):
        cv2.fillPoly(o, [pts], col, cv2.LINE_AA)
        cv2.polylines(o, [np.int32(list(zip(xs, ys)))], False, top, 6, cv2.LINE_AA)
    alpha_draw(f, a, d)


LAND = [(-40, 30, 0.55), (10, 50, 0.42), (70, 20, 0.5), (130, -10, 0.4), (200, 40, 0.5), (250, -25, 0.35),
        (300, 10, 0.45), (20, -20, 0.3), (160, 60, 0.3)]


def globe(f, cx, cy, r, g, cap=1.0, drip=0.0):
    """Orthographic toy globe: ocean disk, generic land blobs, white polar caps (cap = 0..1 size)."""
    lay = np.zeros_like(f)
    cv2.circle(lay, P(cx, cy), int(r), SEA, -1, cv2.LINE_AA)
    rot = g * 22
    for lon, lat, s in LAND:
        lo = math.radians(lon + rot); la = math.radians(lat)
        z = math.cos(la) * math.cos(lo)
        if z < -0.1: continue
        x = cx + r * math.cos(la) * math.sin(lo); y = cy - r * math.sin(la)
        rx = r * s * 0.5 * max(0.15, math.cos(lo)); ry = r * s * 0.32
        cv2.ellipse(lay, P(x, y), (int(rx), int(ry)), 15, 0, 360, (70, 150, 80), -1, cv2.LINE_AA)
        cv2.ellipse(lay, P(x + rx * 0.3, y + ry * 0.4), (int(rx * 0.6), int(ry * 0.6)), -20, 0, 360, (90, 165, 90), -1, cv2.LINE_AA)
    if cap > 0.02:
        cv2.ellipse(lay, P(cx, cy - r * 1.02), (int(r * 0.75 * cap), int(r * 0.42 * cap)), 0, 0, 360, ICE, -1, cv2.LINE_AA)
        cv2.ellipse(lay, P(cx, cy + r * 1.0), (int(r * 0.95 * cap), int(r * 0.5 * cap)), 0, 0, 360, ICE, -1, cv2.LINE_AA)
    mask = np.zeros(f.shape[:2], np.uint8); cv2.circle(mask, P(cx, cy), int(r), 255, -1, cv2.LINE_AA)
    m = (mask.astype(np.float32) / 255)[..., None]
    f[:] = (f * (1 - m) + lay * m).astype(np.uint8)
    add_glow(f, cx - r * 0.35, cy - r * 0.35, r * 0.9, (200, 230, 255), 0.25)
    cv2.circle(f, P(cx, cy), int(r), (150, 210, 255), 4, cv2.LINE_AA)
    if drip > 0:
        for k in range(5):
            ph = (g * 1.3 + k * 0.21) % 1.0
            x = cx - r * 0.5 + k * r * 0.25; y = cy + r * (0.55 + 0.45 * math.sqrt(1 - ((x - cx) / r) ** 2)) + ph * 260
            alpha_draw(f, drip * (1 - ph), lambda o: (cv2.circle(o, P(x, y), 14, SEA_L, -1, cv2.LINE_AA),
                                                   cv2.fillPoly(o, [np.int32([P(x - 13, y - 4), P(x + 13, y - 4), P(x, y - 34)])], SEA_L, cv2.LINE_AA)))


def house(f, x, base, s, col=(230, 120, 90)):
    cv2.rectangle(f, P(x - 60 * s, base - 80 * s), P(x + 60 * s, base), (245, 235, 215), -1)
    cv2.fillPoly(f, [np.int32([P(x - 75 * s, base - 78 * s), P(x + 75 * s, base - 78 * s), P(x, base - 140 * s)])], col, cv2.LINE_AA)
    cv2.rectangle(f, P(x - 15 * s, base - 45 * s), P(x + 15 * s, base), (120, 80, 60), -1)


def building(f, x, base, w, floors, fh, col=(70, 76, 100)):
    top = base - floors * fh
    cv2.rectangle(f, P(x - w / 2, top), P(x + w / 2, base), col, -1)
    cv2.rectangle(f, P(x - w / 2, top), P(x + w / 2, base), (30, 32, 44), 4)
    for j in range(floors):
        y = base - (j + 0.5) * fh
        for i in range(5):
            wx = x - w / 2 + (i + 0.5) * w / 5
            cv2.rectangle(f, P(wx - w * 0.05, y - fh * 0.25), P(wx + w * 0.05, y + fh * 0.25), (255, 220, 130), -1)
    return top


def person(f, x, ground, h, col=(12, 12, 20)):
    cv2.circle(f, P(x, ground - h * 0.9), int(h * 0.1), col, -1, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - h * 0.12, ground - h * 0.78), P(x + h * 0.12, ground - h * 0.78), P(x + h * 0.1, ground - h * 0.4), P(x - h * 0.1, ground - h * 0.4)])], col, cv2.LINE_AA)
    cv2.line(f, P(x - h * 0.05, ground - h * 0.42), P(x - h * 0.08, ground), col, max(2, int(h * 0.08)), cv2.LINE_AA)
    cv2.line(f, P(x + h * 0.05, ground - h * 0.42), P(x + h * 0.08, ground), col, max(2, int(h * 0.08)), cv2.LINE_AA)


def palm(f, x, base, s):
    cv2.line(f, P(x, base), P(x + 20 * s, base - 170 * s), (120, 80, 50), int(14 * s), cv2.LINE_AA)
    tx, ty = x + 20 * s, base - 170 * s
    for k in range(6):
        a = math.radians(-160 + k * 30)
        cv2.ellipse(f, P(tx + math.cos(a) * 45 * s, ty + math.sin(a) * 18 * s + 10 * s), (int(55 * s), int(12 * s)), math.degrees(a), 0, 360, (60, 160, 80), -1, cv2.LINE_AA)


def clock_tower(f, x, base, s):
    cv2.rectangle(f, P(x - 28 * s, base - 230 * s), P(x + 28 * s, base), (200, 170, 110), -1)
    cv2.rectangle(f, P(x - 34 * s, base - 250 * s), P(x + 34 * s, base - 190 * s), (190, 160, 100), -1)
    cv2.circle(f, P(x, base - 220 * s), int(24 * s), (250, 245, 230), -1, cv2.LINE_AA)
    cv2.line(f, P(x, base - 220 * s), P(x, base - 236 * s), (40, 40, 40), 3, cv2.LINE_AA)
    cv2.line(f, P(x, base - 220 * s), P(x + 12 * s, base - 220 * s), (40, 40, 40), 3, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - 34 * s, base - 250 * s), P(x + 34 * s, base - 250 * s), P(x, base - 320 * s)])], (90, 100, 110), cv2.LINE_AA)


def bell_tower(f, x, base, s):
    cv2.rectangle(f, P(x - 22 * s, base - 230 * s), P(x + 22 * s, base), (200, 90, 70), -1)
    cv2.rectangle(f, P(x - 26 * s, base - 262 * s), P(x + 26 * s, base - 230 * s), (235, 225, 205), -1)
    cv2.fillPoly(f, [np.int32([P(x - 26 * s, base - 262 * s), P(x + 26 * s, base - 262 * s), P(x, base - 320 * s)])], (80, 140, 120), cv2.LINE_AA)
    cv2.ellipse(f, P(x + 75 * s, base - 8 * s), (int(60 * s), int(12 * s)), 0, 0, 180, (30, 30, 40), -1, cv2.LINE_AA)  # boat


def stamp(f, x, y, txt, a, sc=1.0):
    if a <= 0.01: return
    w_, h_ = 150 * sc, 58 * sc
    box = cv2.boxPoints(((x, y), (w_ * 2, h_ * 2), -12)).astype(np.int32)
    alpha_draw(f, a, lambda o: cv2.polylines(o, [box], True, RED, int(8 * sc), cv2.LINE_AA))
    put_text(f, txt, x, y, int(74 * sc), alpha=a, weight=900, fill=RED, stroke=3, stroke_fill=(60, 0, 0))


def ice_cube(f, x, y, s, melt=0.0, a=1.0):
    s = s * (1 - 0.75 * melt)
    if s < 3: return
    def d(o):
        cv2.rectangle(o, P(x - s, y - s), P(x + s, y + s), ICE, -1, cv2.LINE_AA)
        cv2.rectangle(o, P(x - s, y - s), P(x + s, y + s), ICE_S, max(2, int(s * 0.08)), cv2.LINE_AA)
        cv2.line(o, P(x - s * 0.6, y - s * 0.5), P(x - s * 0.1, y - s * 0.5), (255, 255, 255), max(2, int(s * 0.1)), cv2.LINE_AA)
    alpha_draw(f, a, d) if a < 0.99 else d(f)


def dashed(f, x0, x1, y, col, th=4, dash=26):
    for x in range(int(x0), int(x1), dash * 2):
        cv2.line(f, P(x, y), P(min(x1, x + dash), y), col, th, cv2.LINE_AA)


# ---------------- backgrounds ----------------
def space_bg():
    a = vgrad(W, H, [(0, (6, 8, 22)), (1, (18, 20, 48))])
    rr = random.Random(4)
    for _ in range(220):
        cv2.circle(a, (rr.randint(0, W), rr.randint(0, H)), rr.choice((1, 1, 2)), (220, 225, 255), -1)
    return a


def coast_bg():
    a = vgrad(W, H, [(0, (120, 180, 240)), (0.6, (190, 220, 250)), (1, (200, 225, 250))])
    cv2.fillPoly(a, [np.int32([[560, 1900], [1080, 1050], [1080, 1920], [560, 1920]])], (120, 150, 80), cv2.LINE_AA)
    cv2.fillPoly(a, [np.int32([[0, 1700], [700, 1700], [700, 1920], [0, 1920]])], (150, 130, 90), cv2.LINE_AA)
    return a


def city_bg():
    a = vgrad(W, H, [(0, (40, 60, 110)), (0.7, (230, 150, 110)), (1, (250, 190, 140))])
    rr = random.Random(8); x = -20
    while x < W:
        w = rr.randint(60, 120); h = rr.randint(100, 260)
        cv2.rectangle(a, (x, 1780 - h), (x + w, H), (90, 70, 100), -1); x += w + rr.randint(4, 14)
    return a


def polar_bg():
    a = vgrad(W, H, [(0, (10, 24, 50)), (0.55, (30, 70, 110)), (1, (10, 30, 60))])
    add_glow(a, 300, 500, 500, (80, 255, 170), 0.18); add_glow(a, 800, 420, 420, (120, 160, 255), 0.15)
    return a


def map_bg():
    a = vgrad(W, H, [(0, (230, 220, 196)), (1, (200, 188, 160))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (210, 198, 172), 2)
    for y in range(0, H, 90): cv2.line(a, (0, y), (W, y), (210, 198, 172), 2)
    return a


def time_bg():
    a = vgrad(W, H, [(0, (14, 40, 44)), (1, (20, 84, 80))])
    add_glow(a, W / 2, 780, 600, (80, 255, 200), 0.14)
    return a


def twist_bg():
    a = vgrad(W, H, [(0, (34, 14, 52)), (0.6, (70, 24, 80)), (1, (24, 10, 40))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (60, 30, 80), 1)
    return a


def lab_bg():
    a = vgrad(W, H, [(0, (236, 240, 246)), (1, (196, 206, 222))])
    for y in range(0, H, 80): cv2.line(a, (0, y), (W, y), (210, 216, 228), 2)
    return a


def red_bg():
    a = vgrad(W, H, [(0, (70, 14, 20)), (1, (140, 30, 30))])
    for k in range(-H, W, 120): cv2.line(a, (k, H), (k + H, 0), (120, 26, 30), 30)
    return a


def end_bg():
    a = vgrad(W, H, [(0, (40, 90, 170)), (0.7, (140, 190, 240)), (1, (170, 210, 245))])
    cv2.fillPoly(a, [np.int32([[20, 1350], [300, 560], [580, 1350]])], (110, 110, 130), cv2.LINE_AA)
    cv2.fillPoly(a, [np.int32([[220, 840], [300, 560], [380, 840], [340, 800], [300, 850], [260, 800]])], (250, 252, 255), cv2.LINE_AA)
    cv2.fillPoly(a, [np.int32([[-60, 1350], [120, 900], [320, 1350]])], (90, 90, 110), cv2.LINE_AA)
    return a


SPACE, COAST, CITY, POLAR, MAP, TIME, TWIST, LAB, REDB, ENDB = (space_bg(), coast_bg(), city_bg(), polar_bg(), map_bg(),
                                                              time_bg(), twist_bg(), lab_bg(), red_bg(), end_bg())


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: Earth with white poles, melting; "would YOUR city survive?"
        f = SPACE.copy()
        melt = clamp((g - T(7)) / 2.5)
        globe(f, W / 2, 800, 330, g, cap=1.0 - 0.8 * melt, drip=clamp((g - T(6)) * 2))
        if g > T(2) - 0.1:
            label_line(f, W / 2 + 120, 800 - 310, 640, 430, 'ALL THE ICE', alpha=clamp((g - T(2) + 0.1) * 4), size=38)
        if g > T(9) - 0.1:
            a = clamp((g - T(9) + 0.1) * 4)
            x, y = 380, 700
            alpha_draw(f, a, lambda o: (cv2.circle(o, P(x, y - 70), 48, RED, -1, cv2.LINE_AA),
                                        cv2.fillPoly(o, [np.int32([P(x - 40, y - 48), P(x + 40, y - 48), P(x, y)])], RED, cv2.LINE_AA),
                                        cv2.circle(o, P(x, y - 70), 18, (255, 255, 255), -1, cv2.LINE_AA)))
            small(f, 'YOUR CITY?', x, y - 160, 46, a=a, col=YEL)
        kicker(f)
    elif si == 1:  # the oceans rise ~70 m: coast cutaway + counter
        f = COAST.copy()
        house(f, 860, 1290, 1.1)
        cv2.line(f, P(110, 1700), P(110, 700), (255, 255, 255), 5, cv2.LINE_AA)
        for k in range(8):
            yy = 1700 - k * 1000 / 7
            cv2.line(f, P(110, yy), P(150 if k % 2 else 170, yy), (255, 255, 255), 4, cv2.LINE_AA)
        u = ease((g - T(14)) / max(0.3, T(17) - T(14) + 0.3))
        lvl = 1700 - 520 * u
        water(f, lvl, g)
        val = int(round(70 * u))
        big(f, f'+{val} M', 560, 1.0, 150, YEL if u >= 0.99 else (255, 255, 255))
        small(f, 'SEA LEVEL', W / 2, 680, 44, a=clamp(l * 4))
        if u >= 0.99: small(f, 'ABOUT', W / 2, 440, 40)
        flash(f, 0.5 * hit(T(17), g)); f = shake(f, g, 16 * hit(T(17) + 0.05, g, 3))
        tag(f); kicker(f)
    elif si == 2:  # over 200 feet, roughly a 20-story building
        f = CITY.copy()
        top = building(f, 330, 1700, 230, 20, 52)
        person(f, 560, 1700, 60)
        u = ease((g - CUTS[2]) / 1.6)
        lvl = 1700 - (1700 - top) * u
        water(f, lvl, g, a=0.8)
        cv2.line(f, P(480, top), P(700, top), (255, 255, 255), 3, cv2.LINE_AA)
        pop(f, '200+ FT', T(21), g, 560, 150)
        if g > T(23) - 0.1:
            a = clamp((g - T(23) + 0.1) * 4)
            small(f, '~20 STORIES', 760, top + 60, 48, a=a, col=YEL)
            small(f, 'ROUGHLY', 760, top + 120, 36, a=a)
        flash(f, 0.4 * hit(T(21), g)); f = shake(f, g, 12 * hit(T(21) + 0.05, g, 3))
        tag(f); kicker(f)
    elif si == 3:  # Antarctica: ice up to almost 5 km thick (cutaway)
        f = POLAR.copy()
        cv2.fillPoly(f, [np.int32([[0, 1500], [200, 1380], [520, 1420], [800, 1360], [1080, 1480], [1080, 1920], [0, 1920]])], ROCK, cv2.LINE_AA)
        water(f, 1430, g, 0, 130, 1920, SEA_D, 5, 1.0); water(f, 1430, g, 960, W, 1920, SEA_D, 5, 1.0)
        grow = eo((g - CUTS[3]) / 0.8)
        top = 1400 - 400 * grow
        xs = np.linspace(110, 980, 60)
        ys = [1420 - (1400 - top) * max(0, 1 - ((x - 545) / 435) ** 2) ** 0.4 for x in xs]
        poly = np.int32([[x, y] for x, y in zip(xs, ys)] + [[980, 1440], [110, 1440]])
        cv2.fillPoly(f, [poly], ICE, cv2.LINE_AA)
        for k in range(1, 5):
            cv2.polylines(f, [np.int32([[x, 1420 - (1420 - y) * k / 5] for x, y in zip(xs, ys)])], False, ICE_S, 2, cv2.LINE_AA)
        if g > T(33) - 0.1:
            small(f, 'ANTARCTICA', W / 2, 1560, 54, a=clamp((g - T(33) + 0.1) * 4), col=CYAN)
        ta = T(36)
        if g > ta - 0.1:
            v = ease((g - ta + 0.1) / 0.6)
            arrow(f, 870, 1410, 870, 1410 - (1410 - top) * v, YEL, 10, 0.08)
            arrow(f, 870, 1410 - (1410 - top) * v, 870, 1410, YEL, 10, 0.08)
        pop(f, '~5 KM', T(37), g, 560, 160)
        if g > T(38): small(f, 'THICK (AT MOST)', W / 2, 680, 40, a=clamp((g - T(38)) * 4))
        flash(f, 0.4 * hit(T(37), g)); f = shake(f, g, 12 * hit(T(37) + 0.05, g, 3))
        tag(f); kicker(f)
    elif si == 4:  # Florida? Gone. London? Gone. Venice? Swallowed by the sea.
        f = MAP.copy()
        cards = [(210, 'FLORIDA', 40, 41, palm), (540, 'LONDON', 42, 43, clock_tower), (870, 'VENICE', 44, 45, bell_tower)]
        for k, (x, name, ti, tg, fn) in enumerate(cards):
            ap = eo((g - T(ti) + 0.15) / 0.3)
            if ap <= 0: continue
            y0, y1 = 520 + (1 - ap) * 80, 1080 + (1 - ap) * 80
            card = f.copy()
            cv2.rectangle(card, P(x - 150, y0), P(x + 150, y1), (250, 246, 236), -1)
            sky = vgrad(300, int(y1 - y0 - 100), [(0, (120, 190, 250)), (1, (200, 230, 255))])
            card[int(y0 + 20):int(y0 + 20) + sky.shape[0], int(x - 130):int(x - 130) + 260] = sky[:, 20:280]
            fn(card, x - 20, y1 - 90, 1.15)
            fl = ease((g - T(tg) + 0.2) / 0.6)
            if fl > 0:
                sub = card[int(y0 + 20):int(y1 - 80), int(x - 130):int(x + 130)].copy()
                lvl = sub.shape[0] * (1 - 0.92 * fl)
                water(sub, lvl, g + k, 0, sub.shape[1], sub.shape[0], SEA, 6, 0.9)
                card[int(y0 + 20):int(y1 - 80), int(x - 130):int(x + 130)] = sub
            cv2.rectangle(card, P(x - 150, y0), P(x + 150, y1), (40, 40, 50), 5)
            cv2.addWeighted(card, clamp(ap * 2), f, 1 - clamp(ap * 2), 0, f)
            put_text(f, name, x, y1 - 40, 40, alpha=clamp(ap * 2), weight=900, fill=(30, 30, 40), shadow=False)
            if g > T(tg) - 0.05:
                sa = clamp((g - T(tg) + 0.05) * 5)
                stamp(f, x, (y0 + y1) / 2 - 40, 'GONE' if k < 2 else 'SUNK', sa, 0.85 * (1.3 - 0.3 * eo(sa)))
        amp = max(14 * hit(T(41) + 0.05, g, 3), 14 * hit(T(43) + 0.05, g, 3), 18 * hit(T(45) + 0.05, g, 3))
        flash(f, 0.35 * max(hit(T(41), g), hit(T(43), g), hit(T(45), g)))
        f = shake(f, g, amp)
        kicker(f)
    elif si == 5:  # but melting all of it would take over 5,000 years (some scientists say)
        f = TIME.copy()
        cx, cy = W / 2, 760
        top_s = 1 - clamp((g - CUTS[5]) / (CUTS[6] - CUTS[5]))
        glass = [P(cx - 170, cy - 320), P(cx + 170, cy - 320), P(cx + 20, cy), P(cx + 170, cy + 320), P(cx - 170, cy + 320), P(cx - 20, cy)]
        sand = (240, 200, 110)
        ht = 260 * top_s
        cv2.fillPoly(f, [np.int32([P(cx - 20 - 150 * ht / 300, cy - ht), P(cx + 20 + 150 * ht / 300, cy - ht), P(cx + 20, cy - 10), P(cx - 20, cy - 10)])], sand, cv2.LINE_AA)
        hb = 260 * (1 - top_s) + 20
        cv2.fillPoly(f, [np.int32([P(cx - 170, cy + 320), P(cx + 170, cy + 320), P(cx + 60, cy + 320 - hb), P(cx - 60, cy + 320 - hb)])], sand, cv2.LINE_AA)
        cv2.line(f, P(cx, cy), P(cx, cy + 320 - hb), sand, 6, cv2.LINE_AA)
        cv2.polylines(f, [np.int32(glass)], True, (220, 240, 255), 8, cv2.LINE_AA)
        cv2.rectangle(f, P(cx - 200, cy - 350), P(cx + 200, cy - 320), (120, 80, 50), -1)
        cv2.rectangle(f, P(cx - 200, cy + 320), P(cx + 200, cy + 350), (120, 80, 50), -1)
        ice_cube(f, 850, 560, 60, melt=clamp(l / 5))
        u = ease((g - T(55)) / max(0.3, T(59) - T(55)))
        val = int(round(5000 * u / 100) * 100)
        if g > T(55) - 0.1:
            big(f, f'{val:,}' + ('+ YEARS' if u >= 0.99 else ''), 1520, clamp((g - T(55) + 0.1) * 4), 130, YEL if u >= 0.99 else (255, 255, 255))
            small(f, 'SOME SCIENTISTS SAY', W / 2, 1640, 38, a=clamp((g - T(55) + 0.1) * 4))
        small(f, 'SLOWLY...', 250, 440, 46, a=clamp(l * 3), col=MINT)
        kicker(f)
    elif si == 6:  # twist
        f = TWIST.copy()
        a = clamp((g - T(64) + 0.1) * 4)
        big(f, 'TWIST', 700, a, 190, YEL, sc=1.3 - 0.3 * eo(a))
        ice_cube(f, W / 2, 1000 + 20 * math.sin(g * 3), 70, a=clamp(l * 3))
        flash(f, 0.45 * hit(T(64), g)); f = shake(f, g, 12 * hit(T(64) + 0.05, g, 3))
        kicker(f)
    elif si == 7:  # floating ice at the North Pole barely counts
        f = POLAR.copy()
        lvl0 = 1000
        melt = ease((g - T(72)) / 1.2)
        s = 1 - 0.7 * melt
        bob = 6 * math.sin(g * 2)
        fl_top = np.int32([P(W / 2 - 300 * s, lvl0 - 60 * s + bob), P(W / 2 - 200 * s, lvl0 - 95 * s + bob), P(W / 2 + 150 * s, lvl0 - 90 * s + bob), P(W / 2 + 300 * s, lvl0 - 55 * s + bob), P(W / 2 + 310 * s, lvl0 + bob), P(W / 2 - 310 * s, lvl0 + bob)])
        fl_bot = np.int32([P(W / 2 - 310 * s, lvl0 + bob), P(W / 2 + 310 * s, lvl0 + bob), P(W / 2 + 220 * s, lvl0 + 420 * s + bob), P(W / 2 - 240 * s, lvl0 + 400 * s + bob)])
        cv2.fillPoly(f, [fl_bot], ICE_S, cv2.LINE_AA)
        water(f, lvl0 + 2 * melt, g, amp=5, col=SEA_D, a=0.55, top=SEA_L)
        cv2.fillPoly(f, [fl_top], ICE, cv2.LINE_AA)
        dashed(f, 60, W - 60, lvl0 - 30, YEL, 4)
        small(f, 'SEA LEVEL', 180, lvl0 - 70, 36, col=YEL)
        if g > T(70) - 0.1: small(f, 'NORTH POLE: FLOATING ICE', W / 2, 460, 44, a=clamp((g - T(70) + 0.1) * 4), col=CYAN)
        pop(f, 'BARELY!', T(73), g, 1560, 150)
        if g > T(73): small(f, 'ALMOST NO RISE', W / 2, 1680, 40, a=clamp((g - T(73)) * 4))
        tag(f); kicker(f)
    elif si == 8:  # already floating, like ice in your drink
        f = LAB.copy()
        cx, lv = W / 2, 900
        g0 = [P(cx - 230, 560), P(cx + 230, 560), P(cx + 180, 1400), P(cx - 180, 1400)]
        cv2.fillPoly(f, [np.int32([P(cx - 214, lv), P(cx + 214, lv), P(cx + 180, 1400), P(cx - 180, 1400)])], (250, 190, 90), cv2.LINE_AA)
        melt = clamp(l / (CUTS[9] - CUTS[8]))
        for k, (dx, dy) in enumerate(((-80, 0), (70, 20))):
            ice_cube(f, cx + dx + 6 * math.sin(g * 2 + k), lv + dy + 10, 70, melt=melt * 0.8, a=0.92)
        cv2.polylines(f, [np.int32(g0)], True, (120, 140, 170), 8, cv2.LINE_AA)
        cv2.line(f, P(cx + 120, 520), P(cx + 60, 1200), (240, 80, 90), 18, cv2.LINE_AA)  # straw
        dashed(f, cx - 330, cx - 240, lv, (30, 60, 140), 5, 16); dashed(f, cx + 240, cx + 330, lv, (30, 60, 140), 5, 16)
        if g > T(78) - 0.1: small(f, 'ALREADY FLOATING', W / 2, 440, 48, a=clamp((g - T(78) + 0.1) * 4), col=(30, 60, 140))
        if g > T(80): put_text(f, 'LEVEL: ~SAME', W / 2, 1520, 64, alpha=clamp((g - T(80)) * 4), weight=900, fill=(30, 60, 140), shadow=False)
        kicker(f)
    elif si == 9:  # the real danger is ice on LAND
        f = REDB.copy()
        cv2.fillPoly(f, [np.int32([[0, 900], [560, 900], [620, 1920], [0, 1920]])], ROCK, cv2.LINE_AA)
        cv2.line(f, P(0, 900), P(560, 900), ROCK_D, 8)
        th = T(89)
        lvl = 1250 - 110 * ease((g - th - 0.1) / 0.6)
        if g < th:
            bx, by = 290 + 30 * clamp((g - T(87)) / (th - T(87))), 900
            cv2.rectangle(f, P(bx - 230, by - 300), P(bx + 230, by), ICE, -1)
            cv2.rectangle(f, P(bx - 230, by - 300), P(bx + 230, by), ICE_S, 6)
        else:
            u = clamp((g - th) / 0.35)
            bx, by = 560 + 250 * u, 900 + 450 * u * u
            ice_cube(f, bx, by - 120, 150)
        water(f, lvl, g, 540, W, H, SEA, 8, 0.9)
        if g > th:
            for k in range(9):
                a_ = math.radians(-160 + k * 18); r_ = 260 * clamp((g - th) * 3)
                alpha_draw(f, clamp(1 - (g - th) * 1.5), lambda o: cv2.circle(o, P(810 + math.cos(a_) * r_, 1240 + math.sin(a_) * r_ * 0.6), 18, SEA_L, -1, cv2.LINE_AA))
            arrow(f, 1000, 1400, 1000, 1400 - 200 * clamp((g - th) * 3), YEL, 12, 0.3)
        pop(f, 'DANGER', T(85), g, 520, 150, RED)
        pop(f, 'ICE ON LAND', th, g, 1560, 110, YEL)
        flash(f, 0.55 * hit(th, g)); f = shake(f, g, 20 * hit(th + 0.05, g, 3))
        kicker(f)
    else:  # ending: mountains or a boat?
        f = ENDB.copy()
        water(f, 1350 - 20 * clamp(l / 4), g, 0, W, H, SEA, 10, 0.95)
        bx, by = 800, 1330 - 20 * clamp(l / 4) + 8 * math.sin(g * 2.4)
        cv2.fillPoly(f, [np.int32([P(bx - 160, by), P(bx + 160, by), P(bx + 110, by + 70), P(bx - 110, by + 70)])], (200, 60, 50), cv2.LINE_AA)
        cv2.line(f, P(bx, by), P(bx, by - 230), (60, 50, 40), 8, cv2.LINE_AA)
        cv2.fillPoly(f, [np.int32([P(bx + 6, by - 220), P(bx + 6, by - 30), P(bx + 140, by - 30)])], (250, 250, 245), cv2.LINE_AA)
        u1 = clamp((g - T(95)) / 0.3); u2 = clamp((g - T(99)) / 0.3)
        for x, txt, col, u in ((280, 'MOUNTAINS', (90, 90, 120), u1), (800, 'BOAT', (30, 110, 190), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 220, 1520), (x + 220, 1620), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1570, 56, alpha=u, weight=900, shadow=False)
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
