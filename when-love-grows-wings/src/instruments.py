"""Instruments, SFX and reverb, all synthesized (original, no samples)."""
import math, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
SR = 44100; R = np.random.default_rng(2026)
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def env_adsr(n, a, d, s, r, total):
    e = np.ones(n, np.float32) * s
    na, nd, nr = int(a * SR), int(d * SR), int(r * SR)
    na = max(1, min(na, n)); e[:na] = np.linspace(0, 1, na)
    if nd > 0 and na < n: k = min(nd, n - na); e[na:na + k] = np.linspace(1, s, k)
    rs = int(total * SR)
    if rs < n: e[rs:] *= np.linspace(1, 0, n - rs) ** 1.5 if n - rs > 0 else 1
    return e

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

