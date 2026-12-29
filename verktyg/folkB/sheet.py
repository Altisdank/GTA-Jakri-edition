import sys
from PIL import Image
k=sys.argv[1]; ims=[Image.open(f'se_{n}_{k}.jpg') for n in sys.argv[2:]]; w=max(i.width for i in ims); o=Image.new('RGB',(w,sum(i.height for i in ims))); y=0
for i in ims: o.paste(i,(0,y)); y+=i.height
o.save(f'sh_{k}.jpg',quality=90)
