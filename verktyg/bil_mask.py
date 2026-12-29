# Marks what is glass in the finished car pictures: src/img/hd_<name>.webp gets an alpha of 150 there (255 elsewhere). The picture itself is not packed again, only a small mask is put in beside it, so it can be run any number of times.
# python3 verktyg/bil_mask.py [names, otherwise all] [-v: writes ut/mask_<name>.png]. Settings in verktyg/glas.json, only where the guess is wrong: {"lum": darkest .. up to this is glass (120), "low": lowest height as a part of the height of the car (.54), "off": boxes [tile, x0, y0, x1, y1] in metres that are not glass}. Black and dark grey cars have glass of the same colour as the paint, there the outlines are drawn by hand, metres in each tile: {side, front, back, top (two), edge = side window seen from above}
import sys,struct,io,json,glob,os; import numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); ALL=json.load(open(R+'/verktyg/glas.json')); names=[a for a in sys.argv[1:] if a[0]!='-'] or sorted(os.path.basename(f)[3:-5] for f in glob.glob(R+'/src/img/hd_*.webp'))
def chunks(b):
    o=12
    while o<len(b): t=b[o:o+4]; n=struct.unpack('<I',b[o+4:o+8])[0]; yield t,b[o+8:o+8+n]; o+=8+n+(n&1)
pack=lambda t,d:t+struct.pack('<I',len(d))+d+(b'\0' if len(d)&1 else b'')
for k in names:
    p=f'{R}/src/img/hd_{k}.webp'
    if not os.path.exists(f'{R}/src/hd_{k}.bin'): continue
    raw=open(p,'rb').read(); C=ALL.get(k,{})
    im=np.asarray(Image.open(p).convert('RGB')).astype(np.float32); h,w=im.shape[:2]; L,W,H,hv,zf,zb,r,TW,TH,wh=struct.unpack('<10f',open(f'{R}/src/hd_{k}.bin','rb').read(48)[8:]); s=w/TW; m=np.zeros((h,w),np.uint8)
    lum=im@np.array([.3,.55,.15],np.float32); hi,lo=im.max(2),im.min(2); sat=(hi-lo)/np.maximum(hi,40); g=(lum<C.get('lum',120))&(sat<C.get('sat',.32)); a=im[int((hv-H*.56)*s):int((hv-H*.34)*s),int(L*.3*s):int(L*.66*s)].reshape(-1,3); q=(a//16).astype(int); u,c=np.unique(q[:,0]*256+q[:,1]*16+q[:,2],return_counts=True); i=u[np.argmax(c)]; ref=a[(q[:,0]*256+q[:,1]*16+q[:,2])==i].mean(0); n=ref/np.linalg.norm(ref); cos=(im@n)/np.maximum(np.linalg.norm(im,axis=2),1)
    if (ref.max()-ref.min())/ref.max()>.3: g&=(cos<C.get('cos',.985))|(sat<C.get('dull',.65)*(ref.max()-ref.min())/ref.max())
    low=C.get('low',.54); v=lambda y:int((hv-y)*s)
    tiles=[('side',0,0,L,hv),('side2',0,hv,L,hv),('front',L,0,W,hv),('back',L,hv,W,hv),('top',0,hv*2,L,W)]
    for t,x0,y0,tw,th in tiles:
        X0,Y0,X1,Y1=[int(round(e*s)) for e in(x0,y0,x0+tw,y0+th)]; b=g[Y0:Y1,X0:X1].astype(np.uint8)
        if 'side' in C:
            q=lambda P:cv2.fillPoly(b,[np.round(np.array(P)*s).astype(np.int32)],1); b[:]=0; [q(P) for P in (C['top']+[C['edge'],[[x,W-y] for x,y in C['edge']]] if t=='top' else [C[t.rstrip('2')]])]; m[Y0:Y1,X0:X1]=b; continue
        if t!='top': b[v(H*low):]=0
        else: b[:,:int(L*.17*s)]=0
        for o in C.get('off',[]):
            if o[0]==t: b[int(o[2]*s):int(o[4]*s),int(o[1]*s):int(o[3]*s)]=0
        b=cv2.morphologyEx(b,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)); b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); l,c=nd.label(b); area=np.bincount(l.ravel())
        for i in range(1,c+1):
            ys,xs=np.where(l==i); 
            if area[i]<(.035 if t!='top' else .02)*s*s or t=='top' and C.get('top',1)==0: b[l==i]=0
        b=nd.binary_fill_holes(b); m[Y0:Y1,X0:X1]=b
    A=255-(cv2.GaussianBlur(m.astype(np.float32),(0,0),.8)*105).round().astype(np.uint8)
    if '-v' in sys.argv: o=im.copy(); o[A<200]=o[A<200]*.4+np.array([255,0,255])*.6; os.makedirs(R+'/ut',exist_ok=True); Image.fromarray(o.astype(np.uint8)).save(f'{R}/ut/mask_{k}.png')
    f=io.BytesIO(); Image.fromarray(np.dstack([np.full((h,w,3),128,np.uint8),A])).save(f,'WEBP',quality=1,alpha_quality=100,method=6)
    if A.min()==255: print(k,'NO GLASS FOUND'); continue
    al=[d for t,d in chunks(f.getvalue()) if t==b'ALPH'][0]; vp=[d for t,d in chunks(raw) if t==b'VP8 '][0]
    b=pack(b'VP8X',bytes([0x10,0,0,0])+struct.pack('<I',w-1)[:3]+struct.pack('<I',h-1)[:3])+pack(b'ALPH',al)+pack(b'VP8 ',vp); b=b'RIFF'+struct.pack('<I',len(b)+4)+b'WEBP'+b; open(p,'wb').write(b); z=np.asarray(Image.open(p)); assert z.shape[2]==4 and abs(z[...,3].astype(int)-A).max()==0; print(k,'glass %.2f m2'%(m.sum()/s/s),len(raw),'->',len(b),'paint',ref.round())
