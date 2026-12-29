#!/bin/bash
# visa.sh out "views" kind kind ... ; views = comma list
S=/tmp/claude-0/s/470882287284/scratchpad; cd $S/b3; W=$S/w/bil3; out=$1; vw=$2; shift 2
mkdir -p pv; cp $W/src/canv.js pv/; for f in $(grep -o "from './[a-z_]*.js'" $W/src/canv.js | sed "s/.*'.\/\(.*\)'/\1/"); do cp $W/src/$f pv/; done
sed -e "s/^import polis.*$/const BINS = window.BINS;/" -e "s/const RAW = { polis }/const RAW = BINS/" -e "s/hE; float hR;/hE; float hR; float wxK;/" $W/src/hd.js > pv/hd.js
[ -f hdx.sed ] && sed -i -f hdx.sed pv/hd.js
cat > pv/main.js <<'J'
import * as THREE from 'three'; import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js'; import { dress } from './hd.js';
const w = 560, h = 380, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(w, h); r.toneMapping = THREE.ACESFilmicToneMapping; r.toneMappingExposure = 1.05; r.shadowMap.enabled = true;
const VW = { fl: [.65, 1.7, 5.6], s: [1.57, 1.1, 5.6], bl: [2.5, 1.9, 5.6], nf: [.35, 1.3, 3.6], t: [-.7, 3.6, 5], f: [0, 1.1, 5.4], b: [3.14, 1.2, 5.4], r: [-1.57, 1.1, 5.6], fr: [-.8, 1.5, 5.4], nb: [2.8, 1.4, 3.9], up: [1.57, 7, .3] };
window.go = (kinds, views) => { const C = document.createElement('canvas'); C.width = w * views.length; C.height = h * kinds.length; const g = C.getContext('2d'); kinds.forEach((k, j) => { const s = new THREE.Scene(); s.background = new THREE.Color('#9fb4c4'); s.environment = new THREE.PMREMGenerator(r).fromScene(new RoomEnvironment(), .04).texture; s.environmentIntensity = .55; const d = new THREE.DirectionalLight('#fff4e0', 2.6); d.position.set(4, 7, 5); d.castShadow = true; d.shadow.mapSize.set(2048, 2048); Object.assign(d.shadow.camera, { left: -4, right: 4, top: 4, bottom: -4 }); d.shadow.bias = -.0005; d.shadow.normalBias = .02; s.add(d, new THREE.HemisphereLight('#cfe0f0', '#555048', .8)); const f = new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#77787a' })); f.receiveShadow = true; s.add(f);
  const c = {}, q = dress(k, c, s, [new THREE.MeshStandardMaterial({ color: '#13e' }), new THREE.MeshStandardMaterial({ color: '#13e' })]); q.visible = true; c.st_ = .0; c.sn = 0; q.userData.move();
  const cam = new THREE.PerspectiveCamera(48, w / h, .1, 60); views.forEach((v, i) => { const [a, y, D] = VW[v], hi = q.userData.big || 1; cam.position.set(Math.sin(a) * D, y, Math.cos(a) * D); cam.lookAt(0, .72, v[0] === 'n' ? (v === 'nf' ? .8 : -.8) : 0); r.render(s, cam); g.drawImage(r.domElement, i * w, j * h); }); }); return C.toDataURL('image/jpeg', .9); };
J
python3 - $W "$@" <<'P'
import sys,base64,json
W=sys.argv[1]; b={};p={}
for k in sys.argv[2:]:
    b[k]=base64.b64encode(open(f'{W}/src/hd_{k}.bin','rb').read()).decode(); p['hd_'+k]='data:image/webp;base64,'+base64.b64encode(open(f'{W}/src/img/hd_{k}.webp','rb').read()).decode()
open('pv/d.js','w').write('window.B64='+json.dumps(b)+';window.P64='+json.dumps(p))
P
node_modules/.bin/esbuild pv/main.js --bundle --format=iife --outfile=pv/m.js --log-level=error || exit 1
echo '<body><script src=d.js></script><script>window.BINS={};for(const k in B64)BINS[k]=Uint8Array.from(atob(B64[k]),c=>c.charCodeAt(0));window.PIC={};(async()=>{for(const k in P64){const i=new Image();i.src=P64[k];await i.decode();PIC[k]=i}const s=document.createElement("script");s.src="m.js";s.onload=()=>window.ok=1;document.body.append(s)})()</script>' > pv/i.html
cat > pv/run.js <<'J'
const { chromium } = require('playwright'), fs = require('fs'); (async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] }), p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message.slice(0, 400))); p.on('console', m => m.type() === 'error' && console.log(m.text().slice(0, 900))); await p.goto('file://' + __dirname + '/i.html'); await p.waitForFunction(() => window.ok, null, { timeout: 30000 }); const u = await p.evaluate(([k, v]) => go(k, v), [process.argv[4].split(','), process.argv[3].split(',')]); fs.writeFileSync(process.argv[2], Buffer.from(u.split(',')[1], 'base64')); await b.close(); })();
J
export NODE_PATH=$(npm root -g); KS=$(IFS=,; echo "$*"); $S/web.sh timeout 100 node pv/run.js $out $vw "$KS"
