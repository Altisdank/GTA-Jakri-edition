# rit.py out views kind... : quick picture of finished cars, same projection as src/hd.js. r.c is compiled by itself (gcc) to ut/r.so
import sys,os,struct,ctypes,subprocess,numpy as np,cv2; from PIL import Image
D=os.path.dirname(os.path.abspath(__file__)); W=os.path.join(D,'..','..','src',''); so=os.path.join(D,'..','..','ut','r.so'); os.makedirs(os.path.dirname(so),exist_ok=True)
if not os.path.exists(so): subprocess.check_call(['gcc','-O2','-shared','-fPIC',os.path.join(D,'r.c'),'-o',so,'-lm'])
lib=ctypes.CDLL(so)
VW=dict(fl=(.65,1.6,4.6),s=(1.57,1.1,4.9),bl=(2.5,1.7,4.6),nf=(.35,1.3,3.6),t=(-.7,3.6,5),f=(0,1.1,4.4),b=(3.14,1.2,4.4),r=(-1.57,1.1,4.9),fr=(-.8,1.5,5.4),nb=(2.8,1.4,3.9),up=(1.57,7,.3),nl=(1.0,1.2,2.6),nr=(2.2,1.3,2.9),fc=(.75,1.15,3.4),rc=(2.35,1.7,3.6),ru=(2.0,2.6,3.6),rh=(3.9,1.8,4.2))
def lathe(pts,n=30):
    a=np.linspace(0,2*np.pi,n+1); p=np.array(pts); V=np.array([[x,r*np.cos(t),r*np.sin(t)] for t in a for r,x in p],np.float32); m=len(p); T=[]
    for i in range(n):
        for j in range(m-1): k=i*m+j; T+=[[k,k+1,k+m],[k+1,k+m+1,k+m]]
    return V,np.array(T)
def vn(V,T):
    N=np.zeros_like(V); f=np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]])
    for i in range(3): np.add.at(N,T[:,i],f)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
def car(k):
    raw=open(W+f'hd_{k}.bin','rb').read(); n,t=struct.unpack('<2I',raw[:8]); q=struct.unpack('<12f',raw[8:56]); P=np.frombuffer(raw,'<i2',n*3,56).reshape(-1,3)/8000.; N=np.frombuffer(raw,'i1',n*4,56+n*6).reshape(-1,4); I=np.frombuffer(raw,'<u2',t*3,56+n*10).reshape(-1,3).astype(int)
    tex=(np.asarray(Image.open(W+f'img/hd_{k}.webp').convert('RGB'))/255.)**2.2; return P.astype(np.float32),N[:,:3]/127.,N[:,3].astype(float),I,q,tex.astype(np.float32)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def draw(c,view,w=560,h=380,S=2):
    P,N,well,I,q,tex=c; L,WD,H,hv,zf,zb,r,TW,TH,wh=q[:10]; Vs=[P];Ns=[N];Ts=[I];M=[np.zeros(len(I),int)]; ex=[well]; o=len(P)
    def add(V,T,m,n=None):
        nonlocal o; Vs.append(V);Ns.append(vn(V,T) if n is None else n);Ts.append(T+o);M.append(np.full(len(T),m));ex.append(np.zeros(len(V)));o+=len(V)
    ty=lathe([(a*r,x) for a,x in[[.62,.085],[.70,.108],[.82,.118],[.93,.112],[.985,.092],[1,.06],[1,-.09],[.93,-.11],[.6,-.11]]]); ri=lathe([(a*r,x) for a,x in[[0,.055],[.13,.06],[.2,.045],[.42,.058],[.56,.082],[.635,.088]][::-1]])
    for s in(1,-1):
        for z in(zf,zb):
            for (V,T),m in((ty,1),(ri,2)):
                V=V.copy(); V[:,0]*=s; V+=np.array([s*(WD/2-.135),r,z],np.float32); add(V,T,m)
        mz,my=(q[10] or .72),(q[11] or H*.69); a=np.linspace(0,np.pi,11);b=np.linspace(0,2*np.pi,15); V=np.array([[np.sin(i)*np.cos(j),np.cos(i),np.sin(i)*np.sin(j)] for i in a for j in b]); fz=np.sign(V)*abs(V)**.7; V=np.c_[fz[:,0]*.115,fz[:,1]*.072,np.maximum(-.3,fz[:,2])*.1].astype(np.float32)+np.array([s*(WD/2+.1),my,mz],np.float32); T=np.array([[i*15+j,i*15+j+1,i*15+j+15] for i in range(10) for j in range(14)]+[[i*15+j+1,i*15+j+16,i*15+j+15] for i in range(10) for j in range(14)]); add(V,T,3)
    gr=np.arange(-9,9.1,.5); m_=len(gr); add(np.array([[x,0,z] for x in gr for z in gr],np.float32),np.array([[i*m_+j,i*m_+j+1,i*m_+j+m_] for i in range(m_-1) for j in range(m_-1)]+[[i*m_+j+1,i*m_+j+m_+1,i*m_+j+m_] for i in range(m_-1) for j in range(m_-1)]),4)
    V=np.concatenate(Vs).astype(np.float32);N=np.concatenate(Ns);T=np.concatenate(Ts).astype(np.int32);M=np.concatenate(M);ex=np.concatenate(ex)
    a,y,D_=VW[view]; cam=np.array([np.sin(a)*D_,y,np.cos(a)*D_]); tgt=np.array([0,.72,{'nf':.8,'nb':-.8,'nl':1.5,'nr':-1.5,'fc':1.3,'rc':-1.3,'ru':-.8}.get(view,0)]); f=tgt-cam; f/=np.linalg.norm(f); R=np.cross(f,[0,1,0]); R/=np.linalg.norm(R); U=np.cross(R,f)
    vv=((V-cam)@np.stack([R,U,f],1)).astype(np.float32).copy(order='C'); w*=S;h*=S; Z=np.full(w*h,1e9,np.float32); id=np.full(w*h,-1,np.int32); b=np.zeros(w*h*2,np.float32); p=lambda x,t=ctypes.c_float:x.ctypes.data_as(ctypes.POINTER(t)); lib.ras(p(vv),p(T,ctypes.c_int),len(T),w,h,ctypes.c_float(h/2/np.tan(np.radians(24))),p(Z),p(id,ctypes.c_int),p(b))
    k=np.where(id>=0)[0]; t=T[id[k]]; B=b.reshape(-1,2)[k]; B=np.c_[1-B.sum(1),B][...,None]; pos=(V[t]*B).sum(1); n=(N[t]*B).sum(1); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-6); e=(ex[t]*B[...,0]).sum(1); m=M[id[k]]; vd=cam-pos; vd/=np.linalg.norm(vd,axis=1,keepdims=True); face=np.einsum('ij,ij->i',n,vd); col=np.zeros((len(k),3)); rough=np.full(len(k),.8)
    def smp(u,v): return np.zeros((0,3)) if not len(u) else cv2.remap(tex,(u/TW*tex.shape[1]-.5).astype(np.float32).reshape(-1,1),(v/TH*tex.shape[0]-.5).astype(np.float32).reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,3) if len(u)<32000 else np.concatenate([smp(u[i:i+30000],v[i:i+30000]) for i in range(0,len(u),30000)])
    g=m==0; hp=pos[g]; hn=n[g]; ww=abs(hn)**7; ww[hn[:,1]<0,1]=0; ww[:,2]*=.8; ww/=np.maximum(ww.sum(1,keepdims=True),1e-9); v=np.minimum(hv-hp[:,1],hv-.02); u=np.clip(L/2-hp[:,2],.01,L-.01); x=np.clip(hp[:,0],-WD/2+.01,WD/2-.01)
    K=smp(u,v+np.where(hp[:,0]>0,0,hv))*ww[:,:1]+smp(u,hv*2+WD/2+x)*ww[:,1:2]+smp(L+WD/2+np.where(hp[:,2]>0,x,-x),v+np.where(hp[:,2]>0,0,hv))*ww[:,2:]
    lum=K.mean(1); dk=sm(.1,.035,lum)*(np.ptp(K,1)<=.08); gl=dk*(hp[:,1]>hv*.6); rr=np.where(gl>.3,.3+(.05-.3)*gl,.28+.47*dk); ws=sm(.35,.65,e[g])[:,None]; K=K*(1-ws)+.008*ws; K[hp[:,1]<.2]*=.3; bf=face[g]<0; K[bf]=.006; col[g]=K; rough[g]=np.where(bf,.95,rr)
    g=m==1; col[g]=.008; g=m==3; col[g]=.012; rough[g]=.4
    g=m==2; zc=np.where(pos[g][:,2]>0,zf,zb); col[g]=smp(L+(.5-(pos[g][:,2]-zc)/r/2)*wh,hv*2+(.5-(pos[g][:,1]-r)/r/2)*wh); rough[g]=.35
    g=m==4; dd=np.maximum(np.maximum(abs(pos[g][:,0])-WD/2+.1,abs(pos[g][:,2])-L/2+.1),0); col[g]=(.18*(1-.75*np.exp(-dd*4)))[:,None]; n[g]=[0,1,0]
    n=np.where((np.einsum('ij,ij->i',n,vd)<0)[:,None],-n,n); sun=np.array([.42,.74,.52]); sun/=np.linalg.norm(sun); dif=np.clip(n@sun,0,1)[:,None]*.95+ (.5+.5*n[:,1:2])*.55+.12; hh=vd+sun; hh/=np.linalg.norm(hh,axis=1,keepdims=True); refl=2*np.einsum('ij,ij->i',n,vd)[:,None]*n-vd; fr=.04+.96*(1-np.clip(np.einsum('ij,ij->i',n,vd),0,1))**5; env=np.where(refl[:,1:2]>0,.45+.5*refl[:,1:2],.18); out=col*dif*1.05+env*(fr*np.clip(1-rough*1.1,0,1))[:,None]+(np.clip((n*hh).sum(1),0,1)**np.where(rough<.5,180,8)*np.where(rough<.5,.5,.02))[:,None]
    O=np.tile(np.array([.36,.47,.56]),(w*h,1)); O[k]=out; O=np.clip(O,0,1)**(1/2.2); return cv2.resize((O.reshape(h,w,3)*255).astype(np.uint8),(w//S,h//S),interpolation=cv2.INTER_AREA)
if __name__=='__main__':
    vs=sys.argv[2].split(','); s=[]
    for k in sys.argv[3:]: c=car(k); r=[draw(c,v) for v in vs]; im=np.vstack([np.hstack(r[i:i+3]) for i in range(0,len(r),3)]).copy(); cv2.putText(im,k,(4,16),0,.5,(255,255,255)); s.append(im)
    Image.fromarray(np.vstack(s)).save(sys.argv[1],quality=92)
