# zoom.py name -> close renders of shoulder, hands, hips, shoes
import sys,numpy as np
from PIL import Image
import se
n=sys.argv[1]; D=se.load(n); P,N=D['P'],D['n']; J=D['J']; g=[]
def v(a,at,d,mode=0,w=420,h=420,up=.12): c=np.array(at)+np.array([0,up*d*2,d]); return se.draw(D,P,N,[(a,0)],w,h,fov=20,cam=c,at=at,mode=mode)
hy=J[5][1]-.06; hx=J[5][0]+.03; sy=J[3][1]
r1=[v(.3,(0,sy,0),2.,up=.3),v(-1.2,(0,sy,0),2.,up=.3),v(2.6,(0,sy,0),2.,up=.3),v(0,(0,sy+.2,0),1.7,up=.9)]
r2=[v(0,(hx,hy,0),.9),v(-1.57,(-J[5][2],hy,0),.9+hx),v(1.57,(J[5][2],hy,0),.9+hx),v(3.14,(-hx,hy,0),.9)]
r3=[v(0,(0,.12,0),1.8),v(.8,(0,.12,0),1.8),v(-2.4,(0,.12,0),1.8),v(.5,(0,J[0][1],0),2.)]
Image.fromarray(np.vstack([np.hstack(r) for r in(r1,r2,r3)])).save(f'zo_{n}.jpg',quality=92)
