#!/usr/bin/env bash
# Bundle main.js + three into ONE offline HTML file.  usage: build.sh <src-dir> <out.html>
set -euo pipefail
src=$(cd "$1" && pwd); out=$(realpath -m "$2"); cd "$src"
[ -f package.json ] || npm init -y >/dev/null
[ -d node_modules/three ] && [ -d node_modules/esbuild ] || npm i three@0.170.0 esbuild@0.24.0 --silent
npx esbuild main.js --bundle --minify --format=esm --loader:.json=json --loader:.glb=dataurl --loader:.bin=binary --outfile=.bundle.js --log-level=warning
python3 - "$out" <<'P'
import sys,json,base64,glob,os
pics={os.path.basename(f)[:-5]:'data:image/webp;base64,'+base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob('img/*.webp'))}
h=open('index.html',encoding='utf8').read(); j=open('.bundle.js',encoding='utf8').read().replace('</script','<\\/script')
assert '<!--BUNDLE-->' in h, 'index.html needs <!--BUNDLE-->'
open(sys.argv[1],'w',encoding='utf8').write(h.replace('<!--BUNDLE-->','<script>window.PIC={};(async()=>{const s='+json.dumps(pics)+';await Promise.all(Object.entries(s).map(async([k,u])=>{try{const i=new Image();i.src=u;await i.decode();PIC[k]=i}catch{}}));await(async()=>{'+j+'})()})()</script>'))
P
echo "built $out ($(du -h "$out"|cut -f1))"
