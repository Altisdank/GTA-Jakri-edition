# laga.py <src> [name ...] : paints over the faults left in the finished pictures (fo_<name>.webp), by place on the body. Run once after folk_bild.py; the shape is not touched.
import sys; ARG=sys.argv[1:] if __name__=="__main__" else []
from titta import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
def places(D):
    # for every point of the picture: place on the body, normal, first bone
    n=D['T'].shape[0]; Q=np.full((n,n,7),np.nan,np.float32); A=np.c_[D['P'],D['N'],D['B'][:,0]].astype(np.float32); U=D['uv']*n-.5
    for t in D['f']:
        a,b,c=U[t]; x0,y0=np.maximum(0,np.floor(U[t].min(0)).astype(int)); x1,y1=np.minimum(n-1,np.ceil(U[t].max(0)).astype(int)); d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        Y,X=np.mgrid[y0:y1+1,x0:x1+1]; u=((b[1]-c[1])*(X-c[0])+(c[0]-b[0])*(Y-c[1]))/d; v=((c[1]-a[1])*(X-c[0])+(a[0]-c[0])*(Y-c[1]))/d; w=1-u-v; m=(u>-.02)&(v>-.02)&(w>-.02)
        W=np.c_[u[m],v[m],w[m]]; q=W@A[t]; q[:,6]=A[t][W.argmax(1),6]; Q[Y[m],X[m]]=q
    d,i=distance_transform_edt(np.isnan(Q[...,0]),return_indices=True); Q=Q[i[0],i[1]]; Q[d>4]=np.nan; return Q
from scipy.spatial import cKDTree
def mend(name,src):
    D=load(src,name); Q=places(D); T=D['T'].astype(np.float32); x,y,z,nx,ny,nz,b=np.moveaxis(Q,2,0); on=~np.isnan(x); t=D['P'][:,1].max(); d=t-y; ax=np.abs(x); r,g,B=np.moveaxis(T.copy(),2,0); L=T.mean(2); step=lambda a,c,v:np.clip((v-a)/(c-a),0,1)
    def fill(bad,good,k=10,grow=1.5):
        # bad points get the colour of the good ones closest on the body
        bad=on&(distance_transform_edt(~bad)<=grow); good=on&good&~bad; e,i=cKDTree(Q[good][:,:3]).query(Q[bad][:,:3],k=k); w=1/(e+2e-3)[...,None]; T[bad]=(T[good][i]*w).sum(1)/w.sum(1)
    def soft_skin(zone,lum,strength=.85):
        # grey seams between the front and the side picture get the warmth of the face; light and dark stay
        ref=on&(b==1)&(nz>.75)&(d>.13)&(d<.19)&(r>B*1.35)&(L>lum); c=np.median(T[ref],0); c/=c.mean(); s=(r-B)/(r+1); s0=(c[0]-c[2])/c[0]; w=np.where(zone&(L>lum*.75)&(r>B-6),step(s0*1.0,s0*.55,s)*strength,0); w=gaussian_filter(w,2); T[...]=T*(1-w[...,None])+L[...,None]*c*w[...,None]
    grain=(L-gaussian_filter(L,3))
    if name=='bud': # straps over the shoulders: orange vest, dark strap, orange edge, blue sleeve
        neck=np.hypot(x,z+.03); zone=(d>.265)&(d<np.where(ax>.149,.41,.365))&((neck>.088)&(~((neck<.107)&(B>r+8)&(d<.335))))&(ax<.19)&(b!=1)&((ny>.3)|(d<.345)|(ax>.149))&(ax>.06)&~((z<-.12))
        w=np.where(zone,step(np.where(ax>.149,.41,.365),np.where(ax>.149,.395,.345),d),0); f=lambda a,c:step(a-.002,a+.002,ax)*step(c+.002,c-.002,ax)
        orange=np.median(T[on&(d>.36)&(d<.42)&(ax<.08)&(ax>.04)&(z>0)&(r>180)&(B<90)],0); dark=np.median(T[on&(d>.37)&(d<.42)&(ax>.108)&(ax<.138)&(z>0)&(L<110)],0); blue=np.median(T[on&(b==5)&(d>.45)&(d<.55)],0)
        col=np.zeros_like(T)
        for c,(a,e) in((orange,(0,.098)),(dark,(.098,.149)),(orange,(.149,.168)),(blue,(.168,1))): col+=f(a,e)[...,None]*c
        # stitching and a soft roll at the edges of the strap
        k=np.clip(np.abs(ax-.1235)/.0255,0,1); inside=f(.098,.149); col*=(1-.28*inside*k**6-.12*((ax>.149)&(ax<.156))-.12*((ax<.098)&(ax>.09)))[...,None]; col+=np.clip(grain,-6,6)[...,None]; T[...]=np.where(on[...,None],T*(1-w[...,None])+col*w[...,None],T)
        brown=on&(b==1)&(d<.13)&(ny<-.5)&(z>.09)&(r>B); T[brown]=np.array([34,36,52]) # under the visor
    if name=='kofta':
        c=on&(d>.215)&(d<.3)&(ax>.045)&(z<-.012)&(b!=1); yel=(r-B>95)&(r>170); fill(c&~yel&(d>.238),(b==0)&yel&(d>.23)&(d<.31))
    if name=='huva':
        soft_skin(on&(b==1)&(d>.09)&(d<.215)&(z>-.01),70); fill(on&(b==1)&(d<.13)&(d>.095)&(z>.0)&(B>r+18)&(ax>.055)&(ax<.082),(b==1)&(L<45)&(r>=B-4)&(d>.09)&(d<.15))
    if name=='lopare':
        soft_skin(on&(b==1)&(d>.11)&(d<.23)&(z>.0)&(L>100)&(r>B+6),110,.7); band=(b==1)&(d>.06)&(d<.21)
        fill(band&(ax>.05)&(L<85)&~(B>r+16)&(np.abs(r-g)<12)&(z>-.05)&(z<.045)&(d>.13)&(d<.2),band&(B>r+20)&(L<100))
    if name=='lila':
        purple=(B>g+6)&(r>g); box=on&(ax<.07)&(ax>.025)&(d>.262)&(d<.30)&(z>.04)&(z<.09)&(b!=5)&(b!=11); fill(box&purple,(~purple)&(ax<.08)&(d>.24)&(d<.31)&(z>.03)&(L>110)&(b!=5)&(b!=11))
    if name=='dunjacka':
        red=(r>110)&(r>g*2.2)&(r-g>70); fill(on&(d>.355)&(d<.385)&(z<-.045)&(z>-.08)&(ax>.112)&(ax<.145)&~red&(B<175),red&(d>.34)&(d<.42)&(ax>.09))
        fill(on&(np.abs(x+.003)<.03)&(np.abs(d-.557)<.03)&(z>.142)&(r>g*1.35),(np.abs(d-.557)<.06)&(L>200)&(z>.13))
    keep=np.asarray(Image.open(f'{src}/img/fo_{name}.webp').convert('RGB')).astype(np.float32); print(name,'changed',round(float((np.abs(T-keep).max(2)>6).mean()*100),2),'%')
    Image.fromarray(np.clip(np.nan_to_num(T),0,255).astype(np.uint8)).save(f'{src}/img/fo_{name}.webp',quality=95,method=6)
for n in ARG[1:] or (['bud','kofta','huva','lopare','lila','dunjacka'] if ARG else []): mend(n,ARG[0])
