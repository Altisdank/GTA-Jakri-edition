import sys; from PIL import Image,ImageDraw
D=sys.argv[1]; ids=[int(x) for x in sys.argv[3:]] or range(96); w=230; c=10; ids=list(ids); O=Image.new('RGB',(w*c,w*((len(ids)+c-1)//c)),'#99a')
for i,k in enumerate(ids):
    a=Image.open(f'{D}/{k:03d}.bin').convert('RGBA'); a.thumbnail((w,w)); O.paste(a,(i%c*w,i//c*w),a); ImageDraw.Draw(O).text((i%c*w+4,i//c*w+4),str(k),fill='red')
O.save(sys.argv[2],quality=85)
