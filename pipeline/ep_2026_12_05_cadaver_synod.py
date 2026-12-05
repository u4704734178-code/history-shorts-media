"""The Cadaver Synod, Rome 897 (23:00 slot, 2026-12-05).
Devices: skull + slamming gavel, tombstone with nine moon phases, coffin rising out of a soil cross-section,
skeleton robed and enthroned with step labels, deacon beside the throne with a "voice" bubble,
tipping scales + rotated GUILTY stamp, grid of scrolls voided one by one, blessing hand losing three fingers,
river cross-section with sinking body and splash rings, crowd of heads with exclamation marks,
portrait medallion behind falling prison bars, three-node timeline, prohibition sign.
Usage: python3 ep_2026_12_05_cadaver_synod.py stills g1 g2 ... | scene i
"""
import os, sys, math, random
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, figure, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-05-2300')
os.makedirs(R.HERE, exist_ok=True)

BONE = (226, 214, 186)
ROBE = (128, 30, 26)
SOIL = (70, 48, 30)
SOIL2 = (54, 37, 23)
WOOD = (96, 64, 38)
WATER = (40, 58, 66)
WATER_HI = (96, 124, 130)
DARK = (30, 22, 16)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


def rot(pts, ang, o):
    c, s = math.cos(ang), math.sin(ang)
    return [(o[0] + (x - o[0]) * c - (y - o[1]) * s, o[1] + (x - o[0]) * s + (y - o[1]) * c) for x, y in pts]


def rect_pts(x0, y0, x1, y1): return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# ---------- props ----------
def skull(d, cx, cy, r, a=1.0, col=BONE):
    d.ellipse((cx - r, cy - r, cx + r, cy + r * 0.9), fill=A(col, a))
    d.rounded_rectangle((cx - 0.58 * r, cy + 0.45 * r, cx + 0.58 * r, cy + 1.18 * r), radius=r * 0.2, fill=A(col, a))
    for sx in (-1, 1):
        ex = cx + sx * 0.38 * r
        d.ellipse((ex - 0.25 * r, cy - 0.02 * r, ex + 0.25 * r, cy + 0.42 * r), fill=A(DARK, a))
    d.polygon([(cx, cy + 0.48 * r), (cx - 0.11 * r, cy + 0.7 * r), (cx + 0.11 * r, cy + 0.7 * r)], fill=A(DARK, a))
    for k in range(-2, 3):
        x = cx + k * 0.19 * r
        d.line([(x, cy + 0.82 * r), (x, cy + 1.12 * r)], fill=A(DARK, a), width=max(2, int(r * 0.05)))


def gavel(d, px, py, ang, s=1.0, a=1.0):
    """pivot (px, py) at the handle end; ang 0 = handle pointing right->left horizontally"""
    o = (px, py)
    handle = rect_pts(px - 300 * s, py - 13 * s, px, py + 13 * s)
    head = rect_pts(px - 380 * s, py - 70 * s, px - 260 * s, py + 70 * s)
    d.polygon(rot(handle, ang, o), fill=A(WOOD, a))
    d.polygon(rot(head, ang, o), fill=A((120, 80, 46), a), outline=A(GOLD, a), width=3)
    for yy in (-48, 48):
        band = rect_pts(px - 380 * s, py + (yy - 7) * s, px - 260 * s, py + (yy + 7) * s)
        d.polygon(rot(band, ang, o), fill=A(GOLD, a))


def block_(d, cx, y, a=1.0):  # sound block under the gavel
    d.rounded_rectangle((cx - 150, y, cx + 150, y + 46), radius=10, fill=A((96, 64, 38), a), outline=A(GOLD, a * 0.8), width=3)


def moon(d, cx, cy, r, phase, a=1.0):
    """phase 0..1: 0 new, 0.5 full"""
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=A((58, 46, 34), a))
    lit = math.cos(phase * 2 * math.pi)  # 1 new .. -1 full
    pts = []
    for k in range(33):
        t = -math.pi / 2 + math.pi * k / 32
        pts.append((cx + r * math.cos(t) * (1 if phase < 0.5 else -1), cy + r * math.sin(t)))
    for k in range(33):
        t = math.pi / 2 - math.pi * k / 32
        pts.append((cx + r * math.cos(t) * lit * (1 if phase < 0.5 else -1), cy + r * math.sin(t)))
    if 0.02 < phase < 0.98:
        d.polygon(pts, fill=A(BONE, a))


def tomb(d, cx, base, a=1.0):
    w, h = 380, 470
    d.rounded_rectangle((cx - w / 2, base - h, cx + w / 2, base), radius=6, fill=A((86, 78, 68), a))
    d.pieslice((cx - w / 2, base - h - w / 2, cx + w / 2, base - h + w / 2), 180, 360, fill=A((86, 78, 68), a))
    d.arc((cx - w / 2 + 16, base - h - w / 2 + 16, cx + w / 2 - 16, base - h + w / 2 - 16), 180, 360, fill=A((120, 110, 96), a), width=4)
    d.line([(cx, base - h - 120), (cx, base - h + 10)], fill=A((120, 110, 96), a), width=12)
    d.line([(cx - 45, base - h - 75), (cx + 45, base - h - 75)], fill=A((120, 110, 96), a), width=12)
    d.rectangle((cx - w / 2 - 30, base, cx + w / 2 + 30, base + 26), fill=A(SOIL, a))


def coffin(d, cx, cy, s=1.0, a=1.0, lid=0.0):
    pts = [(cx - 260 * s, cy - 40 * s), (cx - 170 * s, cy - 80 * s), (cx + 260 * s, cy - 55 * s),
           (cx + 260 * s, cy + 55 * s), (cx - 170 * s, cy + 80 * s), (cx - 260 * s, cy + 40 * s)]
    d.polygon(pts, fill=A(WOOD, a), outline=A((60, 40, 24), a))
    d.line(pts + [pts[0]], fill=A(GOLD, a * 0.7), width=4)
    d.line([(cx - 100 * s, cy), (cx + 120 * s, cy)], fill=A(GOLD, a * 0.8), width=8)
    d.line([(cx - 40 * s, cy - 40 * s), (cx - 40 * s, cy + 40 * s)], fill=A(GOLD, a * 0.8), width=8)


def throne(d, cx, base, s=1.0, a=1.0):
    bx0, bx1 = cx - 150 * s, cx + 150 * s
    top = base - 640 * s
    d.rectangle((bx0, top + 150 * s, bx1, base - 180 * s), fill=A((70, 44, 28), a))
    d.pieslice((bx0, top, bx1, top + 300 * s), 180, 360, fill=A((70, 44, 28), a))
    d.arc((bx0, top, bx1, top + 300 * s), 180, 360, fill=A(GOLD, a), width=6)
    d.line([(bx0, top + 150 * s), (bx0, base)], fill=A(GOLD, a), width=6)
    d.line([(bx1, top + 150 * s), (bx1, base)], fill=A(GOLD, a), width=6)
    d.ellipse((cx - 22 * s, top + 20 * s, cx + 22 * s, top + 64 * s), fill=A(GOLD, a))
    d.rectangle((bx0 - 40 * s, base - 260 * s, bx0 + 10 * s, base - 230 * s), fill=A(GOLD, a))  # armrests
    d.rectangle((bx1 - 10 * s, base - 260 * s, bx1 + 40 * s, base - 230 * s), fill=A(GOLD, a))
    d.rectangle((bx0 - 20 * s, base - 200 * s, bx1 + 20 * s, base - 160 * s), fill=A((90, 30, 26), a), outline=A(GOLD, a), width=3)
    d.rectangle((bx0 - 80 * s, base, bx1 + 80 * s, base + 36 * s), fill=A((60, 50, 40), a))


def corpse(d, cx, base, s=1.0, a=1.0, robe=1.0, sag=0.0):
    """seated corpse in front of a throne; base = floor"""
    hy = base - 520 * s + sag * 14 * s
    hx = cx + sag * 12 * s
    # bare skeleton
    bw = max(3, int(12 * s))
    d.line([(hx, hy + 60 * s), (cx, base - 230 * s)], fill=A(BONE, a), width=bw)
    for k in range(5):
        y = base - 420 * s + k * 34 * s
        d.arc((cx - 80 * s, y - 30 * s, cx + 80 * s, y + 30 * s), 200, 340, fill=A(BONE, a), width=max(2, int(8 * s)))
    d.line([(cx - 85 * s, base - 430 * s), (cx + 85 * s, base - 430 * s)], fill=A(BONE, a), width=bw)
    for sx in (-1, 1):
        d.line([(cx + sx * 85 * s, base - 430 * s), (cx + sx * 115 * s, base - 300 * s), (cx + sx * 150 * s, base - 245 * s)], fill=A(BONE, a), width=bw)
        d.line([(cx + sx * 40 * s, base - 200 * s), (cx + sx * 55 * s, base - 160 * s), (cx + sx * 60 * s, base - 10 * s)], fill=A(BONE, a), width=bw)
    if robe > 0:
        top = base - 440 * s - (1 - robe) * 300 * s
        ra = a * robe
        pts = [(cx - 88 * s, top), (cx + 88 * s, top), (cx + 128 * s, top + 220 * s), (cx + 112 * s, base - 8 * s),
               (cx - 112 * s, base - 8 * s), (cx - 128 * s, top + 220 * s)]
        d.polygon(pts, fill=A(ROBE, ra))
        d.line([(cx - 128 * s, top + 220 * s), (cx + 128 * s, top + 220 * s)], fill=A((96, 22, 20), ra), width=max(2, int(6 * s)))
        # pallium (white Y band with black crosses)
        pw = max(3, int(22 * s))
        d.line([(cx - 80 * s, top + 8 * s), (cx, top + 110 * s), (cx + 80 * s, top + 8 * s)], fill=A(CREAM, ra), width=pw)
        d.line([(cx, top + 110 * s), (cx, base - 40 * s)], fill=A(CREAM, ra), width=pw)
        for yy in (top + 170 * s, top + 300 * s):
            d.line([(cx - 8 * s, yy), (cx + 8 * s, yy)], fill=A(DARK, ra), width=max(2, int(4 * s)))
            d.line([(cx, yy - 8 * s), (cx, yy + 8 * s)], fill=A(DARK, ra), width=max(2, int(4 * s)))
        for sx in (-1, 1):  # bony hands out of the sleeves
            d.ellipse((cx + sx * 150 * s - 14 * s, base - 260 * s, cx + sx * 150 * s + 14 * s, base - 232 * s), fill=A(BONE, a))
    skull(d, hx, hy, 62 * s, a)


def scales(d, cx, top, tilt, s=1.0, a=1.0, lcol=GOLD, rcol=GOLD):
    d.line([(cx, top), (cx, top + 420 * s)], fill=A(GOLD, a), width=max(3, int(12 * s)))
    d.polygon([(cx - 120 * s, top + 440 * s), (cx + 120 * s, top + 440 * s), (cx + 70 * s, top + 410 * s), (cx - 70 * s, top + 410 * s)], fill=A(GOLD, a))
    d.ellipse((cx - 18 * s, top - 18 * s, cx + 18 * s, top + 18 * s), fill=A(GOLD, a))
    L = 280 * s
    ex = [(cx - L * math.cos(tilt), top - L * math.sin(tilt)), (cx + L * math.cos(tilt), top + L * math.sin(tilt))]
    d.line(ex, fill=A(GOLD, a), width=max(3, int(10 * s)))
    pans = []
    for (x, y), col in zip(ex, (lcol, rcol)):
        py = y + 220 * s
        d.line([(x, y), (x - 90 * s, py)], fill=A(GOLD, a * 0.8), width=3)
        d.line([(x, y), (x + 90 * s, py)], fill=A(GOLD, a * 0.8), width=3)
        d.chord((x - 110 * s, py - 50 * s, x + 110 * s, py + 50 * s), 0, 180, fill=A(col, a))
        pans.append((x, py))
    return pans


@__import__('functools').lru_cache(None)
def stamp_img(text, col=RED, size=150, ang=-12):
    t = timg(text, 'anton', size, col, track=6, shadow=False)
    im = Image.new('RGBA', (t.width + 60, t.height + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, im.width - 8, im.height - 8), radius=18, outline=col + (255,), width=10)
    comp(im, t, 30, 10)
    return im.rotate(ang, expand=True, resample=Image.BICUBIC)


def scroll(d, x, y, w, h, a=1.0, col=BONE):
    d.rectangle((x, y + 12, x + w, y + h - 12), fill=A(col, a))
    for yy in (y, y + h - 24):
        d.rounded_rectangle((x - 10, yy, x + w + 10, yy + 24), radius=12, fill=A((196, 176, 140), a))
    for k in range(4):
        ly = y + 40 + k * (h - 80) / 4
        d.line([(x + 16, ly), (x + w - 16 - (k % 2) * 30, ly)], fill=A(DIM, a), width=4)
    d.ellipse((x + w / 2 - 16, y + h - 60, x + w / 2 + 16, y + h - 28), fill=A(RED, a * 0.9))


def hand(d, cx, cy, a=1.0, cut=0.0, flash=0.0):
    """blessing hand: thumb, index, middle raised; ring, little folded. cut 0..1 makes the three fall"""
    col = A(BONE, a)
    d.rounded_rectangle((cx - 120, cy - 40, cx + 120, cy + 190), radius=50, fill=col)
    d.rectangle((cx - 90, cy + 170, cx + 90, cy + 320), fill=A(ROBE, a))  # sleeve
    d.rectangle((cx - 100, cy + 170, cx + 100, cy + 196), fill=A(GOLD, a))
    for fx in (45, 100):  # folded ring + little
        d.rounded_rectangle((cx + fx - 30, cy - 10, cx + fx + 24, cy + 90), radius=26, fill=A((200, 188, 160), a))
    fc = tuple(int(b + (r - b) * flash) for b, r in zip(BONE, RED))
    fall = eio(cut)
    for k, (fx, ln, ang) in enumerate(((-80, 210, -0.08), (-20, 240, 0.0))):
        x0 = cx + fx
        dy = fall * (380 + k * 70); dx = fall * (-40 + k * 50)
        pts = rect_pts(x0 - 27, cy - 30 - ln, x0 + 27, cy)
        pts = rot(pts, ang + fall * (0.9 + k * 0.6), (x0, cy))
        pts = [(x + dx, y + dy) for x, y in pts]
        d.polygon(pts, fill=A(fc, a * (1 - 0.8 * fall)))
        tip = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
        d.ellipse((tip[0] - 27, tip[1] - 27, tip[0] + 27, tip[1] + 27), fill=A(fc, a * (1 - 0.8 * fall)))
    # thumb
    o = (cx - 115, cy + 60)
    pts = rot(rect_pts(o[0] - 26, o[1] - 170, o[0] + 26, o[1]), -0.55 - fall * 1.2, o)
    pts = [(x - fall * 120, y + fall * 330) for x, y in pts]
    d.polygon(pts, fill=A(fc, a * (1 - 0.8 * fall)))
    tip = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
    d.ellipse((tip[0] - 26, tip[1] - 26, tip[0] + 26, tip[1] + 26), fill=A(fc, a * (1 - 0.8 * fall)))


def river(d, top, G, a=1.0):
    for k in range(6):
        y0 = top + k * 50
        pts = [(80, 1500)]
        for x in range(80, 961, 20):
            pts.append((x, y0 + 10 * math.sin(x * 0.02 + G * 1.6 + k)))
        pts.append((960, 1500))
        col = tuple(int(c * (1 - 0.08 * k)) for c in WATER)
        d.polygon(pts, fill=A(col, a))
        d.line(pts[1:-1], fill=A(WATER_HI, a * (0.7 - 0.1 * k)), width=3)


def skyline(d, base, a=1.0, col=(48, 38, 30)):
    c = A(col, a)
    d.rectangle((100, base - 110, 940, base), fill=c)
    d.pieslice((380, base - 300, 660, base - 20), 180, 360, fill=c)  # dome
    d.rectangle((505, base - 360, 535, base - 290), fill=c)
    d.rectangle((150, base - 240, 230, base), fill=c)  # tower
    d.polygon([(150, base - 240), (190, base - 300), (230, base - 240)], fill=c)
    for k in range(6):  # colonnade
        d.rectangle((700 + k * 38, base - 200, 718 + k * 38, base), fill=c)
    d.rectangle((690, base - 220, 920, base - 196), fill=c)


def medallion(d, cx, cy, r, a=1.0, dim=0.0):
    fill = tuple(int(c * (1 - 0.4 * dim)) for c in (60, 42, 28))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=A(fill, a), outline=A(GOLD, a * (1 - 0.5 * dim)), width=8)
    col = tuple(int(c + (dc - c) * dim) for c, dc in zip(CREAM, DIM))
    d.ellipse((cx - 0.3 * r, cy - 0.55 * r, cx + 0.3 * r, cy + 0.05 * r), fill=A(col, a))
    d.chord((cx - 0.62 * r, cy + 0.1 * r, cx + 0.62 * r, cy + 1.1 * r), 180, 360, fill=A(col, a))
    d.polygon([(cx - 0.26 * r, cy - 0.5 * r), (cx, cy - 0.9 * r), (cx + 0.26 * r, cy - 0.5 * r)], fill=A(col, a))  # mitre-ish cap


def no_sign(d, cx, cy, r, q, a=1.0):
    if q <= 0: return
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * q, fill=A(RED, a), width=26)
    if q > 0.6:
        k = (q - 0.6) / 0.4
        c, s = math.cos(math.radians(135)), math.sin(math.radians(135))
        x0, y0 = cx + c * r * 0.93, cy - s * r * 0.93
        d.line([(x0, y0), (x0 + (2 * cx - 2 * x0) * k, y0 + (2 * cy - 2 * y0) * k)], fill=A(RED, a), width=26)


def flash(L, q, col=GOLD, amax=0.35):
    if q <= 0 or q >= 1: return
    a = amax * (1 - q)
    ov = Image.new('RGBA', (W, H), col + (int(255 * a),))
    L.alpha_composite(ov)


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0 - 4.15 "In 897" .4-1.4 / "a pope" 1.7-2.5 / "put a corpse" 2.5-3.2 / "on trial" 3.2-4.0
    place(L, timg('897', 'anton', 520, GOLD, shadow=False), CX, 820, a=0.08 * clamp(t * 3), s=1.06 - 0.06 * eo(t / T))
    rise(L, timg('In 897,', 'cardoi', 84, GOLD), CX, 360, t, 0.3, 0.4)
    pop(L, timg('A POPE PUT', 'anton', 150, CREAM), CX, 530, t, 1.7)
    pop(L, timg('A CORPSE', 'anton', 190, RED), CX, 730, t, 2.6)
    pop(L, timg('ON TRIAL.', 'anton', 150, CREAM), CX, 930, t, 3.2)
    q = eo(p(t, 0.5, 0.7))
    if q > 0:
        skull(d, CX - 120, 1330 + (1 - q) * 60, 120, q)
    block_(d, CX + 210, 1440, q)
    sw = p(t, 3.1, 0.3)
    ang = 0.9 * (1 - eio(sw)) if sw < 1 else 0.0
    if t > 0.5:
        gavel(d, CX + 430, 1405, ang if t > 3.1 else 0.9, 0.9, q)
    flash(L, p(t, 3.4, 0.4))


def s2(L, d, t, G, T):  # 4.15 - 8.35 "The accused was Pope Formosus" 4.4-6.2 / "dead for about nine months" 6.6-8.1
    rise(L, timg('THE ACCUSED', 'cardob', 50, GOLD, track=10), CX, 330, t, 0.1, 0.4)
    q = eo(p(t, 0.3, 0.6))
    if q > 0:
        tomb(d, CX, 1060 + (1 - q) * 80, q)
    pop(L, timg('FORMOSUS', 'anton', 96, CREAM), CX, 820, t, 1.2)
    rise(L, timg('POPE  ·  † 896', 'cardoi', 48, GOLD), CX, 920, t, 1.6, 0.4)
    for k in range(9):
        qm = p(t, 2.45 + k * 0.17, 0.25)
        if qm <= 0: continue
        moon(d, CX - 4 * 92 + k * 92, 1250, 36 * (0.6 + 0.4 * eback(qm)), (k + 1) / 10, clamp(qm * 2))
    rise(L, timg('DEAD ABOUT NINE MONTHS', 'anton', 74, RED), CX, 1390, t, 3.25, 0.4)


def s3(L, d, t, G, T):  # 8.35 - 16.1  "His successor" 8.6-9.5 "Stephen VI" 9.7-10.8 / dug up 11.1-12.3 / robes 12.5-14.0 / throne 14.2-15.9
    rise(L, timg('His successor,', 'cardoi', 64, CREAM), CX, 310, t, 0.2, 0.4)
    pop(L, timg('STEPHEN VI', 'anton', 120, GOLD), CX, 430, t, 1.3)
    g0 = 1080
    # soil cross-section and the coffin coming up (dig 2.75 -> 3.9)
    soil_a = 1 - eo(p(t, 4.0, 0.5))
    if soil_a > 0:
        d.rectangle((90, g0, 950, 1500), fill=A(SOIL, soil_a))
        rnd = random.Random(3)
        for _ in range(60):
            x, y = rnd.uniform(100, 940), rnd.uniform(g0 + 20, 1490)
            d.ellipse((x - 6, y - 4, x + 6, y + 4), fill=A(SOIL2, soil_a))
        d.line([(90, g0), (950, g0)], fill=A((110, 120, 60), soil_a), width=8)
        up = eio(p(t, 2.75, 1.1))
        coffin(d, CX, 1360 - up * 420, 0.95, soil_a)
    # throne + corpse (robe 4.15 -> 5.0, throne 6.05)
    q = eo(p(t, 4.0, 0.5))
    if q > 0:
        qt = eo(p(t, 6.0, 0.6))
        throne(d, CX + 60, 1450, 1.0, qt)
        corpse(d, CX + 60, 1450, 1.0, q, robe=eo(p(t, 4.2, 0.8)), sag=0.0)
    labels = [('DUG UP', 2.8), ('ROBED', 4.2), ('ENTHRONED', 6.1)]
    for k, (txt, st) in enumerate(labels):
        qq = eo(p(t, st, 0.35))
        if qq <= 0: continue
        y = 580 + k * 70
        lab = timg(f'{k + 1}. {txt}', 'cardob', 50, GOLD if k == 2 or t < labels[min(k + 1, 2)][1] else DIM, track=4)
        place(L, lab, 160 + lab.width / 2 - (1 - qq) * 60, y, a=qq)


def s4(L, d, t, G, T):  # 16.1 - 19.55 "A deacon stood beside it" 16.3-17.8 / "answering for the dead man" 18.0-19.4
    throne(d, CX + 130, 1420, 0.82)
    corpse(d, CX + 130, 1420, 0.82, sag=0.5 + 0.5 * math.sin(G * 0.8))
    q = eo(p(t, 0.2, 0.5))
    if q > 0:
        figure(d, CX - 230, 1420, 1.5, G, color=CREAM, energy=0.0, alpha=int(255 * q))
    rise(L, timg('A DEACON', 'anton', 120, CREAM), CX, 380, t, 0.25, 0.4)
    rise(L, timg('stood beside it…', 'cardoi', 60, GOLD), CX, 500, t, 0.9, 0.4)
    qb = eo(p(t, 1.9, 0.4))
    if qb > 0:  # voice bubble from the deacon, tail to the deacon's head
        bx, by = CX - 120, 760
        d.rounded_rectangle((bx - 320 * qb, by - 90 * qb, bx + 320 * qb, by + 90 * qb), radius=40, fill=A((44, 32, 24), 0.95), outline=A(GOLD, 1), width=4)
        d.polygon([(bx - 140, by + 88 * qb), (bx - 100, by + 88 * qb), (CX - 222, 1420 - 320)], fill=A(GOLD, qb))
        pop(L, timg('SPEAKING FOR', 'anton', 70, CREAM), bx, by - 32, t, 2.0, 0.35)
        pop(L, timg('THE DEAD MAN', 'anton', 70, RED), bx, by + 40, t, 2.4, 0.35)
        ax = CX + 130
        d.line([(bx + 250, by + 90), (ax - 20, 1420 - 0.82 * 600)], fill=A(GOLD, qb * 0.7), width=4)


def s5(L, d, t, G, T):  # 19.55 - 24.6 "The charge" 19.8-20.5 / "breaking church law to become pope" 20.8-22.9 / "The corpse lost" 23.3-24.4
    pop(L, timg('THE CHARGE:', 'anton', 110, CREAM), CX, 340, t, 0.2)
    rise(L, block('Breaking church law\nto become pope.', 'cardoi', 62, GOLD, 800), CX, 520, t, 1.25, 0.5)
    tilt_q = eio(p(t, 3.8, 0.7))
    tilt = -0.05 + 0.33 * tilt_q
    pans = scales(d, CX, 820, tilt, 1.15)
    (lx, ly), (rx, ry) = pans
    # left pan: book of canon law; right pan: tiny skull
    d.rectangle((lx - 60, ly - 70, lx + 60, ly - 8), fill=A((90, 30, 26), 1), outline=A(GOLD, 1), width=3)
    d.line([(lx, ly - 70), (lx, ly - 8)], fill=A(GOLD, 1), width=3)
    skull(d, rx, ry - 60, 40, 1)
    q = p(t, 3.75, 0.35)
    if q > 0:
        s = 1.6 - 0.6 * eo(q)
        place(L, stamp_img('GUILTY'), CX, 1150, a=clamp(q * 2), s=s)
    flash(L, p(t, 4.1, 0.4), RED, 0.25)
    rise(L, timg('The corpse lost.', 'cardoi', 66, CREAM), CX, 1440, t, 3.8, 0.4)


def s6(L, d, t, G, T):  # 24.6 - 27.6 "Every act of his papacy" 24.8-26.2 / "declared void" 26.4-27.5
    rise(L, timg('EVERY ACT', 'anton', 130, CREAM), CX, 360, t, 0.15, 0.35)
    rise(L, timg('of his papacy', 'cardoi', 62, GOLD), CX, 480, t, 0.6, 0.35)
    for k in range(10):
        r, c = divmod(k, 5)
        x = 140 + c * 160
        y = 640 + r * 330
        q = eo(p(t, 0.2 + k * 0.06, 0.3))
        if q <= 0: continue
        v = p(t, 1.75 + k * 0.08, 0.2)
        scroll(d, x, y + (1 - q) * 40, 110, 240, q * (1 - 0.6 * v))
        if v > 0:
            e = eo(v)
            d.line([(x - 10, y + 10), (x - 10 + 130 * e, y + 10 + 220 * e)], fill=A(RED, 1), width=12)
            d.line([(x + 120, y + 10), (x + 120 - 130 * e, y + 10 + 220 * e)], fill=A(RED, 1), width=12)
    q = p(t, 2.3, 0.3)
    if q > 0:
        place(L, stamp_img('VOID', RED, 190, 8), CX, 1420, a=clamp(q * 2), s=1.5 - 0.5 * eo(q))


def s7(L, d, t, G, T):  # 27.6 - 33.35 "They cut off the three fingers he blessed with" 27.8-30.1 / "body reportedly thrown into the Tiber" 30.3-33.1
    # first half: the hand
    ha = 1 - eo(p(t, 2.8, 0.4))
    if ha > 0:
        pop(L, timg('THEY CUT OFF', 'anton', 110, CREAM), CX, 340, t, 0.25)
        pop(L, timg('THE 3 BLESSING FINGERS', 'anton', 76, RED), CX, 460, t, 1.0)
        cut = p(t, 1.6, 0.9)
        fl = clamp(p(t, 0.9, 0.3)) * (1 - 0.0 * cut)
        hand(d, CX, 980, ha, cut=cut, flash=fl)
        if 1.55 < t < 1.9:
            k = p(t, 1.55, 0.2)
            d.line([(CX - 200, 1010 - 40), (CX - 200 + 400 * k, 1010 - 40 - 60 * k)], fill=A(GOLD, 1), width=8)
    # second half: the river
    q = eo(p(t, 2.75, 0.5))
    if q > 0:
        rise(L, timg('…and his body,', 'cardoi', 64, CREAM), CX, 340, t, 2.8, 0.4)
        rise(L, timg('REPORTEDLY,', 'anton', 80, GOLD), CX, 460, t, 3.5, 0.35)
        pop(L, timg('INTO THE TIBER.', 'anton', 120, CREAM), CX, 600, t, 4.6)
        skyline(d, 1100, q)
        river(d, 1130, G, q)
        fq = p(t, 3.9, 1.0)
        if fq > 0:
            y = 760 + eio(min(1, fq * 1.3)) * 400 + max(0, fq - 0.77) * 300
            ba = q * (1 - clamp((fq - 0.7) * 2.2))
            d.rounded_rectangle((CX - 110, y - 26, CX + 110, y + 26), radius=26, fill=A(BONE, ba))
            for k in range(3):
                d.line([(CX - 60 + k * 60, y - 26), (CX - 60 + k * 60, y + 26)], fill=A(DIM, ba), width=4)
        sp = p(t, 4.55, 1.2)
        if 0 < sp < 1:
            for k in range(3):
                rr = (60 + k * 70) * eo(sp)
                d.ellipse((CX - rr * 2, 1160 - rr * 0.35, CX + rr * 2, 1160 + rr * 0.35), outline=A(WATER_HI, (1 - sp)), width=5)


def s8(L, d, t, G, T):  # 33.35 - 35.15 "But Rome was horrified" 33.6-34.9
    rise(L, timg('But Rome was…', 'cardoi', 70, CREAM), CX, 360, t, 0.15, 0.35)
    pop(L, timg('HORRIFIED.', 'anton', 170, RED), CX, 520, t, 0.8, 0.35)
    skyline(d, 1050, 1.0, (56, 44, 34))
    rnd = random.Random(21)
    for r in range(4):
        for c in range(9):
            k = r * 9 + c
            x = 130 + c * 98 + (35 if r % 2 else 0) + rnd.uniform(-10, 10)
            y = 1120 + r * 95
            if x > 930: continue
            q = eo(p(t, 0.05 + k * 0.012, 0.3))
            if q <= 0: continue
            col = tuple(int(v * (0.65 + 0.12 * r)) for v in CREAM)
            jump = 10 * abs(math.sin(G * 6 + k)) * p(t, 0.8, 0.3)
            d.chord((x - 42, y + 20 - jump, x + 42, y + 110 - jump), 180, 360, fill=A(col, q))
            d.ellipse((x - 24, y - 30 - jump, x + 24, y + 18 - jump), fill=A(col, q))
            if k % 5 == 2 and t > 0.9 + (k % 4) * 0.1:
                pop(L, timg('!', 'anton', 70, RED), x, y - 80 - jump, t, 0.9 + (k % 4) * 0.1, 0.25)


def s9(L, d, t, G, T):  # 35.15 - 39.45 "Within months" 35.4-36.2 / "Stephen thrown into prison" 36.3-37.8 / "reportedly strangled" 38.0-39.3
    rise(L, timg('Within months…', 'cardoi', 70, CREAM), CX, 340, t, 0.2, 0.35)
    dim = eo(p(t, 2.9, 0.6))
    medallion(d, CX, 900, 260, 1.0, dim)
    rise(L, timg('STEPHEN VI', 'anton', 90, GOLD if dim < 0.5 else DIM), CX, 1270, t, 0.3, 0.4)
    bq = eio(p(t, 1.2, 0.6))
    if bq > 0:
        top = 560
        yb = top + (1 - bq) * -500
        for k in range(7):
            x = CX - 300 + k * 100
            d.rectangle((x - 13, yb, x + 13, yb + 620), fill=A((96, 92, 86), 1), outline=A((150, 144, 132), 1), width=2)
        for yy in (yb + 60, yb + 560):
            d.rectangle((CX - 330, yy - 14, CX + 330, yy + 14), fill=A((110, 104, 96), 1))
        pop(L, timg('PRISON', 'anton', 90, CREAM), CX, 470, t, 1.4, 0.3)
    rise(L, timg('Reportedly strangled.', 'cardoi', 66, RED), CX, 1400, t, 2.9, 0.4)


def s10(L, d, t, G, T):  # 39.45 - 45.45 "Within two years" 39.7-40.8 / "new popes cleared Formosus" 41.0-42.8 / "banned ... dead on trial" 43.1-45.3
    rise(L, timg('WITHIN TWO YEARS', 'anton', 96, CREAM), CX, 340, t, 0.2, 0.4)
    ly = 640
    q = eo(p(t, 0.3, 0.8))
    if q > 0:
        d.line([(150, ly), (150 + 740 * q, ly)], fill=A(GOLD, 1), width=6)
    nodes = [(220, '896', 'dies', 0.5), (520, '897', 'tried', 0.85), (820, '898', 'cleared', 1.65)]
    for x, yr, lab, st in nodes:
        qq = eo(p(t, st, 0.35))
        if qq <= 0: continue
        hl = yr == '898' and t > 1.6
        d.ellipse((x - 20 * qq, ly - 20 * qq, x + 20 * qq, ly + 20 * qq), fill=A(RED if hl else GOLD, 1))
        place(L, timg(yr, 'anton', 70, RED if hl else CREAM), x, ly - 75, a=qq)
        place(L, timg(lab, 'cardoi', 48, GOLD), x, ly + 66, a=qq)
    rise(L, timg('New popes cleared Formosus.', 'cardoi', 58, CREAM), CX, 820, t, 1.75, 0.4)
    q = eo(p(t, 3.4, 0.5))
    if q > 0:
        skull(d, CX - 50, 1060, 80, q)
        block_(d, CX + 130, 1140, q)
        gavel(d, CX + 330, 1120, 0.25, 0.55, q)
        no_sign(d, CX, 1090, 210, p(t, 3.95, 0.5))
    pop(L, timg('BANNED:', 'anton', 80, RED), CX, 1410, t, 4.0, 0.35)
    rise(L, timg('trials of the dead.', 'cardoi', 60, CREAM), CX, 1490, t, 4.4, 0.35)


def s11(L, d, t, G, T):  # 45.45 - end "Follow for a forgotten story" 45.7-47.4 / "every day" 47.8-48.6
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 480, t, 0.2)
    rise(L, timg('for a forgotten story', 'cardoi', 70, GOLD), CX, 640, t, 0.75, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 790, t, 2.35)
    q = eo(p(t, 0.4, 0.6))
    if q > 0:
        throne(d, CX, 1440, 0.72, q * 0.9)
        corpse(d, CX, 1440, 0.72, q, sag=0.5 + 0.5 * math.sin(G * 0.8))


CUTS = [0.0, 4.15, 8.35, 16.1, 19.55, 24.6, 27.6, 33.35, 35.15, 39.45, 45.45, 49.3]
FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11]
R.SCENES = [(f, CUTS[i + 1] - CUTS[i]) for i, f in enumerate(FNS)]
R.STARTS = CUTS[:-1]
R.TOTAL = CUTS[-1]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{R.HERE}/stills', exist_ok=True)
        for g in map(float, sys.argv[2:]):
            si, t = R.at_global(g)
            R.frame(si, t).save(f'{R.HERE}/stills/g{g:05.1f}.png')
    elif mode == 'scene':
        R.render_scene(int(sys.argv[2]))
