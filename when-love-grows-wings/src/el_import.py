"""Converts the ElevenLabs takes (audio/el/mp3/<id>.mp3) into audio/voice/<id>.wav: 44.1 kHz mono,
leading/trailing silence trimmed, 10 ms fades. Writes audio/voice/durations.json."""
import os, sys, json, subprocess, numpy as np, soundfile as sf
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 44100; out = {}
os.makedirs(f"{ROOT}/audio/voice", exist_ok=True)
for fn in sorted(os.listdir(f"{ROOT}/audio/el/mp3")):
    i = fn[:-4]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/audio/el/mp3/{fn}", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).copy()
    env = np.convolve(np.abs(a), np.ones(441) / 441, "same"); thr = env.max() * 0.02
    idx = np.where(env > thr)[0]; s0 = max(0, idx[0] - int(0.03 * SR)); s1 = min(len(a), idx[-1] + int(0.12 * SR))
    a = a[s0:s1]; f = int(0.01 * SR); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    sf.write(f"{ROOT}/audio/voice/{i}.wav", a, SR); out[i] = round(len(a) / SR, 3)
json.dump(out, open(f"{ROOT}/audio/voice/durations.json", "w"), indent=1)
print(json.dumps(out))
