"""A Little Magic from Far Away — scene compositions.
frame(t) returns the final RGB float frame for global time t (seconds)."""
import json, math, functools, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from fx import *
from fx import _add, _gk, tglow, rays, bokeh
from script_data import LINES, LETTER, TITLE_EN, TITLE_ES, FINAL_TEXTS, FANDOM

T = json.load(open(f"{ROOT}/render/timeline.json"))
SC = {s['name']: s for s in T['scenes']}
CUE = {c['id']: c for c in T['cues']}
LET = T['letter']
TR = T['TR']; TOTAL = T['total']
def lc(cid, scene): return CUE[cid]['t'] - SC[scene]['start']   # cue time local to scene
def ld(cid): return CUE[cid]['d']

# ----------------------------------------------------------------- text styles
IVORY = (1.0, 0.965, 0.9); GOLDT = (0.98, 0.86, 0.58); INK = (0.09, 0.2, 0.13); INK_ES = (0.33, 0.22, 0.1)
def sub_img(en, es, big=False):
    s1, s2 = (58, 45) if big else (50, 39)
    spec = ((en, ('serif', s1, 600), IVORY, int(s1 * 1.18), 10), (es, ('italic', s2, 500), GOLDT, int(s2 * 1.22), 0))
    return text_rgba(spec, 1560, shadow=0.9)

def draw_sub(F, en, es, a, y_bottom=1046, big=False):
    rgbp, al, _ = sub_img(en, es, big)
    blit(F, rgbp, al, W / 2, y_bottom - al.shape[0] / 2 + 40, a)

@functools.lru_cache(None)
def _band():
    y = np.linspace(0, 1, H, dtype=np.float32)
    return (np.clip((y - 0.56) / 0.44, 0, 1) ** 1.2 * 0.68)[:, None, None]

def bigword(F, t, en, es, x, y, col, t0, t1, dim_from=None):
    a = window(t, t0, t1, 0.9, 0.9)
    if dim_from is not None: a *= 1 - 0.3 * ease(t, dim_from, dim_from + 1.0)
    if a <= 0: return
    yy, xx = np.ogrid[0:H, 0:W]
    F *= (1 - 0.42 * a * np.exp(-(((xx - x) / 330.0) ** 2 + ((yy - y - 30) / 150.0) ** 2)))[..., None].astype(np.float32)
    rgbp, al, _ = text_rgba(((en, ('script', 156), (1.0, 0.86, 0.5), 176, 0),), 1000, shadow=1.0, glowcol=tuple(col * 0.75), glow_r=12)
    sc = 1 + 0.04 * ease(t, t0, t1)
    if abs(sc - 1) > 0.002:
        rgbp = cv2.resize(rgbp, None, fx=sc, fy=sc); al = cv2.resize(al, None, fx=sc, fy=sc)
    blit(F, rgbp, al, x, y, a)
    r2, a2, _ = text_rgba(((es, ('cinzel', 40, 500), IVORY, 48, 0),), 900, shadow=0.9)
    blit(F, r2, a2, x, y + 112, a * 0.95)

def subtitles(F, t):
    band = 0.0; draws = []
    for c in T['cues']:
        cid = c['id']
        if cid.startswith('L') or cid == 's20': continue
        a = window(t, c['t'] - 0.25, c['t'] + c['d'] + 0.9, 0.45, 0.6)
        if a > 0: draws.append((cid, a)); band = max(band, a)
    if band > 0: F *= 1 - _band() * band
    for cid, a in draws: draw_sub(F, LINES[cid][0], LINES[cid][1], a)

# ----------------------------------------------------------------- shared assets
@functools.lru_cache(None)
def s01_assets():
    fg = np.maximum.reduce([poly_mask([(0, 0), (800, 0), (800, 95), (560, 175), (430, 330), (330, 480), (160, 520), (0, 525)], 14),
                            poly_mask([(0, 470), (180, 470), (330, 560), (420, 700), (380, 900), (0, 900)], 14),
                            poly_mask([(250, 745), (1250, 885), (1250, 900), (250, 900)], 10)])
    river = poly_mask([(180, 600), (520, 575), (600, 615), (1000, 690), (1600, 690), (1600, 860), (1200, 860), (800, 780), (400, 705), (200, 665)], 10)
    river = river * (1 - fg)
    pl = inpaint(img('img01'), fg)
    return fg, river, pl

@functools.lru_cache(None)
def title_points():
    rgbp, al, _ = text_rgba(((TITLE_EN, ('script', 124), (1.0, 0.87, 0.55), 146, 0),), 1800, shadow=0)
    ys, xs = np.where(al > 0.5); R = rng(3); idx = R.choice(len(xs), 1500, replace=False)
    return np.stack([xs[idx] - al.shape[1] / 2, ys[idx] - al.shape[0] / 2], 1).astype(np.float32)

def light_path(u):
    return 960 + 620 * math.sin(u * math.pi * 1.55) * (0.35 + 0.65 * u), 560 - 210 * math.sin(u * math.pi * 2.3) * u

# ================================================================= SCENES
def s01(t, dur):
    fg, river, pl = s01_assets()
    if t < 1.5: return np.zeros((H, W, 3), np.float32)
    src = ripple(img('img01'), river, t, amp=1.8)
    src = wave_region(src, (1440, 300, 1500, 380), 1442, t, amp=3.5, k=0.18, w=6)
    bg = ripple(pl, river, t, amp=1.8); bg = wave_region(bg, (1440, 300, 1500, 380), 1442, t, amp=3.5, k=0.18, w=6)
    p = ease(t, 1.5, dur)
    Mb = cam(lerp(800, 860, p), lerp(452, 470, p), lerp(1.0, 1.09, p))
    Mf = cam(lerp(800, 835, p), lerp(452, 478, p), lerp(1.0, 1.14, p), rot=0.004 * math.sin(t * 0.8))
    F = warp(bg, Mb)
    L = warp(np.dstack([src, fg]), Mf); F = over(F, L[..., :3], L[..., 3])
    motes(F, t, 101, 40, COL['warm'], r=(1.5, 3.5), drift=(8, -6), a=0.5 * ease(t, 6, 9))
    # golden light revealing the world
    u = ease(t, 1.6, 6.6)
    if t < 8.0:
        s = 8; m = np.zeros((H // s, W // s), np.float32)
        for k in range(26):
            uu = u * k / 25; x, y = light_path(uu)
            rad = (60 + 520 * u) / s
            _add(m[..., None], _gk(max(2, int(rad))), x / s, y / s, (1.0,), 0.9)
        m = np.clip(m + ease(t, 5.8, 7.8), 0, 1)
        m = cv2.resize(m, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
        F = F * m
        x, y = light_path(u)
        if t < 7.6:
            for k in range(30):
                uu = max(0.0, u - 0.012 * k); tx, ty = light_path(uu)
                glow(F, tx, ty, 9 - k * 0.2, COL['gold'], 0.5 * (1 - k / 30) * window(t, 1.6, 7.6, 0.4, 0.8))
            orb(F, x, y, 10, COL['warm'], COL['ivory'], window(t, 1.6, 7.4, 0.5, 1.2))
    # title: golden particles become letters
    TP = title_points(); cx, cy = W / 2, 700
    if 5.2 < t < 9.6:
        lx, ly = light_path(1.0); R = rng(5); stag = R.uniform(0, 0.9, len(TP)); jit = R.normal(0, 60, (len(TP), 2))
        q = np.clip((t - 5.2 - stag) / 1.8, 0, 1); q = q * q * (3 - 2 * q)
        fa = 1 - ease(t, 8.4, 9.6)
        for i in range(0, len(TP), 2):
            sx, sy = lx + jit[i, 0], ly + jit[i, 1]
            x = lerp(sx, cx + TP[i, 0], q[i]); y = lerp(sy, cy + TP[i, 1], q[i]) - 40 * math.sin(q[i] * math.pi)
            glow(F, x, y, 3, COL['gold'], 0.55 * fa * (0.4 + 0.6 * q[i]))
    a = window(t, 7.4, 11.4, 1.2, 1.0)
    if a > 0:
        F *= 1 - 0.5 * a * np.exp(-((np.arange(H, dtype=np.float32) - 740) / 150) ** 2)[:, None, None]
        rgbp, al, _ = text_rgba(((TITLE_EN, ('script', 124), (1.0, 0.87, 0.55), 146, 0),), 1800, shadow=1.0, glowcol=(0.9, 0.6, 0.2), glow_r=14)
        blit(F, rgbp, al, cx, cy, a)
        r2, a2, _ = text_rgba(((TITLE_ES, ('italic', 46, 500), IVORY, 54, 0),), 1600, shadow=0.9)
        blit(F, r2, a2, cx, cy + 100, a * ease(t, 8.0, 9.2))
    X_, Y_ = pt(Mb, 960, 505); F = rays(F, X_, Y_, 0.5 * ease(t, 6.5, 10), (1, 0.75, 0.5), 0.7, 0.45)
    return F

def s02(t, dur):
    p = ease(t, 0, 5.2); q = ease(t, 5.2, dur)
    cx, cy, z = lerp(1000, 780, p) - 20 * q, lerp(220, 470, p) + 8 * q, lerp(1.45, 1.08, p) + 0.04 * q
    Mb = cam(cx, cy - 6, z * 0.985); Mf = cam(cx, cy, z)
    F = layered(plate('img02'), 'img02', Mb, Mf, breathe=0.004 * math.sin(t * 1.4))
    x0, y0 = pt(Mf, 80, 40); x1, y1 = pt(Mf, 520, 560)
    motes(F, t, 21, 18, COL['ivory'], (x0, y0, x1, y1), r=(1.5, 3), kind='spark', a=0.7)
    hx, hy = pt(Mf, 900, 650)
    beat = (t % 1.1); pulse = 1 + 0.35 * (math.exp(-(beat ** 2) / 0.004) + 0.7 * math.exp(-((beat - 0.25) ** 2) / 0.004))
    orb(F, hx, hy, 12 * scale_of(Mf) / 1.2, COL['love'], COL['love2'], ease(t, 3.0, 5.0), pulse)
    F = petals(F, t, 22, 26, hexcol('#ff9ec0'), speed=0.9)
    F = petals(F, t + 7, 23, 8, COL['love'], speed=1.1, size=0.8, a=0.9)
    bigword(F, t, "Love", "AMOR", 1430, 260, COL['love'], 0.5, dur - 0.6, dim_from=lc('s02', 's02'))
    X_, Y_ = pt(Mb, 1500, 60); F = rays(F, X_, Y_, 0.35, (1, 0.85, 0.7), 0.72, 0.55); bokeh(F, t, 24, 9, [COL['love2'], COL['gold']], 0.10)
    return F

@functools.lru_cache(None)
def s03_water():
    w = poly_mask([(760, 440), (1600, 440), (1600, 900), (1160, 900), (1150, 700), (1000, 640), (820, 610), (760, 560)], 8)
    return w * (1 - np.clip(mask('img03') * 3, 0, 1))

def s03(t, dur):
    p = ease(t, 0, 3.6); q = ease(t, 3.6, dur)
    cx, cy, z = lerp(1150, 900, p), lerp(320, 520, p) - 10 * q, lerp(1.3, 1.08, p) + 0.04 * q
    wm = s03_water()
    bg = ripple(plate('img03'), wm, t, amp=1.6)
    Mb = cam(cx + 4, cy, z * 0.985); Mf = cam(cx, cy, z)
    F = layered(bg, 'img03', Mb, Mf, breathe=0.003 * math.sin(t * 1.2))
    tx, ty = pt(Mf, 1040, 795); s = scale_of(Mf)
    # falling drop -> touch -> luminous ripples
    if t < 1.7:
        dy = lerp(-60, ty, smooth(t / 1.7) ** 1.6); glow(F, tx, dy, 7, COL['health2'], 1.0); sparkle(F, tx, dy, 18, COL['health2'], 0.6)
    ring = np.zeros((H // 2, W // 2), np.float32)
    for k, t0 in enumerate([1.7, 3.2, 4.8, 6.6, 8.4, 10.2]):
        a = t - t0
        if 0 < a < 2.4:
            r = (20 + a * 120) * s / 1.2
            cv2.ellipse(ring, (int(tx * 4 / 2), int(ty * 4 / 2)), (int(r * 4 / 2), int(r * 0.28 * 4 / 2)), 0, 0, 360, float(1 - a / 2.4), 2, cv2.LINE_AA, 2)
    ring = cv2.GaussianBlur(cv2.resize(ring, (W, H)), (0, 0), 2.5)
    F += ring[..., None] * COL['health2'] * 0.9
    # a drop rises and becomes a blue sphere
    if t > 4.6:
        rise = ease(t, 4.6, 7.2); oy = lerp(ty, ty - 150 * s / 1.2, rise)
        orb(F, tx, oy, lerp(5, 15, rise) * s / 1.2, COL['health'], COL['health2'], ease(t, 4.6, 5.2), 1 + 0.08 * math.sin(t * 3))
    x0, y0 = pt(Mf, 700, 450); x1, y1 = pt(Mf, 1600, 900)
    motes(F, t, 31, 26, COL['health2'], (x0, y0, x1, y1), r=(1, 2.5), kind='spark', a=0.7)
    bigword(F, t, "Health", "SALUD", 1470, 210, COL['health'], 0.6, dur - 0.6, dim_from=lc('s03', 's03'))
    X_, Y_ = pt(Mb, 1095, 380); F = rays(F, X_, Y_, 0.45, (1, 0.7, 0.45), 0.7, 0.5); bokeh(F, t, 34, 7, [COL['health2'], COL['warm']], 0.08)
    return F

@functools.lru_cache(None)
def s04_fall():
    a = img('img04'); l = a.mean(2)
    reg = poly_mask([(1230, 100), (1600, 100), (1600, 720), (1230, 720)], 10)
    return np.clip((l - 0.55) * 3, 0, 1) * reg

def s04(t, dur):
    p = ease(t, 0, 6.4); q = ease(t, 6.4, dur)
    cx, cy, z = lerp(360, 820, p), lerp(500, 440, p), lerp(1.3, 1.06, p) + 0.03 * q
    src = img('img04').copy()
    fm = s04_fall(); n = cv2.resize(rng(4).random((60, 30)).astype(np.float32), (1600, 900))
    gy = (np.arange(900)[:, None] - t * 260) % 900
    strk = n[gy.astype(int), np.arange(1600)[None, :]]
    src += (fm * strk * 0.25)[..., None]
    Mb = cam(cx + 6, cy, z * 0.985); Mf = cam(cx, cy, z)
    pl = plate('img04').copy(); pl += (fm * strk * 0.25)[..., None] * (1 - mask('img04'))[..., None]
    F = layered(pl, 'img04', Mb, Mf, breathe=0.003 * math.sin(t * 1.1))
    # fireflies light up progressively and reveal the fairy
    R = rng(41); N = 28
    fx0 = R.uniform(150, 1500, N); fy0 = R.uniform(120, 820, N); ton = np.sort(R.uniform(0.3, 5.0, N)); ph = R.uniform(0, 6.28, N)
    hx, hy = 1160, 210
    lights = []; pos = []
    for i in range(N):
        g = ease(t, 6.6 + i * 0.03, 9.2 + i * 0.02)
        x = lerp(fx0[i] + 30 * math.sin(t * 0.8 + ph[i]), hx + 20 * math.cos(t * 3 + i), g)
        y = lerp(fy0[i] + 20 * math.cos(t * 0.6 + ph[i]), hy + 20 * math.sin(t * 3 + i), g)
        X, Y = pt(Mf, x, y); b = ease(t, ton[i], ton[i] + 0.7) * (0.6 + 0.4 * math.sin(t * 4 + ph[i]))
        lights.append((X, Y, 340, 1.0 * b)); pos.append((X, Y, b))
    amb = lerp(0.16, 1.0, ease(t, 1.0, 7.0))
    if amb < 0.999: F = light_mul(F, lights, amb)
    for X, Y, b in pos: glow(F, X, Y, 8, COL['hope2'], 1.2 * b); glow(F, X, Y, 26, COL['hope'], 0.6 * b); glow(F, X, Y, 60, COL['hope'], 0.15 * b)
    X, Y = pt(Mf, hx, hy)
    orb(F, X, Y, 14, COL['hope'], COL['hope2'], ease(t, 8.2, 9.6), 1 + 0.1 * math.sin(t * 2.5))
    bigword(F, t, "Hope", "ESPERANZA", 1540, 600, COL['hope'], 1.4, dur - 0.6, dim_from=lc('s04', 's04'))
    bokeh(F, t, 44, 9, [COL['hope'], COL['hope2']], 0.10 * ease(t, 3, 7))
    return F

def s05(t, dur):
    p = ease(t, 0, 5.0); q = ease(t, 5.0, dur)
    cx, cy, z = lerp(1100, 820, p), lerp(200, 440, p), lerp(1.35, 1.05, p) + 0.03 * q
    Mb = cam(cx - 18 * t, cy, z * 0.98); Mf = cam(cx, cy - 6 * math.sin(t * 1.3), z)
    F = layered(plate('img05'), 'img05', Mb, Mf, breathe=0.004 * math.sin(t * 1.6))
    twinkles(F, Mb, bright_points('img05', (0, 0, 1600, 500), 0.85, 30), t, (1, 0.95, 0.8), 0.8)
    streak(F, 1500, 60, 1050, 260, ramp(t, 1.2, 2.6), COL['joy2'], 0.9)
    streak(F, 300, 40, 40, 200, ramp(t, 7.4, 8.6), COL['joy2'], 0.7)
    for k in range(4):
        x = (2300 - ((t * (160 + 60 * k) + k * 700) % 2800)); F = cloud(F, 40 + k, x, 1000 - 20 * k, 1.1 + 0.2 * k, 0.55, '#d6b3e6')
    hx, hy = pt(Mf, 470, 330)
    if 5.4 < t < 8.2:
        u = ease(t, 5.4, 7.8); sx, sy = lerp(1500, hx, u), lerp(-40, hy, u) - 120 * math.sin(u * math.pi)
        sparkle(F, sx, sy, 30, COL['joy2'], 1.0); glow(F, sx, sy, 10, COL['joy'], 0.8)
    orb(F, hx, hy, 14, COL['joy'], COL['joy2'], ease(t, 7.6, 8.4), 1 + 0.1 * math.sin(t * 2.2))
    motes(F, t, 51, 30, COL['joy2'], (0, 0, W, H), r=(1, 3), drift=(-30, 10), kind='spark', a=0.6)
    bigword(F, t, "Happiness", "FELICIDAD", 1480, 560, COL['joy'], 0.6, dur - 0.6, dim_from=lc('s05', 's05'))
    X_, Y_ = pt(Mb, 1450, 130); F = rays(F, X_, Y_, 0.25, (1, 0.9, 0.6), 0.75, 0.4); bokeh(F, t, 54, 8, [COL['joy'], COL['hope2']], 0.09, drift=(-40, 4))
    return F

FACES = [('img02', 720, 190, 'love'), ('img03', 690, 225, 'health'), ('img04', 795, 245, 'hope'), ('img05', 760, 150, 'joy')]
def emerald_call(F, x, y, t, t0, a=1.0):
    g = ease(t, t0, t0 + 1.5) * a
    if g <= 0: return
    glow(F, x, y, 160, COL['emerald'], 0.45 * g); sparkle(F, x, y, 90 + 12 * math.sin(t * 3), COL['emerald'] * 1.3, g)
    orb(F, x, y, 14, COL['emerald'], COL['emerald2'], g, 1 + 0.1 * math.sin(t * 4))
    rr = np.zeros((H // 2, W // 2), np.float32)
    for k in range(6):
        ph = (t - t0 - 1.0 - k * 1.3)
        if 0 < ph < 3:
            cv2.circle(rr, (int(x * 2), int(y * 2)), int(ph * 520 * 2 / 2 * 2) // 2, float((1 - ph / 3) * 0.6), 3, cv2.LINE_AA, 2)
    F += cv2.GaussianBlur(cv2.resize(rr, (W, H)), (0, 0), 6)[..., None] * COL['emerald'] * g

def s06(t, dur):
    sx, sy = 1300, 300
    def skyshot(tt):
        S = sky(tt, ox=-tt * 10, oy=0, z=1.05 + 0.01 * tt)
        emerald_call(S, sx, sy, tt, 0.8)
        return S
    if t < 4.9 or t > 10.6:
        F = skyshot(t)
        if t > 10.6:
            for i, k in enumerate(FAIRY):
                u = ease(t, 10.6 + i * 0.1, dur + 0.6)
                x = lerp(300 + i * 420, sx - 100 + i * 60, u); y = lerp(1150, sy + 80, u)
                orb(F, x, y, 14, COL[k], COL[k + '2'], 1.0); sparkle(F, x, y, 40, COL[k + '2'], 0.7)
        return F
    k = min(3, int((t - 4.9) / 1.45)); tl = t - 4.9 - k * 1.45
    def face(i, tt):
        n, fx_, fy_, c = FACES[i]
        M = cam(fx_ + 10 * tt, fy_ + 60 + 4 * tt, 1.7 + 0.04 * tt)
        G = sharpen(warp(img(n), M), 0.35)
        G = G * 0.78 + COL['emerald'] * 0.10 + G * COL['emerald'] * 0.25 * (0.5 + 0.5 * math.sin(tt * 6))
        orb(G, 1650, 860, 16, COL[c], COL[c + '2'], 0.6 + 0.4 * ease(tt, 0.2, 1.2), 1.2)
        glow(G, 1500, 80, 260, COL['emerald'], 0.35 * (0.5 + 0.5 * math.sin(tt * 4)))
        return G
    F = face(k, tl)
    if tl < 0.35 and k > 0: F = over(face(k - 1, tl + 1.45), F, ease(tl, 0, 0.35))
    if t < 5.25: F = over(skyshot(t), F, ease(t, 4.9, 5.25))
    if t > 10.25: F = over(F, skyshot(t), ease(t, 10.25, 10.6))
    return F

TRAIL = [('love', 120, 400, 0.0), ('joy', 760, 470, 1.3), ('hope', 120, 800, 2.1), ('health', 800, 720, 3.4)]
def s07(t, dur):
    p = ease(t, 0, dur)
    # single-layer move: the img06 mask misses parts of the burgundy fairy, so no 2.5D split here
    Mb = cam(lerp(800, 815, p), 450 + 4 * math.sin(t * 1.5), lerp(1.06, 1.12, p)); Mf = Mb
    F = warp(img('img06'), Mb)
    X, Y = pt(Mb, 1520, 65); emerald_call(F, X, Y, t, -2.0, 0.8)
    for c, ex, ey, ph in TRAIL:
        X0, Y0 = pt(Mf, ex, ey)
        for k in range(70):
            d = k * 16; w_ = 26 * math.sin(k * 0.22 - t * 4 + ph) * min(1, k / 10)
            x = X0 - d * 0.93 + w_ * 0.36; y = Y0 + d * 0.36 + w_ * 0.93
            glow(F, x, y, 7 - k * 0.06, COL[c], 0.55 * (1 - k / 70));
            if k % 9 == 0: sparkle(F, x, y, 14, COL[c + '2'], 0.5 * (1 - k / 70))
    for k in range(3):
        x = 2400 - ((t * (300 + 90 * k) + k * 900) % 3000); F = cloud(F, 70 + k, x, 1020 - 30 * k, 1.3, 0.5, '#f3c7d9')
    return F

def s08(t, dur):
    p = ease(t, 0, 6.5); q = ease(t, 6.5, dur)
    M = cam(800, lerp(150, 470, p), lerp(1.6, 1.05, p) + 0.05 * q)
    F = warp(img('img07'), M)
    twinkles(F, M, bright_points('img07', (0, 0, 1600, 360), 0.9, 24, 40), t, (1, 0.9, 0.65), 0.9)
    F = petals(F, t, 81, 18, hexcol('#c99bf0'), speed=0.6, size=0.8)
    motes(F, t, 82, 40, COL['gold'], r=(1, 2.5), drift=(5, -12), a=0.6)
    X, Y = pt(M, 800, 745)
    g = ease(t, dur - 4.8, dur - 0.5)
    glow(F, X, Y, 240 * scale_of(M) / 1.2, COL['gold'], 0.45 * g); sparkle(F, X, Y, 60, COL['joy2'], 0.6 * g)
    F = rays(F, X, Y, 0.6 * g, (1, 0.8, 0.45), 0.72, 0.5); bokeh(F, t, 84, 10, [COL['gold'], COL['hope']], 0.10)
    return F

ORBS = [('love', 600, 658), ('health', 757, 605), ('hope', 900, 612), ('joy', 1010, 658)]
@functools.lru_cache(None)
def orb_dim():
    y, x = np.mgrid[0:900, 0:1600].astype(np.float32)
    return [np.exp(-((x - ox) ** 2 + (y - oy) ** 2) / (2 * 42 ** 2)) for _, ox, oy in ORBS]

def s09(t, dur):
    ids = ['s09a', 's09b', 's09c', 's09d']; on = [lc(i, 's09') - 0.3 for i in ids]
    end = lc('s09d', 's09') + ld('s09d') + 0.4
    keys = [(0, 800, 520, 1.05)] + [(on[i], ORBS[i][1], 560, 1.3) for i in range(4)] + [(end, 810, 560, 1.12), (dur, 810, 560, 1.16)]
    cx, cy, z = keys[0][1:]
    for (t0, x0, y0, z0), (t1, x1, y1, z1) in zip(keys, keys[1:]):
        if t >= t0: u = ease(t, t0, min(t1, t0 + 1.6)); cx, cy, z = lerp(x0, x1, u), lerp(y0, y1, u), lerp(z0, z1, u)
    src = img('img09' if False else 'img08').copy(); D = orb_dim()
    orbit = ease(t, end, end + 1.2)
    for i in range(4):
        lit = ease(t, on[i], on[i] + 0.6)
        dimv = 0.55 * (1 - lit) + 0.55 * orbit
        src *= (1 - dimv * D[i])[..., None]
    M = cam(cx, cy, z); F = warp(src, M); s = scale_of(M) / 1.2
    for i, (c, ox, oy) in enumerate(ORBS):
        lit = ease(t, on[i], on[i] + 0.6) * (1 - orbit)
        X, Y = pt(M, ox, oy)
        burst = math.exp(-((t - on[i] - 0.3) ** 2) / 0.05)
        if lit > 0:
            orb(F, X, Y, 16 * s, COL[c], COL[c + '2'], lit, 1 + 0.08 * math.sin(t * 3 + i)); sparkle(F, X, Y, 140 * s, COL[c + '2'], burst)
            act = window(t, on[i], on[i] + ld(ids[i]) + 1.0, 0.3, 0.8)
            R = rng(90 + i)
            for k in range(22):
                ang = R.uniform(0, 6.28); sp = R.uniform(40, 120); ph = R.uniform(0, 3)
                tt = (t - on[i] + ph) % 3.0
                px = X + math.cos(ang) * sp * tt * s; py = Y + math.sin(ang) * sp * tt * s * 0.6 - 40 * tt * s
                f = act * (1 - tt / 3)
                if c == 'joy': sparkle(F, px, py, 16, COL['joy2'], f)
                elif c == 'love': glow(F, px, py, 5, COL['love2'], f); glow(F, px, py, 2.5, (1, 0.8, 0.85), f)
                else: glow(F, px, py, 4 + 2 * (c == 'hope'), COL[c + '2'], f)
    if orbit > 0:
        PX, PY = pt(M, 815, 690)
        for i, (c, _, _) in enumerate(ORBS):
            ang = (t - end) * 1.6 + i * math.pi / 2
            x = PX + math.cos(ang) * 300 * s; y = PY + math.sin(ang) * 80 * s
            orb(F, x, y, 14 * s, COL[c], COL[c + '2'], orbit)
            for k in range(1, 12): glow(F, PX + math.cos(ang - k * 0.06) * 300 * s, PY + math.sin(ang - k * 0.06) * 80 * s, 6, COL[c], orbit * 0.4 * (1 - k / 12))
        glow(F, PX, PY, 220 * s, COL['gold'], 0.25 * orbit)
    return F

ENV_Q = np.float32([(617, 492), (955, 442), (1004, 634), (657, 692)])
@functools.lru_cache(None)
def env_assets():
    a = img('img09'); m = poly_mask(ENV_Q, 2)
    pl = inpaint(a, cv2.dilate(m, np.ones((9, 9), np.float32)))
    base = cv2.medianBlur((a * 255).astype(np.uint8), 21).astype(np.float32) / 255
    y, x = np.mgrid[0:900, 0:1600].astype(np.float32)
    seal = np.exp(-(((x - 811) ** 2 + (y - 555) ** 2) / (2 * 40 ** 2)) ** 2)
    jewel = np.exp(-(((x - 828) ** 2 + (y - 628) ** 2) / (2 * 20 ** 2)) ** 2)
    return pl, m, base, np.clip(seal * 1.2, 0, 1), np.clip(jewel * 1.2, 0, 1)

@functools.lru_cache(None)
def env_sprite(w=420):
    a = img('img09'); h = int(w * 0.55)
    P = cv2.getPerspectiveTransform(ENV_Q, np.float32([(0, 0), (w, 0), (w, h), (0, h)]))
    rgb = cv2.warpPerspective(a, P, (w, h), flags=cv2.INTER_CUBIC)
    al = np.zeros((h, w), np.float32); cv2.rectangle(al, (2, 2), (w - 3, h - 3), 1.0, -1); al = cv2.GaussianBlur(al, (0, 0), 1.2)
    return rgb, al

def s10(t, dur):
    pl, m, base, seal, jewel = env_assets(); a = img('img09')
    sil = ease(t, 3.2, 4.4); surf = ease(t, 4.2, 5.8); fil = ease(t, 5.6, 7.2); se = ease(t, 7.2, 7.8); je = ease(t, 8.0, 8.5)
    env = base * (1 - fil * (1 - np.maximum(seal, jewel)))[..., None] + a * (fil * (1 - np.maximum(seal, jewel)))[..., None]
    env = env * (1 - np.maximum(seal * se, jewel * je))[..., None] + a * np.maximum(seal * se, jewel * je)[..., None]
    env = env * lerp(0.5, 1.0, surf)
    src = pl * (1 - m * surf)[..., None] + env * (m * surf)[..., None]
    p = ease(t, 0, dur)
    M = cam(lerp(800, 810, p), lerp(500, 555, p), lerp(1.08, 1.32, p)); F = warp(src, M); s = scale_of(M) / 1.2
    CX, CY = pt(M, 810, 560)
    # swirl of the four wishes
    sw = window(t, 0, 9.5, 0.4, 2.0)
    for i, c in enumerate(FAIRY):
        for k in range(40):
            u = ((t * 0.35 + k / 40) % 1.0)
            r = (1 - u) * 520 * s; ang = i * math.pi / 2 + u * 9 + t * 0.5
            x = CX + math.cos(ang) * r; y = CY + math.sin(ang) * r * 0.55
            glow(F, x, y, 5, COL[c], sw * 0.7 * u);
            if k % 6 == 0: sparkle(F, x, y, 14, COL[c + '2'], sw * 0.6 * u)
    orb(F, CX, CY, 20 * s, COL['emerald'], COL['emerald2'], window(t, 1.6, 5.2, 1.0, 1.2), 1 + 0.2 * math.sin(t * 5))
    if sil > 0:
        e = np.zeros((H // 2, W // 2), np.float32)
        Q = np.float32([pt(M, x, y) for x, y in ENV_Q]) / 2
        cv2.polylines(e, [np.int32(Q * 4)], True, 1.0, 3, cv2.LINE_AA, 2)
        e = cv2.GaussianBlur(cv2.resize(e, (W, H)), (0, 0), 3)
        F += e[..., None] * (COL['emerald2'] * 0.6 + COL['gold'] * 0.6) * sil * (1 - 0.6 * fil)
    X, Y = pt(M, 811, 555); sparkle(F, X, Y, 160 * s, COL['joy2'], math.exp(-((t - 7.5) ** 2) / 0.04))
    X, Y = pt(M, 828, 628); sparkle(F, X, Y, 120 * s, COL['emerald2'], math.exp(-((t - 8.3) ** 2) / 0.03))
    cl = math.exp(-((t - 8.6) ** 2) / 0.25)
    glow(F, CX, CY, 500, COL['gold'], 0.35 * cl)
    motes(F, t, 101, 40, COL['joy2'], r=(1, 3), drift=(0, -20), kind='spark', a=0.5 * ease(t, 8.4, 9.5))
    F = rays(F, CX, CY, 0.25 + 0.6 * cl, (1, 0.85, 0.55), 0.7, 0.55)
    return F

@functools.lru_cache(None)
def s11_plate():
    return inpaint(img('img10'), poly_mask([(672, 440), (940, 440), (945, 665), (668, 665)], 3))

def s11(t, dur):
    p = ease(t, 0, dur)
    M = cam(800, lerp(455, 445, p), lerp(1.0, 1.05, p)); F = warp(s11_plate(), M); s = scale_of(M) / 1.2
    rise = ease(t, 0.3, 4.5)
    ex, ey = pt(M, 805, lerp(560, 455, rise) + 6 * math.sin(t * 2))
    glow(F, ex, ey, 300 * s, COL['emerald'], 0.4); glow(F, ex, ey, 180 * s, COL['gold'], 0.45)
    rgb, al = env_sprite()
    sc = 340 * s * 1.2 / rgb.shape[1]; ang = -4 + 2 * math.sin(t * 1.3)
    Mr = cv2.getRotationMatrix2D((rgb.shape[1] / 2, rgb.shape[0] / 2), ang, sc); Mr[:, 2] += [ex - rgb.shape[1] / 2, ey - rgb.shape[0] / 2]
    L = cv2.warpAffine(np.dstack([rgb, al]), Mr, (W, H), flags=cv2.INTER_CUBIC)
    F = over(F, L[..., :3] * 1.08, L[..., 3])
    sparkle(F, ex + 5 * s, ey - 8 * s, 70 * s, COL['joy2'], 0.5 + 0.3 * math.sin(t * 4))
    # wings brighten
    for i, (wx, wy) in enumerate([(150, 420), (520, 300), (1130, 300), (1460, 400)]):
        X, Y = pt(M, wx, wy); glow(F, X, Y, 220 * s, COL[FAIRY[i] + '2'], 0.18 * ease(t, 1.0, 3.0) * (0.7 + 0.3 * math.sin(t * 3 + i)))
    motes(F, t, 111, 50, COL['joy2'], r=(1, 3), drift=(0, -25), kind='spark', a=0.7)
    return F

@functools.lru_cache(None)
def s12_ocean():
    return poly_mask([(300, 580), (1400, 560), (1500, 820), (200, 840)], 12) * (1 - np.clip(mask('img11') * 2, 0, 1))

def s12(t, dur):
    p = ease(t, 0, dur)
    bg = ripple(plate('img11'), s12_ocean(), t, amp=1.4, ky=0.25, w=2.6)
    Mb = cam(lerp(800, 760, p), 450, lerp(1.1, 1.04, p)); Mf = cam(lerp(800, 812, p), 450 + 8 * math.sin(t * 1.4), lerp(1.12, 1.06, p))
    F = layered(bg, 'img11', Mb, Mf)
    for k in range(5):
        x = 2400 - ((t * (380 + 140 * k) + k * 620) % 3000)
        F = cloud(F, 120 + k, x, 1030 - 25 * (k % 2), 1.2 + 0.25 * (k % 3), 0.55, '#ffd6e6' if k % 2 else '#f0c8ff')
    for k in range(2):
        x = 2400 - ((t * (520 + 200 * k) + k * 1300) % 3200); F = cloud(F, 140 + k, x, 60, 1.0, 0.35, '#ffe6f0')
    R = rng(12)
    for i in range(36):
        y = R.uniform(100, 1000); sp = R.uniform(700, 1400); x = W + 200 - ((t * sp + R.uniform(0, 3000)) % (W + 600))
        for k in range(10): glow(F, x + k * 9, y, 2.5, COL['joy2'], 0.35 * (1 - k / 10))
    X, Y = pt(Mf, 800, 410); sparkle(F, X, Y, 90, COL['emerald2'], 0.35 + 0.2 * math.sin(t * 3))
    motes(F, t, 121, 40, COL['joy2'], r=(1, 3), drift=(-120, 0), kind='spark', a=0.7)
    X_, Y_ = pt(Mb, 800, 640); F = rays(F, X_, Y_, 0.4, (1, 0.75, 0.55), 0.72, 0.5)
    return F

@functools.lru_cache(None)
def s13_river():
    return poly_mask([(640, 590), (1600, 590), (1600, 900), (900, 900), (640, 760)], 10) * (1 - np.clip(mask('img12') * 2, 0, 1))

def lantern(F, x, y, sc, a):
    glow(F, x, y, 40 * sc, COL['warm'], 0.35 * a); glow(F, x, y, 12 * sc, hexcol('#ffd39a'), 0.9 * a); glow(F, x, y + 4 * sc, 6 * sc, (1, 0.95, 0.8), 0.6 * a)

def s13(t, dur):
    p = ease(t, 0, dur)
    bg = ripple(plate('img12'), s13_river(), t, amp=1.5, ky=0.2)
    bg = wave_region(bg, (1405, 70, 1570, 300), 1568, t, amp=6, k=0.05, w=4)
    Mb = cam(lerp(760, 880, p), lerp(450, 440, p), lerp(1.1, 1.17, p)); Mf = cam(lerp(760, 850, p), 450 + 6 * math.sin(t * 1.5), lerp(1.1, 1.15, p))
    F = layered(bg, 'img12', Mb, Mf)
    twinkles(F, Mb, bright_points('img12', (900, 0, 1600, 200), 0.85, 10, 40), t, (1, 0.85, 0.6), 0.6)
    R = rng(13)
    for i in range(16):
        x0 = R.uniform(900, 1900); y0 = R.uniform(400, 1200); v = R.uniform(25, 55)
        y = y0 - v * (t + 3); sc = R.uniform(0.5, 1.1)
        if -50 < y < H + 50: lantern(F, x0 + 15 * math.sin(t * 0.7 + i), y, sc, 0.9)
    if t > dur - 2.6:
        u = ease(t, dur - 2.6, dur + TR); lantern(F, lerp(1500, 260, u), lerp(700, 300, u), 1.3, 1.0)
    X_, Y_ = pt(Mb, 1270, 330); F = rays(F, X_, Y_, 0.3, (1, 0.75, 0.5), 0.72, 0.45); bokeh(F, t, 134, 8, [COL['warm'], COL['hope']], 0.10)
    return F

def s14_cam(t, dur): p = ease(t, 0, dur); return lerp(800, 730, p), lerp(450, 410, p), lerp(1.0, 1.12, p)
def candles(F, M, pts, t, a=1.0):
    for i, (x, y, _) in enumerate(pts):
        X, Y = pt(M, x, y); fl = 0.8 + 0.12 * math.sin(t * 11 + i * 2) + 0.08 * math.sin(t * 17.3 + i)
        glow(F, X, Y, 70 * scale_of(M) / 1.2, COL['warm'], 0.28 * fl * a); glow(F, X, Y, 14, (1, 0.9, 0.7), 0.25 * fl * a)

def s14(t, dur):
    cx, cy, z = s14_cam(t, dur)
    Mb = cam(cx + 5, cy, z * 0.99); Mf = cam(cx, cy, z)
    F = layered(plate('img13'), 'img13', Mb, Mf, breathe=0.003 * math.sin(t * 1.0))
    twinkles(F, Mb, bright_points('img13', (920, 0, 1420, 330), 0.82, 26, 30), t, (1, 0.97, 0.9), 0.9, 0.8)
    candles(F, Mb, bright_points('img13', (0, 330, 260, 470), 0.9, 3, 40) + bright_points('img13', (380, 60, 480, 200), 0.9, 1), t)
    X0, Y0 = pt(Mb, 1430, 240); X1, Y1 = pt(Mb, 1010, 330)
    streak(F, X0, Y0, X1, Y1, ramp(t, 5.6, 7.0), (1, 0.97, 0.9), 1.0, 0.35, 3)
    motes(F, t, 141, 26, COL['gold'], r=(1, 2.2), drift=(4, -8), a=0.4)
    bokeh(F, t, 144, 7, [COL['warm'], COL['gold']], 0.07)
    return F

# fairy sprites cut from the flying illustration (img06)
SPR_POLY = {'love': [(40, 60), (745, 60), (745, 330), (560, 470), (40, 470)], 'joy': [(745, 40), (1530, 40), (1530, 530), (745, 530), (700, 330)],
            'hope': [(0, 470), (560, 470), (800, 560), (800, 900), (0, 900)], 'health': [(780, 430), (1320, 430), (1320, 870), (780, 870)]}
@functools.lru_cache(None)
def sprite(c, height):
    m = mask('img06', 1.0) * poly_mask(SPR_POLY[c], 3)
    ys, xs = np.where(m > 0.1); x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    rgb = img('img06')[y0:y1, x0:x1]; al = m[y0:y1, x0:x1]
    sc = height / (y1 - y0); w = max(4, int((x1 - x0) * sc))
    return cv2.resize(rgb, (w, height), interpolation=cv2.INTER_AREA)[:, ::-1].copy(), cv2.resize(al, (w, height), interpolation=cv2.INTER_AREA)[:, ::-1].copy()

def draw_fairy(F, c, x, y, h, t, a=1.0, i=0):
    if a <= 0: return
    glow(F, x, y, h * 1.1, COL[c], 0.35 * a); glow(F, x, y, h * 0.5, COL[c + '2'], 0.25 * a)
    flap = 0.55 + 0.45 * abs(math.sin(t * 14 + i))
    wl = np.zeros((int(h * 1.6), int(h * 1.6)), np.float32); cxw = wl.shape[1] // 2; cyw = wl.shape[0] // 2
    for sgn in (-1, 1):
        cv2.ellipse(wl, (cxw + int(sgn * h * 0.25 * flap), cyw - int(h * 0.2)), (int(h * 0.32 * flap) + 2, int(h * 0.5)), sgn * 25, 0, 360, 0.5, -1, cv2.LINE_AA)
    wl = cv2.GaussianBlur(wl, (0, 0), 2)
    blit(F, (wl[..., None] * (COL[c + '2'] * 0.6 + 0.4)).astype(np.float32), wl, x + h * 0.1, y - h * 0.1, a)
    rgb, al = sprite(c, int(h))
    blit(F, rgb * al[..., None], al, x, y, a)
    sparkle(F, x - h * 0.2, y + h * 0.3, h * 0.5, COL[c + '2'], 0.4 * a)

S15_CAM = (520, 322, 2.0)
def sharpen(F, k=0.45): return F + k * (F - cv2.GaussianBlur(F, (0, 0), 1.6))

def fairy_light(F, c, x, y, t, a=1.0, i=0, size=1.0):
    """A fairy as a living light: glowing core, flapping wing glints and a sparkle trail."""
    if a <= 0: return
    flap = abs(math.sin(t * 9 + i * 1.3))
    tglow(F, x, y, 64 * size, COL[c], 0.35 * a); tglow(F, x, y, 24 * size, COL[c], 0.75 * a)
    glow(F, x, y, 6 * size, COL[c + '2'], 0.8 * a); sparkle(F, x, y, 34 * size, COL[c] * 0.6 + COL[c + '2'] * 0.4, 0.55 * a * (0.75 + 0.25 * flap))
    for sgn in (-1, 1):
        for k in range(5):
            wx = x + sgn * (8 + k * 5) * size * (0.4 + 0.6 * flap); wy = y - (6 + k * 4) * size
            tglow(F, wx, wy, (6 - 0.7 * k) * size, COL[c + '2'] * 0.7 + COL[c] * 0.3, 0.6 * a * (1 - k / 5))
    for k in range(1, 14):
        tt = t - k * 0.05
        glow(F, x + 18 * k * size * math.cos(tt * 2 + i), y + 10 * k * size * 0.4 + 6 * math.sin(tt * 5 + i), 3 * size, COL[c], 0.35 * a * (1 - k / 14))

def fairies_group(F, t, P, h, a, t_in=None):
    for i, c in enumerate(['love', 'health', 'hope', 'joy']):
        x, y = P[i]; bob = 8 * math.sin(t * 2 + i * 1.6)
        fairy_light(F, c, x, y + bob, t, a, i, 2.0 * max(0.8, h / 120))

def s15(t, dur):
    p = ease(t, 0, dur); cx, cy, z = S15_CAM
    M = cam(cx + 10 * p, cy - 4 * p, z + 0.05 * p); F = sharpen(warp(img('img14'), M))
    candles(F, M, bright_points('img14', (0, 250, 300, 520), 0.9, 3, 40), t)
    hover = [(560, 330), (300, 470), (560, 640), (280, 230)]
    P = []
    for i in range(4):
        u = ease(t, 0.8 + i * 0.35, 4.2 + i * 0.35)
        sx, sy = W + 120, 760 + i * 60
        P.append((lerp(sx, hover[i][0], u), lerp(sy, hover[i][1], u) + 120 * math.sin(u * math.pi)))
    fairies_group(F, t, P, 120, ease(t, 1.2, 2.6))
    motes(F, t, 151, 30, COL['joy2'], (900, 0, W, H), r=(1, 2.5), kind='spark', a=0.6)
    return F

def s16(t, dur):
    p = ease(t, 0, 3.8); q = ease(t, 5.0, dur)
    cx, cy, z = S15_CAM
    cx, cy, z = lerp(cx + 10, 930, p) + 110 * q, lerp(cy - 4, 470, p) + 70 * q, lerp(z + 0.05, 1.25, p) + 0.35 * q
    M = cam(cx, cy, z); F = warp(img('img14'), M); s = scale_of(M) / 1.2
    if z > 1.6: F = sharpen(F, 0.3)
    candles(F, M, bright_points('img14', (0, 250, 300, 520), 0.9, 3, 40), t)
    EX, EY = pt(M, 1050, 560)
    hover0 = [(560, 330), (300, 470), (560, 640), (280, 230)]
    tgt = [(EX - 220 * s, EY - 170 * s), (EX + 230 * s, EY - 150 * s), (EX - 260 * s, EY + 60 * s), (EX + 260 * s, EY + 70 * s)]
    P = []
    for i in range(4):
        u = ease(t, 0.3 + 0.15 * i, 3.8); out = ease(t, 6.0, 8.5)
        x, y = lerp(hover0[i][0], tgt[i][0], u), lerp(hover0[i][1], tgt[i][1], u) + 160 * math.sin(u * math.pi) + 30 * s * math.sin(ease(t, 3.0, 4.6) * math.pi)
        P.append((lerp(x, x + 900, out), lerp(y, y - 250 + 60 * i, out)))
    fairies_group(F, t, P, 120, 1 - ease(t, 7.0, 8.5))
    glow(F, EX, EY, 260 * s, COL['emerald'], 0.25 + 0.1 * math.sin(t * 2)); glow(F, EX, EY, 140 * s, COL['gold'], 0.2)
    SX, SY = pt(M, 1052, 545); sparkle(F, SX, SY, 180 * s, COL['joy2'], math.exp(-((t - 4.6) ** 2) / 0.05))
    motes(F, t, 161, 30, COL['joy2'], r=(1, 2.5), drift=(0, -15), kind='spark', a=0.6)
    bokeh(F, t, 164, 7, [COL['warm'], COL['emerald']], 0.07)
    return F

def s17(t, dur):
    p = ease(t, 0, 6.0); q = ease(t, 6.0, dur + TR) ** 1.4
    cx, cy, z = lerp(800, 860, p), lerp(450, 470, p), lerp(1.0, 1.08, p)
    cx, cy, z = lerp(cx, 905, q), lerp(cy, 515, q), lerp(z, 3.4, q)
    M = cam(cx, cy, z); F = warp(img('img15'), M); s = scale_of(M) / 1.2
    X, Y = pt(M, 910, 520); glow(F, X, Y, 300 * s, COL['warm'], 0.30 + 0.05 * math.sin(t * 3))
    X2, Y2 = pt(M, 620, 260); glow(F, X2, Y2, 200 * s, COL['warm'], 0.16)
    candles(F, M, bright_points('img15', (0, 300, 300, 480), 0.9, 3, 40) + bright_points('img15', (1480, 600, 1600, 760), 0.9, 1), t)
    motes(F, t, 171, 34, COL['gold'], r=(1, 2.5), drift=(3, -10), kind='spark', a=0.6)
    bokeh(F, t, 174, 7, [COL['warm'], COL['gold']], 0.08)
    F = over(F, np.ones_like(F) * hexcol('#fff1d6'), 0.0 + 0.85 * ease(t, dur - 1.6, dur + TR))
    return F

# ----------------------------------------------------------------- the letter
LET_X, LET_Y, LET_W = 935, 545, 880
def letter_imgs(f):
    lid, en, es, fx = [l for l in LETTER if l[0] == f['id']][0]
    if fx == 'title':
        A = text_rgba(((en, ('script', 96), (0.48, 0.32, 0.06), 112, 0),), LET_W, shadow=0)
        B = text_rgba(((es, ('italic', 40, 500), INK_ES, 50, 0),), LET_W, shadow=0)
    elif fx == 'signature':
        A = text_rgba(((en, ('script', 104), (0.62, 0.42, 0.08), 124, 0),), 1100, shadow=0, glowcol=(0.5, 0.35, 0.05), glow_r=8)
        B = None
    else:
        sz = 47 if len(en) < 120 else 44 if len(en) < 170 else 40
        A = text_rgba(((en, ('serif', sz, 600), INK, int(sz * 1.22), 0),), LET_W, shadow=0)
        B = text_rgba(((es, ('italic', int(sz * 0.78), 500), INK_ES, int(sz * 0.78 * 1.28), 0),), LET_W, shadow=0)
    return A, B

def reveal_mask(al, boxes, prog, pad=40):
    m = np.zeros_like(al)
    tot = sum(b[2] for b in boxes); acc = prog * tot
    for j, (x, y, w, h) in enumerate(boxes):
        y0, y1 = int(y - 0.15 * h) + 20, int(y + h + 2 + (0.35 * h if j == len(boxes) - 1 else 0))
        if acc >= w: m[max(0, y0 - 20):y1, :] = 1.0
        elif acc > 0:
            xs = np.arange(al.shape[1], dtype=np.float32)
            m[max(0, y0 - 20):y1, :] = np.maximum(m[max(0, y0 - 20):y1, :], np.clip((x + acc - xs) / 26 + 0.5, 0, 1)[None, :])
            return m, (x + acc, y + h * 0.7)
        acc -= w
    return m, None

def wings(F, x, y, sz, a, t, side=None):
    for sgn in ((-1, 1) if side is None else (side,)):
        for k in range(4):
            wl = np.zeros((int(sz * 2), int(sz * 2)), np.float32)
            cv2.ellipse(wl, (int(sz), int(sz)), (int(sz * (0.9 - 0.18 * k)), int(sz * 0.18)), -20 - 14 * k, 0, 360, 0.6, -1, cv2.LINE_AA)
            wl = cv2.GaussianBlur(wl, (0, 0), 1.5)
            rgbp = (wl[..., None] * np.float32([1.0, 0.86, 0.5])).astype(np.float32)
            if sgn < 0: rgbp, wl = rgbp[:, ::-1], wl[:, ::-1]
            blit(F, np.ascontiguousarray(rgbp), np.ascontiguousarray(wl), x + sgn * sz * 0.6, y - sz * 0.15 + k * 4, a * (1 - 0.15 * k))
    glow(F, x, y, sz * 0.9, COL['gold'], 0.2 * a)

def py_ribbon(F, x0, y0, w, prog, a):
    if a <= 0: return
    L = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
    for j, col in enumerate([(0.84, 0.17, 0.2), (0.98, 0.97, 0.93), (0.0, 0.22, 0.66)]):
        pts = [(x0 + u, y0 + j * 9 + 10 * math.sin(u / w * 6.28 * 1.2)) for u in np.linspace(0, w * prog, 60)]
        if len(pts) > 1:
            P = np.int32(np.array(pts) * 4)
            cv2.polylines(L, [P], False, col, 9 * 4 // 4, cv2.LINE_AA, 2); cv2.polylines(A, [P], False, 1.0, 9 * 4 // 4, cv2.LINE_AA, 2)
    F[:] = over(F, L, A * a)

def s18(t, dur):
    z = lerp(1.75, 1.43, ease(t, 0, 2.2)) + 0.04 * ease(t, 2.2, dur)
    M = cam(lerp(905, 890, ease(t, 0, 2.2)), lerp(500, 445, ease(t, 0, 2.2)), z)
    F = warp(img('img16'), M) * np.float32([0.86, 0.84, 0.8])
    motes(F, t, 181, 26, COL['gold'], (1560, 0, W, H), r=(2, 6), drift=(0, -10), a=0.5)
    F = over(F, np.ones_like(F) * hexcol('#fff1d6'), 0.85 * (1 - ease(t, 0, 1.6)))
    for f in LET:
        if not (f['t0'] - 0.1 < t < f['t1'] + 0.8): continue
        A, B = letter_imgs(f)
        fa = 1 - ease(t, f['t1'], f['t1'] + 0.7)
        hA = A[1].shape[0]; hB = B[1].shape[0] if B else 0
        yA = LET_Y - (hA + hB - 60) / 2 + hA / 2; yB = yA + hA / 2 + hB / 2 - 50
        if f['fx'] == 'signature': yA = LET_Y - 60
        quiet = f['fx'] == 'quiet'
        prog = ramp(t, f['v0'] - 0.1, f['en_end'])
        if quiet: prog = ease(t, f['v0'] - 0.1, f['en_end'] + 0.3)
        m, head = reveal_mask(A[1], A[2], prog)
        blit(F, A[0], A[1], LET_X, yA, fa, m)
        if head and fa > 0.5:
            hx, hy = LET_X - A[1].shape[1] / 2 + head[0], yA - hA / 2 + head[1]
            tglow(F, hx, hy, 14, (0.75, 0.5, 0.1), 0.7); sparkle(F, hx, hy, 22, (1, 0.9, 0.6), 0.5)
        if B:
            pb = ramp(t, f['es0'], f['es1'])
            mb, _ = reveal_mask(B[1], B[2], pb)
            blit(F, B[0], B[1], LET_X, yB, fa * 0.97, mb)
        tl = t - f['t0']; act = window(t, f['t0'], f['t1'] + 0.7, 0.8, 0.8)
        if f['fx'] == 'love':
            F = petals(F, t, 1801, 22, COL['love'], speed=0.5, size=0.9, a=act)
        elif f['fx'] == 'health':
            x0, y0 = pt(M, 300, 70); x1, y1 = pt(M, 1450, 860)
            per = 2 * ((x1 - x0) + (y1 - y0))
            for k in range(46):
                d = ((tl * 520 - k * 11) % per)
                if d < x1 - x0: x, y = x0 + d, y0
                elif d < (x1 - x0) + (y1 - y0): x, y = x1, y0 + d - (x1 - x0)
                elif d < 2 * (x1 - x0) + (y1 - y0): x, y = x1 - (d - (x1 - x0) - (y1 - y0)), y1
                else: x, y = x0, y1 - (d - 2 * (x1 - x0) - (y1 - y0))
                tglow(F, x, y, 12, (0.15, 0.4, 0.95), act * 0.8 * (1 - k / 46))
            R = rng(1802)
            for k in range(22):
                x = R.uniform(380, 1500); y = (R.uniform(0, H) + tl * R.uniform(40, 90)) % (H + 60) - 30
                tglow(F, x, y, 7, (0.2, 0.5, 1.0), act * 0.75); glow(F, x, y, 2, (1, 1, 1), act * 0.4)
        elif f['fx'] == 'hope':
            R = rng(1803)
            for k in range(30):
                x = R.uniform(420, 1450) + 40 * math.sin(t * 0.7 + k); y = R.uniform(yA - 260, yB + 240) + 30 * math.cos(t * 0.9 + k)
                b = act * (0.5 + 0.5 * math.sin(t * 3 + k * 1.3))
                tglow(F, x, y, 16, (0.55, 0.3, 0.9), 0.7 * b); glow(F, x, y, 3, (1, 0.95, 1), 0.6 * b)
        elif f['fx'] == 'happiness':
            R = rng(1805)
            for k in range(34):
                x = R.uniform(360, 1560); v = R.uniform(70, 150); y = (R.uniform(0, H) + tl * v) % (H + 100) - 50
                b = act * (0.5 + 0.5 * math.sin(t * 4 + k)); tglow(F, x, y, 12, (0.85, 0.58, 0.08), 0.7 * b); sparkle(F, x, y, R.uniform(14, 26), (1, 0.85, 0.4), 0.6 * b)
        elif f['fx'] == 'star':
            sx, sy = LET_X, 130; g = ease(t, f['v0'] + 1.5, f['v0'] + 3.0) * fa
            tglow(F, sx, sy, 70, (0.05, 0.6, 0.32), 0.7 * g); tglow(F, sx, sy, 22, (0.0, 0.5, 0.25), 0.9 * g); sparkle(F, sx, sy, 60, (0.6, 1, 0.8), 0.6 * g)
            for i, c in enumerate(FAIRY):
                ang = t * 1.4 + i * math.pi / 2; u = ease(t, f['v0'] + 2.4, f['v0'] + 4.0)
                r = lerp(500, 70, u)
                ox_, oy_ = sx + math.cos(ang) * r, sy + math.sin(ang) * r * 0.45
                tglow(F, ox_, oy_, 18, COL[c] * 0.8, 0.85 * g * u); glow(F, ox_, oy_, 3, (1, 1, 1), 0.6 * g * u)
        elif f['fx'] == 'signature':
            wa = ease(t, f['v0'] + 0.6, f['v0'] + 2.0) * fa
            wings(F, LET_X - A[1].shape[1] / 2 - 10, yA, 70, wa, t, -1); wings(F, LET_X + A[1].shape[1] / 2 + 10, yA, 70, wa, t, 1)
            py_ribbon(F, LET_X - 260, yA + 80, 520, ease(t, f['v0'] + 0.8, f['v0'] + 2.6), fa)
    return F

def s19(t, dur):
    p = ease(t, 0, dur)
    Mb = cam(lerp(780, 820, p), lerp(440, 420, p), lerp(1.0, 1.07, p) * 0.99); Mf = cam(lerp(780, 815, p), lerp(440, 420, p), lerp(1.0, 1.07, p))
    F = layered(plate('img17'), 'img17', Mb, Mf, breathe=0.003 * math.sin(t * 0.9))
    X, Y = pt(Mf, 790, 470); glow(F, X, Y, 300, COL['warm'], 0.28 + 0.06 * math.sin(t * 2.4))
    candles(F, Mb, bright_points('img17', (0, 560, 120, 720), 0.9, 2, 40) + bright_points('img17', (1300, 600, 1600, 900), 0.92, 3, 40), t)
    twinkles(F, Mb, bright_points('img17', (930, 0, 1480, 260), 0.8, 20, 30), t, (1, 0.97, 0.9), 0.8, 0.8)
    FX, FY = pt(Mf, 640, 300)
    WX, WY = pt(Mb, 1330, 300)
    for i, c in enumerate(FAIRY):
        a = ease(t, 0.8 + 0.3 * i, 2.2 + 0.3 * i)
        ox = FX + 520 + 70 * (i % 2) + 25 * math.sin(t * 1.3 + i); oy = FY + 60 + i * 95 + 18 * math.cos(t * 1.7 + i)
        u = ease(t, 5.6 + 0.2 * i, 8.4 + 0.2 * i)
        tx, ty = WX + (i - 1.5) * 90 * u, WY - 40 * u
        x, y = lerp(ox, tx, u), lerp(oy, ty, u) - 90 * math.sin(u * math.pi)
        disperse = ease(t, 8.6, 10.5)
        fairy_light(F, c, x, y, t, a * (1 - disperse), i, 2.3)
        if disperse > 0:
            R = rng(190 + i)
            for k in range(8):
                dx, dy = R.normal(0, 1, 2)
                glow(F, x + dx * 180 * disperse, y + dy * 90 * disperse + 40 * disperse, 4, COL[c + '2'], (1 - disperse) * 0.9)
    R = rng(199)
    for k in range(70):
        sx, sy = R.uniform(1130, 1520), R.uniform(240, 680); X, Y = pt(Mb, sx, sy)
        a = ease(t, 8.4 + R.uniform(0, 3.0), 9.2 + R.uniform(0, 3.0))
        glow(F, X, Y, R.uniform(2, 5), COL['warm'], a * (0.7 + 0.3 * math.sin(t * 3 + k)))
    motes(F, t, 191, 24, COL['gold'], r=(1, 2.2), drift=(3, -8), a=0.4)
    bokeh(F, t, 194, 8, [COL['warm'], COL['gold']], 0.08)
    return F

@functools.lru_cache(None)
def text_points(key, n):
    rgbp, al, _ = big_text(key)
    ys, xs = np.where(al > 0.5); R = rng(9); idx = R.choice(len(xs), min(n, len(xs)), replace=False)
    return np.stack([xs[idx] - al.shape[1] / 2, ys[idx] - al.shape[0] / 2], 1).astype(np.float32)

def big_text(key):
    if key == 'hb': return text_rgba(((FINAL_TEXTS[0][0], ('script', 128), GOLDT, 150, 0),), 1700, shadow=0.7, glowcol=(0.8, 0.55, 0.2), glow_r=14)
    if key == 'fp': return text_rgba(((FINAL_TEXTS[1][0], ('script', 104), GOLDT, 124, 0),), 1700, shadow=0.7, glowcol=(0.8, 0.55, 0.2), glow_r=12)
    return text_rgba(((FANDOM.upper(), ('cinzel', 76, 700), GOLDT, 92, 0),), 1800, shadow=0.7, glowcol=(0.85, 0.6, 0.2), glow_r=12)

def heart_xy(s, cx=960, cy=420, k=15.5):
    x = 16 * math.sin(s) ** 3; y = 13 * math.cos(s) - 5 * math.cos(2 * s) - 2 * math.cos(3 * s) - math.cos(4 * s)
    return cx + x * k, cy - y * k

HEART = {'love': (0, -math.pi / 2), 'health': (-math.pi, -math.pi / 2), 'hope': (math.pi, math.pi / 2), 'joy': (0, math.pi / 2)}
def s20(t, dur):
    # Becky -> camera rises to the night sky (gift box always kept out of frame)
    if t < 7.2:
        cy = lerp(330, 265, ease(t, 0.3, 3.0)); cx = lerp(520, 1000, ease(t, 2.0, 6.0))
        M = cam(cx, cy, 1.7 + 0.05 * ease(t, 0, 6)); B = warp(img('img18'), M)
        twinkles(B, M, bright_points('img18', (850, 0, 1450, 330), 0.82, 24, 30), t, (1, 0.97, 0.9), 0.8, 0.7)
        candles(B, M, bright_points('img18', (0, 280, 160, 420), 0.9, 3, 40), t)
        X, Y = pt(M, 560, 230); glow(B, X, Y, 260, COL['warm'], 0.18)
        F = B if t < 5.0 else over(B, sky(t, oy=-120 * ease(t, 5, 9)), ease(t, 5.0, 7.2))
    else: F = sky(t, oy=-120 * ease(t, 5, 9))
    cx, cy = 960, 420
    drawn = ease(t, 7.0, 12.0); fade_h = 1 - ease(t, 15.0, 16.6)
    for i, c in enumerate(FAIRY):
        s0, s1 = HEART[c]
        n = 70
        for k in range(int(n * drawn) + 1):
            s = lerp(s0, s1, k / n); x, y = heart_xy(s, cx, cy)
            glow(F, x, y, 6, COL[c], 0.55 * fade_h); glow(F, x, y, 2.5, COL[c + '2'], 0.7 * fade_h)
        if 6.4 < t < 15.0:
            x, y = heart_xy(lerp(s0, s1, drawn), cx, cy) if t > 7.0 else (lerp(200 + i * 500, heart_xy(s0, cx, cy)[0], ease(t, 6.4, 7.0)), lerp(1000, heart_xy(s0, cx, cy)[1], ease(t, 6.4, 7.0)))
            orb(F, x, y, 9, COL[c], COL[c + '2'], fade_h)
    g = ease(t, 11.6, 12.6) * (1 - ease(t, 15.5, 16.6))
    orb(F, cx, cy + 40, 16, COL['emerald'], COL['emerald2'], g, 1 + 0.12 * math.sin(t * 3)); sparkle(F, cx, cy + 40, 110, COL['emerald2'], g * (0.7 + 0.3 * math.sin(t * 2)))
    sparkle(F, cx, cy + 40, 300, COL['emerald2'], math.exp(-((t - 12.0) ** 2) / 0.05))
    # narration line as main text
    c = CUE['s20']; a = window(t, c['t'] - SC['s20']['start'] - 0.2, c['t'] - SC['s20']['start'] + c['d'] + 1.6, 0.6, 0.8)
    if a > 0: draw_sub(F, *LINES['s20'], a, y_bottom=1010, big=True)
    # heart particles -> texts
    def form(key, t0, cx_, cy_):
        P = text_points(key, 1000); R = rng(len(key)); stag = R.uniform(0, 0.6, len(P))
        q = np.clip((t - t0 - stag) / 1.5, 0, 1); q = q * q * (3 - 2 * q)
        if 0 < t - t0 < 2.6:
            for i in range(0, len(P), 2):
                ss = R.uniform(-math.pi, math.pi); hx, hy = heart_xy(ss, cx, cy)
                x = lerp(hx, cx_ + P[i, 0], q[i]); y = lerp(hy, cy_ + P[i, 1], q[i])
                glow(F, x, y, 3, COL[FAIRY[i % 4]] * 0.5 + COL['gold'] * 0.5, 0.6 * (1 - ease(t, t0 + 1.6, t0 + 2.6)))
    form('hb', 15.2, cx, 470)
    for key, es, t0, t1, y in [('hb', FINAL_TEXTS[0][1], 16.4, 21.0, 470), ('fp', FINAL_TEXTS[1][1], 21.2, 25.4, 470)]:
        a = window(t, t0, t1, 1.0, 0.9)
        if a > 0:
            rgbp, al, _ = big_text(key); blit(F, rgbp, al, cx, y, a)
            r2, a2, _ = text_rgba(((es, ('italic', 50, 500), IVORY, 60, 0),), 1600, shadow=0.9); blit(F, r2, a2, cx, y + 110, a * ease(t, t0 + 0.4, t0 + 1.4))
    a = window(t, 25.6, 33.4, 1.4, 1.8)
    if a > 0:
        rgbp, al, _ = big_text('fandom'); blit(F, rgbp, al, cx, 520, a)
        wings(F, cx - al.shape[1] / 2 - 5, 520, 85, a, t, -1); wings(F, cx + al.shape[1] / 2 + 5, 520, 85, a, t, 1)
        py_ribbon(F, cx - 300, 600, 600, ease(t, 26.2, 28.2), a)
        sparkle(F, cx, 330, 90 + 30 * math.sin(t * 2), COL['emerald2'], a * 0.8); orb(F, cx, 330, 10, COL['emerald'], COL['emerald2'], a)
        sparkle(F, cx, 330, 420, COL['emerald2'], math.exp(-((t - 31.0) ** 2) / 0.08))
    motes(F, t, 201, 40, COL['joy2'], r=(1, 2.5), drift=(0, -12), kind='spark', a=0.5)
    F = rays(F, cx, cy + 40, 0.5 * g, (0.6, 1, 0.8), 0.6, 0.4)
    F *= 1 - ease(t, 31.8, 34.6)
    return F

# ----------------------------------------------------------------- transitions & master
SCENES = dict(s01=s01, s02=s02, s03=s03, s04=s04, s05=s05, s06=s06, s07=s07, s08=s08, s09=s09, s10=s10, s11=s11,
              s12=s12, s13=s13, s14=s14, s15=s15, s16=s16, s17=s17, s18=s18, s19=s19, s20=s20)
ORDER = [s['name'] for s in T['scenes']]

def radial(p, x, y, soft=220):
    yy, xx = np.ogrid[0:H // 4, 0:W // 4]
    d = np.sqrt((xx * 4 - x) ** 2 + (yy * 4 - y) ** 2)
    r = p * 2400
    m = np.clip((r - d) / soft + 0.5, 0, 1).astype(np.float32)
    return cv2.resize(m, (W, H))[..., None]

def transition(A, B, name_b, p, t):
    """Narrative transitions (object-driven)."""
    if name_b == 's02':   # a pink petal carries us to the lapacho
        x, y = lerp(-60, W + 60, p), lerp(300, 650, p) + 60 * math.sin(p * 6)
        F = A * (1 - radial(p, x, y)) + B * radial(p, x, y)
        L = np.zeros_like(F); al = np.zeros((H, W), np.float32)
        cv2.ellipse(L, (int(x), int(y)), (30, 16), p * 400, 0, 360, (1.0, 0.62, 0.78), -1, cv2.LINE_AA)
        cv2.ellipse(al, (int(x), int(y)), (30, 16), p * 400, 0, 360, 1.0, -1, cv2.LINE_AA)
        return over(F, L, cv2.GaussianBlur(al, (0, 0), 1.5))
    if name_b == 's03':   # the petal becomes a drop of water
        F = A * (1 - p) + B * p; x, y = W / 2, lerp(300, 540, p)
        glow(F, x, y, 10, lerp(np.float32([1, .6, .8]), COL['health2'], p), 1.0); sparkle(F, x, y, 40, COL['health2'], p)
        return F
    if name_b == 's04':   # the blue sphere breaks into fireflies
        F = A * (1 - smooth(p)) ** 1.3 + B * smooth(p) * 0.2 + B * 0.8 * ease(p, 0.5, 1)
        R = rng(77)
        for k in range(40):
            ang = R.uniform(0, 6.28); r = p * R.uniform(200, 700)
            glow(F, W / 2 + math.cos(ang) * r, H / 2 + math.sin(ang) * r, 5, COL['hope2'] * p + COL['health2'] * (1 - p), 1 - p * 0.5)
        return F
    if name_b == 's05':   # a firefly rises and becomes a star
        x, y = W / 2, lerp(800, 160, smooth(p)); F = A * (1 - radial(p, x, y)) + B * radial(p, x, y)
        glow(F, x, y, 8, COL['hope2'] * (1 - p) + COL['joy2'] * p, 1.0); sparkle(F, x, y, 20 + 60 * p, COL['joy2'], p)
        return F
    if name_b == 's12':   # particles fill the screen and become clouds
        F = A * (1 - smooth(p)) + B * smooth(p)
        f = math.sin(p * math.pi)
        F = over(F, np.ones_like(F) * hexcol('#ffe9f2'), 0.75 * f)
        return F
    if name_b == 's14':   # a floating lantern becomes a candle in the castle
        x, y = 260, 300; F = A * (1 - radial(p, x, y, 300)) + B * radial(p, x, y, 300)
        lantern(F, x, y, 1.3, 1 - p); return F
    if name_b == 's18':
        return A * (1 - p) + B * p
    return A * (1 - smooth(p)) + B * smooth(p)

def frame(t):
    act = [s for s in T['scenes'] if s['start'] - 1e-6 <= t < s['start'] + s['dur']]
    if not act: return np.zeros((H, W, 3), np.uint8)
    if len(act) == 1:
        s = act[0]; F = SCENES[s['name']](t - s['start'], s['dur'])
    else:
        a, b = act[0], act[1]
        A = SCENES[a['name']](t - a['start'], a['dur']); B = SCENES[b['name']](t - b['start'], b['dur'])
        p = (t - b['start']) / (a['start'] + a['dur'] - b['start'])
        F = transition(A, B, b['name'], clamp(p), t)
    F = np.ascontiguousarray(F, dtype=np.float32)
    F = finish(F)
    subtitles(F, t)
    F = np.clip(F, 0, 1)
    return (F * 255 + 0.5).astype(np.uint8)
