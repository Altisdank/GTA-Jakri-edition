# titta.py <src> <name> <out prefix>  : pictures of a finished figure, straight from .bin/.webp
import numpy as np,struct,ctypes,sys
from PIL import Image
L_=ctypes.CDLL(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'ras.so'))
def load(src,name):
    b=open(f'{src}/fo_{name}.bin','rb').read(); n,k,k2,m=struct.unpack('<IIII',b[:16]); o=16; H=np.frombuffer(b,'<f4',32,o); o+=128
    P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3)/16000; o+=n*6; uv=np.frombuffer(b,'<u2',n*2,o).reshape(-1,2)/65535; o+=n*4
    f=np.frombuffer(b,'<u2',k,o).reshape(-1,3); o+=k*2; f2=np.frombuffer(b,'<u2',k2,o).reshape(-1,3); o+=k2*2
    N=np.frombuffer(b,'i1',n*3,o).reshape(-1,3)/127; o+=n*3; B=np.frombuffer(b,'u1',n*3,o).reshape(-1,3); o+=n*3; w=np.frombuffer(b,'u1',n*2,o).reshape(-1,2)/255
    T=np.array(Image.open(f'{src}/img/fo_{name}.webp').convert('RGB')); return dict(P=P,uv=uv,f=f,f2=f2,N=N,B=B,w=np.c_[w,1-w.sum(1)],J=H[:24].reshape(8,3),h=H[24],ang=H[25],T=T)
def R(ax,a):
    c,s=np.cos(a),np.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
def pose(D,p):
    # p: hipL,kneeL,hipR,kneeR (forward+), armfwdL,armfwdR, down (0..1 arms in), elbL, elbR, head yaw, head pitch
    J=D['J']; M=np.zeros((14,3,4)); M[0,:,:3]=np.eye(3)
    ch=lambda par,r,j:np.c_[par[:,:3]@r, par[:,:3]@(j-r@j)+par[:,3]]
    M[1]=ch(M[0],R('y',p.get('yaw',0))@R('x',p.get('pit',0)),J[7])
    for o,sd,s in((2,1,'L'),(8,-1,'R')):
        j=J*np.array([sd,1,1]); M[o]=ch(M[0],R('x',-p.get('hip'+s,0))@R('z',sd*p.get('ut',0)),j[0]); M[o+1]=ch(M[o],R('x',p.get('kne'+s,0)),j[1]); M[o+2]=ch(M[o+1],R('x',p.get('fot'+s,0)),j[2])
        M[o+3]=ch(M[0],R('x',-p.get('arm'+s,0))@R('z',-sd*D['ang']*p.get('ner',0)+sd*p.get('upp',0)),j[3]); M[o+4]=ch(M[o+3],R('x',-p.get('arb'+s,0)),j[4]); M[o+5]=ch(M[o+4],R('z',-sd*p.get('fin',0)),j[6])
    A=(M[D['B']]*D['w'][...,None,None]).sum(1); P=np.einsum('nij,nj->ni',A[:,:,:3],D['P'])+A[:,:,3]; N=np.einsum('nij,nj->ni',A[:,:,:3],D['N']); return P,N
def shot(D,P,N,yaw=0,pit=0,c=(0,.9,0),k=430,w=420,h=860,mode=1,light=(.35,.45,.8),ss=2,lod=0,vc=None):
    r=R('x',pit)@R('y',yaw); Q=(P-np.array(c))@r.T; n=N@r.T; V=np.c_[Q[:,0]*k*ss+w*ss/2,h*ss/2-Q[:,1]*k*ss,Q[:,2]].astype(np.float32); f=np.ascontiguousarray(D['f2' if lod else 'f']).astype(np.int32); Z=np.full(w*h*ss*ss,-1e9,np.float32); O=np.full((h*ss,w*ss,3),(140,150,160),np.uint8); l=np.array(light,np.float32); l/=np.linalg.norm(l); T=np.ascontiguousarray(D['T']); uv=D['uv'].astype(np.float32); n=np.ascontiguousarray(n,np.float32)
    p=lambda a:a.ctypes.data_as(ctypes.c_void_p); L_.ras(len(f),p(f),p(np.ascontiguousarray(V)),p(uv),p(n),p(T),T.shape[1],w*ss,h*ss,p(Z),p(O),p(l),mode,p(vc) if vc is not None else None); return np.array(Image.fromarray(O).resize((w,h),Image.BOX))
WALK=dict(ner=.75,hipL=.55,kneL=.15,hipR=-.45,kneR=.6,armL=-.5,armR=.5,arbL=.3,arbR=.5); SIT=dict(ner=.6,hipL=1.5,kneL=1.5,hipR=1.5,kneR=1.5,armL=.5,armR=.5,arbL=.9,arbR=.9); REACH=dict(ner=.3,armL=1.4,armR=.2,upp=.0,arbL=.3,arbR=1.6,yaw=.6,pit=.2)
if __name__=='__main__':
    D=load(sys.argv[1],sys.argv[2]); o=sys.argv[3]; h=D['h']; P,N=pose(D,{}); q=np.pi
    hs=lambda *a,**k:np.hstack([shot(D,*a,yaw=y,**k) for y in k.pop('ys')])
    a=np.hstack([shot(D,P,N,y,c=(0,h/2,0),k=440,h=840) for y in(0,q/4,q/2,q,-q/2)]); g=np.hstack([shot(D,P,N,y,c=(0,h/2,0),k=440,h=840,mode=0) for y in(0,q/4,q/2,q,-q/2)])
    Image.fromarray(a).save(o+'_kropp.jpg',quality=92); Image.fromarray(g).save(o+'_form.jpg',quality=90)
    c=(0,h-.17,.03); a=np.hstack([shot(D,P,N,y,c=c,k=1500,w=440,h=560) for y in(0,-.55,-1.1,q/2,q)]); g=np.hstack([shot(D,P,N,y,c=c,k=1500,w=440,h=560,mode=0) for y in(0,-.55,-1.1,q/2,q)]); Image.fromarray(np.vstack([a,g])).save(o+'_huvud.jpg',quality=92)
    r=[]
    for p in(dict(ner=1),WALK,SIT,REACH):
        PP,NN=pose(D,p); r+=[shot(D,PP,NN,y,c=(0,h/2,0),k=400,w=340,h=800) for y in(-.5,-1.35)]
    Image.fromarray(np.hstack(r[:4]+r[4:])).save(o+'_pose.jpg',quality=90)
