# A car from the nine views on one sheet: side, front, back and top. Shape: outline from the side, width from the front, corners from above.
# The tool finds by itself: roof line (without aerials), roof rows, wheels, tyre size, mirrors in the front view, height and width in metres from the length. What it cannot know is in the json:
#  L length in metres; lampF/lampB = rows [front top, front bottom, side top, side bottom, px of the outer edge in the front/back view, px of the inner end in the side view]
#  glassF/glassB = [row top, row base in the front/back view, column top, column base seen from above(, side row of the base)]; pairF/pairB = more [front row, side row]; mirror = outline in the side view + slope of the waist line; rails = roof line under roof rails; emblem = [[view, x, y, r]]
# Version c = bil_form.py and besides: ARK = folder with the sheets; erase/erasex = outlines per view painted over with what lies above and below / beside; grille = [{poly, bars, frame, ink}] a plain grille in the front view
#  (each is drawn after the erasing; side settings are carried over to the other side); lampT = outline of the upper lamp in the top view; rail = {from, to: columns in the side view, gap over the roof, x: metres from the middle, r, rgb, posts: [[column, width]]} real rails; flank = colours painted on per view after that [[rgb, outline]]
import sys,struct,json,os; import numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd; from scipy.interpolate import interp1d
from skimage.measure import marching_cubes; import fast_simplification as fs
C=json.load(open(sys.argv[1])); RES=.016; SC=C.get('ppm',140); OUT=C['out']
im=np.asarray(Image.open(os.path.join(os.environ['ARK'],os.path.basename(C['sheet'])) if 'ARK' in os.environ else C['sheet']).convert('RGBA')).astype(np.float32); al=im[...,3]>110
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
def field(x,y,z,arch=True):
    W=np.interp(y,gy,hw)*np.interp(z,gz,G)*WD/2; u=np.clip(abs(x)/W,0,1); cf=np.minimum(np.interp(u,uf,rf),.42)*np.clip((z-.0)/(L/2-.1),0,1)**1.5; cb=np.minimum(np.interp(u,ub,rb),.36)*np.clip((-z-.6)/(L/2-.7),0,1)**1.2; eb_=np.interp(y,gy,eb); cb=np.hypot(eb_,cb)-eb_; ze=z+cf-cb; ye=y+.035*u**2.5*np.clip((y-.55)*3,0,1)
    a=nd.map_coordinates(sd,[(ye-gy[0])/q,(ze-gz[0])/q],order=1,mode='nearest'); b=(W-abs(x))*.93; k=.07; h=np.clip(k-abs(a-b),0,None)/k; d=np.minimum(a,b)-h*h*k*.25
    if arch:
        for c in(zf,zb): r=R*C.get('arch',1.09); e=np.sqrt((y-R*.985)**2+(z-c)**2)-r; e=np.maximum(e,(WD/2-.36)-abs(x)); d=np.minimum(d,e)
    return d
XX=np.meshgrid(X,Y,ZZ,indexing='ij'); D=field(*XX); V,Fc,_,_=marching_cubes(D,0,spacing=(RES,)*3); V=V+[X[0],Y[0],ZZ[0]]; V,Fc=fs.simplify(V.astype(np.float32),Fc.astype(np.int32),1-C.get('tri',6000)/len(Fc),agg=3)
def nrm(p,e=.018,arch=True): p=np.asarray(p,float); g=np.stack([field(*(p+np.eye(3)[i]*e).T,arch)-field(*(p-np.eye(3)[i]*e).T,arch) for i in range(3)],1); return -g/np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-6)
Nn=nrm(V); fn=np.cross(V[Fc[:,1]]-V[Fc[:,0]],V[Fc[:,2]]-V[Fc[:,0]]); s=np.einsum('ij,ij->i',fn,Nn[Fc].sum(1)); Fc[s<0]=Fc[s<0][:,::-1] if (s<0).mean()>.5 else Fc[s<0]
arch=np.zeros(len(V),bool)
for c in(zf,zb): arch|=(np.hypot(V[:,1]-R*.985,V[:,2]-c)<R*C.get('arch',1.09)+.004)
w3=arch[Fc].all(1); V0=V # triangles in the wheel arch get points of their own, so that the black does not run out over the paint
dup=np.unique(Fc[w3]); ix=np.full(len(V),-1); ix[dup]=len(V)+np.arange(len(dup)); Fc=Fc.copy(); Fc[w3]=ix[Fc[w3]]; V=np.r_[V,V[dup]]; Nn=np.r_[Nn,Nn[dup]]; arch=np.r_[arch*0,np.ones(len(dup),bool)]; us=np.unique(Fc); ix=np.zeros(len(V),int); ix[us]=np.arange(len(us)); Fc=ix[Fc]; V,Nn,arch=V[us],Nn[us],arch[us]
def tube(p,rad,sides=6):
    p=np.array(p,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1,keepdims=True); a=np.array([1.,0,0]); v=[];n=[];f=[]; m=len(p)
    for i in range(m):
        b=np.cross(t[i],a); b/=np.linalg.norm(b)
        for j in range(sides): c=2*np.pi*(j+.5)/sides; d=a*np.cos(c)+b*np.sin(c); v.append(p[i]+d*rad*np.array([1.25,1,1])); n.append(d)
    for i in range(m-1):
        for j in range(sides): k=i*sides+j; e=i*sides+(j+1)%sides; f+=[[k,e,k+sides],[e,e+sides,k+sides]]
    v,n,f=np.array(v),np.array(n),np.array(f); s=np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),n[f].sum(1)); f[s<0]=f[s<0][:,::-1]; return v,n,f
if 'rail' in C:
    ra=C['rail']; rc=np.linspace(ra['from'],ra['to'],ra.get('n',20)); xs=np.clip(np.minimum(rc-ra['from'],ra['to']-rc)*px/.2,0,1); xs=np.sin(xs*np.pi/2)
    def roof(x,z): ys_=np.linspace(H*.7,H+.03,200); return ys_[field(np.full(200,x),ys_,np.full(200,z),False)>0].max()
    yr=np.array([roof(ra['x']*np.interp(Z(a),gz,G),Z(a)) for a in rc])+(ra.get('gap',.045)+.012)*xs-.012; rr_=g1-nd.gaussian_filter1d(yr,.8,mode='nearest')/vy; rad=ra.get('r',.017); rx=lambda c:ra['x']*np.interp(Z(c),gz,G)
    for sg in(1,-1):
        parts=[tube([[sg*rx(a),(g1-b)*vy,Z(a)] for a,b in zip(rc,rr_)],rad)]
        for a,wd_ in ra.get('posts',[]): yt=(g1-np.interp(a,rc,rr_))*vy; x=sg*rx(a); v,nn,f=tube([[0,yt-.09,0],[0,yt-.02,0],[0,yt,0]],1); parts.append((v*[.014,1,wd_*px/2]+[x,0,Z(a)],nn,f))
        for v,nn,f in parts: Fc=np.r_[Fc,f+len(V)]; V=np.r_[V,v]; Nn=np.r_[Nn,nn]; arch=np.r_[arch,np.zeros(len(v),bool)]
print(len(V),len(Fc))
# ---- retouch: mirrors out of the side views (copied from the glass and door behind them), emblems, hubs
def clone(q,poly,slope):
    p=np.array(poly,float); x1=p[:,0].max()+1; k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.round(p*8).astype(np.int32)],1.,cv2.LINE_AA,3); k=G_(k,(0,0),.7)[...,None]; v,u=np.mgrid[:q.shape[0],:q.shape[1]].astype(np.float32); u2=np.where(u<x1,2*x1-u,u).astype(np.float32); v2=(v+slope*(u2-u)).astype(np.float32); s=cv2.remap(q[...,:3],u2,v2,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); q[...,:3]=q[...,:3]*(1-k)+s*k
def spot(q,x,y,r):
    k=np.zeros(q.shape[:2],np.uint8); cv2.circle(k,(int(x),int(y)),int(r),1,-1); q[...,:3]=cv2.inpaint(np.clip(q[...,:3],0,255).astype(np.uint8),k,4,cv2.INPAINT_TELEA)
def fill(q,todo):
    for rgb,a in todo: k=np.zeros(q.shape[:2],np.float32); cv2.fillPoly(k,[np.array([[x*8,y*8] for x,y in a],np.int32)],1.,cv2.LINE_AA,3); k=k[...,None]; q[...,:3]=q[...,:3]*(1-k)+np.array(rgb,np.float32)*k
VW={'front':F,'back':B,'top':T,'side':S1,'side2':S2f}
for m_ in(mf,mb,mf_,mb_): m_&=nd.binary_opening(m_,np.ones((1,25)))   # aerials and rail ends out of the outline
for q_,m_ in((F,mf),(B,mb),(T,mt),(S1,m1),(S2f,m2f)): i=nd.distance_transform_edt(~nd.binary_erosion(m_),return_distances=False,return_indices=True); q_[...,:3]=q_[i[0],i[1],:3]
if 'lampT' in C: # the lamps in the top view: away, the front view paints them (otherwise a second lamp shows like an eyebrow)
    m=np.zeros(T.shape[:2],np.uint8); [cv2.fillPoly(m,[np.round(p_).astype(np.int32)],1) for p_ in(np.array(C['lampT'],float),np.array([[x,2*tmid-y_] for x,y_ in C['lampT']]))]; T[...,:3]=cv2.inpaint(np.clip(T[...,:3],0,255).astype(np.uint8),m,4,cv2.INPAINT_TELEA)
for k in VW: fill(VW[k],C.get('fill',{}).get(k,[]))
over=lambda p:[[float(np.interp(x,s1,s2)),f2[4]-(g1-y_)*(f2[4]-1)/(g1-1)] for x,y_ in p]
def erase(q,poly,ax):
    p=np.array(poly,float); q3=q[...,:3] if ax==0 else q[...,:3].transpose(1,0,2); p=p if ax==0 else p[:,::-1]; k=np.zeros(q3.shape[:2],np.float32); cv2.fillPoly(k,[np.round(p*8).astype(np.int32)],1.,cv2.LINE_AA,3); o=q3.copy(); hit=k>0
    for x in np.where(hit.any(0))[0]:
        r=np.where(hit[:,x])[0]; a,b=max(0,r[0]-2),min(len(k)-1,r[-1]+2); u=np.linspace(0,1,b-a+1)[:,None]; o[a:b+1,x]=q3[max(0,a-1):a+1,x].mean(0)*(1-u)+q3[b:b+2,x].mean(0)*u
    o=np.stack([cv2.GaussianBlur(o[...,i],(0,0),sigmaX=.6 if ax else 5,sigmaY=.6) for i in range(3)],2); m=G_(k,(0,0),.7)[...,None]; q3[:]=q3*(1-m)+o*m
def grille(q,d):
    z=8; p=np.array(d['poly'],float); x0,y0=np.floor(p.min(0)).astype(int)-3; x1,y1=np.ceil(p.max(0)).astype(int)+3; h,w=(y1-y0)*z,(x1-x0)*z; k=np.zeros((h,w),np.uint8); a=np.round((p-[x0,y0])*z).astype(np.int32)
    cv2.fillPoly(k,[a],255); rd=int(d.get('round',4)*z); k=(cv2.GaussianBlur(k,(0,0),rd/2)>127).astype(np.uint8); v=np.linspace(0,1,h)[:,None]; o=np.ones((h,w,3),np.float32)*np.array(d.get('ink',[15,15,17]),np.float32); n=d.get('bars',5); yy=(np.arange(h)/z+y0-p[:,1].min())/(np.ptp(p[:,1])); f=(yy*n)%1; bar=np.clip(1-abs(f-.5)/.2,0,1)**.6*(1.15-.5*f); bar[(yy<.5/n)|(yy>1-.5/n)]*=.6; o+=bar[:,None,None]*np.array(d.get('bar',[52,52,55]),np.float32)
    ed=cv2.distanceTransform(k,cv2.DIST_L2,5)/z; fr=np.clip((d.get('edge',1.5)-ed)*2,0,1)[...,None]; o=o*(1-fr)+np.array(d.get('frame',[120,122,125]),np.float32)*(1.15-.45*v[...,None])*fr; o=cv2.resize(o,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); m=cv2.resize(k.astype(np.float32),(x1-x0,y1-y0),interpolation=cv2.INTER_AREA)[...,None]; s=q[y0:y1,x0:x1,:3]; s[:]=s*(1-m)+o*m
for nm,ax in(('erase',0),('erasex',1)):
    for k,l_ in C.get(nm,{}).items():
        for p in l_: erase(VW[k],p,ax); k=='side' and erase(S2f,over(p),ax)
for d in C.get('grille',[]): grille(F,d)
for k,l_ in C.get('flank',{}).items(): fill(VW[k],l_); k=='side' and fill(S2f,[[c,over(p)] for c,p in l_])
for k,x,y_,r in C.get('emblem',[]):
    spot(VW[k],x,y_,r)
    if k=='side': spot(S2f,*over([[x,y_]])[0],r)
if 'mirror' in C:
    p,sl=C['mirror'][:-1],C['mirror'][-1]; clone(S1,p,sl); clone(S2f,[[np.interp(x,s1,s2),f2[4]-(g1-y_)*(f2[4]-1)/(g1-1)] for x,y_ in p],sl)
for k in VW:
    a=C.get('wipe',{}).get(k)
    if a: m=np.zeros(VW[k].shape[:2],np.uint8); [cv2.fillPoly(m,[np.array(p,np.int32)],1) for p in a]; VW[k][...,:3]=cv2.inpaint(np.clip(VW[k][...,:3],0,255).astype(np.uint8),m,4,cv2.INPAINT_TELEA)
# ---- each view in metres at twice the final scale, outside filled with the nearest colour
hv=H+.05 if 'rail' not in C else H+max(.05,C['rail'].get('gap',.045)+.04); S_=SC*2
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
FF=paste(F,mf_,lambda u:mid+wF(u),lambda v:np.interp(g1-(hv-v)/vy,fm[:,1],fm[:,0]),WD,hv); BB=paste(B,mb_,lambda u:bm+wB(u),lambda v:np.interp(g1-(hv-v)/vy,bk[:,1],bk[:,0]),WD,hv)
TT=paste(T,mt&mo,lambda u:tc0+u*(tc1-tc0)/L,lambda v:tmid+(v-WD/2)*tm/(WD/2),L,WD)
# ---- one colour for each point of the body, from the view that sees it best, painted back into every picture: no double lamps or lines at the corners
def smp(q,u,v): return cv2.remap(q,(u*S_-.5).astype(np.float32),(v*S_-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
LY=(g1-C['lampF'][2]*1.)*vy+C.get('lampUp',.012)   # up to the top of the lamps the front view paints the nose, above it the view from above
def colour(p,sh):
    n=nrm(p,.02,False); a=abs(n)**C.get('sharp',16); a[:,1]*=n[:,1]>0; a[:,2]*=C.get('kz',1.); y_=p[:,1]-LY; a[:,1]*=np.where(p[:,2]>L/2-.95,np.clip(y_/.025,.01,1),1); a/=a.sum(1,keepdims=True)+1e-9; x,y,z=[c.reshape(sh) for c in p.T]; w=[c.reshape(sh)[...,None] for c in a.T]; u,v=L/2-z,hv-y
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
if 'rail' in C: # the rails are painted above the roof line in both side pictures
    v,u=np.mgrid[:A.shape[0],:A.shape[1]]; o=np.argsort(L/2-Z(rc)); ly=np.interp((u+.5)/SC,(L/2-Z(rc))[o],(hv-(g1-rr_)*vy)[o]); d=((v+.5)/SC-ly)/rad; ins=((u+.5)/SC>L/2-Z(rc[0])-.01)&((u+.5)/SC<L/2-Z(rc[-1])+.01); m=(np.clip(1.6-abs(d),0,1)*ins)[...,None]; rgb=np.array(ra.get('rgb',[190,193,196]),np.float32)*np.clip(.95-.35*d,.45,1.25)[...,None]
    for a,w_ in ra.get('posts',[]): m=np.maximum(m,(((d>0)&(d<.075/rad)&(abs((u+.5)/SC-(L/2-Z(a)))<w_*px/2+.006)))[...,None]*1.); rgb=np.where((d>1.)[...,None],np.float32([26,26,28]),rgb)
    A,Bb=[q_*(1-m)+rgb*m for q_ in(A,Bb)]
hS,hT=A.shape[0],TT.shape[0]; wL,wF_=A.shape[1],FF.shape[1]; O=np.zeros((hS*2+hT,wL+wF_,3),np.float32); O[:hS,:wL]=A; O[hS:hS*2,:wL]=Bb; O[hS*2:,:wL]=TT; O[:hS,wL:]=FF; O[hS:hS*2,wL:]=BB
# ---- the wheel, from the side picture: the rim edge is found from the brightness, the hub is made plain
if 'wheel_px' in C: cx,cy,rr=C['wheel_px']; cy2=rr*px/vy
else:
    cx,cy=W1[0][0],g1-rp; t=np.linspace(0,2*np.pi,72,endpoint=False); rs=np.arange(8,rp,.5); lum=np.array([np.percentile(cv2.remap(S1[...,:3].mean(2),(cx-.5+np.cos(t)*r).astype(np.float32)[None],(cy-.5+np.sin(t)*r).astype(np.float32)[None],cv2.INTER_LINEAR),60) for r in rs]); hi=lum[(rs>rp*.5)&(rs<rp*.85)].max(); rim=rs[(lum>hi*.55)&(rs<rp*.88)].max()+.5; rr=cy2=C.get('rim',rim)/.635; print('rim',round(rim/rp,3))
k=min(hT,wF_); u,v=np.meshgrid((np.arange(k)+.5)/k*2-1,(np.arange(k)+.5)/k*2-1); Wh=cv2.remap(S1[...,:3],(cx+u*rr-.5).astype(np.float32),(cy+v*cy2-.5).astype(np.float32),cv2.INTER_LANCZOS4); e=np.hypot(u,v); hb_=C.get('hub',.085); m=e<hb_*1.25; col=np.median(Wh[(e>hb_*.3)&(e<hb_*1.6)],0); col=np.maximum(col,90)*np.array([1,1,1]); a=np.clip((hb_*1.15-e)/(hb_*.25),0,1)[...,None]; sh=(1-.35*np.clip(e/hb_,0,1)**4)[...,None]; Wh=Wh*(1-a)+col.mean()*sh*a
O[hS*2:hS*2+k,wL:wL+k]=Wh; O=np.clip(O,0,255).astype(np.uint8); src=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src'); wp=os.path.join(src,'img','hd_'+OUT+'.webp'); bp=os.path.join(src,'hd_'+OUT+'.bin'); Image.fromarray(O).save(wp,quality=C.get('q',84),method=6)
mz,my_=(float(Z(np.mean([p[0] for p in C['mirror'][:-1]]))),float((g1-np.mean([p[1] for p in C['mirror'][:4]]))*vy)) if 'mirror' in C else (0,0) # the last two numbers of the header: where the mirror sits (0 = not known)
hd=struct.pack('<2I12f',len(V),len(Fc),L,WD,H,hv,zf,zb,R,O.shape[1]/SC,O.shape[0]/SC,k/SC,mz,my_); open(bp,'wb').write(hd+(V*8000).round().astype('<i2').tobytes()+np.c_[(Nn*127).round().astype('i1'),arch.astype('i1')].tobytes()+Fc.astype('<u2').tobytes())
print('ark',O.shape,os.path.getsize(bp)//1000,os.path.getsize(wp)//1000,'kB')
