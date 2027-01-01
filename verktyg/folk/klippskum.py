import numpy as np, cv2, os
from PIL import Image
from scipy import ndimage as N
D='D:/Claude/GameDev/TAF-v3/underlag/figurer_4x/Uppdragsgivare-Adidas/'; os.makedirs('ut/skum',exist_ok=True); H=1640; k=None
import sys; FACE=sys.argv[1] if len(sys.argv)>1 else None   # another face close-up (the new face, 1254 px, in figurer_4x/Skum-nytt-ansikte); the old one was 3072 px
for v,f in(('front','01-front'),('left','02-sida-vanster'),('back','03-bak'),('face','04-ansikte')):
    a=np.array(Image.open(FACE if v=='face' and FACE else D+f+'.png').convert('RGBA')); M=a[...,3]>200; l,n=N.label(M); M=l==np.bincount(l[l>0]).argmax(); ys,xs=np.where(M); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    k=k or H/(y1-y0); p=16; e=N.binary_erosion(M,iterations=2); j=N.distance_transform_edt(~e,return_distances=False,return_indices=True); c=a[...,:3][j[0],j[1]]
    if v=='face': fk=.4*3072/a.shape[0]; c=cv2.resize(c[max(0,y0-p):y1,max(0,x0-p):x1+p],None,fx=fk,fy=fk,interpolation=cv2.INTER_AREA); m=cv2.resize((M[max(0,y0-p):y1,max(0,x0-p):x1+p]*255).astype(np.uint8),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_AREA)
    else: W=int((x1-x0+2*p)*k)+1; A=np.array([[k,0,-(x0-p)*k],[0,k,20+H-y1*k]]); c=cv2.warpAffine(cv2.GaussianBlur(c,(0,0),.5),A,(W,H+40),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine((M*255).astype(np.uint8),A,(W,H+40),flags=cv2.INTER_LINEAR)
    im=np.dstack([c,np.where(m>127,255,0).astype(np.uint8)]); Image.fromarray(im).save(f'ut/skum/{v}.png'); print(v,im.shape,k)
    if v=='left': im[...,:]=im; Image.fromarray(im[:,::-1]).save('ut/skum/right.png')
