#!/bin/bash
# run.sh <kinds comma> : bundles hd.js with the kinds, pictures in ut/r_<kind>.jpg, four angles, through src/hd.js
cd "$(dirname "$0")"; mkdir -p ../../ut
export NODE_PATH=$(npm root -g) K=$1
python3 - $K <<'P'
import sys,base64,json
ks=sys.argv[1].split(',')
h=open('../../src/hd.js').read().replace("import polis from './hd_polis.bin';",''.join(f"import {k} from '../../src/hd_{k}.bin';" for k in ks)).replace('RAW = { polis }','RAW = { '+','.join(ks)+' }').replace("'./canv.js'","'../../src/canv.js'")
h=h.replace('TW, TH, wh] = q;','TW, TH, wh, mz, my] = q;').replace('TW, TH, wh }; }','TW, TH, wh, mz, my }; }').replace('const mz = .72, my = d.H * .69','const mz = d.mz || .72, my = d.my || d.H * .69'); assert 'd.mz ||' in h and 'wh, mz, my }' in h
open('hd_.js','w').write(h); p=open('page.js').read().replace("'../../src/hd.js'","'./hd_.js'"); open('page_.js','w').write(p)
pics={'hd_'+k:'data:image/webp;base64,'+base64.b64encode(open(f'../../src/img/hd_{k}.webp','rb').read()).decode() for k in ks}
open('pics.js','w').write('window.KINDS='+json.dumps(ks)+';window.SRC='+json.dumps(pics))
P
NODE_PATH=../../src/node_modules ../../src/node_modules/.bin/esbuild page_.js --bundle --format=iife --loader:.bin=binary --outfile=b.js --log-level=warning || exit 1
echo '<body style="margin:0"><script src=pics.js></script><script>window.PIC={};(async()=>{for(const k in SRC){const i=new Image();i.src=SRC[k];await i.decode();PIC[k]=i}const s=document.createElement("script");s.src="b.js";document.body.append(s)})()</script>' > p.html
${WEB:-} timeout 100 node shot.js
