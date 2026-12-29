# cuts a sheet into front, left, back, right and face; every figure ends up in the same rows as the front view, 40 px margin, y from the hat's top
import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as N
SRC=sys.argv[1]+'/%s.bin'
def cut(n,H=1640):
    a=np.array(Image.open(SRC%n).convert('RGBA')); al=a[...,3].astype(np.float32)
    lo=235 if n=='012' else 200
    m=al>lo; m=N.binary_opening(m,iterations=1); l,k=N.label(m); sz=N.sum(m,l,range(1,k+1)); ids=[i+1 for i in np.argsort(-sz)[:5]]
    bx=sorted([(N.find_objects((l==i).astype(int))[0],i) for i in ids],key=lambda q:q[0][1].start); print(n,[(b[0].start,b[0].stop,b[1].start,b[1].stop) for b,_ in bx])
    out={}
    for (b,i),nm in zip(bx,('front','left','back','right','face')):
        mk=(l==i); mk=N.binary_fill_holes(mk) if 0 else mk; y0,y1,x0,x1=b[0].start,b[0].stop,b[1].start,b[1].stop
        p=8; c=a[max(0,y0-p):y1+p,max(0,x0-p):x1+p].copy(); M=mk[max(0,y0-p):y1+p,max(0,x0-p):x1+p]; c[...,3]=np.where(M,255,0)
        # colours at the very edge are mixed with the backdrop: taken from two pixels in
        e=N.binary_erosion(M,iterations=2); j=N.distance_transform_edt(~e,return_distances=False,return_indices=True); c[...,:3]=c[...,:3][j[0],j[1]]; oy=y0-max(0,y0-p); ox=x0-max(0,x0-p)
        if nm=='face': out[nm]=c; continue
        k=H/(y1-y0); f=np.array([[k,0,0],[0,k,0]],float); f[1,2]=20-oy*k; f[0,2]=0; W=int(c.shape[1]*k)+1; r=cv2.warpAffine(c,f,(W,H+40),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); ma=cv2.warpAffine(cv2.GaussianBlur((c[...,3]).astype(np.float32),(0,0),.8),f,(W,H+40),flags=cv2.INTER_LINEAR); r[...,3]=np.where(ma>127,255,0); out[nm]=r
    return out
if __name__=='__main__':
    for n in sys.argv[2:]:
        o=cut(n)
        import os; os.makedirs(n,exist_ok=True)
        for k,v in o.items(): Image.fromarray(v).save(f'{n}/{k}.png'); print(k,v.shape)
