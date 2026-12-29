import sys,glob
from PIL import Image,ImageDraw
out,cols,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);f=sys.argv[4:]
I=[Image.open(x).convert('RGB') for x in f];h=int(w*I[0].height/I[0].width);R=(len(I)+cols-1)//cols
W=Image.new('RGB',(cols*w,R*h))
for i,m in enumerate(I):
    m=m.resize((w,h));ImageDraw.Draw(m).text((4,4),f[i].split('_')[-1],fill=(255,0,0));W.paste(m,(i%cols*w,i//cols*h))
W.save(out,quality=88)
