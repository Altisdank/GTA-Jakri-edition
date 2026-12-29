import glob,os,sys,hashlib
from PIL import Image; import numpy as np
from concurrent.futures import ThreadPoolExecutor
def kat(i):
    if i in(0,2,3,4,15,17) or 5<=i<=14 or i in(16,18,22): return 'Karaktarer'
    if i==1 or 19<=i<=58: return 'Fordon'
    if 59<=i<=65: return 'Texturer'
    if i in(84,85,86,88): return 'Tag'
    if i==87 or i>=89: return 'Varor'
    if i in(70,72,73,75,76,78,79,80,81,82,83): return 'Flora'
    return 'Gata'
def en(f):
    i=int(f[3:6]); im=Image.open(f); im.load(); a=np.asarray(im.convert('RGBA'))[...,3]; d=f'../TAF-V3-HD/{kat(i)}'; os.makedirs(d,exist_ok=True); im.save(f'{d}/{i:03d}.webp',quality=95,method=4); return i,kat(i),im.size,round(float((a<20).mean()),2),hashlib.md5(open(f,'rb').read()).hexdigest()
with ThreadPoolExecutor(4) as p: r=list(p.map(en,sorted(glob.glob('v3/*.bin'))))
import collections; print(collections.Counter(x[1] for x in r),'unika',len({x[4] for x in r})); print('utan genomskinlig bakgrund:',[(x[0],x[1]) for x in r if x[3]<.03 and x[1]!='Texturer'])
