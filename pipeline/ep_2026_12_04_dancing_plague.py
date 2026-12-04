"""v2: scenes re-timed to the narration (word timings from the transcript)."""
import os, sys, math
import render as R
from render import (timg, block, place, pop, rise, wobble, figure, note, cobbles, stage, card, crowd_pts,
                    p, eo, eio, eback, clamp, CX, CREAM, GOLD, RED, DIM)

R.HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', '2026-12-04')
os.makedirs(R.HERE, exist_ok=True)


def s1(L, d, t, G, T):
    place(L, timg('1518', 'anton', 560, GOLD, shadow=False), CX, 900, a=0.09 * clamp(t * 3), s=1.08 - 0.08 * eo(t / T))
    rise(L, timg('In 1518,', 'cardoi', 84, GOLD), CX, 520, t, 0.0, 0.4)
    pop(L, timg('AN ENTIRE CITY', 'anton', 140, CREAM), CX, 720, t, 1.4)
    pop(L, timg("COULDN'T STOP", 'anton', 150, CREAM), CX, 895, t, 2.55)
    wobble(L, 'DANCING.', 'anton', 215, RED, CX, 1110, t, G, 3.5)
    q = p(t, 3.8, 0.4)
    if q > 0:
        figure(d, CX, 1500, 0.95, G, color=RED, alpha=int(255 * q))


def s2(L, d, t, G, T):
    pop(L, timg('JULY 14, 1518', 'anton', 116, GOLD), CX, 420, t, 0.1)
    rise(L, timg('STRASBOURG', 'cardoi', 52, CREAM, track=10), CX, 300, t, 1.5, 0.5)
    q = eo(p(t, 1.6, 0.8))
    if q > 0:
        d.line([(CX - 260 * q, 500), (CX + 260 * q, 500)], fill=GOLD + (150,), width=2)
    rise(L, block('A woman named Frau Troffea steps into the street…', 'cardo', 62, CREAM, 760), CX, 615, t, 2.8, 0.6)
    q = p(t, 2.8, 0.6)
    if q > 0:
        cobbles(d, 1158, a=int(110 * q))
        en = eio(p(t, 5.8, 0.6))
        figure(d, CX, 1150, 1.3, G, color=RED, energy=en, alpha=int(255 * q))
    rise(L, timg('…and starts to dance.', 'cardoi', 74, GOLD), CX, 1290, t, 5.85, 0.5)
    pop(L, timg('NO MUSIC. NO REASON.', 'anton', 92, RED), CX, 1415, t, 7.4)


def s3(L, d, t, G, T):
    rise(L, timg('She keeps going.', 'cardoi', 76, CREAM), CX, 340, t, 0.1, 0.5)
    q = p(t, 1.0, 3.4)
    day = 1 + min(5, int(q * 6))
    since = (q * 6) % 1 if day < 6 else min(1, (q * 6 - 5))
    sc = 1 + 0.18 * max(0, 1 - since * 4) if q > 0 else 1
    place(L, timg(f'DAY {day}', 'anton', 240, GOLD), CX, 600, a=clamp(t * 3), s=sc)
    cobbles(d, 1338)
    figure(d, CX, 1330, 1.45, G, color=RED, energy=1 - 0.3 * q)
    rise(L, block("Day after day,\nfor almost a week.", 'cardo', 60, CREAM, 760), CX, 1450, t, 1.8, 0.5)


KEYS = [(0.0, 1.0), (0.9, 1.0), (2.4, 30.0), (4.4, 200.0), (7.2, 400.0)]


def crowd_n(t):
    if t >= KEYS[-1][0]: return 400.0
    for (t0, n0), (t1, n1) in zip(KEYS, KEYS[1:]):
        if t0 <= t < t1:
            u = eio((t - t0) / (t1 - t0))
            return math.exp(math.log(n0) + (math.log(n1) - math.log(n0)) * u)
    return 1.0


def s4(L, d, t, G, T):
    rise(L, timg('Then… others join her.', 'cardoi', 74, CREAM), CX, 320, t, 0.2, 0.5)
    nf = crowd_n(t)
    n = int(round(nf))
    rise(L, timg('DANCERS', 'cardob', 44, GOLD, track=8), CX, 470, t, 0.3, 0.5)
    txt = f'~{n}' if n >= 400 else f'{n}'
    place(L, timg(txt, 'anton', 200, RED), CX, 600, a=clamp(t * 3))
    pts = crowd_pts()
    vis = 1 + (len(pts) - 1) * math.log(max(1, nf)) / math.log(400)
    order = sorted(range(len(pts)), key=lambda i: pts[i][1])
    for i in order:
        px, py, ph, cr = pts[i]
        q = clamp(vis - i)
        if q <= 0: continue
        s = (0.3 + 0.14 * (py - 880) / 470) * (0.5 + 0.5 * eback(q))
        if i == 0:
            col, al = RED, 255
        else:
            col = GOLD if cr < 0.18 else CREAM
            al = int((120 + 135 * (py - 880) / 470) * clamp(q * 2))
        figure(d, px, py, s, G, ph=ph, color=col, alpha=al)
    rise(L, block('By late summer: as many as 400 people.', 'cardoi', 56, GOLD, 760), CX, 1470, t, 5.4, 0.5)


def s5(L, d, t, G, T):
    rise(L, timg("The city's solution?", 'cardoi', 78, CREAM), CX, 330, t, 0.2, 0.5)
    wobble(L, 'MORE', 'anton', 230, RED, CX, 540, t, G, 1.4)
    wobble(L, 'DANCING.', 'anton', 230, RED, CX, 760, t, G, 1.65)
    q = eo(p(t, 2.4, 0.6))
    if q > 0:
        off = (1 - q) * 300
        stage(d, 1150 + off)
        for k, fx in enumerate((210, 365, 520, 675, 830)):
            figure(d, fx, 1152 + off, 0.68, G, ph=k * 0.37, color=RED if k == 2 else CREAM)
        for k in range(7):
            if t < 2.6: continue
            ph = k * 0.53
            life = ((t - 2.6) * 0.45 + ph) % 1
            nx = 140 + (k * 137) % 760 + 20 * math.sin(G * 2 + k)
            note(d, nx, 1100 - life * 300, 1.0, GOLD + (int(220 * math.sin(math.pi * life)),))
    rise(L, block('Officials built a stage and hired musicians to keep them moving.', 'cardo', 54, CREAM, 780), CX, 1420, t, 2.5, 0.5)


FALL = [(170, 2.9), (330, 3.9), (490, 2.4), (650, 4.6), (810, 3.4)]


def s6(L, d, t, G, T):
    pop(L, timg('IT BACKFIRED.', 'anton', 165, CREAM), CX, 390, t, 0.2)
    cobbles(d, 1130)
    for k, (fx, ft) in enumerate(FALL):
        f = eio(p(t, ft, 0.55))
        col = tuple(int(a + (b - a) * f) for a, b in zip(RED if fx == 490 else CREAM, DIM))
        figure(d, fx, 1122, 0.66, G, ph=k * 0.41, color=col, energy=1 - 0.4 * p(t, 0, ft), fall=f, fdir=1)
    rise(L, block('Some danced until they collapsed. Some, reportedly, never got up.', 'cardo', 56, CREAM, 780), CX, 760, t, 1.3, 0.5)
    rise(L, block('In the end, the city banned public dancing.', 'cardoi', 54, GOLD, 760), CX, 1330, t, 5.0, 0.5)


def s7(L, d, t, G, T):
    pop(L, timg('WHAT CAUSED IT?', 'anton', 128, CREAM), CX, 380, t, 0.15)
    dimq = eo(p(t, 3.4, 0.5))
    c1 = card('LEADING THEORY', GOLD, 'MASS HYSTERIA', 'Stress that spreads like a disease.')
    c2 = card('LONG SHOT', DIM, 'ERGOT POISONING', 'A toxic mold that grows on rye.')
    q1 = eo(p(t, 1.5, 0.6)); q2 = eo(p(t, 2.2, 0.6))
    if q1 > 0: place(L, c1, CX - (1 - q1) * 500, 720, a=q1, s=1 + 0.04 * dimq)
    if q2 > 0: place(L, c2, CX + (1 - q2) * 500, 1075, a=q2 * (1 - 0.55 * dimq))
    rise(L, block('A city pushed past its breaking point by famine and disease.', 'cardoi', 52, GOLD, 760), CX, 1350, t, 2.6, 0.5)


def s8(L, d, t, G, T):
    pop(L, timg('NOBODY KNOWS', 'anton', 140, CREAM), CX, 400, t, 0.2)
    pop(L, timg('FOR SURE.', 'anton', 140, RED), CX, 560, t, 0.9)
    cobbles(d, 1068)
    figure(d, CX, 1060, 1.15, G, color=RED, alpha=int(255 * p(t, 1.2, 0.5)))
    rise(L, block('Follow for a forgotten story from history. Every day.', 'cardo', 58, CREAM, 760), CX, 1300, t, 1.8, 0.5)


# scene cuts sit in the pauses between narrated sentences
CUTS = [0.0, 4.45, 13.95, 18.85, 27.65, 33.75, 40.2, 46.25, 52.3]
FNS = [s1, s2, s3, s4, s5, s6, s7, s8]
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
