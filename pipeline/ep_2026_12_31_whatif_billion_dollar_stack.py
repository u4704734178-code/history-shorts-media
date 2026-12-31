"""WHAT IF (2026-12-31, 23:00): What if you got a billion dollars, but only in one-dollar bills?
Voice: Cartesia sonic-3.5 "Kyle" speed 1.2; "Keep stacking" cut from the take, tightened 0.22/0.10/1.10 -> 37.4 s.
Facts: a US banknote weighs about 1 g whatever its denomination (BEP FAQ; uscurrency.gov); a stack one mile high
holds more than 14.5 million notes (uscurrency.gov) -> ~0.11 mm a note. So $1,000,000 in $1 bills ~110 m (Statue
of Liberty ~93 m ground to torch); 1,000,000,000 notes ~110 km (past the 100 km Karman line commonly used as the
edge of space) and ~1,000 tonnes; counting one a second nonstop = 1e9 s ~31.7 years. In $100 bills: 10 million
notes ~1.1 km tall (Burj Khalifa 828 m) and ~10 tonnes.
Usage: python3 ep_2026_12_31_whatif_billion_dollar_stack.py <workdir> stills t... | scene i | cuts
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
BILL = (118, 168, 112); BILL_D = (52, 92, 58); BILL_L = (190, 220, 170)
KEY = {'BILLION', 'billion', 'gram', 'tenth', '110', 'Liberty', 'tallest', 'planes', 'kilometers', 'space',
       'thousand', '32', 'YEARS', 'Twist', 'hundred', '10', 'stack', 'spend', 'WHAT', 'IF'}


def _n(t): return t.strip('.,!?…:').lower()


def wt(word, n=1):
    k = 0
    for t, a, b in WORDS:
        if _n(t) == word.lower():
            k += 1
            if k == n: return a
    raise KeyError(word)


def we(word, n=1):
    k = 0
    for t, a, b in WORDS:
        if _n(t) == word.lower():
            k += 1
            if k == n: return b
    raise KeyError(word)


END = WORDS[-1][2] + 0.6
CUTS = [0.0, wt('Every') - 0.05, wt('one', 2) - 0.05, wt('past') - 0.05, wt('At') - 0.05, wt('and', 2) - 0.05,
        wt('Just') - 0.05, wt('Twist') - 0.05, wt('Would') - 0.05, END]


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


# ---------------- objects (original drawings) ----------------
def rot_pts(cx, cy, w, h, ang):
    return np.int32(cv2.boxPoints(((cx, cy), (w, h), ang)))


def bill(f, cx, cy, w, h, ang=0.0, detail=False, label='$1'):
    """A generic banknote drawn with shapes (not a copy of any real design)."""
    cv2.fillPoly(f, [rot_pts(cx, cy, w, h, ang)], BILL, cv2.LINE_AA)
    cv2.polylines(f, [rot_pts(cx, cy, w, h, ang)], True, BILL_D, max(2, int(h * 0.04)), cv2.LINE_AA)
    if h > 18:
        cv2.polylines(f, [rot_pts(cx, cy, w * 0.86, h * 0.76, ang)], True, BILL_L, max(1, int(h * 0.025)), cv2.LINE_AA)
        cv2.ellipse(f, ((cx, cy), (h * 0.62, h * 0.62), ang), BILL_L, -1, cv2.LINE_AA)
        cv2.ellipse(f, ((cx, cy), (h * 0.62, h * 0.62), ang), BILL_D, max(1, int(h * 0.03)), cv2.LINE_AA)
    if detail:
        for sx, sy in ((-1, -1), (1, 1)):
            put_text(f, label, cx + sx * w * 0.33, cy + sy * h * 0.27, int(h * 0.2), weight=900, fill=BILL_D, shadow=False)
        put_text(f, label, cx, cy, int(h * 0.26), weight=900, fill=BILL_D, shadow=False)


def stack(f, x, y_top, y_bot, w, phase=0.0, col=BILL):
    """Vertical stack of bills seen from the side: green column with fine edge lines."""
    y_top, y_bot = int(min(y_top, y_bot)), int(max(y_top, y_bot))
    if y_bot - y_top < 1: return
    cv2.rectangle(f, P(x - w / 2, y_top), P(x + w / 2, y_bot), col, -1)
    step = 9
    off = int(phase) % step
    for y in range(y_top + off, y_bot, step):
        cv2.line(f, P(x - w / 2, y), P(x + w / 2, y), BILL_D, 1)
    cv2.rectangle(f, P(x - w / 2, y_top), P(x + w / 2, y_bot), BILL_D, 3)
    cv2.line(f, P(x - w / 2 + 6, y_top), P(x - w / 2 + 6, y_bot), BILL_L, 3)
    cv2.rectangle(f, P(x - w / 2 - 6, y_top - 10), P(x + w / 2 + 6, y_top), BILL_L, -1)


def statue(f, x, ground, h, col=(64, 120, 108)):
    """Generic robed statue with a raised torch (simple silhouette) on a pedestal."""
    ph = h * 0.45; sh = h - ph
    cv2.rectangle(f, P(x - h * 0.13, ground - ph), P(x + h * 0.13, ground), (70, 74, 84), -1)
    cv2.rectangle(f, P(x - h * 0.17, ground - ph), P(x + h * 0.17, ground - ph + h * 0.04), (90, 94, 104), -1)
    b = ground - ph
    body = np.int32([P(x - sh * 0.16, b), P(x + sh * 0.16, b), P(x + sh * 0.09, b - sh * 0.7), P(x - sh * 0.09, b - sh * 0.7)])
    cv2.fillPoly(f, [body], col, cv2.LINE_AA)
    cv2.circle(f, P(x, b - sh * 0.76), max(2, int(sh * 0.065)), col, -1, cv2.LINE_AA)
    for k in range(5):  # crown spikes
        a = math.radians(-150 + k * 30)
        cv2.line(f, P(x, b - sh * 0.76), P(x + math.cos(a) * sh * 0.13, b - sh * 0.76 + math.sin(a) * sh * 0.13), col, max(1, int(sh * 0.015)), cv2.LINE_AA)
    cv2.line(f, P(x + sh * 0.07, b - sh * 0.66), P(x + sh * 0.13, b - sh * 0.95), col, max(2, int(sh * 0.05)), cv2.LINE_AA)
    cv2.circle(f, P(x + sh * 0.135, b - sh * 0.98), max(2, int(sh * 0.035)), (255, 200, 90), -1, cv2.LINE_AA)
    add_glow(f, x + sh * 0.135, b - sh * 0.98, sh * 0.08, (255, 190, 80), 0.6)


def tower(f, x, ground, h, col=(52, 60, 82), win=True):
    """Generic very tall stepped skyscraper silhouette with a spire."""
    w0 = h * 0.16
    tiers = [(0.0, 1.0), (0.25, 0.78), (0.45, 0.58), (0.62, 0.40), (0.76, 0.24), (0.86, 0.12)]
    for i, (y0, ww) in enumerate(tiers):
        y1 = tiers[i + 1][0] if i + 1 < len(tiers) else 0.92
        cv2.rectangle(f, P(x - w0 * ww / 2, ground - h * y1), P(x + w0 * ww / 2, ground - h * y0), col, -1)
    cv2.line(f, P(x, ground - h * 0.92), P(x, ground - h), col, max(2, int(h * 0.012)), cv2.LINE_AA)
    if win and h > 200:
        rr = random.Random(3)
        for _ in range(int(h * 0.25)):
            yy = rr.uniform(0.02, 0.84); ww = [t for t in tiers if t[0] <= yy][-1][1]
            xx = x + rr.uniform(-0.42, 0.42) * w0 * ww
            cv2.rectangle(f, P(xx, ground - h * yy), P(xx + 3, ground - h * yy + 4), (255, 220, 140), -1)


def plane(f, x, y, s, col=(235, 238, 245)):
    cv2.ellipse(f, P(x, y), (int(s), int(s * 0.12)), 0, 0, 360, col, -1, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - s * 0.1, y), P(x + s * 0.25, y), P(x - s * 0.25, y + s * 0.55)])], col, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - s * 0.1, y), P(x + s * 0.25, y), P(x - s * 0.25, y - s * 0.55)])], col, cv2.LINE_AA)
    cv2.fillPoly(f, [np.int32([P(x - s * 0.95, y), P(x - s * 0.7, y), P(x - s * 0.95, y - s * 0.35)])], col, cv2.LINE_AA)


def car_icon(f, x, y, s, col):
    cv2.rectangle(f, P(x - s, y - s * 0.35), P(x + s, y + s * 0.2), col, -1)
    cv2.rectangle(f, P(x - s * 0.55, y - s * 0.75), P(x + s * 0.45, y - s * 0.3), col, -1)
    for sx in (-0.55, 0.55):
        cv2.circle(f, P(x + sx * s, y + s * 0.25), max(2, int(s * 0.27)), (20, 20, 26), -1, cv2.LINE_AA)


def dashed(f, y, col, th=4, dash=26, gap=16, x0=0, x1=W):
    x = x0
    while x < x1:
        cv2.line(f, P(x, y), P(min(x1, x + dash), y), col, th, cv2.LINE_AA); x += dash + gap


# ---------------- backgrounds ----------------
def vault_bg():
    a = vgrad(W, H, [(0, (10, 30, 24)), (0.5, (16, 52, 38)), (1, (6, 18, 14))])
    add_glow(a, W / 2, 760, 600, (90, 200, 120), 0.35)
    return a


def lab_bg():
    a = vgrad(W, H, [(0, (14, 22, 40)), (1, (8, 12, 24))])
    for x in range(0, W, 60): cv2.line(a, (x, 0), (x, H), (28, 40, 66), 1)
    for y in range(0, H, 60): cv2.line(a, (0, y), (W, y), (28, 40, 66), 1)
    return a


def dusk_bg():
    a = vgrad(W, H, [(0, (40, 50, 110)), (0.5, (230, 120, 90)), (0.82, (255, 190, 120)), (0.821, (30, 34, 46)), (1, (20, 22, 30))])
    rr = random.Random(7)
    x = 0
    while x < W:  # far skyline
        w = rr.randint(40, 110); h = rr.randint(60, 260)
        cv2.rectangle(a, (x, int(H * 0.82) - h), (x + w, int(H * 0.82)), (70, 60, 90), -1); x += w + rr.randint(0, 12)
    return a


def space_bg():
    a = vgrad(W, H, [(0, (4, 6, 18)), (0.7, (10, 14, 34)), (1, (14, 22, 50))])
    rr = random.Random(5)
    for _ in range(260):
        x, y = rr.randrange(W), rr.randrange(H); b = rr.randint(90, 230)
        cv2.circle(a, (x, y), rr.choice((1, 1, 1, 2)), (b, b, min(255, b + 20)), -1, cv2.LINE_AA)
    # Earth's curved horizon
    cv2.circle(a, (W // 2, 1880 + 2400), 2400, (40, 110, 190), -1, cv2.LINE_AA)
    add_glow(a, W / 2, 1900, 900, (90, 170, 255), 0.5)
    cv2.circle(a, (W // 2, 1880 + 2400), 2400, (150, 210, 255), 6, cv2.LINE_AA)
    return a


def warehouse_bg():
    a = vgrad(W, H, [(0, (40, 38, 44)), (0.72, (70, 66, 70)), (0.721, (96, 92, 90)), (1, (60, 58, 58))])
    for x in range(-200, W + 200, 120):
        cv2.line(a, (x, 0), (x + 60, int(H * 0.72)), (50, 48, 54), 6)
    return a


def night_bg():
    a = vgrad(W, H, [(0, (14, 12, 34)), (1, (30, 20, 60))])
    add_glow(a, W / 2, 760, 520, (120, 90, 220), 0.35)
    return a


def twist_bg():
    a = vgrad(W, H, [(0, (34, 14, 52)), (0.6, (70, 24, 80)), (1, (24, 10, 40))])
    for x in range(0, W, 90): cv2.line(a, (x, 0), (x, H), (60, 30, 80), 1)
    return a


VAULT, LAB, DUSK, SPACE, WARE, NIGHT, TWIST = vault_bg(), lab_bg(), dusk_bg(), space_bg(), warehouse_bg(), night_bg(), twist_bg()
RAIN = [(random.Random(i).uniform(60, 1020), random.Random(i + 70).uniform(-400, 1900), random.Random(i + 9).uniform(-60, 60),
         random.Random(i + 3).uniform(0.7, 1.3)) for i in range(34)]
STREAK = [(random.Random(i).uniform(80, 1000), random.Random(i + 50).uniform(0, H), random.Random(i + 9).uniform(80, 240)) for i in range(30)]


def fmt_alt(m):
    return f'{m:,.0f} m' if m < 1000 else (f'{m / 1000:.1f} km' if m < 10000 else f'{m / 1000:,.0f} km')


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:  # hook: a billion dollars... in $1 bills
        f = VAULT.copy()
        for x, y0, a0, sp in RAIN:
            y = (y0 + g * 520 * sp) % 2300 - 300
            bill(f, x, y, 170 * sp, 74 * sp, a0 + g * 90 * sp)
        tb, te = wt('billion'), we('dollars')
        u = ease((g - tb + 0.1) / max(0.3, te - tb))
        val = int(10 ** (9 * u)) if u < 1 else 1_000_000_000
        val = max(1, val)
        big(f, f'${val:,}', 700, 1.0, 112 if val >= 1e8 else 140, YEL if u >= 1 else (255, 255, 255))
        to = wt('one')
        if g > to - 0.1:
            a = clamp((g - to + 0.1) * 4)
            bill(f, W / 2, 960, 560 * (0.8 + 0.2 * eo(a)), 240 * (0.8 + 0.2 * eo(a)), 0, detail=True)
            small(f, 'ONLY $1 BILLS', W / 2, 1540, 70, a=a, col=YEL)
        f = zoom(f, 1.0 + 0.04 * l)
        kicker(f)
    elif si == 1:  # one bill: ~1 gram, ~0.11 mm thick
        f = LAB.copy()
        tg, tt = wt('gram'), wt('tenth')
        squash = ease((g - tt + 0.2) / 0.6)
        h = 300 * (1 - squash) + 8 * squash
        bill(f, W / 2, 640, 760, h, 0, detail=h > 120)
        if squash > 0.5:
            label_line(f, W / 2 - 120, 640, 290, 800, '~0.11 mm THICK', alpha=clamp((squash - 0.5) * 3), size=44)
        if g > tg - 0.15:
            a = clamp((g - tg + 0.15) * 4)
            big(f, '~1 g', 1000, a, 150, YEL, sc=1.15 - 0.15 * eo(a))
        if g > tt:
            big(f, '0.11 mm', 1520, clamp((g - tt) * 4), 140, YEL)
            small(f, '(ROUGHLY: 14.5 MILLION BILLS = 1 MILE)', W / 2, 1640, 32, a=clamp((g - tt - 0.3) * 3), col=(200, 220, 255))
        kicker(f)
    elif si == 2:  # $1,000,000 = ~110 m, taller than the Statue of Liberty
        f = DUSK.copy()
        ground = int(H * 0.82)
        tm, tme = wt('million'), wt('meters')
        u = ease((g - tm) / max(0.4, tme + 0.3 - tm))
        px_per_m = 8.2
        stack(f, 360, ground - 110 * px_per_m * u, ground, 120, phase=g * 40)
        ts = wt('taller')
        sa = ease((g - ts + 0.3) / 0.5)
        if sa > 0:
            statue(f, 740, ground + (1 - sa) * 400, 93 * px_per_m)
            small(f, 'STATUE OF LIBERTY ~93 m', 740, ground - 93 * px_per_m - 70, 36, a=sa)
        big(f, f'{int(110 * u)} m', ground - 110 * px_per_m * u - 80, clamp((g - tm) * 4), 96, YEL, cx=360)
        small(f, '$1,000,000', 360, 440, 56, a=clamp((g - CUTS[2]) * 4), col=MINT)
        kicker(f)
    elif si == 3:  # keep going: past the tallest building, past the planes (log camera)
        t0, t1 = CUTS[3], CUTS[4]
        k = clamp((g - t0) / (t1 - t0))
        cam = 10 ** (2.04 + (4.08 - 2.04) * ease(k))  # 110 m -> ~12 km at the top of the stack
        f = vgrad(W, H, [(0, (int(60 - 40 * k), int(110 - 70 * k), int(200 - 120 * k))), (1, (150, 190, 235))])
        KPX = 820
        def sy(alt): return 760 - (math.log10(max(alt, 1)) - math.log10(cam)) * KPX
        gy = sy(1)
        if gy < H + 50:
            cv2.rectangle(f, (0, int(gy)), (W, H), (30, 34, 46), -1)
        # tower: draw on a log axis as a tapered silhouette from ground to 828 m
        tt = wt('tallest')
        if g > tt - 0.6:
            top = sy(828); bot = min(H + 10, sy(1))
            if top < H:
                cv2.fillPoly(f, [np.int32([P(800 - 70, bot), P(800 + 70, bot), P(800 + 8, top + 30), P(800, top), P(800 - 8, top + 30)])], (52, 60, 82), cv2.LINE_AA)
                if top > 380: small(f, 'TALLEST BUILDING 828 m', 800, top - 40, 34)
        tp = wt('planes')
        y_pl = sy(10500)
        if -100 < y_pl < H + 100 and g > tp - 1.0:
            plane(f, 820 - (g - tp) * 160, y_pl, 90)
            if g > tp - 0.2: small(f, 'PLANES ~10 km', 820, y_pl + 90, 36, a=clamp((g - tp + 0.2) * 4))
        stack(f, 380, -20, H + 20, 120, phase=g * (300 + 1200 * k))
        for x, y0, ln in STREAK:
            yy = (y0 + g * 1800 * (0.3 + k)) % H
            cv2.line(f, P(x, yy), P(x, yy + ln), (230, 240, 255), 2, cv2.LINE_AA)
        big(f, fmt_alt(cam), 520, 1.0, 120, YEL)
        small(f, 'HEIGHT OF THE STACK', W / 2, 620, 36)
        f = shake(f, g, 3 + 3 * k)
        kicker(f)
    elif si == 4:  # one billion: ~110 km, past the edge of space
        f = SPACE.copy()
        ta, th, tsp = CUTS[4], we('high'), wt('space')
        u = ease((g - ta) / max(0.6, th - ta))
        alt = 12 + (110 - 12) * u
        KL = 720  # y of the 100 km line
        y_top = 1700 - (KL - 1700) * -1 * (alt / 100)  # linear: 0 km at y=1700, 100 km at y=KL
        y_top = 1700 - (1700 - KL) * alt / 100
        dashed(f, KL, (255, 120, 120), 4)
        small(f, 'EDGE OF SPACE ~100 km', 780, KL - 40, 34, col=(255, 160, 160))
        small(f, '(KARMAN LINE)', 780, KL + 36, 28, col=(255, 160, 160))
        stack(f, 300, y_top, H + 20, 110, phase=g * 120)
        big(f, f'{alt:.0f} km', 520, 1.0, 130, YEL if alt >= 100 else (255, 255, 255))
        small(f, '$1,000,000,000', W / 2, 1530, 56, a=clamp((g - wt('billion', 2)) * 4), col=MINT)
        put_text(f, 'Illustration, not to scale', W / 2, 1880, 30, alpha=0.85, weight=500, path=DMS, fill=(235, 235, 240), shadow=True)
        flash(f, 0.5 * clamp(1 - abs(g - tsp) * 6))
        f = shake(f, g, 16 * clamp(1 - abs(g - tsp - 0.05) * 3))
        kicker(f)
    elif si == 5:  # it weighs ~1,000 tonnes
        f = WARE.copy()
        tth = wt('thousand')
        floor = int(H * 0.72)
        drop = eo((g - CUTS[5]) / 0.35)
        yb = floor - 60 - (1 - drop) * 700
        # scale platform + pallet of bill bricks
        cv2.rectangle(f, (180, floor - 60), (900, floor), (90, 96, 110), -1)
        for r in range(4):
            for c in range(5):
                bill(f, 260 + c * 140, yb - 50 - r * 72, 130, 64, 0)
        if g > tth - 0.1:  # cracks in the floor
            rr = random.Random(11); a = clamp((g - tth + 0.1) * 5)
            for i in range(7):
                x0 = 200 + i * 105; pts = [P(x0, floor)]
                for s in range(4): pts.append(P(pts[-1][0] + rr.randint(-50, 50), pts[-1][1] + rr.randint(30, 70)))
                alpha_draw(f, a, lambda o: cv2.polylines(o, [np.int32(pts)], False, (20, 18, 20), 6, cv2.LINE_AA))
            big(f, '~1,000 TONNES', 520, a, 124, YEL, sc=1.15 - 0.15 * eo(a))
            for i in range(10):
                car_icon(f, 120 + i * 94, 1620, 34, (200, 210, 230))
            small(f, 'LIKE ~700 CARS (ROUGHLY)', W / 2, 1720, 44, a=a)
        flash(f, 0.5 * clamp(1 - abs(g - tth) * 6))
        f = shake(f, g, 18 * clamp(1 - abs(g - tth - 0.05) * 3))
        kicker(f)
    elif si == 6:  # counting one bill a second: ~32 years
        f = NIGHT.copy()
        cx, cy, R = W / 2, 720, 260
        cv2.circle(f, P(cx, cy), R, (240, 236, 250), -1, cv2.LINE_AA)
        cv2.circle(f, P(cx, cy), R, (40, 30, 70), 12, cv2.LINE_AA)
        for k in range(12):
            a = math.radians(k * 30)
            cv2.line(f, P(cx + math.cos(a) * R * 0.82, cy + math.sin(a) * R * 0.82), P(cx + math.cos(a) * R * 0.94, cy + math.sin(a) * R * 0.94), (40, 30, 70), 8, cv2.LINE_AA)
        ty = wt('years')
        sp = 1 + 40 * ease((g - wt('non-stop') + 0.3) / 1.2)
        ang = -math.pi / 2 + (g - CUTS[6]) * 2 * math.pi * sp * 0.35
        cv2.line(f, P(cx, cy), P(cx + math.cos(ang) * R * 0.8, cy + math.sin(ang) * R * 0.8), RED, 8, cv2.LINE_AA)
        cv2.line(f, P(cx, cy), P(cx + math.cos(ang / 12) * R * 0.5, cy + math.sin(ang / 12) * R * 0.5), (40, 30, 70), 14, cv2.LINE_AA)
        cv2.circle(f, P(cx, cy), 16, (40, 30, 70), -1, cv2.LINE_AA)
        u = ease((g - wt('almost')) / max(0.4, ty + 0.2 - wt('almost')))
        if g < wt('almost'):
            n = int(max(0, g - wt('one', 3)) * 1.0) + 1
            small(f, f'BILL #{n:,}', W / 2, 1080, 56, col=MINT)
        else:
            big(f, f'{31.7 * u:.1f} YEARS', 1520, 1.0, 120, YEL if u >= 1 else (255, 255, 255))
            small(f, 'ONE BILL A SECOND, NONSTOP', W / 2, 1630, 38, a=clamp((g - wt('almost')) * 3))
        small(f, '1 BILL / SECOND', W / 2, 1080, 46, a=clamp(1 - (g - wt('almost') + 0.3) * 4) if g > wt('almost') - 0.3 else 0)
        flash(f, 0.35 * clamp(1 - abs(g - ty) * 6))
        f = shake(f, g, 10 * clamp(1 - abs(g - ty - 0.05) * 3))
        kicker(f)
    elif si == 7:  # twist: in $100 bills only ~10 tonnes and ~1.1 km, still taller than the tallest building
        f = TWIST.copy()
        ground = 1720
        th = wt('hundred'); tsl = wt('still'); tton = wt('10')
        s = ease((g - th) / 0.7)
        hpx = (1 - s) * 2600 + s * 1.1 * 1080  # shrink from off-screen to 1.1 km at ~1080 px/km
        stack(f, 330, ground - hpx, ground, 130, phase=g * 30)
        if s > 0.95:
            big(f, '~1.1 km', ground - hpx - 70, 1.0, 88, YEL, cx=330)
        tw = ease((g - tsl + 0.3) / 0.5)
        if tw > 0:
            tower(f, 760, ground + (1 - tw) * 900, 0.828 * 1080)
            small(f, 'TALLEST BUILDING 828 m', 760, ground - 0.828 * 1080 - 50 + (1 - tw) * 900, 34, a=tw)
        cv2.rectangle(f, (0, ground), (W, H), (26, 12, 40), -1)
        a = clamp((g - CUTS[7]) * 4)
        if g < th + 0.4:
            big(f, '÷ 100', 820, a, 170, YEL, sc=1.2 - 0.2 * eo(a))
        small(f, 'IN $100 BILLS', W / 2, 1790, 52, a=a, col=MINT)
        if g > tton - 0.1:
            small(f, 'ONLY ~10 TONNES', W / 2, 1870, 44, a=clamp((g - tton + 0.1) * 4), col=YEL)
        flash(f, 0.35 * clamp(1 - abs(g - CUTS[7] - 0.05) * 6))
        kicker(f)
    else:  # ending: stack it to space... or spend it? two pills
        f = SPACE.copy()
        stack(f, 300, 760, H + 20, 110, phase=g * 40)
        dashed(f, 720, (255, 120, 120), 4)
        for x, y0, a0, sp in RAIN[:14]:
            y = (y0 + g * 300 * sp) % 2300 - 300
            bill(f, 560 + (x - 540) * 0.45, y, 120 * sp, 52 * sp, a0 + g * 60 * sp)
        tq = wt('Would')
        u1 = clamp((g - tq) / 0.3); u2 = clamp((g - wt('spend') + 0.2) / 0.3)
        for x, txt, col, u in ((280, 'STACK IT', (40, 150, 90), u1), (800, 'SPEND IT', (200, 60, 60), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 210, 1790), (x + 210, 1890), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1840, 58, alpha=u, weight=900, shadow=False)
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
