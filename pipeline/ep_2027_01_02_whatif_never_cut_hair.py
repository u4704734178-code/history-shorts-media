"""WHAT IF (2027-01-02, 18:00): What if you never cut your hair again?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2, one take; two weak bits cut from the audio ("Six inches a year",
"Some people's hair just keeps going"), tightened 0.22/0.10/1.10 -> 37.2 s.
Facts: scalp hair grows about half an inch a month / ~6 in (15 cm) a year (AAD via dermatologist Hadley King; Science
News Explores); ~100,000 hairs on an average head, one hair holds up to ~100 g (Scientific American "Test the strength
of hair"); 100,000 x 6 in = ~9.5 miles a year (rough estimate); each hair grows for a few years (anagen ~3-5 yrs), then
stops and sheds -> a strand averages ~18-30 in over its life (AAD / King) -> "around two feet"; 100,000 x 100 g =
~10 tonnes "in theory" (rough); record: Xie Qiuping, China, 5.627 m (18 ft 5.54 in), measured 8 May 2004, growing since
1973 at age 13 (Guinness World Records).
Usage: python3 ep_2027_01_02_whatif_never_cut_hair.py <workdir> stills t... | scene i | cuts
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
SKIN = (240, 190, 150); SKIN_D = (200, 140, 105); HAIR = (92, 56, 34); HAIR_L = (140, 92, 56); HAIR_D = (58, 34, 20)
INK = (24, 22, 34)
KEY = {'NEVER', 'never', 'forever', 'FOREVER', 'half', 'inch', '100,000', 'nine', 'miles', 'catch', 'few', 'years',
       'stops', 'two', 'feet', 'strong', '100', 'grams', 'theory', '10', 'tons', 'elephants', 'Twist', 'China', '30',
       '18', 'Long', 'short', 'WHAT', 'IF', 'What', 'If'}


def T(i): return WORDS[i][1]


END = WORDS[-1][2] + 0.6
CUT_W = [12, 21, 29, 39, 51, 61, 72, 83, 93, 94, 109]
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


def tag(f, txt='Illustration, not to scale'):
    put_text(f, txt, W / 2, 1860, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)


def stamp(f, x, y, txt, a, sc=1.0, col=RED):
    if a <= 0.01: return
    w_, h_ = 170 * sc, 58 * sc
    box = cv2.boxPoints(((x, y), (w_ * 2, h_ * 2), -10)).astype(np.int32)
    alpha_draw(f, a, lambda o: cv2.polylines(o, [box], True, col, int(8 * sc), cv2.LINE_AA))
    put_text(f, txt, x, y, int(74 * sc), alpha=a, weight=900, fill=col, stroke=3, stroke_fill=(60, 0, 0))


# ---------------- drawing helpers (original shapes) ----------------
def hair_curtain(f, cx, top, half_w, length, g, col=HAIR, wav=1.0):
    """Long hair falling from y=top down `length` px, with a wavy outline and strand lines."""
    n = 40
    ys = np.linspace(top, top + length, n)
    L, R = [], []
    for k, y in enumerate(ys):
        u = k / (n - 1)
        w = half_w * (1.0 + 0.18 * u) * (1 - 0.35 * u ** 3)
        sway = wav * 14 * u * math.sin(g * 2.2 + u * 5)
        L.append(P(cx - w + sway, y)); R.append(P(cx + w + sway, y))
    tip = P(cx + wav * 14 * math.sin(g * 2.2 + 5), top + length + half_w * 0.25)
    poly = np.int32(L + [tip] + R[::-1])
    cv2.fillPoly(f, [poly], col, cv2.LINE_AA)
    for s in (-0.55, -0.2, 0.15, 0.5):
        pts = np.int32([P((l[0] + r[0]) / 2 + s * (r[0] - l[0]) / 2, l[1]) for l, r in zip(L[2:-3], R[2:-3])])
        cv2.polylines(f, [pts], False, HAIR_L if col == HAIR else tuple(min(255, c + 40) for c in col), 3, cv2.LINE_AA)
    cv2.polylines(f, [poly], True, HAIR_D, 4, cv2.LINE_AA)


def head_back(f, cx, cy, r, length, g, wav=1.0):
    """Head seen from behind with a hair curtain of `length` px below the head centre."""
    if length > 0:
        hair_curtain(f, cx, cy, r * 0.95, length, g, wav=wav)
    cv2.circle(f, P(cx - r * 0.98, cy + r * 0.1), int(r * 0.18), SKIN, -1, cv2.LINE_AA)  # ears
    cv2.circle(f, P(cx + r * 0.98, cy + r * 0.1), int(r * 0.18), SKIN, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx, cy), int(r), HAIR, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx, cy), int(r), HAIR_D, 4, cv2.LINE_AA)
    cv2.ellipse(f, P(cx - r * 0.3, cy - r * 0.45), (int(r * 0.35), int(r * 0.12)), -25, 0, 360, HAIR_L, -1, cv2.LINE_AA)


def face(f, cx, cy, r, hair_len=0, g=0.0, hair_col=HAIR, smile=True):
    """Front cartoon face with hair cap and optional long hair behind it."""
    if hair_len > 0:
        hair_curtain(f, cx, cy - r * 0.2, r * 1.05, hair_len, g, col=hair_col)
    cv2.circle(f, P(cx, cy), int(r), SKIN, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx, cy), int(r), SKIN_D, 4, cv2.LINE_AA)
    cv2.ellipse(f, P(cx, cy - r * 0.2), (int(r * 1.05), int(r * 0.95)), 0, 180, 360, hair_col, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx - r * 0.35, cy + r * 0.05), max(3, int(r * 0.1)), INK, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx + r * 0.35, cy + r * 0.05), max(3, int(r * 0.1)), INK, -1, cv2.LINE_AA)
    if smile:
        cv2.ellipse(f, P(cx, cy + r * 0.35), (int(r * 0.35), int(r * 0.2)), 0, 10, 170, INK, max(3, int(r * 0.07)), cv2.LINE_AA)


def scissors(f, cx, cy, s, ang=0.0, open_=0.5, col=(200, 205, 215)):
    for sgn in (-1, 1):
        a = math.radians(ang + sgn * 14 * open_)
        tip = P(cx + math.cos(a) * 190 * s, cy + math.sin(a) * 190 * s)
        cv2.line(f, P(cx, cy), tip, col, int(18 * s), cv2.LINE_AA)
        b = math.radians(ang + 180 - sgn * 22 * open_)
        rc = P(cx + math.cos(b) * 95 * s, cy + math.sin(b) * 95 * s)
        cv2.circle(f, rc, int(42 * s), (230, 70, 70), int(14 * s), cv2.LINE_AA)
    cv2.circle(f, P(cx, cy), int(10 * s), (90, 90, 100), -1, cv2.LINE_AA)


def weight_100g(f, cx, top, s=1.0):
    """Little cast-iron weight with a hook."""
    cv2.circle(f, P(cx, top + 14 * s), int(14 * s), (70, 70, 80), int(6 * s), cv2.LINE_AA)
    pts = np.int32([P(cx - 60 * s, top + 30 * s), P(cx + 60 * s, top + 30 * s), P(cx + 90 * s, top + 150 * s), P(cx - 90 * s, top + 150 * s)])
    cv2.fillPoly(f, [pts], (60, 62, 74), cv2.LINE_AA)
    cv2.polylines(f, [pts], True, (20, 20, 28), 5, cv2.LINE_AA)
    put_text(f, '100 g', cx, top + 95 * s, int(44 * s), weight=900, fill=(255, 255, 255), shadow=False)


def elephant(f, cx, base, s, col=(150, 150, 165)):
    d = tuple(max(0, c - 40) for c in col)
    for dx in (-95, -40, 45, 100):
        cv2.rectangle(f, P(cx + dx * s - 22 * s, base - 110 * s), P(cx + dx * s + 22 * s, base), col, -1)
    cv2.ellipse(f, P(cx, base - 150 * s), (int(150 * s), int(90 * s)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.circle(f, P(cx + 150 * s, base - 185 * s), int(62 * s), col, -1, cv2.LINE_AA)
    cv2.ellipse(f, P(cx + 115 * s, base - 180 * s), (int(45 * s), int(62 * s)), 10, 0, 360, d, -1, cv2.LINE_AA)
    tr = np.int32([P(cx + 195 * s, base - 170 * s), P(cx + 225 * s, base - 110 * s), P(cx + 230 * s, base - 50 * s),
                   P(cx + 250 * s, base - 40 * s), P(cx + 252 * s, base - 60 * s), P(cx + 245 * s, base - 120 * s), P(cx + 212 * s, base - 190 * s)])
    cv2.fillPoly(f, [tr], col, cv2.LINE_AA)
    cv2.circle(f, P(cx + 170 * s, base - 200 * s), max(3, int(7 * s)), INK, -1, cv2.LINE_AA)
    cv2.line(f, P(cx - 150 * s, base - 160 * s), P(cx - 180 * s, base - 100 * s), d, max(2, int(8 * s)), cv2.LINE_AA)


def person(f, x, ground, h, col=(12, 12, 20)):
    cv2.circle(f, P(x, ground - h * 0.9), int(h * 0.1), col, -1, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - h * 0.12, ground - h * 0.78), P(x + h * 0.12, ground - h * 0.78), P(x + h * 0.1, ground - h * 0.4), P(x - h * 0.1, ground - h * 0.4)])], col, cv2.LINE_AA)
    cv2.line(f, P(x - h * 0.05, ground - h * 0.42), P(x - h * 0.08, ground), col, max(2, int(h * 0.08)), cv2.LINE_AA)
    cv2.line(f, P(x + h * 0.05, ground - h * 0.42), P(x + h * 0.08, ground), col, max(2, int(h * 0.08)), cv2.LINE_AA)


def calendar(f, cx, cy, month, a=1.0):
    def d(o):
        cv2.rectangle(o, P(cx - 110, cy - 110), P(cx + 110, cy + 110), (250, 248, 240), -1)
        cv2.rectangle(o, P(cx - 110, cy - 110), P(cx + 110, cy - 50), RED, -1)
        cv2.rectangle(o, P(cx - 110, cy - 110), P(cx + 110, cy + 110), INK, 5)
    alpha_draw(f, a, d)
    put_text(f, 'MONTH', cx, cy - 80, 34, alpha=a, weight=900, fill=(255, 255, 255), shadow=False)
    put_text(f, str(month), cx, cy + 30, 110, alpha=a, weight=900, fill=INK, shadow=False)


# ---------------- backgrounds ----------------
def salon_bg():
    a = vgrad(W, H, [(0, (40, 30, 60)), (0.62, (80, 60, 100)), (0.621, (30, 26, 36)), (1, (20, 18, 26))])
    for i in range(-2, 14):
        for j in range(7):
            if (i + j) % 2 == 0:
                y0 = 1190 + j * 110; x0 = i * 110 - j * 20
                cv2.rectangle(a, (x0, y0), (x0 + 110, y0 + 110), (230, 225, 235), -1)
    cv2.ellipse(a, (W // 2, 700), (330, 420), 0, 0, 360, (120, 150, 180), -1, cv2.LINE_AA)
    cv2.ellipse(a, (W // 2, 700), (330, 420), 0, 0, 360, (210, 170, 90), 18, cv2.LINE_AA)
    add_glow(a, W / 2, 600, 380, (255, 240, 220), 0.2)
    return a


def lab_bg():
    a = vgrad(W, H, [(0, (236, 240, 246)), (1, (196, 206, 222))])
    for y in range(0, H, 80): cv2.line(a, (0, y), (W, y), (210, 216, 228), 2)
    for x in range(0, W, 80): cv2.line(a, (x, 0), (x, H), (214, 220, 232), 2)
    return a


def night_bg():
    a = vgrad(W, H, [(0, (10, 16, 40)), (1, (30, 40, 90))])
    add_glow(a, W / 2, 800, 600, (120, 160, 255), 0.18)
    return a


def road_bg():
    a = vgrad(W, H, [(0, (250, 160, 110)), (0.45, (250, 200, 150)), (0.451, (110, 150, 90)), (1, (70, 110, 60))])
    cv2.fillPoly(a, [np.int32([[470, 870], [610, 870], [1000, 1920], [80, 1920]])], (70, 70, 80), cv2.LINE_AA)
    for k in range(10):
        u = k / 10; u2 = (k + 0.5) / 10
        y0 = 870 + (1920 - 870) * u ** 1.6; y1 = 870 + (1920 - 870) * u2 ** 1.6
        cv2.line(a, (540, int(y0)), (540, int(y1)), (250, 230, 120), max(2, int(4 + 18 * u)))
    return a


def skin_bg():
    a = vgrad(W, H, [(0, (255, 226, 196)), (0.3, (240, 190, 150)), (0.55, (220, 150, 120)), (1, (190, 110, 90))])
    for y, c in ((620, (250, 210, 180)), (760, (235, 175, 140))):
        cv2.line(a, (0, y), (W, y), c, 4)
    return a


def mirror_bg():
    a = vgrad(W, H, [(0, (30, 60, 70)), (1, (60, 120, 120))])
    for x in range(0, W, 120): cv2.line(a, (x, 0), (x, H), (50, 100, 104), 2)
    return a


def gym_bg():
    a = vgrad(W, H, [(0, (26, 26, 34)), (1, (60, 50, 44))])
    add_glow(a, W / 2, 420, 420, (255, 230, 170), 0.35)
    return a


def twist_bg():
    a = vgrad(W, H, [(0, (34, 14, 52)), (0.6, (70, 24, 80)), (1, (24, 10, 40))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (60, 30, 80), 1)
    return a


def record_bg():
    a = vgrad(W, H, [(0, (120, 20, 30)), (1, (60, 10, 20))])
    add_glow(a, 700, 500, 500, (255, 210, 120), 0.25)
    return a


def end_bg():
    a = vgrad(W, H, [(0, (60, 120, 200)), (1, (150, 200, 245))])
    return a


SALON, LAB, NIGHT, ROAD, SKINB, MIRROR, GYM, TWIST, RECORD, ENDB = (salon_bg(), lab_bg(), night_bg(), road_bg(), skin_bg(),
                                                                  mirror_bg(), gym_bg(), twist_bg(), record_bg(), end_bg())


def follicle(f, cx, g, grow, fall=0.0, new=0.0):
    """Cutaway: skin surface at y=620, follicle bulb deep in the skin, the hair growing up out of it."""
    surf, bulb = 620, 1040
    cv2.ellipse(f, P(cx, bulb), (70, 55), 0, 0, 360, (200, 110, 100), -1, cv2.LINE_AA)
    cv2.rectangle(f, P(cx - 34, surf), P(cx + 34, bulb - 20), (210, 130, 115), -1)
    cv2.rectangle(f, P(cx - 34, surf), P(cx + 34, bulb - 20), (170, 90, 80), 4)
    if fall < 1:
        y_off = -fall * 500
        x_off = fall * 160
        top = surf - (40 + 200 * grow) + y_off
        alpha_draw(f, 1 - fall, lambda o: cv2.line(o, P(cx + x_off, bulb - 30 + y_off), P(cx + x_off + 20 * math.sin(g * 2) * grow, top), HAIR, 18, cv2.LINE_AA))
        cv2.circle(f, P(cx + x_off, bulb - 30 + y_off), 22, HAIR_D, -1, cv2.LINE_AA) if fall < 0.98 else None
    if new > 0:
        cv2.line(f, P(cx, bulb - 30), P(cx, bulb - 30 - 480 * new), HAIR, 14, cv2.LINE_AA)
        cv2.circle(f, P(cx, bulb - 30), 18, HAIR_D, -1, cv2.LINE_AA)


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: head from behind, hair keeps growing down; "FOREVER?"
        f = SALON.copy()
        grow = ease((g - T(3)) / (CUTS[1] - T(3)))
        head_back(f, W / 2, 620, 150, 200 + 700 * grow, g)
        if g > T(3) - 0.1:
            a = clamp((g - T(3) + 0.1) * 4)
            scissors(f, 900, 500, 0.7, ang=200, open_=0.2)
            alpha_draw(f, a, lambda o: (cv2.circle(o, P(870, 500), 120, RED, 14, cv2.LINE_AA),
                                        cv2.line(o, P(785, 585), P(955, 415), RED, 14, cv2.LINE_AA)))
        pop(f, 'FOREVER?', T(11), g, 1560, 130)
        kicker(f)
    elif si == 1:  # grows about half an inch a month: ruler + calendar flipping
        f = LAB.copy()
        cv2.rectangle(f, P(150, 470), P(290, 1700), (250, 215, 110), -1)
        cv2.rectangle(f, P(150, 470), P(290, 1700), INK, 5)
        for k in range(0, 25):
            y = 1700 - k * 50
            cv2.line(f, P(150, y), P(150 + (70 if k % 2 == 0 else 40), y), INK, 4, cv2.LINE_AA)
        u = clamp((g - T(14)) / (CUTS[2] - T(14)))
        top = 1700 - 900 * u
        cv2.line(f, P(360, 1700), P(360 + 10 * math.sin(g * 3), top), HAIR, 20, cv2.LINE_AA)
        cv2.circle(f, P(360, 1700), 24, HAIR_D, -1, cv2.LINE_AA)
        month = 1 + int(u * 11.99)
        calendar(f, 720, 700, month, a=clamp(l * 4))
        pop(f, '½ INCH', T(16), g, 1520, 130, cx=700)
        if g > T(19): put_text(f, 'EVERY MONTH', 700, 1640, 46, alpha=clamp((g - T(19)) * 4), weight=900, fill=INK, shadow=False)
        kicker(f)
    elif si == 2:  # ~100,000 hairs: dot grid filling + counter
        f = NIGHT.copy()
        cx, cy, r = W / 2, 820, 300
        u = ease((g - T(24)) / max(0.3, T(27) - T(24)))
        rr = random.Random(3); nd = int(2200 * u)
        for k in range(nd):
            ang = rr.random() * 2 * math.pi; rad = r * math.sqrt(rr.random())
            x = cx + math.cos(ang) * rad; y = cy + math.sin(ang) * rad * 0.85
            cv2.line(f, P(x, y), P(x + 3, y - 16), HAIR_L, 3, cv2.LINE_AA)
        cv2.ellipse(f, P(cx, cy), (int(r + 10), int(r * 0.85 + 10)), 0, 0, 360, (150, 170, 220), 4, cv2.LINE_AA)
        val = int(round(100000 * u / 1000) * 1000)
        big(f, f'{val:,}', 1560, clamp((g - T(24) + 0.1) * 4), 150, YEL if u >= 0.99 else (255, 255, 255))
        small(f, 'HAIRS ON A HEAD (ABOUT)', W / 2, 1680, 40, a=clamp((g - T(24) + 0.1) * 4))
        small(f, 'TOP VIEW', W / 2, 440, 40, a=clamp(l * 4), col=CYAN)
        flash(f, 0.4 * hit(T(26), g)); f = shake(f, g, 12 * hit(T(26) + 0.05, g, 3))
        kicker(f)
    elif si == 3:  # together ~9 miles of new hair a year (rough): hair ribbon racing down a road
        f = ROAD.copy()
        u = ease((g - T(31)) / max(0.3, T(34) - T(31)))
        pts = []
        for k in range(60):
            v = k / 59
            if v > u: break
            y = 1920 - (1920 - 880) * v ** 0.7
            x = 540 + 40 * math.sin(v * 12 + g * 3) * (1 - v)
            pts.append(P(x, y))
        if len(pts) > 1:
            cv2.polylines(f, [np.int32(pts)], False, HAIR, 26, cv2.LINE_AA)
            cv2.polylines(f, [np.int32(pts)], False, HAIR_L, 6, cv2.LINE_AA)
        val = u * 9
        if g > T(31) - 0.1:
            big(f, f'{val:.0f} MILES' if u >= 0.99 else f'{val:.1f}', 560, clamp((g - T(31) + 0.1) * 4), 150, YEL if u >= 0.99 else (255, 255, 255))
        if g > T(36): small(f, 'OF NEW HAIR, EVERY YEAR', W / 2, 690, 42, a=clamp((g - T(36)) * 4))
        small(f, 'ROUGH ESTIMATE', W / 2, 1620, 38, a=clamp(l * 3), col=YEL)
        flash(f, 0.45 * hit(T(33), g)); f = shake(f, g, 14 * hit(T(33) + 0.05, g, 3))
        tag(f); kicker(f)
    elif si == 4:  # the catch: each hair only grows for a few years (cutaway + timer bar)
        f = SKINB.copy()
        u = clamp((g - T(43)) / (CUTS[5] - T(43)))
        follicle(f, 400, g, grow=u)
        pop(f, 'THE CATCH', T(42), g, 560, 90, RED, cx=740)
        bx0, bx1, by = 580, 960, 1020
        cv2.rectangle(f, P(bx0, by - 30), P(bx1, by + 30), (255, 255, 255), -1)
        cv2.rectangle(f, P(bx0, by - 30), P(bx0 + (bx1 - bx0) * u, by + 30), MINT, -1)
        cv2.rectangle(f, P(bx0, by - 30), P(bx1, by + 30), INK, 5)
        small(f, 'GROWING...', (bx0 + bx1) / 2, by - 70, 42, col=INK if False else (255, 255, 255))
        if g > T(49) - 0.1: big(f, 'A FEW YEARS', 1560, clamp((g - T(49) + 0.1) * 4), 110, YEL)
        tag(f); kicker(f)
    elif si == 5:  # then it STOPS, falls out, a new one starts
        f = SKINB.copy()
        fall = ease((g - T(54)) / 0.9)
        new = ease((g - T(58)) / 0.8)
        follicle(f, 400, g, grow=1.0, fall=fall, new=new)
        bx0, bx1, by = 580, 960, 1020
        cv2.rectangle(f, P(bx0, by - 30), P(bx1, by + 30), RED, -1)
        cv2.rectangle(f, P(bx0, by - 30), P(bx1, by + 30), INK, 5)
        if g > T(53) - 0.05:
            stamp(f, 770, 760, 'STOP', clamp((g - T(53) + 0.05) * 5), 0.9 * (1.3 - 0.3 * eo(clamp((g - T(53)) * 5))))
        if g > T(58) - 0.1: small(f, 'NEW HAIR', 540, 1540, 52, a=clamp((g - T(58) + 0.1) * 4), col=MINT)
        flash(f, 0.5 * hit(T(53), g)); f = shake(f, g, 16 * hit(T(53) + 0.05, g, 3))
        tag(f); kicker(f)
    elif si == 6:  # most people's uncut hair tops out around two feet
        f = MIRROR.copy()
        grow = ease((g - CUTS[6]) / 1.2)
        face(f, 420, 640, 130, hair_len=120 + 520 * grow, g=g)
        cv2.fillPoly(f, [np.int32([P(300, 790), P(540, 790), P(600, 1500), P(240, 1500)])], (230, 90, 90), cv2.LINE_AA)
        hx = 610; y0, y1 = 540, 540 + (120 + 520 * grow) + 90
        cv2.line(f, P(hx, y0), P(hx, y1), YEL, 8, cv2.LINE_AA)
        cv2.line(f, P(hx - 30, y0), P(hx + 30, y0), YEL, 8, cv2.LINE_AA); cv2.line(f, P(hx - 30, y1), P(hx + 30, y1), YEL, 8, cv2.LINE_AA)
        pop(f, '~2 FT', T(70), g, 760, 130, cx=850)
        if g > T(70): small(f, 'AND THEN IT STOPS', 850, 870, 36, a=clamp((g - T(70)) * 4))
        small(f, 'TYPICAL MAX (18-30 IN)', W / 2, 1620, 40, a=clamp((g - T(65)) * 4), col=YEL)
        kicker(f)
    elif si == 7:  # strong: one hair holds up to 100 g
        f = GYM.copy()
        sw = 10 * math.sin(g * 2.4)
        cv2.line(f, P(W / 2, 360), P(W / 2 + sw, 880), HAIR, 7, cv2.LINE_AA)
        cv2.rectangle(f, P(W / 2 - 160, 340), P(W / 2 + 160, 372), (120, 120, 130), -1)
        drop = 0 if g > T(78) else 0
        weight_100g(f, W / 2 + sw, 870 + drop, 1.5)
        pop(f, 'STRONG!', T(74), g, 520, 120, MINT, cx=W / 2 - 250 if False else None) if g < T(78) else None
        pop(f, 'UP TO 100 G', T(81), g, 1560, 120)
        if g > T(75) - 0.1: small(f, 'ONE HAIR', 250, 620, 46, a=clamp((g - T(75) + 0.1) * 4), col=YEL)
        flash(f, 0.4 * hit(T(74), g)); f = shake(f, g, 12 * hit(T(74) + 0.05, g, 3))
        kicker(f)
    elif si == 8:  # whole head, in theory: ~10 tons, two elephants
        f = GYM.copy()
        cv2.rectangle(f, P(0, 1500), P(W, H), (50, 44, 40), -1)
        head_back(f, W / 2, 470, 90, 0, g)
        lift = 160 * ease((g - T(89)) / 0.5)
        rope_bot = 1060 - lift
        cv2.fillPoly(f, [np.int32([P(W / 2 - 70, 520), P(W / 2 + 70, 520), P(W / 2 + 26, rope_bot), P(W / 2 - 26, rope_bot)])], HAIR, cv2.LINE_AA)
        for k in range(-2, 3):
            cv2.line(f, P(W / 2 + k * 22, 530), P(W / 2 + k * 8, rope_bot), HAIR_L, 3, cv2.LINE_AA)
        cv2.rectangle(f, P(120, rope_bot), P(960, rope_bot + 24), (120, 100, 80), -1)
        cv2.line(f, P(W / 2, rope_bot), P(200, rope_bot + 24), (90, 80, 70), 6, cv2.LINE_AA)
        if g > T(91) - 0.1 or True:
            elephant(f, 300, rope_bot + 380, 0.95); elephant(f, 760, rope_bot + 380, 0.95, (160, 160, 175))
            for x in (210, 860):
                cv2.line(f, P(x, rope_bot + 24), P(x, rope_bot + 60), (90, 80, 70), 6)
            cv2.rectangle(f, P(120, rope_bot + 380), P(960, rope_bot + 400), (120, 100, 80), -1)
        if g > T(86) - 0.1: small(f, 'IN THEORY', 820, 470, 50, a=clamp((g - T(86) + 0.1) * 4), col=CYAN)
        pop(f, '~10 TONS', T(89), g, 1640 if False else 1700, 130)
        flash(f, 0.55 * hit(T(89), g)); f = shake(f, g, 20 * hit(T(89) + 0.05, g, 3))
        tag(f, 'Rough estimate. Illustration, not to scale'); kicker(f)
    elif si == 9:  # TWIST
        f = TWIST.copy()
        a = clamp((g - T(93) + 0.1) * 4)
        big(f, 'TWIST', 760, a, 190, YEL, sc=1.3 - 0.3 * eo(a))
        flash(f, 0.45 * hit(T(93), g)); f = shake(f, g, 12 * hit(T(93) + 0.05, g, 3))
        kicker(f)
    elif si == 10:  # record: one woman in China, 30+ years, more than 18 feet
        f = RECORD.copy()
        base = 1700
        grow = ease((g - T(101)) / max(0.4, T(107) - T(101)))
        px = 300
        person(f, px, base, 300, (250, 235, 220))
        # hair from her head, running up a tall measuring pole, reaching ~18 ft = 3.7x her height
        hh = 300 * 3.7 * grow
        y_head = base - 300 * 0.9
        pts = [P(px, y_head)]
        n = 30
        for k in range(1, n + 1):
            v = k / n
            pts.append(P(px + 40 + v * 340 + 20 * math.sin(v * 8 + g * 2), base - v * hh * 1.0 - 20))
        L = max(2, int(len(pts) * 1))
        cv2.polylines(f, [np.int32(pts[:L])], False, HAIR_D, 30, cv2.LINE_AA)
        cv2.polylines(f, [np.int32(pts[:L])], False, HAIR, 18, cv2.LINE_AA)
        mx = 900
        cv2.line(f, P(mx, base), P(mx, base - 1110), (255, 255, 255), 5, cv2.LINE_AA)
        for k in range(0, 19, 3):
            y = base - k * 1110 / 18
            cv2.line(f, P(mx - 30, y), P(mx, y), (255, 255, 255), 4, cv2.LINE_AA)
            put_text(f, f'{k} ft', mx + 60 if mx + 60 < W - 40 else mx - 80, y, 30, weight=700, fill=(255, 255, 255), shadow=True)
        val = 18 * grow
        if g > T(101) - 0.1:
            big(f, '18+ FT' if grow >= 0.99 else f'{val:.0f} FT', 470, clamp((g - T(101) + 0.1) * 4), 130, YEL if grow >= 0.99 else (255, 255, 255), cx=520)
        if g > T(97) - 0.1: small(f, 'CHINA', px, base + 60, 46, a=clamp((g - T(97) + 0.1) * 4), col=YEL)
        if g > T(102) - 0.1: small(f, '30+ YEARS', px, 900, 44, a=clamp((g - T(102) + 0.1) * 4))
        put_text(f, 'Record: Xie Qiuping, 5.63 m (Guinness, 2004)', W / 2, 1860, 30, alpha=clamp(l * 3), weight=500, path=DMS, fill=(245, 235, 235), shadow=True)
        flash(f, 0.4 * hit(T(107), g)); f = shake(f, g, 12 * hit(T(107) + 0.05, g, 3))
        kicker(f)
    else:  # ending: long or short?
        f = ENDB.copy()
        face(f, 300, 760, 150, hair_len=620, g=g)
        face(f, 780, 760, 150, hair_len=0, g=g)
        u1 = clamp((g - T(109)) / 0.3); u2 = clamp((g - T(112)) / 0.3)
        for x, txt, col, u in ((300, 'LONG', (140, 80, 40), u1), (780, 'SHORT', (40, 110, 190), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 190, 1520), (x + 190, 1620), col, -1, cv2.LINE_AA)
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
