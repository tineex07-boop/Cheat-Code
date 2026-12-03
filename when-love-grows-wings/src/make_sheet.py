"""Rebuild Becky's letter sheet (clip 15, last frames) as a clean flat page: average the final frames,
straighten the paper, and restore the side edges hidden by her hands by stretching the visible
straight border segment of the same sheet (brightness matched row by row). Output: assets/images/letter_sheet.png"""
import os, subprocess, numpy as np, cv2
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
frames = []
for n in range(194, 200):
    b = subprocess.check_output(["ffmpeg", "-loglevel", "error", "-i", f"{ROOT}/assets/clips/15.mp4", "-vf", f"select=eq(n\\,{n})",
                                 "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"])
    frames.append(np.frombuffer(b, np.uint8).reshape(576, 1026, 3).astype(np.float32))
fr = np.mean(frames, 0)
PW, PH = 880, 1020
src = np.float32([(281.4, 27), (725.3, 27), (703.3, 537), (304.8, 537)])
M = cv2.getPerspectiveTransform(src, np.float32([(0, 0), (PW, 0), (PW, PH), (0, PH)]))
P = cv2.warpPerspective(fr, M, (PW, PH), flags=cv2.INTER_CUBIC)
Y0, Y1 = 466, 782                       # rows hidden by the hands
S0, S1 = 215, 445                       # clean straight-border rows used as source
center = P[:, 220:660].mean(axis=(1, 2))
out = P.copy()
for x0, x1, fx0, fx1 in [(0, 178, 150, 178), (702, PW, 702, 730)]:
    strip = cv2.resize(P[S0:S1, x0:x1], (x1 - x0, Y1 - Y0), interpolation=cv2.INTER_CUBIC)
    src_rows = np.linspace(S0, S1 - 1, Y1 - Y0).astype(int)
    gain = (center[Y0:Y1] / center[src_rows])[:, None, None]
    strip = strip * gain
    wx = np.ones(x1 - x0, np.float32)            # horizontal feather toward the paper centre
    if x0 == 0: wx[fx0:] = np.linspace(1, 0, x1 - fx0)
    else: wx[:fx1 - x0] = np.linspace(0, 1, fx1 - x0)
    wy = np.ones(Y1 - Y0, np.float32); f = 14; wy[:f] = np.linspace(0, 1, f); wy[-f:] = np.linspace(1, 0, f)
    w = (wy[:, None] * wx[None, :])[..., None]
    out[Y0:Y1, x0:x1] = out[Y0:Y1, x0:x1] * (1 - w) + strip * w
# even out the light (candle shading, fold band, hand shadows) while keeping the gold drawing:
# illumination = blur of the paper only (gold pixels excluded), then divide it out
hsv = cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
paper = ((hsv[..., 1] < 105) & (hsv[..., 2] > 150)).astype(np.float32)
paper = cv2.erode(paper, np.ones((7, 7), np.uint8))
illum = np.stack([cv2.GaussianBlur(out[..., c] * paper, (0, 0), 35) for c in range(3)], -1) / (cv2.GaussianBlur(paper, (0, 0), 35)[..., None] + 1e-4)
target = np.median(illum[paper > 0.5], axis=0) * 1.04
out = out * (target / np.maximum(illum, 1))
out = cv2.bilateralFilter(out.clip(0, 255).astype(np.uint8), 5, 12, 5)
# trim the 1-2 px of background at the very edges and add an alpha with soft edge
out = out[3:PH - 3, 3:PW - 3]
a = np.full(out.shape[:2], 255, np.uint8)
a = cv2.GaussianBlur(cv2.copyMakeBorder(a[2:-2, 2:-2], 2, 2, 2, 2, cv2.BORDER_CONSTANT, value=0), (5, 5), 0)
cv2.imwrite(f"{ROOT}/assets/images/letter_sheet.png", np.dstack([out, a]))
print("sheet", out.shape)
