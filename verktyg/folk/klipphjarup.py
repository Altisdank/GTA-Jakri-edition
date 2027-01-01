# the man on the train: cuts his pictures, makes the cloth plain beige (the pattern and the shoe marks are not ours to use; the coloured stripes stay), the right side is the left one mirrored.
# The face comes from the front picture at full size: there the mouth is shut, in the close-up it is open. Usage, in the root of the repository: klipphjarup.py <folder with his four pictures>
import numpy as np, cv2, os, sys
from PIL import Image
from scipy import ndimage as N
D=sys.argv[1]+'/'; os.makedirs('ut/hjarup',exist_ok=True); H=1640; k=None
SEAM=dict(front=[(700,1284),(860,1310),(1025,1318),(1190,1310),(1350,1284)],back=[(700,1262),(860,1274),(1025,1278),(1190,1274),(1350,1262)])   # where the hem of the jacket starts
GOLD=dict(front=[((1026,480),(1026,1425),9)],left=[((953,980),(983,1222),8)],back=[])   # zips: from, to, half the width (the pockets come from the side picture)
RIB=[[(60,716),(165,708),(155,738),(148,762),(66,773)],[(168,711),(190,711),(225,718),(250,739),(246,750),(235,787),(200,773),(165,763),(150,765)],[(278,702),(321,699),(331,748),(240,757),(255,741)],[(132,250),(220,190),(292,195),(284,238),(220,250),(145,283)]]   # ribbed bands in the side picture (finished pixels): no pattern there, left as they are
def plain(a,M,v):
    h,w=M.shape; y,x=np.mgrid[0:h,0:w]; c=a.astype(np.float32); r,g,b=[cv2.GaussianBlur(c[...,i],(0,0),1) for i in range(3)]
    stripe=(r>g*1.9)|(g>r*.98); stripe=N.binary_dilation(N.binary_opening(stripe,iterations=3 if v=='left' else 1),iterations=3 if v=='left' else 6)
    skin=N.binary_dilation(N.binary_opening((g<r*.78)&(y>1385)&(y<1720)&((x>880)&(x<1135) if v=='left' else (x<490)|(x>1555)),iterations=7 if v=='left' else 4),iterations=9)
    top=np.interp(x,[700,1025,1350],[445,560,445]) if v=='front' else np.interp(x,[700,1025,1350],[440,468,440]) if v=='back' else np.interp(x,[920,1200],[545,430])   # under the collar
    C=M&(y>top)&(y<2624)&~skin; both=M&stripe&(y<2624)&((y>600)|(y>400)&(np.abs(x-1025)>104)); C&=~stripe
    if v in SEAM: s=np.interp(x,*zip(*SEAM[v])); C&=~((y>s+5)&(y<s+96)&(x>700)&(x<1350))
    for (x0,y0),(x1,y1),q in GOLD[v]: C&=~((y>=y0)&(y<=y1)&(np.abs(x-(x0+(x1-x0)*(y-y0)/(y1-y0)))<q))
    if v=='left': m=np.zeros((h,w),np.uint8); [cv2.fillPoly(m,[np.array([[710+X/k,2947-(1660-Y)/k] for X,Y in q]).astype(np.int32)],1) for q in RIB]; C&=m==0
    Ce=N.binary_erosion(C,iterations=1)
    if v!='left': Ce&=~N.binary_dilation(stripe,iterations=9)&N.binary_erosion(M,iterations=5)
    j=N.distance_transform_edt(~Ce,return_distances=False,return_indices=True); f=cv2.GaussianBlur(c,(0,0),1.2)[j[0],j[1]]
    f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(45,45))); f=cv2.GaussianBlur(f,(0,0),14)
    wide=cv2.GaussianBlur(c[j[0],j[1]],(0,0),26); f*=np.clip((wide.mean(2)/np.maximum(f.mean(2),1))/.9,.55,1)[...,None]**.8   # big folds stay
    be=np.median(f[Ce],0); f=f*.15+.85*be*(f.mean(2)/be.mean())[...,None]   # one colour of cloth, no stains from the stripes
    f*=(1+cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,(h,w)).astype(np.float32),(0,0),1.1)*.05)[...,None]
    if v!='left': C|=both   # the side stripes come from the side picture alone, or they would be printed twice
    t=cv2.GaussianBlur(C.astype(np.float32),(0,0),1)[...,None]; return np.clip(c*(1-t)+f*t,0,255).astype(np.uint8)
def paint(a,*boxes):
    m=np.zeros(a.shape[:2],np.uint8)
    for x0,x1,y0,y1 in boxes: m[y0:y1,x0:x1]=1
    return cv2.inpaint(a,m,5,cv2.INPAINT_TELEA)
def badge(a):   # the mark on the shoe's stripe is painted over with the stripe itself: red in the middle, green beside it
    y,x=np.mgrid[2770:2910,940:1140]; X,Y=(x-940)*6.,(y-2770)*6.; l,r=345+(Y-250)*.582,570+(Y-170)*.6; red=np.clip((np.minimum(X-l,r-X))/9+.5,0,1)[...,None]; n=np.random.default_rng(2).normal(0,3,y.shape)[...,None]
    q=np.array([172,32,38.])*red+np.array([40,84,57.])*(1-red)+n; t=np.clip((42-np.hypot(x-1033,y-2841))/3,0,1)[...,None]; a=a.copy(); a[2770:2910,940:1140]=np.clip(a[2770:2910,940:1140]*(1-t)+q*t,0,255); return a
for v,f in(('front','01-front'),('left','02-sida-vanster'),('back','03-bak')):
    a=np.array(Image.open(D+f+'.png').convert('RGBA')); M=a[...,3]>200; l,n=N.label(M); M=l==np.bincount(l[l>0]).argmax(); ys,xs=np.where(M); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    k=k or H/(y1-y0); p=16; e=N.binary_erosion(M,iterations=3); j=N.distance_transform_edt(~e,return_distances=False,return_indices=True); c=a[...,:3][j[0],j[1]]
    if v=='back': c=paint(c,(645,732,2744,2808),(1318,1402,2744,2808))
    if v=='left': c=badge(paint(c,(1250,1290,2725,2785)))
    c=plain(c,M,v)
    if v=='front': s=slice(y0-p,640),slice(860,1190); Image.fromarray(np.dstack([c[s],np.where(M[s],255,0).astype(np.uint8)])).save('ut/hjarup/face.png')
    W=int((x1-x0+2*p)*k)+1; A=np.array([[k,0,-(x0-p)*k],[0,k,20+H-y1*k]]); c=cv2.warpAffine(cv2.GaussianBlur(c,(0,0),.5),A,(W,H+40),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpAffine((M*255).astype(np.uint8),A,(W,H+40),flags=cv2.INTER_LINEAR)
    im=np.dstack([c,np.where(m>127,255,0).astype(np.uint8)]); Image.fromarray(im).save(f'ut/hjarup/{v}.png'); print(v,im.shape,k,x0)
    if v=='left': Image.fromarray(im[:,::-1]).save('ut/hjarup/right.png')
