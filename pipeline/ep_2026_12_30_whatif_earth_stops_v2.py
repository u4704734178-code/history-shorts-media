"""WHAT IF #1 v2 (faster cut + Rime "walnut" voice at speed 1.12, 2026-12-30): What if Earth stopped spinning for just two minutes?
Fast-paced cinematic style: procedural rotating planet (sphere remap of a generated texture),
speed counters, motion streaks, shock waves, cutaway wave, word-by-word captions with key words
highlighted. Usage: python3 ep_2026_12_30_whatif_earth_stops.py <workdir> stills t... | scene i
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
TEMPO = 1.0
WORDS = load_words(os.path.join(WD, 'words.json'), tempo=TEMPO)
CHUNKS = chunk_words(WORDS, max_words=3, max_chars=15)
T = lambda ms: ms / 1000.0 / TEMPO
CUTS = [0.0, T(2400), T(8950), T(11300), T(17700), T(22400), T(25500), T(28700), T(32300), T(36100)]
KEY = {'1,000', 'miles', 'brakes.', 'stops.', "don't!", 'sound', 'surge', '30', 'miles.', 'other', 'North', 'Pole,', 'WHAT', 'IF,', 'hide?'}
YEL = (255, 214, 64)

# ---------------- planet texture (equirectangular) ----------------
def fbm(w, h, seed, octaves=6):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp = 1.0; tot = 0
    for o in range(octaves):
        gh, gw = 4 * 2 ** o, 8 * 2 ** o
        g = rng.random((gh, gw + 1)).astype(np.float32)
        g[:, -1] = g[:, 0]  # wrap
        acc += cv2.resize(g, (w + w // gw, h), interpolation=cv2.INTER_CUBIC)[:, :w] * amp
        tot += amp; amp *= 0.5
    return acc / tot


TW, TH = 2048, 1024
_n = fbm(TW, TH, 11); _m = fbm(TW, TH, 12, 5); _c = fbm(TW, TH, 13, 6)
lat = np.linspace(90, -90, TH)[:, None] * np.ones((1, TW))
land = _n > 0.53
tex = np.zeros((TH, TW, 3), np.float32)
depth = np.clip((0.53 - _n) * 6, 0, 1)[..., None]
tex[:] = np.array([40, 120, 175]) * (1 - depth) + np.array([10, 36, 92]) * depth
dry = np.clip((_m - 0.45) * 4, 0, 1)[..., None]
landcol = np.array([58, 118, 64]) * (1 - dry) + np.array([178, 150, 96]) * dry
tex[land] = landcol[land] * (0.85 + 0.3 * _c[land][..., None])
ice = np.abs(lat) > 79 - 5 * _m
tex[ice] = [232, 240, 248]
TEX = np.clip(tex, 0, 255).astype(np.uint8)
CLOUD = np.clip((_c - 0.55) * 4, 0, 1).astype(np.float32)


def sphere(frame, cx, cy, R, rot, tilt=0.35, cloud_rot=None, light=(-0.55, -0.45, 0.7), glow=True):
    R = int(R)
    x0, x1 = max(0, int(cx - R)), min(W, int(cx + R)); y0, y1 = max(0, int(cy - R)), min(H, int(cy + R))
    if x1 <= x0 or y1 <= y0: return
    ys, xs = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    X = (xs - cx) / R; Y = (ys - cy) / R
    r2 = X * X + Y * Y
    m = r2 < 1
    Z = np.sqrt(np.clip(1 - r2, 0, 1))
    ct, st = math.cos(tilt), math.sin(tilt)
    Y2 = Y * ct - Z * st; Z2 = Y * st + Z * ct      # tilt north pole toward the viewer
    la = np.arcsin(np.clip(-Y2, -1, 1))
    lo = np.arctan2(X, Z2) + rot
    u = ((lo / (2 * math.pi)) % 1.0) * TW
    v = (0.5 - la / math.pi) * TH
    img = cv2.remap(TEX, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP).astype(np.float32)
    if cloud_rot is not None:
        uc = (((np.arctan2(X, Z2) + cloud_rot) / (2 * math.pi)) % 1.0) * TW
        cl = cv2.remap(CLOUD, uc.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)[..., None]
        img = img * (1 - cl * 0.8) + 245 * cl * 0.8
    lx, ly, lz = light
    ln = math.sqrt(lx * lx + ly * ly + lz * lz)
    sh = np.clip((X * lx + Y * ly + Z * lz) / ln, 0, 1) * 0.9 + 0.12
    img = img * sh[..., None]
    rim = np.clip((r2 - 0.86) / 0.14, 0, 1)[..., None]
    img = img * (1 - rim * 0.4) + np.array([90, 170, 255]) * rim * 0.4
    reg = frame[y0:y1, x0:x1]
    reg[m] = np.clip(img[m], 0, 255).astype(np.uint8)
    if glow:
        add_glow(frame, cx, cy, R * 1.05, (30, 70, 160), 0.18)


SPACE = vgrad(W, H, [(0, (2, 4, 12)), (1, (6, 10, 26))])
r0 = random.Random(3)
for _ in range(500):
    x, y = r0.randrange(W), r0.randrange(H); b = r0.randint(90, 255)
    cv2.circle(SPACE, (x, y), r0.choice([1, 1, 1, 2]), (b, b, b), -1, cv2.LINE_AA)
add_glow(SPACE, 880, 260, 380, (60, 40, 120), 0.35)


def kicker(f, a=1.0):
    put_text(f, 'WHAT IF?', W / 2, 300, 58, alpha=a, weight=900, fill=YEL, stroke=4, stroke_fill=(20, 16, 0))


def big_num(f, txt, cy, a, size=150, col=(255, 255, 255)):
    put_text(f, txt, W / 2, cy, size, alpha=a, weight=900, fill=col, stroke=6, stroke_fill=(10, 10, 14))


def arrows(f, cx, cy, R, t, direction=1, a=1.0, n=6):
    for i in range(n):
        ph = (t * 1.6 * direction + i / n) % 1.0
        ang = -0.9 + 1.8 * ph
        x = cx + math.sin(ang) * R * 1.08; y = cy - 0.12 * R + math.cos(ang) * R * 0.18
        dx = 50 * direction
        al = a * math.sin(ph * math.pi)
        ov = f.copy()
        cv2.arrowedLine(ov, (int(x - dx / 2), int(y)), (int(x + dx / 2), int(y)), (255, 214, 64), 8, cv2.LINE_AA, tipLength=0.5)
        cv2.addWeighted(ov, al, f, 1 - al, 0, f)


# ---------------- side-view landscape for the chaos scenes ----------------
def land_base():
    a = vgrad(W, H, [(0, (30, 44, 90)), (0.48, (120, 140, 190)), (0.62, (200, 170, 150)), (1, (200, 170, 150))])
    rr = random.Random(7)
    pts = [(0, 1120)]
    x = 0
    while x < W + 80:
        x += rr.randint(60, 140); pts.append((x, 1000 + rr.randint(-80, 40)))
    pts += [(W + 80, H), (0, H)]
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); D = ImageDraw.Draw(L)
    D.polygon(pts, fill=(70, 86, 130, 255))
    a = blend(a, np.array(L.filter(ImageFilter.GaussianBlur(4))))
    a[1180:] = vgrad(W, H - 1180, [(0, (96, 128, 72)), (1, (46, 70, 40))])
    return a


LAND = land_base()
FLY = [(random.Random(i).random(), random.Random(i + 50).choice(['house', 'tree', 'car', 'person', 'box']), random.Random(i + 9).random()) for i in range(14)]


def draw_obj(f, kind, x, y, s, rot):
    col = {'house': (200, 90, 70), 'tree': (40, 110, 60), 'car': (60, 120, 210), 'person': (24, 24, 32), 'box': (170, 130, 80)}[kind]
    w, h = {'house': (150, 120), 'tree': (70, 160), 'car': (160, 70), 'person': (36, 100), 'box': (70, 70)}[kind]
    w, h = w * s, h * s
    c, sn = math.cos(rot), math.sin(rot)
    pts = np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])
    pts = np.array([(x + px * c - py * sn, y + px * sn + py * c) for px, py in pts], np.int32)
    for k in range(1, 5):  # motion streaks behind (to the left)
        ov = f.copy()
        cv2.fillPoly(ov, [pts - np.array([int(k * 40 * s), 0])], col, cv2.LINE_AA)
        cv2.addWeighted(ov, 0.12, f, 0.88, 0, f)
    cv2.fillPoly(f, [pts], col, cv2.LINE_AA)
    if kind == 'house':
        roof = np.array([(x - w * 0.6, y - h / 2), (x + w * 0.6, y - h / 2), (x, y - h)], np.int32)
        cv2.fillPoly(f, [roof], (90, 40, 40), cv2.LINE_AA)


def wind_lines(f, t, speed=2600, n=60, a=0.6, seed=4):
    rr = random.Random(seed)
    for i in range(n):
        y = rr.randrange(200, 1700); ln = rr.randint(80, 260); ph = rr.random() * W * 2
        x = (ph + speed * t) % (W + 400) - 200
        ov = f.copy()
        cv2.line(ov, (int(x - ln), y), (int(x), y), (240, 244, 255), 2, cv2.LINE_AA)
        cv2.addWeighted(ov, a, f, 1 - a, 0, f)


def shake(f, t, amp):
    if amp <= 0: return f
    dx = int(math.sin(t * 61) * amp); dy = int(math.cos(t * 47) * amp)
    M = np.float32([[1.03, 0, -W * 0.015 + dx], [0, 1.03, -H * 0.015 + dy]])
    return cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)


def flash(f, a):
    if a <= 0: return
    cv2.addWeighted(f, 1 - a, np.full_like(f, 255), a, 0, f)


# ---------------- scenes ----------------
def spin_rot(g):
    """planet rotation angle: normal spin, braking at 'hit the brakes', stopped, restart"""
    t_brake, t_stop, t_restart = T(9500), T(10700), T(26400)
    w0 = 0.75
    if g < t_brake: return w0 * g
    a0 = w0 * t_brake
    if g < t_stop:
        u = (g - t_brake) / (t_stop - t_brake)
        return a0 + w0 * (t_stop - t_brake) * (u - u * u / 2)
    a1 = a0 + w0 * (t_stop - t_brake) / 2
    if g < t_restart: return a1
    return a1 + w0 * 0.5 * (g - t_restart) ** 2 / 0.8 if g < t_restart + 0.8 else a1 + w0 * 0.4 + w0 * (g - t_restart - 0.8)


def draw(si, g, l):
    if si == 0:
        f = SPACE.copy()
        R = 430 + 90 * ease(l / 2.4)
        sphere(f, W / 2, 1000, R, spin_rot(g), cloud_rot=spin_rot(g) * 1.15)
        kicker(f, clamp(l * 4))
    elif si == 1:
        f = SPACE.copy()
        u = ease(l / 1.4)
        R = 490 + 900 * u; cy = 1000 + 700 * u
        sphere(f, W / 2, cy, R, spin_rot(g), tilt=0.05 + 0.3 * (1 - u), cloud_rot=spin_rot(g) * 1.15)
        if u > 0.3:
            ov = f.copy(); cv2.line(ov, (0, int(cy - R * 0.05)), (W, int(cy - R * 0.05)), (255, 214, 64), 4, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.6 * u, f, 1 - 0.6 * u, 0, f)
            put_text(f, 'EQUATOR', 170, cy - R * 0.05 - 40, 34, alpha=u, weight=800, path=DMS, fill=YEL)
        tn = T(4800) - CUTS[1]
        q = ease((l - tn) / 0.8)
        if q > 0:
            big_num(f, f'{int(1000 * q):,}', 560, clamp(q * 4), 170)
            put_text(f, 'MPH', W / 2, 680, 50, alpha=clamp(q * 4), weight=800, path=DMS)
        arrows(f, W / 2, cy, R, g, 1, a=u)
        kicker(f)
    elif si == 2:
        f = SPACE.copy()
        sphere(f, W / 2, 1000, 520, spin_rot(g), cloud_rot=spin_rot(g) * 1.15)
        tb = T(9500) - CUTS[2]; ts = T(10700) - CUTS[2]
        spd = 1000 * (1 - clamp((l - tb) / (ts - tb)))
        big_num(f, f'{int(spd):,}', 560, 1.0, 170, col=(255, 255, 255) if spd > 1 else (255, 70, 60))
        put_text(f, 'MPH', W / 2, 680, 50, weight=800, path=DMS)
        if l > ts:
            put_text(f, 'STOPPED', W / 2, 1600, 70, alpha=clamp((l - ts) * 5), weight=900, fill=(255, 70, 60), stroke=5, stroke_fill=(30, 0, 0))
        kicker(f)
        f = shake(f, g, 10 * clamp(1 - abs(l - ts) * 3))
        flash(f, 0.5 * clamp(1 - abs(l - ts) * 6))
    elif si == 3:
        f = LAND.copy()
        wind_lines(f, g, a=0.5)
        for i, (p, kind, r) in enumerate(FLY):
            st = 0.1 + p * 1.0
            if l < st: continue
            x = -200 + (l - st) * (1100 + 800 * r)
            y = 1120 + 160 * r - (l - st) * 40 + 40 * math.sin(i + l * 3)
            draw_obj(f, kind, x % (W + 400) - 200, y, 1.0 + 0.7 * r, (l - st) * (0.6 + 1.5 * r))
        put_text(f, '→  EAST  →', W / 2, 520, 60, alpha=clamp(l * 3), weight=900, fill=YEL, stroke=5, stroke_fill=(20, 16, 0))
        put_text(f, '1,000 MPH', W / 2, 610, 44, alpha=clamp(l * 3), weight=800, path=DMS)
        f = shake(f, g, 6)
    elif si == 4:
        f = LAND.copy()
        wind_lines(f, g, speed=3600, n=90, a=0.6, seed=8)
        tw = T(20800) - CUTS[4]
        if l < tw:  # sonic boom rings
            for k in range(3):
                rr = ((l * 1.4 + k / 3) % 1.0) * 1400
                ov = f.copy(); cv2.ellipse(ov, (-200, 900), (int(rr), int(rr * 0.8)), 0, -60, 60, (255, 255, 255), 10, cv2.LINE_AA)
                aa = 0.7 * (1 - rr / 1400); cv2.addWeighted(ov, aa, f, 1 - aa, 0, f)
            put_text(f, 'FASTER THAN SOUND', W / 2, 520, 62, alpha=clamp(l * 3), weight=900, fill=YEL, stroke=5, stroke_fill=(20, 16, 0))
            put_text(f, 'MACH 1+', W / 2, 610, 46, alpha=clamp(l * 3), weight=800, path=DMS)
        else:
            q = ease((l - tw) / 1.6)
            front = -300 + 1500 * q
            pts = [(-400, H)]
            for x in range(-400, int(front) + 1, 20):
                h = 520 * (1 - ((front - x) / 1400) ** 2) if x < front else 0
                pts.append((x, 1250 - max(0, h) - 40 * math.sin(x * 0.02 + l * 6)))
            pts += [(int(front), 1250), (int(front), H)]
            L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); D = ImageDraw.Draw(L)
            D.polygon(pts, fill=(28, 90, 160, 235))
            D.line(pts[1:-2], fill=(235, 245, 255, 255), width=14)
            blend(f, np.array(L))
            tag_not_to_scale(f)
            put_text(f, 'OCEANS SURGE', W / 2, 520, 66, alpha=clamp((l - tw) * 3), weight=900, fill=YEL, stroke=5, stroke_fill=(20, 16, 0))
        f = shake(f, g, 7)
    elif si == 5:
        a = np.zeros((H, W, 3), np.uint8)
        t2 = fbm(W // 4, H // 4, 21, 5)
        t2 = cv2.resize(t2, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]
        f = np.clip(np.array([70, 110, 60]) * (0.7 + 0.6 * t2) + np.array([60, 40, 20]) * (t2 > 0.62), 0, 255).astype(np.uint8)
        f = cv2.GaussianBlur(f, (0, 0), 2)
        q = ease(l / max(0.1, (CUTS[6] - CUTS[5]) - 0.3))
        x0, y0, x1, y1 = 140, 1500, 940, 820
        n = 30
        for i in range(int(n * q)):
            u = i / n
            cv2.circle(f, (int(x0 + (x1 - x0) * u), int(y0 + (y1 - y0) * u)), 7, (255, 255, 255), -1, cv2.LINE_AA)
        px, py = x0 + (x1 - x0) * q, y0 + (y1 - y0) * q
        add_glow(f, px, py, 40, (255, 200, 60), 1.0)
        cv2.circle(f, (int(px), int(py)), 16, YEL, -1, cv2.LINE_AA)
        mm = int(120 * q)
        big_num(f, f'{mm // 60}:{mm % 60:02d}', 470, 1.0, 120)
        put_text(f, f'{int(34 * q)} MILES', W / 2, 600, 64, weight=900, fill=YEL, stroke=5, stroke_fill=(20, 16, 0))
        tag_not_to_scale(f)
    elif si == 6:
        f = SPACE.copy()
        sphere(f, W / 2, 1000, 520, spin_rot(g), cloud_rot=spin_rot(g) * 1.15)
        tr = T(26400) - CUTS[6]
        if l > tr:
            arrows(f, W / 2, 1000, 520, g, -1, a=clamp((l - tr) * 2))
            put_text(f, '←  WEST  ←', W / 2, 520, 60, alpha=clamp((l - tr) * 3), weight=900, fill=YEL, stroke=5, stroke_fill=(20, 16, 0))
        kicker(f)
        f = shake(f, g, 9 * clamp(1 - abs(l - tr - 0.3) * 2))
        flash(f, 0.45 * clamp(1 - abs(l - tr) * 6))
    elif si == 7:
        f = SPACE.copy()
        u = ease(l / 0.9)
        sphere(f, W / 2, 1050, 560, spin_rot(g) * 0.3, tilt=0.35 + 1.0 * u, cloud_rot=spin_rot(g) * 0.35)
        if u > 0.6:
            pcx, pcy = W / 2, 1050 - 560 * math.cos(0.35 + 1.0 * u)
            add_glow(f, pcx, pcy, 50, (255, 255, 255), 0.9)
            cv2.circle(f, (int(pcx), int(pcy)), 12, (255, 255, 255), -1, cv2.LINE_AA)
            put_text(f, 'NORTH POLE', pcx, pcy - 70, 42, alpha=clamp((u - 0.6) * 4), weight=800, path=DMS)
            put_text(f, '≈ 0 MPH', W / 2, 1540, 110, alpha=clamp((u - 0.6) * 4), weight=900, fill=(120, 255, 160), stroke=6, stroke_fill=(0, 20, 8))
        kicker(f)
    else:
        f = SPACE.copy()
        sphere(f, W / 2, 1000, 500, spin_rot(g), cloud_rot=spin_rot(g) * 1.15)
        kicker(f)
        tq = T(32500) - CUTS[8]
        u = clamp((l - tq) / 0.3)
        if u > 0:
            put_text(f, 'COMMENT YOUR HIDING SPOT', W / 2, 1530, 44, alpha=u, weight=800, path=DMS, fill=YEL)
            y = 1610 + 14 * math.sin(l * 8)
            cv2.arrowedLine(f, (W // 2, int(y)), (W // 2, int(y + 70)), YEL, 10, cv2.LINE_AA, tipLength=0.45)
    return f


def frame(si, g):
    l = g - CUTS[si]
    f = draw(si, g, l)
    if si > 0 and l < 0.1:  # quick cut-flash between scenes (faster pace)
        flash(f, 0.25 * (1 - l / 0.12))
    for txt, a, b in CHUNKS:
        if a - 0.02 <= g < b:
            uu = clamp((g - a) / 0.1)
            hot = any(w.strip('.,!?…') in {k.strip('.,!?…') for k in KEY} for w in txt.split())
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
        print(CUTS)
