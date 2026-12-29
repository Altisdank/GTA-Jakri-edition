import sys,os; ARK=os.environ.get("ARK","../delad/v3"); import numpy as np; from PIL import Image,ImageDraw; from scipy import ndimage as nd
def load(n):
    im=np.asarray(Image.open(f'{ARK}/{n}.bin').convert('RGBA')).astype(np.float32); al=im[...,3]>110
    l,_=nd.label(nd.binary_dilation(al,iterations=3)); bx=[s for s in nd.find_objects(l) if (s[0].stop-s[0].start)*(s[1].stop-s[1].start)>5000]; bx=sorted(bx,key=lambda s:(round((s[0].start+s[0].stop)/2/(im.shape[0]/3)-.5),s[1].start)); return im,bx
def view(im,bx,i):
    s=bx[i]; y0,y1,x0,x1=s[0].start-6,s[0].stop+6,s[1].start-6,s[1].stop+6; q=np.zeros((y1-y0,x1-x0,4),np.float32); Y0,X0=max(0,y0),max(0,x0); p=im[Y0:y1,X0:x1]; q[Y0-y0:Y0-y0+p.shape[0],X0-x0:X0-x0+p.shape[1]]=p; return q
def grid(q,k,step=10):
    a=Image.fromarray(np.clip(q,0,255).astype(np.uint8)); a=a.resize((a.width*k,a.height*k),3); o=Image.new('RGB',(a.width+30,a.height+14),(255,0,255)); o.paste(a,(30,14),a); d=ImageDraw.Draw(o)
    for y in range(0,q.shape[0],step): d.line([(26,14+y*k),(o.width if y%50==0 else 30,14+y*k)],fill=(0,255,0)); d.text((2,8+y*k),str(y),fill=(255,255,255))
    for x in range(0,q.shape[1],step*2): d.line([(30+x*k,10),(30+x*k,16)],fill=(0,255,0)); d.text((30+x*k-6,0),str(x),fill=(255,255,255))
    return o
if __name__=='__main__':
    for n in sys.argv[1:]:
        im,bx=load(n); print(n,len(bx),[(s[1].stop-s[1].start,s[0].stop-s[0].start) for s in bx])
        g=[grid(view(im,bx,i),3) for i in (0,4,2,8)]; W=max(g[0].width+g[1].width,g[2].width); o=Image.new('RGB',(W,g[0].height+g[2].height+g[3].height)); o.paste(g[0],(0,0)); o.paste(g[1],(g[0].width,0)); o.paste(g[2],(0,g[0].height)); o.paste(g[3],(0,g[0].height+g[2].height)); o.save(f'ut/v{n}.png')
