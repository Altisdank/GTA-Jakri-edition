# python3 -I tag_bild.py <folder with 084.bin 085.bin 086.bin> <out.webp> : the picture sheet of the train, 2048 x 1536. Prints the outline tables that src/tag.js holds.
# Boxes: lead side (4,4), middle side (4,380), nose unrolled (4,772) 1200x640, bogie (1212,772), coupler (1212,960), roof (4,1420) 1440x112. Alpha: 255 paint, 150 glass, 0 cut away.
import sys, numpy as np, cv2; from PIL import Image
D,OUT=sys.argv[1],sys.argv[2]
def load(n,b): return np.asarray(Image.open(f'{D}/{n:03d}.bin').convert('RGBA').crop(b)).astype(np.float32)
F=load(84,(606,9,1236,849)); A=load(85,(107,188,2063,557)); B=load(86,(106,170,2067,553))
def bleed(q,r=60): # colour of the nearest solid point outside the shape
    from scipy import ndimage as nd
    m=nd.binary_erosion(q[...,3]>250,iterations=2); i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return np.where(m[...,None],q[...,:3],q[...,:3][i[0],i[1]])
Fc,Ac,Bc=bleed(F),bleed(A),bleed(B)
# section: row in the front view -> half width in metres; nose: row in the side view -> column of the outline
K=.0047; FY=lambda p:1.85-(p-52)*.00481; SY=lambda y:26+(1.85-y)/.01128
SEC=dict([(52,0),(52.6,.38),(54,.6),(57,.72),(62,.82),(70,.89),(80,.95),(90,1.0),(100,1.045),(120,1.125),(140,1.19),(160,1.255),(180,1.305),(200,1.342),(220,1.374),(240,1.4),(270,1.428),(300,1.448),(340,1.465),(380,1.473),(420,1.475),(480,1.475),(540,1.467),(600,1.452),(650,1.425),(690,1.385),(720,1.35),(745,1.29),(765,1.2)])
rows=np.array(list(SEC)); W=np.array(list(SEC.values())); Y=FY(rows)
ZP=np.array([(20,340),(26,322),(27,290),(29,250),(31,222),(34,203),(38,190),(48,172),(58,156),(68,142),(78,130),(88,119),(98,110),(108,102),(118,94),(128,86),(138,79),(148,72),(158,65),(168,58),(178,52),(188,46),(198,40.5),(208,35),(218,30.5),(228,26),(238,21.5),(248,18),(258,16),(275,17),(300,21),(318,27),(332,36)],float)
zc=9.1-(np.interp(SY(Y),ZP[:,0],ZP[:,1])-15)*.009665
DD=np.interp(Y,[-1.6,.6,1.0,1.35,1.55,1.7,1.85],[2.3,2.3,2.0,1.65,1.35,1.05,.8])
arc=np.concatenate([[0],np.cumsum(np.hypot(np.diff(W),np.diff(Y)))]); V=arc/arc[-1]
print('const SEC =',[[round(float(a),3),round(float(b),3),round(float(c),3),round(float(d),2),round(float(e),4)] for a,b,c,d,e in zip(Y,W,zc,DD,V)],'; /* y, half width, nose z, nose depth, place down the unrolled nose */')
# the unrolled nose: across = angle -90..90, down = along the section
NW,NH=1200,640; v=(np.arange(NH)+.5)/NH; a=((np.arange(NW)+.5)/NW*2-1)*np.pi/2; I=lambda t:np.interp(v,V,t)[:,None]
y,w,z0,d=I(Y),I(W),I(zc),I(DD); x=w*np.sin(a)[None]; z=z0-d*(1-np.cos(a)[None]); y=np.broadcast_to(y,x.shape)
S=lambda im,u,t:cv2.remap(im,u.astype(np.float32),t.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
f=S(Fc,314.5+x/K,52+(1.85-y)/.00481); s=S(Ac,15+(9.1-z)/.009665,np.clip(SY(y),33,331))
lil=lambda q:(q[...,2]>150)&(q[...,2]-q[...,1]>35)
m=lil(f)&lil(s); g=np.median(f[m],0)/np.median(s[m],0); print('gain',g,file=sys.stderr)
rel=np.abs(x)/np.maximum(w,.05); k=np.clip((rel-.875)/.075,0,1); k=k*k*(3-2*k); k=np.where(y>1.55,np.clip((np.abs(np.degrees(np.broadcast_to(a[None],x.shape)))-52)/18,0,1),k)[...,None]
f=f/(1+(g-1)*np.clip((rel-.45)/.42,0,1)[...,None]); nose=f*(1-k)+s*k
pur=np.median(Fc[92:100,200:260].reshape(-1,3),0); roof=np.median(Ac[44:64,600:860].reshape(-1,3),0); t=np.clip((y-1.60)/.09,0,1)[...,None]; t=t*t*(3-2*t); q=np.clip(np.abs(a)/1.57,0,1)[None,:,None]; nose=nose*(1-t)+(pur*(1-q)+roof*q)*t # the top is seen too flat in both views: plain paint
# glass on the nose: the windscreen as one shape in the front view, and the side window of the cab
def poly(p,shape,blur=1.2):
    q=np.zeros(shape,np.uint8); cv2.fillPoly(q,[(np.array(p,float)*16).round().astype(np.int32)],255,lineType=cv2.LINE_AA,shift=4); return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),blur)
fx,fy=314.5+x/K,52+(1.85-y)/.00481
scr=poly([(140,175),(150,152),(200,138),(315,132),(430,138),(480,152),(490,175),(495,300),(487,400),(470,450),(430,485),(315,500),(200,485),(160,450),(143,400),(135,300)],F.shape[:2]); gN=S(scr,fx,fy)*(1-k[...,0])
sw=poly([(247,216),(276,216),(276,127),(266,127),(258,135)],A.shape[:2]); gN=np.maximum(gN,S(sw,15+(9.1-z)/.009665,SY(y))*k[...,0])
# glass along the sides
def rr(L,shape,r=9):
    q=np.zeros(shape,np.float32)
    for x0,y0,x1,y1 in L:
        t=np.zeros((shape[0]*4,shape[1]*4),np.uint8); R=r*4; X0,Y0,X1,Y1=[int(c*4) for c in (x0,y0,x1,y1)]; cv2.rectangle(t,(X0+R,Y0),(X1-R,Y1),255,-1); cv2.rectangle(t,(X0,Y0+R),(X1,Y1-R),255,-1)
        for cx in (X0+R,X1-R):
            for cy in (Y0+R,Y1-R): cv2.circle(t,(cx,cy),R,255,-1)
        q=np.maximum(q,cv2.resize(t,shape[::-1],interpolation=cv2.INTER_AREA)/255.)
    return q
wa=[(p,129,q,210) for p,q in [(412,470),(504,565),(753,850),(880,985),(1018,1124),(1156,1253),(1287,1380),(1582,1689),(1724,1825)]]+[(p,124,q,214) for p,q in [(609,641),(670,702),(1424,1457),(1485,1518)]]+[(300,111,332,177)]
wb=[(p,133,q,214) for p,q in [(131,242),(281,389),(603,701),(736,836),(872,974),(1012,1113),(1149,1246),(1279,1368),(1573,1682),(1722,1832)]]+[(p,127,q,222) for p,q in [(453,490),(516,553),(1409,1446),(1473,1510)]]
gA,gB=rr(wa,A.shape[:2]),rr(wb,B.shape[:2])
cut=lambda L,shape:np.maximum.reduce([poly(p,shape,.6) for p in L])
cA=cut([[(228,400),(233,317),(250,294),(270,285),(497,284),(513,293),(530,317),(542,340),(542,400)],[(1578,400),(1583,335),(1603,298),(1624,285),(1822,284),(1838,292),(1852,310),(1866,329),(1866,400)]],A.shape[:2])
cB=cut([[(93,400),(95,328),(115,302),(138,296),(363,295),(381,302),(399,324),(411,345),(411,400)],[(1555,400),(1560,335),(1575,312),(1592,302),(1835,298),(1850,310),(1865,330),(1875,352),(1875,400)]],B.shape[:2])
cN=S(cA,15+(9.1-z)/.009665,SY(y))*k[...,0]
def al(g,c=None): r=255-105*g; return r if c is None else r*(1-c)
T=np.zeros((1536,2048,4),np.float32); T[...,:3]=(90,70,130); T[...,3]=255
def put(im,a,x,y): T[y:y+im.shape[0],x:x+im.shape[1],:3]=im; T[y:y+im.shape[0],x:x+im.shape[1],3]=a
put(Ac,al(gA,cA),4,4); put(Bc,al(gB,cB),4,380); put(nose,al(gN,cN),4,772)
# bogie: frame without the lower half of the wheels (they are real), coupler, roof
b=B[270:383,1562:1864].copy(); H,L=b.shape[:2]; m=b[...,3]/255; cx=[1621-1562,1807-1562]; yy,xx=np.mgrid[:H,:L]
r=np.minimum(np.hypot(xx-cx[0],yy-65),np.hypot(xx-cx[1],yy-65)); m=m*np.where((r<50)&(r>24)&(yy>82),0,1)*np.where((r>37)&((xx<cx[0])|(xx>cx[1])),0,1)*np.where((xx<cx[0]-36)|(xx>cx[1]+36),0,1)
lum=b[...,:3].sum(-1)/3; m=m*(yy>24)*(yy<91); q,_=cv2.connectedComponents((m>.5).astype(np.uint8))[1],0; m=m*(q==np.argmax(np.bincount(q[m>.5]))); up=lambda q,k:cv2.resize(q,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
put(np.clip(up(bleed(np.dstack([b[...,:3],m*255])),1.6),0,255),np.where(up(m,1.6)>.5,255,0),1212,772)
c=F[636:726,240:392]; put(np.clip(up(c[...,:3],1.6),0,255),255,1212,960)
rng=np.random.default_rng(3); RW,RH=1440,112; base=np.median(Ac[44:64,600:860].reshape(-1,3),0); n=cv2.resize(rng.normal(0,1,(28,360)).astype(np.float32),(RW,RH))*2.2+cv2.resize(rng.normal(0,1,(8,30)).astype(np.float32),(RW,RH),interpolation=cv2.INTER_CUBIC)*3
r=np.repeat(base[None,None],RH,0).repeat(RW,1)+n[...,None]; r[:34]*=.62; r[34:36]*=.45; r[36:37]*=1.25
for i in range(0,34,5): r[i:i+1]*=1.3
for i in range(0,RW,120): r[:,i:i+1]*=.5; r[:,i+1:i+2]*=1.22
for i in range(10,RW,20): cv2.circle(r,(i,42),1,tuple(float(q) for q in base*1.5),-1); cv2.circle(r,(i,104),1,tuple(float(q) for q in base*.55),-1)
for i in (200,560,1010,1290): r[54:88,i:i+46]*=.7; r[56:86,i+2:i+44]*=1.55; r[56:57,i+2:i+44]*=1.3
put(r,255,4,1420)
T=np.clip(T,0,255).astype(np.uint8); Image.fromarray(T,'RGBA').save(OUT,quality=int(sys.argv[3]) if len(sys.argv)>3 else 84,method=6,exact=True,alpha_quality=90)
