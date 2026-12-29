# front and left view side by side with a grid, for reading off numbers; x is counted from the middle of each view's body
import sys,cv2,numpy as np
from PIL import Image
n,y0,y1,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); vs=(sys.argv[5] if len(sys.argv)>5 else 'front,left').split(','); X=sys.argv[6:] 
o=[]
for i,v in enumerate(vs):
    a=Image.open(f'{n}/{v}.png'); b=Image.new('RGBA',a.size,(200,200,205,255)); b.alpha_composite(a); im=np.array(b.convert('RGB'))[y0:y1]; x0,x1=(map(int,X[i].split('-')) if i<len(X) else (0,im.shape[1])); im=im[:,x0:x1]; im=cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
    st=20 if k>=1.5 else 50
    for y in range((y0//st+1)*st,y1,st): c=(255,0,0) if y%100==0 else (120,120,120); im[int((y-y0)*k),::1 if y%100==0 else 3]=c; cv2.putText(im,str(y),(0,int((y-y0)*k)-1),0,.38,(0,0,200),1)
    for x in range((x0//st+1)*st if x0%st else x0,x1,st): c=(255,0,0) if x%100==0 else (120,120,120); im[::1 if x%100==0 else 3,min(im.shape[1]-1,int((x-x0)*k))]=c; cv2.putText(im,str(x),(int((x-x0)*k)+1,10 if x%40==0 else 22),0,.36,(200,0,200),1)
    o.append(im); o.append(np.full((im.shape[0],8,3),0,np.uint8))
Image.fromarray(np.hstack(o)).save('rut.png'); print(np.hstack(o).shape)
