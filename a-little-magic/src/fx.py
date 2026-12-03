"""Rendering helpers: camera, layers, glow/sparkle sprites, particles, typography.
Every function is a pure function of its inputs (time included), so any frame can be
rendered independently (parallel rendering)."""
import math, os, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H = 1920, 1080
SW, SH = 1600, 900  # source illustration size

# ----------------------------------------------------------------- math
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def ramp(t, a, b): return clamp((t - a) / (b - a)) if b != a else float(t >= a)
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def ease(t, a, b): return smooth(ramp(t, a, b))
def lerp(a, b, x): return a + (b - a) * x
def window(t, a, b, fi=0.6, fo=0.6):
    """1 inside [a,b] with smooth fades."""
    return smooth(ramp(t, a, a + fi)) * (1 - smooth(ramp(t, b - fo, b)))
def hexcol(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

COL = dict(love=hexcol('#c0284a'), love2=hexcol('#ff6f91'), health=hexcol('#3d7bff'), health2=hexcol('#9fd4ff'),
           hope=hexcol('#b16cff'), hope2=hexcol('#e2c2ff'), joy=hexcol('#ffc23d'), joy2=hexcol('#fff0b0'),
           emerald=hexcol('#19d47b'), emerald2=hexcol('#b8ffd9'), gold=hexcol('#f6d27a'), ivory=hexcol('#fff6e4'),
           warm=hexcol('#ffb057'))
FAIRY = ['love', 'health', 'hope', 'joy']

# ----------------------------------------------------------------- assets
@functools.lru_cache(None)
def img(name):
    p = f"{ROOT}/assets/images/{name}.jpg"
    a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return cv2.resize(a, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

@functools.lru_cache(None)
def plate(name):
    p = f"{ROOT}/assets/masks/{name}_plate.jpg"
    a = cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB)
    return cv2.resize(a, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255

@functools.lru_cache(None)
def mask(name, blur=2.0):
    m = cv2.imread(f"{ROOT}/assets/masks/{name}_fg.png", 0)
    m = cv2.resize(m, (SW, SH), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), blur) if blur else m

@functools.lru_cache(None)
def fg_rgba(name):
    return np.dstack([img(name), mask(name)])

def poly_mask(pts, feather=20, shape=(SH, SW)):
    m = np.zeros(shape, np.uint8)
    cv2.fillPoly(m, [np.int32(pts)], 255)
    m = m.astype(np.float32) / 255
    return cv2.GaussianBlur(m, (0, 0), feather) if feather else m

def inpaint(src, m, radius=9):
    """Reconstruct hidden background (m: float mask 0..1 in source space)."""
    b = (np.clip(src, 0, 1) * 255).astype(np.uint8)
    mm = (m > 0.05).astype(np.uint8) * 255
    mm = cv2.dilate(mm, np.ones((15, 15), np.uint8))
    sm = cv2.resize(b, (SW // 2, SH // 2)); smm = cv2.resize(mm, (SW // 2, SH // 2))
    p = cv2.inpaint(sm, smm, radius, cv2.INPAINT_TELEA)
    p = cv2.GaussianBlur(cv2.resize(p, (SW, SH), interpolation=cv2.INTER_CUBIC), (0, 0), 3).astype(np.float32) / 255
    a = cv2.GaussianBlur(mm.astype(np.float32) / 255, (0, 0), 4)[..., None]
    return src * (1 - a) + p * a

# ----------------------------------------------------------------- camera
def cam(cx, cy, z, rot=0.0):
    """Affine matrix source->screen. z=1 shows the whole 1600x900 illustration.
    The view is clamped so it never leaves the illustration."""
    z = max(z, 1.0)
    hw, hh = SW / (2 * z) * (1 + abs(rot) * 0.6), SH / (2 * z) * (1 + abs(rot) * 1.2)
    cx = min(max(cx, hw), SW - hw) if hw < SW / 2 else SW / 2
    cy = min(max(cy, hh), SH - 1 - hh) if hh < SH / 2 else SH / 2
    s = (W / SW) * z
    c, sn = math.cos(rot) * s, math.sin(rot) * s
    return np.float32([[c, -sn, W / 2 - (c * cx - sn * cy)], [sn, c, H / 2 - (sn * cx + c * cy)]])

def warp(src, M, interp=cv2.INTER_CUBIC):
    return cv2.warpAffine(src, M, (W, H), flags=interp, borderMode=cv2.BORDER_REFLECT)

def pt(M, x, y): return (M[0, 0] * x + M[0, 1] * y + M[0, 2], M[1, 0] * x + M[1, 1] * y + M[1, 2])
def scale_of(M): return math.hypot(M[0, 0], M[1, 0])

def layered(bg, fgname, Mbg, Mfg, breathe=0.0):
    """Composite a separated character layer over its reconstructed background plate."""
    F = warp(bg, Mbg)
    if breathe:
        Mfg = Mfg.copy(); k = 1 + breathe
        Mfg[:, :2] *= k; Mfg[:, 2] = Mfg[:, 2] * k - (k - 1) * np.float32([W / 2, H * 0.8])
    L = warp(fg_rgba(fgname), Mfg)
    a = np.clip(L[..., 3:4], 0, 1)
    return F * (1 - a) + L[..., :3] * a

def over(F, L, a):
    a = np.clip(a, 0, 1)
    if a.ndim == 2: a = a[..., None]
    return F * (1 - a) + L * a

# ----------------------------------------------------------------- displacement
@functools.lru_cache(None)
def _grid(h, w):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x, y

def ripple(src, m, t, amp=1.6, ky=0.11, w=2.2, kx=0.0):
    """Horizontal water shimmer inside mask m (source space)."""
    gx, gy = _grid(*src.shape[:2])
    dx = (amp * np.sin(gy * ky + t * w + gx * kx) + 0.6 * amp * np.sin(gy * ky * 2.3 - t * w * 1.7)) * m
    dy = 0.35 * amp * np.sin(gx * 0.05 + t * 1.3) * m
    return cv2.remap(src, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def wave_region(src, box, pole_x, t, amp=4.0, k=0.06, w=5.0):
    """Waving flag: vertical sine displacement growing away from the pole."""
    x0, y0, x1, y1 = box
    out = src.copy(); reg = src[y0:y1, x0:x1]
    gx, gy = _grid(y1 - y0, x1 - x0)
    d = np.abs(gx + x0 - pole_x) / max(1, (x1 - x0))
    dy = amp * d * np.sin((gx + x0) * k - t * w)
    dx = 0.4 * amp * d * np.sin((gx + x0) * k * 0.7 - t * w * 0.8 + 1)
    out[y0:y1, x0:x1] = cv2.remap(reg, gx + dx, gy + dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return out

# ----------------------------------------------------------------- glow sprites
@functools.lru_cache(None)
def _gk(r):
    s = max(0.8, r / 2.6)
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    return np.exp(-(x * x + y * y) / (2 * s * s))

@functools.lru_cache(None)
def _sk(r):
    """Four-pointed sparkle kernel."""
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32)
    core = np.exp(-(x * x + y * y) / (2 * (r / 7) ** 2))
    halo = 0.35 * np.exp(-(x * x + y * y) / (2 * (r / 3.2) ** 2))
    t = max(1.0, r / 22)
    rays = np.exp(-np.abs(y) / t) * np.exp(-np.abs(x) / (r / 2.2)) + np.exp(-np.abs(x) / t) * np.exp(-np.abs(y) / (r / 2.2))
    return np.clip(core + halo + 0.8 * rays, 0, 1.6)

def _add(F, k, x, y, col, a):
    r = k.shape[0] // 2; xi, yi = int(round(x)), int(round(y))
    x0, y0, x1, y1 = xi - r, yi - r, xi + r + 1, yi + r + 1
    if x1 <= 0 or y1 <= 0 or x0 >= F.shape[1] or y0 >= F.shape[0] or a <= 0.003: return
    kx0, ky0 = max(0, -x0), max(0, -y0)
    kx1, ky1 = k.shape[1] - max(0, x1 - F.shape[1]), k.shape[0] - max(0, y1 - F.shape[0])
    F[max(0, y0):min(F.shape[0], y1), max(0, x0):min(F.shape[1], x1)] += k[ky0:ky1, kx0:kx1, None] * (np.asarray(col, np.float32) * a)

def tglow(F, x, y, r, col, a=1.0):
    """Tinting glow (alpha blend) that stays coloured on bright paper."""
    k = _gk(max(1, int(r))); rr = k.shape[0] // 2; xi, yi = int(round(x)), int(round(y))
    x0, y0, x1, y1 = xi - rr, yi - rr, xi + rr + 1, yi + rr + 1
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(F.shape[1], x1), min(F.shape[0], y1)
    if X1 <= X0 or Y1 <= Y0 or a <= 0.003: return
    kk = (k[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * a)[..., None]
    F[Y0:Y1, X0:X1] = F[Y0:Y1, X0:X1] * (1 - kk) + np.asarray(col, np.float32) * kk

def glow(F, x, y, r, col, a=1.0): _add(F, _gk(max(1, int(r))), x, y, col, a)
def sparkle(F, x, y, r, col, a=1.0): _add(F, _sk(max(3, int(r))), x, y, col, a)
def orb(F, x, y, r, col, col2, a=1.0, pulse=1.0):
    glow(F, x, y, r * 3.2 * pulse, col, 0.35 * a)
    glow(F, x, y, r * 1.5, col, 0.8 * a)
    glow(F, x, y, r * 0.7, col2, 1.0 * a)
    sparkle(F, x, y, r * 2.2, col2, 0.5 * a)

def light_mul(F, pts, base):
    """Darken frame except around light points (pts: list of (x,y,r,intensity))."""
    s = 4; L = np.full((H // s, W // s), base, np.float32)
    for x, y, r, a in pts: _add(L[..., None], _gk(max(2, int(r / s))), x / s, y / s, (1.0,), a)
    L = cv2.resize(np.clip(L, 0, 1.3), (W, H), interpolation=cv2.INTER_LINEAR)
    return F * L[..., None]

# ----------------------------------------------------------------- particles
def rng(seed): return np.random.default_rng(seed)

def petals(F, t, seed, n, col, area=(0, 0, W, H), speed=1.0, size=1.0, a=1.0, wind=1.0):
    """Falling petals drawn as anti-aliased rotated ellipses with soft alpha."""
    if a <= 0: return F
    R = rng(seed); x0 = R.uniform(-200, W + 200, n); y0 = R.uniform(-H, H, n)
    vy = R.uniform(60, 130, n) * speed; vx = R.uniform(30, 120, n) * speed * wind
    ph = R.uniform(0, 6.28, n); sz = R.uniform(7, 15, n) * size; rot = R.uniform(0, 360, n); vr = R.uniform(-120, 120, n)
    tint = R.uniform(0.75, 1.1, n)
    layer = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
    span = H + 200
    for i in range(n):
        y = (y0[i] + vy[i] * t) % span - 100
        x = (x0[i] + vx[i] * t + 40 * math.sin(t * 1.3 + ph[i])) % (W + 400) - 200
        if not (area[0] - 40 < x < area[2] + 40 and area[1] - 40 < y < area[3] + 40): continue
        flip = abs(math.sin(t * 2.1 + ph[i]))
        ax = (int(sz[i]), max(2, int(sz[i] * 0.55 * (0.35 + 0.65 * flip))))
        ang = rot[i] + vr[i] * t
        c = tuple(float(v) for v in np.clip(col * tint[i], 0, 1))
        cv2.ellipse(layer, (int(x * 4), int(y * 4)), (ax[0] * 4, ax[1] * 4), ang, 0, 360, c, -1, cv2.LINE_AA, 2)
        cv2.ellipse(al, (int(x * 4), int(y * 4)), (ax[0] * 4, ax[1] * 4), ang, 0, 360, 0.9, -1, cv2.LINE_AA, 2)
    al = cv2.GaussianBlur(al, (0, 0), 0.8) * a
    layer = cv2.GaussianBlur(layer, (0, 0), 0.8)
    return F * (1 - al[..., None]) + layer * al[..., None]

def motes(F, t, seed, n, col, area=(0, 0, W, H), r=(2, 5), drift=(0, -20), tw=1.0, a=1.0, kind='glow'):
    """Floating dust / fireflies / star motes (closed-form motion)."""
    if a <= 0: return
    R = rng(seed); ax0, ay0, ax1, ay1 = area
    x0 = R.uniform(ax0, ax1, n); y0 = R.uniform(ay0, ay1, n); rr = R.uniform(r[0], r[1], n)
    ph = R.uniform(0, 6.28, n); f = R.uniform(0.5, 1.6, n); wx = R.uniform(10, 40, n)
    for i in range(n):
        x = ax0 + (x0[i] - ax0 + drift[0] * t + wx[i] * math.sin(t * 0.7 * f[i] + ph[i])) % max(1, (ax1 - ax0))
        y = ay0 + (y0[i] - ay0 + drift[1] * t + wx[i] * 0.6 * math.cos(t * 0.9 * f[i] + ph[i])) % max(1, (ay1 - ay0))
        b = (0.55 + 0.45 * math.sin(t * 3.0 * f[i] * tw + ph[i])) * a
        if kind == 'spark' and rr[i] > (r[0] + r[1]) / 2: sparkle(F, x, y, rr[i] * 4, col, b)
        else: glow(F, x, y, rr[i] * 2.2, col, b)

def twinkles(F, M, pts, t, col=(1, 1, 1), a=1.0, size=1.0):
    for i, (x, y, s) in enumerate(pts):
        X, Y = pt(M, x, y)
        b = max(0.0, math.sin(t * (1.3 + (i % 7) * 0.37) + i * 1.7)) ** 3
        sparkle(F, X, Y, (10 + s * 14) * size * scale_of(M) / 1.2, col, a * b * 0.9)

@functools.lru_cache(None)
def bright_points(name, region, thr=0.88, n=30, mind=25):
    """Detect star / lamp highlights in a source region for twinkling."""
    a = img(name); x0, y0, x1, y1 = region
    l = a[y0:y1, x0:x1].mean(2)
    dil = cv2.dilate(l, np.ones((mind, mind), np.float32))
    ys, xs = np.where((l >= dil) & (l > thr))
    order = np.argsort(-l[ys, xs])[:n]
    return tuple((float(xs[i] + x0), float(ys[i] + y0), float(l[ys[i], xs[i]])) for i in order)

def streak(F, x0, y0, x1, y1, p, col, a=1.0, length=0.25, width=3):
    """Shooting star / comet with fading tail; p in 0..1."""
    if not (0 <= p <= 1.2): return
    n = 24
    for k in range(n):
        q = p - length * k / n
        if q < 0 or q > 1: continue
        x, y = lerp(x0, x1, q), lerp(y0, y1, q)
        fade = (1 - k / n) ** 1.6 * a * (1 - smooth(ramp(p, 0.9, 1.2)))
        glow(F, x, y, width * (1.6 - k / n), col, fade)
    if p <= 1: sparkle(F, lerp(x0, x1, p), lerp(y0, y1, p), width * 9, col, a)

# ----------------------------------------------------------------- procedural sky & clouds
@functools.lru_cache(None)
def starfield(seed=7, w=2600, h=1500):
    R = rng(seed)
    S = np.zeros((h, w, 3), np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    top, bot = hexcol('#070a24'), hexcol('#3a1f5e')
    S[:] = (top * (1 - yy[..., None]) + bot * yy[..., None]).reshape(h, 1, 3)
    neb = cv2.GaussianBlur(R.random((h // 8, w // 8)).astype(np.float32), (0, 0), 6)
    neb = cv2.resize((neb - neb.min()) / (np.ptp(neb) + 1e-6), (w, h))
    neb2 = cv2.resize(cv2.GaussianBlur(R.random((h // 16, w // 16)).astype(np.float32), (0, 0), 3), (w, h))
    neb2 = (neb2 - neb2.min()) / (np.ptp(neb2) + 1e-6)
    S += (neb ** 3)[..., None] * hexcol('#5b3a9e') * 0.55 + (neb2 ** 4)[..., None] * hexcol('#2b6fb8') * 0.35
    for _ in range(2600):
        x, y = R.uniform(0, w), R.uniform(0, h * 0.95); s = R.uniform(0.3, 1) ** 4
        glow(S, x, y, 1 + 4 * s, (1, 0.97, 0.9), 0.25 + 0.9 * s)
    return np.clip(S, 0, 1.2)

def sky(t, ox=0.0, oy=0.0, z=1.0):
    S = starfield(); h, w = S.shape[:2]
    M = np.float32([[z * W / 2200, 0, W / 2 - z * W / 2200 * (w / 2 + ox)], [0, z * W / 2200, H / 2 - z * W / 2200 * (h / 2 + oy)]])
    F = cv2.warpAffine(S, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    R = rng(11)
    for i in range(40):
        x, y = R.uniform(0, W), R.uniform(0, H * 0.8)
        b = max(0, math.sin(t * R.uniform(0.8, 2.2) + i)) ** 4
        sparkle(F, x, y, R.uniform(10, 24), (1, 0.95, 0.85), 0.6 * b)
    return F

@functools.lru_cache(None)
def cloud_tex(seed, w=1400, h=500, col='#ffd9e8'):
    R = rng(seed); a = np.zeros((h, w), np.float32)
    for _ in range(70):
        x, y = R.uniform(0.1, 0.9) * w, R.uniform(0.35, 0.75) * h
        r = R.uniform(40, 120); cv2.circle(a, (int(x), int(y)), int(r), 1.0, -1, cv2.LINE_AA)
    a = cv2.GaussianBlur(a, (0, 0), 28)
    n = cv2.resize(cv2.GaussianBlur(R.random((h // 10, w // 10)).astype(np.float32), (0, 0), 2), (w, h))
    a = np.clip(a * (0.7 + 0.6 * n), 0, 1) ** 1.3
    shade = np.linspace(1.0, 0.72, h)[:, None]
    rgb = hexcol(col)[None, None, :] * shade[..., None]
    return rgb.astype(np.float32), a.astype(np.float32)

def cloud(F, seed, x, y, sc, a=1.0, col='#ffd9e8'):
    rgb, al = cloud_tex(seed, col=col)
    h, w = int(al.shape[0] * sc), int(al.shape[1] * sc)
    if w < 4 or h < 4 or a <= 0: return F
    rgb = cv2.resize(rgb, (w, h)); al = cv2.resize(al, (w, h)) * a
    x0, y0 = int(x - w / 2), int(y - h / 2)
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return F
    sl = (slice(Y0, Y1), slice(X0, X1)); ss = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    A = al[ss][..., None]
    F[sl] = F[sl] * (1 - A) + rgb[ss] * A
    return F

# ----------------------------------------------------------------- finishing
@functools.lru_cache(None)
def _vig():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return (1 - 0.28 * np.clip(d - 0.45, 0, 1) ** 1.5)[..., None].astype(np.float32)

def finish(F, bloom=0.55):
    b = np.clip(F - 0.72, 0, None)
    s = cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    s = cv2.GaussianBlur(s, (0, 0), 7) + 0.5 * cv2.GaussianBlur(s, (0, 0), 18)
    F = F + cv2.resize(s, (W, H), interpolation=cv2.INTER_LINEAR) * bloom
    F = F * _vig()
    # soft highlight roll-off (filmic) so glows never clip harshly
    F = np.where(F > 0.85, 0.85 + (1 - np.exp(-(F - 0.85) * 4)) * 0.15, F)
    return np.clip(F, 0, 1)

# ----------------------------------------------------------------- typography
FONT = dict(serif=f"{ROOT}/assets/fonts/CormorantGaramond.ttf", italic=f"{ROOT}/assets/fonts/CormorantGaramond-Italic.ttf",
            cinzel=f"{ROOT}/assets/fonts/Cinzel.ttf", script=f"{ROOT}/assets/fonts/GreatVibes.ttf")

@functools.lru_cache(None)
def font(kind, size, wght=None):
    f = ImageFont.truetype(FONT[kind], size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        cand = (cur + " " + w_).strip()
        if f.getlength(cand) <= maxw or not cur: cur = cand
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines

def _render_lines(spec, maxw, align='center', pad=40):
    """spec: list of (text, fontkey(kind,size,wght), color, line_h, gap_after). Returns RGBA float, line boxes."""
    rows = []
    for text, fk, col, lh, gap in spec:
        f = font(*fk)
        for i, l in enumerate(wrap(text, f, maxw) if text else []):
            rows.append((l, f, col, lh, 0))
        if rows: rows[-1] = rows[-1][:4] + (gap,)
    width = int(max([r[1].getlength(r[0]) for r in rows] + [10])) + 2 * pad
    height = int(sum(r[3] + r[4] for r in rows)) + 2 * pad
    im = Image.new("RGBA", (width, height), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    y = pad; boxes = []
    for l, f, col, lh, gap in rows:
        lw = f.getlength(l)
        x = pad + (width - 2 * pad - lw) / 2 if align == 'center' else pad
        asc = f.getmetrics()[0]
        d.text((x, y + lh * 0.78 - asc), l, font=f, fill=tuple(int(c * 255) for c in col) + (255,))
        boxes.append((x, y, lw, lh)); y += lh + gap
    a = np.asarray(im).astype(np.float32) / 255
    return a, boxes

@functools.lru_cache(maxsize=256)
def text_rgba(spec, maxw, shadow=0.8, glowcol=None, glow_r=0, align='center', pad=40):
    """Premultiplied RGBA float image with soft shadow (and optional glow)."""
    a, boxes = _render_lines(list(spec), maxw, align, pad)
    rgb, al = a[..., :3], a[..., 3]
    out_rgb = rgb * al[..., None]; out_a = al.copy()
    if shadow:
        sh = cv2.GaussianBlur(al, (0, 0), 5) * shadow
        sh2 = cv2.GaussianBlur(al, (0, 0), 1.5) * shadow * 0.8
        s = np.clip(np.maximum(sh, sh2), 0, 1)
        out_rgb = out_rgb + 0 * s[..., None]; out_a = out_a + s * (1 - out_a)
    if glowcol is not None:
        g = cv2.GaussianBlur(al, (0, 0), glow_r) * 1.4
        out_rgb = out_rgb + np.asarray(glowcol, np.float32) * g[..., None] * (1 - al[..., None])
        out_a = np.clip(out_a + g * 0.0, 0, 1)
    return out_rgb.astype(np.float32), np.clip(out_a, 0, 1).astype(np.float32), tuple(boxes)

def blit(F, rgbp, a, cx, cy, alpha=1.0, reveal=None):
    """Draw premultiplied RGBA centred at (cx,cy). reveal: optional mask (same size as a)."""
    if alpha <= 0.002: return
    h, w = a.shape
    x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    ss = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0)); sl = (slice(Y0, Y1), slice(X0, X1))
    A = a[ss] * alpha; P = rgbp[ss] * alpha
    if reveal is not None: A = A * reveal[ss]; P = P * reveal[ss][..., None]
    F[sl] = F[sl] * (1 - A[..., None]) + P

def blit_add(F, rgbp, cx, cy, alpha=1.0):
    h, w = rgbp.shape[:2]; x0, y0 = int(round(cx - w / 2)), int(round(cy - h / 2))
    X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if X1 <= X0 or Y1 <= Y0: return
    F[Y0:Y1, X0:X1] += rgbp[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0] * alpha


# ----------------------------------------------------------------- volumetric light & bokeh
def rays(F, x, y, strength=0.5, col=(1.0, 0.85, 0.6), thr=0.7, length=0.5):
    """God rays: radial blur of the bright areas, streaming from light source (x,y)."""
    if strength <= 0: return F
    s = 4; small = cv2.resize(F, (W // s, H // s), interpolation=cv2.INTER_AREA)
    b = np.clip(small.mean(2) - thr, 0, None) / (1 - thr)
    acc = np.zeros_like(b); cx, cy = x / s, y / s; n = 18
    for k in range(n):
        sc = 1 + length * k / n
        M = np.float32([[sc, 0, cx * (1 - sc)], [0, sc, cy * (1 - sc)]])
        acc += cv2.warpAffine(b, M, (W // s, H // s), flags=cv2.INTER_LINEAR) * (1 - k / n)
    acc = cv2.GaussianBlur(acc / n, (0, 0), 2)
    return F + cv2.resize(acc, (W, H))[..., None] * np.asarray(col, np.float32) * strength

def bokeh(F, t, seed, n, cols, a=0.25, r=(25, 70), drift=(-8, -5)):
    """Out-of-focus foreground light discs (depth)."""
    if a <= 0: return
    R = rng(seed)
    for i in range(n):
        rr = R.uniform(*r); x = (R.uniform(0, W) + drift[0] * t * (rr / 40)) % (W + 200) - 100
        y = (R.uniform(0, H) + drift[1] * t * (rr / 40)) % (H + 200) - 100
        col = cols[i % len(cols)]; b = a * (0.6 + 0.4 * math.sin(t * 0.8 + i))
        k = _disc(int(rr)); _add(F, k, x, y, col, b)

@functools.lru_cache(None)
def _disc(r):
    y, x = np.mgrid[-r:r + 1, -r:r + 1].astype(np.float32); d = np.sqrt(x * x + y * y) / r
    return (np.clip((1 - d) * 6, 0, 1) * (0.55 + 0.45 * np.clip((d - 0.6) * 3, 0, 1))).astype(np.float32)
