import numpy as np, cv2, os, sys
from PIL import Image
from scipy import ndimage as N
a=np.array(Image.open('D:/Claude/GameDev/TAF-v3/underlag/hog/ark_3.jpeg').convert('RGB')); print(a.shape)
bg=np.array([a[5:40,5:200].reshape(-1,3).mean(0)])
print('bg',bg)
f=a.astype(np.float32); d=np.abs(f-bg).max(2); sat=f.max(2)-f.min(2)
m=(d>14)|(sat>9)
m=N.binary_opening(m,iterations=2)
l,k=N.label(m); sz=N.sum(m,l,range(1,k+1)); o=N.find_objects(l)
for i in np.argsort(-sz)[:14]: print(int(sz[i]),[(s.start,s.stop) for s in o[i]])
B={'prins':dict(front=(71,663,99,466),left=(74,666,621,854),back=(72,664,1011,1361),right=(74,665,1510,1739),face=(47,688,1938,2429)),'prinsessa':dict(front=(716,1388,97,474),left=(729,1387,615,850),back=(717,1387,986,1366),right=(728,1388,1503,1744),face=(717,1409,1890,2454))}
H=1640
for n,vs in B.items():
    os.makedirs('ut/'+n,exist_ok=True)
    F=vs['front']; k=H/(F[1]-F[0])
    for v,(y0,y1,x0,x1) in vs.items():
        p=8; Y0,Y1,X0,X1=max(0,y0-p),min(1440,y1+p),x0-p,min(2560,x1+p)
        c=a[Y0:Y1,X0:X1].copy(); L=l[Y0:Y1,X0:X1]; i=np.bincount(L[L>0]).argmax(); M=N.binary_fill_holes(L==i)
        if v!='face': M=N.binary_closing(np.pad(M,6),iterations=3)[6:-6,6:-6]; 
        e=N.binary_erosion(M,iterations=2); j=N.distance_transform_edt(~e,return_distances=False,return_indices=True); c=c[j[0],j[1]]
        if v=='face': r=np.dstack([c,np.where(M,255,0).astype(np.uint8)]); r=cv2.resize(r,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); r[...,3]=np.where(r[...,3]>127,255,0); Image.fromarray(r).save(f'ut/{n}/face.png'); print(n,v,r.shape); continue
        # same scale for every view, soles on the same row
        W=int(c.shape[1]*k)+1; f=np.array([[k,0,0],[0,k,20+H-(y1-Y0)*k]],float)
        r=cv2.warpAffine(c,f,(W,H+40),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); ma=cv2.warpAffine(cv2.GaussianBlur((M*255).astype(np.float32),(0,0),.8),f,(W,H+40),flags=cv2.INTER_LINEAR)
        Image.fromarray(np.dstack([r,np.where(ma>127,255,0).astype(np.uint8)])).save(f'ut/{n}/{v}.png'); print(n,v,r.shape,round(k,3))
