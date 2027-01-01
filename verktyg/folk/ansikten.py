# The finished faces straight from the front with a ruler (metres in the figure's own picture), to read off eyes (EYES in src/folkkropp.js) and mouths (MOUTHS in src/mun.js). Run in the root of the repository: python verktyg/folk/ansikten.py <folder for the pictures>
import numpy as np, struct, cv2, sys
from PIL import Image
names='rutig kappa astrid kofta dunjacka kassa varsel lila bud skinn huva lopare skum prins prinsessa hjarup'.split()
EY=dict(kassa=1.7001,rutig=1.6463,varsel=1.7250,astrid=1.4667,bud=1.6248,dunjacka=1.5754,huva=1.6968,kappa=1.6120,kofta=1.6387,lila=1.6813,lopare=1.5946,skinn=1.5715,prins=1.214,skum=1.666,prinsessa=1.3146,hjarup=1.7394)
def face(k,cy,half,S=700,light=0):
    b=open(f'src/fo_{k}.bin','rb').read(); n,a,a2,nj=struct.unpack('<4I',b[:16]); o=16+nj*4
    P=np.frombuffer(b,'<i2',n*3,o).reshape(-1,3)/16000; o+=n*6; U=np.frombuffer(b,'<u2',n*2,o).reshape(-1,2)/65535; o+=n*4; I=np.frombuffer(b,'<u2',a,o); o+=a*2; I2=np.frombuffer(b,'<u2',a2,o)
    I=(I2 if light else I).reshape(-1,3); T=np.array(Image.open(f'src/img/fo_{k}.webp').convert('RGB')); h,w=T.shape[:2]
    out=np.zeros((S,S,3),np.uint8); Z=np.full((S,S),-9.)
    px=lambda p:np.c_[(p[:,0]+half)/(2*half)*S,(cy+half-p[:,1])/(2*half)*S]
    for t in I:
        p=P[t]; 
        if p[:,2].max()<0 or p[:,1].max()<cy-half or p[:,1].min()>cy+half: continue
        q=px(p); A=np.array([q[1]-q[0],q[2]-q[0]]).T; d=np.linalg.det(A)
        if d>=-1e-9: continue
        x0,y0=np.maximum(np.floor(q.min(0)).astype(int),0); x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+1,S)
        if x1<=x0 or y1<=y0: continue
        X,Y=np.meshgrid(np.arange(x0,x1)+.5,np.arange(y0,y1)+.5); B=np.linalg.inv(A)@np.stack([X.ravel()-q[0,0],Y.ravel()-q[0,1]]); u,v=B; g=(u>=-.001)&(v>=-.001)&(u+v<=1.001)
        z=p[0,2]+u*(p[1,2]-p[0,2])+v*(p[2,2]-p[0,2]); c=U[t[0]]+u[:,None]*(U[t[1]]-U[t[0]])+v[:,None]*(U[t[2]]-U[t[0]])
        yi=Y.ravel()[g].astype(int); xi=X.ravel()[g].astype(int); z=z[g]; c=c[g]; f=z>Z[yi,xi]; yi,xi,z,c=yi[f],xi[f],z[f],c[f]; Z[yi,xi]=z; out[yi,xi]=T[np.clip(c[:,1]*h,0,h-1).astype(int),np.clip(c[:,0]*w,0,w-1).astype(int)]
    return out
def sheet(ns,half,dy,f,cols=5,S=560):
    im=[]
    for k in ns:
        cy=EY[k]-dy; o=cv2.resize(face(k,cy,half,S),(S,S)); 
        for i in range(-20,21):
            y=i*.01; r=int((half-y)/(2*half)*S)
            if 0<=r<S: cv2.line(o,(0,r),(10 if i%5 else 24,r),(255,255,0),1); cv2.line(o,(r,S-1),(r,S-(10 if i%5 else 24)),(255,255,0),1)
            if i%2==0 and 0<=r<S: cv2.putText(o,f'{(cy+y)*100:.0f}',(26,r+4),0,.38,(255,255,0),1)
        cv2.putText(o,k,(60,20),0,.6,(0,255,255),2); im.append(o)
    while len(im)%cols: im.append(im[0]*0)
    Image.fromarray(np.vstack([np.hstack(im[i:i+cols]) for i in range(0,len(im),cols)])).save(f)
if __name__=='__main__':
    sheet(names[:12],.1,.04,sys.argv[1]+'/folk.png',4,480); sheet(names[12:13],.1,.04,sys.argv[1]+'/skum.png',1,900); sheet(names[15:],.1,.04,sys.argv[1]+'/hjarup.png',1,900); sheet(names[13:15],.24,.06,sys.argv[1]+'/barn.png',2,800)
