# A car from the nine views on one sheet: side, front, back and top. Shape: outline from the side, width from the front, corners from above.
# The tool finds by itself: roof line (without aerials), roof rows, wheels, tyre size, mirrors in the front view, height and width in metres from the length. What it cannot know is in the json:
#  L length in metres; lampF/lampB = rows [front top, front bottom, side top, side bottom, px of the outer edge in the front/back view, px of the inner end in the side view]
#  glassF/glassB = [row top, row base in the front/back view, column top, column base seen from above(, side row of the base)]; pairF/pairB = more [front row, side row]; mirror = outline in the side view + slope of the waist line; rails = roof line under roof rails; emblem = [[view, x, y, r]]; deck = [z, width] full width behind z (pick-ups); bed = [z0, z1, floor, thickness] open flatbed
#  lampT = outline of the upper headlamp in the top view (the other is mirrored): taken away there; wipe = {view: [polygons]} filled from their edges
#  rail = real roof rails: {x: row in the top view, a, b: first and last column in the side view, h: height of the bar over the roof in m, rgb, feet: columns of feet between the ends, r: [half width, half height], solid: 1 = no gap under it, e: length of the sloping ends in m}; give `rails` too, the roof line under them
#  grille = the front made neutral: {skin: [[polygon, [[row, x, y], ...]]] = painted over with the colours found at x, y; bars: [[x0, x1, y0, y1, inset below, slats]] = plain dark openings; plate: [x0, y0, x1, y1] = kept as it is}
import sys,struct,json,os; import numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd; from scipy.interpolate import interp1d
from skimage.measure import marching_cubes; import fast_simplification as fs
C=json.load(open(sys.argv[1])); C['sheet']=os.path.join(os.environ.get('ARK',os.path.dirname(C['sheet'])),os.path.basename(C['sheet'])); RES=.016; SC=C.get('ppm',140); OUT=C['out']
im=np.asarray(Image.open(C['sheet']).convert('RGBA')).astype(np.float32); al=im[...,3]>110
l,n=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start))
def view(i):
    s=bx[i]; y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6; q=np.zeros((y1-y0,x1-x0,4),np.float32); Y0,X0=max(0,y0),max(0,x0); p=im[Y0:y1,X0:x1]; q[Y0-y0:Y0-y0+p.shape[0],X0-x0:X0-x0+p.shape[1]]=p; m=q[...,3]>110
    k,_=nd.label(m); m=k==np.argmax(np.bincount(k[m])); return q,m
S1,m1=view(2); S2,m2=view(6); F,mf=view(0); B,mb=view(4); T,mt=view(8); S2f=S2[:,::-1].copy(); m2f=m2[:,::-1]
G_=cv2.GaussianBlur
def feet(m):
    b=np.where(m.any(0),m.shape[0]-1-np.argmax(m[::-1],0),0); g=b.max(); c=np.where(b>=g-3)[0]; mid=(c.min()+c.max())/2; a,z=c[c<mid],c[c>=mid]; x=np.where(m.any(0))[0]; return x.min(),(a.min()+a.max())/2,(z.min()+z.max())/2,x.max()+1,g+1
def edge(q,m): # upper outline with parts of pixels
    t=np.argmax(m,0); a=np.clip(q[...,3]/255,0,1); c=np.arange(m.shape[1]); return np.where(m.any(0),t+1-a[t,c]-a[np.maximum(t-1,0),c],0.)
def tyre(m,c0,g): # circle through the lower edge of the tyre
    b=m.shape[0]-np.argmax(m[::-1],0).astype(float); c=np.arange(int(c0)-26,int(c0)+27); A=np.c_[2*(c+.5),2*b[c],np.ones(len(c))]; s=np.linalg.lstsq(A,(c+.5)**2+b[c]**2,rcond=None)[0]; return s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)
f1=feet(m1); f2=feet(m2f); W1=[tyre(m1,c,f1[4]) for c in f1[1:3]]; g1=f1[4]; rp=(g1-(W1[0][1]+W1[1][1])/2); s1=[f1[0],W1[0][0],W1[1][0],f1[3]]; W2_=[tyre(m2f,c,f2[4]) for c in f2[1:3]]; s2=[f2[0],W2_[0][0],W2_[1][0],f2[3]]
top=edge(S1,m1); cols=np.arange(f1[0],f1[3]); tr=top[cols]; tr=nd.grey_closing(np.pad(tr,40,mode='edge'),size=33)[40:-40]; k=(cols<f1[0]+60)|(cols>f1[3]-60); tr[k]=top[cols][k]
for a in C.get('aerial',[]): k=(cols>=a[0])&(cols<=a[1]); tr[k]=np.interp(cols[k],[a[0]-1,a[1]+1],[tr[a[0]-1-cols[0]],tr[a[1]+1-cols[0]]])
if 'rails' in C: r=np.array(C['rails'],float); k=(cols>=r[0,0])&(cols<=r[-1,0]); tr[k]=interp1d(r[:,0],r[:,1],kind='quadratic')(cols[k])
if 'rails' in C: # what stands over the roof line (rails) is no part of the pictures of the body
    for c,t in zip(cols[k],tr[k]): m1[:int(t+1),c]=0; c2=int(np.interp(c,s1,s2)); m2f[:int(t+1+f2[4]-g1),c2:c2+2]=0
ys=C.get('roof_px',float(tr.min())); xF=np.where(mf[:-60].any(0))[0]; 
def roofrow(q,m): t=edge(q,m); x=np.where(m[m.shape[0]//2])[0]; a,b=x.min(),x.max(); mid=(a+b)/2; w=b-a; c=np.r_[int(mid-.17*w):int(mid-.1*w),int(mid+.1*w):int(mid+.17*w)]; return float(np.median(t[c]))
rF=C.get('roof_f') or roofrow(F,mf); rB=C.get('roof_b') or roofrow(B,mb)
# ---- mirrors in the front view: where the outline jumps out and in again
y=np.arange(mf.shape[0]); wf=np.array([r.sum() if r.any() else 0 for r in mf],float)/2; gf=np.where(mf.any(1))[0].max()+1; gb=np.where(mb.any(1))[0].max()+1; H0=gf-rF
def mirr(w,g,rr):
    h=g-rr; a=int(rr+.12*h); b=int(rr+.62*h); d=w[a+3:b]-w[a:b-3]; i=np.where(d>7)[0]; j=np.where(d<-5)[0]; return int(a+i[0]-1),int(a+j[-1]+4)
my=C.get('mirror_y') or mirr(wf,gf,rF)
def core(m,q,g,rr,my): # the view without mirrors
    w=np.array([[np.where(r)[0].min(),np.where(r)[0].max()+1] if r.any() else [0,0] for r in m],float); a,b=my; o=m.copy()
    for i in range(a,b+1): t=(i-a+1)/(b-a+2); l_=w[a-1,0]*(1-t)+w[b+1,0]*t; r_=w[a-1,1]*(1-t)+w[b+1,1]*t; o[i,:int(np.ceil(l_))]=0; o[i,int(r_):]=0
    return o
mf_=core(mf,F,gf,rF,my); wb=np.array([r.sum() for r in mb],float)/2; myb=C.get('mirror_yb') or mirr(wb,gb,rB); mb_=core(mb,B,gb,rB,myb); wf=np.array([r.sum() for r in mf_],float)/2
# ---- size in metres
body=(y>my[1])&(y<gf); wm=np.percentile(wf[body],97)
if 'size' in C: L,WD,H=C['size']
else: L=C['L']; H=round(L/(f1[3]-f1[0])*(g1-ys)*C.get('hk',.95),3); WD=round(min(1.93,wm*2*H/(gf-rF)*C.get('wk',.96)),3)
px=L/(f1[3]-f1[0]); vy=H/(g1-ys); R=C.get('r') or round(rp*vy,3); Z=lambda c:L/2-(np.asarray(c)-f1[0])*px; zf,zb=float(Z(s1[1])),float(Z(s1[2])); print(OUT,'size',L,WD,H,'r',R,'wheels',round(zf,3),round(zb,3),'roof',round(ys,1),round(rF,1),round(rB,1),'mirrors',my,myb)
# ---- outline from the side
tp=(g1-tr)*vy; bot=np.where(m1.any(0),m1.shape[0]-np.argmax(m1[::-1],0),0)[cols].astype(float); bt=(g1-bot)*vy; zc=Z(cols+.5); w=(abs(zc-zf)<R*1.3)|(abs(zc-zb)<R*1.3); bt[w]=np.interp(cols[w],cols[~w],bt[~w]); bt=np.maximum(nd.gaussian_filter1d(bt,2.5,mode='nearest'),.17); tp=nd.gaussian_filter1d(tp,1.6,mode='nearest')
q=.005; gz=np.arange(-L/2-.2,L/2+.2,q); gy=np.arange(-.1,H+.4,q); tz=nd.gaussian_filter1d(np.interp(gz,zc[::-1],tp[::-1]),3); bz=np.interp(gz,zc[::-1],bt[::-1]); dl=np.minimum(np.clip((tz-gy[:,None])/q+.5,0,1),np.clip((gy[:,None]-bz)/q+.5,0,1))*(abs(gz)<L/2-.004); inside=nd.gaussian_filter(dl,3)
io=inside>.5; sd=(nd.distance_transform_edt(io)-nd.distance_transform_edt(~io))*q; near=abs(sd)<.012; sd=np.where(io,sd-q/2,sd+q/2); sd=nd.gaussian_filter(sd,2.5)
# ---- rows in the front and back view and the same height in the side view
def rmap(k,rr,g,gl,lp,pr):
    if k+'_map' in C: return np.array(C[k+'_map'],float)
    c=lambda x:float(np.interp(f1[0]+(x-tc0)/(tc1-tc0)*(f1[3]-f1[0]),cols,tr)); p=[[rr,ys],[gl[0],c(gl[2])],[gl[1],gl[4] if len(gl)>4 else c(gl[3])],[lp[0],lp[2]],[lp[1],lp[3]],*pr,[g,g1]]; p.sort(); print(k,[[round(a),round(b,1)] for a,b in p]); a=np.array(p,float); a[:,1]=np.maximum.accumulate(a[:,1]+np.arange(len(a))*1e-3); return a
tcx=np.where(mt.any(0))[0]; tc0,tc1=tcx.min(),tcx.max()+1
fm=rmap('front',rF,gf,C.get('glassF'),C.get('lampF'),C.get('pairF',[])); bk=rmap('back',rB,gb,C.get('glassB'),C.get('lampB'),C.get('pairB',[]))
# ---- half width at each height
hy=(g1-np.interp(y+.5,fm[:,0],fm[:,1]))*vy; hy[y<fm[0,0]]=H+(fm[0,0]-y[y<fm[0,0]])*vy; o=np.argsort(hy); Fw=interp1d(hy[o],nd.gaussian_filter1d(wf[o]/wm,2.),bounds_error=False,fill_value=(1,.5)); by=int(gf-.35*H0); bx_=np.where(mf_[by])[0]; mid=(bx_.min()+bx_.max()+1)/2
hw=np.maximum.accumulate(Fw(gy)[::-1])[::-1]; hw[gy<.72]=1; hw=np.clip(hw,C.get('roof_w',.6),1); hw=nd.gaussian_filter1d(hw,5)
# ---- outline from above
mo=nd.binary_opening(np.pad(mt,20),np.ones((60,9)))[20:-20,20:-20]; tw=mo.sum(0)[tc0:tc1]/2.; tw=nd.gaussian_filter1d(tw,2); ty=np.where(mo[:,(tc0+tc1)//2])[0]; tmid=(ty.min()+ty.max()+1)/2; tm=np.percentile(tw,96); zt=L/2-(np.arange(tc0,tc1)-tc0+.5)*L/(tc1-tc0); P=np.clip(interp1d(zt[::-1],tw[::-1]/tm,bounds_error=False,fill_value=(tw[-1]/tm,tw[0]/tm))(gz),0,1)
E_=.5; G=np.interp(np.clip(gz,-L/2+E_,L/2-E_),gz,nd.gaussian_filter1d(nd.grey_opening(P,size=120),16)); G=np.clip(G,.9,1)
def rec(sgn):
    u=np.linspace(0,1,60); s=np.arange(0,E_,.005); p=np.array([np.interp(sgn*(L/2-a),gz,P)/np.interp(sgn*(L/2-E_),gz,P) for a in s]); p=np.maximum.accumulate(p); return u,nd.gaussian_filter1d(np.array([s[min(np.searchsorted(p,k),len(s)-1)] for k in u]),2)
uf,rf=rec(1); ub,rb=rec(-1); rf-=rf[0]; rb-=rb[0]
eb=np.array([gz[np.argmax(r)]+L/2 if r.any() else .25 for r in io]); eb=nd.gaussian_filter1d(np.clip(eb,0,.25),8) # how far in the tail is at each height: the higher up, the squarer the corner seen from above
X=np.arange(-WD/2-.08,WD/2+.081,RES); Y=np.arange(.08,H+.12,RES); ZZ=np.arange(-L/2-.08,L/2+.081,RES)
CB=min(.36,max(.14,L/2+zb-R*1.09-C.get('tail',.04))); print('tail corner',round(CB,3))
def field(x,y,z,arch=True):
    h_=np.interp(y,gy,hw)
    if 'deck' in C: h_=np.maximum(h_,C['deck'][1]*np.clip((C['deck'][0]-z)/.06,0,1)) # behind this z the body is full width all the way up: pick-ups
    W=h_*np.interp(z,gz,G)*WD/2; u=np.clip(abs(x)/W,0,1); cf=np.minimum(np.interp(u,uf,rf),.42)*np.clip((z-.0)/(L/2-.1),0,1)**1.5; cb=np.minimum(np.interp(u,ub,rb),CB)*np.clip((-z-.6)/(L/2-.7),0,1)**1.2; eb_=np.interp(y,gy,eb); cb=np.hypot(eb_,cb)-eb_; ze=z+cf-cb; ye=y+.035*u**2.5*np.clip((y-.55)*3,0,1)
    a=nd.map_coordinates(sd,[(ye-gy[0])/q,(ze-gz[0])/q],order=1,mode='nearest'); b=(W-abs(x))*.93; k=.07; h=np.clip(k-abs(a-b),0,None)/k; d=np.minimum(a,b)-h*h*k*.25
    if 'bed' in C: z0,z1,fl,wl=C['bed']; d=np.minimum(d,np.maximum(np.maximum(z-z0,z1-z),np.maximum(abs(x)-(W-wl),fl-y))) # an open flatbed: from z0 back to z1, floor height, thickness of the sides
    if arch:
        for c in(zf,zb): r=R*C.get('arch',1.09); e=np.sqrt((y-R*.985)**2+(z-c)**2)-r; e=np.maximum(e,(WD/2-.36)-abs(x)); d=np.minimum(d,e)
    return d
XX=np.meshgrid(X,Y,ZZ,indexing='ij'); D=field(*XX); V,Fc,_,_=marching_cubes(D,0,spacing=(RES,)*3); V=V+[X[0],Y[0],ZZ[0]]
for c in(zf,zb): # points near the edge of the wheel arch are moved onto it, so that it is a clean line
    ra=R*C.get('arch',1.09); d=np.hypot(V[:,1]-R*.985,V[:,2]-c); i=np.where((abs(d-ra)<RES*.8)&(abs(field(*V.T,False))<RES*.8)&(V[:,1]>.12))[0]; p=V[i].copy()
    for _ in range(6):
        t=p[:,1:]-[R*.985,c]; p[:,1:]=[R*.985,c]+t/np.linalg.norm(t,axis=1,keepdims=True)*ra; g=np.stack([field(*(p+np.eye(3)[j]*.006).T,False)-field(*(p-np.eye(3)[j]*.006).T,False) for j in range(3)],1)/.012; p-=g*(field(*p.T,False)/np.maximum((g*g).sum(1),.2))[:,None]
    ok=np.linalg.norm(p-V[i],axis=1)<RES*1.6; V[i[ok]]=p[ok]
tri=C.get('tri',5700); agg=3; V=V.astype(np.float32); Fc=Fc.astype(np.int32)
while len(Fc)>tri*1.03 and agg<13: V,Fc=fs.simplify(V,Fc,1-tri/len(Fc),agg=agg); agg+=2
def nrm(p,e=.018,arch=True): p=np.asarray(p,float); g=np.stack([field(*(p+np.eye(3)[i]*e).T,arch)-field(*(p-np.eye(3)[i]*e).T,arch) for i in range(3)],1); return -g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
Nn=nrm(V); fn=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]); s=np.einsum('ij,ij->i',fn,Nn[Fc].sum(1)); Fc[s<0]=Fc[s<0][:,::-1] if (s<0).mean()>.5 else Fc[s<0]
arch=np.zeros(len(V),bool)
for c in(zf,zb): arch|=(np.hypot(V[:,1]-R*.985,V[:,2]-c)<R*C.get('arch',1.09)+.004)
w3=arch[Fc].all(1); V0=V # triangles in the wheel arch get points of their own, so that the black does not run out over the paint
dup=np.unique(Fc[w3]); ix=np.full(len(V),-1); ix[dup]=len(V)+np.arange(len(dup)); Fc=Fc.copy(); Fc[w3]=ix[Fc[w3]]; V=np.r_[V,V[dup]]; Nn=np.r_[Nn,Nn[dup]]; arch=np.r_[arch*0,np.ones(len(dup),bool)]; us=np.unique(Fc); ix=np.zeros(len(V),int); ix[us]=np.arange(len(us)); Fc=ix[Fc]; V,Nn,arch=V[us],Nn[us],arch[us]
ed=~arch&(np.minimum(abs(np.hypot(V[:,1]-R*.985,V[:,2]-zf)-R*C.get('arch',1.09)),abs(np.hypot(V[:,1]-R*.985,V[:,2]-zb)-R*C.get('arch',1.09)))<.03); Nn[ed]=nrm(V[ed],.018,False) # the paint at the edge is lit like the paint beside it
print(len(V),len(Fc))
# ---- retouch: mirrors out of the side views (copied from the glass and door behind them), emblems, hubs
def clone(q,poly,slope):
    p=np.array(poly,float); x1=p[:,0].max()+1; k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.round(p*8).astype(np.int32)],1.,cv2.LINE_AA,3); k=G_(k,(0,0),.7)[...,None]; v,u=np.mgrid[:q.shape[0],:q.shape[1]].astype(np.float32); u2=np.where(u<x1,2*x1-u,u).astype(np.float32); v2=(v+slope*(u2-u)).astype(np.float32); s=cv2.remap(q[...,:3],u2,v2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); q[...,:3]=q[...,:3]*(1-k)+s*k
def spot(q,x,y,r):
    k=np.zeros(q.shape[:2],np.uint8); cv2.circle(k,(int(x),int(y)),int(r),1,-1); q[...,:3]=cv2.inpaint(np.clip(q[...,:3],0,255).astype(np.uint8),k,4,cv2.INPAINT_TELEA)
def fill(q,todo):
    for rgb,a in todo: k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.array([[x*8,y*8] for x,y in a],np.int32)],1.,cv2.LINE_AA,3); k=k[...,None]; q[...,:3]=q[...,:3]*(1-k)+np.array(rgb,np.float32)*k
VW={'front':F,'back':B,'top':T,'side':S1,'side2':S2f}
for k in VW: fill(VW[k],C.get('fill',{}).get(k,[]))
fill(S2f,[[c,[[np.interp(x,s1,s2),f2[4]-(g1-y_)*(f2[4]-1)/(g1-1)] for x,y_ in a]] for c,a in C.get('fill',{}).get('side',[])])
for k,x,y_,r in C.get('emblem',[]):
    spot(VW[k],x,y_,r)
    if k=='side': spot(S2f,np.interp(x,s1,s2),f2[4]-(g1-y_)*(f2[4]-1)/(g1-1),r)
if 'under' in C.get('rail',{}): # the painted rail goes out of the side pictures: everything over the line gets the colour found at the line
    a=np.array(C['rail']['under'],float)
    for qi,xx,yy in((S1,a[:,0],a[:,1]),(S2f,np.interp(a[:,0],s1,s2),a[:,1]+f2[4]-g1)):
        for c in range(int(xx[0]),int(xx[-1])+1): t=np.interp(c,xx,yy); i=int(t); qi[:i+1,c,:3]=qi[i,c,:3]*(1-t+i)+qi[i+1,c,:3]*(t-i)
if 'grille' in C:
    gl=C['grille']; keep=F.copy(); v,u=np.mgrid[:F.shape[0],:F.shape[1]].astype(np.float32); rng=np.random.default_rng(1)
    def soft(poly,s=.6): k=np.zeros(F.shape[:2],np.float32); cv2.fillPoly(k,[np.round(np.array(poly,float)*8).astype(np.int32)],1.,cv2.LINE_AA,3); return G_(k,(0,0),s)[...,None]
    for poly,at in gl.get('skin',[]):
        at=sorted(at); c=np.array([np.median(keep[int(b)-2:int(b)+3,int(a)-2:int(a)+3,:3].reshape(-1,3),0) for _,a,b in at]); qs=np.stack([np.interp(np.arange(F.shape[0]),[a[0] for a in at],c[:,j]) for j in range(3)],1); k=soft(poly,1.); F[...,:3]=F[...,:3]*(1-k)+(qs[:,None]+rng.normal(0,.8,F.shape[:2])[...,None])*k
    for x0,x1,y0_,y1_,ins,*sl in gl.get('bars',[]):
        def trap(e): a,b,c,d=x0+e,x1-e,y0_+e,y1_-e; t=2.5; return [[a+t,c],[b-t,c],[b,c+t],[b-ins+t*.4,d-t],[b-ins-t,d],[a+ins+t,d],[a+ins-t*.4,d-t],[a,c+t]]
        n=sl[0] if sl else 3
        for e,col in((0,24),(1,gl.get('frame',78)),(2.4,15)): k=soft(trap(e),.35); F[...,:3]=F[...,:3]*(1-k)+np.array([col,col*1.01,col*1.04])*k
        k=soft(trap(3.2),.4)[...,0]; w=np.clip(1.3-abs((v+.5-y0_)/(y1_-y0_)*(n+1)-np.round((v+.5-y0_)/(y1_-y0_)*(n+1)))*(y1_-y0_)/(n+1),0,1)*(np.round((v+.5-y0_)/(y1_-y0_)*(n+1))%(n+1)>0); F[...,:3]+=(k*w*gl.get('slat',34))[...,None]
    if 'plate' in gl: a,b,c,d=gl['plate']; k=soft([[a,b],[c,b],[c,d],[a,d]],.4); F[...,:3]=F[...,:3]*(1-k)+keep[...,:3]*k
for k,m,r0,g0 in(('front',mf,rF,C['glassF'][0]-3),('back',mb,rB,C['glassB'][0]-3)): # rails and aerial out of the strip of roof seen from the front and the back: each row gets its own middle colour; brake = 1: the brake lamp over the rear window stays; roofrows = {view: last row that is clean paint}
    qi=VW[k]; c=np.where(m[int(g0)+8])[0]; mx=(c.min()+c.max())/2; w=(c.max()-c.min())/2; ref=np.r_[int(mx-.58*w):int(mx-.36*w),int(mx+.36*w):int(mx+.58*w)]; last=C.get('roofrows',{}).get(k,g0)
    if k in C.get('keep_roof',[]): continue
    for i in range(qi.shape[0]):
        if i<=g0: row=int(np.clip(i,r0+3,last)); x=np.arange(qi.shape[1]); t=(i<r0+11)|(abs(x-mx)>.32*w)|(not C.get('brake') or k=='front'); qi[i,t,:3]=np.median(qi[row,ref,:3],0)
if 'mirror' in C:
    p,sl=C['mirror'][:-1],C['mirror'][-1]; clone(S1,p,sl); clone(S2f,[[np.interp(x,s1,s2),f2[4]-(g1-y_)*(f2[4]-1)/(g1-1)] for x,y_ in p],sl)
for k in VW:
    a=list(C.get('wipe',{}).get(k,[]))
    if k=='top' and 'lampT' in C: a+=[C['lampT'],[[x,2*tmid-y_] for x,y_ in C['lampT']]] # the headlamps seen from above would give a second lamp over the first one
    if a: m=(VW[k][...,3]<200).astype(np.uint8); [cv2.fillPoly(m,[np.array(p,np.int32)],1) for p in a]; VW[k][...,:3]=cv2.inpaint(np.clip(VW[k][...,:3],0,255).astype(np.uint8),m,4,cv2.INPAINT_TELEA)
# ---- each view in metres at twice the final scale, outside filled with the nearest colour
hv=H+.05
if 'rail' in C: # roof rails: a bar with sloping ends and feet; its colour is painted into the side and top pictures
    ra=C['rail']; z0,z1=float(Z(ra['a'])),float(Z(ra['b'])); xr=abs(ra['x']-tmid)/tm*WD/2; e_=ra.get('e',.22); h_r=ra.get('h',.05); rx,ry=ra.get('r',[.016,.012]); Ls=z0-z1
    def roof(x,z): yy=np.arange(H*.75,H+.06,.002); return yy[np.maximum(0,np.array([(field(yy*0+a,yy,yy*0+b,False)>0).sum()-1 for a,b in zip(np.atleast_1d(x),np.atleast_1d(z))]))]
    ts=np.r_[np.linspace(0,e_,5),np.linspace(e_,Ls-e_,6)[1:-1],np.linspace(Ls-e_,Ls,5)]; zs=z0-ts; g_=np.interp(zs,gz,G); xs=xr*g_/g_.max(); up=np.clip(np.minimum(ts,Ls-ts)/e_,0,1); ye=roof(xs,zs); yc=ye+(h_r+ry)*np.sin(up*np.pi/2)-ry*.6; hv=max(hv,yc.max()+ry+.025); RT=[]
    def tube(c,ax,ay,ns=6): # c: points, ax, ay: half width and half height at each
        a=np.arange(ns)/ns*2*np.pi; v=np.array([[p[0]+np.cos(t)*w,p[1]+np.sin(t)*b,p[2]] for p,w,b in zip(c,ax,ay) for t in a]); n=np.array([[np.cos(t),np.sin(t)*1.2,0] for _ in c for t in a]); n/=np.linalg.norm(n,axis=1,keepdims=True); f=[]
        for i in range(len(c)-1):
            for j in range(ns): k=i*ns+j; m=i*ns+(j+1)%ns; f+=[[k,m,k+ns],[m,m+ns,k+ns]]
        f=np.array(f); s=np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f].sum(1)); f[s<0]=f[s<0][:,::-1]; return v,n,f
    low=ry+(np.maximum(0,(yc-ye)/2) if ra.get('solid') else 0*yc); mid_=yc+ry-low
    for sg in(1,-1):
        RT.append(tube(np.c_[sg*xs,mid_,zs],rx*(.55+.45*up),low))
        for c in ra.get('feet',[]):
            z=float(Z(c)); a=np.interp(z,zs[::-1],xs[::-1]); t=np.interp(z,zs[::-1],yc[::-1]); w=ra.get('foot',.05); f=np.array([[z+w,t-ry*.3],[z+w*.7,t],[z-w*.7,t],[z-w,t-ry*.3]]); q0=roof([a],[z])[0]-.01; RT.append(tube(np.array([[sg*a,(b+q0)/2,k] for k,b in f]),[rx*.8]*4,[(b-q0)/2 for k,b in f],6))
    for v,n,f in RT: Fc=np.r_[Fc,f+len(V)]; V=np.r_[V,v]; Nn=np.r_[Nn,n]; arch=np.r_[arch,np.zeros(len(v),bool)]
    print('rails x',round(xr,3),'height',round(yc.max()+ry,3),'triangles',len(Fc))
S_=SC*2
def paste(q,m,mapx,mapy,w,h):
    m=nd.binary_erosion(m,iterations=2); i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); q=q[...,:3][i[0],i[1]]; u,v=np.meshgrid((np.arange(int(w*S_))+.5)/S_,(np.arange(int(h*S_))+.5)/S_); return np.clip(cv2.remap(q,mapx(u).astype(np.float32)-.5,mapy(v).astype(np.float32)-.5,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE),0,255)
sx=lambda s:(lambda u:np.interp(u,[0,L/2-zf,L/2-zb,L],s)); v2=H/(f2[4]-(ys+f2[4]-g1))
A=paste(S1,m1,sx(s1),lambda v:g1-(hv-v)/vy,L,hv); Bb=paste(S2f,m2f,sx(s2),lambda v:f2[4]-(hv-v)/v2,L,hv)
def warp(lp,hw_,flip): # the outer lamp edge in the front picture lands where the same edge sits on the body in the side picture
    if not lp: return lambda u:(u-WD/2)*hw_/(WD/2)
    yl=(g1-(lp[2]+lp[3])/2)*vy; z=float(Z(lp[5])); xs=np.arange(0,WD/2,.002); xt=xs[field(xs,xs*0+yl,xs*0+z,False)>0].max(); xt=min(xt,WD/2*.985); d=lp[6]; a=[0,.5,xt/(WD/2),1]; b=[0,.5*hw_,d,max(hw_,d+1)]; print('lamp edge',round(d/hw_,3),'->',round(xt/(WD/2),3)); f=lambda t:np.sign(t)*np.interp(abs(t),a,b); return lambda u:f((u-WD/2)/(WD/2))
lf,lb=C.get('lampF'),C.get('lampB'); by=int(gb-.35*(gb-rB)); bx_=np.where(mb_[by])[0]; bm=(bx_.min()+bx_.max()+1)/2; hb=(bx_.max()+1-bx_.min())/2; hb=max(hb,np.percentile([r.sum()/2 for r in mb_[myb[1]+1:]],97))
if lf: lf=[*lf,mid-lf[4]]
if lb: lb=[*lb,bm-lb[4]]
wF,wB=warp(lf,wm,0),warp(lb,hb,0)
LP=float(np.median(S1[int(ys+(g1-ys)*.5),int(s1[1]+60):int(s1[2]-60),:3].mean(1)))
def tyres(q,m,y0): # beside the lower bumper corners the tyres show: they are not body
    if LP<60: return m
    m=m.copy(); lum=q[...,:3].mean(2)
    for i in range(int(y0),m.shape[0]):
        c=np.where(m[i])[0]
        if len(c)>90:
            for part,o in((c[:28],0),(c[::-1][:28],1)):
                j=np.where(lum[i,part]>LP*.55)[0]
                if len(j) and j[0]: m[i,part[:j[0]+1]]=0
    return m
FF=paste(F,tyres(F,mf_,C['lampF'][1]+8),lambda u:mid+wF(u),lambda v:np.interp(g1-(hv-v)/vy,fm[:,1],fm[:,0]),WD,hv)
mbe=tyres(B,mb_,C['lampB'][1]+8); y1=int(min(C['glassB'][1],C['lampB'][0]-5)); mbe[:y1]&=nd.binary_erosion(mb_,np.ones((1,2*C.get('rim_px',8)+1)))[:y1] # the bright outline beside the rear window is not smeared round the corner
y1=int(C['lampB'][1]+4); mbe[y1:]&=nd.binary_erosion(mbe,np.ones((1,13)))[y1:]
BB=paste(B,mbe,lambda u:bm+wB(u),lambda v:np.interp(g1-(hv-v)/vy,bk[:,1],bk[:,0]),WD,hv)
TT=paste(T,mt&mo,lambda u:tc0+u*(tc1-tc0)/L,lambda v:tmid+(v-WD/2)*tm/(WD/2),L,WD)
# ---- one colour for each point of the body, from the view that sees it best, painted back into every picture: no double lamps or lines at the corners
def back(z,y): return 1+C.get('kback',40)*np.clip((-z-L*.25)/.3,0,1)*np.clip((y/H-.62)/.08,0,1) # the tailgate and its spoiler come from the back view
def smp(q,u,v): return cv2.remap(q,(u*S_-.5).astype(np.float32),(v*S_-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def colour(p,sh):
    n=nrm(p,C.get('soft',.045),False); a=abs(n)**C.get('sharp',16); a[:,1]*=n[:,1]>0; a[:,2]*=C.get('kz',1.); a[:,0]/=back(p[:,2],p[:,1]); a/=a.sum(1,keepdims=True)+1e-9; x,y,z=[c.reshape(sh) for c in p.T]; w=[c.reshape(sh)[...,None] for c in a.T]; u,v=L/2-z,hv-y
    s=np.where(x[...,None]>0,smp(A,u,v),smp(Bb,u,v)); e=np.where(z[...,None]>0,smp(FF,WD/2+x,v),smp(BB,WD/2-x,v)); return s*w[0]+smp(TT,u,WD/2+x)*w[1]+e*w[2]
D2=field(*XX,False)>0
def bake(src,ax,sgn,w,h,pos):
    m=np.moveaxis(D2,ax,2); m=m[...,::-1] if sgn>0 else m; g=[X,Y,ZZ]; dep=np.argmax(m,2); hit=m.any(2); gd=g[ax][::-1] if sgn>0 else g[ax]; dep=gd[dep]; oth=[g[i] for i in range(3) if i!=ax]
    u,v=np.meshgrid((np.arange(int(w*SC))+.5)/SC,(np.arange(int(h*SC))+.5)/SC); a,b=pos(u,v); ix=[(a-oth[0][0])/RES,(b-oth[1][0])/RES]; d=nd.map_coordinates(dep,ix,order=0,mode='nearest'); d1=nd.map_coordinates(dep,ix,order=1,mode='nearest'); d=np.where(abs(d1-d)<.05,d1,d); h_=nd.map_coordinates(hit.astype(float),ix,order=1,mode='constant')>.6
    mk=lambda d:np.stack([a.ravel(),b.ravel(),d.ravel()],1)[:,{0:[2,0,1],1:[0,2,1],2:[0,1,2]}[ax]]
    for _ in range(3): p=mk(d); f=field(*p.T,False); e=np.zeros(3); e[ax]=.006; f2_=field(*(p+e).T,False)-field(*(p-e).T,False); st=np.where(abs(f2_)>2e-3,-f*.012/np.where(abs(f2_)>2e-3,f2_,1),0); d=d+np.clip(st,-.02,.02).reshape(d.shape)
    c=colour(mk(d),d.shape); i=nd.distance_transform_edt(~nd.binary_erosion(h_,iterations=2),return_distances=False,return_indices=True); o=c[i[0],i[1]].astype(np.float32); return np.clip(o+(o-G_(o,(0,0),1.1))*C.get('crisp',.6),0,255)
if C.get('bake',1):
    A,Bb,FF,BB,TT=[bake(*a) for a in((A,0,1,L,hv,lambda u,v:(hv-v,L/2-u)),(Bb,0,-1,L,hv,lambda u,v:(hv-v,L/2-u)),(FF,2,1,WD,hv,lambda u,v:(u-WD/2,hv-v)),(BB,2,-1,WD,hv,lambda u,v:(WD/2-u,hv-v)),(TT,1,1,L,WD,lambda u,v:(v-WD/2,L/2-u)))]
else: A,Bb,FF,BB,TT=[cv2.resize(a,(int(a.shape[1]/2),int(a.shape[0]/2)),interpolation=cv2.INTER_AREA) for a in(A,Bb,FF,BB,TT)]
if 'rail' in C: # rows above the roof in the side pictures and a strip in the top picture get the colour of the rail
    c_=np.array(ra.get('rgb',[196,200,204]),float)
    def strip(q,pts,w0,w1,c=c_): # filled band round a line, w0, w1: half widths in m
        p=np.array(pts,float); a=np.r_[np.c_[p[:,0],p[:,1]-w0],np.c_[p[:,0],p[:,1]+w1][::-1]]*SC; k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.round((a-.5)*16).astype(np.int32)],1.,cv2.LINE_AA,4); k=k[...,None]; q[:]=q*(1-k)+c*k
    for q in(A,Bb):
        strip(q,np.c_[L/2-zs,hv-mid_],low+.02,low+.002)
        for f in ra.get('feet',[]): z=float(Z(f)); a=np.interp(z,zs[::-1],yc[::-1]); w=ra.get('foot',.05)+.008; strip(q,[[L/2-z-w,hv-a],[L/2-z+w,hv-a]],0,a-np.interp(z,zs[::-1],ye[::-1])+.004)
    for sg in(1,-1): strip(TT,np.c_[L/2-zs,WD/2+sg*xs],rx,rx)
hS,hT=A.shape[0],TT.shape[0]; wL,wF_=A.shape[1],FF.shape[1]; O=np.zeros((hS*2+hT,wL+wF_,3),np.float32); O[:hS,:wL]=A; O[hS:hS*2,:wL]=Bb; O[hS*2:,:wL]=TT; O[:hS,wL:]=FF; O[hS:hS*2,wL:]=BB
# ---- the wheel, from the side picture: the rim edge is found from the brightness, the hub is made plain
if 'wheel_px' in C: cx,cy,rr=C['wheel_px']; cy2=rr*px/vy
else:
    cx,cy=W1[0][0],g1-rp; t=np.linspace(0,2*np.pi,72,endpoint=False); rs=np.arange(8,rp,.5); lum=np.array([np.percentile(cv2.remap(S1[...,:3].mean(2),(cx-.5+np.cos(t)*r).astype(np.float32)[None],(cy-.5+np.sin(t)*r).astype(np.float32)[None],cv2.INTER_LINEAR),60) for r in rs]); hi=lum[(rs>rp*.5)&(rs<rp*.85)].max(); rim=rs[(lum>hi*.55)&(rs<rp*.88)].max()+.5; rr=cy2=C.get('rim',rim)/.635; print('rim',round(rim/rp,3))
k=min(hT,wF_); u,v=np.meshgrid((np.arange(k)+.5)/k*2-1,(np.arange(k)+.5)/k*2-1); Wh=cv2.remap(S1[...,:3],(cx+u*rr-.5).astype(np.float32),(cy+v*cy2-.5).astype(np.float32),cv2.INTER_LANCZOS4); e=np.hypot(u,v); hb_=C.get('hub',.085); m=e<hb_*1.25; col=np.median(Wh[(e>hb_*.3)&(e<hb_*1.6)],0); col=np.maximum(col,90)*np.array([1,1,1]); a=np.clip((hb_*1.15-e)/(hb_*.25),0,1)[...,None]; sh=(1-.35*np.clip(e/hb_,0,1)**4)[...,None]; Wh=Wh*(1-a)+col.mean()*sh*a
O[hS*2:hS*2+k,wL:wL+k]=Wh
def plain(q): a=q.max(2)-q.min(2); a=np.clip((C.get('grey',26)-a)/8,0,1)*np.clip((95-q.max(2))/20,0,1); q[:]=q*(1-a[...,None])+(q.mean(2)*a)[...,None]
c=(np.median(S1[int(ys+(g1-ys)*.5),int(s1[1]+60):int(s1[2]-60),:3],0)/255)**2.2
if c.max()-c.min()>.45*c.max(): # strong colours are painted over in the game: dark glass without a tint, or it takes the new colour too
    b=int((hv-.63*H)*SC); plain(O[:b]); plain(O[hS:hS+b]); u=lambda a:int((a-tc0)*L/(tc1-tc0)*SC); w=int(.07*TT.shape[0])
    for g in('glassF','glassB'): a,b=sorted((u(C[g][2]),u(C[g][3]))); plain(O[hS*2+w:hS*2+hT-w,a:b])
O=np.clip(O,0,255).astype(np.uint8); src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'); wp=os.path.join(src,'img','hd_'+OUT+'.webp'); bp=os.path.join(src,'hd_'+OUT+'.bin'); Image.fromarray(O).save(wp,quality=C.get('q',80),method=6)
mz,my_=(float(Z(np.mean([p[0] for p in C['mirror'][:-1]]))),float((g1-np.mean([p[1] for p in C['mirror'][:4]]))*vy)) if 'mirror' in C else (0,0) # the last two numbers of the header: where the mirror sits (0 = not known)
hd=struct.pack('<2I12f',len(V),len(Fc),L,WD,H,hv,zf,zb,R,O.shape[1]/SC,O.shape[0]/SC,k/SC,mz,my_); open(bp,'wb').write(hd+(V*8000).round().astype('<i2').tobytes()+np.c_[(Nn*127).round().astype('i1'),arch.astype('i1')].tobytes()+Fc.astype('<u2').tobytes())
print('ark',O.shape,os.path.getsize(bp)//1000,os.path.getsize(wp)//1000,'kB')
