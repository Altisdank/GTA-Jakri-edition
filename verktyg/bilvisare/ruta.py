# ARK=<folder with NNN.bin> python3 ruta.py 43 ... : ut/r043.png, the front, back, side and top crops at 3x with a ruler in crop pixels
import sys,os,numpy as np,cv2; from PIL import Image; from scipy import ndimage as nd
S=os.environ.get('ARK','../../ark/v3')+'/'
def views(n):
    im=np.asarray(Image.open(S+'%03d.bin'%n).convert('RGBA')).astype(np.float32); al=im[...,3]>110; l,_=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start)); o=[]
    for s in bx:
        y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6; q=np.zeros((y1-y0,x1-x0,4),np.float32); Y0,X0=max(0,y0),max(0,x0); p=im[Y0:y1,X0:x1]; q[Y0-y0:Y0-y0+p.shape[0],X0-x0:X0-x0+p.shape[1]]=p; o.append(q)
    return o
def big(q,k):
    a=q[...,3:]/255; b=q[...,:3]*a+np.array([255,0,255])*(1-a); b=cv2.resize(b.astype(np.uint8),None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); h,w=b.shape[:2]
    for y in range(0,q.shape[0],10):
        c=(255,255,0) if y%50==0 else (0,255,255); s=slice(None) if y%50==0 else None
        b[y*k,::4 if y%50 else 2]=c
        if y%20==0:
            for x in(0,w-30,w//2): cv2.putText(b,str(y),(x,y*k+4),0,.38,(255,255,255),1,cv2.LINE_AA)
    for x in range(0,q.shape[1],50):
        b[::4,x*k]=(0,255,0); cv2.putText(b,str(x),(x*k+2,h-4),0,.4,(255,255,255),1,cv2.LINE_AA)
    return b
if __name__=='__main__':
  for n in map(int,sys.argv[1:]):
    v=views(n); print(n,len(v)); a,b,c,d=big(v[2],3),big(v[0],3),big(v[4],3),big(v[8],3)
    r1=[b,c]; W=max(b.shape[1]+c.shape[1],a.shape[1]); H=max(b.shape[0],c.shape[0]); O=np.zeros((H+a.shape[0]+(d.shape[0]),W,3),np.uint8); O[:b.shape[0],:b.shape[1]]=b; O[:c.shape[0],W-c.shape[1]:]=c; O[H:H+a.shape[0],:a.shape[1]]=a; O[H+a.shape[0]:,:d.shape[1]][:,:W]=d[:,:W]; Image.fromarray(O).save('ut/r%03d.png'%n)
    print(O.shape)
