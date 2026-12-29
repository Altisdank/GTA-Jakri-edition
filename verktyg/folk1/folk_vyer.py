# Cuts a sheet (front, left side, back, right side, face) into views in one common measure: front picture pixels, y down, x from the middle (+ = the person's left), z forward.
import numpy as np, cv2, sys, os
from PIL import Image
from scipy import ndimage as N
SRC=os.environ.get('ARK','/tmp/claude-0/s/470882287284/scratchpad/delad/v3/')
OX,OZ,PAD=260,200,10     # x=0 and z=0 lie at these columns in the views; row 0 is PAD above the top of the head
def cut(no):
    a=np.array(Image.open(SRC+no+'.bin').convert('RGBA')); m=a[...,3]>128; c=m.sum(0)>2; e=np.where(np.diff(np.r_[0,c.astype(int),0]))[0]
    R=[(x,y) for x,y in zip(e[::2],e[1::2]) if y-x>40]; assert len(R)==5,R
    out=[]
    for x,y in R:
        q=a[:,x:y].copy(); r=np.where((q[...,3]>128).sum(1)>2)[0]; q=q[r[0]:r[-1]+1]; l,n=N.label(q[...,3]>40); b=np.bincount(l.ravel())[1:]; q[...,3]=np.where(np.isin(l,1+np.where(b>400)[0]),q[...,3],0); out.append(q)
    return out
def place(q,k,ox,W,H,mir=False):
    if mir: q=q[:,::-1]
    M=np.float32([[k,0,ox],[0,k,PAD]]); p=q.astype(np.float32); al=p[...,3:]/255; p=np.dstack([p[...,:3]*al,p[...,3]]); r=cv2.warpAffine(p,M,(W,H),flags=cv2.INTER_CUBIC if k!=1 else cv2.INTER_LINEAR); a=np.clip(r[...,3:],0,255); r=np.dstack([r[...,:3]/np.maximum(a/255,1e-3),a]); return np.clip(r,0,255).astype(np.uint8)
def views(no):
    f,l,b,r,c=cut(no); h=f.shape[0]; H=h+2*PAD; m=f[...,3]>128; lo=np.where(m[int(h*.93):].any(0))[0]; cx=(lo[0]+lo[-1])/2
    V=dict(front=place(f,1,OX-cx,2*OX,H)); mb=b[...,3]>128; lo=np.where(mb[int(b.shape[0]*.93):].any(0))[0]; V['back']=place(b[:,::-1],h/b.shape[0],OX-(b.shape[1]-(lo[0]+lo[-1])/2)*h/b.shape[0],2*OX,H)   # mirrored: same x as the front
    # both sides with z to the right = forward
    k=h/r.shape[0]; mr=r[...,3]>128; ln=np.arange(int(r.shape[0]*.72),int(r.shape[0]*.84)); zc=np.mean([np.mean(np.where(mr[y])[0]) for y in ln]); V['right']=place(r,k,OZ-zc*k,2*OZ,H)
    kl=h/l.shape[0]; best=None; A=V['right'][...,3]>128
    for d in np.arange(-60,61):
        z=(l.shape[1]-(l.shape[1]-0))*0+OZ-zc*k+d; B=place(l,kl,z,2*OZ,H,True)[...,3]>128; s=(A&B).sum()/(A|B).sum()
        if best is None or s>best[0]: best=(s,z)
    V['left']=place(l,kl,best[1],2*OZ,H,True); V['ovl']=best[0]
    # the face picture on top of the head in the front picture: scale and place by matching
    g=cv2.cvtColor(V['front'][...,:3],cv2.COLOR_RGB2GRAY); g=np.where(V['front'][...,3]>128,g,128).astype(np.uint8); g2=cv2.resize(g[:int(H*.3)],None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC); cg=np.where(c[...,3]>128,cv2.cvtColor(c[...,:3],cv2.COLOR_RGB2GRAY),128).astype(np.uint8); bst=None
    m=c[...,3]>128; w0=np.where(m[-1 if m[-1].any() else -3])[0]; top=cg[:int(c.shape[0]*.62)]; top=top[:,int(c.shape[1]*.12):int(c.shape[1]*.88)]; ox=int(c.shape[1]*.12)
    for q in np.arange(.2,.5,.004):
        t=cv2.resize(top,None,fx=q*2,fy=q*2,interpolation=cv2.INTER_AREA)
        if t.shape[0]>=g2.shape[0] or t.shape[1]>=g2.shape[1]: continue
        r_=cv2.matchTemplate(g2,t,cv2.TM_CCOEFF_NORMED); _,mx,_,p=cv2.minMaxLoc(r_)
        if bst is None or mx>bst[0]: bst=(mx,q,p[0]/2-ox*q-OX,p[1]/2)
    V['face']=c; V['fk']=bst    # face pixel (u,v) -> x=u*k+a, y=v*k+b
    return V
if __name__=='__main__':
    no,out=sys.argv[1:3]; V=views(no); H=V['front'].shape[0]; print(no,'H',H,'overlap',round(V['ovl'],3),'face',[round(float(x),3) for x in V['fk']])
    def bg(q,g=(120,140,160)): a=q[...,3:].astype(float)/255; return (q[...,:3]*a+np.array(g)*(1-a)).astype(np.uint8)
    def grid(im,k,x0,y0,ox,st):
        for v in range(-300,301,st):
            c=int((v+ox-x0)*k)
            if 0<=c<im.shape[1]: im[:,c]=im[:,c]*.55+np.array([255,0,0] if v==0 else [255,255,0])*.45; cv2.putText(im,str(v),(c+1,10),0,.35,(255,255,255),1)
        for v in range(0,H,st):
            c=int((v-y0)*k)
            if 0<=c<im.shape[0]: im[c]=im[c]*.6+np.array([0,255,255])*.4; cv2.putText(im,str(v),(0,c-1),0,.35,(255,255,255),1)
        return im
    a=np.hstack([grid(bg(V[k]).copy(),1,0,0,OX if k in('front','back') else OZ,50) for k in('front','left','right','back')]); Image.fromarray(a).save(out+'_kropp.png')
    hh=int(H*.27); z=4
    f=grid(cv2.resize(bg(V['front'][:hh,OX-105:OX+105]),None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),z,OX-105,0,OX,20); l=grid(cv2.resize(bg(V['left'][:hh,OZ-110:OZ+100]),None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC),z,OZ-110,0,OZ,20)
    _,q,x,y=V['fk']; c=bg(V['face']); M=np.float32([[q*z,0,(x+105)*z],[0,q*z,y*z]]); c=grid(cv2.warpAffine(c,M,(210*z,hh*z),flags=cv2.INTER_AREA),z,-105,0,0,20)
    Image.fromarray(np.hstack([c,l])).save(out+'_huvud.png'); Image.fromarray(f).save(out+'_hfram.png')
