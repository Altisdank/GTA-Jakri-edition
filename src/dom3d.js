// Lund cathedral and Grand Hotel from the owner's 3D models (underlag/domkyrkan_3d, underlag/lund_hus/Grand-Hotel-Lund, made light by tools/gltf/gora.mjs).
// Places them on the map, gives the map their outlines, and lets you walk inside the cathedral: west door, nave, transepts, choir, and the crypt with the giant Finn.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { makeFinn, makeNun, POSE, ready } from './krypta_figur.js';
import UTE from './dom_ute.glb'; import INNE from './dom_inne.glb'; import GN from './grand_nara.glb'; import GF from './grand_fjarran.glb';
const { sin, cos, atan2, hypot, abs, min, max } = Math;

/* ---- where: model units are metres, y up, the west door (cathedral) and the entrance (hotel) look along +z ---- */
const S = 1.06, HS = .95;                                   // the cathedral a little bigger to fill the map's outline, the hotel a little smaller to keep off the street
let P = null; const H = { x: 3350.5, z: -3222, t: -1.846 }; // hotel: middle of the west front, facing Bantorget's park
export function setup(DOM) { const [x, z, , , a] = DOM, t = atan2(-cos(a), -sin(a)); P = { x: x + 2.4 * S * sin(t), z: z + 2.4 * S * cos(t), t, cx: x, cz: z }; }
const world = (Q, s, u, v) => [Q.x + s * (u * cos(Q.t) + v * sin(Q.t)), Q.z + s * (-u * sin(Q.t) + v * cos(Q.t))];
const loc = (Q, s, X, Z) => { const x = (X - Q.x) / s, z = (Z - Q.z) / s; return [x * cos(Q.t) - z * sin(Q.t), x * sin(Q.t) + z * cos(Q.t)]; };

/* ---- outlines for walls, cars and the little map (model units) ---- */
const DOMO = [[-17.7, 36.5], [-4.2, 36.5], [-4.2, 37.6], [4.2, 37.6], [4.2, 36.5], [17.7, 36.5], [17.7, 24.9], [14.9, 24.9], [14.9, -11], [21.5, -11], [21.5, -26.2], [7.7, -26.2], [7.7, -35.1], [4, -40.5], [0, -42.4], [-4, -40.5], [-7.7, -35.1], [-7.7, -26.2], [-21.5, -26.2], [-21.5, -11], [-14.9, -11], [-14.9, 24.9], [-17.7, 24.9]];
const HOTO = [[-25.8, -16.5], [25.8, -16.5], [25.8, 4.3], [-25.8, 4.3]];
export const outline = () => DOMO.map(([u, v]) => world(P, S, u, v)), hotelOutline = () => HOTO.map(([u, v]) => world(H, HS, u, v));
export const HOTEL_AT = [H.x, H.z];
/* the verandas: tables in the glazed restaurant rooms either side of the entrance (model x 7..22, z 0..4, floor 1.35 m up), two seats each, a few left empty */
const TABLES = [9.2, 12.9, 16.6, 20].flatMap(x => [[-x, 2.9], [x, 2.9]]), FLOOR = 1.35;
export const guests = () => TABLES.flatMap(([u, v], n) => [[u - .6, v, Math.PI / 2], [u + .6, v, -Math.PI / 2]].filter((_, k) => (n * 2 + k) % 7 !== 3).map(([a, b, al]) => { const [x, z] = world(H, HS, a, b); return [x, z, H.t + al, FLOOR * HS]; }));
export const domTop = (X, Z) => { const [u, v] = loc(P, S, X, Z); return (abs(u) > 6 && v > 24.9 ? 55.9 : 22.7) * S; }, hotelTop = () => 21.7 * HS;

/* ---- inside the cathedral: rooms are boxes [u0, u1, v0, v1, floor, ceiling, indoors] in model units; the floor may be a slope ---- */
const stair = (u, v) => 3 * (-15.1 - v) / 5.3;
const ROOMS = [[-1.7, 1.7, 30, 33.5, 0, 7], [-5.6, 5.6, 24.6, 33.9, 0, 12], [-13.3, 13.3, -11.2, 24.6, 0, 20], [-6.6, 6.6, -15.1, -11, 0, 20], [-19.4, -6.6, -24.3, -11, 0, 20], [6.6, 19.4, -24.3, -11, 0, 20],
  [-6.3, 6.3, -20.4, -15.1, stair, 20], [-5.8, 5.8, -34.6, -20.4, 3, 20], [-5, 5, -39.6, -34.6, 3, 18], [-6.2, 6.2, -32.8, -16, -4.9, -.5]]
  .map(([u0, u1, v0, v1, f, top, inn]) => ({ u0, u1, v0, v1, f: typeof f === 'function' ? f : () => f, top, inn: inn || (() => true) }));
/* what stands in the way: columns and pillars [u, v, radius, floor], and boxes [u0, u1, v0, v1, floor] */
const COLS = [...[25.4, 20.8, 16.2, 11.6, 7, 2.4, -2.2, -6.8, -11.4].flatMap(v => [[-6.85, v, 1.05, 0], [6.85, v, 1.05, 0]]),
  ...[-33.05, -28.85, -24.55, -20.35, -16.15].flatMap(v => [-6.55, -2.35, 1.95, 6.15].map(u => [u, v, .4, -4.9])), [-2.15, -23.9, 1.15, -4.9], [0, -30.3, .45, -4.9], [2.15, -28.65, .6, -4.9], [-1.2, -31.8, .55, -4.9], [1.2, -31.8, .55, -4.9]]
  .filter(([u, v]) => !(abs(u + 2.35) < .3 && abs(v + 24.55) < .3) && !(abs(u - 1.95) < .3 && abs(v + 28.85) < .3));   // Finn and the twisted column stand in those two places
const BOXES = [[-1.8, 1.8, -13.7, -12.4, 0], [-4.5, 4.5, -32.9, -31.1, 3], [-7.1, -3.8, -8.3, -5.1, 0], [-9.7, -6.8, -20.6, -16, 0], [-17.3, -14.2, -24.7, -23.5, 0], [12, 12.9, -25.4, -24.5, 0]];
const at = (u, v, y) => { let b = null, lo = null; for (const r of ROOMS) if (u >= r.u0 && u <= r.u1 && v >= r.v0 && v <= r.v1) { const f = r.f(u, v); if (f <= y + .62 && (!b || f > b.fl)) b = { r, fl: f }; if (!lo || f < lo.fl) lo = { r, fl: f }; } return b || lo; };
const R = .21 / S, DIR = [...Array(8)].map((_, i) => [cos(i * Math.PI / 4) * R, sin(i * Math.PI / 4) * R]);
const fits = (u, v, y) => { for (const [a, b] of [[0, 0], ...DIR]) { const c = at(u + a, v + b, y); if (!c || abs(c.fl - y) > .62 / S) return false; }
  for (const [cu, cv, r, f] of COLS) if (abs(f - y) < 2 && hypot(u - cu, v - cv) < r + R) return false; for (const [u0, u1, v0, v1, f] of BOXES) if (abs(f - y) < 2 && u > u0 - R && u < u1 + R && v > v0 - R && v < v1 + R) return false; return true; };
const near_ = (X, Z) => P && abs(X - P.cx) < 60 && abs(Z - P.cz) < 60;
export const cell = (X, Z, y = 0) => { if (!near_(X, Z)) return null; const [u, v] = loc(P, S, X, Z), c = at(u, v, y / S); return c && { f: c.fl * S, top: c.r.top * S, in: c.r.inn(u, v) }; };
export function step(ox, oz, X, Z, y) { if (!cell(ox, oz, y)) return null; const yl = y / S, [pu, pv] = loc(P, S, ox, oz), [u, v] = loc(P, S, X, Z), W = (a, b) => world(P, S, a, b);
  if (fits(u, v, yl)) return [X, Z, 0]; if (fits(u, pv, yl)) return [...W(u, pv), 1]; if (fits(pu, v, yl)) return [...W(pu, v), 1]; return [ox, oz, 1]; }
/* down into the crypt beside the choir steps, and up again */
const DOWN = [[-8.2, -13.4], [7.3, -17.6]], UP = [[-4.7, -17.1], [4.7, -17.1]], ALTAR = [0, -29.7], BELOW = [4.1, -26.7];   // and by the high altar, down to the crypt below it
export function near(F) { if (!near_(F.x, F.z)) return null; const [u, v] = loc(P, S, F.x, F.z), yl = F.y / S, go = (q, f) => () => { const [x, z] = world(P, S, q[0], q[1]); Object.assign(F, { x, z, y: f * S, vx: 0, vz: 0, vy: 0 }); };
  for (let i = 0; i < 2; i++) { if (abs(yl) < .6 && hypot(u - DOWN[i][0], v - DOWN[i][1]) < 2.6) return { t: 'Gå ner i kryptan', go: go(UP[i], -4.9) };
    if (abs(yl + 4.9) < .6 && hypot(u - UP[i][0], v - UP[i][1]) < 2) return { t: 'Gå upp ur kryptan', go: go(DOWN[i], 0) }; }
  if (abs(yl - 3) < .6 && abs(u) < 4.6 && v < -28.6 && v > -31.1) return { t: 'Gå ner i kryptan', go: go(BELOW, -4.9) };
  if (abs(yl + 4.9) < .6 && hypot(u - BELOW[0], v - BELOW[1]) < 1.6) return { t: 'Gå upp till altaret', go: go(ALTAR, 3) };
  if (abs(yl) < .6 && abs(u) < 2.2 && v > 37.6 && v < 40.5) return { t: 'Gå in i kyrkan', go: go([0, 31], 0) };   // the west doors stay shut; E takes you through
  if (abs(yl) < .6 && abs(u) < 4 && v > 27.5 && v < 33.6) return { t: 'Gå ut', go: go([0, 40.2], 0) };
  if (giant && finn.t < 0 && abs(yl + 4.9) < .6 && hypot(u - FINN[0], v - FINN[2]) < 2.2) return { t: 'Peta på Finn', go: () => { finn.t = 0; } }; return null; }

/* ---- the models ---- */
let ute = null, inne = null, hotel = null, lamp = null, giant = null, nun = null;
const NUN = [0, -30.3];   // the nun stands between the angel pillars at the east end of the crypt, looking at whoever comes
/* the giant Finn: at rest a stone statue hugging his pillar, as in the crypt. Poked, he wakes: cracks glow, he grows a little bigger, wider and longer, turns round and roars; then he goes back to his pillar */
const FINN = [-2.15, -4.9, -23.75], finn = { t: -1, a: Math.PI, to: 0 };
const ease = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
function rest() { finn.t = -1; finn.a = Math.PI; giant.face(false); giant.hot.uHot.value = giant.hot.uFar.value = 0; giant.arms(POSE.hug, POSE.hug, 0); giant.legs(0, 0, 0); giant.g.scale.set(1, 1, 1); giant.g.rotation.y = finn.a; }
function wake(dt, u, v) { const H = giant.hot, t = finn.t += dt, k = t < 9 ? ease(t / 3) : 1 - ease((t - 9) / 3); H.uT.value = t;
  giant.g.scale.set(1 + .3 * k, 1 + .25 * k, 1 + .3 * k); H.uHot.value = t < 9 ? .6 + .6 * k : 1.2 * k; H.uFar.value = .4 + 3.6 * k;   // bigger, wider and longer, the cracks glowing further and further
  const j = t < 3 ? ease(t / 3) * .03 : 0; giant.g.position.set(FINN[0] + sin(t * 61) * j, FINN[1], FINN[2] + sin(t * 53) * j);
  if (t < 3) giant.arms(POSE.hug, POSE.stand, ease(t / 3));
  else if (t < 4.5) { finn.to = Math.atan2(u - FINN[0], v - FINN[2]); const d = ((finn.to - finn.a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; finn.a += max(-dt * 2.6, min(dt * 2.6, d)); giant.legs(t * 7, .5, 0); }   // turns round to face you
  else if (t < 9) { giant.face(true); giant.arms(POSE.stand, POSE.rage, ease((t - 4.5) * 2)); giant.legs(0, 0, .08 * ease((t - 4.5) * 2)); giant.neck.rotation.x = -.25 * ease((t - 4.5) * 2); }   // raaaaawr
  else { giant.face(false); giant.neck.rotation.x = 0; giant.arms(POSE.hug, POSE.rage, k); finn.a += (Math.PI - finn.a) * min(1, dt * 1.5); giant.legs(0, 0, 0); }
  giant.g.rotation.y = finn.a; if (t > 12) rest(); }
const load = async url => { const g = new GLTFLoader(); g.setMeshoptDecoder(MeshoptDecoder); return (await g.parseAsync(await (await fetch(url)).arrayBuffer(), '')).scene; };
const dress = (o, cast) => o.traverse(m => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = true; } });
export async function make(scene) {
  const [a, b, c, d] = await Promise.all([UTE, INNE, GN, GF].map(load));
  const g = new THREE.Group(); g.position.set(P.x, .05, P.z); g.rotation.y = P.t; g.scale.setScalar(S); dress(a, true); dress(b, false); g.add(a, b); scene.add(g); ute = a; inne = b;
  if (ready()) { giant = makeFinn(); giant.g.position.set(...FINN); g.add(giant.g); rest(); nun = makeNun(); nun.g.position.set(NUN[0], -4.9, NUN[1]); g.add(nun.g); }
  lamp = new THREE.PointLight('#ffb070', 8, 11 * S, 1.8); lamp.position.set(0, -3.4, -27.5); lamp.visible = false; g.add(lamp);   // a warm light in the crypt, on only down there
  hotel = new THREE.LOD(); dress(c, true); dress(d, true); hotel.addLevel(c, 0).addLevel(d, 140); hotel.position.set(H.x, .02, H.z); hotel.rotation.y = H.t; hotel.scale.setScalar(HS); scene.add(hotel);
  { const wood = new THREE.MeshStandardMaterial({ color: '#4a2a1a', roughness: .7 }), cloth = new THREE.MeshStandardMaterial({ color: '#f1ece2', roughness: .9 }), top = new THREE.CylinderGeometry(.42, .42, .04, 16), leg = new THREE.CylinderGeometry(.05, .05, .72, 6), seat = new THREE.BoxGeometry(.42, .05, .42), back = new THREE.BoxGeometry(.42, .5, .04), T = new THREE.Group();
    for (const [u, v] of TABLES) { const t = new THREE.Mesh(top, cloth), l = new THREE.Mesh(leg, wood); t.position.set(u, FLOOR + .74, v); l.position.set(u, FLOOR + .37, v); T.add(t, l);
      for (const k of [-1, 1]) { const c = new THREE.Mesh(seat, wood), b = new THREE.Mesh(back, wood); c.position.set(u + k * .62, FLOOR + .45, v); b.position.set(u + k * .84, FLOOR + .7, v); b.rotation.y = Math.PI / 2; T.add(c, b); } }
    T.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); c.add(T); } }   // tables and chairs in the near model only
let last = 0, dim = 0; export const gloom = () => dim;
export function tick(x, z, y) { if (!ute) return; const now = performance.now() / 1e3, dt = min(.1, now - last), d = hypot(x - P.cx, z - P.cz); last = now; dim += ((d < 45 && y < -1.5 ? 1 : 0) - dim) * min(1, dt * 3); if (dim < .01) dim = 0; if (lamp) lamp.intensity = 8 * (.82 + .1 * sin(now * 9.1) * sin(now * 4.3) + .08 * sin(now * 23));   // candle flicker if (giant && finn.t >= 0) { const [u, v] = loc(P, S, x, z); wake(dt, u, v); }
  if (nun && d < 45 && y < -1.5) { const [u, v] = loc(P, S, x, z), a = atan2(u - NUN[0], v - NUN[1]), k = Math.abs(a) < 2.2 ? max(-.75, min(.75, a)) : 0, T = now; nun.neck.rotation.y += (k - nun.neck.rotation.y) * (1 - Math.exp(-dt * 2.2)); nun.neck.rotation.z = .1 + .012 * sin(T * .7); nun.g.scale.y = 1 + .0025 * sin(T * 1.5); }   // she lets her head follow you, and breathes
  ute.visible = d < 2600; inne.visible = d < 75; lamp.visible = d < 45 && y < -1.5; hotel.visible = hypot(x - H.x, z - H.z) < 2600; }
