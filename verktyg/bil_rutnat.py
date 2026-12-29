# python3 bil_rutnat.py 026 <folder with NNN.bin> <out.png>: the five views a car is made from, twice the size, with a pixel grid for reading off roof_px, front_map and the rest
import sys,numpy as np;from PIL import Image,ImageDraw;from scipy import ndimage as nd
n=sys.argv[1]; im=np.asarray(Image.open(f'{sys.argv[2]}/{n}.bin').convert('RGBA')).astype(np.float32); al=im[...,3]>110
l,_=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start)); print(n,len(bx))
K=2; W=Image.new('RGB',(2000,1480),(90,140,90)); d=ImageDraw.Draw(W)
for j,(i,X,Y,fl) in enumerate([(2,20,10,0),(6,20,480,1),(0,1010,10,0),(4,1010,480,0),(8,20,960,0)]):
    s=bx[i];y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6
    q=Image.fromarray(im.astype(np.uint8)).crop((x0,y0,x1,y1)); 
    if fl:q=q.transpose(0)
    q=q.resize((q.width*K,q.height*K),3); W.paste(q,(X,Y),q); d.text((X,Y+q.height),f'view{i} {x1-x0}x{y1-y0}',fill='white')
    for t in range(0,x1-x0,20): d.line([(X+t*K,Y),(X+t*K,Y+(14 if t%100==0 else 6))],fill='red'); t%100==0 and d.text((X+t*K+2,Y),str(t),fill='yellow')
    for t in range(0,y1-y0,10): d.line([(X,Y+t*K),(X+(q.width if t%50==0 else 8),Y+t*K)],fill=(255,0,0) if t%50==0 else (255,120,0)); t%50==0 and d.text((X+2,Y+t*K),str(t),fill='yellow')
W.save(sys.argv[3])
