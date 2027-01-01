# a crown for folk_form.py: a thin ring with drawn-up points and a ball on each. Rows and columns as in the settings files (y down, z small = forward).
# spec: c=(x,z) middle, r=(half width, half depth), y=(lower edge at the front, at the back), flare = how much wider at the top, low = height between the points, t = thickness, points=[(degrees from the front, height of the ball's middle, ball radius)]
import numpy as np
def ball(c,r,n=7,m=4):
    v=[(0,1,0)]+[(np.sin(b)*np.sin(a),np.cos(b),np.sin(b)*np.cos(a)) for b in np.pi*np.arange(1,m)/m for a in 2*np.pi*np.arange(n)/n]+[(0,-1,0)]; f=[]; l=len(v)-1
    for i in range(n):
        j=(i+1)%n; f.append((0,1+i,1+j)); f.append((l,1+(m-2)*n+j,1+(m-2)*n+i))
        for k in range(m-2): a,b,c_,d=1+k*n+i,1+k*n+j,1+(k+1)*n+i,1+(k+1)*n+j; f+=[(a,c_,b),(b,c_,d)]
    return np.array(v,float)*r+np.array(c),np.array(f)
def crown(S,CX,Z0):
    n=S.get('n',64); a=np.sort(np.r_[np.arange(n)*2*np.pi/n,[]]); (cx,cz),(rx,rz)=S['c'],S['r']; low,t,fl=S['low'],S.get('t',5),S.get('flare',.04)
    base=lambda a:S['y'][0]+(S['y'][1]-S['y'][0])*(1-np.cos(a))/2; h=np.full(n,float(low))
    for d,q,r in S['points']: e=np.abs((a-np.radians(d)+np.pi)%(2*np.pi)-np.pi); w=np.radians(S.get('span',42) if q>low*1.35 else 14); h=np.maximum(h,low+(q-r*.6-low)*np.clip(1-e/w,0,1)**2.1)
    P=[];F=[]
    def ring(k,q,y): P.append(np.c_[cx+np.sin(a)*(rx*q+k)-CX,1660-y,Z0-(cz-np.cos(a)*(rz*q+k))])
    y0=base(a); ring(0,1,y0); ring(0,1+fl*.4,y0-low*.55); ring(0,1+fl,y0-h); ring(-t,1+fl,y0-h); ring(-t,1,y0)
    for k in range(4):
        for i in range(n): j=(i+1)%n; q=[k*n+i,k*n+j,(k+1)*n+i,(k+1)*n+j]; F+=[(q[0],q[1],q[2]),(q[1],q[3],q[2])]
    P=np.vstack(P); F=np.array(F); 
    for d,q,r in S['points']: b=np.radians(d); v,f=ball((cx+np.sin(b)*(rx*(1+fl)-t/2)-CX,1660-(base(b)-q),Z0-(cz-np.cos(b)*(rz*(1+fl)-t/2))),r); F=np.vstack([F,f+len(P)]); P=np.vstack([P,v])
    return P,F
if __name__=='__main__':
    P,F=crown(dict(c=(0,0),r=(100,100),y=(100,100),low=40,points=[(0,120,15)]),0,0); c=P[F].mean(1); k=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]); m=slice(0,128); print('ring outwards',((k[m]*np.c_[c[m,0],0*c[m,0],c[m,2]]).sum(1)>0).mean()); q=F[-1].max(); 
    v,f=ball((0,0,0),1); print('ball outwards',(np.einsum('ij,ij->i',np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]]),v[f].mean(1))>0).mean())
