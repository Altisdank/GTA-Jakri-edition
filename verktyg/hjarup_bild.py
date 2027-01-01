# the pictures of the second mission: the back wall of the yard in Lund and the taped bag. python hjarup_bild.py <folder with lund_bakgard.webp and vaska.png> <src/img>
import sys; from PIL import Image, ImageFilter
a,o=sys.argv[1:3]
w=Image.open(a+'/lund_bakgard.webp').convert('RGB').crop((210,205,1352,800)).resize((1024,534),Image.LANCZOS)
# the brown bag in the picture goes: more of the door over it, with soft edges (the real bag lies there in the game)
d=w.crop((446,358,562,424)).resize((116,66)); k=Image.new('L',(116,66),0); k.paste(255,(8,6,108,66)); w.paste(d.resize((116,68)),(446,424),k.filter(ImageFilter.GaussianBlur(3)).resize((116,68)))
w=w.point([round(255*(i/255)**.68) for i in range(256)]*3) # taken at night: lighter, so that it also fits by day
w.save(o+'/gard_vagg.webp',quality=82)
v=Image.open(a+'/vaska.png').convert('RGBA'); w=v.width//3; A=v.crop((0,0,int(v.width*.41),v.height)); A=A.crop(A.getbbox()); B=v.crop((int(v.width*.415),0,int(v.width*.585),v.height)); B=B.crop(B.getbbox())
s=Image.new('RGBA',(512,256)); s.paste(A.resize((352,256),Image.LANCZOS),(0,0)); s.paste(B.resize((160,256),Image.LANCZOS),(352,0)); s.save(o+'/vaska.webp',quality=85); print(A.size,B.size)
