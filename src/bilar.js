// Twenty-eight cars (the last two are slow EPA pick-ups, 30 km/h) computed from pictures of real shapes: the outline from the side, the front and the back gives the body, and the same pictures are painted on it. No maker's marks.
// All share one grid of points. Where each point lies is read from a table, a row per kind, so every car in town is drawn in one go. Colour of an instance: red = minus one minus the kind, green = paint, blue = twice four times the lamps, plus the snow on the windows.
import * as THREE from 'three';
import { unzlibSync } from 'three/examples/jsm/libs/fflate.module.js';
import raw from './bilar.bin';
import { sheet, pic } from './canv.js'; import { light } from './latt.js';
const KN = 28, RI = 48, RJ = 27, NV = RI * RJ, IN = 20, MI = 7, MJ = 5, NM = MI * MJ, NW = (NV + 2 * NM) * 2 + 5;
const b = unzlibSync(raw), dv = new DataView(b.buffer, b.byteOffset), info = k => Array.from({ length: IN }, (_, i) => dv.getFloat32((k * IN + i) * 4, true));
export const INFO = Array.from({ length: KN }, (_, k) => info(k)), ON = () => !!(pic('bilar') && pic('bilmask'));
export const PAINT = ['#edf1f3', '#adb4b7', '#575d62', '#21232b', '#891c30', '#cb2834', '#e26c24', '#f3c02a', '#285346', '#889a85', '#1f3658', '#2161a0', '#76b0ce', '#a45137', '#c3ac8f', '#673f80'], BURNT = 40;
/* wheels: [front z, back z, size, x] */
export const wheelsOf = k => { const q = INFO[k]; return [q[1], q[2], q[3] / .33, q[19] * .93 - .105]; };
let U; const uni = () => { if (U) return U; const d = new Float32Array(NW * KN * 4), P0 = KN * IN * 4, N0 = P0 + KN * NV * 6;
  for (let k = 0; k < KN; k++) { const q = INFO[k], put = (v, x, y, z, a, e, f, w) => { const o = (k * NW + v * 2) * 4; d.set([x, y, z, w, a, e, f, 0], o); }; for (let v = 0; v < NV; v++) { const p = P0 + (k * NV + v) * 6, n = N0 + (k * NV + v) * 3; put(v, dv.getInt16(p, true) / 2000, dv.getInt16(p + 2, true) / 2000, dv.getInt16(p + 4, true) / 2000, dv.getInt8(n) / 127, dv.getInt8(n + 1) / 127, dv.getInt8(n + 2) / 127, 0); }
    for (const s of [0, 1]) for (let i = 0; i < MI; i++) for (let j = 0; j < MJ; j++) { const a = i / (MI - 1) * 6.28318, e = (j / (MJ - 1) - .5) * 3.14159, x = Math.cos(e) * Math.cos(a), y = Math.sin(e), z = Math.cos(e) * Math.sin(a); put(NV + s * NM + i * MJ + j, (s ? -1 : 1) * (q[16] - .03) + x * .11, q[17] + y * .075, q[18] + z * .055, x, y, z, 1); }
    d.set(q.slice(0, 20), (k * NW + (NV + 2 * NM) * 2) * 4); }
  const t = new THREE.DataTexture(d, NW, KN, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; const /* every kind has a fine body now (hd.js), so this is hardly ever seen */ z = light ? 4 : 1, f = sheet('bilar', 2420 / z, 2712 / z), m = sheet('bilmask', 1210 / z, 1356 / z); m.colorSpace = THREE.NoColorSpace; f.anisotropy = 8;
  return U = { bT: { value: t }, bP: { value: f }, bM: { value: m }, bC: { value: PAINT.map(c => new THREE.Color(c)) }, lampF: { value: .3 } }; };
export const lampU = () => uni().lampF;
const grid = () => { const n = NV + 2 * NM, I = [], q = (o, i, j, w, f) => { const a = o + i * w + j, c = a + w; f ? I.push(a, a + 1, c, c, a + 1, c + 1) : I.push(a, c, a + 1, a + 1, c, c + 1); }; for (let i = 0; i < RI - 1; i++) for (let j = 0; j < RJ - 1; j++) q(0, i, j, RJ, 0); for (const s of [0, 1]) for (let i = 0; i < MI - 1; i++) for (let j = 0; j < MJ - 1; j++) q(NV + s * NM, i, j, MJ, 1); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setIndex(I); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .8, 0), 2.8); return g; };
const patch = (m, depth) => { m.onBeforeCompile = s => { Object.assign(s.uniforms, uni());
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
uniform sampler2D bT; uniform vec3 bC[16]; varying vec4 bV; varying vec3 bN; flat varying vec4 bA; flat varying vec4 bR; flat varying vec4 bL; flat varying vec4 bQ;
int bK() { return int(floor(-instanceColor.r - .5)); } vec4 bF(int i) { return texelFetch(bT, ivec2(i, bK()), 0); }`)
    .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = bF(gl_VertexID * 2 + 1).xyz;')
    .replace('#include <begin_vertex>', `vec4 b0 = bF(gl_VertexID * 2); vec3 transformed = b0.xyz * vec3(.93, 1., 1.); { int o = ${(NV + 2 * NM) * 2}; vec4 a = bF(o), r = bF(o + 1), c = bF(o + 2), e = bF(o + 3); int p = int(instanceColor.g + .5); bA = a; bV = b0; bN = bF(gl_VertexID * 2 + 1).xyz; vec3 own = vec3(c.xyz); bL = vec4(p < 16 && c.w > .5 ? bC[p] : own, c.w); bR = vec4(r.w > .5 ? bL.rgb : r.xyz, e.x); float l = floor(instanceColor.b * .5); bQ = vec4(float(bK()), l * .25, instanceColor.b - l * 2., instanceColor.g > 30. ? 1. : 0.); if (e.z > .5) bQ.x += 100.; }`);
  if (depth) return;
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D bP; uniform sampler2D bM; uniform float lampF; varying vec4 bV; varying vec3 bN; flat varying vec4 bA; flat varying vec4 bR; flat varying vec4 bL; flat varying vec4 bQ; vec3 bE; float bG;')
    .replace('#include <color_fragment>', `{ vec3 p = bV.xyz, n = normalize(bN); bE = vec3(0.); bG = 0.; float k = mod(bQ.x, 100.); bool dk = bQ.x > 99.;
      if (bV.w > .5) diffuseColor.rgb = dk || bL.w < .5 && (k < 9. || k > 25.) ? vec3(.012) : bL.rgb;
      else { if (abs(p.x) > .3 && min(length(vec2(p.z - bA.y, p.y - bA.w)), length(vec2(p.z - bA.z, p.y - bA.w))) < bA.w * 1.13) discard;
        vec2 o = vec2(mod(k, 5.) * 484., floor(k / 5.) * 452.), S = o + vec2(2. + (bA.x - p.z) * 100., 223. - p.y * 100.), E = o + vec2(p.z > 0. ? 121. + p.x * 100. : 363. - p.x * 100., 449. - p.y * 100.); const vec2 W = vec2(2420., 2712.); S = vec2(S.x, W.y - S.y) / W; E = vec2(E.x, W.y - E.y) / W;
        vec3 t1 = texture2D(bP, S).rgb, t2 = texture2D(bP, E).rgb; float m1 = smoothstep(.35, .65, texture2D(bM, S).g), m2 = smoothstep(.35, .65, texture2D(bM, E).g), w = smoothstep(.5, .66, abs(n.x)); vec3 a1 = mix(t1, bL.rgb * t1.g * 2., m1), a2 = mix(t2, bL.rgb * t2.g * 2., m2), c = mix(a2, a1, w); float m = mix(m2, m1, w);
        float roof = max(smoothstep(.93, .98, n.y), smoothstep(.42, .28, abs(n.z)) * (1. - w)) * step(bR.w * .8, p.y); c = mix(c, bR.rgb, roof); float dark = (1. - m) * (1. - roof) * smoothstep(.09, .02, dot(c, vec3(.333))) * step(bR.w * .52, p.y); bG = dark; wxK = mix(1., bQ.z, dark);
        float red = (1. - m) * smoothstep(.06, .3, c.r - 2.2 * max(c.g, c.b)) * step(p.z, -1.2) * (bL.w > .5 || bL.r < 2.5 * bL.b ? 1. : 0.), lum = dot(c, vec3(.333)); bE = c * red * .3 * bQ.y + vec3(1., .93, .78) * lampF * (1. - m) * step(1.2, p.z) * step(.4, abs(p.x)) * smoothstep(.25, .6, lum) * step(.42, p.y / bR.w) * step(p.y / bR.w, .68) * .8; diffuseColor.rgb = c; if (p.y < .19) diffuseColor.rgb = vec3(.01); }
      if (bQ.w > .5) { diffuseColor.rgb = diffuseColor.rgb * .05 + .006; bE *= 0.; bG = 0.; wxK = 0.; }
      if (!gl_FrontFacing) { wxK = 0.; diffuseColor.rgb = vec3(.004); bE *= 0.; } }`)
    .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor = bQ.w > .5 || !gl_FrontFacing ? .95 : mix(roughnessFactor, .07, bG);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += bE;'); };
  m.customProgramCacheKey = () => 'bilar' + (depth ? 'D' : ''); return m; };
export const carsMat = () => patch(new THREE.MeshStandardMaterial({ roughness: .32, metalness: .1, envMapIntensity: 1.2, side: THREE.DoubleSide })), carsDepth = () => patch(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide }), 1), carsGeo = grid;
