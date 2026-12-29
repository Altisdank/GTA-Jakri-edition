// The player: one skinned body made from three pictures of the same figure (front, side, back). hjalte.bin has the points, the joints they follow and where they lie in the picture (src/img/hjalte.webp).
// The old loose parts (chest, head, thighs, shins, arms) are still what moves in bike.js; here they are only the bones.
import * as THREE from 'three';
import raw from './hjalte.bin';
import { sheet, pic } from './canv.js';
export const ON = () => !!pic('hjalte');
const V = (x, y, z) => new THREE.Vector3(x, y, z), UP = V(0, 1, 0), J = { hip: [.0941, .8623, .0241], kne: [.1327, .4945, .0169], ank: [.1568, .0989, -.0145], sh: [.1725, 1.4171, -.0338], el: [.2894, 1.1722, -.0241], wr: [.4112, .9503, .0265] }, HIP = .885;
/* where the shoulder sits on the chest */
export const SHO = [.1725, 1.4171 - HIP, -.0338];
export function makeHero(rider, { torso, skull, legs, arms, LEG }, coarse) {
  const dv = new DataView(raw.buffer, raw.byteOffset), n = dv.getUint32(0, true), k = dv.getUint32(4, true); let o = 8; const take = (T, m) => { const a = new T(raw.slice(o, o + m * T.BYTES_PER_ELEMENT).buffer); o += m * T.BYTES_PER_ELEMENT; return a; };
  const P = take(Int16Array, n * 3), U = take(Uint16Array, n * 2), I = take(Uint16Array, k), N = take(Int8Array, n * 3), B = take(Uint8Array, n * 2), W = take(Uint8Array, n), g = new THREE.BufferGeometry(), si = new Uint8Array(n * 4), sw = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) { si[i * 4] = B[i * 2]; si[i * 4 + 1] = B[i * 2 + 1]; sw[i * 4 + 1] = W[i] / 255; sw[i * 4] = 1 - W[i] / 255; }
  g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(P, v => v / 16000), 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(N, v => v / 127), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(U, v => v / 65535), 2)); g.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4)); g.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4)); /* forearms and legs first, head, chest and upper arms last: through the rider's own eyes only the first part is drawn */
  const near = b => b < 2 || b === 5 || b === 11, own = v => (near(B[v * 2]) ? 255 - W[v] : 0) + (near(B[v * 2 + 1]) ? W[v] : 0) > 100, limbs = [], trunk = []; for (let t = 0; t < k; t += 3) (own(I[t]) || own(I[t + 1]) || own(I[t + 2]) ? trunk : limbs).push(I[t], I[t + 1], I[t + 2]); I.set(limbs); I.set(trunk, limbs.length);
  g.setIndex(new THREE.BufferAttribute(I, 1));
  const S = coarse ? 1024 : 2048, map = sheet('hjalte', S, S); map.flipY = false; map.needsUpdate = true;
  /* a limb in the pictures is a little longer or shorter than the one in the game: it is stretched to fit */
  const at = (q, s) => V(q[0] * s, q[1], q[2]), seg = (a, b, L) => { const d = b.clone().sub(a); return new THREE.Matrix4().compose(a.clone().lerp(b, .5), new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize()), V(1, d.length() / L, 1)).invert(); }, move = (x, y, z) => new THREE.Matrix4().makeTranslation(-x, -y, -z);
  const bones = [torso, skull], inv = [move(0, HIP, 0), move(0, 1.515, .0)], fing = [];
  for (const [i, s] of [[0, 1], [1, -1]]) { const l = legs[i], a = arms[i], f = new THREE.Group(), h = at(J.hip, s), kn = at(J.kne, s), an = at(J.ank, s), sh = at(J.sh, s), el = at(J.el, s), wr = at(J.wr, s), fore = seg(wr, el, .27);
    /* the fingers bend at the knuckles, towards the body */ const kp = V(s * .445, .862, .036).applyMatrix4(fore), ax = V(0, 0, 1).transformDirection(fore); a.b.add(f); f.position.copy(kp); fing.push({ f, ax, s }); bones.push(l.a, l.b, l.f, a.a, a.b, f); inv.push(seg(kn, h, LEG), seg(an, kn, LEG), move(an.x, an.y, an.z), seg(el, sh, .29), fore, new THREE.Matrix4().makeTranslation(-kp.x, -kp.y, -kp.z).multiply(fore)); }
  const m = new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial({ map, roughness: .82 })); m.material.defines.RELIEF = '.01'; /* skin and cloth, not brick */ m.castShadow = true; m.receiveShadow = true; m.frustumCulled = false; m.onBeforeShadow = () => g.setDrawRange(0, Infinity); m.onBeforeRender = () => g.setDrawRange(0, skull.visible ? Infinity : limbs.length); rider.add(m); m.bind(new THREE.Skeleton(bones, inv), new THREE.Matrix4());
  for (const o_ of [torso, skull]) for (const c of o_.children) c.visible = false; for (const q of [...legs.flatMap(l => [l.a, l.b, l.f]), ...arms.flatMap(a => [a.a, a.b, a.h])]) q.geometry = new THREE.BufferGeometry();
  /* how closed the hands are: 0 hanging, 1 round a handle */
  return { mesh: m, grip: (k_, only) => { for (const q of fing) if (only === undefined || only === q.s) q.f.quaternion.setFromAxisAngle(q.ax, -q.s * k_ * 1.5); } }; }
