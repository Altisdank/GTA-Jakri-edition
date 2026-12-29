import sys;from PIL import Image
p=sys.argv[1]; W=Image.new('RGB',(1520,1560))
for i in range(6):
    try: W.paste(Image.open(f'{p}_{i}.jpg'),((i%2)*760,(i//2)*520))
    except Exception as e: print(e)
W.save(p+'_m.jpg',quality=88)
