"""WHAT IF (2027-01-01, 13:00): What if you looked up tonight and the Moon was gone?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2; "Then the oceans." / "And the long game?" / "How much?" cut from the take,
tightened 0.22/0.10/1.10 -> 38.4 s.
Facts: without the Moon, tides would be about one-third the size (Royal Museums Greenwich); the Sun's tide-generating
force is about half the Moon's (NOAA Ocean Service); the Moon helps steady Earth's axial tilt (~23.5 deg), how much the
tilt would wander without it over millions of years is debated (Laskar et al. 1993 large swings vs Lissauer et al.
2011 ~10 deg more; Space.com); the Moon recedes ~3.8 cm a year, measured by lasers bounced off Apollo retroreflectors,
roughly the rate fingernails grow (NASA via Live Science).
Usage: python3 ep_2027_01_01_whatif_moon_gone.py <workdir> stills t... | scene i | cuts
"""
import sys, os, math, random, functools
import numpy as np, cv2
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
WORDS = load_words(os.path.join(WD, 'words.json'))
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
YEL = (255, 214, 64); RED = (255, 64, 52); CYAN = (90, 220, 255); MINT = (110, 230, 150)
MOON = (214, 212, 204); MOON_D = (150, 148, 142); LASER = (80, 255, 120)
KEY = {'GONE', 'DARK', 'stars', 'tides', 'HALF', '1/3', 'Beaches', 'reefs', 'pools', 'coastlines', 'change',
       'tilt', 'millions', 'MORE', 'argue', 'twist', 'IS', 'leaving', 'Lasers', 'Apollo', '4', 'cm', 'fingernails',
       'miss', 'WHAT', 'IF'}


def T(i): return WORDS[i][1]
def TE(i): return WORDS[i][2]


END = WORDS[-1][2] + 0.6
# scene starts on spoken words (indices in words.json)
CUT_W = [11, 20, 26, 36, 44, 55, 62, 73, 76, 83, 98, 105]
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


def blit(f, spr, cx, cy, a=1.0):
    """spr = (rgb uint8, alpha float 0..1) centred at cx, cy."""
    img, al = spr
    h, w = al.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return
    sub = f[ya:yb, xa:xb].astype(np.float32)
    A = al[ya - y0:yb - y0, xa - x0:xb - x0, None] * a
    sub = sub * (1 - A) + img[ya - y0:yb - y0, xa - x0:xb - x0].astype(np.float32) * A
    f[ya:yb, xa:xb] = sub.astype(np.uint8)


# ---------------- objects (original drawings) ----------------
@functools.lru_cache(None)
def moon_spr(r):
    r = int(r); s = 2 * r + 8; c = s // 2
    img = np.zeros((s, s, 3), np.uint8); m = np.zeros((s, s), np.uint8)
    cv2.circle(img, (c, c), r, MOON, -1, cv2.LINE_AA); cv2.circle(m, (c, c), r, 255, -1, cv2.LINE_AA)
    rr = random.Random(4)
    for _ in range(5):  # darker "seas" (generic blotches)
        ang, d = rr.uniform(0, 6.28), rr.uniform(0, 0.55) * r
        cv2.ellipse(img, P(c + math.cos(ang) * d, c + math.sin(ang) * d), (int(r * rr.uniform(0.16, 0.3)), int(r * rr.uniform(0.12, 0.22))),
                    rr.uniform(0, 180), 0, 360, (178, 176, 170), -1, cv2.LINE_AA)
    for _ in range(14):  # craters
        ang, d = rr.uniform(0, 6.28), rr.uniform(0, 0.8) * r
        cr = max(2, int(r * rr.uniform(0.04, 0.11))); p = P(c + math.cos(ang) * d, c + math.sin(ang) * d)
        cv2.circle(img, p, cr, MOON_D, -1, cv2.LINE_AA); cv2.circle(img, (p[0] - cr // 4, p[1] - cr // 4), int(cr * 0.75), (196, 194, 188), -1, cv2.LINE_AA)
    # soft terminator shading on the lower right
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - c
    sh = np.clip(((xx + yy) / (r * 1.6)), 0, 1)[..., None]
    img = (img * (1 - 0.35 * sh)).astype(np.uint8)
    return img, m.astype(np.float32) / 255


@functools.lru_cache(None)
def earth_spr(r):
    r = int(r); s = 2 * r + 8; c = s // 2
    img = np.zeros((s, s, 3), np.uint8); m = np.zeros((s, s), np.uint8)
    cv2.circle(img, (c, c), r, (40, 110, 200), -1, cv2.LINE_AA); cv2.circle(m, (c, c), r, 255, -1, cv2.LINE_AA)
    rr = random.Random(12)
    for _ in range(7):  # generic land blobs (not a real map)
        ang, d = rr.uniform(0, 6.28), rr.uniform(0.1, 0.7) * r
        cx, cy = c + math.cos(ang) * d, c + math.sin(ang) * d
        for k in range(4):
            cv2.ellipse(img, P(cx + rr.uniform(-0.12, 0.12) * r, cy + rr.uniform(-0.12, 0.12) * r),
                        (int(r * rr.uniform(0.08, 0.18)), int(r * rr.uniform(0.06, 0.14))), rr.uniform(0, 180), 0, 360, (70, 160, 90), -1, cv2.LINE_AA)
    for _ in range(6):  # clouds
        ang, d = rr.uniform(0, 6.28), rr.uniform(0, 0.85) * r
        cv2.ellipse(img, P(c + math.cos(ang) * d, c + math.sin(ang) * d), (int(r * 0.22), int(r * 0.05)), rr.uniform(-20, 20), 0, 360, (235, 240, 250), -1, cv2.LINE_AA)
    cv2.circle(img, (c - r // 3, c - r // 3 + r // 6), r // 6, (40, 110, 200), -1, cv2.LINE_AA)
    img = cv2.GaussianBlur(img, (3, 3), 0)
    img = img * (m[..., None] > 0)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - c
    sh = np.clip(((xx + yy) / (r * 1.6)), 0, 1)[..., None]
    img = (img * (1 - 0.45 * sh)).astype(np.uint8)
    return img, m.astype(np.float32) / 255


def moon(f, x, y, r, a=1.0, glow=0.5):
    if a <= 0.01 or r < 2: return
    if glow > 0: add_glow(f, x, y, r * 2.2, (200, 210, 255), glow * a)
    blit(f, moon_spr(int(r)), x, y, a)


def earth(f, x, y, r, tilt=None, axis_col=(255, 255, 255), a=1.0):
    add_glow(f, x, y, r * 1.5, (80, 150, 255), 0.35 * a)
    if tilt is not None:
        dx, dy = math.sin(math.radians(tilt)), -math.cos(math.radians(tilt))
        cv2.line(f, P(x - dx * r * 1.45, y - dy * r * 1.45), P(x, y), axis_col, 6, cv2.LINE_AA)
    blit(f, earth_spr(int(r)), x, y, a)
    if tilt is not None:
        cv2.line(f, P(x, y - 0), P(x + dx * r * 1.45, y + dy * r * 1.45), axis_col, 6, cv2.LINE_AA)
        cv2.circle(f, P(x + dx * r * 1.45, y + dy * r * 1.45), 9, axis_col, -1, cv2.LINE_AA)


def sun(f, x, y, r, t=0.0):
    add_glow(f, x, y, r * 2.4, (255, 190, 60), 0.7)
    for k in range(12):
        a = math.radians(k * 30 + t * 40)
        cv2.line(f, P(x + math.cos(a) * r * 1.15, y + math.sin(a) * r * 1.15), P(x + math.cos(a) * r * 1.5, y + math.sin(a) * r * 1.5), (255, 200, 70), max(3, int(r * 0.12)), cv2.LINE_AA)
    cv2.circle(f, P(x, y), int(r), (255, 214, 80), -1, cv2.LINE_AA)


def arrow(f, x0, y0, x1, y1, col, th=10):
    cv2.arrowedLine(f, P(x0, y0), P(x1, y1), col, th, cv2.LINE_AA, tipLength=0.25)


def person(f, x, ground, h, col=(12, 12, 20)):
    """Simple silhouette of someone standing and looking up."""
    cv2.circle(f, P(x + h * 0.03, ground - h * 0.9), int(h * 0.1), col, -1, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - h * 0.12, ground - h * 0.78), P(x + h * 0.12, ground - h * 0.78), P(x + h * 0.1, ground - h * 0.4), P(x - h * 0.1, ground - h * 0.4)])], col, cv2.LINE_AA)
    cv2.line(f, P(x - h * 0.05, ground - h * 0.42), P(x - h * 0.08, ground), col, int(h * 0.08), cv2.LINE_AA)
    cv2.line(f, P(x + h * 0.05, ground - h * 0.42), P(x + h * 0.08, ground), col, int(h * 0.08), cv2.LINE_AA)
    cv2.line(f, P(x + h * 0.1, ground - h * 0.74), P(x + h * 0.26, ground - h * 0.98), col, int(h * 0.06), cv2.LINE_AA)


def dashed_circle(f, x, y, r, col, th=4, n=36):
    for k in range(0, n, 2):
        a0, a1 = 360 * k / n, 360 * (k + 1) / n
        cv2.ellipse(f, P(x, y), (int(r), int(r)), 0, a0, a1, col, th, cv2.LINE_AA)


def card(f, x0, y0, x1, y1, col, a):
    if a <= 0: return
    ov = f.copy()
    cv2.rectangle(ov, P(x0, y0), P(x1, y1), col, -1, cv2.LINE_AA)
    cv2.rectangle(ov, P(x0, y0), P(x1, y1), (255, 255, 255), 5, cv2.LINE_AA)
    cv2.addWeighted(ov, a, f, 1 - a, 0, f)


# ---------------- backgrounds ----------------
STARS = [(random.Random(i).randrange(W), random.Random(i + 900).randrange(H), random.Random(i + 77).randint(110, 240),
          random.Random(i + 31).choice((1, 1, 1, 2)), random.Random(i + 5).uniform(0, 6.28)) for i in range(300)]


def stars(f, t, boost=1.0, ymax=H):
    for x, y, b, s, ph in STARS:
        if y > ymax: continue
        v = int(min(255, b * boost * (0.75 + 0.25 * math.sin(t * 3 + ph))))
        cv2.circle(f, (x, y), s, (v, v, min(255, v + 15)), -1, cv2.LINE_AA)


def night_land(f, lit):
    """Hills + sea silhouette; lit in 0..1 = moonlight."""
    hz = 1460
    sea = tuple(int(c * (0.25 + 0.75 * lit)) for c in (40, 60, 110))
    cv2.rectangle(f, (0, hz), (W, H), sea, -1)
    hill = tuple(int(c * (0.35 + 0.65 * lit)) for c in (36, 44, 64))
    pts = [P(0, H), P(0, 1380), P(200, 1330), P(420, 1400), P(560, 1460), P(0, 1460)]
    cv2.fillPoly(f, [np.int32([P(0, 1460), P(0, 1350), P(160, 1300), P(330, 1370), P(470, 1460)])], hill, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(620, 1460), P(800, 1340), P(960, 1390), P(W, 1330), P(W, 1460)])], hill, cv2.LINE_AA)
    cv2.rectangle(f, (0, 1700), (W, H), tuple(int(c * (0.3 + 0.7 * lit)) for c in (60, 56, 60)), -1)  # shore in front


def night_bg(lit=1.0):
    a = vgrad(W, H, [(0, (6, 8, 22)), (0.75, tuple(int(c * (0.4 + 0.6 * lit)) for c in (26, 34, 70))), (1, (20, 24, 50))])
    return a


def space_bg():
    a = vgrad(W, H, [(0, (4, 6, 18)), (0.7, (10, 14, 34)), (1, (14, 22, 50))])
    rr = random.Random(5)
    for _ in range(240):
        x, y = rr.randrange(W), rr.randrange(H); b = rr.randint(90, 230)
        cv2.circle(a, (x, y), rr.choice((1, 1, 1, 2)), (b, b, min(255, b + 20)), -1, cv2.LINE_AA)
    return a


def lab_bg():
    a = vgrad(W, H, [(0, (14, 22, 40)), (1, (8, 12, 24))])
    for x in range(0, W, 60): cv2.line(a, (x, 0), (x, H), (28, 40, 66), 1)
    for y in range(0, H, 60): cv2.line(a, (0, y), (W, y), (28, 40, 66), 1)
    return a


def beach_bg():
    return vgrad(W, H, [(0, (70, 140, 210)), (0.55, (150, 200, 235)), (1, (200, 225, 240))])


def twist_bg():
    a = vgrad(W, H, [(0, (34, 14, 52)), (0.6, (70, 24, 80)), (1, (24, 10, 40))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (60, 30, 80), 1)
    return a


def warm_bg():
    a = vgrad(W, H, [(0, (60, 30, 30)), (1, (120, 60, 50))])
    add_glow(a, W / 2, 760, 520, (255, 160, 120), 0.3)
    return a


def debate_bg():
    a = vgrad(W, H, [(0, (18, 30, 40)), (1, (30, 50, 60))])
    for y in range(0, H, 80): cv2.line(a, (0, y), (W, y), (34, 52, 64), 2)
    return a


SPACE, LAB, BEACH, TWIST, WARM, DEBATE = space_bg(), lab_bg(), beach_bg(), twist_bg(), warm_bg(), debate_bg()
DUST = [(random.Random(i).uniform(-1, 1), random.Random(i + 40).uniform(-1, 1), random.Random(i + 8).uniform(0.5, 1.5)) for i in range(60)]


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: look up... the Moon is GONE (poof)
        f = night_bg(1.0); stars(f, g, 0.8, 1400)
        tg = T(10)
        u = clamp((g - tg + 0.05) / 0.35)
        if u < 1:
            moon(f, W / 2, 700, 230 * (1 + 0.08 * l) * (1 - eo(u)) + 0.01, 1.0 - u * 0.6, 0.6)
        if u > 0:
            for dx, dy, sp in DUST:  # dust puff where it was
                d = eo(u) * 380 * sp
                cv2.circle(f, P(W / 2 + dx * d, 700 + dy * d), max(1, int(9 * (1 - u) * sp + 2)), (220, 220, 215), -1, cv2.LINE_AA)
            dashed_circle(f, W / 2, 700, 230, (200, 200, 220), 4)
            big(f, '?', 700, clamp((g - tg - 0.2) * 4), 220, YEL)
        night_land(f, 1.0 - 0.6 * u)
        person(f, 300, 1700, 190)
        flash(f, 0.6 * clamp(1 - abs(g - tg) * 5))
        f = shake(f, g, 16 * clamp(1 - abs(g - tg - 0.05) * 3))
        kicker(f)
    elif si == 1:  # the night goes dark; moonlight meter 100% -> 0%
        td, tn = T(15), T(16)
        lit = 1.0 - ease((g - td + 0.1) / 0.5)
        f = night_bg(lit); stars(f, g, 1.0 + 0.6 * (1 - lit), 1400)
        dashed_circle(f, W / 2, 620, 150, (120, 120, 150), 3)
        night_land(f, 0.15 + 0.85 * lit)
        person(f, 300, 1700, 190)
        m = 1.0 - ease((g - tn) / 0.8)
        m = min(m, 0.15 + 0.85 * lit)
        small(f, 'MOONLIGHT', W / 2, 860, 46)
        cv2.rectangle(f, (190, 910), (890, 970), (30, 30, 50), -1)
        cv2.rectangle(f, (190, 910), (int(190 + 700 * m), 970), (230, 230, 200), -1)
        cv2.rectangle(f, (190, 910), (890, 970), (255, 255, 255), 4)
        big(f, f'{int(round(100 * m))}%', 1060, 1.0, 96, YEL if m < 0.02 else (255, 255, 255))
        kicker(f)
    elif si == 2:  # the Moon pulls the tides: ocean bulge toward the Moon
        f = SPACE.copy()
        ex, ey, er = 400, 760, 170
        s = ease((g - T(23)) / 0.8)
        ax = er * (1.0 + 0.32 * s); ay = er * (1.0 - 0.02 * s)
        ov = f.copy(); cv2.ellipse(ov, P(ex, ey), (int(ax), int(ay)), 0, 0, 360, (110, 190, 255), -1, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.55, f, 0.45, 0, f)
        earth(f, ex, ey, er)
        moon(f, 900, 760, 70, 1.0, 0.4)
        for k in range(3):
            xx = 630 + ((g * 260 + k * 60) % 180)
            arrow(f, xx + 40, 760, xx - 10, 760, CYAN, 8)
        small(f, 'PULL', 720, 680, 44, a=clamp((g - T(23)) * 3), col=CYAN)
        if s > 0.5: label_line(f, ex + ax - 20, ey + 40, 620, 1000, 'TIDAL BULGE', alpha=clamp((s - 0.5) * 3), size=40)
        put_text(f, 'Illustration, not to scale', W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)
        kicker(f)
    elif si == 3:  # the Sun pulls too, only about HALF as hard: bars
        f = LAB.copy()
        small(f, 'TIDE-RAISING PULL', W / 2, 440, 52, col=CYAN)
        moon(f, 150, 640, 60, 1.0, 0.3)
        a1 = eo((g - CUTS[3]) / 0.4)
        cv2.rectangle(f, (240, 600), (int(240 + 640 * a1), 680), (210, 210, 220), -1)
        small(f, 'MOON', 560, 560, 40)
        sun(f, 150, 880, 52, g)
        th = T(33)
        a2 = eo((g - T(27)) / 0.5) * (1.0 - 0.5 * ease((g - th + 0.1) / 0.5))
        a2 = min(a2, 1.0) if g < th - 0.1 else a2
        cv2.rectangle(f, (240, 840), (int(240 + 640 * a2), 920), (255, 200, 70), -1)
        small(f, 'SUN', 560, 800, 40)
        cv2.line(f, (560, 590), (560, 940), (255, 255, 255), 2)
        if g > th - 0.1:
            a = clamp((g - th + 0.1) * 4)
            big(f, '~½', 1500, a, 190, YEL, sc=1.2 - 0.2 * eo(a))
            small(f, 'ABOUT HALF AS STRONG', W / 2, 1640, 40, a=a)
        kicker(f)
    elif si == 4:  # tides shrink to roughly one third: beach cutaway with tide range
        f = BEACH.copy()
        t13 = T(43)
        r = 1.0 - (2 / 3) * ease((g - t13 + 0.1) / 0.4)
        mid, full = 900, 150
        lvl = mid + math.sin(g * 3.2) * full * r
        # sea
        cv2.rectangle(f, (0, int(lvl)), (W, H), (40, 120, 190), -1)
        for k in range(8):
            x0 = (k * 160 + g * 90) % (W + 160) - 80
            cv2.ellipse(f, P(x0, lvl), (70, 14), 0, 180, 360, (210, 235, 250), 4, cv2.LINE_AA)
        # sloped sand (in front)
        cv2.fillPoly(f, [np.int32([P(W, 640), P(W, H), P(0, H), P(0, 1600), P(300, 1380)])], (230, 200, 140), cv2.LINE_AA)
        cv2.fillPoly(f, [np.int32([P(W, 640), P(W, 700), P(300, 1440), P(0, 1660), P(0, 1600), P(300, 1380)])], (200, 170, 110), cv2.LINE_AA)
        # tide range marks
        hi, lo = mid - full * r, mid + full * r
        for yy, txt in ((hi, 'HIGH TIDE'), (lo, 'LOW TIDE')):
            cv2.line(f, P(90, yy), P(560, yy), (255, 255, 255), 4, cv2.LINE_AA)
            small(f, txt, 180, yy - 28, 30)
        arrow(f, 620, mid, 620, hi, YEL, 8); arrow(f, 620, mid, 620, lo, YEL, 8)
        if g > t13 - 0.1:
            a = clamp((g - t13 + 0.1) * 4)
            big(f, '~1/3', 480, a, 180, YEL, sc=1.25 - 0.25 * eo(a))
            small(f, 'TIDES (ROUGHLY)', W / 2, 600, 40, a=a)
            if g > t13:  # crack in the sand on the impact
                rr = random.Random(21); ca = clamp((g - t13) * 6)
                for i in range(5):
                    pts = [P(380 + i * 120, 1560 - i * 80)]
                    for s_ in range(4): pts.append(P(pts[-1][0] + rr.randint(-40, 40), pts[-1][1] + rr.randint(25, 60)))
                    alpha_draw(f, ca, lambda o: cv2.polylines(o, [np.int32(pts)], False, (120, 90, 50), 6, cv2.LINE_AA))
        put_text(f, 'Illustration, not to scale', W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS, fill=(40, 40, 50), shadow=False)
        flash(f, 0.55 * clamp(1 - abs(g - t13) * 6))
        f = shake(f, g, 18 * clamp(1 - abs(g - t13 - 0.05) * 3))
        kicker(f)
    elif si == 5:  # beaches, reefs, tide pools, coastlines would change: colour-coded cards
        f = vgrad(W, H, [(0, (10, 40, 60)), (1, (10, 70, 90))])
        cells = [(44, 'BEACHES', (210, 170, 80)), (45, 'REEFS', (220, 90, 110)), (46, 'TIDE POOLS', (40, 150, 150)), (48, 'COASTLINES', (70, 110, 190))]
        tc = T(54)
        for k, (wi, txt, col) in enumerate(cells):
            a = eo((g - T(wi) + 0.05) / 0.25)
            if a <= 0: continue
            cx = 290 if k % 2 == 0 else 790; y0 = 390 if k < 2 else 760
            x0, x1, y1 = cx - 235, cx + 235, y0 + 340
            sc = 0.85 + 0.15 * a
            card(f, cx - 235 * sc, y0 + 170 - 170 * sc, cx + 235 * sc, y0 + 170 + 170 * sc, col, a)
            ic = (cx, y0 + 140)
            if k == 0:  # umbrella + sand
                cv2.ellipse(f, P(ic[0], ic[1] + 40), (60, 60), 0, 180, 360, (240, 80, 70), -1, cv2.LINE_AA)
                cv2.line(f, P(ic[0], ic[1] - 20), P(ic[0], ic[1] + 110), (60, 40, 30), 7, cv2.LINE_AA)
                cv2.ellipse(f, P(ic[0], ic[1] + 120), (150, 24), 0, 180, 360, (245, 220, 160), -1, cv2.LINE_AA)
            elif k == 1:  # branching coral
                def br(x, y, ang, ln, d):
                    if d == 0: return
                    x2, y2 = x + math.cos(ang) * ln, y + math.sin(ang) * ln
                    cv2.line(f, P(x, y), P(x2, y2), (255, 180, 190), max(3, d * 4), cv2.LINE_AA)
                    br(x2, y2, ang - 0.45, ln * 0.7, d - 1); br(x2, y2, ang + 0.45, ln * 0.7, d - 1)
                br(ic[0], ic[1] + 120, -math.pi / 2, 70, 4)
            elif k == 2:  # starfish in a pool
                cv2.ellipse(f, P(ic[0], ic[1] + 60), (150, 60), 0, 0, 360, (90, 200, 210), -1, cv2.LINE_AA)
                pts = []
                for j in range(10):
                    rad = 60 if j % 2 == 0 else 24; an = -math.pi / 2 + j * math.pi / 5
                    pts.append(P(ic[0] + math.cos(an) * rad, ic[1] + 40 + math.sin(an) * rad))
                cv2.fillPoly(f, [np.int32(pts)], (255, 150, 70), cv2.LINE_AA)
            else:  # coastline
                pts = [P(ic[0] - 160 + j * 20, ic[1] + 50 + math.sin(j * 0.9 + g * 2) * 26) for j in range(17)]
                cv2.fillPoly(f, [np.int32(pts + [P(ic[0] + 160, ic[1] + 130), P(ic[0] - 160, ic[1] + 130)])], (230, 210, 150), cv2.LINE_AA)
                cv2.polylines(f, [np.int32(pts)], False, (255, 255, 255), 5, cv2.LINE_AA)
            put_text(f, txt, cx, y0 + 295, 44, alpha=a, weight=900, fill=(255, 255, 255), stroke=4, stroke_fill=(10, 10, 14))
        if g > tc - 0.1:
            a = clamp((g - tc + 0.1) * 4)
            big(f, 'WOULD CHANGE', 1520, a, 96, YEL, sc=1.2 - 0.2 * eo(a))
        kicker(f)
    elif si in (6, 7):  # tilt steady with the Moon / wobbles more without it
        f = SPACE.copy()
        ex, ey, er = W / 2, 700, 200
        if si == 6:
            amp, acol = 1.2, MINT
            mo = 1.0
        else:
            tm = T(72)
            amp = 1.2 + 14 * ease((g - CUTS[7]) / max(0.5, tm - CUTS[7]))
            acol = RED if g > tm - 0.2 else (255, 180, 80)
            mo = 1.0 - clamp((g - CUTS[7]) * 3)
        tilt = 23.5 + amp * math.sin(g * (2.2 if si == 6 else 4.5))
        orb = 420
        cv2.ellipse(f, P(ex, ey), (orb, 90), 0, 0, 360, (90, 100, 140) if mo > 0.5 else (60, 60, 80), 2, cv2.LINE_AA)
        ma = g * 1.6
        mx, my = ex + math.cos(ma) * orb, ey + math.sin(ma) * 90
        behind = math.sin(ma) < 0
        if behind: moon(f, mx, my, 50, mo, 0.3)
        earth(f, ex, ey, er, tilt, acol)
        if not behind: moon(f, mx, my, 50, mo, 0.3)
        # tilt arc + label
        cv2.line(f, P(ex, ey - er * 1.5), P(ex, ey - er * 1.1), (200, 200, 220), 3, cv2.LINE_AA)
        if si == 6:
            a = clamp((g - T(60)) * 3)
            small(f, f'TILT ~23.5°', W / 2, 1500, 56, a=max(a, 0.0), col=MINT)
            small(f, 'STEADY', W / 2, 1590, 46, a=clamp((g - T(61)) * 4), col=MINT)
        else:
            k = clamp((g - T(65)) / max(0.5, T(68) - T(65)))
            small(f, 'MILLIONS OF YEARS', W / 2, 1480, 44, a=clamp((g - T(64)) * 3))
            cv2.rectangle(f, (190, 1530), (890, 1570), (40, 40, 60), -1)
            cv2.rectangle(f, (190, 1530), (int(190 + 700 * k), 1570), (255, 180, 80), -1)
            if g > T(72) - 0.15:
                a = clamp((g - T(72) + 0.15) * 4)
                big(f, 'WOBBLE!', 1680, a, 110, RED, sc=1.2 - 0.2 * eo(a))
            flash(f, 0.45 * clamp(1 - abs(g - T(72)) * 6))
            f = shake(f, g, 14 * clamp(1 - abs(g - T(72) - 0.05) * 3))
        put_text(f, 'Illustration, not to scale', W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)
        kicker(f)
    elif si == 8:  # scientists still argue: two bubbles, no number
        f = DEBATE.copy()
        for x, txt, tw in ((300, 'A LOT!', T(73)), (780, 'NOT MUCH!', T(74))):
            a = eo((g - tw + 0.05) / 0.25)
            cv2.circle(f, P(x, 880), 100, (230, 190, 160), -1, cv2.LINE_AA)
            for sx in (-40, 40):
                cv2.circle(f, P(x + sx, 865), 24, (30, 30, 40), 5, cv2.LINE_AA)
            cv2.line(f, P(x - 14, 865), P(x + 14, 865), (30, 30, 40), 5)
            cv2.ellipse(f, P(x, 925), (32, 12), 0, 0, 180 if x < 500 else -180, (30, 30, 40), 5, cv2.LINE_AA)
            cv2.rectangle(f, P(x - 140, 985), P(x + 140, 1140), (240, 240, 245) if x < 500 else (110, 170, 230), -1)
            if a > 0:
                ov = f.copy()
                cv2.ellipse(ov, P(x, 600), (230, 100), 0, 0, 360, (255, 255, 255), -1, cv2.LINE_AA)
                cv2.fillPoly(ov, [np.int32([P(x - 30, 690), P(x + 30, 690), P(x, 750)])], (255, 255, 255), cv2.LINE_AA)
                cv2.addWeighted(ov, a, f, 1 - a, 0, f)
                put_text(f, txt, x, 600, 60, alpha=a, weight=900, fill=(20, 20, 30), shadow=False)
        a = clamp((g - T(75)) * 4)
        big(f, 'STILL DEBATED', 1600, a, 92, YEL, sc=1.15 - 0.15 * eo(a))
        small(f, 'HOW MUCH WOULD THE TILT WANDER?', W / 2, 420, 36, col=CYAN)
        kicker(f)
    elif si == 9:  # twist: the Moon IS leaving
        f = TWIST.copy(); stars(f, g, 0.5)
        tt = T(78)
        a = clamp((g - tt + 0.1) * 4)
        big(f, 'TWIST', 520, a, 170, YEL, sc=1.3 - 0.3 * eo(a))
        earth(f, 200, 900, 110)
        tl = T(82)
        mvx = 700 + 160 * ease((g - tl + 0.3) / 1.0)
        for k in range(1, 5):
            moon(f, mvx - k * 40, 900, 60, 0.12 * (5 - k) * clamp((g - tl + 0.3) * 3), 0)
        moon(f, mvx, 900, 60, 1.0, 0.4)
        if g > tl - 0.3:
            arrow(f, mvx + 90, 900, mvx + 190, 900, YEL, 10)
            small(f, 'DRIFTING AWAY', 540, 1500, 56, a=clamp((g - tl + 0.3) * 3), col=YEL)
        flash(f, 0.4 * clamp(1 - abs(g - tt) * 6))
        kicker(f)
    elif si == 10:  # lasers off the Apollo mirrors: ~3.8 cm a year
        f = SPACE.copy()
        mx, my, mr = 540, 560, 170
        moon(f, mx, my, mr, 1.0, 0.5)
        # mirror (small square panel) on the Moon
        cv2.rectangle(f, P(mx + 30, my + 60), P(mx + 80, my + 95), (120, 140, 170), -1)
        cv2.rectangle(f, P(mx + 30, my + 60), P(mx + 80, my + 95), (255, 255, 255), 2)
        label_line(f, mx + 80, my + 78, mx + 230, my + 230, 'APOLLO MIRROR', alpha=clamp((g - T(87)) * 3), size=36)
        # Earth's limb + observatory dome
        cv2.circle(f, (W // 2, 1880 + 2400), 2400, (40, 110, 190), -1, cv2.LINE_AA)
        add_glow(f, W / 2, 1900, 700, (90, 170, 255), 0.4)
        dx, dy = 230, 1560
        cv2.ellipse(f, P(dx, dy), (70, 70), 0, 180, 360, (220, 225, 235), -1, cv2.LINE_AA)
        cv2.rectangle(f, P(dx - 70, dy), P(dx + 70, dy + 50), (200, 205, 215), -1)
        tx, ty = mx + 55, my + 78
        if g > T(83) - 0.1:
            cv2.line(f, P(dx + 10, dy - 60), P(tx, ty), (40, 140, 60), 3, cv2.LINE_AA)
            for k in range(4):  # pulses up and back
                u = ((g - T(83)) * 1.4 + k * 0.25) % 1.0
                uu = u * 2 if u < 0.5 else 2 - u * 2
                px, py = dx + 10 + (tx - dx - 10) * uu, dy - 60 + (ty - dy + 60) * uu
                cv2.circle(f, P(px, py), 10, LASER, -1, cv2.LINE_AA); add_glow(f, px, py, 30, LASER, 0.6)
        t4 = T(94)
        if g > t4 - 0.1:
            u = ease((g - t4 + 0.1) / 0.6)
            big(f, f'{3.8 * u:.1f} cm', 1500, 1.0, 140, YEL if u >= 1 else (255, 255, 255), cx=760)
            small(f, 'PER YEAR', 760, 1610, 46, a=clamp((g - T(97)) * 4), col=YEL)
        flash(f, 0.3 * clamp(1 - abs(g - t4) * 6))
        kicker(f)
    elif si == 11:  # about as fast as your fingernails grow
        f = WARM.copy()
        fx, fy = W / 2, 820
        # finger (rounded) + nail
        cv2.rectangle(f, P(fx - 130, fy - 80), P(fx + 130, fy + 700), (214, 160, 130), -1, cv2.LINE_AA)
        cv2.ellipse(f, P(fx, fy - 80), (130, 130), 0, 180, 360, (214, 160, 130), -1, cv2.LINE_AA)
        grow = 30 * ease((g - T(103)) / 1.0)
        cv2.ellipse(f, P(fx, fy - 60 - grow * 0.5), (95, int(120 + grow * 0.5)), 0, 180, 360, (245, 215, 210), -1, cv2.LINE_AA)
        cv2.rectangle(f, P(fx - 95, fy - 60), P(fx + 95, fy + 110), (240, 200, 195), -1)
        cv2.ellipse(f, P(fx, fy + 110), (95, 30), 0, 0, 180, (240, 200, 195), -1, cv2.LINE_AA)
        # ruler
        rx = fx + 230
        cv2.rectangle(f, P(rx - 40, fy - 330), P(rx + 40, fy + 300), (250, 230, 120), -1)
        for k in range(0, 32):
            yy = fy + 300 - k * 20
            cv2.line(f, P(rx - 40, yy), P(rx - (10 if k % 5 else -10), yy), (40, 30, 20), 3)
        a = clamp((g - T(103)) * 4)
        big(f, 'SAME SPEED!', 1520, a, 92, YEL, sc=1.15 - 0.15 * eo(a))
        small(f, '~3.8 cm A YEAR', W / 2, 1630, 44, a=a)
        kicker(f)
    else:  # ending: the Moon is back; what would you miss most? two pills
        f = night_bg(1.0); stars(f, g, 0.8, 1400)
        moon(f, W / 2, 680, 210 * (0.9 + 0.1 * eo(l / 0.4)), clamp(l * 4), 0.6)
        night_land(f, 1.0)
        u1 = clamp((g - T(108)) / 0.3); u2 = clamp((g - T(109)) / 0.3)
        for x, txt, col, u in ((280, 'MOONLIGHT', (90, 90, 160), u1), (800, 'THE TIDES', (30, 120, 180), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 230, 1770), (x + 230, 1870), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1820, 56, alpha=u, weight=900, shadow=False)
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
