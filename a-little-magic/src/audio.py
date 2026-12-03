"""Original score + sound design + narration mix, synthesized entirely in code.
The leitmotif (D major, I-vi-IV-V) is original and returns in the letter and the finale.
Outputs: audio/music/score.wav, audio/sfx/sfx.wav, audio/voice/narration.wav, render/mix.wav"""
import json, math, os, sys
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = json.load(open(f"{ROOT}/render/timeline.json"))
SR = 44100; TOTAL = T['total'] + 0.5; N = int(TOTAL * SR)
SC = {s['name']: s for s in T['scenes']}; CUE = {c['id']: c for c in T['cues']}
def st(n): return SC[n]['start']
R = np.random.default_rng(2026)

def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env_adsr(n, a, d, s, r, total):
    e = np.ones(n, np.float32) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n)); e[:na] = np.linspace(0, 1, na)
    if nd > 0 and na < n: k = min(nd, n - na); e[na:na + k] = np.linspace(1, s, k)
    rs = int(total * SR)
    if rs < n: e[rs:] *= np.linspace(1, 0, n - rs) ** 1.5 if n - rs > 0 else 1
    return e

class Track:
    def __init__(self): self.L = np.zeros(N, np.float32); self.R = np.zeros(N, np.float32)
    def add(self, t, sig, pan=0.0, g=1.0):
        i = int(t * SR)
        if i >= N or i + len(sig) <= 0: return
        if i < 0: sig = sig[-i:]; i = 0
        sig = sig[:N - i] * g
        self.L[i:i + len(sig)] += sig * math.cos((pan + 1) * math.pi / 4) * 1.41
        self.R[i:i + len(sig)] += sig * math.sin((pan + 1) * math.pi / 4) * 1.41

# ------------------------------------------------------------- instruments
def piano(m, dur, vel=0.6):
    f = mtof(m); n = int((dur + 2.5) * SR); t = np.arange(n) / SR; out = np.zeros(n, np.float32)
    for h in range(1, 9):
        fh = f * h * math.sqrt(1 + 0.0004 * h * h)
        if fh > 16000: break
        dec = (0.6 + 0.55 * h) * (f / 440) ** 0.35
        out += (1 / h ** 1.25) * np.sin(2 * np.pi * fh * t + h) * np.exp(-t * dec)
    out *= np.minimum(1, t / 0.004)
    rel = np.ones(n, np.float32); rs = int(dur * SR)
    if rs < n: rel[rs:] = np.exp(-(np.arange(n - rs) / SR) * 4)
    return (out * rel * vel * 0.32).astype(np.float32)

def celesta(m, vel=0.5):
    f = mtof(m); n = int(2.2 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * f * t) * np.exp(-t * 2.2) + 0.35 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t * 6) + 0.12 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 8)
    return (s * np.minimum(1, t / 0.002) * vel * 0.3).astype(np.float32)

def harp(m, vel=0.5):
    f = mtof(m); n = int(2.8 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for h in range(1, 7): s += (1 / h ** 1.8) * np.sin(2 * np.pi * f * h * t) * np.exp(-t * (1.0 + 0.9 * h))
    return (s * np.minimum(1, t / 0.003) * vel * 0.35).astype(np.float32)

def bell(m, vel=0.6, dec=1.0):
    f = mtof(m); n = int(4 * SR); t = np.arange(n) / SR; s = np.zeros(n)
    for r, a, d in [(1, 1, 1.0), (2.0, 0.5, 1.6), (2.76, 0.4, 2.2), (5.4, 0.25, 3.5), (8.93, 0.12, 5)]:
        s += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * d / dec)
    return (s * np.minimum(1, t / 0.001) * vel * 0.25).astype(np.float32)

def pad(m, dur, vel=0.5, att=0.9, rel=1.4, bright=8, detune=0.12, voices=4):
    f = mtof(m); n = int((dur + rel) * SR); t = np.arange(n) / SR; s = np.zeros(n)
    vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.2 * t) * np.minimum(1, t / 1.2)
    for v in range(voices):
        dt = 1 + detune * (v - (voices - 1) / 2) / 100
        ph = R.uniform(0, 6.28)
        for h in range(1, bright + 1):
            fh = f * h * dt
            if fh > 9000: break
            s += (1 / h) * np.sin(2 * np.pi * fh * t * vib + ph * h) * (0.8 ** h)
    e = np.minimum(1, t / att); rs = int(dur * SR)
    e[rs:] *= np.exp(-(np.arange(n - rs) / SR) * (3 / rel))
    return (s * e * vel * 0.06 / voices ** 0.5).astype(np.float32)

def noise(n): return R.standard_normal(n).astype(np.float32)
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], 'band', fs=SR, output='sos'), x).astype(np.float32)
def lp(x, hi, order=2): return sosfilt(butter(order, hi, 'low', fs=SR, output='sos'), x).astype(np.float32)
def hp(x, lo, order=2): return sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), x).astype(np.float32)

def timpani(vel=0.6, m=38):
    n = int(2.0 * SR); t = np.arange(n) / SR; f = mtof(m)
    s = np.sin(2 * np.pi * f * t * (1 + 0.15 * np.exp(-t * 20))) * np.exp(-t * 2.2) + 0.3 * np.sin(2 * np.pi * f * 1.5 * t) * np.exp(-t * 3)
    s += lp(noise(n), 600) * np.exp(-t * 25) * 0.4
    return (s * vel * 0.5).astype(np.float32)

def drum(vel=0.5):
    n = int(0.6 * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 90 * t * (1 + 0.5 * np.exp(-t * 30))) * np.exp(-t * 9) + bp(noise(n), 200, 1200) * np.exp(-t * 30) * 0.3
    return (s * vel * 0.5).astype(np.float32)

def shaker(vel=0.3):
    n = int(0.12 * SR); t = np.arange(n) / SR
    return (hp(noise(n), 6000) * np.exp(-t * 45) * vel * 0.25).astype(np.float32)

def swell(dur, vel=0.5, lo=2000, hi=9000):
    n = int(dur * SR); e = np.linspace(0, 1, n) ** 2.5
    return (bp(noise(n), lo, hi) * e * vel * 0.25).astype(np.float32)

# ------------------------------------------------------------- harmony
BPM = 70; BEAT = 60 / BPM; BAR = 4 * BEAT
CH = {'D': [62, 66, 69], 'Bm': [59, 62, 66], 'G': [55, 59, 62], 'A': [57, 61, 64], 'Em': [52, 55, 59], 'F#': [54, 58, 61], 'F#m': [54, 57, 61]}
CYCLE_A = ['D', 'Bm', 'G', 'A']; CYCLE_B = ['G', 'A', 'F#m', 'Bm']; CYCLE_S = ['Bm', 'G', 'Em', 'F#']
MOTIF = [(69, 1), (74, 1), (76, .5), (78, 1.5), (76, 1), (74, 1), (71, 2), (69, 1), (74, 1), (78, 1), (81, 1), (79, 1.5), (78, .5), (76, 2)]

def section(t):
    """Arrangement map (act -> instrumentation)."""
    if t < st('s06'): return 'awake'
    if t < st('s07'): return 'mystery'
    if t < st('s08'): return 'journey1'
    if t < st('s09'): return 'gather'
    if t < st('s10'): return 'wishes'
    if t < st('s11') + 2: return 'creation'
    if t < st('s12'): return 'promise'
    if t < st('s13') + 3: return 'journey2'
    if t < st('s14'): return 'arrive'
    if t < st('s18'): return 'princess'
    if t < st('s19'): return 'letter'
    if t < st('s20') + 5: return 'warm'
    return 'finale'

piano_t, cel_t, harp_t, str_t, low_t, brass_t, perc_t, bell_t, sfx_t = [Track() for _ in range(9)]
motif_bars = set()
# leitmotif entrances (snapped to bars)
def snap(t): return math.ceil(t / BAR) * BAR
MOTIF_AT = {snap(6.0): ('celesta', 0), snap(st('s05')): ('celesta', 0), snap(st('s07')): ('strings', 0), snap(st('s12')): ('brass', 0),
            snap(st('s14') + 1.0): ('piano', 0), snap(st('s18') + 1.0): ('piano', 0), snap(CUE['L13']['t'] - 4): ('strings', -12),
            snap(st('s20') + 6.0): ('strings', 0)}
for k in MOTIF_AT: motif_bars.update({round(k + i * BAR, 3) for i in range(4)})

def chord_for(bi, tb, sec):
    if sec == 'mystery': return CYCLE_S[bi % 4]
    # bars inside a motif statement always follow D-Bm-G-A
    for k in MOTIF_AT:
        if k - 1e-6 <= tb < k + 4 * BAR - 1e-6: return CYCLE_A[int(round((tb - k) / BAR)) % 4]
    if sec == 'letter': return (CYCLE_A if (bi // 4) % 2 == 0 else CYCLE_B)[bi % 4]
    return CYCLE_A[bi % 4]

nb = int(TOTAL / BAR) + 1
quiet0, quiet1 = CUE['L09']['t'] - 1.0, CUE['L09']['t'] + CUE['L09']['d'] + 3.5
for bi in range(nb):
    tb = bi * BAR; sec = section(tb); c = CH[chord_for(bi, tb, sec)]; root = c[0] - 24
    in_quiet = quiet0 <= tb < quiet1
    if sec in ('awake', 'princess', 'letter', 'warm', 'finale', 'arrive', 'promise'):
        pat = [0, 1, 2, 1, 0 + 12, 1, 2, 1] if sec != 'letter' else [0, 2, 1, 2, 12, 2, 1, 2]
        for k, idx in enumerate(pat):
            nn = (c[idx % 3] + (12 if idx >= 12 else 0)) - 12
            v = 0.35 if sec != 'awake' else 0.3
            if sec == 'finale' and tb > st('s20') + 30: v *= 0.6
            piano_t.add(tb + k * BEAT / 2, piano(nn, BEAT * 0.9, v), pan=-0.2 + 0.05 * (k % 3))
        piano_t.add(tb, piano(root + 12, BAR, 0.3), pan=-0.3)
    if sec == 'awake':
        if bi % 2 == 0:
            for k, nn in enumerate(c + [c[0] + 12]): harp_t.add(tb + 2 * BEAT + k * 0.11, harp(nn + 12, 0.35), pan=0.3)
    if sec in ('awake', 'gather', 'princess', 'letter', 'warm', 'finale', 'wishes', 'creation', 'promise', 'arrive', 'journey1', 'journey2', 'mystery'):
        v = dict(awake=0.35, gather=0.6, princess=0.45, letter=0.6, warm=0.9, finale=0.85, wishes=0.8, creation=1.0, promise=0.6,
                 arrive=0.6, journey1=0.8, journey2=1.0, mystery=0.6)[sec]
        if in_quiet: v = 0.0
        if v > 0:
            for nn in c: str_t.add(tb, pad(nn, BAR + 0.1, v, att=0.7 if sec != 'mystery' else 1.6), pan=R.uniform(-0.5, 0.5))
            low_t.add(tb, pad(root, BAR + 0.1, v * 1.2, bright=6), pan=0)
    if sec == 'mystery':
        if bi % 2 == 0: bell_t.add(tb + BEAT, celesta(c[2] + 12, 0.3), pan=0.4)
    if sec in ('gather', 'wishes'):
        for k in range(8): harp_t.add(tb + k * BEAT / 2, harp(c[k % 3] + 12 * (k // 3 % 2), 0.4), pan=0.25)
    if sec in ('journey1', 'journey2', 'creation'):
        for k in range(8): str_t.add(tb + k * BEAT / 2, pad(c[(k * 2) % 3] + 12, BEAT / 2 * 0.8, 0.5 if sec != 'journey1' else 0.4, att=0.02, rel=0.25, bright=10), pan=0.4 * ((k % 2) * 2 - 1))
        for k in range(4): perc_t.add(tb + k * BEAT, drum(0.55 if k in (0, 2) else 0.3))
        for k in range(8): perc_t.add(tb + k * BEAT / 2, shaker(0.35 if k % 2 else 0.2), pan=0.3)
        if sec == 'journey2': brass_t.add(tb, pad(c[0], BAR, 0.5, att=0.3, bright=14, detune=0.08), pan=-0.2)

# leitmotif statements
for t0, (inst, tr) in MOTIF_AT.items():
    tt = t0
    for m, b in MOTIF:
        d = b * BEAT; m = m + tr
        if inst == 'celesta': cel_t.add(tt, celesta(m + 12, 0.5), pan=0.2)
        elif inst == 'piano':
            v = 0.55 if not (quiet0 <= tt < quiet1) else 0.5
            piano_t.add(tt, piano(m + 12 if tt < st('s18') else m, d, v), pan=0.1)
        elif inst == 'strings': str_t.add(tt, pad(m, d, 1.3, att=0.15, rel=0.6, bright=10, detune=0.15), pan=0.1)
        elif inst == 'brass': brass_t.add(tt, pad(m, d, 1.1, att=0.08, rel=0.4, bright=14, detune=0.06), pan=0.0); cel_t.add(tt, celesta(m + 12, 0.25))
        tt += d

# punctuation: climax when the envelope is complete, finale
tc = st('s10') + 8.6
for k in range(12): perc_t.add(tc - 1.5 + k * 0.12, timpani(0.12 + 0.03 * k, 38))
perc_t.add(tc, timpani(0.9, 38)); bell_t.add(tc - 2.0, swell(2.0, 0.8)); brass_t.add(tc, pad(62, 3.0, 1.0, att=0.05, bright=14))
for nn in CH['D']: bell_t.add(tc, bell(nn + 12, 0.35), pan=R.uniform(-0.5, 0.5))

score_L = sum(tr.L * g for tr, g in [(piano_t, 1.0), (cel_t, 0.9), (harp_t, 0.8), (str_t, 0.9), (low_t, 0.7), (brass_t, 0.6), (perc_t, 0.55), (bell_t, 0.7)])
score_R = sum(tr.R * g for tr, g in [(piano_t, 1.0), (cel_t, 0.9), (harp_t, 0.8), (str_t, 0.9), (low_t, 0.7), (brass_t, 0.6), (perc_t, 0.55), (bell_t, 0.7)])

# global dynamics automation (story arc)
def auto(keys):
    ts = np.array([k[0] for k in keys]); gs = np.array([k[1] for k in keys])
    x = np.arange(N) / SR; return np.interp(x, ts, gs).astype(np.float32)
G = auto([(0, 0), (1.0, 0.0), (1.4, 0.8), (st('s06'), 0.85), (st('s06') + 1, 0.55), (st('s07'), 0.9), (st('s09'), 0.85), (st('s10') + 8.6, 1.15),
          (st('s11'), 0.85), (st('s12'), 1.0), (st('s13') + 5, 0.75), (st('s14'), 0.65), (st('s18'), 0.7), (quiet0, 0.6), (quiet1, 0.7),
          (st('s19'), 0.85), (st('s19') + 6, 0.8), (st('s20'), 0.85), (st('s20') + 13, 1.05), (st('s20') + 30, 0.9), (st('s20') + 34.5, 0.0), (TOTAL, 0)])

# ------------------------------------------------------------- reverb
def reverb(L, Rr, secs=3.2, wet=0.32):
    n = int(secs * SR); t = np.arange(n) / SR
    irL = lp(noise(n), 6000) * np.exp(-t * 6.9 / secs); irR = lp(noise(n), 6000) * np.exp(-t * 6.9 / secs)
    irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
    wl = fftconvolve(L, irL)[:len(L)]; wr = fftconvolve(Rr, irR)[:len(Rr)]
    return (L * (1 - wet) + wl * wet * 1.6).astype(np.float32), (Rr * (1 - wet) + wr * wet * 1.6).astype(np.float32)

# ------------------------------------------------------------- sound design
def flutter(dur, vel=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    am = (0.5 + 0.5 * np.sin(2 * np.pi * 22 * t)) ** 3
    return (bp(noise(n), 300, 2500) * am * np.sin(np.pi * t / dur) * vel * 0.3).astype(np.float32)
def whoosh(dur, vel=0.4, up=True):
    n = int(dur * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / dur) ** 2
    x = noise(n); lo = bp(x, 300, 1500); hi = bp(x, 1500, 6000)
    mix = np.linspace(0, 1, n) if up else np.linspace(1, 0, n)
    return ((lo * (1 - mix) + hi * mix) * e * vel * 0.35).astype(np.float32)
def shimmer(dur, vel=0.3, base=84, dens=14):
    n = int((dur + 2) * SR); out = np.zeros(n, np.float32)
    for k in range(int(dur * dens)):
        tt = R.uniform(0, dur); s = celesta(base + int(R.choice([0, 2, 4, 7, 9, 12, 14])), R.uniform(0.08, 0.2))
        i = int(tt * SR); out[i:i + len(s)] += s[:n - i]
    return out
def ambience(kind, dur, vel=0.2):
    n = int(dur * SR); t = np.arange(n) / SR; x = noise(n)
    if kind == 'wind': s = bp(x, 150, 900) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t))
    elif kind == 'river': s = bp(x, 400, 3500) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.3 * t))
    elif kind == 'ocean': s = lp(x, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.12 * t) ** 2)
    elif kind == 'night':
        s = bp(x, 200, 800) * 0.4
        for f0, r in [(4300, 7.1), (4700, 6.3), (5100, 8.2)]:
            s += 0.25 * np.sin(2 * np.pi * f0 * t) * (np.sin(2 * np.pi * r * t) > 0.6) * (np.sin(2 * np.pi * 0.4 * t + f0) > -0.2)
    elif kind == 'air': s = bp(x, 600, 5000) * 0.8
    elif kind == 'candle':
        s = bp(x, 1000, 6000) * 0.1
        for _ in range(int(dur * 3)):
            i = int(R.uniform(0, dur) * SR); k = min(n - i, 600); s[i:i + k] += noise(k) * np.exp(-np.arange(k) / 80) * 0.6
    fade = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5))
    return (s * fade * vel).astype(np.float32)
def drip(m=88, vel=0.4):
    n = int(0.5 * SR); t = np.arange(n) / SR; f = mtof(m) * (1 + 0.8 * np.exp(-t * 40))
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14) * vel * 0.3).astype(np.float32)
def rustle(dur, vel=0.3):
    n = int(dur * SR); t = np.arange(n) / SR
    e = np.abs(lp(noise(n), 18)) * 3; return (bp(noise(n), 1500, 7000) * np.clip(e, 0, 1) * np.sin(np.pi * t / dur) * vel * 0.4).astype(np.float32)
def scratch(dur, vel=0.15):
    n = int(dur * SR); t = np.arange(n) / SR
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 7 * t + 3 * np.sin(2 * np.pi * 1.3 * t))
    return (bp(noise(n), 2500, 8000) * am * np.minimum(1, np.minimum(t / .3, (dur - t) / .3)) * vel * 0.25).astype(np.float32)
def thunk(vel=0.5):
    n = int(0.5 * SR); t = np.arange(n) / SR
    return ((np.sin(2 * np.pi * 110 * t) * np.exp(-t * 18) + bp(noise(n), 200, 2000) * np.exp(-t * 60) * 0.5) * vel * 0.5).astype(np.float32)
def revbell(m, dur=2.0, vel=0.4):
    b = bell(m, vel)[:int(dur * SR)][::-1].copy(); return b * np.linspace(0, 1, len(b)) ** 2

S = sfx_t
S.add(0.6, bell(81, 0.55, 1.6), 0); S.add(0.62, bell(88, 0.25, 1.6), 0.2)
S.add(1.6, shimmer(5.0, 0.6, 86, 10), 0.1)
S.add(st('s01') + 3, ambience('wind', SC['s01']['dur'] + 8, 0.06)); S.add(st('s01') + 5.5, swell(2.2, 0.4)); S.add(st('s01') + 7.4, bell(74, 0.4, 2), 0)
S.add(st('s02') - 0.6, whoosh(1.6, 0.35)); S.add(st('s02') + 3.2, bell(86, 0.3), 0.3)
for k in range(5): S.add(st('s02') + 3.5 + k * 1.1, drum(0.08) * 0.6, 0.2)
S.add(st('s03') - 0.3, drip(91, 0.5), 0); S.add(st('s03'), ambience('river', SC['s03']['dur'] + 1, 0.06))
S.add(st('s03') + 1.7, drip(84, 0.7), 0.2); S.add(st('s03') + 4.6, shimmer(2.6, 0.5, 79, 8), 0.2)
S.add(st('s04'), ambience('night', SC['s04']['dur'] + 1, 0.06)); S.add(st('s04') + 0.3, shimmer(5, 0.4, 88, 4), -0.2); S.add(st('s04') + 6.6, shimmer(3, 0.6, 81, 10))
S.add(st('s05') - 0.4, revbell(86, 1.2, 0.4)); S.add(st('s05') + 1.2, whoosh(1.4, 0.25, False), 0.4)
S.add(st('s05') + 5.4, shimmer(2.4, 0.6, 88, 12), -0.3); S.add(st('s05') + 7.7, bell(81, 0.4), 0)
S.add(st('s06') + 0.2, revbell(74, 1.8, 0.6)); S.add(st('s06') + 1.8, pad(50, 9, 0.7, att=1.5, bright=4))
for k in range(6): S.add(st('s06') + 1.8 + k * 1.3, bell(62 + 12 * (k % 2), 0.22), 0)
for k in range(4): S.add(st('s06') + 4.9 + k * 1.45, flutter(0.6, 0.25), 0.3 * (k - 1.5))
S.add(st('s07'), ambience('air', SC['s07']['dur'] + 1, 0.05)); S.add(st('s07') + 0.3, whoosh(2.0, 0.35)); S.add(st('s07') + 1, flutter(3, 0.2), -0.3)
S.add(st('s08'), ambience('night', SC['s08']['dur'] + 1, 0.04)); S.add(st('s08') + 1, shimmer(SC['s08']['dur'] - 2, 0.3, 93, 2))
S.add(st('s08') + SC['s08']['dur'] - 4.8, swell(4.0, 0.35, 800, 5000))
for i, cid in enumerate(['s09a', 's09b', 's09c', 's09d']):
    t0 = CUE[cid]['t'] - 0.3; S.add(t0, bell([74, 78, 81, 86][i], 0.5), (i - 1.5) * 0.3); S.add(t0 + 0.05, shimmer(1.6, 0.4, 84 + i * 2, 10))
S.add(st('s10'), whoosh(3.2, 0.45)); S.add(st('s10') + 1.6, swell(1.6, 0.4)); S.add(st('s10') + 3.2, shimmer(5, 0.5, 86, 10))
S.add(st('s10') + 7.45, thunk(0.6)); S.add(st('s10') + 7.5, bell(86, 0.4)); S.add(st('s10') + 8.3, bell(93, 0.35))
S.add(st('s11') + 0.3, flutter(3.5, 0.25), 0.2); S.add(st('s11') + SC['s11']['dur'] - 1.8, whoosh(2.2, 0.55))
S.add(st('s12'), ambience('air', SC['s12']['dur'] + 1, 0.08)); S.add(st('s12'), ambience('ocean', SC['s12']['dur'] + 1, 0.06))
S.add(st('s13'), ambience('river', SC['s13']['dur'] + 1, 0.05)); S.add(st('s13') + 1, shimmer(5, 0.25, 86, 3))
S.add(st('s13') + SC['s13']['dur'] - 2.4, shimmer(2.4, 0.35, 81, 6))
S.add(st('s14'), ambience('candle', SC['s14']['dur'] + SC['s15']['dur'] + SC['s16']['dur'] + SC['s17']['dur'], 0.05))
S.add(st('s14') + 5.6, shimmer(1.3, 0.4, 93, 10), 0.4)
for i in range(4): S.add(st('s15') + 0.8 + i * 0.35, bell(81 + [0, 4, 7, 12][i], 0.28), 0.5 - 0.3 * i); S.add(st('s15') + 0.9 + i * 0.35, flutter(2.5, 0.18), 0.4)
S.add(st('s16') + 4.6, bell(86, 0.45)); S.add(st('s16') + 4.6, shimmer(1.5, 0.4, 88, 10))
S.add(st('s17') + 0.4, rustle(1.4, 0.45), -0.1); S.add(st('s17') + SC['s17']['dur'] - 1.8, swell(2.4, 0.4))
S.add(st('s18') + 0.1, rustle(1.8, 0.35))
for f in T['letter']:
    t0 = st('s18') + f['v0'] - 0.1; d = f['en_end'] - f['v0'] + 0.1
    S.add(t0, scratch(max(0.8, d), 0.18), 0.1); S.add(t0, shimmer(min(3.0, d), 0.12, 91, 2), 0.1)
    if f['fx'] == 'star': S.add(st('s18') + f['v0'] + 1.5, bell(86, 0.4)); S.add(st('s18') + f['v0'] + 2.4, shimmer(1.6, 0.4, 88, 12))
    if f['fx'] == 'signature': S.add(st('s18') + f['v0'] + 0.5, shimmer(2.5, 0.5, 86, 12))
    if f['fx'] in ('love', 'health', 'hope', 'happiness'): S.add(st('s18') + f['t0'] + 0.2, bell({'love': 74, 'health': 78, 'hope': 81, 'happiness': 86}[f['fx']], 0.3))
    if f['fx'] == 'health':
        for k in range(6): S.add(st('s18') + f['v0'] + 1 + k * 2.1, drip(88 + (k % 3) * 2, 0.25), R.uniform(-0.5, 0.5))
S.add(st('s19') + 1.0, shimmer(2, 0.35, 86, 8)); S.add(st('s19') + 5.6, whoosh(2.8, 0.3)); S.add(st('s19') + 8.4, shimmer(3.5, 0.4, 91, 8), 0.4)
S.add(st('s20') + 4.5, whoosh(3.0, 0.3)); S.add(st('s20') + 7.0, shimmer(5.0, 0.4, 86, 8))
S.add(st('s20') + 11.9, bell(86, 0.45)); S.add(st('s20') + 15.0, shimmer(2.5, 0.4, 88, 12))
S.add(st('s20') + 25.6, shimmer(3.0, 0.35, 86, 8))
S.add(st('s20') + 31.0, bell(86, 0.65, 2.0), 0); S.add(st('s20') + 31.02, bell(93, 0.3, 2.0), 0.2)
# final piano resolution
res = Track()
for k, nn in enumerate([50, 57, 62, 66, 69, 74]): res.add(st('s20') + 30.2 + k * 0.09, piano(nn, 4.0, 0.45), pan=-0.2 + 0.08 * k)

# ------------------------------------------------------------- narration
voiceL = np.zeros(N, np.float32)
for c in T['cues']:
    a, sr = sf.read(f"{ROOT}/audio/voice/{c['id']}.wav", dtype='float32')
    if a.ndim > 1: a = a.mean(1)
    if sr != SR:
        x = np.arange(int(len(a) * SR / sr)) * sr / SR; a = np.interp(x, np.arange(len(a)), a).astype(np.float32)
    if c['id'] == 's14':   # breathing pause after the name "Becky"
        e = np.convolve(np.abs(a), np.ones(int(0.03 * SR)) / int(0.03 * SR), 'same')
        lo, hi = int(1.2 * SR), int(2.8 * SR); q = e[lo:hi] < 0.01
        best, run, bi_ = 0, 0, None
        for i, v in enumerate(q):
            run = run + 1 if v else 0
            if run > best: best, bi_ = run, lo + i - run // 2
        if bi_ is not None: a = np.concatenate([a[:bi_], np.zeros(int(0.7 * SR), np.float32), a[bi_:]])
    rms = np.sqrt(np.mean(a[np.abs(a) > 0.01] ** 2)); a = a * (0.11 / max(rms, 1e-4))
    i = int(c['t'] * SR); voiceL[i:i + len(a)] += a[:N - i]
voice_dry = voiceL.copy()
vL, vR = reverb(voiceL, voiceL, 1.2, 0.10)

# ducking: music drops ~7 dB under the narration (smooth attack/release)
env = np.abs(voice_dry); w = int(0.25 * SR)
env = np.convolve(env, np.ones(w) / w, 'same'); env = np.clip(env / 0.03, 0, 1)
k = int(0.5 * SR); env = np.convolve(env, np.ones(k) / k, 'same'); duck = 1 - 0.55 * np.clip(env * 1.5, 0, 1)

mL, mR = reverb(score_L * G, score_R * G, 3.2, 0.33)
rL, rR = reverb(res.L, res.R, 3.5, 0.35)
sL, sR = reverb(sfx_t.L, sfx_t.R, 2.4, 0.3)
mpk = max(np.abs(mL).max(), np.abs(mR).max()); mL, mR = mL / mpk * 0.5, mR / mpk * 0.5
os.makedirs(f"{ROOT}/audio/music", exist_ok=True); os.makedirs(f"{ROOT}/audio/sfx", exist_ok=True)
sf.write(f"{ROOT}/audio/music/score.wav", np.stack([mL, mR], 1), SR)
sf.write(f"{ROOT}/audio/sfx/sfx.wav", np.stack([sL, sR], 1) * 0.7, SR)
sf.write(f"{ROOT}/audio/voice/narration.wav", np.stack([vL, vR], 1), SR)
L = mL * duck * 0.8 + rL * 0.5 + sL * 0.7 * (1 - 0.3 * (1 - duck)) + vL
Rr = mR * duck * 0.8 + rR * 0.5 + sR * 0.7 * (1 - 0.3 * (1 - duck)) + vR
pk = max(np.abs(L).max(), np.abs(Rr).max()); g = 0.89 / pk
L, Rr = np.tanh(L * g * 1.05) / np.tanh(1.05), np.tanh(Rr * g * 1.05) / np.tanh(1.05)
t = np.arange(N) / SR; fo = np.clip((TOTAL - 0.3 - t) / 1.0, 0, 1)
sf.write(f"{ROOT}/render/mix.wav", np.stack([L * fo, Rr * fo], 1).astype(np.float32), SR)
print("mix ok", TOTAL, "peak gain", g)
