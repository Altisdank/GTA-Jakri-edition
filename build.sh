#!/usr/bin/env bash
# Bundle main.js + three into ONE offline HTML file.  usage: build.sh <src-dir> <out.html> [mobil]
# mobil = the phone page: the big pictures are made smaller here, to the size the phone would have shrunk them to anyway
set -euo pipefail
src=$(cd "$1" && pwd); out=$(realpath -m "$2"); cd "$src"
[ -f package.json ] || npm init -y >/dev/null
[ -d node_modules/three ] && [ -d node_modules/esbuild ] || npm i three@0.170.0 esbuild@0.24.0 --silent
sky=2k; [ "${3:-}" = mobil ] && sky=1k
npx esbuild main.js --bundle --minify --format=esm --loader:.json=json --loader:.glb=dataurl --loader:.bin=binary --loader:.hdr=binary --loader:.mp4=binary --loader:.mp3=dataurl --alias:himmel.hdr=./img/himmel_$sky.hdr --outfile=.bundle.js --log-level=warning
python3 - "$out" "${3:-}" <<'P'
import sys,json,base64,glob,os,io,re
mini=sys.argv[2]=='mobil'; SMALL={'hd_s':.5,'hd_p':.5,'fo_':.5,'hjalte':.5,'tag':.5,'in_':2/3,'kupe':.6,'ratt_':.625,'bilar':.25,'bilmask':.25}
def data(f):
    n=os.path.basename(f); k=next((v for p,v in SMALL.items() if mini and n.startswith(p)),0)
    if not k: return open(f,'rb').read()
    from PIL import Image
    m=Image.open(f); b=io.BytesIO(); m.resize((round(m.width*k),round(m.height*k)),Image.LANCZOS).save(b,'webp',quality=84,method=4); return b.getvalue()
from concurrent.futures import ThreadPoolExecutor
fs=sorted(glob.glob('img/*.webp')); pics={os.path.basename(f)[:-5]:'data:image/webp;base64,'+base64.b64encode(d).decode() for f,d in zip(fs,ThreadPoolExecutor().map(data,fs))}
h=open('index.html',encoding='utf8').read(); j=open('.bundle.js',encoding='utf8').read().replace('</script','<\\/script')
# esbuild unpacks the .bin files one letter at a time in a loop (1.6 s on a fast computer): let the browser do it where it can
j,n=re.subn(r'(new Uint8Array\(128\).{0,160}?return ?\(?([\w$]+)\)? ?=> ?\{)',r'\1if(Uint8Array.fromBase64)return Uint8Array.fromBase64(\2);',j,count=1,flags=re.S); assert n==1, 'the unpacking loop has changed'
# and it gives every byte of them a property of its own (ten million, 1.6 s and a lot of memory): not for those
j,n=re.subn(r'for ?\((let|const) ([\w$]+) of ([\w$]+)\(([\w$]+)\)\)',r'for(\1 \2 of ArrayBuffer.isView(\4)?[]:\3(\4))',j,count=1); assert n==1 and j.index('ArrayBuffer.isView(')<3000, 'the copying loop has changed'
assert '<!--BUNDLE-->' in h, 'index.html needs <!--BUNDLE-->'
open(sys.argv[1],'w',encoding='utf8').write(h.replace('<!--BUNDLE-->','<script>window.MINI='+str(int(mini))+';window.PIC={};window.SOON=[];(async()=>{const s='+json.dumps(pics)+';await Promise.all(Object.entries(s).map(async([k,u])=>{try{const i=new Image();i.src=u;PIC[k]=i;if(/^(in_|ratt_|kupe|finn|nunna|val_|tidning)/.test(k))return;const d=i.decode();if(/^(fo|hd)_/.test(k))SOON.push(d.catch(()=>{}));else await d}catch{delete PIC[k]}}));await(async()=>{'+j+'})()})()</script>'))
P
echo "built $out ($(du -h "$out"|cut -f1))"
