"""Original score (synthesized, D major, original leitmotif), synced SFX, narration and ducking -> render/mix.wav
Score arc (brief): opening piano/celesta/harp + soft strings -> orchestral growth for the gathering and journey
-> quiet night -> intimate piano + delicate strings for the letter -> warm hopeful crescendo -> natural resolution."""
import os, math, numpy as np, soundfile as sf
from instruments import *
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def build(ev):
    TOTAL = ev["total"] + 1.0; N = int(TOTAL * SR)
    class Tr:
        def __init__(s): s.L = np.zeros(N, np.float32); s.R = np.zeros(N, np.float32)
        def add(s, t, sig, pan=0.0, g=1.0):
            i = int(t * SR)
            if i >= N or len(sig) == 0: return
            sig = sig[:N - i] * g
            s.L[i:i + len(sig)] += sig * math.cos((pan + 1) * math.pi / 4) * 1.41
            s.R[i:i + len(sig)] += sig * math.sin((pan + 1) * math.pi / 4) * 1.41
    mus, sfx, vo = Tr(), Tr(), Tr()
    C = {c[3]: c for c in ev["clips"]}; st = lambda k: C[k][0]
    VO = {i: t for t, i in ev["vo"]}; e3 = VO["E3"]; peak = e3 + 2.6
    p0, p1 = ev["parchment"]; f0, f1 = ev["final"]

    # ---------------- score
    BPM = 66; B = 60 / BPM; BAR = 4 * B
    CH = {'D': [50, 57, 62, 66, 69], 'Bm': [47, 54, 59, 62, 66], 'G': [43, 50, 55, 59, 62], 'A': [45, 52, 57, 61, 64],
          'Em': [40, 47, 52, 55, 59], 'F#m': [42, 49, 54, 57, 61]}
    PROG = ['D', 'Bm', 'G', 'A', 'D', 'Bm', 'Em', 'A', 'G', 'A', 'F#m', 'Bm', 'G', 'Em', 'A', 'D']
    MOTIF = [(69, 1), (74, 1), (76, .5), (78, 1.5), (76, 1), (74, 1), (71, 2), (69, 1), (74, 1), (78, 1), (81, 1), (79, 1.5), (78, .5), (76, 2)]
    def level(t):   # section intensities: (strings, piano, sparkle, perc)
        if t < st("06"): return (0.45, 0.8, 0.9, 0.0)
        if t < st("13"): return (0.6 + 0.4 * min(1, (t - st("06")) / (st("12") - st("06"))), 0.75, 0.7, 0.5)
        if t < p0: return (0.35, 0.6, 0.35, 0.0)
        if t < p1 - 1: return (0.4, 0.75, 0.25, 0.0)
        if t < f0 + 0.6:   # progressive growth through the closing reflection, peak on the last line
            r = min(1, max(0, (t - (p1 - 1)) / (peak - (p1 - 1)))) ** 1.4
            return (0.45 + 0.85 * r, 0.65 + 0.25 * r, 0.35 + 0.55 * r, 0.7 * r)
        return (0.55, 0.6, 0.45, 0.0)
    nb = int(TOTAL / BAR) + 1
    for b in range(nb):
        t = b * BAR; ch = CH[PROG[b % len(PROG)]]; s_, p_, k_, d_ = level(t)
        if t > f0 + 0.4: break   # breathe: progression stops, resolution chord rings under the card
        for v, m in enumerate(ch[1:]):           # strings / pad
            mus.add(t, pad(m, BAR + 0.3, 0.55 * s_, att=1.2, rel=1.8), pan=-0.4 + 0.25 * v)
        mus.add(t, pad(ch[0] - 12, BAR, 0.35 * s_, att=0.8, rel=1.2, bright=4))
        arp = [ch[0], ch[1], ch[2], ch[3], ch[4], ch[3], ch[2], ch[1]]
        for k, m in enumerate(arp):            # piano arpeggio (8ths)
            mus.add(t + k * B / 2 + R.uniform(0, 0.012), piano(m, B * 0.9, (0.33 if k == 0 else 0.22) * p_), pan=-0.2 + 0.05 * k)
        if k_ > 0.3 and b % 2 == 0:
            for k in range(4): mus.add(t + k * B + B / 2, celesta(ch[2 + k % 3] + 24, 0.18 * k_), pan=0.4 - 0.25 * k)
        if k_ > 0.5: mus.add(t, harp(ch[1] + 12, 0.25 * k_), pan=0.5)
        if d_ > 0:
            mus.add(t, timpani(0.28 * d_, ch[0] - 12 if ch[0] > 45 else ch[0])); mus.add(t + 2 * B, drum(0.12 * d_))
    def motif(t0, inst, g=1.0, oct=0):
        x = t0
        for m, d in MOTIF:
            m += oct
            if inst == "piano": mus.add(x, piano(m, d * B, 0.42 * g), pan=0.1)
            elif inst == "celesta": mus.add(x, celesta(m + 12, 0.3 * g), pan=0.2)
            elif inst == "strings": mus.add(x, pad(m, d * B + 0.2, 0.9 * g, att=0.25, rel=0.9, bright=10), pan=0.0)
            x += d * B
    snap = lambda t: math.ceil(t / BAR) * BAR
    motif(snap(st("02")), "celesta"); motif(snap(st("06")), "strings", 0.8)
    motif(snap(st("11")), "strings", 1.0); motif(snap(p0 + 14), "piano", 0.8); motif(snap(p1 - 1), "strings", 0.8)
    m0 = math.floor(e3 / BAR) * BAR; motif(m0, "strings", 1.35, 12); motif(m0, "piano", 0.9)   # emotional peak on the last line
    mus.add(peak - 3.0, swell(3.0, 0.5, 1500, 7000)); mus.add(peak, timpani(0.5, 38)); mus.add(peak, bell(86, 0.35))
    # let the music breathe, then resolve under the birthday card
    rs = f0 + 1.6
    mus.add(rs, bell(74, 0.4)); mus.add(rs, pad(50, 6.0, 0.8, att=0.8, rel=3)); mus.add(rs, pad(62, 6.0, 0.6, att=0.8, rel=3)); mus.add(rs, pad(69, 6.0, 0.45, att=1.0, rel=3))
    for k, m in enumerate((62, 66, 69, 74, 78)): mus.add(rs + 0.18 * k, piano(m, 5.5, 0.3))
    mus.add(rs + 1.2, shimmer(4, 0.25, 90, 6))

    # ---------------- synced sound design (subtle)
    def amb(k, s, d, g): sfx.add(s, ambience(k, d, g))
    amb("wind", st("01"), 8.5, 0.22); sfx.add(st("01") + 5.5, rustle(2.0, 0.25), 0.4)
    sfx.add(st("02"), shimmer(5, 0.25, 86, 6)); amb("air", st("02"), 8, 0.05)
    amb("river", st("03"), 8.5, 0.12)
    for k in range(5): sfx.add(st("03") + 0.8 + k * 1.3, drip(86 + (k % 3) * 2, 0.25), -0.2)
    amb("river", st("04"), 8.5, 0.22); sfx.add(st("04") + 1, harp(81, 0.2), 0.3)
    sfx.add(st("05") + 0.6, whoosh(2.2, 0.35)); amb("wind", st("05"), 8.5, 0.15); sfx.add(st("05") + 2, shimmer(4, 0.3, 88, 8))
    sfx.add(st("06") + 0.3, whoosh(2.5, 0.45)); sfx.add(st("06") + 1.5, flutter(4.0, 0.35))
    amb("night", st("07"), 8.5, 0.12); sfx.add(st("07") + 1, shimmer(5, 0.2, 84, 5))
    sfx.add(st("08") + 2.5, swell(3, 0.4)); sfx.add(st("08") + 5.4, bell(81, 0.3))
    sfx.add(st("09") + 0.5, shimmer(6, 0.35, 86, 10)); sfx.add(st("09") + 1.4, bell(86, 0.32)); sfx.add(st("09") + 6, whoosh(3, 0.35))
    amb("wind", st("11"), 8.5, 0.25); amb("ocean", st("11"), 8.5, 0.12); sfx.add(st("11") + 4, flutter(3, 0.3))
    sfx.add(st("12") + 0.5, shimmer(6, 0.3, 88, 9)); amb("ocean", st("12"), 8.5, 0.08)
    amb("night", st("13"), 9, 0.16); amb("candle", st("13"), 9, 0.25)
    amb("candle", st("14"), 9, 0.22); sfx.add(st("14") + 1.2, shimmer(3, 0.2, 90, 6)); sfx.add(st("14") + 4.0, rustle(1.4, 0.4), 0.1)
    amb("candle", st("15"), 9, 0.2); sfx.add(st("15") + 0.8, rustle(1.6, 0.55)); sfx.add(st("15") + 4.5, rustle(1.0, 0.35))
    amb("candle", p0, p1 - p0, 0.12)
    for (g0, g1, ids) in ev["pages"]: sfx.add(g0 - 0.2, rustle(0.6, 0.3), 0.2)
    c = st("16-18"); sfx.add(c + 0.4, rustle(1.2, 0.3)); sfx.add(c + 5.5, flutter(5, 0.3)); sfx.add(c + 9.5, whoosh(2.5, 0.3))
    sfx.add(c + 11.0, shimmer(5, 0.3, 88, 10)); sfx.add(c + 13.0, bell(86, 0.3)); amb("night", c, 18, 0.08)

    # ---------------- narration
    env = np.zeros(N, np.float32)
    for t, i in ev["vo"]:
        a, sr = sf.read(f"{ROOT}/audio/voice/{i}.wav", dtype="float32")
        if sr != SR:
            from scipy.signal import resample_poly
            a = resample_poly(a, SR, sr).astype(np.float32)
        a *= 0.1 / (np.sqrt(np.mean(a ** 2)) + 1e-9)
        # gentle leveler: soft words come up, loud ones settle (window 0.3 s, ratio ~2:1, max +6 dB)
        w = int(0.3 * SR); r = np.sqrt(np.convolve(a ** 2, np.ones(w) / w, "same")) + 1e-6
        g = np.clip((0.1 / r) ** 0.5, 0.7, 2.0); g[r < 0.012] = 1.0
        a = a * np.convolve(g, np.ones(w // 3) / (w // 3), "same").astype(np.float32)
        vo.add(t, a, 0.0, 0.707)
        i0 = int(t * SR); env[i0:i0 + len(a)] = 0.85 if i.startswith("E") else 1   # slightly lighter ducking on the closing lines
    # ducking envelope (attack 0.25 s, release 0.6 s)
    k = int(0.02 * SR); e = np.convolve(env, np.ones(k) / k, "same")
    sm = np.zeros_like(e); a_, r_ = 1 - math.exp(-1 / (0.25 * SR)), 1 - math.exp(-1 / (0.6 * SR)); acc = 0.0
    step = 64
    for j in range(0, N, step):
        x = e[j]; acc += (a_ if x > acc else r_) * step * (x - acc); sm[j:j + step] = acc
    duck = 1 - 0.72 * sm   # music sits ~11 dB lower under the voice
    mL, mR = reverb(mus.L, mus.R, 3.0, 0.35); sL, sR = reverb(sfx.L, sfx.R, 1.8, 0.2); vL, vR = reverb(vo.L, vo.R, 1.2, 0.08)
    sduck = 1 - 0.75 * sm   # effects step back while she speaks
    VG = 1.6
    L = mL * duck * 0.5 + sL * 0.5 * sduck + vL * VG
    Rr = mR * duck * 0.5 + sR * 0.5 * sduck + vR * VG
    on = sm > 0.9; bed = np.sqrt(np.mean(((mL * duck * 0.5 + sL * 0.5 * sduck)[on]) ** 2)); vv = np.sqrt(np.mean((vL[on] * VG) ** 2))
    print("voice over bed during narration: %.1f dB" % (20 * np.log10(vv / bed)))
    fade = np.ones(N, np.float32); i1 = int((f1 - 0.2) * SR); fade[i1:] = np.linspace(1, 0, N - i1) ** 2
    L *= fade; Rr *= fade
    pk = max(np.abs(L).max(), np.abs(Rr).max()); L, Rr = np.tanh(L / pk * 1.1) * 0.9, np.tanh(Rr / pk * 1.1) * 0.9
    os.makedirs(f"{ROOT}/audio/music", exist_ok=True); os.makedirs(f"{ROOT}/audio/sfx", exist_ok=True)
    sf.write(f"{ROOT}/audio/music/score.wav", np.stack([mL, mR], 1) / (np.abs(mL).max() + 1e-9) * 0.9, SR)
    sf.write(f"{ROOT}/audio/sfx/sfx.wav", np.stack([sL, sR], 1) / (np.abs(sL).max() + 1e-9) * 0.9, SR)
    sf.write(f"{ROOT}/audio/voice/narration.wav", np.stack([vL, vR], 1), SR)
    tmp = f"{ROOT}/render/mix_raw.wav"; sf.write(tmp, np.stack([L, Rr], 1), SR)
    import subprocess
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", f"{ROOT}/render/mix.wav"], check=True)
    os.remove(tmp); print("mix ok", round(TOTAL, 1))
