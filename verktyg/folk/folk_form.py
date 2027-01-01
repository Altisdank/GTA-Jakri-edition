# Town people from one sheet each: cut views (klipp.py) + a settings file -> one skinned body. Usage: folk_form.py <settings.py> <work folder>
# Rows (y) and widths (x) are pixels in the front view, depth (z) pixels in the left view (small = forward); every view is 1640 px tall with the top at 20.
import numpy as np, sys, os, runpy, json
from PIL import Image
from scipy import ndimage as N
from scipy.interpolate import PchipInterpolator
from skimage import measure
import scipy.sparse as sp, scipy.sparse.csgraph as cg, fast_simplification, xatlas, cv2
S=runpy.run_path(sys.argv[1])['S']; WD=sys.argv[2]; os.chdir(WD); V=S.get('vox',3); s=S['H']/1640; CX,Z0,FX=S['cx'],S['z0'],S['fx']
I={k:np.array(Image.open(k+'.png').convert('RGBA')) for k in('front','left')}; M={k:I[k][...,3]>128 for k in I}
HANDY=S.get('handto',1000); MS=M['left']   # MS: the side picture for legs and shoes
# side pictures that are not quite from the side (yaw, radians: the figure is turned towards us): legs and shoes come from the near leg alone, moved to where it stands. near: (row, first column of the near leg)
if 'near' in S:
    n_=S['near']; y_,x_=np.mgrid[0:M['left'].shape[0],0:M['left'].shape[1]]; q=M['left']&((x_>=np.interp(y_,*zip(*n_)))|(y_<n_[0][0])); c_,s_=np.cos(S['yaw']),np.sin(S['yaw'])*S['nearx']; MS=cv2.remap(q.astype(np.uint8)*255,(Z0+(x_-Z0)*c_+s_).astype(np.float32),y_.astype(np.float32),cv2.INTER_LINEAR)>127
ip=lambda t,y:float(np.interp(y,[a[0] for a in t],[a[1] for a in t])); ip2=lambda t,y:float(np.interp(y,[a[0] for a in t],[a[2] for a in t]))
def runs(m,y): r=np.where(np.diff(np.r_[0,m[int(np.clip(y,0,1679))].astype(int),0]))[0]; return [(a,b) for a,b in zip(r[::2],r[1::2]) if b-a>4]
W,D=M['front'].shape[1],M['left'].shape[1]; xs=np.arange(-9,W+9,V); ys=np.arange(5,1676,V); zs=np.arange(-9,D+9,V); XX,ZZ=np.meshgrid(xs,zs,indexing='ij'); XX=XX.astype(np.float32); ZZ=ZZ.astype(np.float32)
F=np.full((len(ys),len(xs),len(zs)),-30.,np.float32); L=np.zeros(F.shape,np.uint8)
TRUNK,HEAD,ARM,HAND,THUMB,LEG,SHOE,HAT,TAIL,PACK,DRAPE,HAIR=range(1,13)
def put(i,G,lab): m=G>F[i]; F[i][m]=G[m]; L[i][m]=lab
def cut(G,hand): h=S.get('wrist'); return G if h is None else np.minimum(G,(1 if hand else -1)*((np.abs(XX-CX)-h[0])*h[2]+(y-h[1])*h[3])+(6 if hand else 0))   # wrist: a point (x from the middle, row) and the direction of the arm there
def ell(x0,x1,z0,z1,n=2.2,m=None):
    a=max(2.,(x1-x0)/2); b=max(2.,(z1-z0)/2); q=(np.abs((XX-(x0+x1)/2)/a)**n+np.abs((ZZ-(z0+z1)/2)/b)**(m or n))**(1/n); return np.clip((1-q)*min(a,b),-30,60)
sy=lambda y:float(np.interp(y,*zip(*S['srow']))) if 'srow' in S else y   # srow: (row in front, row in the side pictures) where the two heads differ
arm0=S['armpit']; hd=S['face']; yl0=S.get('legtop',S['crotch']-60); lb=S.get('legfrom',0)
def legruns(y):
    fr=[r for r in runs(M['front'],max(y,lb)) if -S['handlim']-25<(r[0]+r[1])/2-CX<S['handlim']+25]; a=[r for r in fr if r[1]<=CX+12 and r[1]-r[0]>45]; b=[r for r in fr if r[0]>=CX-12 and r[1]-r[0]>45]
    if a and b: return a[-1],b[0]
    c=[r for r in fr if r[0]<CX<r[1]]; return ((c[0][0],CX),(CX,c[0][1])) if c else None
for i,y in enumerate(ys):
    fr=runs(M['front'],y); sd=runs(M['left'],sy(y)); mid=[r for r in fr if r[0]<=CX<=r[1]]; ss=sd[0] if sd else None
    if S['trunk'][0]<=y<=S['trunk'][1] and ss:
        h=ip(S['trhw'],y) if y<S['trhw'][-1][0] else None
        if mid: x0,x1=mid[0]
        else: lr=legruns(y); x0,x1=(lr[0][0],lr[1][1]) if lr else (CX-60,CX+60)
        if arm0-60<y<arm0+70:
            hx=S['arminner'][-1][1]+3
            if x0<CX-hx-14: x0=CX-hx
            if x1>CX+hx+14: x1=CX+hx
        if h: x0,x1=max(x0,CX-h),min(x1,CX+h)
        if 'hem' in S and y>=S['hem'][0]: x0,x1=CX-S['hem'][1],CX+S['hem'][1]   # a hem that hangs level although the picture sees it a little from above
        z0=ip(S['trz0'],y) if 'trz0' in S and y<S['trz0'][-1][0] else ss[0]; z1=ip(S['trz1'],y) if 'trz1' in S and y<S['trz1'][-1][0] else sd[-1][1]
        put(i,ell(x0,x1,z0,z1,S.get('trn',2.5)),TRUNK)
    az=S['arm']; hz=S['hand']; tz=S['thumb']
    if az[0][0]<=y<az[-1][0]:
        z0,z1=ip(az,y),ip2(az,y)
        if y<arm0: o=(fr[0][0],fr[-1][1]); h=ip(S['arminner'],y); e=[(o[0],CX-h),(CX+h,o[1])]
        else:
            q=[r for r in fr if not r[0]<=CX<=r[1]]; m0=mid[0] if mid else (CX,CX); hx=S['arminner'][-1][1]
            if y<arm0+70:
                if m0[0]<CX-hx-14: q=[(m0[0],CX-hx)]+q
                if m0[1]>CX+hx+14: q=q+[(CX+hx,m0[1])]
            e=[([r for r in q if r[1]<CX] or [None])[0],([r for r in q if r[0]>CX] or [None])[-1]]
        for r in e:
            if r and r[1]-r[0]>6: put(i,cut(ell(*r,z0,z1,2.2),0),ARM)
    if hz[0][0]<=y<=HANDY:
        lim=S['handlim']
        for q in([r for r in fr if r[1]<CX-lim],[r for r in fr if r[0]>CX+lim][::-1]):
            if q: put(i,cut(ell(*q[0],ip(hz,y),ip2(hz,y),2.5),1),HAND)
            if len(q)>1: put(i,ell(*q[1],*tz,2),THUMB)
    if yl0<=y<=S['shoe'][0]+20:
        lr=legruns(y)
        if lr:
            yy=min(max(y,lb),S['shoe'][0]-8); q=runs(MS,yy)[0]
            for r in lr: put(i,ell(*r,q[0],q[1],2.3),LEG)
    # skull and face: a smooth front without nose, then nose, lips and eye sockets pushed in or out
    if hd['hw'][0][0]<=y<=hd['hw'][-1][0]:
        hw=ip(hd['hw'],y); zb=ip(hd['zb'],y); ze=hd['zear']; z1=ip(hd['back'],y); dx=np.abs(XX-FX); fw=np.zeros_like(XX)
        a,b=hd['nose']; 
        if a<=y<=b and ss: amp=max(0,zb-ss[0]); fw+=amp*np.exp(-(np.abs(XX-FX)/ip(hd['nw'],y))**2.2)
        for ex in hd['ex']: k=hd.get('eyek',1); fw-=hd.get('sock',4.5)*np.exp(-((XX-ex)/15/k)**2-((y-hd['ey']-1)/9/k)**2)-2.2*np.exp(-((XX-ex)/8/k)**2-((y-hd['ey']-1)/5/k)**2)
        Z=ZZ+fw; P=hd.get('p',2.35); q=np.where(Z<ze,((dx/hw)**P+(np.abs(Z-ze)/max(ze-zb,5))**P)**(1/P),((dx/hw)**2.2+(np.abs(Z-ze)/max(z1-ze,5))**2.2)**(1/2.2)); put(i,np.clip((1-q)*min(hw,ze-zb),-30,60),HEAD)
    for c,yy,z,(a,b,d) in S.get('ears',[]):
        if abs(y-yy)<b*1.6:
            for g in(-1,1): put(i,(1-np.sqrt(((XX-FX-g*c)/a)**2+((ZZ-z-(yy-y)*-.25)/d)**2+((y-yy)/b)**2))*a,HEAD)
    for q in S.get('parts',[]):   # None = the picture's own outline in that row; rows: y, x0, x1, z0, z1 (x from FX or absolute); 'under': the lower edge as seen from the side
        t=q['t']
        if t[0][0]<=y<=t[-1][0]:
            o=q.get('o',FX); au=(mid[0][0]-o,mid[0][1]-o,ss[0],ss[1]) if mid and ss else (0,0,0,0); v=[float(np.interp(y,[r[0] for r in t],[au[k-1] if r[k] is None else r[k] for r in t])) for k in range(1,5)]; G=ell(o+v[0],o+v[1],v[2],v[3],q.get('n',2.2),q.get('m'))
            if 'under' in q: u=np.interp(ZZ,*zip(*q['under']))-y; G=np.minimum(G,u)-q.get('thin',0)*np.clip(1-u/110,0,1)
            if 'over' in q: G=np.minimum(G,y-np.interp(ZZ,*zip(*q['over'])))   # only below this line (hair under a hat)
            if 'melt' in q: a_=F[i].copy(); m_=np.clip(1-np.abs(a_-G)/q['melt'],0,1)**2*q['melt']/4; put(i,G,q['lab']); F[i]=np.maximum(F[i],np.maximum(a_,G)+m_); continue   # melt: no step where this meets what is under it
            put(i,G,q['lab'])
    # rings: rolls of fur around the neck. (x, z, half width, half depth, row at the front, row at the back, thickness, thinner within this far from the middle of the front, label)
    for c,z,a,b,yf,yb,q,gap,lab in S.get('rings',[]):
        dz=(ZZ-z)/b; e=np.sqrt(((XX-c)/a)**2+dz**2); t=np.clip(dz/np.maximum(e,.2)*.5+.5,0,1); G=q-np.hypot((e-1)*(a+b)/2,y-(yf+(yb-yf)*t)); G=np.where((dz<0)&(np.abs(XX-c)<gap),G-(1-np.abs(XX-c)/max(gap,1))*q*1.5,G); put(i,np.clip(G,-30,60),lab)
    for c,yy,z,(a,b,d),lab in S.get('balls',[]): put(i,np.clip((1-np.sqrt(((XX-c)/a)**2+((ZZ-z)/d)**2+((y-yy)/b)**2))*a,-30,60),lab)
    if 'visor' in S:
        v=S['visor']; dx=np.abs(XX-FX)/v['w']; t=(ZZ-v['z'][0])/(v['z'][1]-v['z'][0]); yc=v['y'][0]+(v['y'][1]-v['y'][0])*np.clip(t,0,1)+v['drop']*dx**2; pl=1-(dx**2.6+np.clip(1-t,0,9)**2.2)**(1/2.2); put(i,np.minimum(np.minimum(v['t']-np.abs(y-yc),pl*v['w']),(v['z'][1]+15-ZZ)),HAT)
# shoes: the side outline, as wide as the front view says, turned outwards like in the pictures
y0=S['shoe'][0]; m=MS[y0-40:].copy(); m=np.pad(m,((0,30),(0,0))); dt=np.where(m,N.distance_transform_edt(m),-N.distance_transform_edt(~m)); sm=runs(MS,1625); sz0,sz1=sm[0][0],sm[-1][1]; sole=legruns(1622)
for i,y in enumerate(ys):
    if y<y0-12: continue
    d=np.interp(ZZ[0],np.arange(D),dt[int(min(y,1679)-y0+40)])[None,:]; r=legruns(min(y,1650)) or sole
    for g,(q,r) in enumerate(zip(sole,r)):
        w=(q[1]-q[0]); f=S['shoe'][1]; toe=((q[0]+f*w/2) if g==0 else (q[1]-f*w/2)); heel=(q[1]-f*w*.47) if g==0 else (q[0]+f*w*.47); t=(ZZ-sz0)/(sz1-sz0); c=toe+(heel-toe)*t; h=f*w/2*min(1,(r[1]-r[0])/w+.06)*np.where(t<.3,np.sqrt(np.clip(1-(np.maximum(.3-t,0)/.31)**2.6,0.001,1)),np.where(t>.8,np.sqrt(np.clip(1-(np.maximum(t-.8,0)/.24)**2.4,.001,1)),1))*np.interp(t,[0,.25,.55,.8,1],[1,1,.86,.86,.86]); b=h-np.abs(XX-c); k=9; a=np.broadcast_to(d,b.shape); G=np.where((a<k)&(b<k),k-np.hypot(np.minimum(a-k,0),np.minimum(b-k,0)),np.minimum(a,b)); put(i,np.clip(G,-30,60),SHOE)
np.savez('lab.npz',L=L,xs=xs,ys=ys,zs=zs)
F=N.gaussian_filter(F,(.95,.95,.95)); F=np.pad(F,2,constant_values=-30); v,f,_,_=measure.marching_cubes(F,0); f=f[:,::-1]
P=np.c_[(v[:,1]-2)*V+xs[0]-CX,1660-((v[:,0]-2)*V+ys[0]),Z0-((v[:,2]-2)*V+zs[0])]   # still in pixels, y up from the soles
g=sp.coo_matrix((np.ones(len(f)),(f[:,0],f[:,1])),shape=(len(P),)*2); c,l=cg.connected_components(g,False); bc=np.bincount(l); print('pieces',np.sort(bc)[::-1][:6],'rows',[(int(1660-P[l==i,1].max()),int(1660-P[l==i,1].min())) for i in np.argsort(-bc)[:4]]); f=f[l[f[:,0]]==bc.argmax()]
def lap(P,f,n,lam,plain=0):
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(P),)*2).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(n):
        for k in((lam,) if plain else (lam,-lam*1.04)): P=P+k*((A@P)/d[:,None]-P)
    return P
def lab(P,n=None,d=5):
    Q=P if n is None else P-n*d; i=[np.clip(np.round((q-o)/V).astype(int),0,len(o_)-1) for q,o,o_ in((1660-Q[:,1],ys[0],ys),(Q[:,0]+CX,xs[0],xs),(Z0-Q[:,2],zs[0],zs))]; return L[i[0],i[1],i[2]]
def nrm(P,f):
    n=np.zeros_like(P); c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); [np.add.at(n,f[:,k],c) for k in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
u=np.unique(f); P0=lap(P,f,5,.5); Q=lap(P,f,40,.6,1); n0=nrm(P0,f)
if ((P0-P0[u].mean(0))*n0)[u].sum()<0: f=f[:,::-1]; n0=-n0
lb_=lab(P0,n0); k=np.isin(lb_,S.get('smooth',(TRUNK,ARM,LEG,TAIL))).astype(float); k=N.gaussian_filter1d(k,1) if 0 else k; e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(P),)*2).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
for _ in range(6): k=np.minimum(k,(A@k)/d)
P=P0*(1-k[:,None]*.75)+Q*k[:,None]*.75
# fewer triangles: the head, the hands and the shoes get more than their share
T=S.get('tri',7000); 
def dec(P,f,share):
    # points are scaled up before the simplification where detail matters
    y=1660-P[:,1]; w=np.interp(y,[0,hd['hw'][-1][0]-5,hd['hw'][-1][0]+50,1700],[1.75,1.75,1,1]); w=np.where((np.abs(P[:,0])>S['handlim'])&(y>S['hand'][0][0]-10)&(y<1000),1.35,w); return w
def warp(P):   # a smooth stretch of the head, undone afterwards by looking up the row
    yb=1660-hd['hw'][-1][0]; k=np.clip((P[:,1]-(yb-40))/60,0,1); return k
hz_=S.get('headtri',.9); k=warp(P); g_=1+hz_*k; C=np.array([FX-CX,1660-hd['hw'][-1][0],Z0-hd['zear']]); Pw=C+(P-C)*g_[:,None]
u,i=np.unique(f,return_inverse=True); Pw=Pw[u]; f=i.reshape(-1,3); base=P[u]
Pd,f2=Pw.astype(np.float32),f.astype(np.int32)
for G_ in(60000,20000,T):
    for a_ in(3,5,7):
        if len(f2)>G_*1.02: Pd,f2=fast_simplification.simplify(Pd,f2,1-G_/len(f2),agg=a_)
from scipy.spatial import cKDTree
tr=cKDTree(Pw); dd,j=tr.query(Pd,k=6); ww=1/np.maximum(dd,.3)**2; ww/=ww.sum(1,keepdims=True); off=((base[j]-Pw[j])*ww[...,None]).sum(1); 
kk=(warp(base)[j]*ww).sum(1); P=np.where((kk<1e-6)[:,None],Pd,C+(Pd-C)/(1+hz_*kk)[:,None]).astype(float); f=f2; print('low',len(P),len(f))
if 'crown' in S:   # a thin ring with points, made as it is and not from the slices
    from krona import crown
    K_,kf=crown(S['crown'],CX,Z0); f=np.vstack([f,kf+len(P)]); nk=len(K_); P=np.vstack([P,K_])
else: nk=0
n=nrm(P,f); ns=nrm(lap(P,f,8,.5,1),f); yy=1660-P[:,1]; chin_=hd['hw'][-1][0]; h=np.clip((hd['hw'][-1][0]+10-yy)/20,0,1)*.7; h=np.where(lab(P,n)==HEAD,h,h*.4)[:,None]; n=n*(1-h)+ns*h; n/=np.linalg.norm(n,axis=1,keepdims=True); LK=lab(P,n); LK[len(P)-nk:]=HAT
# picture space: see uvkarta.py
from uvkarta import karta
ysh=S['shy']; ywr=S['hand'][0][0]; q=runs(M['front'],ywr)[-1]
vm,f,uv=karta(P,f,n,LK,dict(chin=chin_,neck=S.get('uvneck',S['trunk'][0]),eye=hd['ey'],hs=S.get('uvhead',.75)+1,fs=S.get('uvface',.5)+1,fx=FX-CX,zc=Z0-hd['zear']-10,sh=(ip(S['arminner'],ysh)+30,ysh),wr=((q[0]+q[1])/2-CX,ywr),cost=S.get('uvcost',10.),rest=S.get('uvrest',.95))); P,n=P[vm],n[vm]; LK=LK[vm]
np.savez('mesh.npz',P=P,n=n,f=f,uv=uv,lab=LK,vm=vm)
# ---- joints
def rc(y,side):
    q=[r for r in runs(M['front'],y) if (r[0]+r[1])/2>CX] if side else 0; return q
def acen(y):
    q=runs(M['front'],y)[-1]; h=q[0] if y>=arm0 else CX+ip(S['arminner'],y); return (h+q[1])/2
az=S['arm']; zc=lambda t,y:(ip(t,y)+ip2(t,y))/2; ysh=S['shy']; ywr=S['hand'][0][0]; ye=ysh+(ywr-ysh)*.5; ykn=ywr+S.get('knuck',75)
r=[q for q in runs(M['front'],ykn) if q[0]>CX+S['handlim']][-1]; yh=S.get('hipy',S['crotch']-70); lr=legruns(max(S['crotch']+30,lb+5))[1]; zl=lambda y:float(np.mean(runs(MS,max(y,lb+5) if 'near' in S else y)[0])); yk=S.get('kneey',1210); ya=S.get('ankley',1565); lk=legruns(max(yk,lb+5))[1]; la=legruns(y0-20)[1]
W_=lambda x,y,z:[(x-CX)*s,(1660-y)*s,(Z0-z)*s]; shx=CX+ip(S['arminner'],ysh)+S.get('shx',22)
J=[W_((lr[0]+lr[1])/2*.55+(CX+S.get('hipx',95))*.45,yh,zl(yh)),W_((lk[0]+lk[1])/2,yk,zl(max(yk,lb+5))),W_((la[0]+la[1])/2,ya,(zl(y0-20))),W_(shx,ysh,zc(az,ysh)),W_(acen(ye),ye,zc(az,ye)),W_(acen(ywr-8),ywr,zc(S['hand'],ywr+10)),W_((r[0]+r[1])/2,ykn,zc(S['hand'],ykn)),W_(FX,S['neck'],hd['zear']+S.get('neckz',10))]
J=np.array(J); d=J[5]-J[3]; ang=float(np.arctan2(d[0],-d[1])); print('joints',J.round(3).tolist(),'arm out',round(ang,2))
# ---- weights: every point gets a share of the 14 bones, the three largest are kept
st=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); lv=LK; x=P[:,0]; ax=np.abs(x); y=1660-P[:,1]; z=Z0-P[:,2]; w=np.zeros((len(P),14)); lt=x>0; R=np.arange(len(P))
gap=[]; 
for yy in range(arm0,HANDY-40,10):
    fr=runs(M['front'],yy); mid=[r_ for r_ in fr if r_[0]<=CX<=r_[1]] or [(legruns(yy) or [0,(CX,CX+S['handlim']-60)])[1]]; o=[r_ for r_ in fr if r_[0]>mid[0][1]]; gap.append((yy,((mid[0][1]+o[0][0])/2-CX) if o else S['handlim']))
lim=np.interp(y,[a for a,_ in S['arminner'] if a<arm0]+[a for a,_ in gap],[b for a,b in S['arminner'] if a<arm0]+[b for _,b in gap]); wd=np.interp(y,[arm0-230,arm0-60,arm0+5],[34,28,3]); arm=st(-wd,wd*1.15,ax-lim)*(y<HANDY)*(y>arm0-S.get('armup',260)); arm=np.where(np.isin(lv,(LEG,SHOE,PACK,DRAPE,TAIL,HAT,HEAD,HAIR)),0,arm)
if 'collar' in S: arm=arm*st(S['collar'][0],S['collar'][1],ax)
# the arm's share is evened out over the mesh around the armpit, so that a lifted arm draws the cloth along instead of folding out a flap
_,wi=np.unique(np.round(P,2),axis=0,return_inverse=True); wi=wi.ravel(); nw=wi.max()+1; e=wi[np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]])]; Aw=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(nw,)*2).tocsr(); Aw.data[:]=1; dw=np.maximum(np.asarray(Aw.sum(1)).ravel(),1); a0=np.zeros(nw); a0[wi]=arm; zo=np.zeros(nw); zo[wi]=st(arm0-190,arm0-90,y)*(1-st(arm0+20,arm0+110,y)); aw=a0.copy()
for _ in range(S.get('pit',9)): aw=aw+zo*.7*((Aw@aw)/dw-aw)
arm=aw[wi]*(~np.isin(lv,(PACK,DRAPE,HEAD,HAIR,HAT)))
jp=lambda k:np.array([J[k][0]/s,J[k][1]/s]); sh,el,wr,kn=jp(3),jp(4),jp(5),jp(6); Q=np.c_[ax,P[:,1]]
def along(a,b,p): u=(b-a)/np.linalg.norm(b-a); return (Q-p)@u
fo=st(-36,36,along(sh,wr,el)); fi=st(-12,14,along(wr,kn,kn)); fi=np.where(lv==THUMB,fi*.35,fi)*(y>ywr)
head=1-st(S['neck']-22,S['neck']+26,y+(z-hd['zear'])*-.12); head=np.where(np.isin(lv,(TRUNK,PACK,ARM)),head*(y<S['trunk'][0]+15)*.6,head); head=np.where(np.isin(lv,(HAT,TAIL)),1,head); head=np.where(lv==HAIR,1-st(S['neck']+10,S['neck']+75,y)*.55,head); head=np.where(lv==DRAPE,head*st(0,1,(S['neck']+30-y)/60),head)
head=np.where(np.isin(lv,(HEAD,HAIR))&(y<chin_+8),np.maximum(head,st(-(hd['zear']-52),-(hd['zear']-74),-z)),head)   # chin and beard never stay behind
k=y-ax*.3; leg=st(yh-105,yh+25,k); skirt=S.get('skirt'); side=st(-22,22,x)
if skirt: cs=(lv!=LEG)&(lv!=SHOE); leg=np.where(cs,st(yh-90,yh+S.get('skirtl',190),y)*S.get('skirtw',.94),np.where(y>yh-60,1,0)); side=np.where(cs,st(-75,75,x),side)
side=np.where(y>S['crotch']+4 if not skirt else (~cs),lt.astype(float),side); leg=np.where(np.isin(lv,(PACK,DRAPE,TAIL)),0,leg); leg=leg*(1-arm); shin=st(yk-42,yk+42,y); 
if skirt: shin=np.where(cs,0,shin)
foot=st(ya-24,ya+14,y+0*z)
if 'cape' in S: a_,b_,k_=S['cape']; arm=np.where(lv==DRAPE,st(a_,b_,ax)*k_,arm); leg=leg*(1-arm)
if 'tailw' in S: head=np.where(lv==HAIR,1-st(*S['tailw'],y),head)   # plaits: rows between which they let go of the head
w[:,1]=head*(1-arm); 
for g,o in((side,2),(1-side,8)): w[:,o]=leg*g*(1-shin); w[:,o+1]=leg*g*shin*(1-foot); w[:,o+2]=leg*g*shin*foot
o=np.where(lt,2,8); w[R,o+3]=arm*(1-fo); w[R,o+4]=arm*fo*(1-fi); w[R,o+5]=arm*fo*fi
w[:,0]=np.maximum(0,1-w[:,1:].sum(1)); q=np.argsort(-w,1)[:,:3]; ww=np.take_along_axis(w,q,1); ww/=ww.sum(1,keepdims=True); wq=np.round(ww*255).astype(int); wq[:,0]=255-wq[:,1]-wq[:,2]
np.savez('skin.npz',b=q,w=wq,J=J,ang=ang,s=s)
