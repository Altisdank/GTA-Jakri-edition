// The player: one skinned body made from three pictures of the same figure (front, side, back). hjalte.bin has the points, the joints they follow and where they lie in the picture (src/img/hjalte.webp).
// The old loose parts (chest, head, thighs, shins, arms) are still what moves in bike.js; here they are only the bones.
import * as THREE from 'three';
import raw from './hjalte.bin';
import bla from './fo_sp_bla.bin'; import rod from './fo_sp_rod.bin'; import gron from './fo_sp_gron.bin'; import gul from './fo_sp_gul.bin';
import { sheet, pic } from './canv.js';
export const ON = () => !!pic('hjalte');
/* the four figures a player can choose in the lobby (natverk.js), built like the town's people (verktyg/folk/sp_*.py); '' is the old player. The choice is kept like the name */
export const FIGS = ['bla', 'rod', 'gron', 'gul'], KEY = 'taf:figur', RAWF = { bla, rod, gron, gul }, mine = () => { try { const f = localStorage[KEY]; return FIGS.includes(f) ? f : ''; } catch { return ''; } };
/* a town-people body (fo_*.bin, see folk_bild.py): points, picture, triangles, normals, three bones each; scaled so that the shoulder is where this rig has it. size: how tall it really is against that */
function folk(raw) { const dv = new DataView(raw.buffer, raw.byteOffset), n = dv.getUint32(0, true), a = dv.getUint32(4, true), a2 = dv.getUint32(8, true), nj = dv.getUint32(12, true); let o = 16; const take = (T, m) => { const r = new T(raw.slice(o, o + m * T.BYTES_PER_ELEMENT).buffer); o += m * T.BYTES_PER_ELEMENT; return r; };
  const H = take(Float32Array, nj), P = take(Int16Array, n * 3), U = take(Uint16Array, n * 2), I = take(Uint16Array, a); take(Uint16Array, a2); const N = take(Int8Array, n * 3), B = take(Uint8Array, n * 3), W = take(Uint8Array, n * 2), k = 1.4171 / H[10], q = i => [H[i * 3] * k, H[i * 3 + 1] * k, H[i * 3 + 2] * k];
  const si = new Uint8Array(n * 4), sw = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const w0 = W[i * 2], w1 = W[i * 2 + 1]; for (let j = 0; j < 3; j++) si[i * 4 + j] = B[i * 3 + j]; sw[i * 4] = w0 / 255; sw[i * 4 + 1] = w1 / 255; sw[i * 4 + 2] = Math.max(0, 255 - w0 - w1) / 255; }
  return { n, I, pos: Float32Array.from(P, v => v / 16000 * k), U, N, si, sw, J: { hip: q(0), kne: q(1), ank: q(2), sh: q(3), el: q(4), wr: q(5), kn: q(6) }, size: 1 / k }; }
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), J0 = { hip: [.0941, .8623, .0241], kne: [.1327, .4945, .0169], ank: [.1568, .0989, -.0145], sh: [.1725, 1.4171, -.0338], el: [.2894, 1.1722, -.0241], wr: [.4112, .9503, .0265], kn: [.445, .862, .036] }, HIP = .885;
/* where the shoulder sits on the chest */
export const SHO = [.1725, 1.4171 - HIP, -.0338];
export function makeHero(rider, { torso, skull, legs, arms, LEG }, coarse, fig = '') {
  const F = fig && RAWF[fig] && pic('fo_sp_' + fig) ? folk(RAWF[fig]) : null, J = F ? F.J : J0; let n, k, P, U, I, N, si, sw, pos; const g = new THREE.BufferGeometry();
  if (F) ({ n, I, pos, U, N, si, sw } = F, k = I.length); else { const dv = new DataView(raw.buffer, raw.byteOffset); n = dv.getUint32(0, true); k = dv.getUint32(4, true); let o = 8; const take = (T, m) => { const a = new T(raw.slice(o, o + m * T.BYTES_PER_ELEMENT).buffer); o += m * T.BYTES_PER_ELEMENT; return a; };
    P = take(Int16Array, n * 3); U = take(Uint16Array, n * 2); I = take(Uint16Array, k); N = take(Int8Array, n * 3); const B = take(Uint8Array, n * 2), W = take(Uint8Array, n); si = new Uint8Array(n * 4); sw = new Float32Array(n * 4);
    for (let i = 0; i < n; i++) { si[i * 4] = B[i * 2]; si[i * 4 + 1] = B[i * 2 + 1]; sw[i * 4 + 1] = W[i] / 255; sw[i * 4] = 1 - W[i] / 255; } pos = Float32Array.from(P, v => v / 16000); }
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(N, v => v / 127), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(U, v => v / 65535), 2)); g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); /* forearms and legs first, head, chest and upper arms last: through the rider's own eyes only the first part is drawn */
  const near = b => b < 2 || b === 5 || b === 11, own = v => { let w = 0; for (let j = 0; j < 4; j++) if (near(si[v * 4 + j])) w += sw[v * 4 + j]; return w > .39; }, limbs = [], trunk = []; for (let t = 0; t < k; t += 3) (own(I[t]) || own(I[t + 1]) || own(I[t + 2]) ? trunk : limbs).push(I[t], I[t + 1], I[t + 2]); I.set(limbs); I.set(trunk, limbs.length);
  g.setIndex(new THREE.BufferAttribute(I, 1));
  const S = (coarse ? 1024 : 2048) / (F ? 2 : 1), map = sheet(F ? 'fo_sp_' + fig : 'hjalte', S, S); map.flipY = false; map.needsUpdate = true;
  /* a limb in the pictures is a little longer or shorter than the one in the game: it is stretched to fit */
  const at = (q, s) => V(q[0] * s, q[1], q[2]), seg = (a, b, L) => { const d = b.clone().sub(a); return new THREE.Matrix4().compose(a.clone().lerp(b, .5), new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, d.length() / L, 1)).invert(); }, move = (x, y, z) => new THREE.Matrix4().makeTranslation(-x, -y, -z);
  const bones = [torso, skull], inv = [move(0, HIP, 0), move(0, 1.515, .0)], fing = [];
  for (const [i, s] of [[0, 1], [1, -1]]) { const l = legs[i], a = arms[i], f = new THREE.Group(), h = at(J.hip, s), kn = at(J.kne, s), an = at(J.ank, s), sh = at(J.sh, s), el = at(J.el, s), wr = at(J.wr, s), fore = seg(wr, el, .27);
    /* the fingers bend at the knuckles, towards the body */ const kp = V(s * J.kn[0], J.kn[1], J.kn[2]).applyMatrix4(fore), ax = V(0, 0, 1).transformDirection(fore); a.b.add(f); f.position.copy(kp); fing.push({ f, ax, s }); bones.push(l.a, l.b, l.f, a.a, a.b, f); inv.push(seg(kn, h, LEG), seg(an, kn, LEG), move(an.x, an.y, an.z), seg(el, sh, .29), fore, new THREE.Matrix4().makeTranslation(-kp.x, -kp.y, -kp.z).multiply(fore)); }
  const m = new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial({ map, roughness: .82 })); m.name = 'kropp_' + (F ? fig : 'hjalte'); m.material.defines.RELIEF = '.01'; /* skin and cloth, not brick */ m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.onBeforeShadow = () => g.setDrawRange(0, Infinity); m.onBeforeRender = () => g.setDrawRange(0, skull.visible ? Infinity : limbs.length); rider.add(m); m.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4());
  for (const o_ of [torso, skull]) for (const c of o_.children) c.visible = false; for (const q of [...legs.flatMap(l => [l.a, l.b, l.f]), ...arms.flatMap(a => [a.a, a.b, a.h])]) q.geometry = new THREE.BufferGeometry();
  /* how closed the hands are: 0 hanging, 1 round a handle */
  return { mesh: m, size: F ? F.size : 1, grip: (k_, only) => { for (const q of fing) if (only === undefined || only === q.s) q.f.quaternion.setFromAxisAngle(q.ax, -q.s * k_ * 1.5); } }; }
