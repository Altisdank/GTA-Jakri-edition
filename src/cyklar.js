// Parked bicycles to steal: out of the racks, up from the ground, and the ones the player has left. There is one bicycle to ride (bike.js); it takes over the colour and basket of the one that is taken, and the old one stays where it was.
import * as THREE from 'three';
import { props } from './world.js';
import { mark } from './mark.js';
import * as FORM from './cykelform.js';
const { sin, cos, abs, hypot, PI } = Math, LEFT = 8;
export function makeCyklar({ G, B, W, life, smash, stop, posts, S }) {
  const me = B.me, F = G.F, left = [], C = { left, look: { c: '#1f4a3c', b: false } };
  const o = (g, m) => life.inst(g, LEFT, m, 160), P = { styre: o(FORM.styre(), { color: '#1f2224', metalness: .3 }), hjul: o(FORM.hjulen(), { color: '#1f2224', metalness: .3 }), ram: o(FORM.ram(), { roughness: .45, metalness: .25 }), korg: o(FORM.korg(), { color: FORM.KORG }) };
  const col = new THREE.Color(), M = new THREE.Matrix4(), E = new THREE.Euler(0, 0, 0, 'YXZ'), Q = new THREE.Quaternion(), T = new THREE.Vector3(), ONE = new THREE.Vector3(1, 1, 1), NIL = new THREE.Matrix4().makeScale(0, 0, 0);
  const lay = () => { for (let i = 0; i < LEFT; i++) { const b = left[i]; if (b) M.compose(T.set(b.x, mark(b.x, b.z) + (b.down ? .05 : 0), b.z), Q.setFromEuler(E.set(0, b.a, b.down ? -1.38 : -.13)), ONE); for (const k in P) P[k].setMatrixAt(i, b && (k !== 'korg' || b.look.b) ? M : NIL); P.ram.setColorAt(i, col.set(b ? b.look.c : '#fff')); } };
  /* on to the bicycle that stands at x, z; what one rode before is left behind, unless it is up on a roof or down on the track */
  const mount = (x, z, a, look) => { if (abs(me.fy || 0) < .3) { left.push({ look: C.look, x: me.x, z: me.z, a: me.a, down: me.down, t: 0 }); if (left.length > LEFT) left.shift(); } lay(); C.look = look; B.paint.color.set(look.c); B.korg.visible = look.b; Object.assign(me, { x, z, a, v: 0, fy: 0, fv: 0, de: 0, dd: 0, lean: .05, lv: 0, dr: 0, down: 0, foot: 1, back: false, still: 0, jolt: 0 }); B.hold(); G.armed = false; G.mode = 'bike'; B.mount(true); S.click(); };
  /* out of the rack: where the whole bicycle has room, as close as can be, the nose towards the most open way */
  const free = (x, z) => !stop(x, z) && !life.hit(x, z) && !posts(x, z).some(p => hypot(p[0] - x, p[1] - z) < p[2] + .32) && !smash.near(x, z, .32);
  const out = (x, z) => { let b = -9, o = [F.x, F.z, F.a]; for (const d of [.7, 1.35, 1.8, 2.4]) for (let i = 0; i < 12; i++) { const e = i * PI / 6, X = x + sin(e) * d, Z = z + cos(e) * d; if (!free(X, Z)) continue; for (let j = 0; j < 12; j++) { const h = j * PI / 6, s = sin(h), c = cos(h); if (!free(X - s * .55, Z - c * .55)) continue; let r = 0; while (r < 5 && free(X + s * (r + .5), Z + c * (r + .5))) r += .5; const k = r < .5 ? -9 : r - d * .8 + cos(h - e) * .4; if (k > b) { b = k; o = [X, Z, h]; } } } return o; };
  const steal = p => { const [x, z] = p.down ? [p.o.position.x, p.o.position.z] : [p.x, p.z]; smash.take(p); mount(...out(x, z), p.look); W.add(.1); life.scare(F.x, F.z, 9, 'bike'); };
  /* the closest one within reach: [metres, what the button does] */
  C.near = () => { let b = 1.75, n = null; if (F.y < -1) return [b, n]; const look = (x, z, t, go) => { const d = hypot(x - F.x, z - F.z); if (d < b) { b = d; n = { t, go }; } };
    for (const q of left) look(q.x, q.z, 'Ta cykeln', () => { left.splice(left.indexOf(q), 1); mount(q.x, q.z, q.a, q.look); });
    for (const p of props) if (p.look) { if (!p.down) look(p.x, p.z, 'Sno cykeln', () => steal(p)); else if (p.s && smash.live.includes(p) && p.o.position.y < 1.5) look(p.o.position.x, p.o.position.z, 'Sno cykeln', () => steal(p)); } return [b, n]; };
  /* left ones are cleared away when nobody has been near for a while */
  let t = 0; C.tick = dt => { if ((t += dt) < 1) return; t = 0; const n = left.length; for (let i = n; i--;) if (++left[i].t > 180 && hypot(left[i].x - G.pl.x, left[i].z - G.pl.z) > 70) left.splice(i, 1); if (left.length < n) lay(); };
  lay(); return C;
}
