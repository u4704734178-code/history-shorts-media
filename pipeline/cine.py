"""cine.py — "cinematic" Shorts engine (owner reference 2026-12-30: realistic-looking scenes,
slow camera moves, depth of field, cutaway diagrams marked "Illustration, not to scale",
big word-by-word captions synced to the voice).

Scenes are painted ONCE as a large base image (BW x BH, 1.2x the output) with PIL/OpenCV;
each frame only warps the base with a moving camera (cv2.warpAffine) and draws light
overlays (snow, glows, sprites, captions, grain). That keeps a 50 s Short to a few minutes
of CPU. Output 1080x1920, 30 fps, H.264 CRF 18 veryfast, one file per scene.
"""
import json, math, os, random, subprocess, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BW, BH = 1296, 2304            # base canvas (1.2x) so the camera can zoom and pan
FD = '/usr/share/fonts/truetype/google-fonts/ofl/'
MONT = FD + 'montserrat/Montserrat[wght].ttf'
DMS = FD + 'dmsans/DMSans[opsz,wght].ttf'


@functools.lru_cache(None)
def font(size, weight=800, path=MONT):
    f = ImageFont.truetype(path, size)
    try:
        vals = []
        for a in f.get_variation_axes():
            n = a.get('name', b'')
            n = (n.decode() if isinstance(n, bytes) else str(n)).lower()
            lo, hi = a.get('minimum', 0), a.get('maximum', 1000)
            if 'weight' in n:
                vals.append(max(lo, min(hi, weight)))
            elif 'optical' in n or 'size' in n:
                vals.append(max(lo, min(hi, 14)))
            else:
                vals.append(a.get('default', lo))
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3


# ---------------- painting helpers (base images, numpy uint8 HxWx3) ----------------
def vgrad(w, h, stops):
    """stops: list of (pos 0..1, (r,g,b))"""
    ys = np.linspace(0, 1, h)
    cols = np.zeros((h, 3), np.float32)
    ps = [s[0] for s in stops]
    for c in range(3):
        cols[:, c] = np.interp(ys, ps, [s[1][c] for s in stops])
    return np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8)


def to_np(im): return np.array(im.convert('RGB'))
def to_pil(a): return Image.fromarray(a)


def blend(base, layer_rgba, x=0, y=0, alpha=1.0):
    """alpha-blend an RGBA numpy/PIL layer onto base (in place), clipped"""
    if isinstance(layer_rgba, Image.Image):
        layer_rgba = np.array(layer_rgba.convert('RGBA'))
    h, w = layer_rgba.shape[:2]
    x0, y0 = int(round(x)), int(round(y))
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(w, base.shape[1] - x0), min(h, base.shape[0] - y0)
    if ex <= sx or ey <= sy: return base
    src = layer_rgba[sy:ey, sx:ex]
    a = src[..., 3:4].astype(np.float32) * (alpha / 255.0)
    dst = base[y0 + sy:y0 + ey, x0 + sx:x0 + ex]
    dst[:] = (src[..., :3] * a + dst * (1 - a)).astype(np.uint8)
    return base


def add_glow(base, x, y, r, color, strength=1.0):
    """additive soft light (cheap: drawn on a small patch)"""
    s = int(r * 2.5)
    yy, xx = np.mgrid[-s:s, -s:s].astype(np.float32)
    g = np.exp(-(xx * xx + yy * yy) / (2 * (r * 0.6) ** 2)) * strength
    patch = (g[..., None] * np.array(color, np.float32)[None, None, :])
    x0, y0 = int(x) - s, int(y) - s
    h, w = base.shape[:2]
    sx, sy = max(0, -x0), max(0, -y0)
    ex, ey = min(2 * s, w - x0), min(2 * s, h - y0)
    if ex <= sx or ey <= sy: return base
    region = base[y0 + sy:y0 + ey, x0 + sx:x0 + ex].astype(np.float32)
    region += patch[sy:ey, sx:ex]
    base[y0 + sy:y0 + ey, x0 + sx:x0 + ex] = np.clip(region, 0, 255).astype(np.uint8)
    return base


def layer(w=BW, h=BH): return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def flatten(base, lay, blur=0):
    """composite a PIL RGBA layer onto numpy base, optionally blurred (depth of field)"""
    arr = np.array(lay)
    if blur > 0:
        k = int(blur) * 2 + 1
        arr = cv2.GaussianBlur(arr, (k, k), 0)
    return blend(base, arr)


def noise_tex(w, h, scale, seed=0):
    rng = np.random.default_rng(seed)
    small = rng.random((max(2, h // scale), max(2, w // scale))).astype(np.float32)
    return cv2.resize(small, (w, h), interpolation=cv2.INTER_CUBIC)


# ---------------- text ----------------
@functools.lru_cache(None)
def text_img(text, size, weight=800, fill=(255, 255, 255), stroke=0, stroke_fill=(0, 0, 0),
             shadow=True, path=MONT, tracking=0):
    f = font(size, weight, path)
    pad = int(size * 0.35) + stroke
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    w = (r - l) + 2 * pad + tracking * len(text)
    h = (b - t) + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if tracking:
        x = pad - l
        for ch in text:
            d.text((x, pad - t), ch, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill + (255,))
            x += f.getlength(ch) + tracking
    else:
        d.text((pad - l, pad - t), text, font=f, fill=fill + (255,), stroke_width=stroke, stroke_fill=stroke_fill + (255,))
    if shadow:
        a = im.getchannel('A').filter(ImageFilter.GaussianBlur(max(3, size * 0.09)))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        sh.putalpha(a.point(lambda v: int(v * 0.85)))
        sh.alpha_composite(im)
        im = sh
    return np.array(im)


def put_text(frame, text, cx, cy, size, alpha=1.0, scale=1.0, **kw):
    t = text_img(text, size, **kw)
    if abs(scale - 1) > 0.01:
        t = cv2.resize(t, (max(1, int(t.shape[1] * scale)), max(1, int(t.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    blend(frame, t, cx - t.shape[1] / 2, cy - t.shape[0] / 2, alpha)


def tag_not_to_scale(frame, alpha=1.0):
    put_text(frame, 'Illustration, not to scale', 230, 300, 30, alpha=alpha * 0.85, weight=500, path=DMS,
             fill=(235, 235, 240), shadow=True)


def label_line(frame, x0, y0, x1, y1, text, alpha=1.0, size=38, side='right'):
    col = (255, 255, 255)
    ov = frame.copy()
    cv2.line(ov, (int(x0), int(y0)), (int(x1), int(y1)), col, 3, cv2.LINE_AA)
    cv2.circle(ov, (int(x0), int(y0)), 9, col, -1, cv2.LINE_AA)
    cv2.addWeighted(ov, alpha, frame, 1 - alpha, 0, frame)
    t = text_img(text, size, 700, path=DMS)
    tx = x1 + 14 if side == 'right' else x1 - 14 - t.shape[1]
    blend(frame, t, tx, y1 - t.shape[0] / 2, alpha)


# ---------------- camera ----------------
class Camera:
    """keys: list of (t, zoom, cx, cy) in base coords; zoom 1.0 = whole base width visible"""
    def __init__(self, keys): self.keys = keys

    def at(self, t):
        ks = self.keys
        if t <= ks[0][0]: return ks[0][1:]
        for a, b in zip(ks, ks[1:]):
            if a[0] <= t <= b[0]:
                u = ease((t - a[0]) / max(1e-6, b[0] - a[0]))
                return tuple(a[i] + (b[i] - a[i]) * u for i in (1, 2, 3))
        return ks[-1][1:]

    def warp(self, base, t, shake=0.0):
        z, cx, cy = self.at(t)
        k = (W / BW) * z
        hw, hh = BW / (2 * z), (BW * H / W) / (2 * z)
        cx = clamp(cx, hw, BW - hw); cy = clamp(cy, hh, BH - hh)
        if shake:
            cx += math.sin(t * 7.1) * shake; cy += math.cos(t * 5.3) * shake
        M = np.float32([[k, 0, W / 2 - k * cx], [0, k, H / 2 - k * cy]])
        return cv2.warpAffine(base, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    def to_screen(self, t, bx, by):
        z, cx, cy = self.at(t)
        k = (W / BW) * z
        hw, hh = BW / (2 * z), (BW * H / W) / (2 * z)
        cx = clamp(cx, hw, BW - hw); cy = clamp(cy, hh, BH - hh)
        return W / 2 + k * (bx - cx), H / 2 + k * (by - cy), k


# ---------------- particles ----------------
@functools.lru_cache(None)
def bokeh_sprite(r, color=(235, 242, 255), soft=0.55):
    s = int(r * 2 + 4)
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32) - s / 2
    d = np.sqrt(xx * xx + yy * yy) / r
    a = np.clip((1 - d) / soft, 0, 1) ** 1.5
    spr = np.zeros((s, s, 4), np.uint8)
    spr[..., :3] = color
    spr[..., 3] = (a * 255).astype(np.uint8)
    return spr


class Snow:
    def __init__(self, n=170, seed=3, wind=18):
        rng = random.Random(seed)
        self.p = []
        for _ in range(n):
            depth = rng.random()
            self.p.append((rng.random() * W, rng.random() * H, depth, rng.random() * 6.28))
        self.wind = wind

    def draw(self, frame, t, alpha=1.0):
        for x0, y0, d, ph in self.p:
            sp = 40 + 260 * d * d
            y = (y0 + sp * t) % (H + 80) - 40
            x = (x0 + self.wind * t * (0.5 + d) + 25 * math.sin(t * 0.8 + ph)) % W
            if d > 0.85:
                blend(frame, bokeh_sprite(int(8 + 14 * (d - 0.85) / 0.15)), x, y, 0.35 * alpha)
            else:
                r = 1 + int(3.2 * d)
                blend(frame, bokeh_sprite(r + 1, soft=0.9), x, y, (0.45 + 0.5 * d) * alpha)


# ---------------- post ----------------
_VIG = None
_GRAIN = None


def post(frame, t):
    global _VIG, _GRAIN
    if _VIG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        d = np.sqrt(((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.47) / (H * 0.6)) ** 2)
        v = np.clip(1.08 - 0.42 * d ** 2.2, 0.45, 1.0)
        _VIG = (np.repeat(v[..., None], 3, 2) * 255).astype(np.uint8)
        rng = np.random.default_rng(9)
        _GRAIN = [rng.integers(0, 9, (H // 2, W // 2, 1), dtype=np.uint8) for _ in range(6)]
    cv2.multiply(frame, _VIG, frame, scale=1 / 255.0)
    g = _GRAIN[int(t * 24) % 6]
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_NEAREST)
    g3 = cv2.merge([g, g, g])
    cv2.add(frame, g3, frame)
    cv2.subtract(frame, 4, frame)
    return frame


# ---------------- captions ----------------
def load_words(path, tempo=1.0, offset=0.0):
    w = json.load(open(path))
    return [(a, b / 1000.0 / tempo + offset, c / 1000.0 / tempo + offset) for a, b, c in w]


def chunk_words(words, max_words=3, max_chars=16):
    chunks, cur = [], []
    for wd in words:
        txt = wd[0]
        cand = ' '.join([c[0] for c in cur] + [txt])
        if cur and (len(cur) >= max_words or len(cand) > max_chars):
            chunks.append(cur); cur = []
        cur.append(wd)
        if txt[-1] in '.,?!:;' or txt.endswith('...'):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    out = []
    for i, c in enumerate(chunks):
        start = c[0][1]
        nxt = chunks[i + 1][0][1] if i + 1 < len(chunks) else c[-1][2] + 0.6
        end = min(nxt, c[-1][2] + 0.9)
        out.append((' '.join(x[0] for x in c), start, end))
    return out


def draw_captions(frame, t, chunks, cy=1250, size=86):
    for txt, a, b in chunks:
        if a - 0.02 <= t < b:
            u = clamp((t - a) / 0.12)
            sc = 1.12 - 0.12 * eo(u)
            put_text(frame, txt, W / 2, cy, size, alpha=clamp(u * 3), scale=sc, weight=800,
                     stroke=6, stroke_fill=(10, 10, 14))
            break


# ---------------- render ----------------
def render_scene(draw, t0, t1, out, workdir):
    """draw(global_t, local_t) -> uint8 frame (H,W,3). Writes out (mp4) via a .part file."""
    n = int(round((t1 - t0) * FPS))
    tmp = out.replace('.mp4', '.part.mp4')
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
           '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast',
           '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        g = t0 + k / FPS
        pr.stdin.write(np.ascontiguousarray(draw(g, g - t0)).tobytes())
    pr.stdin.close()
    if pr.wait() == 0:
        os.replace(tmp, out)
    else:
        raise SystemExit('ffmpeg failed for ' + out)
