import numpy as np, cv2
from PIL import Image
from scipy import ndimage as N
s=.001206; D=np.load('mesh.npz'); P,n,f,uv=[D[k] for k in('P','n','f','uv')]; W=2048
def fill(a):    # colours spread out past the outline, so that nothing white gets in
    m=N.binary_erosion(a[...,3]>250,iterations=3); i=N.distance_transform_edt(~m,return_distances=False,return_indices=True); return a[...,:3][i[0],i[1]].astype(np.float32)
A={k:np.array(Image.open(k+'.png').convert('RGBA')) for k in('front','side','back')}
q_=A['front'][...,:3].copy(); Y_,X_=np.mgrid[0:1536,0:1024]; d_=np.abs(X_-512); dk=(q_.astype(int).max(2)<105)&(((Y_>=128)&(Y_<190)&(d_>46)&(d_<62))|((Y_>=186)&(Y_<216)&(d_>16)&(d_<60)))
dk=0
fr,bk,sa=fill(A['front']),fill(A['back']),fill(A['side'])
b=A['side'].copy(); # the side without the hand and cuff: trousers from further down
for y in range(700,885): 
    q=880+(y-700)//2; b[y,405:600]=b[q,405+(0 if True else 0):600]; b[y,:,3]=np.where(np.arange(1024)<410+(y-700)*.05,0,b[y,:,3])
for y in range(640,700): b[y,465:560]=b[y,410:505] if True else 0
sb=fill(b); c=A['side'].copy(); r_=c[...,:3].astype(int); yy_=np.arange(1536)[:,None]; bad=(yy_>262)&(yy_<705)&~((r_[...,2]>r_[...,0]*1.5)&(r_[...,2]>55)); bad=N.binary_dilation(bad,iterations=5)&(yy_>262)&(yy_<705); c[...,3]=np.where(bad,0,c[...,3]); c[...,3]=np.where((yy_>705)&(yy_<880)&((np.arange(1024)[None]<422)|(r_[...,0]<r_[...,2]*1.05)),0,c[...,3]); sl=fill(c); g=lambda a:cv2.GaussianBlur(a,(0,0),.6)
# back picture has slightly other tones; bring front and side in line with it is not needed
pos=np.zeros((W,W,3),np.float32); nor=np.zeros_like(pos); hit=np.zeros((W,W),bool)
for t in f:
    q=uv[t]*W-.5; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); X,Y=np.meshgrid(np.arange(x0,min(x1,W)),np.arange(y0,min(y1,W)))
    a,b_,c=q; d=(b_[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b_[1]-a[1])
    if abs(d)<1e-9: continue
    u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d; v=((b_[0]-a[0])*(Y-a[1])-(X-a[0])*(b_[1]-a[1]))/d; w=1-u-v; e=-.02; m=(u>=e)&(v>=e)&(w>=e)
    B=np.stack([w[m],u[m],v[m]],1); pos[Y[m],X[m]]=B@P[t]; nor[Y[m],X[m]]=B@n[t]; hit[Y[m],X[m]]=True
p=pos[hit]; q=nor[hit]; q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)
px=p[:,0]/s+512; py=1500-p[:,1]/s; pz=520-p[:,2]/s
def smp(im,x,y):
    n=len(x); m=int(np.ceil(n/8192))*8192; X=np.zeros(m,np.float32); Y=X.copy(); X[:n]=x; Y[:n]=y; return cv2.remap(im,X.reshape(-1,8192),Y.reshape(-1,8192),cv2.INTER_CUBIC).reshape(m,3)[:n]
arm=lambda px,py:np.abs(px-512)>np.interp(py,[280,455,500,540,620,700,870],[142,148,160,168,195,228,258]); isarm=arm(px,py)&(py>280)&(py<875)
F=smp(fr,px,py); Bk=smp(bk,1024-px,py+3); 
side=smp(sb,pz,py); sarm=smp(sl,pz,py); Sd=np.where(isarm[:,None],sarm,np.where((py<600)[:,None],smp(sa,pz,py),side))
strapzone=(py>255)&(py<620)&~isarm&(q[:,2]>.0); 
hz=np.where(py<262,np.maximum(np.hypot(q[:,0],q[:,2]),.05),1); hz=np.where((py<112),1,hz); wf=np.clip(q[:,2]/hz,0,1); wb=np.clip(-q[:,2]/hz,0,1); ws=np.abs(q[:,0]/hz)*.92
face=(py>100)&(py<236); lim=np.interp(py,[100,114,126,170,186,200,212,222,236],[64,62,48,46,42,34,22,18,16]); k=np.clip((lim-np.abs(px-512))/np.interp(py,[180,200],[15,8])+.5,0,1); on=face&(p[:,2]>.02); wf=np.where(on,k*1.5,wf); ws=np.where(on,(1-k)*1.5,ws)
pack=(p[:,2]<-.1)&(py>325)&(py<635); ws=np.where(pack,ws*1.1,ws); 
wf,wb,ws=[(np.maximum(w,0)+1e-3)**9 for w in(wf,wb,ws)]; top=wf+wb+ws
C=(F*wf[:,None]+Bk*wb[:,None]+Sd*ws[:,None])/top[:,None]
d=np.abs(px-512); tk=np.clip((q[:,1]-.35)/.2,0,1)*((py>236)&(py<335)&(d>62)&(d<165)&(p[:,2]>-.115)); C=C*(1-tk[:,None])+smp(fr,px,np.maximum(py,266)+np.clip((pz-540)*.25,0,14))*tk[:,None]
sk=(C[:,0]>C[:,2]*1.25)&(py>105)&(py<262); mn=C.mean(1); 
im=np.zeros((W,W,3),np.float32); im[hit]=C; i=N.distance_transform_edt(~hit,return_distances=False,return_indices=True); im=im[i[0],i[1]]
# the game's own light adds contrast and colour, so the picture gets less of both; skin is evened out
im=np.clip(im,0,255); r_,g_,b_=im[...,0],im[...,1],im[...,2]; hy=np.zeros((W,W),np.float32); hy[hit]=py; hy=hy[i[0],i[1]]; hz_=np.zeros((W,W),np.float32); hz_[hit]=pz; hz_=hz_[i[0],i[1]]
skin=((r_>105)&(r_>b_*1.35)&(r_<b_*3.2)&(g_>b_*1.05)&(((hy>105)&(hy<262))|((hy>690)&(hy<880)))).astype(np.float32); skin=cv2.GaussianBlur(cv2.erode(skin,np.ones((3,3))),(0,0),2)[...,None]
sm=cv2.bilateralFilter(im,0,26,7); wide=cv2.GaussianBlur(im*skin,(0,0),28)/np.maximum(cv2.GaussianBlur(np.repeat(skin,3,2),(0,0),28),.02); s2=sm*.55+wide*.45; s2=255*(np.clip(s2,0,255)/255)**.74; g0=im.mean(2,keepdims=True); c2=255*(np.clip(g0+(im-g0)*.88,0,255)/255)**.86; im=c2*(1-skin)+s2*skin
Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save('atlas.png'); print('atlas',hit.mean())

D=dict(P=P.round(5).tolist(),n=n.round(4).tolist(),f=f.tolist(),uv=uv.round(5).tolist()); import json; json.dump(D,open('mesh.json','w'))

# joints (picture pixels -> metres) and weights: bones 0 torso 1 head, left 2 thigh 3 shin 4 foot 5 upper arm 6 forearm 7 fingers, right 8..13
W_=lambda x,y,z:np.array([(x-512)*s,(1500-y)*s,(520-z)*s]); J=dict(hipL=W_(590,785,500),kneL=W_(622,1090,506),ankL=W_(642,1418,532),shL=W_(655,325,548),elL=W_(752,528,540),wrL=W_(853,712,498))
X=P[:,0]/s; ax=np.abs(X); y=1500-P[:,1]/s; z=520-P[:,2]/s; st=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); off=np.where(X>0,2,8)
A0=np.zeros(len(P),int); B0=np.zeros(len(P),int); w=np.zeros(len(P))
def put(m,a,b,t): A0[m]=(a if np.isscalar(a) else a[m]); B0[m]=(b if np.isscalar(b) else b[m]); w[m]=t[m]
put(np.ones(len(P),bool),0,0,np.zeros(len(P)))
lim=np.interp(y,[280,455,500,540,620,700,870],[142,148,160,168,195,228,258]); wd=np.interp(y,[280,430,490],[34,30,3]); ta=st(-wd,wd*1.1,ax-lim); armz=(y>262)&(y<880)&~((z>602)&(y<640)); m=armz&(ta>0); put(m,0,off+3,ta)
sh,el,wr=[J[k][:2]/s for k in('shL','elL','wrL')]; Q=np.c_[ax,P[:,1]/s]; u=(wr-sh)/np.linalg.norm(wr-sh); al=(Q-el)@u; m=armz&(ta>=.999)&(al>-60); put(m,off+3,off+4,st(-38,38,al)); m=armz&(ta>=.999)&(y>770); put(m,off+4,off+5,st(782,806,y)); th=armz&(ta>=.999)&(y>735)&(z<452)&(y<835)&(ax<350); A0[th]=B0[th]=(off+4)[th]
k=y-ax*.35; m=~armz&(y>640)|(~(ta>0)&(y>690)); leg=m&(k>640); put(leg,0,off,st(662,775,k)); m=(y>1000)&~(ta>0); put(m,off,off+1,st(1050,1130,y)); m=(y>1380)&~(ta>0); put(m,off+1,off+2,st(1392,1420,y))
mh=(y<275)&(ax<75); put(mh,0,1,1-st(226,262,y+(z-505)*-.12))
import struct
q=lambda a,t,k:np.clip(np.round(a*k),np.iinfo(t).min,np.iinfo(t).max).astype(t).tobytes()
tr=f.astype(np.uint16); o=struct.pack('<II',len(P),len(tr)*3)+q(P,np.int16,16000)+q(uv,np.uint16,65535)+tr.tobytes()+q(n,np.int8,127)+np.c_[A0,B0].astype(np.uint8).tobytes()+q(w,np.uint8,255)
R='/home/user/TAF-Jakri-edition/src/'; open(R+'hjalte.bin','wb').write(o); Image.open('atlas.png').save(R+'img/hjalte.webp',quality=88,method=6); print({k:v.round(4).tolist() for k,v in J.items()},len(o))
