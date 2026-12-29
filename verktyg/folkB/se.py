# se.py name -> se_<name>_{body,pose,face}.jpg from out/fo_name.bin
import numpy as np,ctypes,struct,sys,os
from PIL import Image
K=os.path.dirname(os.path.abspath(__file__)); H=os.environ.get('ARB',os.getcwd()); C=ctypes.CDLL(H+'/ras.so'); p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def load(n,d=H+'/out'):
    b=open(f'{d}/fo_{n}.bin','rb').read(); N,k,k2,_=struct.unpack('<4I',b[:16]); o=16; h=np.frombuffer(b,'<f4',32,o); o+=128
    def g(t,c,m):
        nonlocal o; a=np.frombuffer(b,t,c*m,o); o+=a.nbytes; return a.reshape(c,m) if m>1 else a
    P=g('<i2',N,3)/16000; uv=g('<u2',N,2)/65535; f=g('<u2',k,1).reshape(-1,3).astype(np.int32); f2=g('<u2',k2,1).reshape(-1,3).astype(np.int32); n_=g('i1',N,3)/127; B=g('u1',N,3).astype(int); w=g('u1',N,2)/255.; w=np.c_[w,1-w.sum(1)]
    assert o==len(b); return dict(P=P,uv=uv,f=f,f2=f2,n=n_,B=B,w=w,J=h[:24].reshape(8,3).astype(float),h=h[24],ang=h[25],T=np.array(Image.open(f'{d}/img/fo_{n}.webp').convert('RGB')).copy())
def R(ax,a):
    x,y,z=np.array(ax,float)/np.linalg.norm(ax); c,s=np.cos(a),np.sin(a); K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]]); return np.eye(3)*1+s*K+(1-c)*K@K
def pose(D,thigh=(0,0),knee=(0,0),arm=(0,0),down=(1,1),elbow=(0,0),fing=(0,0),head=0,lean=0):
    J=D['J'];M=[None]*14
    def ab(par,r,c): A=np.eye(4); A[:3,:3]=r; A[:3,3]=c-r@c; return par@A
    M[0]=np.eye(4); M[1]=ab(M[0],R((0,1,0),head),J[7])
    for k,(o,s) in enumerate(((2,1),(8,-1))):
        q=J*np.array([s,1,1]); X=(1,0,0)
        M[o]=ab(M[0],R(X,-thigh[k]),q[0]); M[o+1]=ab(M[o],R(X,knee[k]),q[1]); M[o+2]=ab(M[o+1],R(X,-knee[k]*.0),q[2])
        M[o+3]=ab(M[0],R(X,-arm[k])@R((0,0,1),-s*D['ang']*down[k]),q[3]); M[o+4]=ab(M[o+3],R(X,-elbow[k]),q[4]); M[o+5]=ab(M[o+4],R((0,0,1),-s*fing[k]),q[6])
    M=np.array(M); W=(M[D['B']]*D['w'][...,None,None]).sum(1); P=np.einsum('nij,nj->ni',W[:,:3,:3],D['P'])+W[:,:3,3]; n=np.einsum('nij,nj->ni',W[:,:3,:3],D['n']); return P,n
def draw(D,P,n,items,w,h,fov=22,cam=(0,.9,5.6),at=(0,.9,0),mode=0,lite=0,ss=2):
    w*=ss;h*=ss; out=np.empty((h,w,3),np.float32); out[:]=(150,163,172); zb=np.zeros((h,w),np.float32); F=h/2/np.tan(np.radians(fov/2)); cam=np.array(cam,float); d=np.array(at)-cam; d/=np.linalg.norm(d); r=np.cross(d,(0,1,0)); r/=np.linalg.norm(r); u=np.cross(r,d); T=np.ascontiguousarray(D['T'])
    for a,dx in items:
        q=R((0,1,0),a); X=P@q.T+np.array([dx,0,0])-cam; N_=np.ascontiguousarray((n@q.T).astype(np.float32)); z=X@d; s=np.ascontiguousarray(np.c_[w/2+F*(X@r)/z,h/2-F*(X@u)/z,1/z].astype(np.float32)); f=np.ascontiguousarray(D['f2' if lite else 'f']); U=np.ascontiguousarray(D['uv'].astype(np.float32)); C.ras(len(f),p(f),p(s),p(U),p(N_),p(T),T.shape[0],w,h,p(out),p(zb),mode)
    return np.array(Image.fromarray(out.astype(np.uint8)).resize((w//ss,h//ss),Image.LANCZOS))
if __name__=='__main__':
    for n in sys.argv[1:]:
        D=load(n); P,N=D['P'],D['n']; A=[(a,(i-2)*.86) for i,a in enumerate((0,.7,1.57,2.5,3.14))]
        Image.fromarray(draw(D,P,N,A,1500,760,at=(0,.92,0),cam=(0,1.05,5.3))).save(f'{H}/se_{n}_body.jpg',quality=92)
        y=D['J'][7][1]+.10; g=[draw(D,P,N,[(a,0)],500,560,cam=(0,y+.02,1.5),at=(0,y,0),fov=16) for a in(0,-.65,1.57)]; Image.fromarray(np.hstack(g)).save(f'{H}/se_{n}_face.jpg',quality=93)
        g=[]
        for a,k in ((.5,dict(thigh=(.55,-.4),knee=(.1,.7),arm=(-.5,.5),elbow=(.3,.6))),(-.9,dict(thigh=(.55,-.4),knee=(.1,.7),arm=(-.5,.5),elbow=(.3,.6))),(.4,dict(arm=(2.6,2.6),elbow=(.3,.3))),(.6,dict(thigh=(1.5,1.5),knee=(1.5,1.5),arm=(.6,.6),elbow=(.9,.9))),(2.6,dict(thigh=(.9,-.5),knee=(1.2,1.),arm=(-.9,.9),elbow=(1.4,1.4)))): q=pose(D,**k); g.append(draw(D,*q,[(a,0)],300,640,at=(0,1.,0),cam=(0,1.15,6.2)))
        Image.fromarray(np.hstack(g)).save(f'{H}/se_{n}_pose.jpg',quality=92)
        g=[draw(D,P,N,[(0,-.5),(1.57,.05),(3.14,.55)],700,640,mode=1,at=(0,.92,0),cam=(0,1.05,5.6)),draw(D,P,N,[(0,-.3),(1.57,.3)],500,640,mode=0,lite=1,at=(0,.92,0),cam=(0,1.05,5.6))]; Image.fromarray(np.hstack(g)).save(f'{H}/se_{n}_grey.jpg',quality=92)
