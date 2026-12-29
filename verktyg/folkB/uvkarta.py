# Picture space for a body from folk_form.py: head, trunk, arms and legs are each rolled out as one sheet (cut at the back of the head, under one arm, on the inner side
# of limbs), what does not roll out cleanly (caps, undersides, hands, shoes, bags) goes through xatlas, and everything is packed together. The face gets extra room.
import numpy as np, xatlas
from scipy import ndimage as N
import scipy.sparse as sp, scipy.sparse.csgraph as cg
TRUNK,HEAD,ARM,HAND,THUMB,LEG,SHOE,HAT,TAIL,PACK,DRAPE,HAIR=range(1,13)
def neigh(f):   # neighbours over edges
    e=np.sort(np.vstack([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),1); fi=np.tile(np.arange(len(f)),3); k=e[:,0].astype(np.int64)*(f.max()+1)+e[:,1]; o=np.argsort(k); a=k[o][:-1]==k[o][1:]; i,j=fi[o][:-1][a],fi[o][1:][a]; return sp.coo_matrix((np.ones(len(i)*2),(np.r_[i,j],np.r_[j,i])),shape=(len(f),)*2).tocsr()
def karta(P,f,n,lv,o):
    # o: chin, neck (row where the trunk starts), eye, head scale, face scale, fx, zc (head axis), sh/wr = shoulder and wrist of the left arm (x,y), tail = extra rows
    y=1660-P[:,1]; hs,fs=o['hs'],o['fs']; g=np.full(len(P),-1)
    g[np.isin(lv,(TRUNK,DRAPE))]=1; g[np.isin(lv,(HEAD,HAT,HAIR))]=0; g[(lv==TRUNK)&(y<o['neck'])]=0; m=lv==ARM; g[m&(P[:,0]>0)]=2; g[m&(P[:,0]<0)]=3; m=lv==LEG; g[m&(P[:,0]>0)]=4; g[m&(P[:,0]<0)]=5
    if o.get('leg1'): pass
    G=np.array([np.bincount(t+1,minlength=7).argmax()-1 for t in g[f]]); A=neigh(f)
    for _ in range(4): V=np.stack([A@(G==k).astype(float) for k in range(-1,6)],1); G=np.where(V.max(1)>=2,V.argmax(1)-1,G)
    nf=np.cross(P[f[:,1]]-P[f[:,0]],P[f[:,2]]-P[f[:,0]]); ar=np.linalg.norm(nf,axis=1)/2; U=np.zeros((len(f),3,2)); Rf=np.zeros(len(f)); ok=np.zeros(len(f),bool)
    def roll(q,c0,ax,av,cut,sm):   # q: x,z across, t along. returns angle, radius, per point
        t=q[:,2]; t0=t.min(); b=np.clip(((t-t0)/8).astype(int),0,None); nb=b.max()+1; lo=np.full((nb,2),1e9); hi=-lo.copy()
        for j in(0,1): np.minimum.at(lo[:,j],b,q[:,j]); np.maximum.at(hi[:,j],b,q[:,j])
        ok_=lo[:,0]<1e8; x=np.arange(nb); F=lambda a,s:N.gaussian_filter1d(np.interp(x,x[ok_],a[ok_]),s,mode='nearest'); c=np.stack([F((lo+hi)[:,j]/2,3) for j in(0,1)],1); h=np.stack([F(np.maximum((hi-lo)[:,j]/2,6),sm) for j in(0,1)],1)
        if c0 is not None: c[:]=c0
        ti=(t-t0)/8-.5; at=lambda a:np.interp(ti,x,a); X=(q[:,0]-at(c[:,0]))/at(h[:,0]); Z=(q[:,1]-at(c[:,1]))/at(h[:,1]); th=np.arctan2(X,Z)-cut; th=(th+np.pi)%(2*np.pi)-np.pi; R=np.sqrt((at(h[:,0])**2+at(h[:,1])**2)/2); r=np.hypot(X,Z)
        dr=np.gradient(F(h.mean(1),1.2),8); vv=np.r_[0,np.cumsum(np.sqrt(1+np.clip(dr,-1.6,1.6)**2)*8)]; return th,R,r,np.interp((t-t0)/8,np.arange(nb+1),vv)+t0,at(h[:,0]),at(h[:,1])
    for k in range(6):
        F_=np.where(G==k)[0]
        if len(F_)<12: G[F_]=-1; continue
        u=np.unique(f[F_])
        if k in(2,3):
            s=1 if k==2 else -1; a=np.array([o['sh'][0]*s,-o['sh'][1]]); d=np.array([o['wr'][0]*s,-o['wr'][1]])-a; d/=np.linalg.norm(d); w=np.array([-d[1],d[0]])*s; xy=np.c_[P[u,0],-y[u]]-a; w=-w if w[0]*s<0 else w; q=np.c_[(xy@w)*1.,P[u,2],xy@d]; cut=np.pi/2; q[:,0]*=1; th,R,r,v,ha,hb=roll(q,None,0,0,cut,5)
            sg=s
        else: q=np.c_[P[u,0],P[u,2],y[u]]; cut=0 if k==0 else(-.25*np.pi if 0 else 0) if k==1 else (np.pi/2 if k==4 else -np.pi/2); th,R,r,v,ha,hb=roll(q,(o['fx'],o['zc']) if k==0 else None,0,0,cut,3 if k==0 else 6); sg=1
        ix=np.full(len(P),-1); ix[u]=np.arange(len(u)); T=th[ix[f[F_]]]; T=np.where((T.max(1)-T.min(1)>np.pi)[:,None]&(T<0),T+2*np.pi,T); rr=R[ix[f[F_]]]; vv=v[ix[f[F_]]]
        if k==0:
            a=np.linspace(-4,8,2401); w=1+(fs-1)*np.exp(-(a/.95)**4); c=np.cumsum(w)*(a[1]-a[0]); c-=np.interp(0,a,c); uu=np.interp(T,a,c)*rr; ey,ch=[np.interp(z,np.sort(y[u]),v[np.argsort(y[u])]) for z in(o['eye'],o['chin'])]; a=np.linspace(v.min()-9,v.max()+9,3000); m=(ey*1.15+ch*.85)/2; w=1+(fs-1)*np.exp(-((a-m)/((ch-ey)*.85))**4); c=np.cumsum(w)*(a[1]-a[0]); vv=np.interp(vv,a,c); uu*=hs; vv*=hs
        else:   # length along the oval, so that a flat front is not squeezed in the middle
            aa,bb=ha[ix[f[F_]]],hb[ix[f[F_]]]; gr=np.linspace(.2,3.2,61); ga=np.linspace(-2.6*np.pi,2.6*np.pi,1301); E_=np.stack([np.cumsum(np.sqrt(np.cos(ga+cut)**2+(g_*np.sin(ga+cut))**2))*(ga[1]-ga[0]) for g_ in gr]); E_-=np.array([np.interp(0,ga,e) for e in E_])[:,None]; uu=N.map_coordinates(E_,[(np.clip(bb/aa,.2,3.2)-.2)/.05,(T+2.6*np.pi)/(ga[1]-ga[0])],order=1)*aa
        U[F_]=np.stack([uu,vv],-1); Rf[F_]=r[ix[f[F_]]].mean(1); d1,d2=U[F_,1]-U[F_,0],U[F_,2]-U[F_,0]; sa=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/2
        if np.median(sa)<0: sa=-sa; U[F_,:,0]*=-1
        sc=np.median(sa/np.maximum(ar[F_],1e-6)); ok[F_]=(sa/np.maximum(ar[F_],1e-6)>.26*sc)&((U[F_].max(1)-U[F_].min(1)).max(1)<260*(hs*fs if k==0 else 1))
        # two layers over the same spot: the inner one leaves
        o0=U[F_].reshape(-1,2).min(0); S=.75; W=((U[F_].reshape(-1,2).max(0)-o0)*S).astype(int)+4; own=np.full((W[1],W[0]),-1)
        for i in F_[np.argsort(-Rf[F_])]:
            if not ok[i]: continue
            p=(U[i]-o0)*S+1; x0,y0=np.floor(p.min(0)).astype(int); x1,y1=np.ceil(p.max(0)).astype(int); X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); a,b,c=p; D=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(D)<1e-6: continue
            s1=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/D; s2=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/D; m=(s1>.02)&(s2>.02)&(s1+s2<.98)&(X<W[0])&(Y<W[1]); z=own[Y[m],X[m]]
            if m.sum() and ((z>=0).sum()>max(1,.15*m.sum())): ok[i]=False; continue
            own[Y[m],X[m]]=i
    G=np.where(ok,G,-1)
    for _ in range(3):   # tidy edges: single leavers with only insiders around come back if they are not folded; single insiders leave
        same=A.multiply(sp.csr_matrix((G[:,None]>=0).astype(float))).tocsr(); c=np.asarray(A@(G>=0).astype(float)).ravel(); G=np.where((G>=0)&(c<=1),-1,G)
    for k in range(6):
        F_=np.where(G==k)[0]
        if len(F_): _,l=cg.connected_components(A[F_][:,F_],False); bc=np.bincount(l); G[F_[bc[l]<14]]=-1
    # the rest: xatlas in space, the head enlarged
    F_=np.where(G<0)[0]; q=P[f[F_]].mean(1); k=np.where(1660-q[:,1]<o['chin'],hs*1.0,1.); C=np.array([o['fx'],1660-o['chin'],o['zc']]); parts=[]; ML=[]
    for big in(0,1):
        a=F_[(k>1)==bool(big)]
        if not len(a): continue
        u,i=np.unique(f[a],return_inverse=True); at=xatlas.Atlas(); at.add_mesh((P[u]).astype(np.float32),i.reshape(-1,3).astype(np.uint32),n[u].astype(np.float32)); co=xatlas.ChartOptions(); co.max_cost=o.get('cost',10.); co.normal_deviation_weight=.9; co.max_iterations=4; po=xatlas.PackOptions(); po.texels_per_unit=1.; po.padding=2; at.generate(co,po); vm,ix,uv=at[0]
        uv=uv*np.array([at.width,at.height])*(hs if big else 1)*o.get('rest',.95); ML.append((u[vm],ix.astype(int),uv))
    nc=[len(np.unique(f[G<0]))]
    for k in range(6):
        a=np.where(G==k)[0]
        if not len(a): continue
        key=np.c_[f[a].ravel(),np.round(U[a].reshape(-1,2),2)]; uq,i=np.unique(key,axis=0,return_inverse=True); ML.append((uq[:,0].astype(int),i.reshape(-1,3),uq[:,1:]-uq[:,1:].min(0)+2))
    lo,hi,best=.3,1.6,None
    for _ in range(9):
        t=(lo+hi)/2; at=xatlas.Atlas()
        for v,ix,uv in ML: at.add_uv_mesh(uv.astype(np.float32),ix.astype(np.uint32))
        po=xatlas.PackOptions(); po.resolution=o.get('res',1024); po.texels_per_unit=t; po.padding=3; po.bilinear=True; po.bruteForce=False; po.rotate_charts_to_axis=False; at.generate(xatlas.ChartOptions(),po)
        if at.atlas_count==1 and max(at.width,at.height)<=o.get('res',1024): best=(at,t); lo=t
        else: hi=t
    at,t=best; vm=[];ix=[];uv=[]; b=0
    for j,(v,_,_) in enumerate(ML): a,i,w=at[j]; vm.append(v[a]); ix.append(i.astype(int)+b); uv.append(w*np.array([at.width,at.height])/o.get('res',1024)); b+=len(a)
    vm=np.concatenate(vm); ix=np.vstack(ix); uv=np.vstack(uv)
    # same winding as before
    print('atlas scale',round(t,3),'charts',at.chart_count,'util',round(float(at.utilization),3),'points',len(P),'->',len(vm),'loose faces',int((G<0).sum())); return vm,ix,uv
