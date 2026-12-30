"""Episode 2026-12-30 23:00 — Longyearbyen, Svalbard (Norway): the town where you can't be buried.
First video in the cinematic style (owner reference 2026-12-30). Uses pipeline/cine.py.
Usage: python3 ep_2026_12_30_svalbard.py <workdir> stills t1 t2 ... | scene i | all
"""
import sys, os, math, random
import numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cine import *  # noqa

WD = sys.argv[1]
TEMPO = 1.06
WORDS = load_words(os.path.join(WD, 'words.json'), tempo=TEMPO)
CHUNKS = chunk_words(WORDS)
CUTS = [0.0, 3.6, 10.57, 13.77, 22.64, 29.25, 35.19, 39.62, 50.95]
T_SECRET, T_1918, T_1998, T_VIRUS, T_FLOWN, T_LIVE = 23.7, 27.07, 29.6, 33.1, 37.7, 45.5
rnd = random.Random(5)


def stars(a, n, y1, seed=1):
    r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(BW), r.randrange(int(y1))
        b = r.randint(120, 255)
        cv2.circle(a, (x, y), r.choice([1, 1, 1, 2]), (b, b, min(255, b + 10)), -1, cv2.LINE_AA)


def aurora(a, y0, seed=2, strength=1.0):
    sw, sh = BW // 4, BH // 4
    c = np.zeros((sh, sw), np.float32)
    r = random.Random(seed)
    for band in range(3):
        base_y = (y0 / 4) + band * 18 + r.uniform(-10, 10)
        f1, f2, p1, p2 = r.uniform(0.010, 0.02), r.uniform(0.03, 0.05), r.uniform(0, 6), r.uniform(0, 6)
        amp = r.uniform(25, 45)
        for x in range(sw):
            y = base_y + amp * math.sin(x * f1 + p1) + 9 * math.sin(x * f2 + p2)
            ln = 60 + 40 * math.sin(x * 0.07 + band)
            cv2.line(c, (x, int(y)), (x, int(y - ln)), 0.5, 1)
            cv2.circle(c, (x, int(y)), 2, 1.0, -1)
    c = cv2.GaussianBlur(c, (0, 0), 6)
    c = cv2.resize(c, (BW, BH), interpolation=cv2.INTER_CUBIC)
    green = np.array([70, 255, 170], np.float32)
    purple = np.array([150, 90, 255], np.float32)
    yy = np.linspace(0, 1, BH)[:, None, None]
    tint = green * np.clip((yy * BH - (y0 - 420)) / 420, 0, 1) + purple * (1 - np.clip((yy * BH - (y0 - 420)) / 420, 0, 1))
    a[:] = np.clip(a.astype(np.float32) + c[..., None] * tint * 0.55 * strength, 0, 255).astype(np.uint8)


def mountains(a, y_mid, amp, color, blur, seed, snow=None):
    r = random.Random(seed)
    lay = layer(); d = ImageDraw.Draw(lay)
    pts, x, y = [], -40, y_mid
    while x < BW + 60:
        pts.append((x, y))
        x += r.randint(50, 110); y = y_mid + r.uniform(-amp, amp * 0.4)
    poly = pts + [(BW + 60, BH), (-40, BH)]
    d.polygon(poly, fill=color + (255,))
    if snow:
        for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
            if y1 < y_mid - amp * 0.35:
                d.polygon([(x1, y1), (x1 + (x2 - x1) * 0.45, y1 + 38), (x1 - 30, y1 + 50)], fill=snow + (255,))
    flatten(a, lay, blur)


PAL = [(184, 67, 58), (217, 164, 65), (63, 111, 163), (79, 138, 107), (200, 92, 60), (150, 70, 90), (230, 200, 120)]


def houses(a, y_base, scale, blur, seed, dim=1.0, glows=None):
    r = random.Random(seed)
    lay = layer(); d = ImageDraw.Draw(lay)
    x = r.randint(-40, 30)
    wins = []
    while x < BW + 40:
        w = int(r.randint(120, 175) * scale); h = int(r.randint(140, 220) * scale)
        col = tuple(int(c * dim) for c in r.choice(PAL))
        d.rectangle((x, y_base - h, x + w, y_base), fill=col + (255,))
        for k in range(0, w, int(14 * scale)):  # wooden planks
            d.line((x + k, y_base - h, x + k, y_base), fill=tuple(int(c * 0.86) for c in col) + (255,), width=1)
        rh = int(w * 0.42)
        d.polygon([(x - 8, y_base - h), (x + w / 2, y_base - h - rh), (x + w + 8, y_base - h)], fill=(int(40 * dim), int(36 * dim), int(44 * dim), 255))
        d.polygon([(x - 12, y_base - h + 4), (x + w / 2, y_base - h - rh - 8), (x + w + 12, y_base - h + 4), (x + w / 2, y_base - h - rh + 14)], fill=(236, 242, 250, 255))
        for i in range(2):
            for j in range(2 if h > 170 * scale else 1):
                wx = x + w * (0.22 + 0.4 * i); wy = y_base - h + h * (0.25 + 0.38 * j)
                ww, wh = 26 * scale, 32 * scale
                lit = r.random() < 0.8
                d.rectangle((wx, wy, wx + ww, wy + wh), fill=((255, 205, 125) if lit else (40, 46, 70)) + (255,))
                if lit: wins.append((wx + ww / 2, wy + wh / 2))
        x += w + r.randint(18, 60)
    flatten(a, lay, blur)
    for wx, wy in wins:
        add_glow(a, wx, wy, 30 * scale, (255, 170, 80), 0.55 * dim)
        if glows is not None: glows.append((wx, wy))


def snow_ground(a, y0):
    g = vgrad(BW, BH - y0, [(0, (176, 192, 222)), (1, (108, 124, 160))])
    n = noise_tex(BW, BH - y0, 40, 7)[..., None]
    a[y0:] = np.clip(g.astype(np.float32) * (0.92 + 0.12 * n), 0, 255).astype(np.uint8)


def paint_town():
    a = vgrad(BW, BH, [(0, (4, 8, 22)), (0.25, (10, 22, 54)), (0.45, (30, 50, 96)), (1, (30, 50, 96))])
    stars(a, 300, 850)
    aurora(a, 640)
    mountains(a, 960, 160, (38, 56, 96), 5, 11, snow=(120, 140, 180))
    mountains(a, 1110, 110, (54, 74, 116), 3, 12, snow=(170, 186, 216))
    snow_ground(a, 1250)
    houses(a, 1300, 0.8, 2, 21, dim=0.7)
    houses(a, 1450, 1.35, 0, 22)
    for lx in (260, 760, 1160):  # street lamps
        cv2.line(a, (lx, 1480), (lx, 1190), (20, 22, 30), 7, cv2.LINE_AA)
        add_glow(a, lx, 1188, 70, (255, 190, 110), 0.9)
    for gx in range(80, BW, 150):  # warm light spilling on the snow
        add_glow(a, gx + rnd.randint(-30, 30), 1500, 90, (255, 160, 80), 0.18)
    lay = layer(); d = ImageDraw.Draw(lay)  # near snowbanks, out of focus
    for i in range(7):
        cx = rnd.randint(-100, BW + 100); cy = rnd.randint(1950, 2350)
        d.ellipse((cx - 320, cy - 120, cx + 320, cy + 120), fill=(150, 166, 200, 255))
    flatten(a, lay, 22)
    return a


def paint_globe():
    a = vgrad(BW, BH, [(0, (3, 6, 16)), (1, (10, 18, 42))])
    stars(a, 420, BH, 4)
    cx, cy, R = 648, 1560, 780
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / R
    lx, ly = (xx - (cx - 260)) / R, (yy - (cy - 380)) / R
    shade = np.clip(1.15 - np.sqrt(lx * lx + ly * ly) * 0.85, 0.12, 1.0)
    ocean = np.stack([18 * shade + 4, 60 * shade + 8, 128 * shade + 18], -1)
    m = d < 1
    a[m] = ocean[m].astype(np.uint8)
    rim = np.clip(1 - np.abs(d - 1) * 40, 0, 1)
    a[:] = np.clip(a + rim[..., None] * np.array([70, 150, 255]) * 0.9, 0, 255).astype(np.uint8)
    lay = layer(); dr = ImageDraw.Draw(lay)
    pole = (cx, cy - int(R * 0.80))
    for k, rr in enumerate((90, 200, 330, 470)):  # latitude rings around the pole
        dr.ellipse((pole[0] - rr * 1.25, pole[1] - rr * 0.62 + rr * 0.35, pole[0] + rr * 1.25, pole[1] + rr * 0.62 + rr * 0.35), outline=(120, 170, 230, 90), width=2)
    nt = noise_tex(BW, BH, 18, 3)
    flatten(a, lay, 1)
    # sea ice around the pole, Greenland, Scandinavia, Svalbard (stylised)
    def blob(px, py, rx, ry, col, seed, alpha=255):
        L = layer(); D = ImageDraw.Draw(L); r = random.Random(seed)
        pts = []
        for i in range(28):
            ang = i / 28 * 6.283
            k = 0.75 + 0.35 * r.random()
            pts.append((px + math.cos(ang) * rx * k, py + math.sin(ang) * ry * k))
        D.polygon(pts, fill=col + (alpha,))
        flatten(a, L, 4)
    blob(pole[0], pole[1] + 40, 260, 120, (226, 238, 250), 31, 235)
    blob(250, 1180, 120, 160, (200, 214, 232), 32)         # Greenland
    blob(1040, 1420, 110, 220, (58, 86, 70), 33)           # Scandinavia
    for i, (sx, sy, s) in enumerate([(612, 1078, 46), (660, 1060, 30), (585, 1050, 24), (690, 1092, 20)]):
        blob(sx, sy, s * 1.3, s, (205, 214, 226), 40 + i)  # Svalbard islands
    return a, pole, (630, 1072)


def paint_cemetery():
    a = vgrad(BW, BH, [(0, (10, 18, 44)), (0.45, (40, 60, 108)), (0.62, (96, 116, 160)), (1, (96, 116, 160))])
    stars(a, 160, 700, 6)
    mountains(a, 1120, 170, (54, 72, 112), 7, 51, snow=(150, 168, 204))
    lay = layer(); d = ImageDraw.Draw(lay)
    d.polygon([(-50, 1180), (BW + 50, 1460), (BW + 50, BH), (-50, BH)], fill=(188, 202, 228, 255))
    flatten(a, lay, 1)
    n = noise_tex(BW, BH, 50, 8)[..., None]
    a[1200:] = np.clip(a[1200:].astype(np.float32) * (0.93 + 0.1 * n[1200:]), 0, 255).astype(np.uint8)
    r = random.Random(52)
    crosses = []
    for row, (y, s, bl) in enumerate([(1330, 0.55, 3), (1560, 0.8, 1), (1860, 1.15, 0)]):
        for i in range(5 - row):
            x = 160 + i * (980 / (5 - row)) + r.uniform(-30, 30) + row * 60
            crosses.append((x, y + (x / BW) * 220 * (1 - row * 0.2), s, bl, r.uniform(-0.08, 0.08)))
    for x, y, s, bl, tilt in crosses:
        L = layer(); D = ImageDraw.Draw(L)
        h, w, th = 230 * s, 130 * s, 24 * s
        c, sn = math.cos(tilt), math.sin(tilt)
        def rot(px, py): return (x + px * c - py * sn, y + px * sn + py * c)
        D.polygon([rot(-th / 2, 0), rot(th / 2, 0), rot(th / 2, -h), rot(-th / 2, -h)], fill=(236, 238, 244, 255))
        D.polygon([rot(-w / 2, -h * 0.72), rot(w / 2, -h * 0.72), rot(w / 2, -h * 0.72 - th), rot(-w / 2, -h * 0.72 - th)], fill=(236, 238, 244, 255))
        D.ellipse((x - 70 * s, y - 14 * s, x + 90 * s, y + 18 * s), fill=(120, 136, 172, 150))
        flatten(a, L, bl)
    return a


def paint_permafrost():
    a = vgrad(BW, BH, [(0, (8, 14, 34)), (0.3, (34, 54, 100)), (1, (34, 54, 100))])
    stars(a, 120, 600, 7)
    mountains(a, 640, 120, (46, 64, 104), 5, 61, snow=(140, 160, 196))
    surf = 780
    a[surf:surf + 70] = vgrad(BW, 70, [(0, (232, 240, 250)), (1, (200, 214, 236))])
    act = vgrad(BW, 150, [(0, (104, 76, 54)), (1, (78, 56, 40))])
    n = noise_tex(BW, 150, 10, 2)[..., None]
    a[surf + 70:surf + 220] = np.clip(act * (0.85 + 0.3 * n), 0, 255).astype(np.uint8)
    pf = vgrad(BW, BH - surf - 220, [(0, (150, 196, 228)), (0.5, (86, 136, 190)), (1, (34, 70, 124))])
    n2 = noise_tex(BW, BH - surf - 220, 26, 5)[..., None]
    a[surf + 220:] = np.clip(pf * (0.85 + 0.28 * n2), 0, 255).astype(np.uint8)
    r = random.Random(62)
    for _ in range(900):  # ice crystals
        x, y = r.randrange(BW), r.randrange(surf + 230, BH)
        ln = r.randint(4, 14); ang = r.uniform(0, 3.14)
        cv2.line(a, (x, y), (int(x + math.cos(ang) * ln), int(y + math.sin(ang) * ln)), (220, 240, 255), 1, cv2.LINE_AA)
    for cx in (330, 960):  # crosses on the surface
        cv2.line(a, (cx, surf), (cx, surf - 120), (236, 238, 244), 14, cv2.LINE_AA)
        cv2.line(a, (cx - 40, surf - 88), (cx + 40, surf - 88), (236, 238, 244), 14, cv2.LINE_AA)
    coffins = [(330, 1480), (960, 1520), (645, 1760)]
    for cx, cy in coffins:
        L = layer(); D = ImageDraw.Draw(L)
        pts = [(cx - 70, cy - 190), (cx + 70, cy - 190), (cx + 100, cy - 90), (cx + 70, cy + 190), (cx - 70, cy + 190), (cx - 100, cy - 90)]
        D.polygon(pts, fill=(78, 52, 34, 255), outline=(205, 232, 255, 255))
        D.line(pts + [pts[0]], fill=(214, 238, 255, 255), width=5)
        flatten(a, L, 0)
        add_glow(a, cx, cy, 170, (120, 190, 255), 0.25)
    return a, surf


def paint_1918():
    a = vgrad(BW, BH, [(0, (120, 170, 214)), (0.5, (64, 112, 170)), (1, (24, 52, 100))])
    n = noise_tex(BW, BH, 30, 11)[..., None]
    a[:] = np.clip(a * (0.84 + 0.3 * n), 0, 255).astype(np.uint8)
    r = random.Random(71)
    for _ in range(1400):
        x, y = r.randrange(BW), r.randrange(BH)
        ln = r.randint(4, 16); ang = r.uniform(0, 3.14)
        cv2.line(a, (x, y), (int(x + math.cos(ang) * ln), int(y + math.sin(ang) * ln)), (225, 242, 255), 1, cv2.LINE_AA)
    pos = []
    for i in range(7):  # seven coffins, side by side
        cx = 150 + i * 166; cy = 1240 + (i % 2) * 30
        L = layer(); D = ImageDraw.Draw(L)
        pts = [(cx - 44, cy - 150), (cx + 44, cy - 150), (cx + 62, cy - 70), (cx + 44, cy + 150), (cx - 44, cy + 150), (cx - 62, cy - 70)]
        D.polygon(pts, fill=(74, 50, 32, 255))
        D.line(pts + [pts[0]], fill=(214, 238, 255, 255), width=4)
        flatten(a, L, 0)
        pos.append((cx, cy))
    return a, pos


def paint_1998():
    a = vgrad(BW, BH, [(0, (6, 10, 26)), (0.45, (22, 34, 66)), (1, (22, 34, 66))])
    stars(a, 200, 900, 8)
    aurora(a, 760, seed=9, strength=0.6)
    mountains(a, 1080, 130, (40, 56, 92), 6, 81, snow=(120, 140, 176))
    g = 1260
    snow_ground(a, g)
    pit = (430, g + 10, 870, g + 360)
    a[pit[1]:pit[3], pit[0]:pit[2]] = vgrad(pit[2] - pit[0], pit[3] - pit[1], [(0, (96, 72, 54)), (0.35, (110, 150, 190)), (1, (46, 84, 136))])
    cv2.rectangle(a, (pit[0], pit[1]), (pit[2], pit[3]), (230, 240, 255), 3, cv2.LINE_AA)
    for i in range(3):
        cx = 520 + i * 130
        cv2.rectangle(a, (cx - 40, g + 230), (cx + 40, g + 340), (70, 48, 32), -1)
    lay = layer(); d = ImageDraw.Draw(lay)
    d.polygon([(960, g - 10), (1180, g - 10), (1070, g - 200)], fill=(214, 110, 40, 255))   # tent
    for px in (300, 380, 920):  # people (silhouettes)
        d.ellipse((px - 18, g - 190, px + 18, g - 154), fill=(14, 16, 24, 255))
        d.rounded_rectangle((px - 28, g - 154, px + 28, g - 40), 12, fill=(14, 16, 24, 255))
        d.rectangle((px - 22, g - 40, px + 22, g), fill=(14, 16, 24, 255))
    flatten(a, lay, 1)
    for lx in (250, 1150):
        cv2.line(a, (lx, g), (lx, g - 420), (18, 20, 28), 8, cv2.LINE_AA)
        add_glow(a, lx, g - 420, 110, (255, 240, 210), 1.3)
    add_glow(a, 1070, g - 80, 140, (255, 150, 60), 0.6)
    add_glow(a, 650, g + 120, 260, (180, 210, 255), 0.35)
    return a


def paint_sky():
    a = vgrad(BW, BH, [(0, (10, 12, 40)), (0.4, (52, 46, 104)), (0.62, (150, 96, 130)), (0.7, (40, 56, 96)), (1, (14, 22, 44))])
    stars(a, 200, 900, 12)
    aurora(a, 820, seed=13, strength=0.5)
    sea = 1600
    a[sea:] = vgrad(BW, BH - sea, [(0, (34, 48, 82)), (1, (10, 16, 32))])
    r = random.Random(14)
    for _ in range(260):
        x, y = r.randrange(BW), r.randrange(sea, BH)
        cv2.line(a, (x, y), (x + r.randint(10, 40), y), (90, 110, 150), 1, cv2.LINE_AA)
    mountains(a, 1590, 60, (20, 28, 50), 3, 91)
    return a


@functools.lru_cache(None)
def virus_sprite(r, col=(255, 70, 70)):
    s = int(r * 4)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s / 2
    for i in range(14):
        ang = i / 14 * 6.283
        x1, y1 = c + math.cos(ang) * r, c + math.sin(ang) * r
        x2, y2 = c + math.cos(ang) * r * 1.45, c + math.sin(ang) * r * 1.45
        d.line((x1, y1, x2, y2), fill=col + (255,), width=max(2, int(r * 0.12)))
        d.ellipse((x2 - r * 0.14, y2 - r * 0.14, x2 + r * 0.14, y2 + r * 0.14), fill=col + (255,))
    d.ellipse((c - r, c - r, c + r, c + r), fill=col + (255,))
    d.ellipse((c - r * 0.6, c - r * 0.7, c - r * 0.1, c - r * 0.2), fill=(255, 160, 160, 255))
    glow = im.filter(ImageFilter.GaussianBlur(r * 0.5))
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(im)
    return np.array(out)


@functools.lru_cache(None)
def plane_sprite():
    im = Image.new('RGBA', (220, 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(10, 48), (190, 40), (214, 46), (190, 54), (10, 52)], fill=(20, 22, 34, 255))
    d.polygon([(90, 46), (130, 46), (80, 86), (64, 86)], fill=(20, 22, 34, 255))
    d.polygon([(96, 46), (126, 46), (84, 10), (70, 10)], fill=(20, 22, 34, 255))
    d.polygon([(14, 48), (34, 48), (20, 20), (8, 20)], fill=(20, 22, 34, 255))
    return np.array(im)


def pill(frame, text, cx, cy, u, col):
    if u <= 0: return
    sc = 0.6 + 0.4 * (1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2) if u < 1 else 1.0
    w, h = int(230 * sc), int(104 * sc)
    ov = frame.copy()
    cv2.rectangle(ov, (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2)), col, -1, cv2.LINE_AA)
    cv2.addWeighted(ov, min(1, u * 3) * 0.92, frame, 1 - min(1, u * 3) * 0.92, 0, frame)
    put_text(frame, text, cx, cy, int(56 * sc), alpha=min(1, u * 3), weight=850, shadow=False)


# ---------------- scenes ----------------
B = {}


def base(name):
    if name not in B:
        B[name] = {'town': paint_town, 'globe': paint_globe, 'cem': paint_cemetery, 'pf': paint_permafrost,
                   '1918': paint_1918, '1998': paint_1998, 'sky': paint_sky}[name]()
    return B[name]


SNOW = Snow(170, 3)
DUST = Snow(90, 8, wind=6)
CAMS = {
    0: Camera([(0, 1.0, 648, 1152), (3.6, 1.12, 660, 1180)]),
    1: Camera([(3.6, 1.0, 648, 1450), (6.5, 1.04, 640, 1300), (10.57, 1.1, 640, 1200)]),
    2: Camera([(10.57, 1.05, 520, 1500), (13.77, 1.12, 780, 1560)]),
    3: Camera([(13.77, 1.0, 648, 1000), (16.5, 1.05, 648, 1150), (22.64, 1.16, 640, 1560)]),
    4: Camera([(22.64, 1.0, 648, 1280), (29.25, 1.14, 648, 1260)]),
    5: Camera([(29.25, 1.0, 648, 1300), (35.19, 1.12, 650, 1360)]),
    6: Camera([(35.19, 1.04, 600, 1300), (39.62, 1.0, 680, 1300)]),
    7: Camera([(39.62, 1.14, 660, 1190), (50.95, 1.0, 648, 1152)]),
}


def draw_scene(si, g):
    cam = CAMS[si]
    if si == 0 or si == 7:
        f = cam.warp(base('town'), g)
        SNOW.draw(f, g)
        if si == 7:
            u1 = clamp((g - T_LIVE + 0.05) / 0.35)
            pill(f, 'YES', 400, 1470, u1, (40, 160, 90))
            pill(f, 'NO', 680, 1470, clamp((g - T_LIVE - 0.15) / 0.35), (200, 60, 60))
    elif si == 1:
        a, pole, sv = base('globe')
        f = cam.warp(a, g)
        sx, sy, k = cam.to_screen(g, *sv); px, py, _ = cam.to_screen(g, *pole)
        u = clamp((g - 4.6) / 0.5)
        if u > 0:
            add_glow(f, sx, sy, 50, (255, 80, 60), 0.9 * u)
            cv2.circle(f, (int(sx), int(sy)), int(14 * u + 1), (255, 70, 60), -1, cv2.LINE_AA)
            put_text(f, 'SVALBARD, NORWAY', sx, sy + 80, 44, alpha=u, weight=800, path=DMS)
        u2 = clamp((g - 8.1) / 1.4)
        if u2 > 0:
            n = 26
            for i in range(int(n * u2)):
                q = i / n
                x = sx + (px - sx) * q; y = sy + (py - sy) * q - math.sin(q * math.pi) * 90 * k
                cv2.circle(f, (int(x), int(y)), 5, (255, 255, 255), -1, cv2.LINE_AA)
            if u2 > 0.85:
                add_glow(f, px, py, 30, (255, 255, 255), clamp((u2 - 0.85) * 7)); cv2.circle(f, (int(px), int(py)), 10, (255, 255, 255), -1, cv2.LINE_AA)
                put_text(f, 'NORTH POLE', px, py - 60, 38, alpha=clamp((u2 - 0.85) * 7), weight=700, path=DMS)
            put_text(f, '≈ 1,300 km', (sx + px) / 2 + 230, (sy + py) / 2 - 40, 42, alpha=clamp(u2 * 2), weight=800, path=DMS)
    elif si == 2:
        f = cam.warp(base('cem'), g)
        SNOW.draw(f, g)
        u = clamp((g - 11.2) / 0.5)
        put_text(f, 'LONGYEARBYEN CEMETERY', W / 2, 400, 40, alpha=u * 0.95, weight=700, path=DMS, tracking=3)
        put_text(f, '1918 – 1950', W / 2, 460, 34, alpha=u * 0.8, weight=500, path=DMS)
    elif si == 3:
        a, surf = base('pf')
        f = cam.warp(a, g)
        DUST.draw(f, g, alpha=0.35)
        tag_not_to_scale(f, clamp((g - 13.9) / 0.4))
        x0, y0, _ = cam.to_screen(g, 200, surf + 150)
        label_line(f, x0, y0, x0 + 180, y0 - 70, 'Active layer: thaws in summer', clamp((g - 16.9) / 0.4), 34)
        x1, y1, _ = cam.to_screen(g, 760, surf + 520)
        label_line(f, x1, y1, x1 - 160, y1 - 90, 'Permafrost: frozen all year', clamp((g - 15.7) / 0.4), 36, side='left')
    elif si == 4:
        a, pos = base('1918')
        f = cam.warp(a, g)
        DUST.draw(f, g, alpha=0.3)
        tag_not_to_scale(f)
        u = clamp((g - T_SECRET) / 0.8)
        if u > 0:
            for i, (cx, cy) in enumerate(pos):
                sx, sy, k = cam.to_screen(g, cx, cy)
                pul = 0.75 + 0.25 * math.sin(g * 5 + i)
                v = virus_sprite(14)
                blend(f, v, sx - v.shape[1] / 2 + 30 * math.sin(i), sy - 40 - v.shape[0] / 2, u * pul)
        u2 = clamp((g - T_1918) / 0.25)
        if u2 > 0:
            put_text(f, '1918', W / 2, 520, int(170 * (1.15 - 0.15 * eo(u2))), alpha=u2, weight=900)
            put_text(f, '7 miners · Spanish flu', W / 2, 640, 40, alpha=u2, weight=700, path=DMS)
    elif si == 5:
        f = cam.warp(base('1998'), g, shake=0.0)
        SNOW.draw(f, g, alpha=0.6)
        tag_not_to_scale(f)
        u = clamp((g - T_1998) / 0.25)
        put_text(f, '1998', W / 2, 520, int(170 * (1.15 - 0.15 * eo(u))), alpha=u, weight=900)
        put_text(f, 'Scientists dig up the graves', W / 2, 640, 40, alpha=u, weight=700, path=DMS)
        u2 = clamp((g - T_VIRUS) / 0.4)
        if u2 > 0:
            cx, cy, r = 760, 930, int(150 * eo(u2)) + 1
            ov = f.copy()
            cv2.circle(ov, (cx, cy), r, (16, 20, 34), -1, cv2.LINE_AA)
            cv2.addWeighted(ov, 0.85 * u2, f, 1 - 0.85 * u2, 0, f)
            cv2.circle(f, (cx, cy), r, (255, 255, 255), 6, cv2.LINE_AA)
            cv2.line(f, (int(cx + r * 0.7), int(cy + r * 0.7)), (int(cx + r * 1.25), int(cy + r * 1.25)), (255, 255, 255), 16, cv2.LINE_AA)
            v = virus_sprite(30)
            blend(f, v, cx - v.shape[1] / 2, cy - v.shape[0] / 2, u2 * (0.8 + 0.2 * math.sin(g * 6)))
            put_text(f, '?', cx + r * 0.55, cy - r * 0.55, 70, alpha=u2, weight=900)
    elif si == 6:
        f = cam.warp(base('sky'), g)
        q = clamp((g - 35.3) / 4.2)
        x = -160 + 1400 * ease(q); y = 820 - 160 * math.sin(q * math.pi * 0.9)
        for i in range(30):  # dotted trail
            qq = q - i * 0.012
            if qq < 0: break
            tx = -160 + 1400 * ease(qq); ty = 820 - 160 * math.sin(qq * math.pi * 0.9)
            cv2.circle(f, (int(tx), int(ty + 6)), 3, (230, 230, 255), -1, cv2.LINE_AA)
        p = cv2.resize(plane_sprite(), (352, 144), interpolation=cv2.INTER_LINEAR)
        blend(f, p, x - 176, y - 72)
        if int(g * 3) % 2 == 0:
            add_glow(f, x - 150, y + 6, 14, (255, 60, 60), 1.4)
        add_glow(f, x + 146, y + 4, 12, (255, 255, 255), 1.2)
        put_text(f, 'SVALBARD', 190, 1000, 40, alpha=clamp((g - 35.3) / 0.4) * 0.9, weight=800, path=DMS)
        put_text(f, 'MAINLAND NORWAY', 820, 900, 40, alpha=clamp((g - T_FLOWN) / 0.4) * 0.9, weight=800, path=DMS)
    # crossfade from the previous scene inside this file
    t0 = CUTS[si]
    if si > 0 and g - t0 < 0.25:
        prev = draw_scene_raw(si - 1, t0 - 1 / FPS)
        cv2.addWeighted(f, (g - t0) / 0.25, prev, 1 - (g - t0) / 0.25, 0, f)
    return f


def draw_scene_raw(si, g):
    # previous scene's last frame without its own crossfade
    saved = CUTS[si]
    CUTS[si] = -99
    try:
        return draw_scene(si, g)
    finally:
        CUTS[si] = saved


def frame(si, g):
    f = draw_scene(si, g)
    draw_captions(f, g, CHUNKS)
    post(f, g)
    if g > CUTS[-1] - 0.35:  # gentle fade into the loop
        f = (f.astype(np.float32) * clamp((CUTS[-1] - g) / 0.35 * 0.6 + 0.4)).astype(np.uint8)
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
