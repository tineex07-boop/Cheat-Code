"""English narration with Kokoro TTS (local, free, Apache-2.0). Usage: python3 src/tts.py [ids...]"""
import os, sys, json, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(__file__))
from script import SCENES, LETTER, SPOKEN, OUTRO
from kokoro_onnx import Kokoro
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = os.environ.get("KOKORO_DIR", f"{ROOT}/../a-little-magic/tts")
k = Kokoro(f"{MODEL}/kokoro-v1.0.onnx", f"{MODEL}/voices-v1.0.bin")
# warm, adult, natural female voice
VOICE = 0.65 * k.get_voice_style("af_heart") + 0.35 * k.get_voice_style("af_bella")
items = [(s, en, 0.92) for s, _, en, _ in SCENES if en] + [(i, en, 0.9) for i, en, _ in LETTER] + [(i, en, 0.9) for i, en, _, _ in OUTRO]
want = set(sys.argv[1:])
dfile = f"{ROOT}/audio/voice/durations.json"
out = json.load(open(dfile)) if os.path.exists(dfile) else {}
for i, en, speed in items:
    if want and i not in want: continue
    a, sr = k.create(SPOKEN.get(i, en), voice=VOICE, speed=speed, lang="en-us")
    a = np.asarray(a, np.float32)
    nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(nz[0] - 240, 0):nz[-1] + 2400]
    f = int(0.03 * sr); a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f)
    sf.write(f"{ROOT}/audio/voice/{i}.wav", a, sr); out[i] = round(len(a) / sr, 3); print(i, out[i])
json.dump(out, open(dfile, "w"), indent=1)
