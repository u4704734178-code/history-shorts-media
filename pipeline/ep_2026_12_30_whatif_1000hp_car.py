"""WHAT IF example #2 (2026-12-30): What if you put a 1,000 hp engine in your everyday car?
Voice: Cartesia sonic-3.5 "Kyle" at speed 1.2, pauses tightened (tighten_voice.py) + atempo 1.06.
Usage: python3 ep_2026_12_30_whatif_1000hp_car.py <workdir> stills t... | scene i | cuts
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
WORDS = load_words(os.path.join(WD, 'words.json'))
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
YEL = (255, 214, 64); RED = (255, 64, 52)
KEY = {'THOUSAND', '150', 'Veyron', 'NOTHING', 'smoke', 'gearbox', 'SNAP', '250', 'MPH', '120', '10', 'MINUTES', 'work', 'WHAT', 'IF'}


def wt(word, n=1):
    k = 0
    for t, a, b in WORDS:
        if t.strip('.,!?…').lower() == word.lower():
            k += 1
            if k == n: return a
    raise KeyError(word)


END = WORDS[-1][2] + 0.6
CUTS = [0.0, wt('your', 2) - 0.05, wt('you', 2) - 0.05, wt('Then') - 0.05, wt('But') - 0.05, wt('and', 2) - 0.05, wt('So') - 0.05, END]


def kicker(f, a=1.0):
    put_text(f, 'WHAT IF?', W / 2, 300, 58, alpha=a, weight=900, fill=YEL, stroke=4, stroke_fill=(20, 16, 0))


def big(f, txt, cy, a=1.0, size=150, col=(255, 255, 255), sc=1.0):
    put_text(f, txt, W / 2, cy, size, alpha=a, scale=sc, weight=900, fill=col, stroke=6, stroke_fill=(10, 10, 14))


def flash(f, a, col=(255, 255, 255)):
    if a > 0: cv2.addWeighted(f, 1 - a, np.full_like(f, col), a, 0, f)


def shake(f, t, amp):
    if amp <= 0.2: return f
    M = np.float32([[1.03, 0, -W * 0.015 + math.sin(t * 61) * amp], [0, 1.03, -H * 0.015 + math.cos(t * 47) * amp]])
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


# ---------------- car (generic, no brand) ----------------
@functools.lru_cache(None)
def car_sprite(scale=1.0, col=(200, 40, 46)):
    s = scale
    w, h = int(760 * s), int(300 * s)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    body = [(20, 210), (40, 150), (160, 128), (260, 60), (470, 52), (590, 120), (720, 140), (745, 175), (740, 215), (20, 215)]
    body = [(x * s, y * s) for x, y in body]
    d.polygon(body, fill=col + (255,))
    d.polygon([(x, y + 8 * s) for x, y in body[:3]] + [(745 * s, 215 * s), (20 * s, 215 * s)], fill=tuple(int(c * 0.78) for c in col) + (255,))
    d.polygon([(285 * s, 72 * s), (360 * s, 72 * s), (360 * s, 128 * s), (200 * s, 128 * s)], fill=(30, 40, 60, 255))
    d.polygon([(375 * s, 72 * s), (462 * s, 70 * s), (560 * s, 128 * s), (375 * s, 128 * s)], fill=(30, 40, 60, 255))
    d.line([(285 * s, 80 * s), (330 * s, 80 * s)], fill=(140, 170, 210, 255), width=int(6 * s))
    d.rectangle((40 * s, 168 * s, 735 * s, 174 * s), fill=tuple(int(c * 0.6) for c in col) + (255,))
    d.ellipse((700 * s, 150 * s, 742 * s, 172 * s), fill=(255, 240, 200, 255))
    d.rectangle((20 * s, 150 * s, 42 * s, 172 * s), fill=(220, 30, 30, 255))
    for cx in (175, 600):  # wheel arches
        d.ellipse(((cx - 78) * s, (175 - 78) * s, (cx + 78) * s, (175 + 78) * s), fill=(14, 14, 18, 255))
    return np.array(im), [(175 * s, 205 * s), (600 * s, 205 * s)]


def wheel(f, x, y, r, ang):
    cv2.circle(f, (int(x), int(y)), int(r), (18, 18, 22), -1, cv2.LINE_AA)
    cv2.circle(f, (int(x), int(y)), int(r * 0.62), (150, 156, 166), -1, cv2.LINE_AA)
    for k in range(5):
        a = ang + k * 2 * math.pi / 5
        cv2.line(f, (int(x), int(y)), (int(x + math.cos(a) * r * 0.58), int(y + math.sin(a) * r * 0.58)), (70, 74, 82), max(3, int(r * 0.12)), cv2.LINE_AA)
    cv2.circle(f, (int(x), int(y)), int(r * 0.16), (60, 62, 70), -1, cv2.LINE_AA)


def draw_car(f, x, y, scale, wheel_ang, col=(200, 40, 46), blur_wheels=False):
    spr, wh = car_sprite(scale, col)
    blend(f, spr, x, y)
    for wx, wy in wh:
        wheel(f, x + wx, y + wy - 30 * scale, 70 * scale, wheel_ang)
        if blur_wheels:
            ov = f.copy(); cv2.circle(ov, (int(x + wx), int(y + wy - 30 * scale)), int(66 * scale), (90, 92, 100), -1, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.45, f, 0.55, 0, f)


# ---------------- backgrounds ----------------
def garage_bg():
    a = vgrad(W, H, [(0, (18, 20, 26)), (0.62, (40, 42, 50)), (0.63, (30, 30, 34)), (1, (12, 12, 16))])
    n = noise_tex(W, H, 30, 4)[..., None]
    a = np.clip(a * (0.85 + 0.3 * n), 0, 255).astype(np.uint8)
    for x in (250, 830):
        add_glow(a, x, 260, 260, (255, 240, 210), 0.5)
        cv2.line(a, (x - 90, 250), (x + 90, 250), (240, 240, 230), 10, cv2.LINE_AA)
    for k in range(6):
        cv2.line(a, (0, 560 + k * 70), (W, 560 + k * 70), (34, 36, 42), 2)
    return a


def road_bg(sunset=True):
    if sunset:
        a = vgrad(W, H, [(0, (30, 24, 70)), (0.3, (190, 80, 90)), (0.45, (255, 170, 90)), (0.5, (60, 50, 70)), (1, (60, 50, 70))])
    else:
        a = vgrad(W, H, [(0, (40, 90, 170)), (0.5, (170, 200, 230)), (1, (170, 200, 230))])
    rr = random.Random(5)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); D = ImageDraw.Draw(L)
    x = 0
    while x < W:
        bw = rr.randint(60, 140); bh = rr.randint(120, 380)
        D.rectangle((x, 960 - bh, x + bw, 960), fill=(30, 26, 44, 255))
        for wy in range(960 - bh + 20, 950, 34):
            for wx in range(x + 10, x + bw - 14, 26):
                if rr.random() < 0.35: D.rectangle((wx, wy, wx + 10, wy + 14), fill=(255, 210, 130, 255))
        x += bw + rr.randint(4, 20)
    a = blend(a, np.array(L.filter(ImageFilter.GaussianBlur(2))))
    a[960:] = vgrad(W, H - 960, [(0, (52, 52, 60)), (1, (24, 24, 30))])
    cv2.rectangle(a, (0, 960), (W, 975), (90, 90, 100), -1)
    return a


GARAGE = garage_bg()
ROAD = road_bg()


def lane(f, t, speed, y=1660):
    off = (t * speed) % 260
    for k in range(-1, 6):
        x = int(k * 260 - off)
        cv2.rectangle(f, (x, y), (x + 140, y + 16), (230, 230, 210), -1, cv2.LINE_AA)


def speed_lines(f, t, n=40, speed=3000, a=0.5, seed=3):
    rr = random.Random(seed)
    for i in range(n):
        y = rr.randrange(300, 1700); ln = rr.randint(80, 240)
        x = W - ((rr.random() * W * 2 + speed * t) % (W + 400)) + 200
        ov = f.copy(); cv2.line(ov, (int(x), y), (int(x + ln), y), (240, 240, 255), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, a, f, 1 - a, 0, f)


SMOKE = [(random.Random(i).random(), random.Random(i + 40).random()) for i in range(40)]


def smoke(f, x, y, t, amount):
    for i, (p, q) in enumerate(SMOKE):
        life = (t * 0.9 + p) % 1.0
        r = int((40 + 260 * life) * (0.6 + 0.6 * q))
        sx = x - life * (200 + 500 * q) + 40 * math.sin(i)
        sy = y - life * (150 + 250 * q)
        spr = bokeh_sprite(min(r, 300), (210, 210, 215), soft=1.0)
        blend(f, spr, sx - spr.shape[1] / 2, sy - spr.shape[0] / 2, 0.45 * amount * (1 - life))


def gauge(f, cx, cy, r, val, vmax, label, unit, col=(255, 255, 255), redline=None):
    cv2.circle(f, (cx, cy), r, (16, 18, 24), -1, cv2.LINE_AA)
    cv2.circle(f, (cx, cy), r, (200, 200, 210), 6, cv2.LINE_AA)
    a0, a1 = math.radians(135), math.radians(405)
    for k in range(0, 11):
        a = a0 + (a1 - a0) * k / 10
        c = RED if redline and k / 10 * vmax >= redline else (220, 220, 230)
        cv2.line(f, (int(cx + math.cos(a) * r * 0.78), int(cy + math.sin(a) * r * 0.78)), (int(cx + math.cos(a) * r * 0.92), int(cy + math.sin(a) * r * 0.92)), c, 6, cv2.LINE_AA)
    a = a0 + (a1 - a0) * clamp(val / vmax)
    cv2.line(f, (cx, cy), (int(cx + math.cos(a) * r * 0.82), int(cy + math.sin(a) * r * 0.82)), RED, 10, cv2.LINE_AA)
    cv2.circle(f, (cx, cy), 18, (230, 230, 230), -1, cv2.LINE_AA)
    put_text(f, label, cx, cy + r * 0.45, 64, weight=900, fill=col, stroke=4, stroke_fill=(0, 0, 0))
    put_text(f, unit, cx, cy + r * 0.66, 32, weight=700, path=DMS)


def crack(f, x, y, s, t, seed=1):
    rr = random.Random(seed)
    for k in range(7):
        ang = rr.uniform(0, 6.28); ln = rr.uniform(40, 120) * s
        px, py = x, y
        for j in range(4):
            nx = px + math.cos(ang) * ln / 4 + rr.uniform(-10, 10); ny = py + math.sin(ang) * ln / 4 + rr.uniform(-10, 10)
            cv2.line(f, (int(px), int(py)), (int(nx), int(ny)), (255, 240, 200), 5, cv2.LINE_AA)
            px, py = nx, ny
    add_glow(f, x, y, 60 * s, (255, 120, 40), 1.0)


# ---------------- scenes ----------------
def draw(si, g, l):
    if si == 0:
        f = GARAGE.copy()
        draw_car(f, 160, 1400, 1.0, 0)
        q = ease(l / 1.6)
        ey = -300 + 1580 * q
        cv2.rectangle(f, (380, int(ey)), (640, int(ey) + 170), (70, 74, 84), -1, cv2.LINE_AA)
        for k in range(5): cv2.rectangle(f, (395 + k * 48, int(ey) - 30), (425 + k * 48, int(ey)), (110, 114, 124), -1)
        cv2.line(f, (510, 0), (510, int(ey) - 30), (40, 40, 44), 6, cv2.LINE_AA)
        if 1.4 < l < 1.9:
            for k in range(14):
                ang = random.Random(k).uniform(-2.8, -0.3); ln = 60 + 120 * (l - 1.4) * 3
                cv2.line(f, (510, 1450), (int(510 + math.cos(ang) * ln), int(1450 + math.sin(ang) * ln)), (255, 220, 120), 4, cv2.LINE_AA)
            flash(f, 0.3 * (1 - (l - 1.4) * 2))
        hp = int(1000 * ease((l - wt('THOUSAND')) / 0.6)) if l > wt('THOUSAND') else 0
        if hp: big(f, f'{hp:,} HP', 560, 1.0, 170, YEL)
        kicker(f)
        f = shake(f, g, 8 * clamp(1 - abs(l - 1.6) * 4))
    elif si == 1:
        f = GARAGE.copy()
        cv2.addWeighted(f, 0.6, np.zeros_like(f), 0.4, 0, f)
        q1 = ease((g - wt('150')) / 0.5); q2 = ease((g - wt('Now')) / 0.9)
        base_y = 1720
        for x, val, lab, col, q in ((300, 150, 'YOUR CAR', (180, 190, 210), q1), (780, 1000, 'NOW', YEL, q2)):
            h = int(val / 1000 * 1000 * q)
            cv2.rectangle(f, (x - 120, base_y - h), (x + 120, base_y), col, -1, cv2.LINE_AA)
            put_text(f, f'{int(val * q):,} HP', x, base_y - h - 60, 64, weight=900, fill=(255, 255, 255), stroke=4, stroke_fill=(0, 0, 0), alpha=clamp(q * 3))
            put_text(f, lab, x, base_y + 50, 40, weight=800, path=DMS, alpha=clamp(q * 3))
        if g > wt('Bugatti'):
            put_text(f, '= BUGATTI VEYRON', 780, 420, 50, alpha=clamp((g - wt('Bugatti')) * 4), weight=900, fill=YEL, stroke=4, stroke_fill=(20, 16, 0))
        kicker(f)
    elif si == 2:
        f = ROAD.copy()
        lane(f, g, 40)
        sp = clamp((g - wt('floor')) / 0.3)
        ang = g * 45 * sp
        draw_car(f, 170, 1380, 1.0, ang, blur_wheels=sp > 0.5)
        smoke(f, 230, 1580, g, sp)
        if g > wt('smoke'): smoke(f, 300, 1550, g + 0.37, 1.0)
        gauge(f, 540, 560, 210, 0, 200, '0', 'MPH')
        if g > wt('NOTHING'):
            put_text(f, 'TRACTION: ZERO', W / 2, 860, 58, alpha=clamp((g - wt('NOTHING')) * 4), weight=900, fill=RED, stroke=4, stroke_fill=(30, 0, 0))
        f = shake(f, g, 5 * sp)
    elif si == 3:
        f = vgrad(W, H, [(0, (14, 18, 30)), (1, (30, 36, 56))])
        tag_not_to_scale(f)
        y = 1000
        parts = [('ENGINE', 90, 280, (110, 116, 130)), ('GEARBOX', 300, 450, (90, 96, 110)), ('DRIVESHAFT', 470, 700, (130, 134, 146)), ('AXLE', 720, 860, (150, 150, 160))]
        tg, ta = wt('gearbox'), wt('SNAP')
        for name, x0, x1, col in parts:
            h = 150 if name in ('ENGINE', 'GEARBOX') else 50
            c = col
            if name == 'GEARBOX' and g > tg: c = RED if int(g * 8) % 2 else (200, 60, 50)
            off = 0
            if name == 'AXLE' and g > ta: off = int(min(120, (g - ta) * 600))
            cv2.rectangle(f, (x0 + off, y - h // 2 + off // 3), (x1 + off, y + h // 2 + off // 3), c, -1, cv2.LINE_AA)
            put_text(f, name, (x0 + x1) / 2 + off, y + h / 2 + 50, 32, weight=800, path=DMS)
        cv2.circle(f, (920, 1000), 80, (24, 24, 28), -1, cv2.LINE_AA)
        if g > tg: crack(f, 375, 1000, 1.0, g, 2)
        if g > ta: crack(f, 720, 1000, 1.4, g, 5)
        put_text(f, '1,000 HP →', 230, 820, 46, weight=900, fill=YEL)
        f = shake(f, g, 14 * clamp(1 - abs(g - ta) * 3) + 6 * clamp(1 - abs(g - tg) * 3))
        flash(f, 0.5 * clamp(1 - abs(g - ta) * 6))
    elif si == 4:
        f = ROAD.copy()
        lane(f, g, 2600)
        speed_lines(f, g, a=0.55)
        draw_car(f, 170, 1380, 1.0, g * 60, blur_wheels=True)
        t250 = wt('250')
        v = 250 * ease((g - wt('push')) / max(0.3, t250 + 0.6 - wt('push')))
        gauge(f, 540, 560, 210, v, 280, f'{int(v)}', 'MPH', redline=120)
        tt = wt('tires', 2)
        if g > tt:
            u = clamp((g - tt) * 4)
            blink = 0.6 + 0.4 * (int(g * 6) % 2)
            ov = f.copy(); cv2.circle(ov, (345, 1555), 95, RED, 8, cv2.LINE_AA); cv2.addWeighted(ov, u * blink, f, 1 - u * blink, 0, f)
            put_text(f, 'TIRES RATED ~120 MPH', W / 2, 870, 54, alpha=u, weight=900, fill=RED, stroke=4, stroke_fill=(30, 0, 0))
        f = shake(f, g, 4)
    elif si == 5:
        f = GARAGE.copy()
        cv2.addWeighted(f, 0.55, np.zeros_like(f), 0.45, 0, f)
        q = ease((g - wt('empty')) / 2.2) if g > wt('empty') else 0
        gauge(f, 540, 1000, 300, (1 - q) * 100, 100, 'F' if q < 0.5 else 'E', 'FUEL', col=(255, 255, 255) if q < 0.8 else RED)
        mins = 10 * (1 - q)
        big(f, f'{int(mins):02d}:{int((mins % 1) * 60):02d}', 520, 1.0, 140, YEL)
        put_text(f, 'FULL THROTTLE', W / 2, 640, 44, weight=800, path=DMS)
        kicker(f)
    else:
        f = ROAD.copy()
        lane(f, g, 900)
        draw_car(f, 170, 1380, 1.0, g * 20)
        tq = wt('would')
        u1 = clamp((g - tq) / 0.3); u2 = clamp((g - tq - 0.15) / 0.3)
        for x, txt, col, u in ((390, 'YES', (40, 160, 90), u1), (690, 'NO', (200, 60, 60), u2)):
            if u > 0:
                ov = f.copy(); cv2.rectangle(ov, (x - 120, 1700), (x + 120, 1800), col, -1, cv2.LINE_AA)
                cv2.addWeighted(ov, u, f, 1 - u, 0, f)
                put_text(f, txt, x, 1750, 56, alpha=u, weight=900, shadow=False)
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
