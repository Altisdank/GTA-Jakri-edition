# Shape, picture and joints of one figure of the town. usage: folk_form.py <settings.json> <work folder> [out folder = the game's src]
# All measures in the settings are front picture pixels as shown by folk_vyer.py: y down, x from the middle (+ = the person's left), z forward. None/null = take it from the outline.
import numpy as np, cv2, sys, json, struct, os
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
from skimage import measure, morphology
import fast_simplification, xatlas, meshoptimizer, scipy.sparse as sp, scipy.sparse.csgraph as cg
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from folk_vyer import views, OX, OZ, PAD
C=json.load(open(sys.argv[1])); WD=sys.argv[2]; OUT=sys.argv[3] if len(sys.argv)>3 else None; os.makedirs(WD,exist_ok=True); name=C['name']
VW=views(C['no']); H=VW['front'].shape[0]; s=C['height']/(H-2*PAD); Y0=H-PAD; V=C.get('voxel',1.5)
M={k:VW[k][...,3]>128 for k in('front','back','left','right')}; SM=M['left']&M['right']
ip=lambda v,t,k=1:float(np.interp(v,[a[0] for a in t],[a[k] for a in t])); st=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def runs(row,o,g=3):
    r=np.where(np.diff(np.r_[0,row.astype(int),0]))[0]; return [(a-o,b-o) for a,b in zip(r[::2],r[1::2]) if b-a>g]
fr=[runs(M['front'][y],OX) for y in range(H)]; sd=[runs(SM[y],OZ,2) for y in range(H)]
ext=lambda R:(R[0][0],R[-1][1]) if R else None
A=C['arm']; sh,el,wr,kn=[np.array(A[k],float) for k in('sh','el','wr','kn')]; hip,kne,ank=[np.array(C['leg'][k],float) for k in('hip','kne','ank')]; hem=C.get('hem',0); hands=C['hand']
ytip=max(y for y in range(H) if len(fr[y])>=3 and fr[y][0][1]<-wr[0]*.75) if 1 else 0
pit=C.get('pit') or next(y for y in range(int(sh[1]),H) if len(fr[y])>=3)
pitx=[(-fr[pit+2][0][1]-fr[pit+2][1][0])/2,(fr[pit+2][-1][0]+fr[pit+2][-2][1])/2]
# the line between arm and body, for each side and row
lim=np.zeros((2,H)); topx=C.get('topx',pitx[1]*.86)
for y in range(H):
    if y<=pit: v=np.interp(y,[sh[1]-25,pit],[topx,1]); lim[0,y]=topx+(pitx[0]-topx)*np.clip((y-sh[1]+25)/(pit-sh[1]+25),0,1); lim[1,y]=topx+(pitx[1]-topx)*np.clip((y-sh[1]+25)/(pit-sh[1]+25),0,1)
    else:
        q=fr[y]; lim[0,y]=(-q[0][1]-q[1][0])/2 if len(q)>=3 and q[0][1]<-pitx[0]*.8 and y<=ytip else lim[0,y-1]; lim[1,y]=(q[-1][0]+q[-2][1])/2 if len(q)>=3 and q[-1][0]>pitx[1]*.8 and y<=ytip else lim[1,y-1]
xs=np.arange(-250,251,V); ys=np.arange(0,H,V); zs=np.arange(-110,121,V); F=np.full((len(ys),len(xs),len(zs)),-20.,np.float32); XX,ZZ=np.meshgrid(xs,zs,indexing='ij')
def sl(x0,x1,z0,z1,n=2.3,m=None):
    a=max(1.,(x1-x0)/2); b=max(1.,(z1-z0)/2); q=(np.abs((XX-(x0+x1)/2)/a)**n+np.abs((ZZ-(z0+z1)/2)/b)**(m or n))**(1/n); return np.clip((1-q)*min(a,b),-20,30)
def add(i,f): F[i]=np.maximum(F[i],f)
nn=lambda v,d:d if v is None else v
def curve(t,y,k,d):
    if t is None or y<t[0][0] or y>t[-1][0]: return d
    a=[q for q in t if q[0]<=y][-1]; b=[q for q in t if q[0]>=y][0]
    if a[k] is None or b[k] is None: return d
    return a[k] if a is b else a[k]+(b[k]-a[k])*(y-a[0])/(b[0]-a[0])
# ---- arms: the outline blown up, as thick as it is wide
def arm(side):
    m=M['front'][:, ::-1] if side==0 else M['front']; ax=np.arange(m.shape[1])-(m.shape[1]-1-OX if side==0 else OX); Y=np.arange(H)[:,None]; L=lim[side][:,None]
    u=(el-sh)[:2]; u=u/np.linalg.norm(u); w=np.array([u[1],-u[0]]); q=m&(ax>0); r=A.get('r',26); off=(ax-sh[0])*w[0]+(Y-sh[1])*w[1]; al=(ax-sh[0])*u[0]+(Y-sh[1])*u[1]
    keep=np.where(Y>pit,ax>L,(off>-r)&(al>-r*.75)&((al>0)|((ax-sh[0])**2+(Y-sh[1])**2<(r*1.05)**2))); q=q&keep&(Y<ytip+2); q=morphology.remove_small_objects(q,300); q=N.binary_opening(q,iterations=2)|(q&(Y>wr[1]))
    dt=N.distance_transform_edt(q); sk=morphology.medial_axis(q); R=np.zeros_like(dt)
    for y,x in zip(*np.where(sk)):
        d=dt[y,x]; k=int(d)+1; a,b=max(0,y-k),max(0,x-k); g=np.mgrid[a:y+k+1,b:x+k+1]; g=g[:,:R[a:y+k+1,b:x+k+1].shape[0],:R[a:y+k+1,b:x+k+1].shape[1]]; o=(g[0]-y)**2+(g[1]-x)**2<=(d+.7)**2; z=R[a:y+k+1,b:x+k+1]; z[o]=np.maximum(z[o],d)
    R=np.maximum(R,dt); g=N.gaussian_filter(q.astype(float),4); R=np.where(q,N.gaussian_filter(R*q,4)/np.maximum(g,1e-3),0); R=np.maximum(R,dt)
    return q,dt,R,ax
for side in(0,1):
    q,dt,R,ax=arm(side); sgn=-1 if side==0 else 1
    for i,y in enumerate(ys):
        if not q[int(y)].any(): continue
        yy=int(y); X=sgn*xs; xi=np.clip(np.interp(X,ax,np.arange(len(ax))),0,len(ax)-1); d=np.interp(xi,np.arange(len(ax)),dt[yy]); r=np.interp(xi,np.arange(len(ax)),R[yy]); ok=d>.3; zc=np.interp(y,[sh[1],el[1],wr[1]],[sh[2],el[2],wr[2]]); kz=A.get('kz',1.08)
        if y<wr[1]+6 or side<0:
            e=np.where(ok,(r-d)/np.maximum(r,1),1.); f=(1-np.sqrt(e[:,None]**2+((zs[None]-zc)/np.maximum(r*kz,1)[:,None])**2))*np.maximum(r,1)[:,None]; add(i,np.where(ok[:,None],np.clip(f,-20,30),-20.))
        if y>=wr[1]-10:
            g=[(a,b) for a,b in runs(q[yy],0,2)]; g=[(ax[a],ax[min(b,len(ax)-1)]) for a,b in g]
            if not g: continue
            z0,z1=ip(y,hands,1),ip(y,hands,2); o=g[-1]; f=lambda a,b,z0,z1,n:sl(*((a,b) if side else (-b,-a)),z0,z1,n); add(i,f(*o,z0,z1 if len(g)==1 else z1-5,2.5))
            for t in g[:-1]: add(i,f(*t,z1-17,z1+2,2))
# ---- trunk, legs, shoes
tz=C.get('trunk_z'); T0=C['trunk'][0]; crotch=next(y for y in range(int(hip[1]),H) if len([r for r in fr[y] if abs(r[0]+r[1])/2<lim[1,y] and r[1]-r[0]>18])>=2 and y>(hem or 0)); print('pit',pit,'tip',ytip,'crotch',crotch,'overlap',round(VW['ovl'],3))
def mid(y):
    L0,L1=-lim[0,y],lim[1,y]; R=[(max(a,L0),min(b,L1)) for a,b in fr[y] if b>L0 and a<L1]; return [r for r in R if r[1]-r[0]>6]
ztop=[r for r in range(int(hip[1]),H) if sd[r]]
for i,y in enumerate(ys):
    yy=int(y); R=mid(yy); S=ext(sd[yy])
    if y>=T0 and R and S and y<=(hem or crotch+14):
        a,b=ext(R); z0=curve(tz,y,1,S[0]); z1=curve(tz,y,2,S[1]); a=curve(C.get('trunk_x'),y,1,a); b=curve(C.get('trunk_x'),y,2,b); add(i,sl(a,b,z0,z1,C.get('trunk_n',2.4)))
    if y>=(hem-70 if hem else crotch-2) and S:
        yl=max(yy,(hem or crotch)+3); q=[r for r in fr[yl] if r[1]-r[0]>18 and (r[0]>-lim[0,pit]*1.6 and r[1]<lim[1,pit]*1.6 or yl>ytip)]; S2=ext(sd[yl]) if hem else S
        if len(q)>=2:
            for r in(q[0],q[-1]): add(i,sl(*r,curve(C.get('leg_z'),yl,1,S2[0]),curve(C.get('leg_z'),yl,2,S2[1]),2.3 if y<ank[1] else 2.7))
# ---- head: free pieces (hair, hat, neck), then the face
for p in C.get('pieces',[]):
    for i,y in enumerate(ys):
        if not p['y'][0]<=y<=p['y'][1]: continue
        yy=int(y); a,b=nn(ext(fr[yy]),(0,1)); S=nn(ext(SM[yy:yy+1].any() and sd[yy]),(0,1)); a=curve(p.get('x'),y,1,a); b=curve(p.get('x'),y,2,b); add(i,sl(a,b,curve(p.get('z'),y,1,S[0]),curve(p.get('z'),y,2,S[1]),p.get('n',2.3)))
def ell(c,r,k=1.):
    c,r=np.array(c,float),np.array(r,float)
    for i,y in enumerate(ys):
        if abs(y-c[1])<r[1]*1.5: add(i,np.clip((1-np.sqrt(((XX-c[0])/r[0])**2+((ZZ-c[2])/r[2])**2+((y-c[1])/r[1])**2))*r.min()*k,-20,30))
for b in C.get('blobs',[]): ell(b[:3],b[3:6])
fc=C['face']; fx=fc.get('x',0); W=fc['win']; ey=fc['eye'][1]; prof=np.array([nn(ext(sd[y]),(0,0))[1] for y in range(H)],float)
for y in range(H): prof[y]=curve(fc.get('prof'),y,1,prof[y])
yt,yb=W[0][0],W[-1][0]; nr,nt,nb=fc['nose']; base=prof.copy(); Yy=np.arange(H); k=(Yy>=nr)&(Yy<=nb); base[k]=np.interp(Yy[k],[nr,nb],[prof[nr],prof[nb]-1]); chin=fc['chin']; b2=base.copy(); b2[chin-3:]=base[chin-6]; b2[:yt+2]=base[yt+3]; smooth=N.gaussian_filter1d(b2,7,mode='nearest'); drop=np.clip(smooth-base,0,60); smooth=np.where(Yy>chin-6,np.minimum(smooth,base+0),smooth); det=prof-smooth
for i,y in enumerate(ys):
    if not yt<=y<=yb: continue
    yy=int(y); x0,x1=ip(y,W,1),ip(y,W,2); xc,hw=(x0+x1)/2,max((x1-x0)/2,2); D=C['face'].get('deep',1.2)*max(hw,18); t=np.clip(np.abs(XX-xc)/hw,0,1.2); n=fc.get('n',2.3); z=smooth[yy]-D*(1-np.maximum(1-t**n,0)**(1/n)); X=XX-fx
    wd=np.interp(y,[nr,nr+4,nt-6,nt,nb,nb+3,fc['mouth'],chin],[14,5,6.5,8.5,9.5,11,13,13]); z=z+np.maximum(det[yy],-6)*np.exp(-(X/wd)**2)
    for c in(-1,1): z=z-fc.get('socket',2.6)*np.exp(-((X-c*fc['eye'][0])/7.5)**2-((y-ey)/5.)**2)
    zb=np.interp(y,[fc['ear'][1]+10,chin],[fc['ear'][2]+4,prof[chin-4]-26]); g=np.abs(np.gradient(z,V,axis=0)); f=np.minimum((z-ZZ)/np.sqrt(1+np.minimum(g,4)**2),(1-t)*hw); f=np.minimum(f,(ZZ-zb)*.7); add(i,np.clip(f,-20,30))
for c in(-1,1):
    e=fc['ear']
    if e[0]: ell((fx+c*e[0],e[1],e[2]),(e[3] if len(e)>3 else 4,11,7))
for b in C.get('boxes',[]):    # x0,x1,y0,y1,z0,z1, squareness: bags
    x0,x1,y0,y1,z0,z1=b[:6]; n=b[6] if len(b)>6 else 5
    for i,y in enumerate(ys):
        ty=abs((y-(y0+y1)/2)/((y1-y0)/2))
        if ty<1.4: q=(np.abs((XX-(x0+x1)/2)/((x1-x0)/2))**n+np.abs((ZZ-(z0+z1)/2)/((z1-z0)/2))**3+ty**n)**(1/n); add(i,np.clip((1-q)*(z1-z0)/2,-20,30))
F=N.gaussian_filter(F,.8/V*1.5*.75); F=np.pad(F,2,constant_values=-20); v,f,_,_=measure.marching_cubes(F,0); f=f[:,::-1]
P=np.c_[(v[:,1]-2)*V+xs[0],(v[:,0]-2)*V+ys[0],(v[:,2]-2)*V+zs[0]]    # still picture pixels
g=sp.coo_matrix((np.ones(len(f)),(f[:,0],f[:,1])),shape=(len(P),)*2); c,l=cg.connected_components(g,False); b=np.bincount(l).argmax(); f=f[l[f[:,0]]==b]; u,ix=np.unique(f,return_inverse=True); P=P[u]; f=ix.reshape(-1,3); print('mc',len(P),'pieces',c)
E=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); AD=sp.coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(len(P),)*2).tocsr(); AD.data[:]=1; dg=np.asarray(AD.sum(1)).ravel()[:,None]
def lap(P,n,lam): 
    for _ in range(n):
        for k in(lam,-lam*1.04): P=P+k*((AD@P)/dg-P)
    return P
Q=lap(P,26,.55); P1=lap(P,5,.5); inface=(P[:,1]>yt-4)&(P[:,1]<chin+4)&(P[:,2]>fc['ear'][2]+12)&(np.abs(P[:,0])<45); hd=(P[:,1]>wr[1])&(np.abs(P[:,0])>np.interp(P[:,1],Yy,lim[1])); P=np.where((inface|hd)[:,None],P1,Q)
W3=lambda P:np.c_[P[:,0],Y0-P[:,1],P[:,2]]*s    # pixels -> metres
def nrm(P,f):
    n=np.zeros_like(P); c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); [np.add.at(n,f[:,k],c) for k in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
X=W3(P); n=nrm(X,f)
if ((X-X.mean(0))*n).sum()<0: f=f[:,::-1]; n=-n
for _ in range(3): n=n+(AD@n)/dg; n/=np.linalg.norm(n,axis=1,keepdims=True)
# more triangles and more picture for head and hands: the body is blown up there before it is thinned out and laid flat
yc=np.array([0,chin-8,chin+30,H]); kk=np.array([1.9,1.9,1.,1.]); cum=np.concatenate([[0],np.cumsum(np.interp(np.arange(H),yc,kk))])
def warp(P): k=np.interp(P[:,1],yc,kk)[:,None]; q=P.copy(); ycum=np.interp(P[:,1],np.arange(H+1),cum); q[:,0]*=k[:,0]; q[:,2]*=k[:,0]; q[:,1]=ycum; return q
def unwarp(q): y=np.interp(q[:,1],cum,np.arange(H+1)); k=np.interp(y,yc,kk); return np.c_[q[:,0]/k,y,q[:,2]/k]
T=C.get('tris',7000); q,f2=fast_simplification.simplify(warp(P).astype(np.float32),f.astype(np.int32),1-T/len(f),agg=3); tr=cKDTree(warp(P)); P2=unwarp(q.astype(float)); n2=n[tr.query(q)[1]]
q0=C.get('chart',{}); at=xatlas.Atlas(); at.add_mesh(q.astype(np.float32),f2.astype(np.uint32),n2.astype(np.float32)); co=xatlas.ChartOptions(); co.max_iterations=4; co.max_cost=q0.get('cost',5.); co.normal_deviation_weight=1.2; co.normal_seam_weight=1.; po=xatlas.PackOptions(); po.resolution=1024; po.padding=3; po.bruteForce=False; at.generate(co,po); vm,ix,uv=at[0]; print('charts',at.chart_count,'atlas',at.width,at.height,'util',at.utilization)
uv=uv.astype(float)
if uv.max()>1.5: uv=uv/max(at.width,at.height)
P=P2[vm]; n=n2[vm]; f=ix.astype(int); X=W3(P); print('low',len(P),'points',len(f),'triangles')
# ---- picture
TW=2048
def raster(uvp,f,size,vals,test=None):
    W_,H_=size; out=np.zeros((H_,W_,vals.shape[1]),np.float32); hit=np.zeros((H_,W_),bool); zb=np.full((H_,W_),-1e9,np.float32)
    for t in f:
        q=uvp[t]; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,W_),min(y1,H_)
        if x1<=x0 or y1<=y0: continue
        X_,Y_=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); a,b,c=q; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-9: continue
        u=((X_-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y_-a[1]))/d; v_=((b[0]-a[0])*(Y_-a[1])-(X_-a[0])*(b[1]-a[1]))/d; w=1-u-v_; e=-.03; m=(u>=e)&(v_>=e)&(w>=e); B=np.stack([w[m],u[m],v_[m]],1); val=B@vals[t]
        if test is not None: z=B@test[t]; o=z>zb[Y_[m],X_[m]]; yy,xx=Y_[m][o],X_[m][o]; zb[yy,xx]=z[o]; out[yy,xx]=val[o]; hit[yy,xx]=True
        else: out[Y_[m],X_[m]]=val; hit[Y_[m],X_[m]]=True
    return out,hit,zb
o,hit,_=raster(uv*TW-.5,f,(TW,TW),np.c_[P,n].astype(np.float32)); p=o[hit][:,:3]; q=o[hit][:,3:]; q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)
def fill(a,er=2):
    m=N.binary_erosion(a[...,3]>250,iterations=er); i=N.distance_transform_edt(~m,return_distances=False,return_indices=True); return a[...,:3][i[0],i[1]].astype(np.float32)
def smp(im,x,y):
    k=len(x); m=int(np.ceil(k/8192))*8192; X_=np.zeros(m,np.float32); Y_=X_.copy(); X_[:k]=x; Y_[:k]=y; return cv2.remap(im,X_.reshape(-1,8192),Y_.reshape(-1,8192),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(m,3)[:k]
HH=H; vis={}
for k,(cx,sg,dep) in dict(front=(0,1,2),back=(0,1,-2),left=(2,1,0),right=(2,1,-0.5)).items():
    dval=P[:,2] if k=='front' else -P[:,2] if k=='back' else P[:,0] if k=='left' else -P[:,0]; ox=OX if cx==0 else OZ; _,_,zb=raster(np.c_[P[:,cx]+ox,P[:,1]],f,(520 if cx==0 else 400,HH),np.zeros((len(P),1),np.float32),dval.astype(np.float32)); zb=N.minimum_filter(zb,3); own=p[:,2] if k=='front' else -p[:,2] if k=='back' else p[:,0] if k=='left' else -p[:,0]
    xi=np.clip(np.round(p[:,cx]+ox).astype(int),0,zb.shape[1]-1); yi=np.clip(np.round(p[:,1]).astype(int),0,HH-1); vis[k]=np.clip(1-(zb[yi,xi]-own-5)/5,0,1)
adj={k:C.get('map_'+k) for k in('back','side')}; my=lambda k:p[:,1] if not adj[k] else np.interp(p[:,1],[a[0] for a in adj[k]],[a[1] for a in adj[k]])
FR=smp(fill(VW['front']),p[:,0]+OX,p[:,1]); cl=VW['face']; _,fk,fa,fb=VW['fk']; cu,cv=(p[:,0]-fa)/fk,(p[:,1]-fb)/fk; cs=smp(cv2.GaussianBlur(fill(cl,4),(0,0),.8),cu,cv)
inside=np.clip(np.minimum(np.minimum(cu,cl.shape[1]-cu),cl.shape[0]*.93-cv)/40,0,1); fm=fill(cl,3); d0=(vis['front']>.9)&(q[:,2]>.5)&(inside>.9)&(p[:,1]<chin+20); gain=np.clip(np.median(FR[d0],0)/np.maximum(np.median(cs[d0],0),1),.85,1.18); print('face gain',gain.round(3)); FR=FR*(1-inside[:,None])+cs*gain*inside[:,None]
BK=smp(fill(VW['back']),p[:,0]+OX,my('back')); LF=smp(fill(VW['left']),p[:,2]+OZ,my('side')); RT=smp(fill(VW['right']),p[:,2]+OZ,my('side'))
hz=np.maximum(np.hypot(q[:,0],q[:,2]),.25); w=dict(front=np.maximum(q[:,2]/hz,0),back=np.maximum(-q[:,2]/hz,0),left=np.maximum(q[:,0]/hz,0)*.96,right=np.maximum(-q[:,0]/hz,0)*.96)
# the face itself always comes from the front picture
xc=np.interp(p[:,1],[a[0] for a in W],[(a[1]+a[2])/2 for a in W]); hw=np.interp(p[:,1],[a[0] for a in W],[(a[2]-a[1])/2 for a in W]); fz=(p[:,1]>yt-2)&(p[:,1]<chin+2)&(p[:,2]>fc['ear'][2]+8); on=np.where(fz,np.clip((hw*fc.get('front',.86)-np.abs(p[:,0]-xc))/5+.5,0,1),0); w['front']=np.where(fz,w['front']*(1-on)+1.6*on,w['front'])
for z in C.get('only',[]):   # [view, x0,x1,y0,y1,z0,z1]: take this box from one view
    m=(p[:,0]>=z[1])&(p[:,0]<=z[2])&(p[:,1]>=z[3])&(p[:,1]<=z[4])&(p[:,2]>=z[5])&(p[:,2]<=z[6])
    for k in w: w[k]=np.where(m,1.5 if k==z[0] else w[k]*.3,w[k])
img=dict(front=FR,back=BK,left=LF,right=RT)
for z in C.get('not',[]):    # places in a picture that hide something else: [view, a0,a1,y0,y1, near limit]: not used for points deeper than the limit
    k=z[0]; a=p[:,0] if k in('front','back') else p[:,2]; dd=p[:,2] if k=='front' else -p[:,2] if k=='back' else p[:,0] if k=='left' else -p[:,0]; vis[k]=np.where((a>=z[1])&(a<=z[2])&(p[:,1]>=z[3])&(p[:,1]<=z[4])&(dd<z[5]),0,vis[k])
tot=0; CC=0; best=0
for k in w: ww=(w[k]*vis[k]+1e-4)**7; CC=CC+img[k]*ww[:,None]; tot=tot+ww; best=np.maximum(best,w[k]*vis[k])
CC=CC/tot[:,None]; bad=best<C.get('seen',.3)
if bad.any():   # nobody sees it: the colour of the nearest part of the body that is seen
    good=np.where(~bad&(best>.55))[0][::7]; tr=cKDTree(np.c_[p[good]*[1,1,1],q[good]*12]); d,i=tr.query(np.c_[p[bad],q[bad]*12],k=6); ww=1/(d+1.); CC[bad]=(CC[good][i]*ww[...,None]).sum(1)/ww.sum(1)[:,None]*.86
print('unseen',round(float(bad.mean()),3))
if hem: u_=(q[:,1]<-.7)&(np.abs(p[:,1]-hem)<9); CC[u_]*=.35
im=np.zeros((TW,TW,3),np.float32); im[hit]=np.clip(CC,0,255); i=N.distance_transform_edt(~hit,return_distances=False,return_indices=True); im=im[i[0],i[1]]
hy=np.zeros((TW,TW),np.float32); hy[hit]=p[:,1]; hy=hy[i[0],i[1]]
# the game's light adds contrast and colour, so the picture gets less of both
g0=im.mean(2,keepdims=True); im=255*(np.clip(g0+(im-g0)*C.get('sat',.9),0,255)/255)**C.get('gamma',.88); hy=np.clip((chin+6-hy)/8,0,1)[...,None]
r_,g_,b_=im[...,0],im[...,1],im[...,2]; sk=((r_>95)&(r_>b_*1.22)&(r_<b_*3)).astype(np.float32)[...,None]*hy; sk=cv2.GaussianBlur(sk[...,0],(0,0),2)[...,None]; wide=cv2.GaussianBlur(im*sk,(0,0),36)/np.maximum(cv2.GaussianBlur(np.repeat(sk,3,2),(0,0),36),.02); im=im*(1-sk*.28)+wide*sk*.28
im=cv2.resize(np.clip(im,0,255),(1024,1024),interpolation=cv2.INTER_AREA); im=np.clip(im*1.35-cv2.GaussianBlur(im,(0,0),1.1)*.35,0,255).astype(np.uint8); Image.fromarray(im).save(WD+'/atlas.png')
# ---- joints and weights
ax=np.abs(P[:,0]); y=P[:,1]; z=P[:,2]; sid=(P[:,0]>0).astype(int); yi=np.clip(np.round(y).astype(int),0,H-1); L=lim[sid,yi]; off=np.where(P[:,0]>0,2,8); WT=np.zeros((len(P),14))
wd=np.interp(y,[sh[1]-20,pit-22,pit+3],[13,12,2]); ta=st(-wd,wd*1.15,ax-L)*(y>sh[1]-40)*(y<ytip+6); 
if hem: ta=np.where((y>pit)&(ax<=L),0,ta)
u=(wr-el)[:2]+(el-sh)[:2]; u/=np.linalg.norm(u); al=(np.c_[ax,y]-el[:2])@u; fo=st(-19,19,al); fi=st(kn[1]-7,kn[1]+7,y); th=np.zeros(len(P),bool)
for i in np.where((ta>.99)&(y>wr[1]+8))[0]:
    g=fr[yi[i]]; g=[r for r in g if (r[1]<-L[i] if sid[i]==0 else r[0]>L[i])]
    if len(g)>1: r=g[-1] if sid[i]==0 else g[0]; th[i]=r[0]-3<=P[i,0]<=r[1]+3
fi=np.where(th,0,fi); R_=np.arange(len(P)); WT[R_,off+3]+=ta*(1-fo); WT[R_,off+4]+=ta*fo*(1-fi); WT[R_,off+5]+=ta*fo*fi; bd=1-ta
hm=C['neck']; hl=np.interp(z,[a[0] for a in hm['line']],[a[1] for a in hm['line']]); he=1-st(-hm.get('soft',9),hm.get('soft',9),y-hl)
coat=(y<hem+3)&(y>0) if hem else np.zeros(len(P),bool)
k=y-ax*.35; lg=st(hip[1]-72,hip[1]+3,k); lg=np.where((y>hip[1]-20)|(ta<=0),lg,0); lk=st(kne[1]-24,kne[1]+24,y); lf=st(ank[1]-14,ank[1]+3,y)
hwid=np.interp(y,Yy,[max(lim[1,q_],1) if q_<hip[1] else max(1,(ext(mid(q_)) or(0,60))[1]) for q_ in range(H)]); side=st(-1,1,P[:,0]/np.maximum(hwid*.75,20)); gl=st(hip[1]-55,(hem or hip[1])+0,y)*C.get('coat',.9)
for i in range(len(P)):
    b=bd[i]
    if b<=0: continue
    if he[i]>0: WT[i,1]+=b*he[i]; WT[i,0]+=b*(1-he[i]); continue
    if coat[i]: WT[i,0]+=b*(1-gl[i]); WT[i,2]+=b*gl[i]*side[i]; WT[i,8]+=b*gl[i]*(1-side[i]); continue
    o=off[i]; g=lg[i] if not hem else 1; c_=st(-7,7,P[i,0]) if y[i]<crotch+6 and not hem else (P[i,0]>0)*1.; WT[i,0]+=b*(1-g)
    for o_,c2 in((2,c_),(8,1-c_)): WT[i,o_]+=b*g*c2*(1-lk[i]); WT[i,o_+1]+=b*g*c2*lk[i]*(1-lf[i]); WT[i,o_+2]+=b*g*c2*lk[i]*lf[i]
for b in C.get('stiff',[]): m=(P[:,0]>=b[0])&(P[:,0]<=b[1])&(y>=b[2])&(y<=b[3])&(z>=b[4])&(z<=b[5]); WT[m]=0; WT[m,0]=1
o=np.argsort(-WT,1)[:,:3]; w3=np.take_along_axis(WT,o,1); w3/=w3.sum(1,keepdims=True)
# a light set of triangles between the same points
def simp(cnt,err):
    d=np.zeros(len(f)*3,np.uint32); r=np.zeros(1,np.float32); k_=meshoptimizer.simplify(d,f.astype(np.uint32).ravel(),warp(P).astype(np.float32),target_index_count=cnt,target_error=err,result_error=r); return d[:k_].reshape(-1,3)
f3=simp(C.get('light',1500)*3,.2); print('light',len(f3))
cache=np.zeros(len(f)*3,np.uint32); J=np.zeros(32,np.float32); jp=lambda v:[v[0]*s,(Y0-v[1])*s,v[2]*s]
for i,v in enumerate((hip,kne,ank,sh,el,wr,kn,[0,hm['pivot'][0],hm['pivot'][1]])): J[i*3:i*3+3]=jp(v)
J[24]=C['height']; J[25]=C.get('splay',.12); qz=lambda a,t,k:np.clip(np.round(a*k),np.iinfo(t).min,np.iinfo(t).max).astype(t).tobytes()
# points in the order they are used: packs better
order=np.full(len(P),-1); nx=0
for i in f.ravel():
    if order[i]<0: order[i]=nx; nx+=1
order[order<0]=np.arange(nx,nx+(order<0).sum()); inv=np.argsort(order); X=X[inv]; uv=uv[inv]; n=n[inv]; o=o[inv]; w3=w3[inv]; f=order[f]; f3=order[f3]
raw=struct.pack('<4I',len(X),len(f)*3,len(f3)*3,32)+J.tobytes()+qz(X,np.int16,16000)+qz(uv,np.uint16,65535)+f.astype(np.uint16).tobytes()+f3.astype(np.uint16).tobytes()+qz(n,np.int8,127)+o.astype(np.uint8).tobytes()+qz(w3[:,:2],np.uint8,255)
open(WD+'/fo.bin','wb').write(raw); Image.open(WD+'/atlas.png').save(WD+'/fo.webp',quality=C.get('quality',84),method=6); b=os.path.getsize(WD+'/fo.webp'); print(name,'bin',len(raw),'webp',b,'sum',(len(raw)+b)//1024,'kB')
if OUT: import shutil; shutil.copy(WD+'/fo.bin',f'{OUT}/fo_{name}.bin'); shutil.copy(WD+'/fo.webp',f'{OUT}/img/fo_{name}.webp')
