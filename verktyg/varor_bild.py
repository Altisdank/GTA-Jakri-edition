# python3 -I varor_bild.py <folder with 087.bin 089.bin ... 095.bin> <old varor.webp> <out varor.webp> <out varor.json> [quality]
# The goods of the food shop on one sheet, 2048 x 2048. Real sheets where there are any, the older small drawings for the rest, and a few painted here. Alpha is no cut-out: 255 = as painted, 128 = may be given another colour.
# json: name -> [x, y, w, h, brightness of the paint that can be changed, outline]. Outline: bottles = half width / width, bags = [left, right], from the top down.
import sys, json, numpy as np, cv2; from PIL import Image, ImageDraw, ImageFont
D,OLD,OUT,JS=sys.argv[1:5]; Q=int(sys.argv[5]) if len(sys.argv)>5 else 82; from scipy import ndimage as nd
def sheet(n): # cut to its box and laid out 790 high: the points below are in that size
    i=Image.open(f'{D}/{n:03d}.bin').convert('RGBA'); a=np.asarray(i); b=np.argwhere(a[...,3]>128); (y0,x0),(y1,x1)=b.min(0),b.max(0)+1; a=a[y0:y1,x0:x1].astype(np.float32); return a,(y1-y0)/790.
def bleed(q): m=nd.binary_erosion(q[...,3]>245,iterations=2); i=nd.distance_transform_edt(~m,return_distances=False,return_indices=True); return np.where(m[...,None],q[...,:3],q[...,:3][i[0],i[1]])
def quad(im,k,p,w,h): return cv2.warpPerspective(im,cv2.getPerspectiveTransform(np.float32(np.array(p,float)*k),np.float32([[0,0],[w*2,0],[w*2,h*2],[0,h*2]])),(w*2,h*2),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).reshape(h,2,w,2,-1).mean((1,3))
def fit(im,w,h): return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA if im.shape[1]>w else cv2.INTER_LANCZOS4)
def hsv(q): return cv2.cvtColor(np.clip(q/255,0,1).astype(np.float32),cv2.COLOR_RGB2HSV)
def rgb(q): return cv2.cvtColor(q.astype(np.float32),cv2.COLOR_HSV2RGB)*255
def hue(q,a,b,s=.3,v=.12): # soft choice of one colour: hue in degrees
    t=hsv(q); c,w=(a+b)/2,(b-a)/2; d=np.abs((t[...,0]-c+180)%360-180); return np.clip((w-d)/10+.5,0,1)*np.clip((t[...,1]-s)/.12,0,1)*np.clip((t[...,2]-v)/.08,0,1)
def poly(sh,L,blur=1.5):
    q=np.zeros(sh[:2],np.uint8)
    for p in L: cv2.fillPoly(q,[np.int32(np.array(p)*np.array([sh[1],sh[0]]))],255,cv2.LINE_AA)
    return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),blur)
def ell(sh,L,blur=1.5):
    q=np.zeros(sh[:2],np.uint8)
    for x,y,a,b in L: cv2.ellipse(q,(int(x*sh[1]),int(y*sh[0])),(int(a*sh[1]),int(b*sh[0])),0,0,360,255,-1,cv2.LINE_AA)
    return cv2.GaussianBlur(q.astype(np.float32)/255,(0,0),blur)
IT={}
def add(n,im,mask=None,out=None): IT[n]=[np.clip(im,0,255),np.zeros(im.shape[:2],np.float32) if mask is None else np.clip(mask,0,1),out]
def lathe(a,n=22): # half widths from the top down, as part of the whole width
    m=a[...,3]>128; h=m.shape[0]; w=[m[min(h-1,int((i+.5)*h/(n)))].sum()/m.shape[1]/2 for i in range(n)]; return [round(float(v),3) for v in w]
def pouch(a,n=9):
    m=a[...,3]>128; h=m.shape[0]; r=[]
    for i in range(n): x=np.where(m[int(h*(.018+.964*i/(n-1)))])[0]; r.append([round(float(x.min()/m.shape[1]),3),round(float((x.max()+1)/m.shape[1]),3)])
    return r
# ---- from the sheets
a,k=sheet(89); W,H=440,400; th=((np.arange(W)+.5)/W*2-1)*np.radians(80); v=(np.arange(H)+.5)/H; X=np.repeat((271+266*np.sin(th))[None],H,0)*k; Y=(121+v[:,None]*(674-121)+np.cos(th)[None]*(52+10*v[:,None]))*k
b=cv2.remap(a[...,:3],X.astype(np.float32),Y.astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_CUBIC); add('bonor',b,hue(b,195,235))
a,k=sheet(92); c=bleed(a); f=quad(c,k,[(83,97),(578,48),(575,728),(82,781)],364,500); add('flingor',f,hue(f,36,58,.55,.5)*(1-poly(f.shape,[[(0.02,.50),(.1,.47),(.27,.40),(.5,.36),(.75,.38),(.9,.42),(.97,.56),(.9,.75),(.7,.9),(.3,.9),(.05,.72)]],3)))
s=quad(c,k,[(6,54),(76,92),(76,780),(5,748)],64,500); add('flingor2',s,hue(s,36,58,.5,.4))
a,k=sheet(90); f=fit(bleed(a),410,500); add('chips',f,hue(f,34,60,.5,.2)*(1-poly(f.shape,[[(.12,.66),(.18,.5),(.3,.5),(.37,.42),(.52,.42),(.7,.34),(.84,.33),(.85,.46),(.9,.54),(.86,.68),(.7,.8),(.5,.88),(.3,.88),(.13,.8)]],4)),pouch(a))
a,k=sheet(95); f=fit(bleed(a),416,500); m=np.maximum(hue(f,340,372,.5,.2),hue(f,318,345,.4,.4))*(1-poly(f.shape,[[(.14,.78),(.16,.6),(.35,.5),(.4,.43),(.6,.43),(.85,.55),(.86,.73),(.7,.76),(.66,.9),(.36,.9),(.34,.82)]],2)); add('godis',f,m,pouch(a))
a,k=sheet(91); f=fit(bleed(a),270,500); add('choklad',f,hue(f,255,305,.2,.15),pouch(a))
a,k=sheet(94); a=a[int(57*k):]; f=fit(bleed(a),348,500); add('gurka',f,None,lathe(a))
a,k=sheet(93); a=a[int(13*k):]; f=fit(bleed(a),204,500); r=hue(f,340,375,.55,.35)*poly(f.shape,[[(0,0),(1,0),(1,.09),(0,.09)],[(0,.40),(1,.40),(1,.67),(0,.67)]],1); q=hsv(f); w=(q[...,1]<.45)&(q[...,2]>.55)&(poly(f.shape,[[(0,.55),(.35,.555),(.62,.545),(.8,.50),(1,.45),(1,.58),(.6,.62),(.3,.672),(0,.672)]],1)>.3)
L=poly(f.shape,[[(0,.388),(.3,.398),(.7,.398),(1,.388),(1,.655),(.7,.668),(.3,.668),(0,.655)]],.8); q=hsv(f); dots=np.clip((.6-q[...,1])/.2,0,1)*np.clip((q[...,2]-.55)/.2,0,1)*(np.arange(500)[:,None]<277)*(np.abs(np.arange(204)-102)<80)*(1-(np.arange(500)[:,None]>243)*(np.arange(204)>134))
sh=cv2.GaussianBlur(np.median(q[215:232,:,2],0)[None].repeat(3,0).astype(np.float32),(0,0),5)[:1]; lab=np.stack([np.full((500,204),181),np.full((500,204),.88),np.clip(sh*.84,.2,1).repeat(500,0)],-1); t=q.copy(); t[...,0]=182; t[...,1]=np.clip(q[...,1]*.92,0,1); t[...,2]=q[...,2]*.86; r=np.maximum(r,hue(f,335,380,.3,.12))*(np.arange(500)[:,None]<62)
f=f*(1-r[...,None])+rgb(t)*r[...,None]; f=f*(1-L[...,None])+rgb(lab)*L[...,None]; f=f+(np.array([240,250,250])-f)*(dots*L)[...,None]; r=np.maximum(r,L*(1-dots)); o=lathe(a); add('cola',f,r,o)
q=hsv(f); liq=poly(f.shape,[[(0,.225),(1,.225),(1,1),(0,1)]],3)*(1-L); t=q.copy(); hi=np.clip((q[...,2]-.62)/.3,0,1)*np.clip((.5-q[...,1])/.3,0,1); t[...,0]=38; t[...,1]=.86*(1-hi*.8); t[...,2]=np.clip(q[...,2]*1.1+.45,0,1); g=f*(1-liq[...,None])+rgb(t)*liq[...,None]; add('lemonad',g,r,o)
a,k=sheet(87); c=bleed(a); f=quad(c,k,[(134,306),(482,226),(510,720),(149,783)],350,470); add('pase',f); add('pase2',quad(c,k,[(22,226),(129,303),(143,780),(4,712)],110,470))
an=np.radians(19); u,vv=np.array([np.cos(an),-np.sin(an)]),np.array([np.sin(an),np.cos(an)]); C=np.array([163.,166.]); P=[C-u*82-vv*137,C+u*82-vv*137,C+u*82+vv*137,C-u*82+vv*137]; q=hsv(quad(c,k,P,140,230)); q[...,1]*=.74; q[...,2]*=.95; add('bröd',rgb(q))
# ---- the older small drawings, twice the size
o_=np.asarray(Image.open(OLD).convert('RGBA')).astype(np.float32)
def old(x,y,w,h,W,H): q=o_[y+1:y+h-1,x+1:x+w-1]; f=fit(bleed(q) if q[...,3].min()<200 else q[...,:3],W,H); return f+(f-cv2.GaussianBlur(f,(0,0),2))*.6,q
f,_=old(3,3,240,250,480,500); add('pizza',f,hue(f,190,235,.35)); f,_=old(625,3,122,250,244,500); add('mjolk',f,hue(f,200,240,.4)); f,_=old(744,515,122,250,244,500); add('juice',f); f,_=old(599,259,160,250,320,500); add('kaffe',f,hue(f,120,170,.35,.08)); f,_=old(217,259,200,212,400,400); add('tomater',f)
f,q=old(765,259,102,250,204,500); add('olja',f,None,lathe(q)); f,q=old(753,3,116,250,232,500); add('ketchup',f,None,lathe(q))
# ---- painted here
SS=3
def canvas(w,h,c): i=Image.new('RGB',(w*SS,h*SS),c); return i,ImageDraw.Draw(i),lambda *v:[int(x*SS) for x in v]
def done(i,w,h): return np.asarray(i.resize((w,h),Image.LANCZOS)).astype(np.float32)
def grad(w,h,l): xs=np.interp(np.linspace(0,1,w),[p for p,_ in l],np.arange(len(l))); return np.stack([np.interp(xs,np.arange(len(l)),[c[j] for _,c in l]) for j in range(3)],-1)[None].repeat(h,0).astype(np.float32)
B='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
def font(s):
    for p in (B,'/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
        try: return ImageFont.truetype(p,int(s*SS))
        except OSError: pass
    return ImageFont.load_default()
def round_(f): h,w=f.shape[:2]; x=(np.arange(w)+.5)/w*2-1; return f*(.62+.38*np.sqrt(np.maximum(0,1-(x*.96)**2)) +.10*np.exp(-((x+.45)/.12)**2))[None,:,None]
i,d,s=canvas(400,400,(20,150,150)); d.polygon(s(0,0,400,0,400,120,0,260),fill=(38,176,172)); d.polygon(s(0,330,400,210,400,400,0,400),fill=(12,120,124))
for x,y,r in [(205,205,96)]: d.ellipse(s(x-r,y-r,x+r,y+r),fill=(244,196,60)); d.ellipse(s(x-r+9,y-r+9,x+r-9,y+r-9),fill=(252,240,200)); [d.pieslice(s(x-r+16,y-r+16,x+r-16,y+r-16),g*45+3,g*45+42,fill=(247,205,70)) for g in range(8)]
for x,y,r in [(90,90,16),(130,56,10),(300,80,20),(338,120,9),(270,48,8),(70,330,14),(330,320,18),(110,360,8)]: d.ellipse(s(x-r,y-r,x+r,y+r),fill=(190,238,232))
f=done(i,400,400); add('lask',f,hue(f,165,195,.35))
def bottle(name,body,lab,cap,word,out,pic):
    i,d,s=canvas(200,460,body); d.rectangle(s(0,0,200,88),fill=cap); [d.line(s(x,30,x,86),fill=tuple(int(c*.8) for c in cap),width=SS*2) for x in range(6,200,9)]; d.rounded_rectangle(s(-10,170,210,400),12*SS,fill=lab); pic(d,s); F=font(27); d.text((100*SS,205*SS),word,font=F,fill=(255,255,255),anchor='mm'); f=round_(done(i,200,460)); add(name,f,hue(f,195,240,.3) if name=='schampo' else hue(f,75,130,.3),out)
bottle('schampo',(238,240,244),(44,92,176),(52,104,190),'SCHAMPO',[.2,.2,.2,.2,.2,.36,.45,.49]+[.5]*13+[.47],lambda d,s:[d.ellipse(s(x-r,y-r,x+r,y+r),outline=(210,228,250),width=SS*3) for x,y,r in [(70,300,30),(118,275,18),(130,325,34),(90,355,16)]])
def leaf(d,s): [d.polygon(s(100,365,100+a*70,300-abs(a)*10,100+a*95,250+abs(a)*30,100+a*40,275),fill=(214,236,190)) for a in (-.9,-.35,.35,.9)]
bottle('disk',(196,224,120),(70,138,52),(250,250,246),'DISKMEDEL',[.13,.13,.13,.18,.18,.3,.42,.48]+[.5]*5+[.46,.44,.45,.48,.5,.5,.5,.5,.48],leaf)
i,d,s=canvas(420,110,(244,246,248)); d.polygon(s(0,0,170,0,110,110,0,110),fill=(38,96,176)); d.polygon(s(170,0,200,0,140,110,110,110),fill=(208,50,46)); d.text((285*SS,42*SS),'TANDKRÄM',font=font(32),fill=(32,70,140),anchor='mm'); d.text((285*SS,80*SS),'frisk mint',font=font(18),fill=(60,140,120),anchor='mm'); d.ellipse(s(30,25,90,85),fill=(236,246,250)); f=done(i,420,110); add('tandkram',f,hue(f,195,235,.4))
i,d,s=canvas(360,280,(226,236,246)); d.rectangle(s(0,96,360,178),fill=(58,110,184)); [ (d.ellipse(s(x,y,x+104,y+72),fill=(250,250,250),outline=(196,206,220),width=SS*2),d.ellipse(s(x+38,y+26,x+66,y+46),fill=(196,184,168))) for x in (10,128,246) for y in (12,192)]; d.text((180*SS,138*SS),'HUSHÅLL',font=font(48),fill=(255,255,255),anchor='mm'); f=done(i,360,280); add('papper',f,hue(f,200,235,.35))
rng=np.random.default_rng(5)
def tray(name,paint_,w=360,h=270):
    i,d,s=canvas(w,h,(24,26,28)); d.rounded_rectangle(s(6,6,w-6,h-6),16*SS,fill=(44,47,50)); paint_(i,d,s); f=done(i,w,h); x=np.linspace(0,1,w)[None]; y=np.linspace(0,1,h)[:,None]; g=np.exp(-((x-y*.4-.2)/.05)**2)*.16+np.exp(-((x-y*.4-.62)/.02)**2)*.14; add(name,f+(255-f)*g[...,None])
def meat(i,d,s):
    d.rounded_rectangle(s(14,14,346,256),12*SS,fill=(150,46,46))
    for _ in range(900): x,y=rng.uniform(16,344),rng.uniform(16,254); r=rng.uniform(5,11); c=(int(rng.uniform(150,205)),int(rng.uniform(48,84)),int(rng.uniform(48,72))) if rng.random()<.8 else (232,188,176); a=rng.uniform(0,360); d.arc(s(x-r,y-r,x+r,y+r),a,a+200,fill=c,width=SS*5)
    d.rounded_rectangle(s(110,86,250,184),6*SS,fill=(248,246,238)); d.rectangle(s(110,86,250,116),fill=(186,40,38)); d.text((180*SS,101*SS),'FÄRS',font=font(24),fill=(255,255,255),anchor='mm'); [d.rectangle(s(122,126+j*13,122+q,130+j*13),fill=(90,90,90)) for j,q in enumerate((110,86,100,60))]
def chop(i,d,s):
    for x in (20,130,240): d.ellipse(s(x,24,x+102,236),fill=(240,214,200)); d.ellipse(s(x+8,34,x+94,226),fill=(206,96,92)); [d.line(s(x+20+j*13,60+j*8,x+28+j*12,190-j*6),fill=(232,170,160),width=SS*3) for j in range(5)]
    d.rounded_rectangle(s(20,190,200,250),5*SS,fill=(250,248,240)); d.text((110*SS,212*SS),'KOTLETT',font=font(26),fill=(40,40,44),anchor='mm'); [d.rectangle(s(36+j*7,228,39+j*7,244),fill=(30,30,30)) for j in range(20)]
def fish(i,d,s):
    for y in (22,102,182): d.rounded_rectangle(s(24,y,336,y+66),26*SS,fill=(238,128,84)); [d.arc(s(24+j*36,y-14,80+j*36,y+80),110,250,fill=(250,190,156),width=SS*4) for j in range(8)]
    d.rounded_rectangle(s(200,150,344,250),5*SS,fill=(24,70,122)); d.text((272*SS,186*SS),'LAX',font=font(40),fill=(255,255,255),anchor='mm'); d.text((272*SS,224*SS),'filé',font=font(20),fill=(190,220,244),anchor='mm')
def meal(i,d,s):
    d.rectangle(s(0,0,360,270),fill=(236,228,206)); d.ellipse(s(60,24,300,200),fill=(250,250,248)); d.ellipse(s(82,40,278,184),fill=(214,196,150)); [d.ellipse(s(x-20,y-17,x+20,y+17),fill=(126,72,42)) for x,y in ((130,96),(172,82),(212,104),(150,136),(196,142))]; [d.ellipse(s(x-6,y-6,x+6,y+6),fill=(188,30,44)) for x,y in ((240,120),(250,136),(236,146),(252,108))]; d.rectangle(s(0,206,360,270),fill=(34,84,60)); d.text((180*SS,238*SS),'KÖTTBULLAR',font=font(36),fill=(250,240,206),anchor='mm')
for n_,p in (('fars',meat),('kotlett',chop),('lax',fish),('fardig',meal)): tray(n_,p)
i,d,s=canvas(300,220,(240,196,84)); [d.ellipse(s(x-r,y-r*.8,x+r,y+r*.8),fill=(214,164,56)) for x,y,r in ((50,50,22),(120,176,18),(262,60,24),(240,180,14),(30,150,12),(160,34,12))]; d.rounded_rectangle(s(60,60,240,160),8*SS,fill=(250,246,232)); d.rectangle(s(60,60,240,96),fill=(196,44,40)); d.text((150*SS,78*SS),'OST',font=font(30),fill=(255,255,255),anchor='mm'); d.text((150*SS,126*SS),'lagrad',font=font(28),fill=(90,60,30),anchor='mm'); add('ost',done(i,300,220),None); f=IT['ost'][0]; IT['ost'][1]=hue(f,350,372,.5,.3)*poly(f.shape,[[(.2,.27),(.8,.27),(.8,.44),(.2,.44)]],1)
# lid of a tin, price labels (8 x 5), plain cardboard and white
yy,xx=(np.mgrid[:160,:160]+.5)/80-1; r=np.hypot(xx,yy); v=150+26*np.cos(np.arctan2(yy,xx)*2+.8)+40*np.exp(-((r-.93)/.03)**2)-50*np.exp(-((r-.84)/.025)**2)+26*np.exp(-((r-.6)/.02)**2)-22*np.exp(-((r-.5)/.02)**2); add('lock',np.repeat(v[...,None],3,2)*np.array([.98,1,1.02]))
i,d,s=canvas(640,240,(250,250,247)); pr=['12:90','24:50','19:90','32:-','8:95','45:-','27:90','15:50','9:90','38:-','21:50','54:90','16:-','29:90','11:50','49:-','2 för 30','18:90','35:-','22:50','69:-','14:90','42:50','7:90','3 för 50','59:-','26:90','13:50','31:-','17:90','65:-','10:-','23:50','37:90','20:-','28:50','5:90','44:-','33:90','25:-']
for j,t in enumerate(pr): x,y=j%8*80,j//8*48; c=(255,226,72) if j%5==1 else (252,252,249); d.rectangle(s(x+1,y+1,x+79,y+47),fill=c,outline=(168,168,164),width=SS); d.text(((x+40)*SS,(y+19)*SS),t,font=font(24 if len(t)<6 else 17),fill=(190,26,30) if j%5==1 else (24,24,28),anchor='mm'); d.rectangle(s(x+6,y+36,x+36+j*7%20,y+38),fill=(110,110,112)); [d.line(s(x+60+q*2,y+34,x+60+q*2,y+42),fill=(60,60,60),width=SS//2+q%2) for q in range(8)]
add('pris',done(i,640,240))
f=np.full((96,96,3),(184,140,92),np.float32)+cv2.resize(rng.normal(0,1,(96,24)).astype(np.float32),(96,96))[...,None]*5; f[::4]*=.96; add('kartong',f)
# ---- on one sheet
S=2048; A=np.zeros((S,S,4),np.float32); A[...,:3]=(200,200,196); A[...,3]=255; J={}
for n_,k in dict(pizza=.84,mjolk=.84,juice=.84,kaffe=.84,tomater=.84,lask=.84,olja=.84,ketchup=.84,papper=.8,fars=.85,kotlett=.85,lax=.85,fardig=.85,ost=.8,flingor2=.9).items(): im,m,o=IT[n_]; z=(int(im.shape[1]*k),int(im.shape[0]*k)); IT[n_]=[cv2.resize(im.astype(np.float32),z,interpolation=cv2.INTER_AREA),cv2.resize(m.astype(np.float32),z,interpolation=cv2.INTER_AREA),o]
free=[(0,0,S,S)]; y=rowh=0
for n_,(im,m,o) in sorted(IT.items(),key=lambda e:(-e[1][0].shape[0],-e[1][0].shape[1])):
    h,w=im.shape[:2]
    W_,H_=w+8,h+8; fx,fy,_,_=min((f for f in free if f[2]>=W_ and f[3]>=H_),key=lambda f:(min(f[2]-W_,f[3]-H_),f[1])); new=[] # largest free boxes
    for X,Y,P_,R_ in free:
        if fx>=X+P_ or fx+W_<=X or fy>=Y+R_ or fy+H_<=Y: new.append((X,Y,P_,R_)); continue
        if fx>X: new.append((X,Y,fx-X,R_))
        if fx+W_<X+P_: new.append((fx+W_,Y,X+P_-fx-W_,R_))
        if fy>Y: new.append((X,Y,P_,fy-Y))
        if fy+H_<Y+R_: new.append((X,fy+H_,P_,Y+R_-fy-H_))
    free=[q for q in set(new) if not any(q!=t and q[0]>=t[0] and q[1]>=t[1] and q[0]+q[2]<=t[0]+t[2] and q[1]+q[3]<=t[1]+t[3] for t in new)]; x,y=fx+4,fy+4; rowh=max(rowh,y+h)
    pad=cv2.copyMakeBorder(np.dstack([im,255-127*m]),3,3,3,3,cv2.BORDER_REPLICATE); A[y-3:y+h+3,x-3:x+w+3]=pad; l=((im/255)**2.2)@np.array([.2126,.7152,.0722]); J[n_]=[x,y,w,h,round(float((l*m).sum()/max(m.sum(),1)),3) if m.max()>.5 else 0]+([o] if o else [])
print('used',rowh,file=sys.stderr); A=np.clip(A,0,255).astype(np.uint8); Image.fromarray(A,'RGBA').save(OUT,quality=Q,method=6,exact=True,alpha_quality=70); json.dump(J,open(JS,'w'),separators=(',',':'),ensure_ascii=False)
