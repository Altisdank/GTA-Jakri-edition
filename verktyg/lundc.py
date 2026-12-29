# Cuts the painted views of Lund C into flat pieces for the game: python3 lundc.py <folder with hall, kafe_ut, kiosk_ut, hus, kiosk_disk, kiosk_in, kiosk_rum, kafe_disk, kafe_in, kafe_rum .png> <src/img>
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S,O=sys.argv[1:3]; P=lambda n:Image.open(f'{S}/{n}.png').convert('RGB')
def save(im,n,w=None,q=84):
    if w and im.width>w: im=im.resize((w,round(im.height*w/im.width)),Image.LANCZOS)
    im.save(f'{O}/lc_{n}.webp',quality=q,method=6); print(n,im.size)
def even(im):                             # takes away the sheen that is painted on a floor
    a=np.asarray(im,float); b=np.asarray(im.filter(ImageFilter.GaussianBlur(60)),float); return Image.fromarray(np.clip(a/b*a.mean((0,1)),0,255).astype('uint8'))
def quad(im,p,w,h):                       # four corners (from top left, clockwise) -> straight picture
    A=[];b=[]
    for (X,Y),(x,y) in zip([(0,0),(w,0),(w,h),(0,h)],p): A+= [[X,Y,1,0,0,0,-x*X,-x*Y],[0,0,0,X,Y,1,-y*X,-y*Y]]; b+=[x,y]
    return im.transform((w,h),Image.PERSPECTIVE,np.linalg.solve(np.array(A,float),np.array(b,float)),Image.BICUBIC)
F=lambda n,s:ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/{n}.ttf',s)
def wipe(im,box,src):                     # hides something behind a piece of the same wall
    x0,y0,x1,y1=box; p=im.crop((src[0],src[1],src[0]+x1-x0,src[1]+y1-y0)); m=Image.new('L',p.size,0); ImageDraw.Draw(m).rectangle((3,3,p.width-4,p.height-4),fill=255); im.paste(p,(x0,y0),m.filter(ImageFilter.GaussianBlur(1.5)))
# the hall
h=P('hall'); save(h.crop((218,205,1305,705)),'hall',1087)
k=P('kafe_ut'); d=ImageDraw.Draw(k)
for x0,x1 in ((330,402),(414,568),(590,762),(774,942),(964,1114),(1132,1200)):      # the letters stand in front of the panes: each pane is filled from what is just above
    s=k.crop((x0,250,x1,298)).resize((x1-x0,92)).filter(ImageFilter.GaussianBlur(3)); k.paste(s,(x0,298))
for x in (402,568,762,942,1114): k.paste(k.crop((x,246,x+22,298)).resize((22,92)),(x,298))
d.text((767,345),'KAFÉ',font=F('DejaVuSerif-Bold',92),fill='#fbf7ee',anchor='mm',stroke_width=0)
for x0,x1,t in ((85,232,95),(1300,1465,1312)):                                       # benches are built for real, so tiles go on down to the floor
    p=k.crop((t,470,t+100,700))
    for x in range(x0,x1,100): k.paste(p.crop((0,0,min(100,x1-x),205)),(x,700))
save(k.crop((85,0,1465,906)),'kafe_ut',1380); save(k.crop((95,472,190,690)),'kakel')
# the cafe
k=P('kafe_disk'); save(k.crop((8,52,1528,958)),'kafe_disk',1520); k=P('kafe_in'); save(k.crop((370,283,1168,712)),'kafe_in')
save(even(quad(P('kafe_rum'),[(568,760),(968,760),(1168,1000),(368,1000)],512,640)),'kafe_golv',q=80)
save(quad(k,[(1417,392),(1494,372),(1494,632),(1417,612)],256,420),'kafe_hylla'); save(quad(k,[(1318,268),(1404,215),(1404,625),(1318,608)],256,512),'kafe_fonster')
# the kiosk
k=P('kiosk_disk'); save(k.crop((5,122,1530,955)),'kiosk_disk',1525); k=P('kiosk_in'); r=k.crop((768,225,1173,700)); b=k.crop((358,225,1173,700)); m=r.crop((110,0,405,475)); b.paste(m.transpose(Image.FLIP_LEFT_RIGHT),(815-405-405+0,0)); save(b,'kiosk_in')
save(quad(k,[(1403,310),(1530,253),(1535,966),(1403,884)],256,640),'kyl'); save(quad(k,[(0,250),(118,293),(118,845),(0,940)],256,576),'chips'); save(quad(k,[(230,390),(338,412),(373,583),(272,606)],384,384),'tidningar')
save(quad(k,[(393,628),(504,588),(512,806),(389,937)],512,320),'gondol'); save(k.crop((250,626,391,937)),'gavel'); save(even(quad(k,[(568,740),(968,740),(1168,1000),(368,1000)],512,640)),'golv',q=80)
save(quad(P('kiosk_rum'),[(128,560),(258,552),(286,790),(128,880)],384,384),'godis')
# the house from the street: the whole front, and under it a piece without signs
k=P('hus'); wipe(k,(254,582,292,622),(548,582)); plain=k.copy()
for x in range(290,560,40): plain.paste(k.crop((210,586,250,620)),(x-10,586))
k.paste(k.crop((1300,586,1340,622)).resize((124,36)),(1170,586)); ImageDraw.Draw(k).text((1231,604),'Kiosk',font=F('DejaVuSans-Bold',24),fill='#1c1c1e',anchor='mm')
o=Image.new('RGB',(1536,1024),'#d8c79c'); o.paste(k.crop((0,276,1536,790)),(0,0)); o.paste(plain.crop((160,355,605,790)),(0,540)); save(o,'hus',q=88)
