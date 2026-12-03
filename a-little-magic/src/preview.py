"""Render selected timestamps to a contact sheet: python3 src/preview.py out.png t1 t2 ..."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
import numpy as np, cv2
from scenes import frame, SC
out=sys.argv[1]; ts=[]
for a in sys.argv[2:]:
    if ':' in a: n,o=a.split(':'); ts.append(SC[n]['start']+float(o))
    else: ts.append(float(a))
ims=[]
for t in ts:
    s=time.time(); f=frame(t); print(f"t={t:.2f} {time.time()-s:.2f}s", flush=True)
    im=cv2.resize(f,(640,360),interpolation=cv2.INTER_AREA); cv2.putText(im,f"{t:.1f}",(8,22),0,0.6,(0,255,0),1); ims.append(im)
cols=3; rows=(len(ims)+cols-1)//cols
S=np.zeros((rows*360,cols*640,3),np.uint8)
for i,im in enumerate(ims): S[(i//cols)*360:(i//cols+1)*360,(i%cols)*640:(i%cols+1)*640]=im
cv2.imwrite(out,cv2.cvtColor(S,cv2.COLOR_RGB2BGR))
if len(sys.argv)==3: cv2.imwrite(out.replace('.png','_full.png'),cv2.cvtColor(frame(ts[0]),cv2.COLOR_RGB2BGR))
