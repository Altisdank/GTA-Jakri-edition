# source view beside the mesh, straight on, same scale: orto.py name y0 y1 zoom [front|left]
import sys,numpy as np,runpy
from PIL import Image
import se,ctypes
n,y0,y1,k=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); vs=sys.argv[5:] or ['front','left']
S=runpy.run_path(f'{se.K}/{n}.py')['S']; D=se.load(n); s=S['H']/1640; o=[]; HW=int(__import__('os').environ.get('HW',170))
for v in vs:
    im=Image.open(f'{se.H}/work/{n}/{v}.png'); W=im.width; bg=Image.new('RGB',im.size,(150,163,172)); bg.paste(im,(0,0),im); bg=bg.crop((0,y0,W,y1))
    P=D['P']/s; x,z=(P[:,0]+S['cx'],P[:,2]) if v=='front' else (S['z0']-P[:,2],P[:,0]) if v=='left' else (W-P[:,0]-S['cx'],-P[:,2]); y=1660-P[:,1]
    w,h=int(W*k*2),int((y1-y0)*k*2); scr=np.ascontiguousarray(np.c_[x*k*2,(y-y0)*k*2,1/(3000-z)].astype(np.float32)); f=np.ascontiguousarray(D['f'].astype(np.int32)); out=np.empty((h,w,3),np.float32); out[:]=(150,163,172); zb=np.zeros((h,w),np.float32); nr=np.zeros((len(P),3),np.float32); nr[:]=(.45,.6,.66); U=np.ascontiguousarray(D['uv'].astype(np.float32)); T=np.ascontiguousarray(D['T']); p=se.p
    # flat light so that colours can be compared
    nr[:]=(0,1,0); se.C.ras(len(f),p(f),p(scr),p(U),p(nr),p(T),1024,w,h,p(out),p(zb),2)
    a=[bg.resize((w//2,h//2),Image.LANCZOS),Image.fromarray(out.astype(np.uint8)).resize((w//2,h//2),Image.LANCZOS)]
    c={'front':S['fx'],'back':W-S['fx'],'left':S['face']['zear']}[v] if y0<500 else W//2; o+=[i.crop((int((c-HW)*k),0,int((c+HW)*k),h//2)) for i in a]
    from PIL import ImageDraw
    for i in o[-2:]:
        d=ImageDraw.Draw(i)
        for yy in range((y0//50+1)*50,y1,50): d.line((0,(yy-y0)*k,8,(yy-y0)*k),fill=(255,0,0)); d.text((10,(yy-y0)*k-5),str(yy),fill=(200,0,0))
        for xx in range(int((c-HW)//50+1)*50,int(c+HW),50): X=(xx-c+HW)*k; d.line((X,0,X,8),fill=(255,0,0)); d.text((X-8,9),str(xx),fill=(200,0,0))
W=sum(i.width for i in o); q=Image.new('RGB',(W,o[0].height)); x=0
for i in o: q.paste(i,(x,0)); x+=i.width
q.save(f'{se.H}/or_{n}.png')
