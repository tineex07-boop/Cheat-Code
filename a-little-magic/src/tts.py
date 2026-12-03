"""Generate English narration per line with Kokoro (local, Apache-2.0). Voice: af_heart."""
import os, json, numpy as np, soundfile as sf, sys
sys.path.insert(0, os.path.dirname(__file__))
from script_data import LINES, LETTER, SPOKEN
from kokoro_onnx import Kokoro
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
k=Kokoro(f"{ROOT}/tts/kokoro-v1.0.onnx", f"{ROOT}/tts/voices-v1.0.bin")
VOICE=0.55*k.get_voice_style("af_bella")+0.30*k.get_voice_style("af_sky")+0.15*k.get_voice_style("af_heart")  # sweet, warm blend
items=[(i,en,0.86) for i,(en,es) in LINES.items()]+[(i,en,0.83) for i,en,es,fx in LETTER]
out={}
for i,en,speed in items:
    text=SPOKEN.get(i,en)
    if text.isupper() is False and text.split(",")[0].isupper():  # LOVE, HEALTH... -> natural case
        w,rest=text.split(",",1); text=w.capitalize()+","+rest
    a,sr=k.create(text,voice=VOICE,speed=speed,lang="en-us",sentence_pause=0.5,clause_pause=0.18)
    a=np.asarray(a,np.float32)
    # trim silence, add 30 ms fades
    nz=np.where(np.abs(a)>0.01)[0]; a=a[max(nz[0]-240,0):nz[-1]+2400]
    f=int(0.03*sr); a[:f]*=np.linspace(0,1,f); a[-f:]*=np.linspace(1,0,f)
    sf.write(f"{ROOT}/audio/voice/{i}.wav",a,sr); out[i]=len(a)/sr; print(i,round(len(a)/sr,2),text[:50])
json.dump(out,open(f"{ROOT}/audio/voice/durations.json","w"),indent=1)
print("total",sum(out.values()))
