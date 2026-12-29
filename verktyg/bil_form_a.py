# A car from the nine views on one sheet: side, front, back and top. Shape: outline from the side, width from the front, corners from above.
import sys,struct,json; import numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd; from scipy.interpolate import interp1d
from skimage.measure import marching_cubes; import fast_simplification as fs
C=json.load(open(sys.argv[1])); L,WD,H=C['size']; RES=.016
im=np.asarray(Image.open(C['sheet']).convert('RGBA')).astype(np.float32); al=im[...,3]>110
l,n=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start))
def view(i):
    s=bx[i]; y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6; q=np.zeros((y1-y0,x1-x0,4),np.float32); Y0,X0=max(0,y0),max(0,x0); p=im[Y0:y1,X0:x1]; q[Y0-y0:Y0-y0+p.shape[0],X0-x0:X0-x0+p.shape[1]]=p; m=q[...,3]>110
    k,_=nd.label(m); m=k==np.argmax(np.bincount(k[m])); return q,m
def fill(q,todo):
    for rgb,a in todo:
        k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.array([[x*8,y*8] for x,y in a],np.int32)],1.,cv2.LINE_AA,3); k=k[...,None]; q[...,:3]=q[...,:3]*(1-k)+np.array(rgb,np.float32)*k
S1,m1=view(2); S2,m2=view(6); F,mf=view(0); B,mb=view(4); T,mt=view(8); S2f=S2[:,::-1].copy(); fill(S1,C.get('fill',{}).get('side',[])); fill(S2f,C.get('fill',{}).get('side2',[])); m2f=m2[:,::-1]
# "smear": boxes [x0, y0, x1, y1] where the drawn mirror is replaced by what is left and right of it, row by row
def smear(q,boxes):
    for x0,y0,x1,y1 in boxes: a=np.median(q[y0:y1,x0-4:x0,:3],1)[:,None]; b=np.median(q[y0:y1,x1:x1+4,:3],1)[:,None]; t=np.clip((np.arange(x1-x0)/(x1-x0)-.1)/.35,0,1)[None,:,None]; q[y0:y1,x0:x1,:3]=a*(1-t)+b*t
smear(S1,C.get('smear',{}).get('side',[])); smear(S2f,C.get('smear',{}).get('side2',[]))
def feet(m):
    b=np.where(m.any(0),m.shape[0]-1-np.argmax(m[::-1],0),0); g=b.max(); c=np.where(b>=g-3)[0]; mid=(c.min()+c.max())/2; a,z=c[c<mid],c[c>=mid]; x=np.where(m.any(0))[0]; return x.min(),(a.min()+a.max())/2,(z.min()+z.max())/2,x.max()+1,g+1
f1=feet(m1); f2=feet(m2f); px=L/(f1[3]-f1[0]); Z=lambda c:L/2-(c-f1[0])*px; zf,zb=Z(f1[1]),Z(f1[2]); print('hjul',round(zf,3),round(zb,3),'px',round(px*1000,2),f1,f2)
top=np.where(m1.any(0),np.argmax(m1,0),0).astype(float); ys=C['roof_px']; g1=f1[4]; vy=H/(g1-ys); print('höjdskala',vy/px)
# ---- outline from the side, without wheels, rails and light bar
cols=np.arange(f1[0],f1[3]); tp=(g1-top[cols])*vy; 
for a,b in C['cut_top']: k=(cols>=a)&(cols<=b); e=[a-1,b+1]; tp[k]=np.interp(cols[k],e,[(g1-C['top'].get(str(q),top[q]))*vy if False else (g1-top[q])*vy for q in e])
if 'roofline' in C: r=np.array(C['roofline'],float); k=(cols>=r[0,0])&(cols<=r[-1,0]); tp[k]=(g1-interp1d(r[:,0],r[:,1],kind='quadratic')(cols[k]))*vy
tp=nd.gaussian_filter1d(tp,2.2,mode='nearest'); bot=np.where(m1.any(0),m1.shape[0]-1-np.argmax(m1[::-1],0),0)[cols].astype(float); R=C['r']; bt=(g1-bot)*vy; zc=np.array([Z(c+.5) for c in cols]); w=(abs(zc-zf)<R*1.3)|(abs(zc-zb)<R*1.3); bt[w]=np.interp(cols[w],cols[~w],bt[~w]); bt=np.maximum(nd.gaussian_filter1d(bt,2.5,mode='nearest'),.17)
q=.005; gz=np.arange(-L/2-.2,L/2+.2,q); gy=np.arange(-.1,H+.4,q); tz=np.interp(gz,zc[::-1],tp[::-1]); bz=np.interp(gz,zc[::-1],bt[::-1]); inside=(gy[:,None]<tz)&(gy[:,None]>bz)&(abs(gz)<L/2-.004); inside=nd.gaussian_filter(inside.astype(float),3)>.5; sd=(nd.distance_transform_edt(inside)-nd.distance_transform_edt(~inside))*q
# ---- half width at each height (front), mirrors taken off
y=np.arange(mf.shape[0]); xs=np.where(mf.any(0))[0]; gf=np.where(mf.any(1))[0].max()+1; wf=np.array([r.sum() if r.any() else 0 for r in mf],float)/2; my0,my1=C['mirror_y']; k=(y>=my0)&(y<=my1); wf[k]=np.interp(y[k],[my0-1,my1+1],[wf[my0-1],wf[my1+1]]); vf=H/(gf-C['roof_f']); body=(y>my1)&(y<gf); wm=np.percentile(wf[body],97); fm=np.array(C['front_map'],float); hy=(g1-np.interp(y+.5,fm[:,0],fm[:,1]))*vy; hy[y<fm[0,0]]=H+(fm[0,0]-y[y<fm[0,0]])*vf; o=np.argsort(hy); Fw=interp1d(hy[o],nd.gaussian_filter1d(np.maximum(wf[o]/wm,.0),2.),bounds_error=False,fill_value=(1,wf[C['roof_f']+3]/wm)); mid=(np.where(mf[int(gf-.55/vf)])[0].min()+np.where(mf[int(gf-.55/vf)])[0].max()+1)/2
hw=np.maximum.accumulate(Fw(gy)[::-1])[::-1]; hw[gy<.75]=1; hw=np.maximum(hw,C.get('roof_w',.6)); hw=nd.gaussian_filter1d(hw,5)
# ---- outline from above
tc=np.where(mt.any(0))[0]; t0,t1=tc.min(),tc.max()+1; mo=nd.binary_opening(np.pad(mt,20),np.ones((60,9)))[20:-20,20:-20]; tw=mo.sum(0)[t0:t1]/2.; tw=nd.gaussian_filter1d(tw,2); ty=np.where(mo[:,(t0+t1)//2])[0]; tmid=(ty.min()+ty.max()+1)/2; tm=np.percentile(tw,96); zt=L/2-(np.arange(t0,t1)-t0+.5)*L/(t1-t0); P=np.clip(interp1d(zt[::-1],tw[::-1]/tm,bounds_error=False,fill_value=(tw[-1]/tm,tw[0]/tm))(gz),0,1)
E_=.5; G=np.interp(np.clip(gz,-L/2+E_,L/2-E_),gz,nd.gaussian_filter1d(nd.grey_opening(P,size=120),16)); G=np.clip(G,.9,1)
def rec(sgn):
    u=np.linspace(0,1,60); s=np.arange(0,E_,.005); p=np.array([np.interp(sgn*(L/2-a),gz,P)/np.interp(sgn*(L/2-E_),gz,P) for a in s]); p=np.maximum.accumulate(p); return u,nd.gaussian_filter1d(np.array([s[min(np.searchsorted(p,k),len(s)-1)] for k in u]),2)
uf,rf=rec(1); ub,rb=rec(-1); rf-=rf[0]; rb-=rb[0]; print('hörn fram',rf[[30,45,54,59]].round(2),'bak',rb[[30,45,54,59]].round(2))
X=np.arange(-WD/2-.08,WD/2+.081,RES); Y=np.arange(.08,H+.12,RES); ZZ=np.arange(-L/2-.08,L/2+.081,RES)
def field(x,y,z):
    h_=np.interp(y,gy,hw)
    if 'deck' in C: h_=np.maximum(h_,C['deck'][1]*np.clip((C['deck'][0]-z)/.06,0,1))   # behind this z the body is full width all the way up: pick-ups
    W=h_*np.interp(z,gz,G)*WD/2; u=np.clip(abs(x)/W,0,1); cf=np.minimum(np.interp(u,uf,rf),.42)*np.clip((z-.0)/(L/2-.1),0,1)**1.5; cb=np.minimum(np.interp(u,ub,rb),.3)*np.clip((-z-.6)/(L/2-.7),0,1)**1.2; ze=z+cf-cb; ye=y+.035*u**2.5*np.clip((y-.55)*3,0,1)
    a=nd.map_coordinates(sd,[(ye-gy[0])/q,(ze-gz[0])/q],order=1,mode='nearest'); b=(W-abs(x))*.93; k=.07; h=np.clip(k-abs(a-b),0,None)/k; d=np.minimum(a,b)-h*h*k*.25
    for c in(zf,zb): r=R*1.09; e=np.sqrt((y-R*.985)**2+(z-c)**2)-r; e=np.maximum(e,(WD/2-.36)-abs(x)); d=np.minimum(d,e)
    if 'bed' in C: z0,z1,fl,wl=C['bed']; e=np.maximum(np.maximum(z-z0,z1-z),np.maximum(abs(x)-(WD/2*C['deck'][1]-wl),fl-y)); d=np.minimum(d,e)   # an open flatbed: from z0 back to z1, floor height, thickness of the sides
    return d
XX=np.meshgrid(X,Y,ZZ,indexing='ij'); D=field(*XX); V,Fc,_,_=marching_cubes(D,0,spacing=(RES,)*3); V=V+[X[0],Y[0],ZZ[0]]; N0=len(Fc); V,Fc=fs.simplify(V.astype(np.float32),Fc.astype(np.int32),1-C.get('tri',11000)/N0,agg=3); 
def nrm(p,e=.012): g=np.stack([field(*(p+np.eye(3)[i]*e).T)-field(*(p-np.eye(3)[i]*e).T) for i in range(3)],1); return -g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
Nn=nrm(V); fn=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]); s=np.einsum('ij,ij->i',fn,Nn[Fc].sum(1)); Fc[s<0]=Fc[s<0][:,::-1] if (s<0).mean()>.5 else Fc[s<0]
arch=np.zeros(len(V),bool)
for c in(zf,zb): arch|=(np.hypot(V[:,1]-R*.985,V[:,2]-c)<R*1.09+.004)
print(len(V),len(Fc)); 
# ---- picture sheet: each view at a fixed scale, holes and outside filled with the nearest colour
SC=C.get('ppm',200)
def paste(q,m,mapx,mapy,wm_,hm_):
    q=q.copy(); m=nd.binary_erosion(m,iterations=2); i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); q=q[...,:3][i[0],i[1]]; w_,h_=int(wm_*SC),int(hm_*SC); u,v=np.meshgrid((np.arange(w_)+.5)/SC,(np.arange(h_)+.5)/SC); o=cv2.remap(q,mapx(u).astype(np.float32)-.5,mapy(v).astype(np.float32)-.5,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE); b=cv2.GaussianBlur(o,(0,0),1.6); return np.clip(o+(o-b)*.55,0,255)
def wipe(q,rects):
    if not rects: return q
    k=np.zeros(q.shape[:2],np.uint8)
    for a in rects: cv2.fillPoly(k,[np.array(a,np.int32)],1)
    q=q.copy(); q[...,:3]=cv2.inpaint(np.clip(q[...,:3],0,255).astype(np.uint8),k,4,cv2.INPAINT_TELEA); return q
s1=[f1[0],f1[1],f1[2],f1[3]]; s2=[f2[0],f2[1],f2[2],f2[3]]; hv=H+.05
sx=lambda s:(lambda u:np.interp(u,[0,L/2-zf,L/2-zb,L],s)); W2=S2f.shape[1]; A=paste(wipe(S1,C['wipe'].get('side')),m1,sx(s1),lambda v:g1-(hv-v)/vy,L,hv); v2=H/(f2[4]-(ys+f2[4]-g1)); Bb=paste(wipe(S2f,C['wipe'].get('side2')),m2f,sx(s2),lambda v:f2[4]-(hv-v)/v2,L,hv)
sf=wm/(WD/2); FF=paste(wipe(F,C['wipe'].get('front')),mf,lambda u:mid+(u-WD/2)*sf,lambda v:np.interp(g1-(hv-v)/vy,fm[:,1],fm[:,0]),WD,hv); bk=np.array(C['back_map'],float); gb=np.where(mb.any(1))[0].max()+1; rb_=np.where(mb[int(gb-.55/vf)])[0]; bm=(rb_.min()+rb_.max()+1)/2; BB=paste(wipe(B,C['wipe'].get('back')),mb,lambda u:bm+(u-WD/2)*(rb_.max()+1-rb_.min())/WD,lambda v:np.interp(g1-(hv-v)/vy,bk[:,1],bk[:,0]),WD,hv)
TT=paste(wipe(T,C['wipe'].get('top')),mt,lambda u:t0+u*(t1-t0)/L,lambda v:tmid+(v-WD/2)*tm/(WD/2),L,WD)
hS,hT=A.shape[0],TT.shape[0]; wL,wF=A.shape[1],FF.shape[1]; O=np.zeros((hS*2+hT,wL+wF,3),np.float32); O[:hS,:wL]=A; O[hS:hS*2,:wL]=Bb; O[hS*2:,:wL]=TT; O[:hS,wL:]=FF; O[hS:hS*2,wL:]=BB
# the wheel, from the side picture
cx,cy,rr=C['wheel_px']; k=min(hT,wF); u,v=np.meshgrid((np.arange(k)+.5)/k*2-1,(np.arange(k)+.5)/k*2-1); O[hS*2:hS*2+k,wL:wL+k]=cv2.remap(S1[...,:3],(cx+u*rr-.5).astype(np.float32),(cy+v*rr*px/vy-.5).astype(np.float32),cv2.INTER_LANCZOS4); O=np.clip(O,0,255).astype(np.uint8); Image.fromarray(O).save(C['out']+'.png'); Image.fromarray(O).save(C['out']+'.webp',quality=C.get('q',88),method=6)
print('ark',O.shape)
hd=struct.pack('<2I12f',len(V),len(Fc),L,WD,H,hv,zf,zb,R,O.shape[1]/SC,O.shape[0]/SC,k/SC,0,0); open(C['out']+'.bin','wb').write(hd+(V*8000).round().astype('<i2').tobytes()+np.c_[(Nn*127).round().astype('i1'),arch.astype('i1')].tobytes()+Fc.astype('<u2').tobytes())
import os; print(os.path.getsize(C['out']+'.bin'),os.path.getsize(C['out']+'.webp'))
