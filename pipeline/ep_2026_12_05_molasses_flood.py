"""Great Molasses Flood, Boston 1919 (18:00 slot, 2026-12-05).
Devices: dripping title, calendar page, tank with height ruler + gallon counter, leaks painted over,
clock face, travelling wave with height bracket, speedometer, collapsing elevated railway,
thermometer + trapped figures/horse, icon tallies, verdict cards with strike-through, sun + scent lines.
Usage: python3 ep_2026_12_05_molasses_flood.py stills g1 g2 ... | scene i
"""
import os, sys, math, random
from PIL import Image, ImageDraw
import render as R
from render import (timg, block, place, pop, rise, figure, card, comp,
                    p, eo, eio, eback, clamp, CX, W, H, CREAM, GOLD, RED, DIM, INK)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-05-1800')
os.makedirs(R.HERE, exist_ok=True)

AMBER = (206, 128, 44)
MOL = (104, 58, 22)
MOL_HI = (168, 100, 38)
PAINT = (92, 54, 24)
STEEL = (74, 70, 64)
STEEL_HI = (150, 140, 124)


def A(c, a): return c + (int(clamp(a, 0, 1) * 255),)


# ---------- props ----------
def tank(d, cx, base, w, h, level=0.0, paint=0.0, leaks=0.0, t=0.0, alpha=1.0):
    x0, x1 = cx - w / 2, cx + w / 2
    top = base - h
    eh = w * 0.16
    curve = [(cx + (w / 2) * math.cos(a), base + (eh / 2) * math.sin(a))
             for a in [k * math.pi / 24 for k in range(25)]]  # right -> left along the bottom
    body = [(x0, top), (x1, top)] + curve
    d.polygon(body, fill=A(STEEL, alpha))
    if level > 0:
        ly = base - (h - 12) * level
        inner = [(x0 + 8, ly), (x1 - 8, ly)] + [(cx + (w / 2 - 8) * math.cos(a), base - 4 + (eh / 2 - 6) * math.sin(a))
                                               for a in [k * math.pi / 24 for k in range(25)]]
        d.polygon(inner, fill=A(MOL, alpha))
        d.line([(x0 + 8, ly), (x1 - 8, ly)], fill=A(MOL_HI, alpha), width=5)
    for k in range(1, 6):
        y = base - k * h / 6
        d.arc((x0, y - eh / 2, x1, y + eh / 2), 0, 180, fill=A((112, 104, 94), alpha), width=3)
        for j in range(9):
            a = math.pi * (j + 0.5) / 9
            rx, ry = cx + (w / 2) * math.cos(a) * 0.97, y + (eh / 2) * math.sin(a)
            d.ellipse((rx - 3, ry - 3, rx + 3, ry + 3), fill=A((140, 130, 116), alpha))
    if leaks > 0:
        for k, (fx, seam) in enumerate(((-0.32, 2), (0.12, 3), (0.38, 1), (-0.08, 4), (0.27, 4))):
            sx = cx + fx * w
            sy = base - seam * h / 6 + (eh / 2) * math.sqrt(max(0, 1 - (2 * fx) ** 2))
            ln = (40 + 50 * ((k * 37) % 3)) * clamp(leaks * 1.4 - k * 0.12)
            if ln <= 2: continue
            d.line([(sx, sy), (sx, sy + ln)], fill=A(MOL_HI, alpha), width=7)
            d.ellipse((sx - 6, sy + ln - 6, sx + 6, sy + ln + 8), fill=A(MOL_HI, alpha))
            drop = ((t * 0.9 + k * 0.29) % 1)
            dy = sy + ln + drop * 90
            d.ellipse((sx - 5, dy - 5, sx + 5, dy + 7), fill=A(AMBER, alpha * (1 - drop)))
    if paint > 0:
        px = x0 + w * clamp(paint)
        pb = [(min(x, px), y) for x, y in body]
        d.polygon(pb, fill=A(PAINT, alpha))
        if paint < 1:  # brush
            d.rounded_rectangle((px - 10, top - 30, px + 26, base + 30), radius=8, fill=A((60, 40, 22), alpha))
            d.rectangle((px + 26, (top + base) / 2 - 12, px + 120, (top + base) / 2 + 12), fill=A(DIM, alpha))
    d.ellipse((x0, top - eh / 2, x1, top + eh / 2), fill=A((96, 90, 80), alpha), outline=A(STEEL_HI, alpha), width=3)
    d.line([(x0, top), (x0, base)], fill=A(STEEL_HI, alpha), width=3)
    d.line([(x1, top), (x1, base)], fill=A(STEEL_HI, alpha), width=3)
    d.arc((x0, base - eh / 2, x1, base + eh / 2), 0, 180, fill=A(STEEL_HI, alpha), width=3)


BLD = [(110, 120, 190), (236, 96, 250), (338, 140, 160), (486, 110, 230), (604, 128, 180), (740, 100, 270), (848, 92, 200)]


def buildings(d, base, alpha=1.0, fall=None, col=(52, 40, 30)):
    for i, (x, w, h) in enumerate(BLD):
        f = fall[i] if fall else 0.0
        hh = h * (1 - 0.55 * f)
        sk = 50 * f * (1 if i % 2 else -1)
        poly = [(x, base), (x + w, base), (x + w + sk, base - hh), (x + sk, base - hh)]
        d.polygon(poly, fill=A(col, alpha))
        d.line(poly + [poly[0]], fill=A(DIM, alpha * 0.8), width=2)
        for r in range(int(hh // 46)):
            wy = base - 30 - r * 46
            if wy < base - hh + 18: break
            for c in range(int((w - 20) // 34)):
                wx = x + 16 + c * 34 + sk * (base - wy) / max(1, hh)
                lit = ((i * 7 + r * 3 + c) % 4 == 0)
                d.rectangle((wx, wy - 18, wx + 14, wy), fill=A(GOLD if lit else (30, 23, 17), alpha * (0.55 if lit else 1)))


def clock(d, cx, cy, r, minutes, alpha=1.0):
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=A((34, 25, 18), alpha), outline=A(GOLD, alpha), width=8)
    for k in range(12):
        a = k * math.pi / 6
        r1 = r * (0.78 if k % 3 == 0 else 0.86)
        d.line([(cx + math.sin(a) * r1, cy - math.cos(a) * r1), (cx + math.sin(a) * r * 0.94, cy - math.cos(a) * r * 0.94)],
               fill=A(CREAM, alpha), width=8 if k % 3 == 0 else 4)
    ha = (minutes / 60) * math.pi / 6
    ma = minutes / 60 * 2 * math.pi
    d.line([(cx, cy), (cx + math.sin(ha) * r * 0.5, cy - math.cos(ha) * r * 0.5)], fill=A(CREAM, alpha), width=14)
    d.line([(cx, cy), (cx + math.sin(ma) * r * 0.8, cy - math.cos(ma) * r * 0.8)], fill=A(RED, alpha), width=8)
    d.ellipse((cx - 14, cy - 14, cx + 14, cy + 14), fill=A(GOLD, alpha))


def gauge(d, cx, cy, r, v, vmax=50, alpha=1.0):
    d.arc((cx - r, cy - r, cx + r, cy + r), 150, 390, fill=A((60, 46, 34), alpha), width=24)
    ang = 150 + 240 * clamp(v / vmax)
    if v > 0.2:
        d.arc((cx - r, cy - r, cx + r, cy + r), 150, ang, fill=A(AMBER, alpha), width=24)
    for k in range(0, vmax + 1, 10):
        a = math.radians(150 + 240 * k / vmax)
        d.line([(cx + math.cos(a) * (r - 40), cy + math.sin(a) * (r - 40)), (cx + math.cos(a) * (r - 18), cy + math.sin(a) * (r - 18))],
               fill=A(CREAM, alpha), width=5)
    a = math.radians(ang)
    d.line([(cx, cy), (cx + math.cos(a) * (r - 30), cy + math.sin(a) * (r - 30))], fill=A(RED, alpha), width=10)
    d.ellipse((cx - 18, cy - 18, cx + 18, cy + 18), fill=A(RED, alpha))


def thermo(d, x, y0, y1, level, alpha=1.0):
    d.rounded_rectangle((x - 26, y0, x + 26, y1), radius=26, fill=A((34, 25, 18), alpha), outline=A(CREAM, alpha), width=5)
    d.ellipse((x - 50, y1 - 30, x + 50, y1 + 70), fill=A((34, 25, 18), alpha), outline=A(CREAM, alpha), width=5)
    d.ellipse((x - 38, y1 - 18, x + 38, y1 + 58), fill=A(RED, alpha))
    top = y1 - (y1 - y0 - 24) * level
    d.rectangle((x - 13, top, x + 13, y1), fill=A(RED, alpha))
    for k in range(9):
        ty = y0 + 30 + k * (y1 - y0 - 50) / 8
        d.line([(x + 30, ty), (x + (52 if k % 2 == 0 else 42), ty)], fill=A(CREAM, alpha), width=3)


def horse(d, x, y, s, col, bob=0.0):
    c = col
    d.ellipse((x - 95 * s, y - 150 * s, x + 85 * s, y - 80 * s), fill=c)
    d.polygon([(x + 40 * s, y - 140 * s), (x + 75 * s, y - 120 * s), (x + 125 * s, y - 205 * s + bob), (x + 95 * s, y - 225 * s + bob)], fill=c)
    d.ellipse((x + 85 * s, y - 238 * s + bob, x + 160 * s, y - 195 * s + bob), fill=c)
    d.polygon([(x + 92 * s, y - 228 * s + bob), (x + 100 * s, y - 258 * s + bob), (x + 110 * s, y - 226 * s + bob)], fill=c)
    for lx in (-70, -45, 45, 68):
        d.line([(x + lx * s, y - 95 * s), (x + lx * s, y)], fill=c, width=max(3, int(14 * s)))
    d.line([(x - 92 * s, y - 132 * s), (x - 125 * s, y - 70 * s)], fill=c, width=max(3, int(12 * s)))


def icon(d, x, y, sz, col):
    hr = sz * 0.22
    d.ellipse((x - hr, y - sz * 0.5 - hr, x + hr, y - sz * 0.5 + hr), fill=col)
    d.rounded_rectangle((x - sz * 0.3, y - sz * 0.22, x + sz * 0.3, y + sz * 0.5), radius=int(sz * 0.18), fill=col)


def wave_poly(crest, wh, flood, base, x0=44, x1=1036):
    pts = []
    for x in range(int(x0), int(x1) + 1, 8):
        if x <= crest:
            h = flood + (wh - flood) * math.exp(-((crest - x) / 260) ** 2)
            h += 6 * math.sin(x * 0.05 + crest * 0.02)
        else:
            h = wh * math.exp(-((x - crest) / 70) ** 2)
        pts.append((x, base - max(0, h)))
    return [(x0, base)] + pts + [(x1, base)]


def drips(d, x0, x1, y, t, start, col):
    for k in range(7):
        q = p(t, start + k * 0.12, 1.6)
        if q <= 0: continue
        x = x0 + (x1 - x0) * ((k * 0.61803) % 1)
        ln = (50 + 70 * ((k * 0.37) % 1)) * eo(q)
        wd = 14 + (k % 3) * 4
        d.rounded_rectangle((x - wd / 2, y - 10, x + wd / 2, y + ln), radius=int(wd / 2), fill=col + (255,))
        d.ellipse((x - wd * 0.75, y + ln - wd * 0.6, x + wd * 0.75, y + ln + wd * 0.9), fill=col + (255,))


def shake(L, dx, dy):
    if abs(dx) < 0.5 and abs(dy) < 0.5: return
    tmp = L.copy()
    L.paste((0, 0, 0, 0), (0, 0, W, H))
    comp(L, tmp, dx, dy)


# ---------- scenes (t is local; spoken-word times noted as global) ----------
def s1(L, d, t, G, T):  # 0.0 - 5.4
    place(L, timg('1919', 'anton', 560, AMBER, shadow=False), CX, 900, a=0.08 * clamp(t * 3), s=1.08 - 0.08 * eo(t / T))
    rise(L, timg('In 1919,', 'cardoi', 84, GOLD), CX, 470, t, 0.25, 0.4)
    pop(L, timg('A WAVE OF', 'anton', 130, CREAM), CX, 640, t, 1.75)
    if t > 2.6: drips(d, CX - 330, CX + 330, 880, t, 2.6, MOL_HI)
    pop(L, timg('MOLASSES', 'anton', 210, AMBER), CX, 820, t, 2.3)
    pop(L, timg('KILLED', 'anton', 120, CREAM), CX, 1110, t, 3.0)
    pop(L, timg('21 PEOPLE', 'anton', 170, RED), CX, 1265, t, 3.5)
    rise(L, timg('in Boston.', 'cardoi', 72, GOLD), CX, 1420, t, 4.65, 0.4)


def s2(L, d, t, G, T):  # 5.4 - 9.1  "January 15th" 5.7 / "lunchtime by the harbor" 7.4
    q = p(t, 0.25, 0.45)
    if q > 0:
        s = 0.6 + 0.4 * eback(q)
        cw, ch = 430 * s, 450 * s
        cy = 640
        d.rounded_rectangle((CX - cw / 2, cy - ch / 2, CX + cw / 2, cy + ch / 2), radius=int(26 * s), fill=A((236, 222, 192), clamp(q * 2.5)))
        d.rounded_rectangle((CX - cw / 2, cy - ch / 2, CX + cw / 2, cy - ch / 2 + 110 * s), radius=int(26 * s), fill=A(RED, clamp(q * 2.5)))
        d.rectangle((CX - cw / 2, cy - ch / 2 + 80 * s, CX + cw / 2, cy - ch / 2 + 110 * s), fill=A(RED, clamp(q * 2.5)))
        for k in (-1, 1):
            d.ellipse((CX + k * 120 * s - 14, cy - ch / 2 - 18, CX + k * 120 * s + 14, cy - ch / 2 + 10), fill=A(INK, clamp(q * 2.5)))
        place(L, timg('JANUARY', 'anton', int(66 * s) or 1, (250, 238, 214), shadow=False), CX, cy - ch / 2 + 56 * s, a=clamp(q * 2.5))
        place(L, timg('15', 'anton', int(220 * s) or 1, INK, shadow=False), CX, cy + 30 * s, a=clamp(q * 2.5))
        place(L, timg('1919', 'cardob', int(52 * s) or 1, (90, 60, 40), shadow=False), CX, cy + 170 * s, a=clamp(q * 2.5))
    rise(L, timg('LUNCHTIME, BY THE HARBOR', 'cardob', 52, GOLD, track=3), CX, 960, t, 1.95, 0.5)
    q = eo(p(t, 2.0, 0.7))
    if q > 0:
        base = 1270
        buildings(d, base, alpha=q, col=(46, 36, 27))
        tank(d, 690, base, 150, 190, alpha=q)
        for k in range(4):
            y = base + 40 + k * 38
            pts = [(x, y + 6 * math.sin(x * 0.03 + G * 2 + k)) for x in range(70, 1011, 10)]
            d.line(pts, fill=A(GOLD, q * (0.55 - k * 0.1)), width=3)


def s3(L, d, t, G, T):  # 9.1 - 15.45 "steel tank" 9.4 / "50 ft tall" 10.4 / "2.3 million gallons" 12.4-14.3
    pop(L, timg('A STEEL TANK', 'anton', 120, CREAM), CX, 330, t, 0.3)
    base, h, w, cx = 1400, 560, 390, 470
    q = eo(p(t, 0.3, 0.6))
    lvl = 0.93 * eio(p(t, 2.9, 2.4))
    tank(d, cx, base + (1 - q) * 120, w, h, level=lvl, alpha=q)
    figure(d, 205, base, 0.30, G, energy=0.0, color=CREAM, alpha=int(255 * q))
    rq = eo(p(t, 1.2, 0.7))
    if rq > 0:
        rx = cx + w / 2 + 70
        top = base - h * rq
        d.line([(rx, base), (rx, top)], fill=A(GOLD, 1), width=5)
        for k in range(11):
            ty = base - k * h / 10
            if ty < top - 1: break
            d.line([(rx - (22 if k % 5 == 0 else 12), ty), (rx, ty)], fill=A(GOLD, 1), width=4)
    pop(L, timg('50 FT', 'anton', 92, GOLD), cx + w / 2 + 100, base - h - 60, t, 1.4)
    if t > 3.0:
        n = 2_300_000 * eo(p(t, 3.0, 2.2))
        place(L, timg(f'{int(round(n / 1000) * 1000):,}', 'anton', 140, AMBER), CX, 590, a=clamp((t - 3.0) * 5))
        rise(L, timg('GALLONS OF MOLASSES', 'cardob', 44, GOLD, track=6), CX, 705, t, 3.0, 0.4)
        rise(L, timg('about', 'cardoi', 50, CREAM), CX, 478, t, 2.9, 0.3)


def s4(L, d, t, G, T):  # 15.45 - 21.35 "leaked since day one" 15.7-17.3 / "reportedly painted it brown" 18.0-19.7 / "so leaks wouldn't show" 19.8
    pop(L, timg('IT LEAKED', 'anton', 140, CREAM), CX, 360, t, 0.3)
    rise(L, timg('from day one.', 'cardoi', 64, GOLD), CX, 490, t, 1.2, 0.4)
    paint = eio(p(t, 3.0, 1.5))
    tank(d, CX, 1330, 340, 400, leaks=p(t, 0.4, 1.6), paint=paint, t=G)
    if t > 2.1:
        rise(L, timg('So, reportedly, they painted it', 'cardo', 52, CREAM), CX, 610, t, 2.15, 0.4)
        pop(L, timg('BROWN.', 'anton', 170, AMBER), CX, 760, t, 3.7)
    rise(L, timg('…so the leaks wouldn’t show.', 'cardoi', 62, GOLD), CX, 1460, t, 4.35, 0.5)


def s5(L, d, t, G, T):  # 21.35 - 24.35 "around 12:30" 21.7-23.1 / "it burst" 23.6
    rise(L, timg('AT AROUND', 'cardob', 52, GOLD, track=8), CX, 380, t, 0.2, 0.4)
    mins = 20 + 10 * eio(p(t, 0.3, 1.4))
    clock(d, CX, 740, 230, mins)
    pop(L, timg('12:30 PM', 'anton', 120, CREAM), CX, 1080, t, 0.75)
    pop(L, timg('IT BURST.', 'anton', 210, RED), CX, 1310, t, 2.25, 0.3)
    b = p(t, 2.25, 0.75)
    if 0 < b < 1:
        for k in range(10):
            a = k * 2 * math.pi / 10 + 0.3
            r0, r1 = 250 + 60 * b, 250 + 260 * eo(b)
            d.line([(CX + math.cos(a) * r0, 740 + math.sin(a) * r0), (CX + math.cos(a) * r1, 740 + math.sin(a) * r1)],
                   fill=A(AMBER, 1 - b), width=10)
        fl = Image.new('RGBA', (W, H), (255, 236, 200, int(120 * (1 - b) ** 2)))
        L.alpha_composite(fl)
        amp = 26 * (1 - b)
        shake(L, amp * math.sin(t * 90), amp * math.cos(t * 77))


def s6(L, d, t, G, T):  # 24.35 - 31.95 "sticky wave" 24.7 / "25 ft high" 26.7-28.2 / "tore through" 28.5 / "35 mph" 30.0-31.3
    base = 1400
    buildings(d, base, alpha=1.0)
    crest = -150 + 1250 * eio(p(t, 0.2, 7.0))
    wh = 300 * eo(p(t, 0.2, 1.2))
    d.polygon(wave_poly(crest, wh, 120, base), fill=A(MOL, 1))
    pts = wave_poly(crest, wh, 120, base)[1:-1]
    d.line(pts, fill=A(MOL_HI, 1), width=7)
    for k in range(6):
        fx = crest - 40 - k * 90
        if 60 < fx < 1020:
            fy = base - 120 - 20 * math.sin(G * 3 + k)
            d.ellipse((fx - 6, fy - 6, fx + 6, fy + 6), fill=A(AMBER, 0.8))
    fa = 1 - p(t, 4.0, 0.3)
    bq = eo(p(t, 1.7, 0.5)) * fa
    if bq > 0 and 60 < crest + 70 < 1000:
        bx = crest + 75
        d.line([(bx, base), (bx, base - wh)], fill=A(GOLD, bq), width=4)
        for yy in (base, base - wh):
            d.line([(bx - 14, yy), (bx + 14, yy)], fill=A(GOLD, bq), width=4)
    pop(L, timg('A STICKY WAVE', 'anton', 120, CREAM), CX, 360, t, 0.35)
    if t < 4.0:
        rise(L, timg('by some accounts', 'cardoi', 56, GOLD), CX, 510, t, 1.45, 0.4)
        pop(L, timg('25 FEET HIGH', 'anton', 150, AMBER), CX, 650, t, 2.35)
    elif fa > 0:
        place(L, timg('by some accounts', 'cardoi', 56, GOLD), CX, 510, a=fa)
        place(L, timg('25 FEET HIGH', 'anton', 150, AMBER), CX, 650, a=fa)
    gq = eo(p(t, 4.3, 0.5))
    if gq > 0:
        v = 35 * eio(p(t, 5.4, 1.4))
        gauge(d, CX, 780, 210, v, alpha=gq)
        place(L, timg(f'{int(round(v))}', 'anton', 130, CREAM), CX, 820, a=gq)
        place(L, timg('MPH', 'cardob', 44, GOLD, track=6), CX, 920, a=gq)
        rise(L, timg('through the streets', 'cardoi', 60, GOLD), CX, 470, t, 4.2, 0.4)


def s7(L, d, t, G, T):  # 31.95 - 35.8 "crushed buildings" 32.5-33.5 / "buckled the elevated railway" 34.0-35.6
    base = 1400
    fall = [eio(p(t, 0.5 + 0.11 * i, 0.5)) for i in range(len(BLD))]
    buildings(d, base, fall=fall)
    sag = eo(p(t, 2.2, 0.8))
    def sy(x): return 960 + sag * 150 * max(0, 1 - abs(x - 560) / 280)
    for px in (170, 360, 560, 760, 920):
        lean = sag * (px - 560) / 280 * -40 if abs(px - 560) < 280 else 0
        d.rectangle((px - 12 + lean, sy(px) + 44, px + 12 + lean, base), fill=A((88, 80, 70), 1))
    xs = list(range(90, 991, 10))
    d.line([(x, sy(x)) for x in xs], fill=A(STEEL_HI, 1), width=8)
    d.line([(x, sy(x) + 44) for x in xs], fill=A(STEEL_HI, 1), width=8)
    for k in range(0, 900, 60):
        xa, xb = 90 + k, 120 + k
        if xb > 990: break
        d.line([(xa, sy(xa)), (xb, sy(xb) + 44)], fill=A(STEEL_HI, 0.8), width=4)
        d.line([(xb, sy(xb) + 44), (xb + 30, sy(xb + 30))], fill=A(STEEL_HI, 0.8), width=4)
    d.polygon(wave_poly(1400, 0, 130, base), fill=A(MOL, 1))
    pop(L, timg('CRUSHED BUILDINGS', 'anton', 118, CREAM), CX, 370, t, 0.55)
    pop(L, timg('BUCKLED THE RAILWAY', 'anton', 104, RED), CX, 530, t, 2.05)
    rise(L, timg('the elevated line above the street', 'cardoi', 48, GOLD), CX, 650, t, 2.5, 0.4)


def s8(L, d, t, G, T):  # 35.8 - 42.95 "cold made it worse" 36.1-37.6 / "January air" 38.0 / "thickened like glue" 39.3-41.0 / "trapping people and horses" 41.3-42.7
    pop(L, timg('THEN THE COLD', 'anton', 120, CREAM), CX, 360, t, 0.3)
    pop(L, timg('MADE IT WORSE.', 'anton', 120, RED), CX, 500, t, 1.0)
    lvl = 0.75 - 0.5 * eio(p(t, 2.0, 2.0))
    thermo(d, 190, 640, 1000, lvl, alpha=eo(p(t, 1.8, 0.4)))
    rise(L, timg('January air', 'cardoi', 58, GOLD), 590, 680, t, 2.2, 0.4)
    pop(L, timg('THICK', 'anton', 170, AMBER), 590, 830, t, 4.15)
    pop(L, timg('LIKE GLUE.', 'anton', 110, CREAM), 590, 990, t, 4.75)
    surf = 1265
    vis = eo(p(t, 5.4, 0.5))
    if vis > 0:
        for k, fx in enumerate((210, 470, 860)):
            sink = 20 * p(t, 5.6, 1.5)
            figure(d, fx, 1300 + sink, 0.62, G, ph=k * 0.7, energy=0.22, color=CREAM if k != 1 else RED, alpha=int(255 * vis))
        horse(d, 640, 1300 + 20 * p(t, 5.6, 1.5), 0.95, A(CREAM, vis * 0.9), bob=8 * math.sin(G * 5))
    pts = [(x, surf + 5 * math.sin(x * 0.02 + G * 0.6)) for x in range(44, 1037, 8)]
    d.polygon([(44, 1460)] + pts + [(1036, 1460)], fill=A(MOL, 1))
    d.line(pts, fill=A(MOL_HI, 1), width=6)
    rise(L, timg('trapping people and horses', 'cardoi', 56, GOLD), CX, 1420, t, 5.5, 0.4)


def s9(L, d, t, G, T):  # 42.95 - 47.1 "21 dead" 43.2-44.4 / "about 150 injured" 45.0-46.9
    pop(L, timg('21', 'anton', 210, RED), CX, 400, t, 0.25)
    rise(L, timg('DEAD', 'cardob', 50, CREAM, track=10), CX, 545, t, 0.9, 0.3)
    for i in range(21):
        q = p(t, 0.3 + i * 0.03, 0.25)
        if q <= 0: continue
        r, c = divmod(i, 7)
        icon(d, CX - 3 * 76 + c * 76, 650 + r * 74, 50 * (0.6 + 0.4 * eback(q)), A(RED, q))
    pop(L, timg('ABOUT 150', 'anton', 120, CREAM), CX, 925, t, 2.05)
    rise(L, timg('INJURED', 'cardob', 50, GOLD, track=10), CX, 1035, t, 2.5, 0.3)
    for i in range(150):
        q = p(t, 2.2 + i * 0.009, 0.2)
        if q <= 0: continue
        r, c = divmod(i, 15)
        icon(d, CX - 7 * 52 + c * 52, 1125 + r * 36, 22, A(CREAM, 0.85 * q))


def s10(L, d, t, G, T):  # 47.1 - 51.75 "company blamed anarchists" 47.4-49.0 / "court blamed the tank" 49.6-51.5
    pop(L, timg('WHO WAS TO BLAME?', 'anton', 110, CREAM), CX, 360, t, 0.1)
    c1 = card('THE COMPANY SAID', DIM, 'ANARCHISTS', 'Their claim: sabotage.')
    c2 = card('THE COURT, 1925', GOLD, 'THE TANK', 'Unsafe. The company paid.')
    q1 = eo(p(t, 0.5, 0.5)); q2 = eo(p(t, 2.5, 0.5))
    dim = eo(p(t, 3.2, 0.4))
    if q1 > 0: place(L, c1, CX - (1 - q1) * 500, 690, a=q1 * (1 - 0.45 * dim))
    if dim > 0:
        x0, x1 = CX - 330, CX - 330 + 600 * dim
        d.line([(x0, 712), (x1, 712 - 30 * dim)], fill=A(RED, 1), width=12)
    if q2 > 0: place(L, c2, CX + (1 - q2) * 500, 1060, a=q2, s=1 + 0.04 * dim)


def s11(L, d, t, G, T):  # 51.75 - 55.55 "locals say that on hot days" 52.0-53.9 / "you can still smell it" 54.2-55.4
    rise(L, timg('Locals say…', 'cardoi', 70, CREAM), CX, 360, t, 0.25, 0.4)
    q = eo(p(t, 0.9, 0.6))
    if q > 0:
        cy = 640
        for k in range(14):
            a = k * 2 * math.pi / 14 + G * 0.3
            d.line([(CX + math.cos(a) * 130, cy + math.sin(a) * 130), (CX + math.cos(a) * (150 + 50 * q), cy + math.sin(a) * (150 + 50 * q))],
                   fill=A(GOLD, q), width=10)
        d.ellipse((CX - 110 * q, cy - 110 * q, CX + 110 * q, cy + 110 * q), fill=A(AMBER, 1))
    pop(L, timg('ON HOT DAYS', 'anton', 120, GOLD), CX, 900, t, 1.4)
    buildings(d, 1300, alpha=1.0)
    sq = p(t, 2.3, 0.4)
    if sq > 0:
        for k in range(6):
            x0 = 150 + k * 140
            for j in range(3):
                life = ((G * 0.5 + k * 0.23 + j / 3) % 1)
                y = 1240 - life * 230
                pts = [(x0 + 18 * math.sin((y - yy) * 0.06 + k), yy) for yy in range(int(y), int(y) + 60, 6)]
                d.line(pts, fill=A(AMBER, sq * math.sin(math.pi * life)), width=6)
    rise(L, timg('YOU CAN STILL SMELL IT.', 'anton', 92, AMBER), CX, 1430, t, 2.45, 0.4)


def s12(L, d, t, G, T):  # 55.55 - end "Follow for a forgotten story every day" 55.8-58.6
    pop(L, timg('FOLLOW', 'anton', 180, CREAM), CX, 520, t, 0.25)
    rise(L, timg('for a forgotten story', 'cardoi', 70, GOLD), CX, 680, t, 0.85, 0.4)
    pop(L, timg('EVERY DAY.', 'anton', 140, RED), CX, 830, t, 2.4)
    q = eo(p(t, 0.4, 0.6))
    tank(d, CX, 1360, 230, 300, level=0.6, leaks=1.0, t=G, alpha=q)


CUTS = [0.0, 5.4, 9.1, 15.45, 21.35, 24.35, 31.95, 35.8, 42.95, 47.1, 51.75, 55.55, 59.3]
FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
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
