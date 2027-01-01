# The picture for a body made by folk_form.py: four views and the face close-up laid on the mesh. Usage: folk_bild.py <settings.py> <work folder> <src folder>
import numpy as np, cv2, sys, os, runpy, struct
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
S=runpy.run_path(sys.argv[1])['S']; OUT=os.path.abspath(sys.argv[3]); os.chdir(sys.argv[2]); W=1024; CX,Z0,FX=S['cx'],S['z0'],S['fx']; hd=S['face']; chin=hd['hw'][-1][0]; FW=hd.get('win',60)
D=np.load('mesh.npz'); P,n,f,uv,lv=[D[k] for k in('P','n','f','uv','lab')]
TRUNK,HEAD,ARM,HAND,THUMB,LEG,SHOE,HAT,TAIL,PACK,DRAPE,HAIR=range(1,13)
A={k:np.array(Image.open(k+'.png').convert('RGBA')) for k in('front','left','back','right','face')}
def smp(im,x,y,o=cv2.INTER_CUBIC):
    if not len(x): return np.zeros((0,)+im.shape[2:],np.float32)
    m=int(np.ceil(len(x)/8192))*8192; X=np.zeros(m,np.float32); Y=X.copy(); X[:len(x)]=x; Y[:len(x)]=y; r=cv2.remap(im,X.reshape(-1,8192),Y.reshape(-1,8192),o,borderMode=cv2.BORDER_REPLICATE); return r.reshape(m,*r.shape[2:])[:len(x)]
def fill(a,m,e=2): m=N.binary_erosion(m,iterations=e) if e else m; i=N.distance_transform_edt(~m,return_distances=False,return_indices=True); return a[...,:3][i[0],i[1]].astype(np.float32)
# the mirrored views are moved until their outlines lie on the front and the left one
def align(a,b,r0,r1):
    m=a[...,3]>128; q=b[:,::-1,3]>128; w=max(m.shape[1],q.shape[1])+80; g=lambda x:np.pad(x,((0,0),(40,w-x.shape[1]-40)))[r0:r1]; m,q=g(m),g(q); return max((( (m&np.roll(np.roll(q,d,1),e,0)).sum()/(m|np.roll(np.roll(q,d,1),e,0)).sum()),d,e) for d in range(-36,37,2) for e in(-8,-4,0,4,8))
ab=align(A['front'],A['back'],250,1600); ar=align(A['left'],A['right'],250,1600); hr=align(A['left'],A['right'],20,chin); hb=align(A['front'],A['back'],20,chin); print('back',ab,hb,'right',ar,hr)
wb_,wr_=A['back'].shape[1],A['right'].shape[1]
# the close-up: found in the front view, then fitted
fr=A['front']; fc=A['face']; g=lambda a:cv2.cvtColor(np.where(a[...,3:]>128,a[...,:3],128).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32); y0,y1=max(20,S['face'].get('top',hd['ey']-60)),chin; T=g(fr)[y0:y1,int(FX-FW):int(FX+FW)]; best=(-1,)
for k in np.arange(S.get('facek',.38),.95,.01):
    q=cv2.resize(g(fc),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    if q.shape[0]<=T.shape[0] or q.shape[1]<=T.shape[1]: continue
    r=cv2.matchTemplate(q,T,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(r)
    if m>best[0]: best=(m,k,FX-FW-l[0],y0-l[1])
_,k,ox,oy=best; M=np.array([[1/k,0,-ox/k],[0,1/k,-oy/k]],np.float32); K=2
big=cv2.resize(g(fr)[:700],None,fx=1,fy=1); mk=np.zeros(big.shape,np.uint8); mk[y0-20:y1+10,int(FX-FW-2):int(FX+FW+2)]=255
try:
    cc,M2=cv2.findTransformECC(big,cv2.GaussianBlur(g(fc),(0,0),.5/k),M.copy(),cv2.MOTION_AFFINE,(3,200,1e-6),mk,5)
    print('face',np.round(best,3),'ecc',round(cc,3)); M=M2
except cv2.error: print('face, no ecc',best)
fcm=fc[...,3]>128; fcm[:,:4]=0; fcm[:,-4:]=0; fcm[-6:]=0; fcf=cv2.GaussianBlur(fill(fc,fcm,3),(0,0),.35/k); fcw=cv2.GaussianBlur(np.pad(N.binary_erosion(fcm,iterations=14),((0,0),(0,0))).astype(np.float32),(0,0),6)
# colours of the close-up are brought to those of the small figure
def fxy(x,y): return M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]
yy,xx=np.mgrid[30:chin+140:2,int(FX-FW):int(FX+FW):2]; a=smp(fr[...,:3].astype(np.float32),xx.ravel(),yy.ravel()); b=smp(fcf,*fxy(xx.ravel(),yy.ravel())); gain=(a.mean(0)+4)/(b.mean(0)+4); print('gain',gain.round(3)); fcf=np.clip(fcf*gain,0,255)
# texels
pos=np.zeros((W,W,3),np.float32); nor=np.zeros_like(pos); lab=np.zeros((W,W),np.uint8); hit=np.zeros((W,W),bool)
for t in f:
    q=uv[t]*W-.5; x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,W); X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); a,b_,c=q; d=(b_[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b_[1]-a[1])
    if abs(d)<1e-9: continue
    u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b_[0]-a[0])*(Y-a[1])-(X-a[0])*(b_[1]-a[1]))/d; w=1-u-v; e=-.04; m=(u>=e)&(v>=e)&(w>=e); B=np.stack([w[m],u[m],v[m]],1); pos[Y[m],X[m]]=B@P[t]; nor[Y[m],X[m]]=B@n[t]; hit[Y[m],X[m]]=True; lab[Y[m],X[m]]=np.take(lv[t],B.argmax(1))
p=pos[hit]; q=nor[hit]; q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6); lb=lab[hit]; px=p[:,0]+CX; py=1660-p[:,1]; pz=Z0-p[:,2]; rs=lb.copy()
# what each view can see: a depth map made of the triangles
def zmap(U,Vv,Z,sel):
    m=np.full((1700,900),-1e9,np.float32)
    for t in f[sel]:
        a,b,c=[np.array([U[i],Vv[i]]) for i in t]; x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)+1; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-6: continue
        X,Y=np.meshgrid(np.arange(x0,min(x1,900)),np.arange(y0,min(y1,1700))); u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; k=(u>=-.01)&(v>=-.01)&(u+v<=1.01); zz=Z[t[0]]*(1-u-v)+Z[t[1]]*u+Z[t[2]]*v; s=m[Y[k],X[k]]; m[Y[k],X[k]]=np.maximum(s,zz[k])
    return m
# the side pictures' own column for a point: straight from the side it is the depth; a figure turned towards us (yaw) also shows how far out the point is
def su(z,x): a=np.where(x>0,S.get('yaw',0.),S.get('yawr',S.get('yaw',0.))); return (Z0+(z-Z0)*np.cos(a)+np.abs(x)*np.sin(a)).astype(np.float32)
ps=su(pz,p[:,0]); yw=S.get('yaw',0.)
ux,vy,zz=P[:,0]+CX,1660-P[:,1],su(Z0-P[:,2],P[:,0]); al=np.ones(len(f),bool); zf=zmap(ux,vy,P[:,2],al); zb=zmap(ux,vy,-P[:,2],al); look=lambda m,a,b:m[np.clip(np.round(b).astype(int),0,1699),np.clip(np.round(a).astype(int),0,899)]
vf=look(zf,px,py)<p[:,2]+9; vb=look(zb,px,py)<-p[:,2]+9
fa=np.isin(lv,(ARM,HAND,THUMB))[f].any(1); armm={}
for s_,k in((1,'left'),(-1,'right')):
    m=zmap(zz,vy,s_*P[:,0],fa&(s_*P[f[:,0],0]>0)); armm[k]=N.binary_closing(m>-1e8,iterations=3)
# things to take away from a picture before it is used: (view, first row, last row, first column, last column); 'side' = both side pictures, in the left one's columns
def wipe(a,*v):
    a=a.copy()
    for w in S.get('wipe',[]):
        if w[0] in v: y0,y1,x0,x1=w[1:]; k=np.zeros(a.shape[:2],np.uint8); k[y0:y1,x0:x1]=1; b=a[...,:3].copy(); b[a[...,3]<128]=0; a[...,:3]=np.where((k>0)[...,None],cv2.inpaint(fill(a,a[...,3]>128,1).astype(np.uint8),k,5,cv2.INPAINT_TELEA),a[...,:3])
    return a
fr=A['front']=wipe(A['front'],'front'); A['back']=wipe(A['back'],'back')
# side plates: one with the arm alone, one where the arm is painted over with the cloth next to it
def plates(k,dx,dy):
    a=A[k]; 
    if k=='right': a=np.roll(np.roll(np.pad(a[:,::-1],((0,0),(60,60),(0,0))),dx,1),dy,0)[:,60:]
    a=wipe(a,'side',k); h=a.shape[1]; am=armm[k][:1680,:h]; am=np.pad(am,((0,1680-am.shape[0]),(0,h-am.shape[1]))); m=a[...,3]>128; big=N.binary_dilation(am,iterations=9); [big.__setitem__((slice(w[1],w[2]),slice(w[3],w[4])),True) for w in S.get('cover',[]) if w[0]==k]; h0=S['hand'][0][0]-10; big[h0:]|=N.binary_dilation(am,iterations=S.get('handw',34))[h0:]; c0=N.binary_dilation(am[h0:],iterations=S.get('handw',34)); big[h0:]|=c0|np.roll(c0,30,0)*(np.arange(1680-h0)>30)[:,None]; hm=np.zeros_like(big); hm[h0-6:]=1; [hm.__setitem__(slice(w[1],w[2]),True) for w in S.get('cover',[]) if w[0]==k]; c=big.any(1); E=[np.where(c,big.argmax(1),h),np.where(c,h-1-big[:,::-1].argmax(1),0)]; E=[N.gaussian_filter1d(N.minimum_filter1d(E[0],41).astype(float),7),N.gaussian_filter1d(N.maximum_filter1d(E[1],41).astype(float),7)]; g=np.arange(h)[None]; big=np.where(np.arange(1680)[:,None]>S['armpit']+40,(g>=E[0][:,None])&(g<=E[1][:,None])&c[:,None],big); body=a[...,:3].astype(np.float32).copy(); ok=N.binary_erosion(m,iterations=3)
    for y in range(1680):
        r=np.where(big[y]&ok[y])[0]
        if len(r)<3: continue
        l,rr=r[0],r[-1]; L_=np.where(ok[y,:l]&~big[y,:l])[0]; R_=np.where(ok[y,rr+1:]&~big[y,rr+1:])[0]+rr+1; w=rr-l+1; t=np.arange(w); c=[]
        for q_,rev in((L_,1),(R_,0)):
            q_=q_[-90:] if rev else q_[:90]
            if len(q_)<14: c.append(None); continue
            z=body[y,q_[::-1]] if rev else body[y,q_]; z=np.vstack([z,z[::-1]]); c.append(z[t%len(z)] if rev else z[(w-1-t)%len(z)])
        if c[0] is None and c[1] is None: big[y,l:rr+1]=1; ok[y,l:rr+1]=0; continue
        kk=np.clip((t/w-.5)*4+.5,0,1)[:,None]; body[y,l:rr+1]=c[0] if c[1] is None else c[1] if c[0] is None else c[0]*(1-kk)+c[1]*kk
    hm&=big&m   # around the hand (and its shadow): soft colours from all sides, plus a little grain
    if hm.any():
        o_=body.copy(); sk=np.zeros_like(big); sk[h0:h0+260]=((a[...,0]>S.get('skinf',140))&(a[...,0]>a[...,2]*1.3))[h0:h0+260] if S.get('bare') else 0; big=big|N.binary_dilation(sk,iterations=5); hm|=sk&m; src=fill(a,m&~big,0); body[hm|~m]=src[hm|~m]
        bd_=[0,*S.get('bands',[]),1680]   # rows that must not run into each other (hem, pocket flap)
        for ba,bb in zip(bd_[:-1],bd_[1:]):
            h_,B0=hm[ba:bb],body[ba:bb].copy()
            if not h_.any(): continue
            j=N.distance_transform_edt(~((m&~big)[ba:bb]),return_distances=False,return_indices=True); B0[h_]=B0[j[0],j[1]][h_]
            for sg in(48,32,20,12,7,4,2): b_=cv2.GaussianBlur(B0,(0,0),sg); B0[h_]=b_[h_]
            body[ba:bb]=B0
        hf=(src-cv2.GaussianBlur(src,(0,0),3))[~hm&m].std(); body[hm]+=(cv2.GaussianBlur(np.random.default_rng(1).normal(0,1,body.shape[:2]).astype(np.float32),(0,0),.9)*2.2*min(hf,6))[hm][:,None]*.6
        for w in S.get('cover',[]):   # with 'up': plain cloth drawn upwards from below the thing
            if w[0]==k and len(w)>5: y0,y1=w[1],w[2]; c=cv2.GaussianBlur(body[y1+8:y1+70].mean(0,keepdims=True),(0,0),9); q_=hm[y0:y1]; g=(body[y0:y1]*0+c); g+=(body[y1+8:y1+70]-cv2.GaussianBlur(body[y1+8:y1+70],(0,0),6))[np.abs((np.arange(y1-y0)[::-1])%122-61).clip(0,61)]; body[y0:y1][q_]=g[q_]
    for y0,y1,z0_,z1_,s0,s1,*rw in S.get('patch',[]):   # a piece hidden behind the hand, repeated from beside it (rows, columns, source columns, and source rows when it comes from further down)
        t=(np.arange(z1_-z0_)[::-1])%(2*(s1-s0)); t=np.where(t>=s1-s0,2*(s1-s0)-1-t,t); yy=np.arange(y0,y1) if not rw else rw[0]+np.abs((np.arange(y0,y1)-y1)%(2*(rw[1]-rw[0]))-(rw[1]-rw[0])); body[y0:y1,z0_:z1_]=body[yy][:,s0+t]
    if 'stripe' in S: y0,y1,r0,z0_,z1_=S['stripe']; body[y0:y1,z0_:z1_]=a[np.maximum(np.arange(y0,y1),r0),z0_:z1_,:3]   # stripes hidden behind the hand go on upwards from row r0
    if 'keep' in S:   # below the armpit the side of the body is the sleeve's cloth, from this column backwards
        K=S['keep']; Y=np.arange(1680); g=np.arange(h)[None]>=np.interp(Y,*zip(*K))[:,None]; g&=((Y>=K[0][0])&(Y<=K[-1][0]))[:,None]; body[g&m]=fill(a,m)[g&m]
    return fill(a,m),fill(body,ok,0),fill(a,N.binary_erosion(am,iterations=5)&m,0)
SP={'left':plates('left',0,0),'right':plates('right',ar[1],ar[2])}; HR=np.roll(np.roll(np.pad(A['right'][:,::-1],((0,0),(60,60),(0,0))),hr[1],1),hr[2],0)[:,60:]; HR=wipe(HR,'side','right'); HRa=HR; HR=fill(HR,HR[...,3]>128)
def nohud(a,rule='hairskin',e=6,low=40):   # side picture for the hair: skin next to it is painted over with hair (hairskin: a rule for r, g, b)
    if rule not in S: return fill(a,a[...,3]>128)
    c=cv2.GaussianBlur(a[...,:3],(0,0),1).astype(float); m=S[rule](c[...,0],c[...,1],c[...,2]); m[chin+S.get('hairlow',low):]=0; m=N.binary_dilation(N.binary_opening(m,iterations=2),iterations=e); return fill(a,(a[...,3]>128)&~m,2)
HS={'left':nohud(wipe(A['left'],'side','left')),'right':nohud(HRa)}
KS={'left':nohud(wipe(A['left'],'side','left'),'cloth',4,110),'right':nohud(HRa,'cloth',4,110)}; bk=A['back']; Bk=fill(bk,bk[...,3]>128); B_=smp(Bk,wb_-1-(px-ab[1]),py-ab[2]); Bk2=nohud(bk,'cloth',4,60); B2=smp(Bk2,wb_-1-(px-ab[1]),py-ab[2]); m=np.isin(lb,(TRUNK,DRAPE))&(py<chin+60); B_[m]=B2[m]; top_=np.clip((chin+30-py)/40,0,1)[:,None]; B_=B_*(1-top_)+np.where(m[:,None],smp(Bk2,wb_-1-(px-hb[1]),py-hb[2]),smp(Bk,wb_-1-(px-hb[1]),py-hb[2]))*top_
Fl=smp(fill(fr,fr[...,3]>128),px,py); fx_,fy_=fxy(px,py); Fh=smp(fcf,fx_,fy_); inn=(fx_>2)&(fy_>2)&(fx_<fc.shape[1]-3)&(fy_<fc.shape[0]-3); mh=smp(fcw,fx_,fy_,cv2.INTER_LINEAR)*inn*np.clip((S.get('faceto',chin+150)-py)/60,0,1); mh=np.where((py<chin+12)&inn&(np.abs(px-FX)<hd.get('inw',95)),np.maximum(mh,(smp(cv2.GaussianBlur(fcm.astype(np.float32),(0,0),3),fx_,fy_,cv2.INTER_LINEAR)>.6)*np.clip((chin+12-py)/14,0,1)),mh)
mh=np.where(np.isin(lb,(ARM,TAIL,PACK)),0,mh)[:,None]; Fr=Fl*(1-mh)+Fh*mh

if S.get('hairfb'):   # plaits: the white between them and the neck is not hair
    m=(lb==HAIR)&(py>S['hairfb']); B_[m]=smp(nohud(bk),wb_-1-(px[m]-hb[1]),py[m]-hb[2]); Fr[m]=smp(nohud(fr),px[m],py[m])
isarm=np.isin(lb,(ARM,HAND,THUMB)); lft=p[:,0]>0; head=py<chin+(60 if S['name'] in('dunjacka','kappa') else 25)
Sd=np.zeros_like(Fr); plates_r=SP['right'][0]
for k,sel in(('left',lft),('right',~lft)):
    w0,bd,ar_=SP[k]; Sd[sel]=np.where(isarm[sel,None],smp(ar_,ps[sel],py[sel]),(lambda t:smp(w0 if k=='left' else plates_r,ps[sel],py[sel])*(1-t)+smp(bd,ps[sel],py[sel])*t)(np.clip((py[sel,None]-S['armpit']+45)/S.get('pitw',30),0,1))); h_=sel&(head|np.isin(lb,(TAIL,HAIR,HAT))); Sd[h_]=smp(w0 if k=='left' else HR,ps[h_],np.interp(py[h_],*zip(*S['srow'])) if 'srow' in S else py[h_]); hh=h_&(lb==HAIR); Sd[hh]=smp(HS[k],ps[hh],np.interp(py[hh],*zip(*S['srow'])) if 'srow' in S else py[hh])
    if 'cover' in S: hh=sel&(lb==PACK); Sd[hh]=smp(w0 if k=='left' else plates_r,ps[hh],py[hh])   # cover: things in front of the body in one side picture (a bag): (view, rows, columns), the body behind gets the cloth beside it
    if 'cloth' in S: hh=sel&np.isin(lb,(TRUNK,DRAPE))&(py<chin+S.get('clothto',8)); Sd[hh]=smp(KS[k],ps[hh],py[hh])   # cloth: a rule for r, g, b that finds hair and skin above the collar
# soft colours over the surface: averages in small cells, blurred with their neighbours (evens out the light where two views meet, the pattern stays sharp)
_p=p+(isarm&(py>S['armpit']+25))[:,None]*2000*np.where(p[:,:1]>0,1,-1); _c,_i=np.unique(np.round(np.c_[_p/7,(q[:,2]>0)*3]).astype(int),axis=0,return_inverse=True); _i=_i.ravel(); _n=np.bincount(_i).astype(float); _m=np.stack([np.bincount(_i,_p[:,j]) for j in range(3)],1)/_n[:,None]; _t=cKDTree(_m); _d,_j=_t.query(_m,k=40); _w=np.exp(-(_d/16)**2)*_n[_j]; _e,_k=_t.query(_p,k=5); _v=1/(_e+1.5)**2; _v/=_v.sum(1,keepdims=True)
def surf(V): m=np.stack([np.bincount(_i,V[:,j]) for j in range(V.shape[1])],1)/_n[:,None]; m=(m[_j]*_w[...,None]).sum(1)/_w.sum(1,keepdims=True); return (m[_k]*_v[...,None]).sum(1)
# how much of each view: after the direction of the surface
qs=surf(q); qs/=np.maximum(np.linalg.norm(qs,axis=1,keepdims=True),1e-6); qr=q; q=np.where(np.isin(lb,(TRUNK,ARM,LEG,PACK,SHOE))[:,None],qs,q); hz=np.maximum(np.hypot(q[:,0],q[:,2]),.05); up=np.abs(q[:,1])>.75; hz=np.where(up,1,hz); wf=np.clip(q[:,2]/hz,0,1); wb=np.clip(-q[:,2]/hz,0,1); ws=np.clip(np.abs(q[:,0]/hz)*np.cos(yw)+np.where(up,0,q[:,2]/hz)*np.sin(yw),0,1)*S.get('sidew',.95)
fz=(lb==HEAD)&(py>hd['hw'][0][0])&(py<chin+4)&(p[:,2]>Z0-hd['zear']-4); li=np.interp(py,*zip(*S['lim'])); ad=np.abs(px-FX)
if 'cheek' in S: m=fz&(py>S['cheek'])&(ad<np.interp(py,*zip(*hd['hw']))+4); x_=FX+np.sign(px[m]-FX)*np.minimum(ad[m],li[m]*.92); c_=np.clip((py[m]-S['cheek'])/40,0,1)[:,None]; Sd[m]=Sd[m]*(1-c_)+smp(cv2.GaussianBlur(fcf,(0,0),14),*fxy(x_,py[m]))*c_
if S.get('seam',1):   # where the front picture ends and the side picture begins: the path down the cheek where the two agree best
    for g in(lft,~lft):
        m=fz&g; w0=int(S.get('seamw',16)); r0,r1=int(py[m].min()),int(py[m].max())+1; o=np.round(ad-li).astype(int); mm=m&(np.abs(o)<=w0); ix=((py[mm]-r0).astype(int),o[mm]+w0); E=np.zeros((r1-r0,2*w0+1)); Nn=E.copy(); np.add.at(E,ix,np.abs(Fr[mm]-Sd[mm]).sum(1)); np.add.at(Nn,ix,1); E=N.gaussian_filter(E,(1.5,1.2))/np.maximum(N.gaussian_filter(Nn,(1.5,1.2)),1e-3); E=np.where(N.gaussian_filter(Nn,(1.5,1.2))<.02,60,E)+np.abs(np.arange(-w0,w0+1))*S.get('seamk',.6)
        c=E.copy(); 
        for a in range(1,len(c)): c[a]+=np.minimum(np.minimum(c[a-1],np.r_[1e9,c[a-1][:-1]]+4),np.r_[c[a-1][1:],1e9]+4)
        pa=np.zeros(len(c),int); pa[-1]=c[-1].argmin()
        for a in range(len(c)-2,-1,-1): j=pa[a+1]; t=[(c[a][b]+4*abs(b-j),b) for b in(j-1,j,j+1) if 0<=b<=2*w0]; pa[a]=min(t)[1]
        li=np.where(g,li+np.interp(py,np.arange(r0,r1),N.gaussian_filter1d(pa-w0+0.,2)),li)
k=np.clip((li-ad)/S.get('soft',9)+.5,0,1); wf=np.where(fz,k*1.6,wf); ws=np.where(fz,(1-k)*1.6,ws); wb=np.where(fz,0,wb)
out=fz&(ad>np.interp(py,*zip(*hd['hw']))+4); t=np.clip(qs[:,2]*2.4-.5,0,1.5); wf=np.where(out,t,wf); ws=np.where(out,1.5-t,ws)   # ears: their front from the front
a,b,c=S.get('topfb',(S['trunk'][0],S['shy']+15,np.interp(S['shy'],*zip(*S['arminner']))+45)); m=np.isin(lb,(TRUNK,ARM))&(np.abs(px-CX)<c); a=np.where(np.abs(px-CX)>S.get('topx',64),a-40,a-12); t=np.where(m,np.clip((py-a)/14,0,1)*np.clip((b-py)/30+.5,0,1),0); ws=ws*(1-.8*t); wf=np.maximum(wf,t*np.clip(.5+2*q[:,2],0,1)*.9); wb=np.maximum(wb,t*np.clip(.5-2*q[:,2],0,1)*.9)   # on top of the shoulders: front and back, never the side
m=(lb==LEG)&(q[:,0]*p[:,0]<0)&(py<S.get('innery',0)); ws=np.where(m,ws*.3,ws)   # pockets on the outside are not printed on the inside
m=np.isin(lb,(HAIR,HAT))&(q[:,1]>.6); wf=np.where(m&(q[:,2]>=0),np.maximum(wf,.4),wf); wb=np.where(m&(q[:,2]<0),np.maximum(wb,.4),wb)   # the crown
if 'side_only' in S: m=np.isin(lb,S['side_only']); wf=np.where(m,wf*.55,wf)
wf=np.where(lb==THUMB,np.maximum(wf,.3),wf); ws=np.where(lb==THUMB,ws*.4,ws)
wf=np.where(vf,wf,0); wb=np.where(vb,wb,0); wt=np.stack([wf,wb,ws],1); seen=wt.max(1)>.34; wt=(wt+1e-4)**8; w3=wt/wt.sum(1,keepdims=True); wl=np.stack([wf,wb,ws],1)+1e-3; wl=wl**3; wl/=wl.sum(1,keepdims=True); C=Fr*w3[:,:1]+B_*w3[:,1:2]+Sd*w3[:,2:]
C=C+surf((Fr*wl[:,:1]+B_*wl[:,1:2]+Sd*wl[:,2:])-C) if S.get('two',1) else C
if 'blind' in S:
    for a,b,c,d in S['blind']: seen&=~((py>a)&(py<b)&(np.abs(px-FX)<c)&(pz<d)&(lb==HEAD))
if 'crown' in S: seen&=~((lb==HAIR)&(C.min(1)>150)|np.isin(lb,(HAND,THUMB))&(C[:,2]>C[:,0]*.92))   # collar and skin printed on the hair, sleeve printed on the hand
if (~seen).any():   # places no picture shows get the colour of the nearest ones that are shown
    pp=np.c_[p,q*22]; same=[(HEAD,),(HAIR,),(HAT,),(TAIL,),(PACK,),(DRAPE,),(TRUNK,),(ARM,),(HAND,THUMB),(LEG,),(SHOE,)]
    for g_ in same:
        m=np.isin(lb,g_); a=m&seen; b=m&~seen
        if b.any() and a.sum()>50: d,i=cKDTree(pp[a]).query(pp[b],k=range(1,1+S.get('blindk',12))); w=1/(d+2)**1.5; C[b]=(C[a][i]*w[...,None]).sum(1)/w.sum(1,keepdims=True)
if 'crown' in S:   # the painted crown is not printed on the head as well: the hair below it is mirrored up to the top
    y_=max(S['crown']['y'])+S.get('hairtop',26); m=(lb==HAIR)&(py<y_); a=(lb==HAIR)&~m; cx_,cz_=S['crown']['c'][0]-CX,Z0-S['crown']['c'][1]; rr_=np.hypot(p[:,0]-cx_,p[:,2]-cz_); th=np.arctan2(p[:,0]-cx_,p[:,2]-cz_)
    b=a&(py<y_+10); o=np.argsort(th[b]); R_=np.interp(th[m],th[b][o],N.uniform_filter1d(rr_[b][o],99,mode='wrap'),period=2*np.pi); s_=np.maximum(0,R_-rr_[m])+y_-py[m]   # as far down the hair as the point is in over the top
    r_=np.c_[cx_+np.sin(th[m])*R_,1660-y_-s_,cz_+np.cos(th[m])*R_]; C[m]=C[a][cKDTree(p[a]).query(r_)[1]]
print('unseen',round((~seen).mean(),3))
im=np.zeros((W,W,3),np.float32); im[hit]=C; i=N.distance_transform_edt(~hit,return_distances=False,return_indices=True); im=np.clip(im[i[0],i[1]],0,255)
# the game's light adds contrast: skin is evened out and lifted a little, the rest gets less contrast and colour
hy=np.zeros((W,W),np.float32); hy[hit]=py; hy=hy[i[0],i[1]]; hl=np.zeros((W,W),np.uint8); hl[hit]=lb; hl=hl[i[0],i[1]]; r_,g_,b_=[im[...,j] for j in range(3)]
skin=((r_>b_*1.28)&(r_>g_*1.1)&(r_>S.get('skinr',95))&(b_>25)&(((hl==HEAD)&(hy<chin+70))|((hl==HAND)|(hl==THUMB))*S.get('bare',0)>0)).astype(np.float32); skin=cv2.GaussianBlur(cv2.erode(skin,np.ones((3,3))),(0,0),1.5)[...,None]
sm=cv2.bilateralFilter(im,0,16,3); wide=cv2.GaussianBlur(im*skin,(0,0),24)/np.maximum(cv2.GaussianBlur(np.repeat(skin,3,2),(0,0),24),.02); s2=sm*.72+wide*.28; s2=255*(np.clip(s2,0,255)/255)**S.get('sking',.8); g0=im.mean(2,keepdims=True); c2=255*(np.clip(g0+(im-g0)*S.get('sat',.92),0,255)/255)**S.get('gam',.88); im=c2*(1-skin)+s2*skin
Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('atlas.png')
# a light index for far away: points are pulled together along edges that no colour seam crosses badly
def light(f,want):
    import heapq
    key=np.round(P,2); _,wid=np.unique(key,axis=0,return_inverse=True); wid=wid.ravel(); F=[list(t) for t in f]; m=wid.max()+1; Fs=[set() for _ in range(m)]
    for i,t in enumerate(F): [Fs[wid[v]].add(i) for v in t]
    X=np.zeros((m,3)); X[wid]=P; hdw=np.where(1660-X[:,1]<chin,2.2,1.); hdw=np.where(1660-X[:,1]<S['crown']['y'][0]-8,40.,hdw) if 'crown' in S else hdw; ar3=np.linalg.norm(np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]),axis=1).sum(); d1,d2=uv[f[:,1]]-uv[f[:,0]],uv[f[:,2]]-uv[f[:,0]]; us=np.sqrt(ar3/np.abs(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0]).sum())
    X5=np.c_[P,uv*us,np.ones(len(P))]; Q=np.zeros((m,4,4)); Q5=np.zeros((len(P),6,6)); wu=S.get('lightuv',1.)   # the shape, and the shape together with the picture's place (keeps the picture from sliding)
    for t in F:
        a,b,c=[X[wid[v]] for v in t]; k=np.cross(b-a,c-a); ar=np.linalg.norm(k)
        if ar<1e-9: continue
        k/=ar; e=np.r_[k,-k@a]; o=np.outer(e,e)*ar
        for v in t: Q[wid[v]]+=o
        a,b,c=[X5[v,:5] for v in t]; e1=b-a; e1/=max(np.linalg.norm(e1),1e-9); e2=c-a; e2=e2-(e2@e1)*e1; e2/=max(np.linalg.norm(e2),1e-9); A_=np.eye(5)-np.outer(e1,e1)-np.outer(e2,e2); bb=(a@e1)*e1+(a@e2)*e2-a; o=np.zeros((6,6)); o[:5,:5]=A_; o[:5,5]=o[5,:5]=bb; o[5,5]=a@a-(a@e1)**2-(a@e2)**2; o*=ar*wu
        for v in t: Q5[v]+=o
    def mapp(a,b):
        mp={}
        for i in Fs[a]&Fs[b]:
            t=F[i]; va=[v for v in t if wid[v]==a][0]
            for v in t:
                if wid[v]==b: mp[va]=v
        return mp
    def cost(a,b):
        x=np.r_[X[b],1]; c=float(x@(Q[a]+Q[b])@x)*hdw[a]+np.sum((X[a]-X[b])**2)*.6
        for u,v in mapp(a,b).items(): x=X5[v]; c+=float(x@(Q5[u]+Q5[v])@x)
        return c
    H=[]; nb=lambda a:{wid[v] for i in Fs[a] for v in F[i]}-{a}
    for a in range(m):
        for b in nb(a): heapq.heappush(H,(cost(a,b),a,b))
    left=len(F); dead=set()
    while H and left>want:
        c,a,b=heapq.heappop(H)
        if a in dead or b in dead or b not in nb(a): continue
        c2=cost(a,b)
        if c2>c*1.001+1e-9: heapq.heappush(H,(c2,a,b)); continue
        mp=mapp(a,b)
        if any([v for v in F[i] if wid[v]==a][0] not in mp for i in Fs[a]): continue
        if len(nb(a)&nb(b))>2: continue
        bad=False
        for i in Fs[a]:
            w=[wid[v] for v in F[i]]
            if b in w: continue
            o=np.cross(X[w[1]]-X[w[0]],X[w[2]]-X[w[0]]); w=[b if x==a else x for x in w]; k=np.cross(X[w[1]]-X[w[0]],X[w[2]]-X[w[0]])
            if o@k<=.25*np.linalg.norm(o)*np.linalg.norm(k): bad=True; break
        if bad: continue
        for i in list(Fs[a]):
            t=F[i]
            if any(wid[v]==b for v in t):
                for v in t: Fs[wid[v]].discard(i)
                F[i]=None; left-=1
            else: F[i]=[mp[v] if wid[v]==a else v for v in t]; Fs[b].add(i)
        for u,v in mp.items(): Q5[v]+=Q5[u]
        dead.add(a); Q[b]+=Q[a]
        for x in nb(b): heapq.heappush(H,(cost(b,x),b,x)); heapq.heappush(H,(cost(x,b),x,b))
    return np.array([t for t in F if t])
cr=(np.load('mesh.npz')['lab'][f]==HAT).all(1) if 'crown' in S else np.zeros(len(f),bool); f2=np.vstack([light(f[~cr],S.get('light',1500)),f[cr]])   # a crown is too thin to be made lighter: all of it stays
K=np.load('skin.npz'); s=float(K['s']); q8=lambda a,t,k:np.clip(np.round(a*k),np.iinfo(t).min,np.iinfo(t).max).astype(t).tobytes()
H=np.zeros(32,np.float32); H[:24]=K['J'].ravel(); H[24]=P[:,1].max()*s if 'hipy' not in S else 2*(1660-S['hipy'])*s; H[25]=K['ang']
o=struct.pack('<IIII',len(P),f.size,f2.size,32)+H.astype('<f4').tobytes()+q8(P*s,np.int16,16000)+q8(uv,np.uint16,65535)+f.astype(np.uint16).tobytes()+f2.astype(np.uint16).tobytes()+q8(n,np.int8,127)+K['b'].astype(np.uint8).tobytes()+K['w'][:,:2].astype(np.uint8).tobytes()
os.makedirs(OUT+'/img',exist_ok=True); b=OUT+'/fo_'+S['name']+'.bin'; w=OUT+'/img/fo_'+S['name']+'.webp'; open(b,'wb').write(o); Image.open('atlas.png').save(w,quality=S.get('q',80),method=6); print(S['name'],'points',len(P),'tri',len(f),'light',len(f2),'bytes',len(o),os.path.getsize(w),len(o)+os.path.getsize(w))
