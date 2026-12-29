# A car from the nine views on one sheet: side, front, back and top. Shape: outline from the side, width from the front, corners from above.
# python3 verktyg/bil_form.py verktyg/fordon/<name>.json   Needed: sheet, out, size, front_map, back_map. The rest is found by itself (printed) unless the settings give it.
import sys,struct,json,os; import numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd; from scipy.interpolate import interp1d
from skimage.measure import marching_cubes; import fast_simplification as fs
C=json.load(open(sys.argv[1])); L,WD,H=C['size']; RES=C.get('res',.016)
im=np.asarray(Image.open(C['sheet']).convert('RGBA')).astype(np.float32); al=im[...,3]>110
l,n=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start))
def view(i):
    s=bx[i]; y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6; q=np.zeros((y1-y0,x1-x0,4),np.float32); Y0,X0=max(0,y0),max(0,x0); p=im[Y0:y1,X0:x1]; q[Y0-y0:Y0-y0+p.shape[0],X0-x0:X0-x0+p.shape[1]]=p; m=q[...,3]>110
    k,_=nd.label(m); m=k==np.argmax(np.bincount(k[m])); return q,m
def fill(q,todo):
    for rgb,a in todo:
        k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.array([[x*8,y*8] for x,y in a],np.int32)],1.,cv2.LINE_AA,3); k=k[...,None]; q[...,:3]=q[...,:3]*(1-k)+np.array(rgb,np.float32)*k
as_poly=lambda a:a if hasattr(a[0],'__len__') else [[a[0],a[1]],[a[2],a[1]],[a[2],a[3]],[a[0],a[3]]]
def wipe(q,polys):
    if not polys: return q
    k=np.zeros(q.shape[:2],np.uint8)
    for a in polys: cv2.fillPoly(k,[np.array(as_poly(a),np.int32)],1)
    q=q.copy(); q[...,:3]=cv2.inpaint(np.clip(q[...,:3],0,255).astype(np.uint8),k,4,cv2.INPAINT_TELEA); return q
def copy(q,todo): # [dx,dy,polygon]: the polygon gets the picture found dx,dy away; ["flip",axis,polygon]: from the other half
    for dx,dy,a in todo or []:
        k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.array(as_poly(a),np.int32)],1.); k=cv2.GaussianBlur(k,(0,0),.8)[...,None]; h,w=q.shape[:2]; u,v=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32)); u,v=(2*dy-u,v) if dx=='flip' else (u+dx,v+dy); o=cv2.remap(q[...,:3],u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=q.copy(); q[...,:3]=q[...,:3]*(1-k)+o*k
    return q
S1,m1=view(2); S2,m2=view(6); F,mf=view(0); B,mb=view(4); T,mt=view(8); S2f=S2[:,::-1].copy(); m2f=m2[:,::-1]
def feet(m):
    b=np.where(m.any(0),m.shape[0]-1-np.argmax(m[::-1],0),0); g=b.max(); c=np.where(b>=g-3)[0]; mid=(c.min()+c.max())/2; a,z=c[c<mid],c[c>=mid]; x=np.where(m.any(0))[0]; return x.min(),(a.min()+a.max())/2,(z.min()+z.max())/2,x.max()+1,g+1
f1=feet(m1); f2=feet(m2f); px=L/(f1[3]-f1[0]); Z=lambda c:L/2-(c-f1[0])*px; zf,zb=Z(f1[1]),Z(f1[2]); off=lambda x,y:(float(np.interp(x,f1[:4],f2[:4])),y+f2[4]-f1[4])
# the mirror in the side picture: taken away, the game puts a real one there
W_=C.get('wipe',{}); fl=C.get('fill',{}); mi=C.get('mirror'); ws=list(W_.get('side',[]))
cp=C.get('copy',{}); c1=list(cp.get('side',[]))
if mi: a,b,c,d=mi[:4]; dx,dy=mi[4:] if len(mi)>4 else (c-a+2,0); c1.append([dx,dy,[[a+2,b],[c-2,b],[c,b+2],[c,d-2],[c-2,d],[a+2,d],[a,d-2],[a,b+2]]])
S1o=S1.copy(); S1=copy(S1,c1); S2f=copy(S2f,cp.get('side2',[[dx,dy,[off(*p) for p in as_poly(a)]] for dx,dy,a in c1])); T=copy(T,cp.get('top')); w2=W_.get('side2',[[off(*p) for p in as_poly(a)] for a in ws]); fill(S1,fl.get('side',[])); fill(F,fl.get('front',[])); fill(B,fl.get('back',[])); fill(S2f,fl.get('side2',[[c,[off(*p) for p in a]] for c,a in fl.get('side',[])]))
top0=np.where(m1.any(0),np.argmax(m1,0),0).astype(float); mo1=nd.binary_opening(np.pad(m1,20),np.ones((5,15)))[20:-20,20:-20]; top=np.where(mo1.any(0),np.argmax(mo1,0),top0).astype(float); g1=f1[4]; ys=C.get('roof_px') or float(top[f1[0]+10:f1[3]-10].min()); vy=H/(g1-ys); print('roof_px',ys,'height scale',round(vy/px,3),'wheels z',round(zf,3),round(zb,3),f1)
# ---- the wheel: the rim is the strongest bright-to-dark circle near the foot, the tyre goes from its middle to the ground
def rim(cx,g):
    I=nd.gaussian_filter(S1[...,:3].mean(2),.6); t=np.linspace(0,2*np.pi,96,endpoint=False); c,s=np.cos(t),np.sin(t); best=(-1e9,)
    ring=lambda x,y,r:nd.map_coordinates(I,[y+r*s-.5,x+r*c-.5],order=1)
    for r in np.arange(18,40,.5):
        for y in np.arange(g-r*1.62,g-r*1.22,1):
            for x in(cx-1.5,cx-.5,cx+.5,cx+1.5): d=ring(x,y,r-1.5)-ring(x,y,r+2); e=d.reshape(4,24).mean(1); q_=e.mean()+e.min(); best=max(best,(q_,x,y,r))
    return best[1:]
tx,ty_,rr_=rim(f1[1]+.5,g1); tr=g1-ty_; print('rim',tx,ty_,rr_,'tyre',tr); R=C.get('r') or round(float(tr*vy),3)
if 'wheel_px' in C: cx,cy,wx=C['wheel_px'][:3]; wy=C['wheel_px'][3] if len(C['wheel_px'])>3 else wx*px/vy
else: cx,cy=tx,ty_; wx=wy=(rr_+.7)/.635
print('wheel_px',np.round([cx,cy,wx,wy],1),'r',R)
# ---- outline from the side, without wheels, rails and light bar
cols=np.arange(f1[0],f1[3]); tp=(g1-top[cols])*vy
for a,b in C.get('cut_top',[]): k=(cols>=a)&(cols<=b); tp[k]=np.interp(cols[k],[a-1,b+1],[(g1-top[a-1])*vy,(g1-top[b+1])*vy])
if 'roofline' in C: r=np.array(C['roofline'],float); k=(cols>=r[0,0])&(cols<=r[-1,0]); tp[k]=(g1-interp1d(r[:,0],r[:,1],kind='quadratic' if len(r)>3 else 'linear')(cols[k]))*vy
tp=nd.gaussian_filter1d(tp,2.2,mode='nearest'); bot=np.where(m1.any(0),m1.shape[0]-1-np.argmax(m1[::-1],0),0)[cols].astype(float); bt=(g1-bot)*vy; zc=np.array([Z(c+.5) for c in cols]); w=(abs(zc-zf)<R*1.3)|(abs(zc-zb)<R*1.3); bt[w]=np.interp(cols[w],cols[~w],bt[~w]); bt=np.maximum(nd.gaussian_filter1d(bt,2.5,mode='nearest'),.17)
q=.005; gz=np.arange(-L/2-.2,L/2+.2,q); gy=np.arange(-.1,H+.4,q); tz=np.interp(gz,zc[::-1],tp[::-1]); bz=np.interp(gz,zc[::-1],bt[::-1]); inside=(gy[:,None]<tz)&(gy[:,None]>bz)&(abs(gz)<L/2-.004); inside=nd.gaussian_filter(inside.astype(float),3)>.5; sd=(nd.distance_transform_edt(inside)-nd.distance_transform_edt(~inside))*q
# ---- half width at each height (front), mirrors taken off
def mirrors(m,name): # rows where the outline sticks out past what comes below it
    if name in C: return C[name]
    w=np.array([np.where(r)[0].max()-np.where(r)[0].min()+1 if r.any() else 0 for r in m],float)/2; h=len(w); mid=int(h*.5); low=np.minimum.accumulate(w[:mid][::-1])[::-1]; k=np.where(w[:mid]>low+2.5)[0]; k=k[k>h*.12]; r=[int(k.min())-1,int(k.max())+1]; print(name,r); return r
def half(m,my):
    y=np.arange(m.shape[0]); x0=np.array([np.where(r)[0].min() if r.any() else -1 for r in m],float); x1=np.array([np.where(r)[0].max()+1 if r.any() else -1 for r in m],float); k=(y>=my[0])&(y<=my[1])
    for x in(x0,x1): x[k]=np.interp(y[k],[my[0]-1,my[1]+1],[x[my[0]-1],x[my[1]+1]])
    u=np.arange(m.shape[1])[None]; return m&(~k[:,None]|((u>=x0[:,None]+1)&(u<x1[:,None]-1))),x0,x1
my=mirrors(mf,'mirror_y'); mfc,x0,x1=half(mf,my); wf=np.where(x0>=0,(x1-x0)/2,0); y=np.arange(mf.shape[0]); gf=np.where(mf.any(1))[0].max()+1; fm=np.array(C['front_map'],float); fr=int(C.get('roof_f',fm[0,0])); vf=H/(gf-fr); body=(y>my[1])&(y<gf); wm=np.percentile(wf[body],97); hy=(g1-np.interp(y+.5,fm[:,0],fm[:,1]))*vy; hy[y<fm[0,0]]=H+(fm[0,0]-y[y<fm[0,0]])*vf; o=np.argsort(hy); wr=wf[fr+3:fr+14].min()/wm; Fw=interp1d(hy[o],nd.gaussian_filter1d(np.maximum(wf[o]/wm,.0),2.),bounds_error=False,fill_value=(1,wr)); r_=int(gf-.55/vf); mid=(x0[r_]+x1[r_])/2
hw=Fw(gy); hw[gy>H-.02]=0; hw=np.maximum.accumulate(hw[::-1])[::-1]; hw[gy<.75]=1; hw=np.maximum(hw,C.get('roof_w',.6)); hw=nd.gaussian_filter1d(hw,5)
# ---- outline from above
tc=np.where(mt.any(0))[0]; t0,t1=tc.min(),tc.max()+1; mo=nd.binary_opening(np.pad(mt,20),np.ones((60,9)))[20:-20,20:-20]; 
tw=mo.sum(0)[t0:t1]/2.; tw=nd.gaussian_filter1d(tw,2); ty=np.where(mo[:,(t0+t1)//2])[0]; tmid=(ty.min()+ty.max()+1)/2; tm=np.percentile(tw,96); zt=L/2-(np.arange(t0,t1)-t0+.5)*L/(t1-t0); P=np.clip(interp1d(zt[::-1],tw[::-1]/tm,bounds_error=False,fill_value=(tw[-1]/tm,tw[0]/tm))(gz),0,1); mtc=mt&(abs(np.arange(mt.shape[0])+.5-tmid)[:,None]<=np.maximum(nd.uniform_filter1d(nd.grey_opening(np.pad(mo.sum(0)/2.,40,mode='edge'),size=70),9)[40:-40],8)+2)
E_=.5; G=np.interp(np.clip(gz,-L/2+E_,L/2-E_),gz,nd.gaussian_filter1d(nd.grey_opening(P,size=120),16)); G=np.clip(G,.9,1)
def rec(sgn):
    u=np.linspace(0,1,60); s=np.arange(0,E_+.2,.005); p=np.array([np.interp(sgn*(L/2-a),gz,P)/np.interp(sgn*(L/2-E_),gz,P) for a in s]); p=np.maximum.accumulate(p); return u,nd.gaussian_filter1d(np.array([s[min(np.searchsorted(p,k),len(s)-1)] for k in u]),2)
uf,rf=rec(1); ub,rb=rec(-1); rf-=rf[0]; rb-=rb[0]; print('corners front',rf[[30,45,54,59]].round(2),'back',rb[[30,45,54,59]].round(2)); CF,CB,CT=(C.get('corner',[])+[.42,.3,.12][len(C.get('corner',[])):])
X=np.arange(-WD/2-.08,WD/2+.081,RES); Y=np.arange(.08,H+.12,RES); ZZ=np.arange(-L/2-.08,L/2+.081,RES)
def field(x,y,z):
    W=np.interp(y,gy,hw)*np.interp(z,gz,G)*WD/2; u=np.clip(abs(x)/W,0,1); cf=np.minimum(np.interp(u,uf,rf),CF)*np.clip((z-.0)/(L/2-.1),0,1)**1.5; cb=np.minimum(np.interp(u,ub,rb),CB+(CT-CB)*np.clip((y/H-.5)/.12,0,1))*np.clip((-z-.6)/(L/2-.7),0,1)**1.2; ze=z+cf-cb; ye=y+C.get('crown',.035)*u**2.5*np.clip((y-.55)*3,0,1)
    a=nd.map_coordinates(sd,[(ye-gy[0])/q,(ze-gz[0])/q],order=1,mode='nearest'); b=(W-abs(x))*.93; k=.07; h=np.clip(k-abs(a-b),0,None)/k; d=np.minimum(a,b)-h*h*k*.25
    for c in(zf,zb): r=R*1.09; e=np.sqrt((y-R*.985)**2+(z-c)**2)-r; e=np.maximum(e,(WD/2-.36)-abs(x)); d=np.minimum(d,e)
    return d
XX=np.meshgrid(X,Y,ZZ,indexing='ij'); D=nd.gaussian_filter(field(*XX),.6); V,Fc,_,_=marching_cubes(D,0,spacing=(RES,)*3); V=V+[X[0],Y[0],ZZ[0]]; N0=len(Fc); V,Fc=fs.simplify(V.astype(np.float32),Fc.astype(np.int32),1-C.get('tri',11000)/N0,agg=3)
def nrm(p,e=.012): g=np.stack([field(*(p+np.eye(3)[i]*e).T)-field(*(p-np.eye(3)[i]*e).T) for i in range(3)],1); return -g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
Nn=nrm(V); fn=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]); s=np.einsum('ij,ij->i',fn,Nn[Fc].sum(1)); Fc=Fc[:,::-1] if (s<0).mean()>.5 else Fc
arch=np.zeros(len(V),bool)
for c in(zf,zb): arch|=(np.hypot(V[:,1]-R*.985,V[:,2]-c)<R*1.09+.004)
# ---- roof rails: a tube along the line in the side picture, with feet; painted by the same pictures
hv=H+C.get('over',.05)
def tube(p,rad,sides=6):
    p=np.array(p,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); a=np.array([1.,0,0]); v=[];n=[];f=[]; m=len(p)
    for i in range(m):
        b=np.cross(t[i],a); b/=np.linalg.norm(b)
        for j in range(sides): c=2*np.pi*j/sides; d=a*np.cos(c)+b*np.sin(c); v.append(p[i]+d*rad*np.array([1.25,1,1])); n.append(d)
    for i in range(m-1):
        for j in range(sides): k=i*sides+j; e=i*sides+(j+1)%sides; f+=[[k,e,k+sides],[e,e+sides,k+sides]]
    v,n,f=np.array(v),np.array(n),np.array(f); s=np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f].sum(1)); f[s<0]=f[s<0][:,::-1]; return v,n,f
if 'rail' in C:
    ra=C['rail']; p=np.array(ra['side'],float); hv=H+max(.05,ra.get('over',(ys-p[:,1].min())*vy+.03)); s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.linspace(0,s[-1],ra.get('n',22)); c=nd.gaussian_filter1d(np.interp(u,s,p[:,0]),.6,mode='nearest'); r=nd.gaussian_filter1d(np.interp(u,s,p[:,1]),.6,mode='nearest'); rad=ra.get('r',.017)
    for sg in(1,-1):
        P3=[[sg*(ra['x']*np.interp(Z(a),gz,G)),(g1-b)*vy,Z(a)] for a,b in zip(c,r)]; parts=[tube(P3,rad)]
        for a,wd_ in ra.get('posts',[]): yt=(g1-np.interp(a,c,r))*vy; x=sg*ra['x']; v,nn,f=tube([[x,yt-.11,Z(a)],[x,yt-.02,Z(a)],[x,yt,Z(a)]],1); v=(v-[x,0,Z(a)])*[.016,1,wd_*px/2]+[x,0,Z(a)]; parts.append((v,nn,f))
        for v,nn,f in parts: Fc=np.r_[Fc,f+len(V)]; V=np.r_[V,v]; Nn=np.r_[Nn,nn]; arch=np.r_[arch,np.zeros(len(v),bool)]
print('points',len(V),'triangles',len(Fc),'hv',round(hv,3))
# ---- picture sheet: each view at a fixed scale, holes and outside filled with the nearest colour
SC=C.get('ppm',200)
def paste(q,m,mapx,mapy,wm_,hm_,er=2):
    q=q.copy(); m=nd.binary_erosion(m,iterations=er); i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); q=q[...,:3][i[0],i[1]]; w_,h_=int(wm_*SC),int(hm_*SC); u,v=np.meshgrid((np.arange(w_)+.5)/SC,(np.arange(h_)+.5)/SC); x,y=mapx(u).astype(np.float32),mapy(v).astype(np.float32); o=cv2.remap(q,x-.5,y-.5,cv2.INTER_LANCZOS4 if SC>150 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); b=cv2.GaussianBlur(o,(0,0),1.6*SC/200); return np.clip(o+(o-b)*C.get('sharp',.55),0,255)
s1=[f1[0],f1[1],f1[2],f1[3]]; s2=[f2[0],f2[1],f2[2],f2[3]]; W2=S2f.shape[1]
sx=lambda s:(lambda u:np.interp(u,[0,L/2-zf,L/2-zb,L],s)); A=paste(wipe(S1,ws),m1,sx(s1),lambda v:g1-(hv-v)/vy,L,hv,1 if 'rail' in C else 2); v2=H/(f2[4]-(ys+f2[4]-g1)); Bb=paste(wipe(S2f,w2),m2f,sx(s2),lambda v:f2[4]-(hv-v)/v2,L,hv,1 if 'rail' in C else 2)
sf=wm/(WD/2)*C.get('front_x',round(float(1/np.interp(L/2-.3,gz,G)),3)); FF=paste(wipe(copy(F,cp.get('front')),W_.get('front')),mfc,lambda u:mid+(u-WD/2)*sf,lambda v:np.interp(g1-(hv-v)/vy,fm[:,1],fm[:,0]),WD,hv)
bk=np.array(C['back_map'],float); gb=np.where(mb.any(1))[0].max()+1; mbc,b0,b1=half(mb,mirrors(mb,'mirror_b')); r_=int(gb-.55/vf); bm=(b0[r_]+b1[r_])/2; BB=paste(wipe(copy(B,cp.get('back')),W_.get('back')),mbc,lambda u:bm+(u-WD/2)*(b1[r_]-b0[r_])/WD*C.get('back_x',round(float(1/np.interp(.3-L/2,gz,G)),3)),lambda v:np.interp(g1-(hv-v)/vy,bk[:,1],bk[:,0]),WD,hv)
tmp=np.array([[t0,f1[0]]]+C.get('top_map',[])+[[t1,f1[3]]],float); TT=paste(wipe(T,W_.get('top')),mtc,lambda u:np.interp(f1[0]+u/px,tmp[:,1],tmp[:,0]),lambda v:tmid+(v-WD/2)*tm/(WD/2),L,WD)
hS,hT=A.shape[0],TT.shape[0]; wL,wF=A.shape[1],FF.shape[1]; O=np.zeros((hS*2+hT,wL+wF,3),np.float32); O[:hS,:wL]=A; O[hS:hS*2,:wL]=Bb; O[hS*2:,:wL]=TT; O[:hS,wL:]=FF; O[hS:hS*2,wL:]=BB
k=min(hT,wF); u,v=np.meshgrid((np.arange(k)+.5)/k*2-1,(np.arange(k)+.5)/k*2-1); O[hS*2:hS*2+k,wL:wL+k]=cv2.remap(cv2.GaussianBlur(S1o[...,:3],(0,0),.4),(cx+u*wx-.5).astype(np.float32),(cy+v*wy-.5).astype(np.float32),cv2.INTER_CUBIC)
if C.get('hub',1): h=np.hypot(u,v); d=O[hS*2:hS*2+k,wL:wL+k]; e=np.clip((.085-h)/.02,0,1)[...,None]; ring=d[(h>.08)&(h<.12)].mean(0); d[:]=d*(1-e)+ring*.9*e   # no emblem in the hub
O=np.clip(O,0,255).astype(np.uint8)
if C.get('png'): Image.fromarray(O).save(C['out']+'.png')
bin_,pic_=(C['out']+'.bin',C['out']+'.webp') if 'src' not in C else (C['src']+'/hd_'+C['out']+'.bin',C['src']+'/img/hd_'+C['out']+'.webp'); Image.fromarray(O).save(pic_,quality=C.get('quality',88),method=6)
mz,mh=(Z((mi[0]+mi[2])/2),(g1-(mi[1]+mi[3])/2)*vy) if mi else (0,0)   # two spare numbers in the head: where the mirrors sit along the car and how high
hd=struct.pack('<2I12f',len(V),len(Fc),L,WD,H,hv,zf,zb,R,O.shape[1]/SC,O.shape[0]/SC,k/SC,mz,mh); open(bin_,'wb').write(hd+(V*8000).round().astype('<i2').tobytes()+np.c_[(Nn*127).round().astype('i1'),arch.astype('i1')].tobytes()+Fc.astype('<u2').tobytes())
for nm in('front','back'):
    if nm in C.get('plate',{}): a=np.array(C['plate'][nm],float); mp=fm if nm=='front' else bk; Yp=[(g1-np.interp(a[i],mp[:,0],mp[:,1]))*vy for i in(3,1)]; print('plate',nm,'width',round((a[2]-a[0])/sf if nm=='front' else (a[2]-a[0])*WD/(b1[r_]-b0[r_]),3),'height from',np.round(Yp,3))
print('picture',O.shape,'kB',os.path.getsize(bin_)//1024,os.path.getsize(pic_)//1024,'mirror z,y',round(mz,2),round(mh,2))
