"""Builds the master timeline from real narration durations (no voice speed-up)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from script_data import LETTER
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D=json.load(open(f"{ROOT}/audio/voice/durations.json"))
TR=1.0           # overlap used by narrative transitions
S14_PAUSE=0.7    # pause inserted after the name "Becky"
D=dict(D); D["s14"]+=S14_PAUSE

PLAN=[("s01",11.0,["s01"],1.8),("s02",2.6,["s02"],2.2),("s03",2.8,["s03"],2.0),("s04",3.0,["s04"],2.0),
      ("s05",2.6,["s05"],2.2),("s06",2.4,["s06"],1.8),("s07",1.6,["s07"],2.2),("s08",2.0,["s08"],2.8),
      ("s09",1.2,["s09a","s09b","s09c","s09d"],3.0),("s10",2.8,["s10"],3.4),("s11",1.4,["s11"],2.4),
      ("s12",2.0,["s12"],2.8),("s13",1.6,["s13"],2.8),("s14",2.6,["s14"],3.2),("s15",2.4,["s15"],2.0),
      ("s16",2.2,["s16"],2.4),("s17",1.8,["s17"],3.4),("s18",None,None,None),("s19",2.2,["s19"],4.6),("s20",None,None,None)]
GAP09=1.5
def build():
    t=0.0; scenes=[]; cues=[]; letter=[]
    for name,lead,lines,tail in PLAN:
        start=t
        if name=="s18":
            lt=2.2
            for lid,en,es,fx in LETTER:
                vd=D[lid]; nes=len(es.split())
                hold=min(3.6,1.5+0.035*nes)
                if fx=="title": hold=1.8
                if fx=="quiet": hold=4.2
                if fx=="signature": hold=4.8
                if fx=="star": hold+=0.8
                v0=lt+0.4
                f=dict(id=lid,t0=lt,v0=v0,vd=vd,en_end=v0+vd*(0.97 if fx!="quiet" else 1.0),
                       es0=v0+vd*0.30,es1=v0+vd+0.5,t1=v0+vd+hold,fx=fx)
                letter.append(f); cues.append(dict(id=lid,t=start+v0,d=vd))
                lt=f["t1"]+0.7+0.3   # ink fades out, then a breath
            dur=lt+0.6
        elif name=="s20":
            dur=35.0; cues.append(dict(id="s20",t=start+6.6,d=D["s20"]))
        else:
            lt=lead; sub=[]
            for k,l in enumerate(lines):
                cues.append(dict(id=l,t=start+lt,d=D[l])); sub.append((l,lt)); lt+=D[l]+(GAP09 if k<len(lines)-1 else 0)
            dur=lt+tail
        scenes.append(dict(name=name,start=start,dur=dur))
        t=start+dur-TR
    total=scenes[-1]["start"]+scenes[-1]["dur"]
    return dict(scenes=scenes,cues=cues,letter=letter,total=total,TR=TR)
if __name__=="__main__":
    T=build(); json.dump(T,open(f"{ROOT}/render/timeline.json","w"),indent=1)
    for s in T["scenes"]: print(s["name"],round(s["start"],2),round(s["dur"],2))
    print("TOTAL",round(T["total"],2), "=", int(T["total"]//60),"min",round(T["total"]%60,1),"s")
