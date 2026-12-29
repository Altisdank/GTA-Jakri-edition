import numpy as np, cv2, sys
from PIL import Image
from scipy import ndimage as N
from skimage import measure
import fast_simplification, xatlas
s=.001206; CX=512; X0=520; Y0=1500; V=3
I={k:np.array(Image.open(k+'.png').convert('RGBA')) for k in('front','side','back')}; M={k:I[k][...,3]>140 for k in I}
def runs(m,y):
    r=np.where(np.diff(np.r_[0,m[int(np.clip(y,0,1535))].astype(int),0]))[0]; return [(a,b) for a,b in zip(r[::2],r[1::2]) if b-a>4]
ip=lambda y,t:float(np.interp(y,[a for a,_ in t],[b for _,b in t]))
xs=np.arange(80,945,V); ys=np.arange(-6,1518,V); zs=np.arange(340,718,V)   # z in side picture pixels
F=np.full((len(ys),len(xs),len(zs)),-30.,np.float32); XX,ZZ=np.meshgrid(xs,zs,indexing='ij')
def sl(i,x0,x1,z0,z1,n=2.2,m=None):
    a=max(1.,(x1-x0)/2); b=max(1.,(z1-z0)/2); m=m or n
    q=(np.abs((XX-(x0+x1)/2)/a)**n+np.abs((ZZ-(z0+z1)/2)/b)**m)**(1/n); F[i]=np.maximum(F[i],np.clip((1-q)*min(a,b),-30,60))
from scipy.interpolate import PchipInterpolator
DS=[(108,54),(170,53),(184,50),(192,47),(200,41),(208,34),(216,24),(224,14),(236,10)]; ZS=[(108,481),(168,479),(180,482),(192,483),(200,478),(208,472),(216,467),(224,459),(236,453)]
nosebase=[(100,413),(125,415),(140,417),(178,413),(200,414),(215,417)]
for i,y in enumerate(ys):
    fr=runs(M['front'],y); sd=runs(M['side'],y); full=(fr[0][0],fr[-1][1]) if fr else None; ss=(sd[0][0],sd[-1][1]) if sd else None
    if full and ss and 10<=y<238:
        z0,z1=ss
        if 112<y<212: z0=max(z0,ip(y,nosebase))
        if y<108: sl(i,*full,z0,z1,2.15)
        else:      # the face goes through points seen in both pictures: eyes, the strap, the ear
            hw=min(ip(y,[(108,72),(128,70),(170,64),(190,58),(205,53),(216,50),(236,47)]),(full[1]-full[0])/2); G=F[i].copy(); F[i]=-30; sl(i,512-hw,512+hw,z0-14,z1,2.7); sup=F[i].copy()
            ds=ip(y,DS); zs_=ip(y,ZS); zb=ip(y,nosebase); e=min(1,max(0,(ds-30)/20)); kx=[0]+([26,40] if e>.6 else [ds*.55]); kz=[zb]+([zb+ip(y,[(120,8),(133,13),(150,10),(185,11)]),zb+ip(y,[(120,20),(133,23),(150,23),(185,27)])] if e>.6 else [zb+(zs_-zb)*.32]); kx+=[ds,max(ds+14,hw)]; kz+=[zs_,zs_+34]
            pc=PchipInterpolator(kx,kz,extrapolate=True); ad=np.abs(XX-512).astype(float); zc=pc(np.minimum(ad,kx[-1])); 
            if 126<y<190:
                amp=max(0,zb-ss[0]); w=ip(y,[(126,6),(150,8.5),(170,13),(190,10)]); zc=zc-amp*np.exp(-(ad/w)**2)
            sl_=np.abs(np.gradient(zc,V,axis=0)); F[i]=np.maximum(G,np.minimum(sup,np.clip((ZZ-zc)/np.sqrt(1+sl_**2),-30,60)))
        if 126<y<178:
            for c in(445,580): e=1-np.sqrt(((XX-c)/9)**2+((ZZ-512)/16)**2+((y-151)/26)**2); F[i]=np.maximum(F[i],e*9)
    if 214<=y<275: sl(i,467,558,ip(y,[(214,440),(240,458),(275,462)]),ip(y,[(214,552),(240,566),(275,580)]))
    if full and ss and 244<=y<850:    # trunk
        lo=ip(y,[(300,340),(330,338),(400,356),(455,368),(520,371),(640,374),(700,368),(760,354),(820,348),(850,346)]); a=max(lo,full[0]) if y<330 else lo; b=1024-a if y>=330 else min(1024-lo,full[1])
        z0=ip(y,[(244,475),(262,466)]) if y<262 else ss[0]; z1=min(ss[1],ip(y,[(244,560),(262,580),(300,600),(620,598),(660,597)])); 
        if y>800: k=(y-800)/50; a+=k*8; b-=k*8
        sl(i,a,b,z0,z1,2.5 if y>300 else 2.2)
    if full and 285<=y<706:           # sleeves
        o=(fr[0][0],fr[-1][1]); inn=ip(y,[(285,400),(455,366)]) if y<458 else (fr[0][1] if len(fr)>1 else 366); inr=ip(y,[(285,624),(455,658)]) if y<458 else (fr[-1][0] if len(fr)>1 else 658)
        z=(ip(y,[(285,512),(310,498),(380,480),(450,486),(520,497),(620,480),(706,471)]),ip(y,[(285,592),(310,605),(380,609),(450,602),(520,586),(620,561),(706,527)]))
        sl(i,o[0],inn,*z); sl(i,inr,o[1],*z)
    if 700<=y<868 and fr:             # hands: thumb in front, fingers behind
        for S_ in(0,1):
            g=[r for r in fr if (r[1]<300 if S_==0 else r[0]>724)]
            if not g: continue
            if S_==1: g=g[::-1]
            sl(i,*g[0],ip(y,[(700,474),(735,458),(780,446),(868,452)]),ip(y,[(700,524),(760,520),(800,512),(835,500),(868,478)]),2.4)
            if len(g)>1: sl(i,*g[1],ip(y,[(740,432),(800,428),(820,430)]),ip(y,[(740,460),(800,452),(820,446)]),2)
    if 790<=y<1425 and ss:            # legs
        L=[r for r in fr if r[1]<=530] if len(fr)>1 else [(full[0],511)]; R=[r for r in fr if r[0]>=505] if len(fr)>1 else [(511,full[1])]
        L=[r for r in L if r[1]-r[0]>40]; R=[r for r in R if r[1]-r[0]>40]
        z0,z1=ss if y<1390 else (ip(y,[(1390,466),(1425,480)]),574)
        if L: sl(i,*L[-1],z0,z1,2.3)
        if R: sl(i,*R[0],z0,z1,2.3)
    if 1395<=y<1504 and len(fr)>1:    # shoes
        for r in(fr[0],fr[-1]):
            z0=ss[0] if ss else 358; z1=ss[1] if ss else 576; k=2.6 if y>1465 else 2.3; r0,r1=r; sl(i,r0,r1,z0,z1,k)
    if 330<=y<630:                    # rucksack
        h=ip(y,[(330,40),(338,62),(355,82),(385,97),(440,104),(560,105),(605,102),(620,92),(630,70)]); z1=ip(y,[(330,650),(350,668),(380,690),(440,701),(500,700),(560,694),(595,680),(615,655),(630,640)]); sl(i,508-h,508+h,560,z1,3.4,3)
F=N.gaussian_filter(F,(1.1,1.1,1.1)); F=np.pad(F,2,constant_values=-30)
v,f,_,_=measure.marching_cubes(F,0); print('mc',len(v),len(f))
f=f[:,::-1]
P=np.c_[((v[:,1]-2)*V+xs[0]-CX)*-1*-1, Y0-((v[:,0]-2)*V+ys[0]), X0-((v[:,2]-2)*V+zs[0])]   # front picture x to the right = the person's left = +x; z forward
P*=s
# keep largest piece
import scipy.sparse as sp, scipy.sparse.csgraph as cg
g=sp.coo_matrix((np.ones(len(f)),(f[:,0],f[:,1])),shape=(len(P),)*2); c,l=cg.connected_components(g,False); b=np.bincount(l).argmax(); print('pieces',c); f=f[l[f[:,0]]==b]
def lap(P,f,n,lam,plain=0):
    e=np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]); A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(P),)*2).tocsr(); d=np.maximum(np.asarray(A.sum(1)).ravel(),1)
    for _ in range(n):
        for k in((lam,) if plain else (lam,-lam*1.04)): P=P+k*((A@P)/d[:,None]-P)
    return P
Q=lap(P,f,45,.6,1); P=lap(P,f,6,.5); yy=Y0-P[:,1]/s; k=np.clip((yy-262)/25,0,1)*np.clip((1390-yy)/20,0,1); k*=np.where((np.abs(P[:,0]/s)>215)&(yy>690),0,1); k=k[:,None]*.9; P=P*(1-k)+Q*k
T=int(sys.argv[1]) if len(sys.argv)>1 else 16000
# more triangles for the head
hd=P[:,1]>(Y0-250)*s; fh=hd[f].all(1)
def part(mask,n):
    u,i=np.unique(f[mask],return_inverse=True); return fast_simplification.simplify(P[u].astype(np.float32),i.reshape(-1,3).astype(np.int32),1-n/mask.sum(),agg=3)
P2,f2=fast_simplification.simplify(P.astype(np.float32),f.astype(np.int32),1-T/len(f),agg=3)
P,f=P2.astype(float),f2; print('low',len(P),len(f))
def nrm(P,f):
    n=np.zeros_like(P); c=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); [np.add.at(n,f[:,k],c) for k in range(3)]; return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
n=nrm(P,f); cen=P.mean(0)
if ((P-cen)*n).sum()<0: f=f[:,::-1]; n=-n
ns=nrm(lap(P,f,10,.5,1),f); ns*=np.sign((ns*n).sum(1,keepdims=True)); hh=np.clip((P[:,1]-(Y0-245)*s)/.02,0,1)[:,None]*.85; n=n*(1-hh)+ns*hh; n/=np.linalg.norm(n,axis=1,keepdims=True)
vm,ix,uv=xatlas.parametrize(P.astype(np.float32),f.astype(np.uint32),n.astype(np.float32)); P,n=P[vm],n[vm]; f=ix.astype(int); print('uv',len(P))
np.savez('mesh.npz',P=P,n=n,f=f,uv=uv)
