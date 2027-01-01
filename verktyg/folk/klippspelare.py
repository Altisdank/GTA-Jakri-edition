# cuts the four player figures (Spelare-Bla, -Rod, -Gron, -Gul): front, left, back, face; the right side is the left one mirrored. Usage: klippspelare.py <figurer_4x folder> [colour ...]
import numpy as np, cv2, os, sys
from PIL import Image
from scipy import ndimage as N
R=sys.argv[1]+'/'; H=1640
for c in sys.argv[2:] or ['Bla','Rod','Gron','Gul']:
    D=R+'Spelare-'+c+'/'; o='ut/sp_'+c.lower()+'/'; os.makedirs(o,exist_ok=True); k=None
    for v,f in(('front','01-front'),('left','02-sida-vanster'),('back','03-bak'),('face','04-ansikte')):
        a=np.array(Image.open(D+f+'.png').convert('RGBA')); M=a[...,3]>200; l,n=N.label(M); sz=np.bincount(l.ravel()); sz[0]=0; M=np.isin(l,np.where(sz>sz.max()*.02)[0]); ys,xs=np.where(M); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
        k=k or H/(y1-y0); p=16; e=N.binary_erosion(M,iterations=2); j=N.distance_transform_edt(~e,return_distances=False,return_indices=True); cc=a[...,:3][j[0],j[1]]
        if v=='face': fk=.8; cc=cv2.resize(cc,None,fx=fk,fy=fk,interpolation=cv2.INTER_AREA); m=cv2.resize((M*255).astype(np.uint8),(cc.shape[1],cc.shape[0]),interpolation=cv2.INTER_AREA)
        else:
            A=np.array([[k,0,-(x0-p)*k],[0,k,20+H-y1*k]]); W=int((x1-x0+2*p)*k)+1; cc=cv2.warpAffine(cv2.GaussianBlur(cc,(0,0),.5),A,(W,H+40),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine(cv2.GaussianBlur((M*255).astype(np.float32),(0,0),.7),A,(W,H+40),flags=cv2.INTER_LINEAR)
        im=np.dstack([cc,np.where(m>127,255,0).astype(np.uint8)]); Image.fromarray(im).save(o+v+'.png'); print(c,v,im.shape,round(k,3),'top',y0)
        if v=='left': Image.fromarray(im[:,::-1]).save(o+'right.png')
