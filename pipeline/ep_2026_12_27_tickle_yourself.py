"""Why you can't tickle yourself (18:00 slot, 2026-12-27, EVERYDAY FUN FACTS, cartoon style).
Look: bright flat palette over slow diagonal CANDY STRIPES with drifting FEATHERS (new background device), thick dark
outlines, Archivo Black outlined captions + Comic Relief bubbles. Devices: an original round BLOB kid with stubby arms
who tries to tickle itself (flat "meh" face, rolling TUMBLEWEED gag), a BRAIN character with a glowing CEREBELLUM bump,
a PAPER-PLANE "COPY" memo flying from hand to brain, a fortune-teller TURBAN + CRYSTAL BALL showing the touch, a vertical
TICKLE-O-METER sliding down/up, a "YEP, SAW THAT COMING" bubble, a sneaky second blob with a FEATHER + alarm light,
HA-HA letters exploding, a boxy TICKLE ROBOT with a feather arm, a big red BUTTON, a STOPWATCH with a 0.2 s wedge,
a PILLOW FIGHT, escalating PUSH ARROWS bar staircase, comment bubble, CTA with confetti.
Helpers (text, bubbles, bursts, faces) come from the 2026-12-25 episode.
Usage: python3 ep_2026_12_27_tickle_yourself.py stills g1 g2 ... | scene i | total
"""
import os, sys, math, random
from PIL import Image, ImageDraw
import render as R
from render import place, p, eo, eio, eback, clamp, CX, W, H
from ep_2026_12_25_pen_cap_hole import (ct, bubble, burst, chip, squash, show, wob, face, arrow, rot, E, A,
                                        mix, lerp, F_COM, YEL, MINT, CORAL, SKY, CREAM, OUT, WHITE, OW, STEEL)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-27-1800')
os.makedirs(R.HERE, exist_ok=True)

PINK = (255, 150, 180); PINK_D = (226, 100, 140); LILAC = (178, 140, 230); ROBO = (120, 200, 240)
RED_B = (235, 60, 60); GLASSB = (190, 230, 255); TUMB = (196, 150, 90); PILLOW = (255, 244, 220)

BGS = [(255, 241, 196), (255, 222, 228), (210, 246, 234), (255, 236, 200), (205, 233, 255), (255, 241, 196),
       (255, 222, 228), (210, 246, 234), (205, 233, 255), (255, 236, 200), (255, 241, 196), (255, 222, 228),
       (210, 246, 234), (255, 241, 196)]


def make_bg():
    return Image.new('RGBA', (W, H), BGS[0] + (255,))


def scene_of(G):
    for i in range(len(CUTS) - 1):
        if G < CUTS[i + 1]: return i
    return len(CUTS) - 2


FE = [(random.Random(k).uniform(40, W - 40), random.Random(k + 300).uniform(0, 1), random.Random(k + 600).uniform(0.6, 1.0),
       random.Random(k + 900).uniform(0.015, 0.035)) for k in range(12)]


def feather(d, x, y, s, ang, col=YEL, a=1.0, ow=6):
    """original feather: leaf shape with a quill and side notches"""
    pts = [(0, -120), (34, -80), (42, -20), (30, 40), (8, 90), (-8, 90), (-30, 40), (-42, -20), (-34, -80)]
    P = rot(pts, ang, x, y, s)
    d.polygon(P, fill=A(col, a), outline=A(OUT, a), width=ow)
    q = rot([(0, -110), (0, 150)], ang, x, y, s)
    d.line(q, fill=A(OUT, a), width=max(3, int(7 * s)))
    for sg in (-1, 1):
        n = rot([(sg * 40, -10), (sg * 18, 4)], ang, x, y, s)
        d.line(n, fill=A(OUT, a), width=max(2, int(5 * s)))


def dust(G):
    base = BGS[scene_of(G)]
    lay = Image.new('RGBA', (W, H), base + (255,))
    d = ImageDraw.Draw(lay)
    band = 120
    off = (G * 20) % (2 * band)
    lite = mix(base, (255, 255, 255), 0.42)
    for k in range(-4, (W + H) // band + 4):
        if k % 2: continue
        x0 = k * band - off
        d.polygon([(x0, 0), (x0 + band, 0), (x0 + band - H, H), (x0 - H, H)], fill=lite + (255,))
    for x, ph, s, sp in FE:
        y = ((G * sp + ph) % 1) * (H + 300) - 150
        xx = x + math.sin(G * 1.2 + ph * 9) * 60
        feather(d, xx, y, 0.45 * s, math.sin(G * 1.5 + ph * 6) * 0.6, col=mix(base, CORAL, 0.25), ow=0)
    return lay


R.make_bg = make_bg
R.dust = dust


# ---------- characters & props ----------
def laugh_face(d, cx, fy, s, G):
    for sg in (-1, 1):
        x = cx + sg * 30 * s
        d.arc((x - 14 * s, fy - 10 * s, x + 14 * s, fy + 14 * s), 200, 340, fill=OUT, width=max(3, int(7 * s)))
    E(d, cx - 52 * s, fy + 22 * s, 13 * s, 8 * s, (246, 110, 140), 0)
    E(d, cx + 52 * s, fy + 22 * s, 13 * s, 8 * s, (246, 110, 140), 0)
    op = 0.7 + 0.3 * abs(math.sin(G * 18))
    d.chord((cx - 30 * s, fy + 10 * s, cx + 30 * s, fy + (10 + 50 * op) * s), 0, 180, fill=(120, 30, 60), outline=OUT,
            width=max(3, int(5 * s)))
    E(d, cx, fy + (24 + 26 * op) * s, 14 * s, 7 * s, (246, 110, 140), 0)


def meh_face(d, cx, fy, s, G, ph=0.0):
    bl = (G + ph) % 3.1 < 0.12
    for sg in (-1, 1):
        x = cx + sg * 30 * s
        if bl:
            d.line([(x - 10 * s, fy), (x + 10 * s, fy)], fill=OUT, width=max(3, int(6 * s)))
        else:
            d.chord((x - 13 * s, fy - 16 * s, x + 13 * s, fy + 16 * s), 0, 180, fill=OUT)
            d.line([(x - 15 * s, fy), (x + 15 * s, fy)], fill=OUT, width=max(3, int(6 * s)))
    d.line([(cx - 22 * s, fy + 38 * s), (cx + 22 * s, fy + 38 * s)], fill=OUT, width=max(3, int(7 * s)))


def blob(d, cx, by, s=1.0, sx=1.0, sy=1.0, G=0.0, mood='happy', col=CORAL, arms='down', ph=0.0, look=0.0, shake=0.0,
         hop=0.0):
    """original round blob kid: egg body, stubby feet, noodle arms; arms='tickle' wiggles both hands at its belly"""
    if sx <= 0.01: return
    cx += math.sin(G * 50 + ph) * 8 * shake
    by -= hop
    w, h = 300 * s * sx, 300 * s * sy
    top = by - h
    for sg in (-1, 1):  # feet
        E(d, cx + sg * w * 0.22, by + 6 * s, 46 * s * sx, 24 * s, mix(col, OUT, 0.3))
    # arms behind/over body
    sh_y = top + h * 0.55
    hands = []
    for sg in (-1, 1):
        x0 = cx + sg * w * 0.46
        if arms == 'tickle':
            wig = math.sin(G * 22 + sg) * 16 * s
            hx, hy = cx + sg * w * 0.12, top + h * 0.74 + wig
            mid = (cx + sg * w * 0.62, top + h * 0.82)
        elif arms == 'up':
            hx, hy = cx + sg * w * 0.7, top + h * 0.05 + math.sin(G * 9 + sg) * 14 * s
            mid = (cx + sg * w * 0.66, top + h * 0.35)
        elif arms == 'push':
            hx, hy = cx + sg * w * 0.75 if sg == int(math.copysign(1, look or 1)) else cx + sg * w * 0.55, sh_y
            mid = ((x0 + hx) / 2, sh_y - 6 * s)
        else:
            hx, hy = cx + sg * w * 0.62, top + h * 0.86 + math.sin(G * 4 + sg) * 6 * s
            mid = (cx + sg * w * 0.6, top + h * 0.7)
        hands.append((sg, x0, mid, hx, hy))
    if arms != 'tickle':
        for sg, x0, mid, hx, hy in hands:
            d.line([(x0, sh_y), mid, (hx, hy)], fill=OUT, width=int(30 * s), joint='curve')
            d.line([(x0, sh_y), mid, (hx, hy)], fill=col, width=int(16 * s), joint='curve')
            E(d, hx, hy, 24 * s, 24 * s, col, max(4, int(7 * s)))
    E(d, cx, top + h / 2, w / 2, h / 2, col, OW)
    E(d, cx - w * 0.2, top + h * 0.25, w * 0.09, h * 0.06, mix(col, WHITE, 0.55), 0)
    E(d, cx, top + h * 0.78, w * 0.22, h * 0.12, mix(col, WHITE, 0.3), 0)  # belly patch
    fy = top + h * 0.42
    if mood == 'laugh': laugh_face(d, cx, fy, s * 1.1, G)
    elif mood == 'meh': meh_face(d, cx, fy, s * 1.1, G, ph)
    else: face(d, cx, fy, s * 1.1, G, mood, look, ph)
    if arms == 'tickle':
        for sg, x0, mid, hx, hy in hands:
            d.line([(x0, sh_y), mid, (hx, hy)], fill=OUT, width=int(30 * s), joint='curve')
            d.line([(x0, sh_y), mid, (hx, hy)], fill=col, width=int(16 * s), joint='curve')
            for f in range(3):
                E(d, hx + (f - 1) * 14 * s, hy - 10 * s + abs(f - 1) * 6 * s, 10 * s, 16 * s, col, max(3, int(5 * s)))
            E(d, hx, hy, 22 * s, 20 * s, col, max(4, int(7 * s)))
    return (cx, top, w, h)


def brain(d, cx, cy, s=1.0, G=0.0, mood='happy', glow=0.0, turban=False, sx=1.0, sy=1.0, alarm=0.0):
    """original brain character: bumpy pink cloud, squiggle folds, striped cerebellum bump at the back-bottom"""
    if sx <= 0.01: return
    w, h = 340 * s * sx, 250 * s * sy
    # cerebellum (back = right side), drawn first
    cb_col = mix(PINK_D, MINT, glow)
    bx, byy = cx + w * 0.30, cy + h * 0.38
    rr = 70 * s * sx * (1 + 0.12 * glow * abs(math.sin(G * 8)))
    if glow > 0.05:
        E(d, bx, byy, rr * 1.6, rr * 1.2, A(mix(MINT, WHITE, 0.5), 0.5 * glow), 0)
    E(d, bx, byy, rr, rr * 0.7, cb_col, OW)
    for k in range(3):
        d.arc((bx - rr * 0.8, byy - rr * 0.5 + k * rr * 0.3, bx + rr * 0.8, byy + rr * 0.1 + k * rr * 0.3), 20, 160,
              fill=OUT, width=max(3, int(5 * s)))
    # stem
    d.rounded_rectangle((cx - 20 * s, cy + h * 0.3, cx + 30 * s, cy + h * 0.68), radius=int(20 * s), fill=PINK_D,
                        outline=OUT, width=OW)
    for dx, dy, r in ((-0.32, -0.05, 0.3), (-0.1, -0.28, 0.32), (0.18, -0.25, 0.32), (0.34, 0.0, 0.28),
                      (0.0, 0.12, 0.4), (-0.3, 0.2, 0.25)):
        E(d, cx + dx * w, cy + dy * h * 1.3, r * w, r * w * 0.8 * sy / sx, PINK, OW)
    for dx, dy, r in ((-0.32, -0.05, 0.3), (-0.1, -0.28, 0.32), (0.18, -0.25, 0.32), (0.34, 0.0, 0.28),
                      (0.0, 0.12, 0.4), (-0.3, 0.2, 0.25)):
        E(d, cx + dx * w, cy + dy * h * 1.3, r * w - OW, r * w * 0.8 * sy / sx - OW, PINK, 0)
    for k, (x0, y0) in enumerate(((-0.3, -0.25), (0.05, -0.38), (0.26, -0.15))):
        pts = [(cx + (x0 + i * 0.03) * w, cy + y0 * h + math.sin(i * 1.6 + k) * 10 * s) for i in range(6)]
        d.line(pts, fill=PINK_D, width=max(4, int(8 * s)), joint='curve')
    if turban:
        d.chord((cx - w * 0.5, cy - h * 0.95, cx + w * 0.5, cy - h * 0.05), 180, 360, fill=LILAC, outline=OUT, width=OW)
        for k in range(3):
            d.arc((cx - w * 0.5, cy - h * (0.95 - k * 0.12), cx + w * 0.5, cy - h * (0.05 - k * 0.12)), 200, 340,
                  fill=mix(LILAC, OUT, 0.35), width=max(3, int(6 * s)))
        E(d, cx, cy - h * 0.62, 26 * s, 30 * s, YEL, max(4, int(6 * s)))
        feather(d, cx + 10 * s, cy - h * 0.95, 0.5 * s, 0.3 + math.sin(G * 3) * 0.15, col=CORAL)
    if alarm > 0:
        on = (G * 6) % 1 < 0.5
        d.rounded_rectangle((cx - 40 * s, cy - h * 1.05, cx + 40 * s, cy - h * 0.7), radius=int(30 * s),
                            fill=RED_B if on else mix(RED_B, WHITE, 0.5), outline=OUT, width=OW)
        if on:
            for k in (-1, 1):
                d.line([(cx + k * 60 * s, cy - h * 0.95), (cx + k * 110 * s, cy - h * 1.1)], fill=OUT, width=10)
    face(d, cx - 10 * s, cy + h * 0.02, s * 0.95, G, mood, 0.0, 1.3)


def crystal(d, cx, cy, r, G, show_hand=1.0):
    d.rounded_rectangle((cx - r * 0.7, cy + r * 0.8, cx + r * 0.7, cy + r * 1.15), radius=20, fill=LILAC, outline=OUT,
                        width=OW)
    E(d, cx, cy, r, r, GLASSB, OW)
    E(d, cx, cy, r * 0.75, r * 0.75, A(mix(GLASSB, WHITE, 0.5), 0.8), 0)
    for k in range(3):
        a = G * 2 + k * 2.1
        E(d, cx + math.cos(a) * r * 0.55, cy + math.sin(a) * r * 0.55, 8, 8, WHITE, 0)
    if show_hand > 0:
        hand_icon(d, cx, cy + 10, 0.55 * show_hand, G)
    E(d, cx - r * 0.45, cy - r * 0.45, r * 0.14, r * 0.2, WHITE, 0)


def hand_icon(d, x, y, s, G, col=CORAL):
    """little original cartoon hand (four fingers) wiggling"""
    for f in range(4):
        fx = x - 45 * s + f * 30 * s
        wig = math.sin(G * 16 + f) * 8 * s
        d.rounded_rectangle((fx - 13 * s, y - 90 * s + wig, fx + 13 * s, y), radius=int(13 * s), fill=col, outline=OUT,
                            width=max(3, int(6 * s)))
    d.rounded_rectangle((x - 62 * s, y - 30 * s, x + 50 * s, y + 50 * s), radius=int(30 * s), fill=col, outline=OUT,
                        width=max(3, int(6 * s)))
    d.rounded_rectangle((x + 30 * s, y - 20 * s, x + 80 * s, y + 10 * s), radius=int(15 * s), fill=col, outline=OUT,
                        width=max(3, int(6 * s)))


def meter(L, d, cx, cy, h, val, t=0.0, lab_t=-1.0):
    """vertical TICKLE-O-METER: rounded tube, coloured fill rising, ticks"""
    w = 110
    d.rounded_rectangle((cx - w / 2 + 12, cy - h / 2 + 12, cx + w / 2 + 12, cy + h / 2 + 12), radius=50, fill=OUT)
    d.rounded_rectangle((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), radius=50, fill=WHITE, outline=OUT, width=OW)
    v = clamp(val)
    col = mix(SKY, CORAL, v)
    top = cy + h / 2 - 20 - (h - 40) * v
    if v > 0.02:
        d.rounded_rectangle((cx - w / 2 + 18, top, cx + w / 2 - 18, cy + h / 2 - 18), radius=30, fill=col)
    for k in range(1, 5):
        y = cy + h / 2 - k * h / 5
        d.line([(cx + w / 2 - 30, y), (cx + w / 2 - 6, y)], fill=OUT, width=6)
    if lab_t >= 0:
        show(L, chip('TICKLE-O-METER', YEL, 32), cx, cy + h / 2 + 60, t, lab_t)


def tumbleweed(d, x, y, r, G):
    a0 = G * 7
    for k in range(7):
        a = a0 + k * 0.9
        d.arc((x - r + k * 3, y - r + k * 2, x + r - k * 3, y + r - k * 2), math.degrees(a) % 360,
              (math.degrees(a) + 220) % 360, fill=TUMB, width=10)
    d.ellipse((x - r, y - r, x + r, y + r), outline=OUT, width=6)


def plane(d, x, y, s, ang, col=WHITE):
    pts = [(120, 0), (-80, -60), (-40, 0), (-80, 60)]
    d.polygon(rot(pts, ang, x, y, s), fill=col, outline=OUT, width=OW)
    d.line(rot([(120, 0), (-40, 0)], ang, x, y, s), fill=OUT, width=max(3, int(6 * s)))


def robot(d, cx, by, s=1.0, sx=1.0, sy=1.0, G=0.0, mood='happy', arm=0.0, feather_on=True):
    """original boxy tickle robot: square head with antenna bulb, screen face, long jointed arm with a feather"""
    if sx <= 0.01: return
    w, h = 300 * s * sx, 300 * s * sy
    top = by - h
    for sg in (-1, 1):
        d.rounded_rectangle((cx + sg * w * 0.25 - 26 * s, by - 10, cx + sg * w * 0.25 + 26 * s, by + 50 * s),
                            radius=int(12 * s), fill=STEEL, outline=OUT, width=6)
    d.rounded_rectangle((cx - w / 2 + 12, top + 12, cx + w / 2 + 12, by + 12), radius=int(40 * s), fill=OUT)
    d.rounded_rectangle((cx - w / 2, top, cx + w / 2, by), radius=int(40 * s), fill=ROBO, outline=OUT, width=OW)
    for k in range(3):
        E(d, cx - w * 0.25 + k * w * 0.25, by - h * 0.2, 16 * s, 16 * s, [CORAL, YEL, MINT][(k + int(G * 4)) % 3], 5)
    hh = 220 * s * sy; hw = 260 * s * sx; ht = top - hh + 10
    d.line([(cx, ht), (cx, ht - 70 * s)], fill=OUT, width=8)
    E(d, cx, ht - 80 * s, 22 * s, 22 * s, YEL if (G * 3) % 1 < 0.5 else CORAL, 6)
    d.rounded_rectangle((cx - hw / 2, ht, cx + hw / 2, ht + hh), radius=int(40 * s), fill=ROBO, outline=OUT, width=OW)
    d.rounded_rectangle((cx - hw * 0.38, ht + hh * 0.18, cx + hw * 0.38, ht + hh * 0.8), radius=int(26 * s),
                        fill=(40, 56, 90), outline=OUT, width=6)
    fy = ht + hh * 0.45
    for sg in (-1, 1):
        E(d, cx + sg * 36 * s, fy, 14 * s, 18 * s, MINT, 0)
    if mood == 'wow':
        E(d, cx, fy + 46 * s, 14 * s, 14 * s, MINT, 0)
    else:
        d.arc((cx - 30 * s, fy + 10 * s, cx + 30 * s, fy + 54 * s), 20, 160, fill=MINT, width=max(3, int(7 * s)))
    # arm: shoulder on the left side, reaches left
    shx, shy = cx - w / 2, top + h * 0.3
    ang = math.radians(200 + 30 * math.sin(arm * math.pi * 2))
    ex, ey = shx + math.cos(math.radians(150)) * 140 * s, shy - 60 * s
    hx, hy = ex + math.cos(ang) * 130 * s, ey + math.sin(ang) * 130 * s
    d.line([(shx, shy), (ex, ey), (hx, hy)], fill=OUT, width=int(34 * s), joint='curve')
    d.line([(shx, shy), (ex, ey), (hx, hy)], fill=STEEL, width=int(20 * s), joint='curve')
    E(d, ex, ey, 20 * s, 20 * s, YEL, 6)
    if feather_on:
        feather(d, hx - 30 * s, hy, 0.7 * s, -1.2 + math.sin(G * 14) * 0.35, col=YEL)
    return (hx, hy)


def big_button(d, cx, cy, s, press=0.0):
    d.rounded_rectangle((cx - 130 * s, cy, cx + 130 * s, cy + 70 * s), radius=int(24 * s), fill=STEEL, outline=OUT,
                        width=OW)
    dy = 30 * s * press
    E(d, cx, cy + dy, 95 * s, 48 * s, mix(RED_B, OUT, 0.25), OW)
    E(d, cx, cy - 18 * s + dy, 95 * s, 48 * s, RED_B, OW)
    E(d, cx - 30 * s, cy - 30 * s + dy, 22 * s, 10 * s, mix(RED_B, WHITE, 0.6), 0)


def stopwatch(d, cx, cy, r, frac, G, wedge=0.0):
    d.rounded_rectangle((cx - 26, cy - r - 60, cx + 26, cy - r + 6), radius=10, fill=STEEL, outline=OUT, width=OW)
    E(d, cx + 12, cy + 12, r + 18, r + 18, OUT, 0)
    E(d, cx, cy, r + 18, r + 18, CORAL, OW)
    E(d, cx, cy, r, r, WHITE, OW - 3)
    if wedge > 0:
        d.pieslice((cx - r * 0.85, cy - r * 0.85, cx + r * 0.85, cy + r * 0.85), -90, -90 + 72 * wedge, fill=YEL,
                   outline=OUT, width=5)
    for k in range(12):
        a = k * math.pi / 6
        d.line([(cx + math.sin(a) * r * 0.82, cy - math.cos(a) * r * 0.82),
                (cx + math.sin(a) * r * 0.95, cy - math.cos(a) * r * 0.95)], fill=OUT, width=6)
    a = frac * 2 * math.pi
    d.line([(cx, cy), (cx + math.sin(a) * r * 0.75, cy - math.cos(a) * r * 0.75)], fill=OUT, width=12)
    E(d, cx, cy, 16, 16, OUT, 0)


def pillow(d, cx, cy, s, ang, col=PILLOW):
    pts = [(-110, -70), (0, -55), (110, -70), (95, 0), (110, 70), (0, 55), (-110, 70), (-95, 0)]
    d.polygon(rot(pts, ang, cx, cy, s), fill=col, outline=OUT, width=OW)
    d.line(rot([(-60, 0), (60, 0)], ang, cx, cy, s), fill=mix(col, OUT, 0.3), width=5)


def haha(L, cx, cy, t, t0, G, n=8):
    if t < t0: return
    rnd = random.Random(3)
    for k in range(n):
        a = rnd.uniform(-math.pi * 0.95, -math.pi * 0.05)
        sp = rnd.uniform(260, 460)
        q = ((t - t0) * 0.9 + k / n) % 1
        x = cx + math.cos(a) * sp * q * 1.4
        y = cy + math.sin(a) * sp * q * 1.4
        im = ct('HA', int(70 + 30 * math.sin(k)), [CORAL, MINT, SKY, YEL][k % 4])
        place(L, im, x, y, a=clamp(min(q * 6, (1 - q) * 4)))


# ---------- scenes ----------
def s1(L, d, t, G, T):  # 0-3.70 Go on 0.1 / try 0.9 / tickle 1.2 / yourself 1.5 / Nothing 2.4 / right 3.1
    show(L, ct('TRY TO TICKLE', 92, CORAL), CX, 320, t, 0.85)
    wob(L, 'YOURSELF!', 120, SKY, CX, 450, t, G, 1.45)
    q = eback(p(t, 0.0, 0.5), 2.0)
    blob(d, CX, 1480 + (1 - q) * 700, 1.4, G=G, mood='happy' if t < 1.2 else ('wow' if t < 2.3 else 'meh'),
         arms='tickle' if t > 1.1 else 'down', ph=0.4)
    if t > 1.2:
        meter(L, d, 900, 1100, 420, 0.08 + 0.04 * math.sin(G * 9))
    if t > 2.35:
        show(L, ct('NOTHING...', 96, CREAM), CX, 640, t, 2.35)
        x = -120 + (t - 2.35) * 900
        tumbleweed(d, x, 1640 - abs(math.sin((t - 2.35) * 7)) * 60, 70, G)
    show(L, chip('RIGHT?', WHITE, 54), CX, 780, t, 3.05)


def s2(L, d, t, G, T):  # 3.70-5.05 Here's why 0.3-0.5
    show(L, burst("HERE'S WHY!", 92, YEL, tcol=CORAL, pad=0.95), CX, 520, t, 0.25)
    sx, sy = squash(p(t, 0.0, 0.5))
    hop = abs(math.sin(G * 6)) * 60
    blob(d, CX, 1500, 1.2, sx, sy, G, mood='wow', arms='up', hop=hop)
    for k in range(3):
        if t > 0.4 + k * 0.15:
            qq = squash(p(t, 0.4 + k * 0.15, 0.4))[0]
            if qq > 0:
                place(L, ct('?', int(100 * qq) + 1, [CORAL, MINT, SKY][k]), CX - 280 + k * 280,
                      900 + math.sin(G * 6 + k) * 15 - (k % 2) * 60)


def s3(L, d, t, G, T):  # 5.05-9.62 Every 0.15 / move 0.85 / brain 1.65 / secret 2.85 / copy 3.35 / plan 3.95
    show(L, ct('EVERY MOVE...', 90, CORAL), CX, 300, t, 0.1)
    bq = squash(p(t, 1.55, 0.5))
    brain(d, CX + 40, 760, 0.95, G, mood='happy', sx=bq[0], sy=bq[1])
    show(L, chip('YOUR BRAIN', PINK, 44), CX + 40, 540, t, 1.6, s1=2.7)
    sx, sy = squash(p(t, 0.0, 0.5))
    blob(d, CX - 120, 1560, 1.0, sx, sy, G, mood='happy', arms='up' if t > 0.8 else 'down', ph=1.0)
    if t > 2.8:
        q = eio(p(t, 2.8, 1.4))
        x = lerp(CX - 300, CX + 200, q); y = lerp(1250, 900, q) - math.sin(q * math.pi) * 200
        plane(d, x, y, 0.9, -0.5 + q * 0.4, col=WHITE)
        show(L, chip('COPY', CORAL, 40, WHITE), x, y - 90, t, 2.85)
        show(L, ct('SECRET COPY', 92, SKY), CX, 1100 if q < 0.5 else 1130, t, 2.9)
    show(L, ct('OF THE PLAN', 74, CREAM), CX, 420, t, 3.9)


def s4(L, d, t, G, T):  # 9.62-14.55 cerebellum 1.0 / thought 2.0 / predict 2.9 / touch 4.2 / feel 4.6
    glow = eio(p(t, 0.9, 0.6))
    turban = t > 2.8
    brain(d, CX - 40, 760, 1.15, G, mood='happy', glow=glow, turban=turban)
    if t > 0.95 and t < 2.8:
        arrow(d, CX + 330, 1060, CX + 160, 900, MINT, 22)
    show(L, ct('CEREBELLUM', 100, MINT), CX, 1150 if t < 2.8 else 300, t, 0.95)
    show(L, chip('SCIENTISTS THINK...', WHITE, 40), CX, 1270, t, 1.9, s1=2.75)
    if t > 2.8:
        cq = squash(p(t, 2.8, 0.5))
        if cq[0] > 0:
            crystal(d, CX - 40, 1330, 170 * cq[0], G, show_hand=clamp((t - 4.1) * 3))
        show(L, burst('PREDICTS', 66, YEL, tcol=CORAL, pad=0.85), CX + 290, 1080, t, 2.85)
        show(L, chip('THE TOUCH', CORAL, 44, WHITE), CX - 40, 1620, t, 4.15)


def s5(L, d, t, G, T):  # 14.55-20.95 own fingers 0.75-1.35 / brain goes 2.05 / yep 3.05 / saw 3.45 / coming 3.95 / turns 4.95 / down 5.75
    show(L, ct('YOUR OWN FINGERS', 80, CORAL), CX, 300, t, 0.7)
    bl = 1.0
    blob(d, CX - 170, 1600, 1.05, G=G, mood='meh' if t > 4.9 else 'happy', arms='tickle' if t > 1.3 else 'down', ph=2)
    brain(d, CX - 110, 640, 0.6, G, mood='happy', glow=0.7)
    if t > 2.9:
        show(L, bubble('Yep, saw that coming!', 54, 420), CX + 240, 600, t, 3.0)
    v = 0.15 + 0.6 * eo(p(t, 1.3, 0.6)) - 0.65 * eio(p(t, 4.9, 1.0))
    meter(L, d, 860, 1180, 520, v, t, 1.3)
    if t > 4.9:
        arrow(d, 720, 980, 720, 1260 + 60 * eo(p(t, 4.9, 0.5)), SKY, 22)
        show(L, ct('TURNED DOWN', 84, SKY), CX, 1640 if False else 420, t, 4.95)


def s6(L, d, t, G, T):  # 20.95-24.30 someone else 0.55 / tickles 1.15 / no warning 2.45-2.65
    show(L, ct('SOMEONE ELSE?', 92, CORAL), CX, 300, t, 0.45)
    blob(d, CX - 140, 1560, 1.0, G=G, mood='wow' if t > 1.1 else 'happy', arms='down', ph=3, look=0.8)
    sq = eo(p(t, 0.5, 0.7))
    sx = lerp(W + 200, CX + 230, sq)
    blob(d, sx, 1580, 0.8, G=G, mood='happy', col=MINT, arms='down', ph=1.7, look=-0.8)
    if sq > 0.2:
        feather(d, sx - 180, 1350, 0.9, -1.0 + math.sin(G * 14) * 0.4, col=YEL)
    brain(d, CX - 40, 880, 0.8, G, mood='wow' if t > 2.3 else 'happy', alarm=1.0 if t > 2.35 else 0.0)
    show(L, burst('NO WARNING!', 70, YEL, tcol=CORAL, pad=0.9), CX, 500, t, 2.4)


def s7(L, d, t, G, T):  # 24.30-25.60 Full tickle 0.3-0.6
    wob(L, 'FULL TICKLE!', 112, CORAL, CX, 330, t, G, 0.25)
    blob(d, CX - 60, 1560, 1.25, G=G, mood='laugh', arms='up', shake=1.0, ph=0.2)
    feather(d, CX + 250, 1300, 1.0, -1.1 + math.sin(G * 16) * 0.5, col=YEL)
    meter(L, d, 900, 900, 460, 0.98)
    haha(L, CX - 60, 1150, t, 0.2, G)


def s8(L, d, t, G, T):  # 25.60-28.40 Scientists 0.2 / built 1.2 / tickle robot 1.6-2.1
    show(L, ct('SCIENTISTS BUILT A', 74, CREAM), CX, 300, t, 0.15)
    wob(L, 'TICKLE ROBOT!', 104, SKY, CX, 430, t, G, 1.55)
    sx, sy = squash(p(t, 0.0, 0.5))
    robot(d, CX + 150, 1500, 1.1, sx, sy, G, mood='happy', arm=G * 0.8)
    # lab flask
    fq = squash(p(t, 0.4, 0.5))
    if fq[0] > 0:
        fx, fy = 200, 1500
        d.polygon([(fx - 30 * fq[0], fy - 230 * fq[1]), (fx + 30 * fq[0], fy - 230 * fq[1]), (fx + 110 * fq[0], fy),
                   (fx - 110 * fq[0], fy)], fill=MINT, outline=OUT, width=OW)
        for k in range(3):
            lf = (G * 0.9 + k / 3) % 1
            E(d, fx + math.sin(G * 3 + k) * 20, fy - 260 - lf * 200, 18 * (1 - lf) + 4, 18 * (1 - lf) + 4, WHITE, 5)


def s9(L, d, t, G, T):  # 28.40-31.15 copied 0.4 / own hand 1.0-1.2 / tiny delay 1.7-2.0
    show(L, ct('COPIES YOUR HAND', 80, CORAL), CX, 300, t, 0.35)
    press = max(0.0, math.sin((t - 0.5) * 6)) if t > 0.5 else 0.0
    blob(d, 220, 1600, 0.75, G=G, mood='happy', arms='down', ph=0.9, look=0.8)
    big_button(d, 300, 1320, 0.8, press)
    robot(d, CX + 250, 1520, 0.95, G=G, mood='happy', arm=G * 0.8)
    show(L, burst('+ TINY DELAY', 62, YEL, tcol=SKY, pad=0.85), CX, 640, t, 1.65)
    if t > 1.7:
        # dotted path from button to robot = the signal, travelling slowly
        q = clamp((t - 1.7) / 1.0)
        for k in range(8):
            if k / 8 < q:
                x = lerp(420, CX + 70, k / 7); y = lerp(1280, 1150, k / 7) - math.sin(k / 7 * math.pi) * 120
                E(d, x, y, 14, 14, CORAL, 5)


def s10(L, d, t, G, T):  # 31.15-33.95 about 0.15 / fifth of a second 0.55-1.0 / tickle 1.65 / came back 1.95-2.25
    show(L, chip('ABOUT', WHITE, 44), CX, 290, t, 0.1)
    show(L, ct('0.2 SECONDS', 104, SKY), CX, 410, t, 0.5)
    if t < 1.6:
        sq = squash(p(t, 0.0, 0.5))
        if sq[0] > 0:
            stopwatch(d, CX, 1000, 240 * sq[0], clamp((t - 0.4) / 1.0) * 0.2, G, wedge=clamp((t - 0.4) / 1.0))
        show(L, chip('1/5 s', YEL, 48), CX, 1360, t, 0.9)
    else:
        blob(d, CX - 80, 1580, 1.15, G=G, mood='laugh', arms='up', shake=1.0)
        robot(d, CX + 330, 1560, 0.6, G=G, mood='wow', arm=G)
        haha(L, CX - 80, 1200, t, 1.7, G, n=6)
        show(L, burst("IT'S BACK!", 82, CORAL, tcol=WHITE, pad=0.9), CX, 720, t, 1.95)


def s11(L, d, t, G, T):  # 33.95-36.55 same trick 0.25-0.65 / play fights 1.65-1.95
    show(L, ct('SAME TRICK...', 90, CREAM), CX, 300, t, 0.2)
    wob(L, 'PLAY FIGHTS?', 104, CORAL, CX, 430, t, G, 1.6)
    sx, sy = squash(p(t, 0.0, 0.5))
    sw = math.sin(G * 7)
    blob(d, CX - 210, 1580, 0.9, sx, sy, G, mood='happy', arms='up', ph=0.5, look=0.8)
    blob(d, CX + 230, 1580, 0.9, sx, sy, G, mood='happy', col=MINT, arms='up', ph=1.5, look=-0.8)
    if sx > 0.3:
        pillow(d, CX - 60 + sw * 40, 1080 + sw * 30, 0.9, 0.4 + sw * 0.5)
        pillow(d, CX + 100 - sw * 40, 1060 - sw * 30, 0.9, -0.4 + sw * 0.5, col=mix(PILLOW, SKY, 0.35))
        if abs(sw) > 0.85:
            show(L, burst('POF!', 54, YEL, tcol=CORAL, pad=0.8), CX + 20, 860, 1.0, 0.0)


def s12(L, d, t, G, T):  # 36.55-40.10 told 0.45 / push back just as hard 0.85-2.0 / kept pushing harder 2.35-2.95
    show(L, ct('PUSH BACK', 92, SKY), CX, 300, t, 0.8)
    show(L, chip('JUST AS HARD', WHITE, 48), CX, 420, t, 1.4)
    # escalating staircase of push arrows (alternating directions)
    n = int(clamp((t - 0.8) / 2.4) * 6) + 1
    for k in range(min(n, 6)):
        y = 1360 - k * 120
        ln = 120 + k * 60
        col = CORAL if k % 2 == 0 else MINT
        if k % 2 == 0:
            arrow(d, CX - ln / 2, y, CX + ln / 2, y, col, 22 + k * 5)
        else:
            arrow(d, CX + ln / 2, y, CX - ln / 2, y, col, 22 + k * 5)
    blob(d, 170, 1620, 0.7, G=G, mood='angry' if t > 2.3 else 'happy', arms='down', ph=0.2, look=0.8)
    blob(d, 880, 1620, 0.7, G=G, mood='angry' if t > 2.3 else 'happy', col=MINT, arms='down', ph=1.2, look=-0.8)
    if t > 2.3:
        wob(L, 'HARDER!', 110, CORAL, CX, 560, t, G, 2.35)
        show(L, ct('& HARDER!!', 70, MINT), CX, 680, t, 2.85)


def s13(L, d, t, G, T):  # 40.10-42.55 Who's 0.2 / most ticklish 0.5-0.9 / know 1.9
    show(L, bubble("Who's the most ticklish person you know?", 62, 700), CX, 520, t, 0.15)
    sx, sy = squash(p(t, 0.1, 0.5))
    blob(d, CX - 160, 1560, 1.0, sx, sy, G, mood='laugh' if (G % 1.2) < 0.6 else 'happy', arms='up', ph=0.4)
    feather(d, CX + 250, 1250, 1.1, -0.8 + math.sin(G * 10) * 0.4, col=YEL)
    show(L, chip('TELL ME IN THE COMMENTS', YEL, 38), CX, 1000, t, 1.0)


def s14(L, d, t, G, T):  # 42.55-46.0 Follow 0.15 / fun fact 0.65 / every day 1.35
    show(L, ct('FOLLOW', 150, CORAL), CX, 360, t, 0.1)
    show(L, ct('for a fun fact', 74, CREAM, path=F_COM, sw=7), CX, 520, t, 0.6, kind='rise')
    wob(L, 'EVERY DAY!', 120, MINT, CX, 660, t, G, 1.3)
    sx, sy = squash(p(t, 0.1, 0.5))
    blob(d, CX - 200, 1560, 0.85, sx, sy, G, mood='happy', arms='up', hop=abs(math.sin(G * 4.5)) * 40)
    brain(d, CX + 220, 1300 - abs(math.sin(G * 4.5 + 1.5)) * 30, 0.6, G, mood='happy', sx=sx, sy=sy)
    if t > 1.3:
        rnd = random.Random(5)
        for k in range(30):
            x0 = rnd.uniform(120, 920); vy = rnd.uniform(200, 420); ph = rnd.uniform(0, 6)
            y = 760 + (t - 1.3) * vy
            x = x0 + 30 * math.sin(G * 3 + ph)
            d.rectangle((x - 9, y - 5, x + 9, y + 5), fill=[YEL, MINT, CORAL, SKY][k % 4], outline=OUT, width=2)


FNS = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14]
CUTS = [0.0, 3.70, 5.05, 9.62, 14.55, 20.95, 24.30, 25.60, 28.40, 31.15, 33.95, 36.55, 40.10, 42.55, 46.0]
R.SCENES = [(f, CUTS[i + 1] - CUTS[i]) for i, f in enumerate(FNS)]
R.STARTS = CUTS[:-1]
R.TOTAL = CUTS[-1]

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        os.makedirs(f'{R.HERE}/stills', exist_ok=True)
        for g in map(float, sys.argv[2:]):
            si, tt = R.at_global(g)
            R.frame(si, tt).save(f'{R.HERE}/stills/g{g:05.1f}.png')
    elif mode == 'scene':
        R.render_scene(int(sys.argv[2]))
    elif mode == 'total':
        print(R.TOTAL, R.STARTS)
