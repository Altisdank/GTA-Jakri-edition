# The picture for a body made by folk_form.py: four views and the face close-up laid on the mesh. Usage: folk_bild.py <settings.py> <work folder> <src folder>
import numpy as np, cv2, sys, os, runpy, struct
from PIL import Image
from scipy import ndimage as N
from scipy.spatial import cKDTree
S=runpy.run_path(sys.argv[1])['S']; OUT=os.path.abspath(sys.argv[3]); os.chdir(sys.argv[2]); W=1024; CX,Z0,FX=S['cx'],S['z0'],S['fx']; hd=S['face']; chin=hd['hw'][-1][0]
D=np.load('mesh.npz'); P,n,f,uv,lv=[D[k] for k in('P','n','f','uv','lab')]
TRUNK,HEAD,ARM,HAND,THUMB,LEG,SHOE,HAT,TAIL,PACK,DRAPE,HAIR=range(1,13)
A={k:np.array(Image.open(k+'.png').convert('RGBA')) for k in('front','left','back','right','face')}
for v_,x0,y0,x1,y1,fn in S.get('erase',[]):   # things that belong to another view are painted over: view, box, colour test
    a=A[v_]; q=a[y0:y1,x0:x1,:3].copy(); m=N.binary_dilation(fn(q.astype(int))&(a[y0:y1,x0:x1,3]>0),iterations=3).astype(np.uint8); A[v_][y0:y1,x0:x1,:3]=cv2.inpaint(q,m,4,cv2.INPAINT_TELEA)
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
fr=A['front']; fc=A['face']; g=lambda a:cv2.cvtColor(np.where(a[...,3:]>128,a[...,:3],128).astype(np.uint8),cv2.COLOR_RGB2GRAY).astype(np.float32); y0,y1=max(20,S['face'].get('top',hd['ey']-60)),chin; T=g(fr)[y0:y1,int(FX-60):int(FX+60)]; best=(-1,)
for k in np.arange(.38,.95,.01):
    q=cv2.resize(g(fc),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)
    if q.shape[0]<=T.shape[0] or q.shape[1]<=T.shape[1]: continue
    r=cv2.matchTemplate(q,T,cv2.TM_CCOEFF_NORMED); _,m,_,l=cv2.minMaxLoc(r)
    if m>best[0]: best=(m,k,FX-60-l[0],y0-l[1])
_,k,ox,oy=best; M=np.array([[1/k,0,-ox/k],[0,1/k,-oy/k]],np.float32); K=2
big=cv2.resize(g(fr)[:700],None,fx=1,fy=1); mk=np.zeros(big.shape,np.uint8); mk[y0-20:y1+10,int(FX-62):int(FX+62)]=255
try:
    cc,M2=cv2.findTransformECC(big,cv2.GaussianBlur(g(fc),(0,0),.5/k),M.copy(),cv2.MOTION_AFFINE,(3,200,1e-6),mk,5)
    print('face',np.round(best,3),'ecc',round(cc,3)); M=M2
except cv2.error: print('face, no ecc',best)
fcm=fc[...,3]>128; fcm[:,:4]=0; fcm[:,-4:]=0; fcm[-6:]=0; fcf=cv2.GaussianBlur(fill(fc,fcm,3),(0,0),.35/k); fcw=cv2.GaussianBlur(np.pad(N.binary_erosion(fcm,iterations=14),((0,0),(0,0))).astype(np.float32),(0,0),6)
# colours of the close-up are brought to those of the small figure
def fxy(x,y): return M[0,0]*x+M[0,1]*y+M[0,2],M[1,0]*x+M[1,1]*y+M[1,2]
yy,xx=np.mgrid[30:chin+140:2,int(FX-60):int(FX+60):2]; a=smp(fr[...,:3].astype(np.float32),xx.ravel(),yy.ravel()); b=smp(fcf,*fxy(xx.ravel(),yy.ravel())); gain=(a.mean(0)+4)/(b.mean(0)+4); print('gain',gain.round(3)); fcf=np.clip(fcf*gain,0,255)
# texels
pos=np.zeros((W,W,3),np.float32); nor=np.zeros_like(pos); lab=np.zeros((W,W),np.uint8); hit=np.zeros((W,W),bool)
for t in f:
    q=uv[t]*W-.5; x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-1,0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+2,W); X,Y=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); a,b_,c=q; d=(b_[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b_[1]-a[1])
    if abs(d)<1e-9: continue
    u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b_[0]-a[0])*(Y-a[1])-(X-a[0])*(b_[1]-a[1]))/d; w=1-u-v; e=-.04; m=(u>=e)&(v>=e)&(w>=e); B=np.stack([w[m],u[m],v[m]],1); pos[Y[m],X[m]]=B@P[t]; nor[Y[m],X[m]]=B@n[t]; hit[Y[m],X[m]]=True; lab[Y[m],X[m]]=np.take(lv[t],B.argmax(1))
p=pos[hit]; q=nor[hit]; q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6); lb=lab[hit]; px=p[:,0]+CX; py=1660-p[:,1]; pz=Z0-p[:,2]; 
_L=np.load('lab.npz'); _q=p-q*4; _i=[np.clip(np.round((a-o[0])/(o[1]-o[0])).astype(int),0,len(o)-1) for a,o in((1660-_q[:,1],_L['ys']),(_q[:,0]+CX,_L['xs']),(Z0-_q[:,2],_L['zs']))]; _v=_L['L'][_i[0],_i[1],_i[2]]; lb=np.where(_v>0,_v,lb).astype(np.uint8)   # finer than the corners' labels
# 'lik': what the cloth of a part looks like; other colours are never taken for it (hat edge on the forehead, scarf on the shoulder)
LIK=S.get('lik',{})
pre_=lambda a,s_:cv2.GaussianBlur(a.astype(np.float32),(0,0),s_)
low_=py>chin+S.get('lowy',25)   # below the head a texel covers more than a pixel: the picture is softened first, or thin lines turn into stairs
def smpl(im,m,x,y,yr=None,o=cv2.INTER_CUBIC,LIK=LIK,s_=S.get('pre',.62)):
    rows=np.arange(im.shape[0]) if yr is None else yr; C_=np.zeros((len(x),3),np.float32); base=fill(im,m)
    k=~np.isin(lb,list(LIK)); C_[k]=smp(base,x[k],y[k],o); k&=low_; C_[k]=smp(pre_(base,s_),x[k],y[k],o)
    for g_,fn in LIK.items():
        k=lb==g_
        if k.any(): m2=m&fn(base,rows[:,None]); dm=N.distance_transform_edt(~m2); im2=fill(im,m2,0); w_=np.clip((S.get('likmax',12)-dm)/3,0,1)[...,None].astype(np.float32); im2=(im2*w_+base*(1-w_)).astype(np.float32); C_[k]=smp(im2,x[k],y[k],o); k&=low_; C_[k]=smp(pre_(im2,s_),x[k],y[k],o)
    return C_
# what each view can see: a depth map made of the triangles
def zmap(U,Vv,Z,sel):
    m=np.full((1700,900),-1e9,np.float32)
    for t in f[sel]:
        a,b,c=[np.array([U[i],Vv[i]]) for i in t]; x0,y0=np.maximum(np.floor(np.minimum(np.minimum(a,b),c)).astype(int),0); x1,y1=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int)+1; d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-6: continue
        X,Y=np.meshgrid(np.arange(x0,min(x1,900)),np.arange(y0,min(y1,1700))); u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d; k=(u>=-.01)&(v>=-.01)&(u+v<=1.01); zz=Z[t[0]]*(1-u-v)+Z[t[1]]*u+Z[t[2]]*v; s=m[Y[k],X[k]]; m[Y[k],X[k]]=np.maximum(s,zz[k])
    return m
ux,vy,zz=P[:,0]+CX,1660-P[:,1],Z0-P[:,2]; look=lambda m,a,b:m[np.clip(np.round(b).astype(int),0,1699),np.clip(np.round(a).astype(int),0,899)]
fl=np.array([np.bincount(k,minlength=14).argmax() for k in lv[f]])
# a point is seen when nothing of its own part lies in front, and nothing of another part within a few pixels (pictures and shape differ that much)
def seen_from(U,Z,pu,pz_,near=0):
    ms={g_:zmap(U,vy,Z,fl==g_) for g_ in np.unique(fl)}; big={g_:N.maximum_filter(m,size=2*S.get('occ',{}).get(g_,7 if g_==ARM else 20 if g_ in(HAND,THUMB) else near)+1) for g_,m in ms.items()}; v=np.zeros(len(pu),bool)
    for g_ in ms:
        k=lb==g_
        if not k.any(): continue
        o=look(ms[g_],pu[k],py[k])<pz_[k]+9
        for h_ in ms:
            if h_!=g_ and {h_,g_}!={HAND,THUMB} and {h_,g_}!={ARM,HAND}: o&=look(big[h_],pu[k],py[k])<pz_[k]+14
        v[k]=o
    return v
vf=seen_from(ux,P[:,2],px,p[:,2]); vb=seen_from(ux,-P[:,2],px,-p[:,2]); vs={'left':seen_from(zz,P[:,0],pz,p[:,0],2),'right':seen_from(zz,-P[:,0],pz,-p[:,0],2)}
SP={'left':fill(A['left'],A['left'][...,3]>128)}
def flip(d,f_=1): a=np.roll(np.roll(np.pad(A['right'][:,::-1],((0,0),(60,60),(0,0))),d[1],1),d[2],0)[:,60:]; return fill(a,a[...,3]>128) if f_ else a
SP['right']=flip(ar)
bk=A['back']; Bk=fill(bk,bk[...,3]>128); bm=bk[...,3]>128; B_=smpl(bk,bm,wb_-1-(px-ab[1]),py-ab[2]); top_=np.clip((chin+30-py)/40,0,1)[:,None]; B_=B_*(1-top_)+smpl(bk,bm,wb_-1-(px-hb[1]),py-hb[2])*top_
Fl=smpl(fr,fr[...,3]>128,px,py); fx_,fy_=fxy(px,py); Fh=smpl(fcf,np.ones(fcf.shape[:2],bool),fx_,fy_,(np.arange(fcf.shape[0])-M[1,2])/M[1,1],s_=S.get('pre',.62)*M[1,1]); inn=(fx_>2)&(fy_>2)&(fx_<fc.shape[1]-3)&(fy_<fc.shape[0]-3); mh=smp(fcw,fx_,fy_,cv2.INTER_LINEAR)*inn*np.clip((S.get('faceto',chin+150)-py)/60,0,1); mh=np.where((py<chin+12)&inn&(np.abs(px-FX)<95),np.maximum(mh,smp(cv2.GaussianBlur(fcm.astype(np.float32),(0,0),3),fx_,fy_,cv2.INTER_LINEAR)>.6),mh)
mh=np.where(np.isin(lb,(ARM,TAIL,PACK)),0,mh)[:,None]; Fr=Fl*(1-mh)+Fh*mh
isarm=np.isin(lb,(ARM,HAND,THUMB)); lft=np.where(np.isin(lb,(ARM,HAND,THUMB,LEG,SHOE)),p[:,0],q[:,0])>0; head=py<chin+(60 if S['name'] in('dunjacka','kappa') else 25)
Sd=np.zeros_like(Fr); sv=np.zeros(len(p),bool); sy=py+(np.interp(pz,*zip(*S['sidey']))*np.clip((S.get('sideyto',chin+20)-py)/20,0,1) if 'sidey' in S else 0)
for g_,(xi,yi,xo,yo),(z0_,y0_,z1_,y1_) in S.get('cuffs',[]):   # a cuff lies at other rows in the side picture than in front: brought together
    yl=np.interp(np.abs(px-CX),[xi-CX,xo-CX],[yi,yo]); sy=sy+np.where(np.isin(lb,g_),(np.interp(pz,[z0_,z1_],[y0_,y1_])-yl)*np.exp(-((py-yl)/45)**4),0)
for k,sel in(('left',lft),('right',~lft)):
    a_=(A['left'] if k=='left' else flip(ar,0)).copy()
    if 'shoeline' in S: z_=np.arange(a_.shape[1]); a_[...,3]*=~((np.arange(len(a_))[:,None]<np.where(z_<S['shoeline'][-1][0],np.interp(z_,*zip(*S['shoeline'])),0))&(np.arange(len(a_))[:,None]>S['shoe'][0]-15))
    LS={**LIK,**S.get('likside',{})}; Sd[sel]=smpl(a_,a_[...,3]>128,pz,sy,LIK=LS)[sel]; h_=sel&(head|np.isin(lb,(TAIL,HAIR,HAT))); sv[sel]=np.where((q[sel,0]>0)==(k=='left'),vs[k][sel],np.isin(lb[sel],S.get('inner',(ARM,HAND,LEG,SHOE)))&((lb[sel]!=LEG)|(py[sel]>S['hand'][-1][0]+25)))   # the hidden inner side of limbs borrows the outer picture
   
    if k=='right': a_=flip(hr,0); Sd[h_]=smpl(a_,a_[...,3]>128,pz,sy,LIK=LS)[h_]
    if 'legpaint' in S:   # the thigh behind the hand is made up: plain cloth with the side stripe carried on
        o=S['legpaint']; g=sel&((lb==LEG)|((lb==TRUNK)&(py>o['stripe'][0][0])))&(py<o['y']+25); x0,y0,x1,y1=o['cloth']; w0,wy0,w1,wy1=o['band']; im_=A['left'][...,:3].astype(np.float32); c0=np.median(im_[y0:y1,x0:x1].reshape(-1,3),0); c1=np.median(im_[wy0:wy1,w0:w1].reshape(-1,3),0); e0,e1=[np.interp(py[g],[a[0] for a in o['stripe']],[a[j] for a in o['stripe']]) for j in(1,2)]; k_=(np.clip((pz[g]-e0)/2+.5,0,1)*np.clip((e1-pz[g])/2+.5,0,1)*(np.sign(p[g,0])==np.sign(q[g,0])))[:,None]; f_=(np.clip((py[g]-o['y'])/25,0,1)*(np.sign(p[g,0])==np.sign(q[g,0])))[:,None]; Sd[g]=(c0*(1-k_)+c1*k_)*(1-f_)+Sd[g]*f_; sv[g]=True
# how much of each view: after the direction of the surface
hz=np.maximum(np.hypot(q[:,0],q[:,2]),.05); up=np.abs(q[:,1])>.6; hz=np.where(up,1,hz); wf=np.clip(q[:,2]/hz,0,1); wb=np.clip(-q[:,2]/hz,0,1); ws=np.abs(q[:,0]/hz)*S.get('sidew',.95)
for g_,k in S.get('sidek',{}).items(): ws=np.where(lb==g_,ws*k,ws)
for a_,b_,k,g_ in S.get('sideband',[]): ws=ws*np.where(np.isin(lb,g_),1+(k-1)*np.clip(np.minimum(py-a_,b_-py)/8,0,1),1)   # rows where the side picture alone draws a cuff
fz=(lb==HEAD)&(py>hd['hw'][0][0])&(py<chin+4)&(p[:,2]>Z0-hd['zear']-4)&(np.abs(px-FX)<np.interp(py,*zip(*hd['hw']))+2.5); li=np.interp(py,*zip(*S['lim'])); k=np.clip((li-np.abs(px-FX))/S.get('soft',9)+.5,0,1); wf=np.where(fz,k*1.6,wf); ws=np.where(fz,(1-k)*1.6,ws); wb=np.where(fz,0,wb)
wf=np.where(lb==THUMB,np.maximum(wf,.5),wf); ws=np.where(lb==THUMB,ws*.4,ws)
if 'blind' in S:
    for a,b,c,d in S['blind']: vf&=~((py>a)&(py<b)&(np.abs(px-FX)<c)&(pz<d)&(lb==HEAD))
under=(lb==HAT)&(q[:,1]<-.5)&(pz<S['visor']['z'][1]-12) if 'visor' in S else np.zeros(len(p),bool); wf=np.where(vf&~under,wf,0); wb=np.where(vb&~under,wb,0); ws=np.where(sv&~under,ws,0); wt=np.stack([wf,wb,ws],1); top=wt.max(1); CC=np.stack([Fr,B_,Sd],1); sameg=[(HEAD,),(HAIR,),(HAT,),(TAIL,),(PACK,),(DRAPE,),(TRUNK,),(ARM,),(HAND,THUMB),(LEG,),(SHOE,)]; rng=np.random.default_rng(1)
# the pictures differ a little in light: along the lines where two of them meet the colours are led towards each other
for g_ in sameg:
    gm=np.where(np.isin(lb,g_))[0]; o=np.sort(wt[gm],1); zone=gm[(o[:,1]>.62*o[:,2])&(o[:,2]>.5)]
    if len(zone)<60: continue
    for v in range(3):
        for u in range(3):
            if u==v: continue
            z=zone[(wt[zone,v]>.4)&(wt[zone,u]>.4)]
            if len(z)<40: continue
            z=rng.choice(z,min(len(z),5000),False); d=CC[z,u]-CC[z,v]; z=z[np.abs(d).max(1)<S.get('leadmax',42)]
            if len(z)<40: continue
            d=(CC[z,u]-CC[z,v])*(.5 if g_[0]!=HEAD else (0. if v==0 else 1.)); t_=gm[wt[gm,v]>.05]; e,i=cKDTree(p[z]).query(p[t_],k=min(40,len(z))); w=np.exp(-(e/14)**2)+1e-6; CC[t_,v]+=((d[i]*w[...,None]).sum(1)/w.sum(1,keepdims=True))*np.exp(-(e[:,:1]/S.get('lead',45))**2)
CC=np.clip(CC,0,255); w8=(wt+1e-4)**np.where(lb==HEAD,4,S.get('sharp',8))[:,None]; C=(CC*w8[...,None]).sum(1)/w8.sum(1,keepdims=True)
# places no picture shows: the colour of the nearest seen ones in the same row, plus the weave of a donor patch from the same cloth
tt=np.where(((lb==HEAD)|(lb==HAIR))&(q[:,1]<.45),np.clip((top-.12)/.18,0,1),np.clip((top-.3)/.2,0,1)); seen=top>.5; donor=S.get('donor',{}); views={'front':fill(fr,fr[...,3]>128),'back':Bk,'left':SP['left'],'face':fcf}
for g_ in sameg:
    m=np.isin(lb,g_); a=np.where(m&seen)[0]; b=np.where(m&(tt<1)&~under)[0]
    if len(b)<1 or len(a)<50: continue
    sc=np.array([1,2.2 if g_[0] in(TRUNK,ARM,LEG,PACK) else 1.2,1]); a_=rng.choice(a,min(len(a),40000),False); e,i=cKDTree(p[a_]*sc).query(p[b]*sc,k=24); w=1/(e+3)**2; F_=(C[a_][i]*w[...,None]).sum(1)/w.sum(1,keepdims=True)
    if g_[0]==HEAD and 'overhead' in S:   # the parting: the front picture's hair carried on backwards
        k=(np.clip((q[b,1]-.3)/.3,0,1)*(py[b]<hd['hw'][0][0]+45))[:,None]; T_=smp(fill(fr,fr[...,3]>128),px[b],(S['overhead'](px[b]-FX)+2+np.abs((pz[b]*.7)%28-14)).astype(np.float32)); F_=F_*(1-k)+T_*k
    dn=donor.get(g_[0],donor.get(TRUNK) if g_[0]==ARM else None)
    e_=rng.choice(len(b),min(len(b),9000),False); e,i=cKDTree(p[b[e_]]).query(p[b],k=min(48,len(e_))); w=np.exp(-(e/16)**2)+1e-9; F_=(F_[e_][i]*w[...,None]).sum(1)/w.sum(1,keepdims=True)
    if g_[0] in(TRUNK,ARM,PACK):   # the top of the shoulders: the front and back pictures carried on over the edge
        t0=S['trunk'][0]-15 if g_[0]!=PACK else S.get('packtop',0); k=np.clip((q[b,1]-.35)/.25,0,1)*(py[b]<S['armpit']-40)
        def over(im,m,x):
            m=m.copy(); m[:t0]=0; m&=LIK[g_[0]](im[...,:3].astype(np.float32),np.arange(len(m))[:,None]) if g_[0] in LIK else True; y_=m.argmax(0).astype(np.float32); y_=N.median_filter(y_,9); v=np.abs((pz[b]*.8)%28-14); xx=np.clip(x,2,im.shape[1]-3); return smp(fill(im,m),xx,y_[np.round(xx).astype(int)]+S.get('overoff',{}).get(g_[0],5)+v*(.4 if g_[0]==PACK else 1))
        fb_=np.clip((Z0-pz[b]-S.get('crest',-25))/16+.5,0,1)[:,None]; tf=over(fr,fr[...,3]>128,px[b]) if g_[0]!=PACK else None; tb=over(bk,bm,wb_-1-(px[b]-ab[1])); T_=tb if tf is None else tf*fb_+tb*(1-fb_); F_=F_*(1-k[:,None])+T_*k[:,None]; dn=None if k.mean()>.5 else dn
    if dn:
        vn,x0,y0,sz=dn; pa=views[vn][y0-30:y0+sz+30,x0-30:x0+sz+30]; hf=(pa-cv2.GaussianBlur(pa,(0,0),9))[30:-30,30:-30]; qa=np.abs(q[b]); ax_=qa.argmax(1); U=np.where(ax_==2,px[b],pz[b]); V=np.where(ax_==1,px[b],py[b]); mt=lambda c:np.abs((c%(2*sz-2))-(sz-1)); F_=F_+smp(hf.astype(np.float32),mt(U),mt(V))*.9
    C[b]=C[b]*tt[b,None]+F_*(1-tt[b,None])
if (lb==HAT).any(): m=(lb==HAT)&seen; k=np.where(under,1,(1-tt)*np.clip((-q[:,1]-.3)/.3,0,1)*(lb==HAT))[:,None]; C=C*(1-k)+np.median(C[m],0)*S.get('under',.5)*k
if S.get('visortop'): k=((lb==HAT)&(pz<S['visor']['z'][1]-8))*np.clip((q[:,1]-.35)/.3,0,1); k=(k*(1-tt))[:,None]; C=C*(1-k)+np.median(C[(lb==HAT)&seen],0)*1.04*k
for g_,(y0,y1,a0,a1) in S.get('plain',{}).items(): m=(lb==g_)&(py>y0)&(py<y1); C[m]=np.median(C[(lb==g_)&(py>a0)&(py<a1)&seen],0)+(C[m]-np.median(C[m],0))*.0   # one plain colour where the pictures show something else
print('unseen',round((~seen).mean(),3))
im=np.zeros((W,W,3),np.float32); im[hit]=C; i=N.distance_transform_edt(~hit,return_distances=False,return_indices=True); im=np.clip(im[i[0],i[1]],0,255)
# the game's light adds contrast: skin is evened out and lifted a little, the rest gets less contrast and colour
hy=np.zeros((W,W),np.float32); hy[hit]=py; hy=hy[i[0],i[1]]; hl=np.zeros((W,W),np.uint8); hl[hit]=lb; hl=hl[i[0],i[1]]; r_,g_,b_=[im[...,j] for j in range(3)]
skin=((r_>b_*1.28)&(r_>g_*1.1)&(r_>S.get('skinr',95))&(b_>25)&(((hl==HEAD)&(hy<chin+70))|((hl==HAND)|(hl==THUMB))*S.get('bare',0)>0)).astype(np.float32); skin=cv2.GaussianBlur(cv2.erode(skin,np.ones((3,3))),(0,0),1.5)[...,None]
sm=cv2.bilateralFilter(im,0,16,3); wide=cv2.GaussianBlur(im*skin,(0,0),24)/np.maximum(cv2.GaussianBlur(np.repeat(skin,3,2),(0,0),24),.02); sm=sm*S.get('even',.55)+im*(1-S.get('even',.55)); s2=sm*.86+wide*.14; lift=lambda c,g_:c*((np.clip(c.mean(2,keepdims=True),4,255)/255)**(g_-1)); s2=lift(np.clip(s2,0,255),S.get('sking',.86)); g0=im.mean(2,keepdims=True); c2=lift(np.clip(g0+(im-g0)*S.get('sat',.97),0,255),S.get('gam',.9)); im=c2*(1-skin)+s2*skin; im=im+(im-cv2.GaussianBlur(im,(0,0),1.1))*S.get('crisp',.45)
Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('atlas.png')
# a light index for far away: points are pulled together along edges that no colour seam crosses badly
def light(f,want):
    import heapq
    key=np.round(P,2); _,wid=np.unique(key,axis=0,return_inverse=True); wid=wid.ravel(); F=[list(t) for t in f]; m=wid.max()+1; Fs=[set() for _ in range(m)]; al=[True]*len(F)
    for i,t in enumerate(F): [Fs[wid[v]].add(i) for v in t]
    X=np.zeros((m,3)); X[wid]=P; sc=np.ones(m); Q=np.zeros((m,4,4)); hdw=np.where(1660-X[:,1]<chin,2.2,1.)
    for t in F:
        a,b,c=[X[wid[v]] for v in t]; k=np.cross(b-a,c-a); ar=np.linalg.norm(k)
        if ar<1e-9: continue
        k/=ar; e=np.r_[k,-k@a]; [Q.__setitem__(wid[v],Q[wid[v]]+np.outer(e,e)*ar) for v in t]
    ec={}
    def cost(a,b): x=np.r_[X[b],1]; return float(x@(Q[a]+Q[b])@x)*hdw[a]+np.sum((X[a]-X[b])**2)*.6
    H=[]; nb=lambda a:{wid[v] for i in Fs[a] for v in F[i]}-{a}
    for a in range(m):
        for b in nb(a): heapq.heappush(H,(cost(a,b),a,b))
    left=len(F); dead=set(); 
    while H and left>want:
        c,a,b=heapq.heappop(H)
        if a in dead or b in dead or b not in nb(a): continue
        c2=cost(a,b)
        if c2>c*1.001+1e-9: heapq.heappush(H,(c2,a,b)); continue
        mp={}
        for i in Fs[a]:
            t=F[i]; va=[v for v in t if wid[v]==a][0]
            for v in t:
                if wid[v]==b: mp[va]=v
        if any([v for v in F[i] if wid[v]==a][0] not in mp for i in Fs[a]): continue
        if len(nb(a)&nb(b))>2: continue
        bad=False
        for i in Fs[a]:
            t=F[i]; w=[wid[v] for v in t]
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
        dead.add(a); Q[b]+=Q[a]
        for x in nb(b): heapq.heappush(H,(cost(b,x),b,x)); heapq.heappush(H,(cost(x,b),x,b))
    return np.array([t for t in F if t])
f2=light(f,1500); K=np.load('skin.npz'); s=float(K['s']); q8=lambda a,t,k:np.clip(np.round(a*k),np.iinfo(t).min,np.iinfo(t).max).astype(t).tobytes()
H=np.zeros(32,np.float32); H[:24]=K['J'].ravel(); H[24]=P[:,1].max()*s; H[25]=K['ang']
o=struct.pack('<IIII',len(P),f.size,f2.size,32)+H.astype('<f4').tobytes()+q8(P*s,np.int16,16000)+q8(uv,np.uint16,65535)+f.astype(np.uint16).tobytes()+f2.astype(np.uint16).tobytes()+q8(n,np.int8,127)+K['b'].astype(np.uint8).tobytes()+K['w'][:,:2].astype(np.uint8).tobytes()
os.makedirs(OUT+'/img',exist_ok=True); b=OUT+'/fo_'+S['name']+'.bin'; w=OUT+'/img/fo_'+S['name']+'.webp'; open(b,'wb').write(o); Image.open('atlas.png').save(w,quality=S.get('q',80),method=6); print(S['name'],'points',len(P),'tri',len(f),'light',len(f2),'bytes',len(o),os.path.getsize(w),len(o)+os.path.getsize(w))
