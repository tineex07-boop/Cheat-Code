"""Timeline, compositing and render for "When Love Grows Wings".
  python3 src/build.py audio              -> render/mix.wav (+ stems)
  python3 src/build.py video A B out.mp4  -> renders seconds [A,B) with audio slice
  python3 src/build.py sample             -> 20 s approval sample (scene 14 -> letter)
  python3 src/build.py full               -> complete film
Uses only the delivered clips, parchment and final background. CapCut AI watermark (top-left,
x12-124 y11-39 at 1026x576) removed by a precise 16:9 crop (950x534 from y=42), then upscaled."""
import os, sys, json, math, subprocess, functools
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
from script import SCENES, LETTER, PAGES, FINAL, OUTRO
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 25
CROP = "crop=950:534:38:42,scale=1920:1080:flags=lanczos,unsharp=5:5:0.55:5:5:0.0"
DUR = json.load(open(f"{ROOT}/audio/voice/durations.json"))
LTX = {i: (en, es) for i, en, es in LETTER}
def clipdur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{ROOT}/assets/clips/{f}"]))

# ------------------------------------------------------------------ timeline
# clip 16-18 time remap (output s -> source s): hug 0-1.7, farewell 2.0-6.8, emerald star 6.8-10.0
REMAP = [(0.0, 0.0), (3.4, 1.7), (4.0, 2.0), (12.1, 6.8), (18.4, 10.0)]
OUTRO_AT = {"E1": 0.75, "E2": 5.35, "E3": 12.6}   # hug / farewell / star formation
def remap(t):
    for (a0, b0), (a1, b1) in zip(REMAP, REMAP[1:]):
        if t <= a1: return b0 + (b1 - b0) * (t - a0) / (a1 - a0)
    return REMAP[-1][1]
SLOW = f"{ROOT}/assets/cache/16-18_100fps.mp4"   # ffmpeg minterpolate (mci) of 16-18.mp4 at 100 fps
XF = 0.4          # short dissolve between clips
def timeline():
    ev = {"clips": [], "vo": [], "subs": [], "pages": [], "parchment": None, "final": None}
    t = 0.0; vo_end = -1.0
    for sid, f, en, es in SCENES:
        d = clipdur(f)
        if sid == "16-18":   # letter on parchment comes before the final sequence
            p0 = t - 0.12    # the sheet Becky holds becomes the letter page
            lt = p0 + 1.7
            for pg in PAGES:
                page_start = lt - 0.5
                for i in pg:
                    ev["vo"].append((lt, i)); ev["subs"].append((lt, lt + DUR[i], LTX[i][1], True))
                    lt += DUR[i] + 0.45
                ev["pages"].append((page_start, lt + 0.15, pg)); lt += 0.95   # pages never overlap
            ev["parchment"] = (p0, lt + 0.6); t = lt + 0.6 - 1.0
        start = t if not ev["clips"] else t - XF
        if sid == "16-18":
            d = REMAP[-1][0]
            for (i, _en, _es, moment) in OUTRO:
                v0 = start + OUTRO_AT[i]
                ev["vo"].append((v0, i)); ev["subs"].append((v0, v0 + DUR[i], _es, False))
        ev["clips"].append((start, d, f, sid))
        if en:
            v0 = max(start + (0.35 if DUR[sid] > 7 else 0.7), vo_end + 0.45)   # never overlap the previous line
            vo_end = v0 + DUR[sid]
            ev["vo"].append((v0, sid)); ev["subs"].append((v0, v0 + DUR[sid], es, False))
        t = start + d
    ev["final"] = (t - 0.6, t - 0.6 + 9.0)
    ev["total"] = ev["final"][1]
    return ev

# ------------------------------------------------------------------ text
FONT = f"{ROOT}/assets/fonts"
@functools.lru_cache(None)
def font(name, size, var=None):
    f = ImageFont.truetype(f"{FONT}/{name}", size)
    if var:
        try: f.set_variation_by_name(var)
        except Exception: pass
    return f
def wrap(text, f, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if f.getlength(trial) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = w
    lines.append(cur); return lines

def wrap_balanced(text, f, maxw):
    """Same number of lines as greedy wrap, but even line lengths (no orphan words)."""
    n = len(wrap(text, f, maxw)); lo = 0.4 * maxw; hi = maxw
    for _ in range(14):
        mid = (lo + hi) / 2
        if len(wrap(text, f, mid)) <= n: hi = mid
        else: lo = mid
    return wrap(text, f, hi)

def split_sub(text, f, maxw):
    """Spanish subtitle -> chunks of max 2 lines, split at punctuation when needed."""
    lines = wrap(text, f, maxw)
    if len(lines) <= 2: return [text]
    import re
    parts = re.split(r"(?<=[,;:])\s+", text); chunks, cur = [], ""
    for p in parts:
        trial = (cur + " " + p).strip()
        if len(wrap(trial, f, maxw)) <= 2: cur = trial
        else:
            if cur: chunks.append(cur)
            cur = p
    chunks.append(cur)
    out = []
    for c in chunks:
        if len(wrap(c, f, maxw)) <= 2: out.append(c)
        else:
            ws = c.split(); h = len(ws) // 2; out += [" ".join(ws[:h]), " ".join(ws[h:])]
    return out

@functools.lru_cache(None)
def sub_rgba(text):
    f = font("Inter-SemiBold.otf", 54); lines = wrap_balanced(text, f, 1560); lh = 68
    img = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for k, ln in enumerate(lines):
        x = (W - f.getlength(ln)) / 2; y = 14 + k * lh
        ds.text((x + 2, y + 3), ln, font=f, fill=(0, 0, 0, 190), stroke_width=6, stroke_fill=(0, 0, 0, 190))
        d.text((x, y), ln, font=f, fill=(255, 246, 228, 255), stroke_width=3, stroke_fill=(28, 18, 12, 235))
    sh = sh.filter(ImageFilter.GaussianBlur(5))
    return np.asarray(Image.alpha_composite(sh, img), np.float32) / 255.0

# Becky's sheet (rebuilt from clip 15 by make_sheet.py): target position on screen and writing area
TX0, TY0, TH = 602, 22, 830
@functools.lru_cache(None)
def sheet():
    import cv2
    a = cv2.imread(f"{ROOT}/assets/images/letter_sheet.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255.0
    return np.dstack([a[..., 2::-1][..., :3], a[..., 3:]])
SW = None
def sheet_quad_target():
    h, w = sheet().shape[:2]; tw = TH * w / h
    return np.float32([(TX0, TY0), (TX0 + tw, TY0), (TX0 + tw, TY0 + TH), (TX0, TY0 + TH)])
# paper corners in the last frame of clip 15, mapped through the watermark crop (38,42) and x2.0211 upscale
_k = 1920 / 950
CLIP_QUAD = np.float32([((x - 38) * _k, (y - 42) * _k) for x, y in [(281.4, 27), (725.3, 27), (703.3, 537), (304.8, 537)]])
def _area():
    q = sheet_quad_target(); h, w = sheet().shape[:2]; s_ = TH / h
    return q[0][0] + 100 * s_, q[0][0] + 774 * s_, TY0 + 232 * s_, TY0 + 815 * s_
PX0, PX1, PY0, PY1 = _area()
@functools.lru_cache(None)
def letter_bg():
    import cv2
    d = clipdur("15.mp4")
    b = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-sseof", "-0.08", "-i", f"{ROOT}/assets/clips/15.mp4", "-vf", CROP,
                                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    sharp = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
    blur = cv2.GaussianBlur(sharp, (0, 0), 30) * 0.42
    return sharp, blur
INK = (24, 72, 52)
@functools.lru_cache(None)
def page_rgba(key):
    ids = key.split("|")
    for size in range(56, 40, -2):
        f = font("CormorantGaramond.ttf", size, "SemiBold"); fh = font("CormorantGaramond-Italic.ttf", size + 4, "SemiBold Italic")
        blocks = []
        for i in ids:
            ff = fh if i in ("L01", "L08", "L09", "L10") else f
            blocks.append((ff, wrap_balanced(LTX[i][0], ff, PX1 - PX0), i))
        lh = int(size * 1.2); gap = int(size * 0.45)
        hgt = sum(len(b[1]) * lh for b in blocks) + gap * (len(blocks) - 1)
        if hgt <= PY1 - PY0: break
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    y = PY0 + max(0, (PY1 - PY0 - hgt) / 2) - 10
    for ff, lines, i in blocks:
        for ln in lines:
            if i == "L01": x = PX0
            elif i in ("L09", "L10"): x = PX1 - ff.getlength(ln)
            else: x = PX0 + (PX1 - PX0 - ff.getlength(ln)) / 2
            d.text((x, y), ln, font=ff, fill=INK + (240,)); y += lh
        y += gap
    a = np.asarray(img, np.float32) / 255.0
    return a

@functools.lru_cache(None)
def parchment():
    im = Image.open(f"{ROOT}/assets/images/parchment.jpg").convert("RGB").resize((W, H), Image.LANCZOS)
    return np.asarray(im, np.float32) / 255.0

FINAL_VF = "crop=626:352:400:42,scale=1920:1080:flags=lanczos,gblur=sigma=1.2"
FINAL_RATE = 1.6 / 9.0          # source 8.3 s -> 9.9 s over the 9 s card (interpolated frames)
@functools.lru_cache(None)
def final_shade():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    v = 1 - 0.45 * np.exp(-(((x - 960) / 900) ** 2 + ((y - 640) / 260) ** 2))   # darker band behind the text
    v *= 1 - 0.35 * (((x - 960) / 1100) ** 2 + ((y - 540) / 700) ** 2)          # vignette
    return np.clip(v, 0, 1)[..., None] * 0.92

@functools.lru_cache(None)
def final_card():
    fbg = f"{ROOT}/assets/images/final_bg.jpg"
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    f1 = font("GreatVibes.ttf", 150); f2 = font("CormorantGaramond-Italic.ttf", 60); f3 = font("Cinzel.ttf", 40)
    rows = [(FINAL[0], f1, 430), (FINAL[1], f2, 615), (FINAL[2], f3, 735)]
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for txt, ff, y in rows:
        x = (W - ff.getlength(txt)) / 2
        ds.text((x, y), txt, font=ff, fill=(0, 0, 0, 220), stroke_width=8, stroke_fill=(0, 0, 0, 220))
        d.text((x, y), txt, font=ff, fill=(246, 214, 140, 255))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    return np.asarray(Image.alpha_composite(sh, img), np.float32) / 255.0

def over(F, rgba, a=1.0, y=0):
    h = rgba.shape[0]; al = rgba[..., 3:4] * a
    F[y:y + h] = F[y:y + h] * (1 - al) + rgba[..., :3] * al

def smooth(x): x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
def window(t, a, b, fi=0.35, fo=0.35): return smooth((t - a) / fi) * smooth((b - t) / fo)

# ------------------------------------------------------------------ video
class ClipReader:
    """Sequential decoder (watermark crop + upscale in ffmpeg)."""
    def __init__(self, f, t0=0.0, fps=FPS, path=None, vf=CROP):
        self.f = f; self.idx = int(round(t0 * fps)); self.last = None
        self.p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-ss", f"{t0:.3f}", "-i", path or f"{ROOT}/assets/clips/{f}", "-vf", vf,
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    def get(self, i):
        while self.idx <= i:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.last = np.frombuffer(b, np.uint8).reshape(H, W, 3); self.idx += 1
        return self.last

def render(a, b, out, ev):
    readers = {}
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-ss", f"{a:.3f}", "-t", f"{b - a:.3f}", "-i", f"{ROOT}/render/mix.wav", "-map", "0:v", "-map", "1:a",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "16", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    subs = []
    for s0, s1, es, letter in ev["subs"]:
        ch = split_sub(es, font("Inter-SemiBold.otf", 54), 1560); tot = sum(len(c) for c in ch); c0 = s0
        for c in ch:
            c1 = c0 + (s1 - s0) * len(c) / tot; subs.append([c0, c1 + (0.25 if c is ch[-1] else 0), c]); c0 = c1
    subs.sort()
    for a_, b_ in zip(subs, subs[1:]): a_[1] = min(a_[1], b_[0] - 0.32)   # never two subtitles at once
    for n in range(int(round(a * FPS)), int(round(b * FPS))):
        t = n / FPS; F = np.zeros((H, W, 3), np.float32); wsum = 0.0
        for (s, d, f, sid) in ev["clips"]:
            if s - 0.001 <= t < s + d:
                w = smooth((t - s) / XF) if s > 0 else 1.0
                if sid == "16-18":
                    if f not in readers: readers[f] = ClipReader(f, remap(max(0.0, t - s)), 100, SLOW)
                    fr = readers[f].get(int(remap(t - s) * 100))
                else:
                    if f not in readers: readers[f] = ClipReader(f, max(0.0, t - s))
                    fr = readers[f].get(int((t - s) * FPS))
                if fr is not None:
                    fr = fr.astype(np.float32) / 255.0
                    F = F * (1 - w) + fr * w if wsum else fr; wsum = 1
        p0, p1 = ev["parchment"]
        if p0 <= t < p1:
            import cv2
            sharp, blur = letter_bg(); u = smooth((t - p0 - 0.2) / 1.1)
            v = smooth((t - p0 - 0.15) / 0.55); P = sharp * (1 - v) + blur * v
            q = CLIP_QUAD * (1 - u) + sheet_quad_target() * u
            sh = sheet(); h_, w_ = sh.shape[:2]
            M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w_, 0), (w_, h_), (0, h_)]), q)
            ws = cv2.warpPerspective(sh, M, (W, H), flags=cv2.INTER_LINEAR)
            al = ws[..., 3:4] * min(1.0, (t - p0) / 0.16)
            P = P * (1 - al) + ws[..., :3] * al
            for (g0, g1, ids) in ev["pages"]:
                a_ = window(t, g0, g1, 0.5, 0.45)
                if a_ > 0: over(P, page_rgba("|".join(ids)), a_)
            w = smooth((p1 - 0.6 - t) / 0.7) if wsum else 1.0
            F = F * (1 - w) + P * w
        f0, f1 = ev["final"]
        if t >= f0:
            w = smooth((t - f0) / 1.0)
            if "final" not in readers:
                readers["final"] = ClipReader("final", 8.3 + (t - f0) * FINAL_RATE, 100, SLOW, FINAL_VF)
            B = readers["final"].get(int((8.3 + (t - f0) * FINAL_RATE) * 100)).astype(np.float32) / 255.0
            B = B * final_shade()
            F = F * (1 - w) + B * w; over(F, final_card(), window(t, f0 + 1.9, f1 + 5, 1.2, 1))
            F *= 1 - smooth((t - (f1 - 1.6)) / 1.6)
        for c0, c1, txt in subs:
            if c0 - 0.15 <= t < c1 + 0.15:
                al = window(t, c0 - 0.15, c1 + 0.15, 0.15, 0.15); r = sub_rgba(txt); over(F, r, al, H - 70 - r.shape[0] + 14)
        enc.stdin.write((np.clip(F, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes())
    enc.stdin.close(); enc.wait()

if __name__ == "__main__":
    ev = timeline(); cmd = sys.argv[1] if len(sys.argv) > 1 else "sample"
    json.dump({k: v for k, v in ev.items()}, open(f"{ROOT}/render/timeline.json", "w"), indent=1, default=str)
    if cmd == "audio":
        import mix; mix.build(ev)
    elif cmd == "sample":
        s14 = [c for c in ev["clips"] if c[3] == "14"][0][0]
        render(s14 + 0.45, s14 + 21.45, f"{ROOT}/render/sample_20s.mp4", ev)
    elif cmd == "ending":
        c = [c for c in ev["clips"] if c[3] == "16-18"][0][0]
        render(c - 2.0, ev["total"], f"{ROOT}/render/sample_ending.mp4", ev)
    elif cmd == "video":
        render(float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], ev)
    elif cmd == "full":
        render(0, ev["total"], f"{ROOT}/render/When_Love_Grows_Wings.mp4", ev)
    print("total", round(ev["total"], 2))
