// The stone giant Finn and the nun. Shape in finn.bin and nunna.bin, pictures in src/img (made by verktyg/krypta_figurer.py from the owner's reference sheets).
// The pictures are not wrapped round the body: front, side and back views are projected onto it where it stood when it was drawn, so they follow along when it moves.
import * as THREE from 'three';
import finnRaw from './finn.bin';
import nunRaw from './nunna.bin';
import { sheet, pic } from './canv.js';
const { sin, cos, PI, min, max } = Math, V = (x, y, z) => new THREE.Vector3(x, y, z);

const unpack = raw => { const dv = new DataView(raw.buffer, raw.byteOffset, raw.byteLength); let o = 0; const u32 = () => { o += 4; return dv.getUint32(o - 4, true); }, take = (T, n) => { const b = n * T.BYTES_PER_ELEMENT, a = new T(raw.slice(o, o + b).buffer); o += b + (4 - b % 4) % 4; return a; };
  const hl = u32(), count = u32(), meta = JSON.parse(new TextDecoder().decode(take(Uint8Array, hl))), geos = [];
  for (let m = 0; m < count; m++) { const n = u32(), k = u32(), P = Float32Array.from(take(Int16Array, n * 3), v => v / 8000), N = Float32Array.from(take(Int8Array, n * 3), v => v / 127), I = take(Uint16Array, k), B = take(Uint8Array, n * 2), W = take(Uint8Array, n), S = take(Uint8Array, n), g = new THREE.BufferGeometry(), at = (q, a, s) => g.setAttribute(q, new THREE.BufferAttribute(a, s)), si = new Uint8Array(n * 4), sw = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { si[i * 4] = B[i * 2]; si[i * 4 + 1] = B[i * 2 + 1]; sw[i * 4 + 1] = W[i] / 255; sw[i * 4] = 1 - W[i] / 255; }
    at('position', P, 3); at('normal', N, 3); at('sid', Float32Array.from(S), 1); if (!m) { at('skinIndex', si, 4); at('skinWeight', sw, 4); } g.setIndex(new THREE.BufferAttribute(I, 1)); geos.push(g); }
  return { meta, geos }; };

/* uniforms shared by all of Finn: glowing cracks (0 to 1), how far they have spread from the place he was poked, eyes */
/* scream: the nun's other face, mixed in by uScream. Her chin drops as far as it does in that picture, and the mouth goes in */
const JAW = `uniform float uScream;vec3 jaw(vec3 p){float f=smoothstep(.066,.1,p.z)*smoothstep(.075,.05,abs(p.x)),l=smoothstep(1.588,1.53,p.y)*step(1.515,p.y)*f;vec2 m=(p.xy-vec2(0.,1.556))/vec2(.021,.02);return vec3(0.,-.024*l,-.016*exp(-dot(m,m)*1.4)*f)*uScream;}`;
const skin = (map, c, front, o, hot) => { const cry = o.cry && front === 'calm'; const m = new THREE.MeshStandardMaterial({ roughness: o.rough, envMapIntensity: .5 }), F = a => a.map(v => v.toFixed(6)), vec = a => `vec4(${F(a)})`; m.defines = { ...m.defines, TORR: '' }; m.customProgramCacheKey = () => 'krypta' + front + o.key;
  m.onBeforeCompile = s => { s.uniforms.uM = { value: map }; if (hot) Object.assign(s.uniforms, hot); if (cry) s.uniforms.uScream = o.cry;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float sid;varying vec3 vB,vC;varying float vS;' + (cry ? 'varying vec3 vD;' + JAW : '')).replace('#include <begin_vertex>', '#include <begin_vertex>\nvB=position;vC=normal;vS=sid;' + (cry ? 'vD=jaw(position);transformed+=vD;' : ''));
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      uniform sampler2D uM;varying vec3 vB,vC;varying float vS;${cry ? 'uniform float uScream;varying vec3 vD;' : ''}${hot ? 'uniform float uHot,uFar,uT;uniform vec3 uAt;' : ''}
      vec2 cell(vec4 c,float a,float y){return vec2(c.x*a+c.y,1.-(c.z*y+c.w));}
      vec3 look(){vec3 n=normalize(vC),w=pow(abs(n),vec3(6.));float f=n.z>0.?w.z:0.,b=n.z>0.?0.:w.z,s=w.x*${o.side};f+=1e-4;vec3 q=vB;
        vec4 F=${front === 'front' ? vec(c.front) : vec(c[front])};vec3 a=texture2D(uM,cell(F,q.x,q.y)).rgb*f;${cry ? `a=mix(a,texture2D(uM,cell(${vec(c.scream)},q.x,q.y+vD.y)).rgb*f,uScream);` : ''}
        a+=texture2D(uM,cell(${vec(c.back)},q.x,q.y)).rgb*b;a+=texture2D(uM,cell(vS>.5?${vec(c.side2)}:${vec(c.side)},q.z,q.y)).rgb*s;return a/(f+b+s);}`)
      .replace('#include <map_fragment>', `vec3 pc=look();float lum=dot(pc,vec3(.3,.59,.11));diffuseColor.rgb*=pc*${o.lift};`)
      .replace('#include <normal_fragment_maps>', `{float h=sqrt(lum)*${o.bump};vec3 X=dFdx(-vViewPosition),Y=dFdy(-vViewPosition);vec3 r1=cross(Y,normal),r2=cross(normal,X);float det=dot(X,r1);normal=normalize(abs(det)*normal-sign(det)*(clamp(dFdx(h),-.02,.02)*r1+clamp(dFdy(h),-.02,.02)*r2));}`)
      .replace('#include <emissivemap_fragment>', hot ? `{float d=distance(vB,uAt),in_=smoothstep(uFar,uFar-.35,d);float k=smoothstep(${front === 'front' ? '.032,.008' : '.016,.003'},lum)${front === 'roar' ? '*smoothstep(.10,.16,length((vB.xy-vec2(0.,2.44))*vec2(1.,.8)))' : ''}*in_*uHot;totalEmissiveRadiance+=vec3(3.2,.75,.12)*k*(.75+.25*sin(uT*9.+d*14.));${front === 'roar' ? 'totalEmissiveRadiance+=vec3(3.,2.3,1.4)*smoothstep(.28,.6,lum)*step(.1,normalize(vC).z)*step(vB.y,' + o.eye[1] + ')*step(' + o.eye[0] + ',vB.y)*step(abs(vB.x),.12);' : ''}}` : ''); }; return m; };

/* a bone points from its joint along `rest`; a pose says where it should point instead */
const turnTo = (rest, want) => new THREE.Quaternion().setFromUnitVectors(rest, want);
const figure = (raw, name, px, o, hot) => { const { meta, geos } = unpack(raw), g = new THREE.Group(), map = sheet(name, ...px); map.wrapS = map.wrapT = THREE.ClampToEdgeWrapping; map.generateMipmaps = true; return { g, meta, geos, mat: k => skin(map, meta.cells, k, o, hot), o }; };
const solid = m => { m.castShadow = m.receiveShadow = true; m.frustumCulled = false; return m; };

/* poses: where the upper arms, forearms and hands point (x to the figure's left, y up, z ahead) */
const D = (x, y, z) => V(x, y, z).normalize();
export const POSE = {
  hug: { aL: [D(1, -.12, .02), D(.35, .1, 1), D(-.75, .1, .7)], aR: [D(.35, -.3, .85), D(.62, .02, .85), D(1, .05, .1)] },
  stand: { aL: [D(.38, -.92, .05), D(.17, -.93, .3), D(-.05, -.95, .3)], aR: [D(-.38, -.92, .05), D(-.17, -.93, .3), D(.05, -.95, .3)] },
  rage: { aL: [D(.93, .1, -.1), D(.45, .85, .3), D(.1, .95, .3)], aR: [D(-.93, .1, -.1), D(-.45, .85, .3), D(-.1, .95, .3)] },
  reach: { aL: [D(.5, -.35, .8), D(-.1, .1, 1), D(-.1, -.2, 1)], aR: [D(-.5, -.35, .8), D(.1, .1, 1), D(.1, -.2, 1)] },
  high: { aL: [D(.5, -.5, .6), D(0, 0, 1), D(-.1, -.3, 1)], aR: [D(-.55, .8, .1), D(-.1, .9, .5), D(0, .7, .7)] },
  low: { aL: [D(.5, -.6, .4), D(0, -.1, 1), D(-.1, -.3, 1)], aR: [D(.1, -.55, .85), D(.6, -.55, .6), D(.6, -.7, .4)] } };

export function makeFinn() { const hot = { uHot: { value: 0 }, uFar: { value: 0 }, uT: { value: 0 }, uAt: { value: V(0, 1.6, .3) } }, { g, meta, geos, mat } = figure(finnRaw, 'finn', [2667, 900], { key: 'f', rough: .93, side: '1.', lift: '1.25', bump: '.035', eye: ['2.55', '2.65'] }, hot), J = meta.J, at = (q, s) => V(q[0] * s, q[1], q[2]);
  const hipY = J.hip[1], trunk = new THREE.Bone(), neck = new THREE.Bone(), bones = [trunk, neck], limbs = {}, rest = {}; trunk.position.set(0, hipY, 0); const base = V(0, hipY, 0); neck.position.copy(at(J.neck, 1)).sub(base); trunk.add(neck);
  for (const [k, s] of [['L', 1], ['R', -1]]) { const sh = at(J.sh, s), el = at(J.el, s), wr = at(J.wr, s), a = [new THREE.Bone(), new THREE.Bone(), new THREE.Bone()]; a[0].position.copy(sh).sub(base); a[1].position.copy(el).sub(sh); a[2].position.copy(wr).sub(el); trunk.add(a[0]); a[0].add(a[1]); a[1].add(a[2]); bones.push(...a); limbs['a' + k] = a; rest['a' + k] = [el.clone().sub(sh).normalize(), wr.clone().sub(el).normalize(), D(-s * .1, -1, .05)]; }
  for (const [k, s] of [['L', 1], ['R', -1]]) { const h = at(J.hip, s), n = at(J.kn, s), a = [new THREE.Bone(), new THREE.Bone()]; a[0].position.copy(h).sub(base); a[1].position.copy(n).sub(h); trunk.add(a[0]); a[0].add(a[1]); bones.push(...a); limbs['l' + k] = a; }
  const body = solid(new THREE.SkinnedMesh(geos[0], mat('front'))); g.add(trunk, body); trunk.updateMatrixWorld(true); body.bind(new THREE.Skeleton(bones)); const headAt = at(J.neck, 1).negate(), calm = solid(new THREE.Mesh(geos[1], mat('calm'))), roar = solid(new THREE.Mesh(geos[2], mat('roar'))); calm.position.copy(headAt); roar.position.copy(headAt); neck.add(calm, roar); roar.visible = false;
  const q = new THREE.Quaternion(), p = new THREE.Quaternion(), d = V(0, 0, 0);
  /* arms part of the way from one pose to another */ const arms = (a, b, t) => { for (const k of ['aL', 'aR']) { p.identity(); limbs[k].forEach((bone, i) => { d.copy(a[k][i]).lerp(b[k][i], t).normalize(); q.copy(turnTo(rest[k][i], d)); bone.quaternion.copy(p.clone().invert().multiply(q)); p.copy(q); }); } };
  /* ph = where he is in his stride, k = how long the strides are; lean = forward bend of the trunk */ const legs = (ph, k, lean, y = 0) => { trunk.rotation.set(lean, sin(ph) * .1 * k, sin(ph) * .05 * k); trunk.position.y = hipY + y - (1 - Math.abs(cos(ph))) * .05 * k; for (const [n, s] of [['lL', 0], ['lR', PI]]) { const t = ph + s; limbs[n][0].rotation.set(-sin(t) * .62 * k - lean, 0, 0); limbs[n][1].rotation.set(max(0, cos(t)) * 1.05 * k + .12 * k, 0, 0); } };
  return { g, neck, trunk, hot, arms, legs, high: meta.high, face: r => { roar.visible = r; calm.visible = !r; } }; }

/* arms(k): 0 they hang, 1 they reach for whoever stands before her. cry: 0 to 1, the scream */
export function makeNun() { const cry = { value: 0 }, { g, meta, geos, mat } = figure(nunRaw, 'nunna', [2770, 1056], { key: 'n', rough: .86, side: '.8', lift: '1.05', bump: '.006', cry }), J = meta.J, trunk = new THREE.Bone(), neck = new THREE.Group(), bones = [trunk], limbs = [], at = (q, s) => V(q[0] * s, q[1], q[2]);
  for (const s of [1, -1]) { const sh = at(J.sh, s), el = at(J.el, s), a = new THREE.Bone(), b = new THREE.Bone(); a.position.copy(sh); b.position.copy(el).sub(sh); trunk.add(a); a.add(b); bones.push(a, b); const r0 = el.clone().sub(sh).normalize(), r1 = at(J.wr, s).sub(el).normalize(), q0 = turnTo(r0, D(s * .2, -.02, 1)), q1 = turnTo(r1, D(-s * .22, .3, 1)); limbs.push([a, q0], [b, q0.clone().invert().multiply(q1)]); }
  const body = solid(new THREE.SkinnedMesh(geos[0], mat('front'))), head = solid(new THREE.Mesh(geos[1], mat('calm'))), I = new THREE.Quaternion(); g.add(trunk, body); trunk.updateMatrixWorld(true); body.bind(new THREE.Skeleton(bones)); neck.position.set(...J.neck); head.position.set(...J.neck).negate(); neck.add(head); g.add(neck);
  return { g, neck, cry, high: meta.high, arms: k => { for (const [b, q] of limbs) b.quaternion.slerpQuaternions(I, q, k); } }; }
export const ready = () => !!(pic('finn') && pic('nunna'));
