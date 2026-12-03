"""Segment characters from the illustrations (rembg isnet-anime) and build
inpainted background plates so layers can move independently (2.5D parallax)."""
import numpy as np, cv2, os
from PIL import Image
from rembg import remove, new_session
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sess=new_session("isnet-anime")
for i in [2,3,4,5,6,8,11,12,13,14,15,17]:
    n=f"img{i:02d}"; im=Image.open(f"{ROOT}/assets/images/{n}.jpg").convert("RGB")
    m=remove(im,session=sess,only_mask=True,post_process_mask=True)
    m=np.array(m); m=(m>127).astype(np.uint8)*255
    # keep largest components only (drop speckles)
    k,lab,st,_=cv2.connectedComponentsWithStats(m)
    keep=np.zeros_like(m)
    for c in range(1,k):
        if st[c,4]>4000: keep[lab==c]=255
    cv2.imwrite(f"{ROOT}/assets/masks/{n}_fg.png",keep)
    dil=cv2.dilate(keep,np.ones((25,25),np.uint8))
    bgr=cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
    small=cv2.resize(bgr,(800,450)); sm=cv2.resize(dil,(800,450))
    plate=cv2.inpaint(small,sm,9,cv2.INPAINT_TELEA)
    plate=cv2.resize(plate,(im.width,im.height),interpolation=cv2.INTER_CUBIC)
    plate=cv2.GaussianBlur(plate,(0,0),3)
    full=np.where(dil[...,None]>0,plate,bgr)
    cv2.imwrite(f"{ROOT}/assets/masks/{n}_plate.jpg",full,[cv2.IMWRITE_JPEG_QUALITY,95])
    print(n,(keep>0).mean())
