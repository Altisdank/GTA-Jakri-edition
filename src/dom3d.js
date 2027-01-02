// Lund cathedral and Grand Hotel from the owner's 3D models (underlag/domkyrkan_3d, underlag/lund_hus/Grand-Hotel-Lund, made light by tools/gltf/gora.mjs).
// Places them on the map, gives the map their outlines, and lets you walk inside the cathedral: west door, nave, transepts, choir, and the crypt with the giant Finn.
import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import { makeFinn, makeNun, POSE, ready } from './krypta_figur.js';
import { wx } from './sky.js';
import UTE from './dom_ute.glb'; import INNE from './dom_inne.glb'; import GN from './grand_nara.glb'; import GF from './grand_fjarran.glb';
const { sin, cos, atan2, hypot, abs, min, max, ceil } = Math;

/* ---- where: model units are metres, y up, the west door (cathedral) and the entrance (hotel) look along +z ---- */
const S = 1.06, HS = .95;                                   // the cathedral a little bigger to fill the map's outline, the hotel a little smaller to keep off the street
let P = null; const H = { x: 3350.5, z: -3222, t: -1.846 }; // hotel: middle of the west front, facing Bantorget's park
export function setup(DOM) { const [x, z, , , a] = DOM, t = atan2(-cos(a), -sin(a)); P = { x: x + 2.4 * S * sin(t), z: z + 2.4 * S * cos(t), t, cx: x, cz: z }; }
const world = (Q, s, u, v) => [Q.x + s * (u * cos(Q.t) + v * sin(Q.t)), Q.z + s * (-u * sin(Q.t) + v * cos(Q.t))];
const loc = (Q, s, X, Z) => { const x = (X - Q.x) / s, z = (Z - Q.z) / s; return [x * cos(Q.t) - z * sin(Q.t), x * sin(Q.t) + z * cos(Q.t)]; };

/* ---- outlines for walls, cars and the little map (model units) ---- */
const DOMO = [[-17.7, 36.5], [-4.2, 36.5], [-4.2, 37.6], [-1.75, 37.6], [-1.75, 34], [1.75, 34], [1.75, 37.6], [4.2, 37.6], [4.2, 36.5], [17.7, 36.5], [17.7, 24.9], [14.9, 24.9], [14.9, -11], [21.5, -11], [21.5, -26.2], [7.7, -26.2], [7.7, -35.1], [4, -40.5], [0, -42.4], [-4, -40.5], [-7.7, -35.1], [-7.7, -26.2], [-21.5, -26.2], [-21.5, -11], [-14.9, -11], [-14.9, 24.9], [-17.7, 24.9]];
const HOTO = [[-25.8, -16.5], [25.8, -16.5], [25.8, 4.3], [-25.8, 4.3]];
export const outline = () => DOMO.map(([u, v]) => world(P, S, u, v)), hotelOutline = () => HOTO.map(([u, v]) => world(H, HS, u, v));
export const HOTEL_AT = [H.x, H.z];
/* the verandas: tables in the glazed restaurant rooms either side of the entrance (model x 7..22, z 0..4, floor 1.35 m up), two seats each, a few left empty */
const TABLES = [9.2, 12.9, 16.6, 20].flatMap(x => [[-x, 2.9], [x, 2.9]]), FLOOR = 1.35;
export const guests = () => TABLES.flatMap(([u, v], n) => [[u - .6, v, Math.PI / 2], [u + .6, v, -Math.PI / 2]].filter((_, k) => (n * 2 + k) % 7 !== 3).map(([a, b, al]) => { const [x, z] = world(H, HS, a, b); return [x, z, H.t + al, FLOOR * HS]; }));
export const domTop = (X, Z) => { const [u, v] = loc(P, S, X, Z); return (abs(u) > 6 && v > 24.9 ? 55.9 : 22.7) * S; }, hotelTop = () => 21.7 * HS;

/* ---- inside the cathedral: rooms are boxes [u0, u1, v0, v1, floor, ceiling, indoors] in model units; the floor may be a slope ---- */
const stair = (u, v) => 3 * (-15.1 - v) / 5.3;
/* the way down to the crypt (cut out of the models by tools/gltf/gora.mjs): stairs down from the north transept, a passage under its floor, a doorway into the crypt */
const WELL = [-14.5, -8.3, -14.6, -12.7], LAND = [-8.3, -6.9, -18.7, -12.7], TUN = [-6.9, -6, -18.7, -17.4], DEEP = -4.9, LID = -2;
/* the ground outside lies under the cathedral floor too: a hole in it over the stairs (land.js puts this in its ground shader, wP = world x, z) */
export const wellCut = (w = 'wP') => { const c = cos(P.t), s = sin(P.t), f = v => v.toFixed(5); return `{ vec2 q = (${w} - vec2(${f(P.x)}, ${f(P.z)})) / ${f(S)}; float u = q.x * ${f(c)} - q.y * ${f(s)}, v = q.x * ${f(s)} + q.y * ${f(c)}; if (-abs(u) > ${WELL[0]} && -abs(u) < ${WELL[1]} && v > ${WELL[2]} && v < ${WELL[3]}) discard; }`; };
const mx = b => [-b[1], -b[0], ...b.slice(2)];   // the same box on the other side of the church
const ramp = u => max(DEEP, min(0, DEEP * (u - WELL[0]) / (WELL[1] - WELL[0])));
const ROOMS = [[-1.7, 1.7, 30, 41, 0, 7, (u, v) => v < 35.6], [...WELL, ramp, 20, null, 1], [...LAND, DEEP, LID, null, 1], [...TUN, DEEP, LID, null, 1], [...mx(WELL), u => ramp(-u), 20, null, 1], [...mx(LAND), DEEP, LID, null, 1], [...mx(TUN), DEEP, LID, null, 1], /* stairs down on both sides of the choir */ [-5.6, 5.6, 24.6, 33.9, 0, 12], [-13.3, 13.3, -11.2, 24.6, 0, 20], [-6.6, 6.6, -15.1, -11, 0, 20], [-19.4, -6.6, -24.3, -11, 0, 20], [6.6, 19.4, -24.3, -11, 0, 20],
  [-6.3, 6.3, -20.4, -15.1, stair, 20], [-5.8, 5.8, -34.6, -20.4, 3, 20], [-5, 5, -39.6, -34.6, 3, 18], [-6.2, 6.2, -32.8, -16, -4.9, -.5]]
  .map(([u0, u1, v0, v1, f, top, inn, deep]) => ({ u0, u1, v0, v1, f: typeof f === 'function' ? f : () => f, top, inn: inn || (() => true), deep }));
/* what stands in the way: columns and pillars [u, v, radius, floor], and boxes [u0, u1, v0, v1, floor] */
const COLS = [...[25.4, 20.8, 16.2, 11.6, 7, 2.4, -2.2, -6.8, -11.4].flatMap(v => [[-6.85, v, 1.05, 0], [6.85, v, 1.05, 0]]),
  ...[-33.05, -28.85, -24.55, -20.35, -16.15].flatMap(v => [-6.55, -2.35, 1.95, 6.15].map(u => [u, v, .4, -4.9])), [-2.15, -23.9, 1.15, -4.9], [2.15, -28.65, .6, -4.9], [-1.2, -31.8, .55, -4.9], [1.2, -31.8, .55, -4.9]]
  .filter(([u, v]) => !(abs(u + 2.35) < .3 && abs(v + 24.55) < .3) && !(abs(u - 1.95) < .3 && abs(v + 28.85) < .3));   // Finn and the twisted column stand in those two places
const BOXES = [[WELL[0], WELL[1] + .2, WELL[3], WELL[3] + .2, 0], [WELL[0], WELL[1] + .2, WELL[2] - .2, WELL[2], 0], [WELL[1], WELL[1] + .2, WELL[2] - .2, WELL[3] + .2, 0],   // the low wall round the stairs
  [-1.8, 1.8, -13.7, -12.4, 0], [-4.5, 4.5, -32.9, -31.1, 3], [-7.1, -3.8, -8.3, -5.1, 0], [-9.7, -6.8, -20.6, -16, 0], [-17.3, -14.2, -24.7, -23.5, 0], [12, 12.9, -25.4, -24.5, 0]];
BOXES.push(...BOXES.slice(0, 3).map(mx));
const hole = (u, v) => -abs(u) > WELL[0] && -abs(u) < WELL[1] && v > WELL[2] && v < WELL[3];   // no floor over the stairs
const at = (u, v, y) => { let b = null, lo = null; for (const r of ROOMS) if (u >= r.u0 && u <= r.u1 && v >= r.v0 && v <= r.v1 && (r.deep || !hole(u, v))) { const f = r.f(u, v); if (f <= y + .62 && (!b || f > b.fl)) b = { r, fl: f }; if (!lo || f < lo.fl) lo = { r, fl: f }; } return b || lo; };
const R = .21 / S, DIR = [...Array(8)].map((_, i) => [cos(i * Math.PI / 4) * R, sin(i * Math.PI / 4) * R]);
const fits = (u, v, y) => { if (her.t >= 0 && her.t < SAID && y < -4 && hypot(u - her.u, v - her.v) < .55) return false; /* one does not walk through the nun while she speaks */ for (const [a, b] of [[0, 0], ...DIR]) { const c = at(u + a, v + b, y); if (!c || abs(c.fl - y) > .62 / S) return false; }
  for (const [cu, cv, r, f] of COLS) if (abs(f - y) < 2 && hypot(u - cu, v - cv) < r + R && !(f < -4 && abs(u) > 6.7)) return false;   /* a crypt pillar half in the wall does not reach into the passage behind it */
  for (const [u0, u1, v0, v1, f] of BOXES) if (abs(f - y) < 2 && u > u0 - R && u < u1 + R && v > v0 - R && v < v1 + R) return false; return true; };
const near_ = (X, Z) => P && abs(X - P.cx) < 60 && abs(Z - P.cz) < 60;
export const cell = (X, Z, y = 0) => { if (!near_(X, Z)) return null; const [u, v] = loc(P, S, X, Z), c = at(u, v, y / S); return c && { f: c.fl * S, top: c.r.top * S, in: c.r.inn(u, v) }; };
/* for the camera: down in the crypt the floor of the church above is no room to back into */ export const wall = (X, Z, y, low) => { if (y > -1.5 || y < -20 || !near_(X, Z)) return false; const [u, v] = loc(P, S, X, Z), c = at(u, v, y / S); return !c || c.fl > y / S + 2.5 || low && /* lying down: a pillar hides everything */ COLS.some(([a, b, r, f]) => f < -4 && hypot(u - a, v - b) < r + .15); };
export function step(ox, oz, X, Z, y) { if (!cell(ox, oz, y)) return null; const yl = y / S, [pu, pv] = loc(P, S, ox, oz), [u, v] = loc(P, S, X, Z), W = (a, b) => world(P, S, a, b);
  if (fits(u, v, yl)) return [X, Z, 0]; if (fits(u, pv, yl)) return [...W(u, pv), 1]; if (fits(pu, v, yl)) return [...W(pu, v), 1]; if (fits(pu, pv, yl)) return [ox, oz, 1];
  /* squeezed into a pillar or a wall: to the closest free spot, or one stands there for ever. Not in the middle of a jump. 2: moved, not walking there */ if (abs((at(pu, pv, yl)?.fl ?? 9) - yl) < .1) for (let q = .1; q < 3; q += .1) for (const [a, b] of DIR) { const s = pu + a / R * q, t = pv + b / R * q; if (fits(s, t, yl)) return [...W(s, t), 2]; } return [ox, oz, 1]; }
/* by the high altar a short way down to the crypt, and up again */
const ALTAR = [0, -29.7], BELOW = [4.1, -26.7];   // and by the high altar, down to the crypt below it
export function near(F) { if (!near_(F.x, F.z)) return null; const [u, v] = loc(P, S, F.x, F.z), yl = F.y / S, go = (q, f) => () => { const [x, z] = world(P, S, q[0], q[1]); Object.assign(F, { x, z, y: f * S, vx: 0, vz: 0, vy: 0 }); };
  if (abs(yl - 3) < .6 && abs(u) < 4.6 && v < -28.6 && v > -31.1) return { t: 'Gå ner i kryptan', go: go(BELOW, -4.9) };
  if (abs(yl + 4.9) < .6 && hypot(u - BELOW[0], v - BELOW[1]) < 1.6) return { t: 'Gå upp till altaret', go: go(ALTAR, 3) };
  if (giant && finn.t < 0 && her.t < 0 && abs(yl + 4.9) < .6 && hypot(u - FINN[0], v - FINN[2]) < 2.2) return { t: 'Peta på Finn', go: () => woken.poke ? woken.poke() : poke(0, 1) }; return null; }

/* ---- the models ---- */
/* a warm light in the crypt, 0 elsewhere. main.js puts it in the scene before the first picture and it is never hidden: three rebuilds every lit shader when the number of lights changes (20 s on a slow phone) */ export const lamp = new THREE.PointLight('#ffb070', 0, 11 * S, 1.8);
/* the window panes seen from indoors */ const panes = new Set(); let ute = null, inne = null, steps = null, hotel = null, giant = null, nun = null;
/* the giant Finn: at rest a stone statue hugging his pillar, as in the crypt. Poked, he wakes: cracks glow, he grows a little bigger, wider and longer, turns round and roars; then he goes back to his pillar */
const FINN = [-2.15, -4.9, -23.75], finn = { t: -1, a: Math.PI, to: 0, cd: 0, hit: null };
/* a blow from Finn since the last look: the way it throws you, in the world (main.js) */
/* what Finn shouts, once each time, for the game to show */
const LINES = ['VEM VÄCKER FINN?!', 'Du hörde mig inte komma, va?', 'GISSA MITT NAMN!', 'Ingen slipper undan jätten Finn!'];
/* what the two of them need from the game (main.js). by(): what the nun's words set off (natt.js), at the one she came to. blind(): the crows cover the picture. curse(s): may she come, after s seconds down here, and from where in her scene. down(): one lies on the floor already. eye: the camera. Playing together: poke() and haunt() tell the others, others() is where they stand, [x, z, y] each */ export const woken = { by: null, poke: null, others: null };
/* t: for how long he has been awake already */ export const poke = (t = 0, mine = 0) => { if (!giant || finn.t >= 0) return; finn.t = t; finn.mine = mine; finn.said = finn.roar = 0; finn.gr = 9; };
const inCrypt = (x, z, y) => { const [u, v] = loc(P, S, x, z); return hypot(x - P.cx, z - P.cz) < 45 && y < -1.5 && abs(u) < 6.6 && v < -15.5 && v > -33 ? [u, v] : null; };
const take = k => { for (const q of [finn, her]) if (q[k]) { const w = q[k]; q[k] = null; return [w, q === her]; } return null; };
/* nobody far from the church reads it */ export const shout = () => { const w = take('say'); return w && away < 60 ? w[0] : null; };
/* their voices: [clip, x, z, y] */ export const voice = () => { const n = take('snd'); if (!n) return null; const p = (n[1] ? nun : giant).g.getWorldPosition(new THREE.Vector3()); return [n[0], p.x, p.z, p.y]; };
/* [x, z, how fast it throws one, how much it hurts] */ export const blow = () => take('hit')?.[0];
const ease = k => k <= 0 ? 0 : k >= 1 ? 1 : k * k * (3 - 2 * k);
function rest() { giant.g.position.set(...FINN); finn.t = -1; finn.a = Math.PI; giant.face(false); giant.hot.uHot.value = giant.hot.uFar.value = 0; giant.arms(POSE.hug, POSE.hug, 0); giant.legs(0, 0, 0); giant.g.scale.set(1, 1, 1); giant.g.rotation.y = finn.a; }
/* poked, he wakes (3 s), turns (1.5 s), roars (1.5 s), then goes after you round the crypt and strikes when he reaches you; when you are gone or after a while he walks back to his pillar, shrinks and turns to stone again */
function wake(dt, u, v, here, me) { const H = giant.hot, p = giant.g.position; let t = finn.t += dt; if (t > 6 && t < 14 && !here) t = finn.t = 14;
  const k = t < 14 ? ease(t / 3) : 1 - ease((t - 14) / 3); H.uT.value = t; giant.g.scale.set(1 + .3 * k, 1 + .25 * k, 1 + .3 * k); H.uHot.value = t < 14 ? .6 + .6 * k : 1.2 * k; H.uFar.value = .4 + 3.6 * k;   // bigger, wider and longer, the cracks glowing further and further
  /* the roar swells for a second before he throws out his arms */ if (t >= 3.6 && t < 6 && !finn.roar) { finn.roar = 1; finn.snd = 'finn_roar'; finn.gr = 9; } if (t > 6 && t < 14 && t > finn.gr) { finn.gr = t + 3 + Math.random() * 2; finn.snd = 'finn_growl1'; }
  const face = (x, z, r) => { const d = ((atan2(x - p.x, z - p.z) - finn.a + 3 * Math.PI) % (2 * Math.PI)) - Math.PI; finn.a += max(-dt * r, min(dt * r, d)); }, walk = (x, z, sp, stop) => { const d = hypot(x - p.x, z - p.z); if (d <= stop) { giant.legs(0, 0, 0); return d; } const s_ = min(d - stop, dt * sp); p.x = max(-5.4, min(5.4, p.x + sin(finn.a) * s_)); p.z = max(-32.2, min(-16.6, p.z + cos(finn.a) * s_)); giant.legs(t * 6, .6, 0); return d; };
  if (t < 3) { const j = ease(t / 3) * .03; p.set(FINN[0] + sin(t * 61) * j, FINN[1], FINN[2] + sin(t * 53) * j); giant.arms(POSE.hug, POSE.stand, ease(t / 3)); }
  else if (t < 4.5) { face(u, v, 2.6); giant.legs(t * 7, .5, 0); }   // turns round to face you
  else if (t < 6) { if (!finn.said) { finn.said = 1; finn.say = LINES[0]; } giant.face(true); giant.arms(POSE.stand, POSE.rage, ease((t - 4.5) * 2)); giant.legs(0, 0, .08 * ease((t - 4.5) * 2)); giant.neck.rotation.x = -.25 * ease((t - 4.5) * 2); }   // raaaaawr
  else if (t < 14) { giant.face(true); giant.neck.rotation.x = 0; face(u, v, 3.2); const d = walk(u, v, 1.9, 1.2); finn.cd -= dt; const sw = max(0, finn.cd - 1.1) / .7;   // after you; a blow when he is close, one every two seconds
    giant.arms(POSE.stand, POSE.rage, sw > 0 ? 1 - sw : 1); if (finn.cd <= 0 && d < 2) { finn.cd = 1.8; finn.snd = 'finn_growl2'; finn.gr = t + 3; finn.say = LINES[1 + (finn.said++ - 1) % 3]; const a = P.t + finn.a; if (me) finn.hit = [sin(a), cos(a), 8, 30]; } }
  else { giant.face(false); giant.arms(POSE.hug, POSE.rage, k); face(FINN[0], FINN[2], 2.6); if (walk(FINN[0], FINN[2], 1.4, .05) <= .05) finn.a += (Math.PI - finn.a) * min(1, dt * 2); if (t > 17) { if (hypot(p.x - FINN[0], p.z - FINN[2]) > .1) finn.t = 16.9; else return rest(); } }   // back to his pillar
  giant.g.rotation.y = finn.a; }
/* ---- the nun. Nobody sees her on the way down. When one has been in the crypt for a moment she stands behind one's back and says the curse, which brings the night (natt.js). The crows cover the picture, and when they are gone one faces her and she attacks. After dark she does not speak, she attacks at once. Once for every time one goes down, until one is out of there or for nine seconds ---- */
/* how loud she is, tenth by tenth of a second: her mouth follows it */ const LOUD = '000000007976576435365633555566467535542111100566773648854763577743321111499987896588954796696354754221100';
const CURSE = [[1, 'Maledictio cadat super hanc urbem.'], [4.52, 'Viventes mortui fiant.'], [7.25, 'A media nocte usque ad lucem.']]; /* the seconds are those of ljud/nun.mp3 */ export const SAID = 10.2;
const her = { t: -1, u: 0, v: 0, a: 0, here: 0, done: 0, cry: 0, arms: 0 }, turn = (a, b) => atan2(sin(b - a), cos(b - a));
/* a free place some steps from [u, v], in a straight line from it and outside the picture */
/* any: after some seconds without one (the camera has its back against a wall) also in the picture, and round a pillar */ const spot = (u, v, any) => { const E = woken.eye, f = E.getWorldDirection(new THREE.Vector3()), look = atan2(f.x, f.z), B = { s: 9, q: null }, O = (woken.others?.() || []).map(o => loc(P, S, o[0], o[1])); for (let r = 1.7; r < 4.6; r += .4) for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, n = ceil(r / .25); let ok = true; for (let k = any ? n : 1; ok && k <= n; k++) { const s = u + sin(a) * r * k / n, w = v + cos(a) * r * k / n; ok = abs(s) < 6.1 && w < -16.3 && fits(s, w, -4.9); } if (!ok) continue;
    const q = [u + sin(a) * r, v + cos(a) * r]; if (O.some(o => hypot(o[0] - q[0], o[1] - q[1]) < 1.1)) continue; const [X, Z] = world(P, S, ...q), dx = X - E.position.x, dz = Z - E.position.z; if (abs(turn(look, atan2(dx, dz))) < (any ? .2 : 1.1) || hypot(dx, dz) < .7) continue; const s = abs(turn(look + Math.PI, P.t + a)) * .5 + abs(r - 2.1) * .4; if (s < B.s) { B.s = s; B.q = q; } } return B.q; };
/* the film while she speaks (main.js), for whoever is down here: oneself with her behind one's shoulder, then her face, closer and closer, and out of the dark the scream */
export const filming = (x, z, y) => her.t > 1 && (her.set < 2 || her.t - her.t0 < .85) && !!inCrypt(x, z, y);
export function shoot(cam, T) { const t = her.t, [pu, pv] = loc(P, S, T.x, T.z), b = atan2(pu - her.u, pv - her.v), tall = cam.aspect < 1, at = (u, y, v) => { const [x, z] = world(P, S, u, v); return new THREE.Vector3(x, (y - 4.9) * S, z); }; let q = null;
  if (t < 4.45) for (const [r, o] of [[1.5, .55], [1.5, -.55], [1.1, .7], [1.1, -.7]]) { const s = pu + sin(b + o) * r, w = pv + cos(b + o) * r; if (!fits(s, w, -4.9)) continue; const k = 1 - .05 * (t - 1), m = b + Math.PI + o * .6; q = 1; cam.position.copy(at(pu + sin(b + o) * r * k, 1.42, pv + cos(b + o) * r * k)); cam.lookAt(at(s + sin(m) * 3, 1.5, w + cos(m) * 3)); cam.fov = tall ? 66 : 38; break; }
  if (!q) { const near = t > 7.2, cry = her.set === 2, r = cry ? .88 - .2 * ease((t - her.t0) / .85) : near ? .66 - .05 * (t - 7.2) : .98 - .06 * (t - 4.4), a = her.a + (near ? -.16 : .2); cam.position.copy(at(her.u + sin(a) * r, near ? 1.5 : 1.56, her.v + cos(a) * r)); { const f = cry ? .235 : 0; /* she leans forward */ cam.lookAt(at(her.u + sin(her.a) * f, cry ? 1.545 : near ? 1.585 : 1.55, her.v + cos(her.a) * f)); } cam.rotateZ(near ? .1 : -.05); cam.fov = tall ? 52 : 40; } }
export const spoken = () => her.t >= SAID;
export const nunAt = () => world(P, S, her.u, her.v);
/* she is after oneself: where she is */ export const hunting = () => her.t >= 0 && her.set === 2 && her.me && !her.end ? nunAt() : null;
/* down in the crypt: where the way up by the altar is */ export const wayUp = (x, z, y) => P && inCrypt(x, z, y) ? world(P, S, ...BELOW) : null;
/* the scream turns one's head: where she is, [x, z], for the first half second of it */
export const glare = () => her.t >= 0 && her.set === 2 && her.t - her.t0 < .6 && her.me ? nunAt() : null;
/* t: for how long she has been there already */ export const haunt = (t, u, v, mine = 0) => { if (!nun) return; if (her.t >= 0) { /* two at the same moment: the one the others saw */ if (her.t < 2) { her.u = u; her.v = v; her.mine = mine; } return; } Object.assign(her, { t, u, v, mine, done: 1, said: 0, set: 0, cry: 0, arms: 0, cd: .9, lost: 0, veil: 0, wind: 0, dark: .45, end: 0, snd: t < 2 ? 'nun' : null }); her.a = NaN; };
function stalk(dt, u, v, here, me) { const p = nun.g.position, I = k => 1 - Math.exp(-dt * k); let t = her.t += dt; const to = atan2(u - her.u, v - her.v); if (her.a !== her.a) her.a = to; her.dark -= dt; if (her.end && (her.end -= dt) <= 0) { her.t = -1; return; } let cry = 0, arms = 0, lean = 0;
  const go = d => { for (const o of [0, .45, -.45, .9, -.9, 1.4, -1.4]) { const s = her.u + sin(her.a + o) * d, w = her.v + cos(her.a + o) * d; if (abs(s) < 6.2 && fits(s, w, -4.9)) { her.u = s; her.v = w; return; } } };
  if (t < SAID) { /* she speaks, and the other face shows through */ if (abs(turn(her.a, to)) > .5) her.a += turn(her.a, to) * I(1.6); if (her.said < 3 && t > CURSE[her.said][0]) her.say = CURSE[her.said++][1]; cry = .06 * (LOUD[t * 10 | 0] || 0) + (t > 9 ? 0 : .05); arms = .3 * ease((t - 7.2) / 2.6); }
  else { if (!her.set) { her.set = 1; if (her.mine && t < SAID + 1) woken.by?.(); }
    if (t < SAID + .5) { cry = .05; arms = .4; } else if (woken.blind?.() && (her.veil += dt) < 6) { t = her.t = SAID + .5; cry = .05; arms = 1; } /* nobody is struck by what he cannot see */
    else { her.me = me; if (her.set < 2) { her.set = 2; her.snd = 'nun_scream1'; her.cd = woken.film?.() ? 2.1 : 1.3; her.t0 = t; }
      cry = 1; lean = .16; her.lost = here ? 0 : her.lost + dt; const d = hypot(u - her.u, v - her.v), lies = me && woken.down?.();
      /* half a second before a blow she screams and lifts her arms: who gets out of reach is missed. Not while he lies there, nor just as he gets up */ if (lies) { her.cd = max(her.cd, 1.2); her.wind = 0; } her.cd -= dt; if (her.cd < .55 && !her.wind) { if (here && d < 1.8) { her.wind = 1; her.snd = 'nun_scream2'; } else her.cd = .55; }
      arms = her.wind ? 1 : her.cd > 2.3 ? max(0, (her.cd - 2.6) / .3) : t - her.t0 < .9 ? 1 : .45; her.a += turn(her.a, to) * I(9); if (here && her.cd < 1.9 && t - her.t0 > (woken.film?.() ? .85 : .5) && d > .95) go(min(d - .9, dt * (her.wind ? 1.6 : 3.7)));
      if (her.wind && her.cd <= 0) { her.wind = 0; if (here && d < 1.35) { her.cd = 2.9; const a = P.t + her.a; if (me) her.hit = [sin(a), cos(a), 3.6, 25]; } else her.cd = .9; }
      if (!her.end && (her.lost > .8 || t - her.t0 > 9)) { her.end = .4; her.dark = .9; } } }
  her.cry += (cry - her.cry) * I(16); her.arms += (arms - her.arms) * I(arms > her.arms ? 9 : 14); nun.cry.value = her.cry; nun.arms(her.arms); her.near = here ? hypot(u - her.u, v - her.v) : 9; p.set(her.u, -4.9 + (lean ? .03 * sin(t * 6) : 0), her.v); nun.g.rotation.set(lean * her.cry, her.a, lean ? .05 * sin(t * 4.3) : 0); nun.g.scale.y = 1 + .0025 * sin(t * 1.5);
  const k = max(-.75, min(.75, turn(her.a, to))); nun.neck.rotation.y += (k - nun.neck.rotation.y) * I(3); nun.neck.rotation.z = .1 + .012 * sin(t * .7) + (lean ? .12 * sin(t * 17) * sin(t * 3.1) : 0); }
/* what the cut-out holes need: the steps down, the walls of the shaft and the passage, and the two west doors standing open. Materials from the models themselves */
function stairs(ute_, inne_) { const M = {}; for (const o of [ute_, inne_]) o.traverse(m => { if (m.isMesh) for (const q of [].concat(m.material)) M[q.name] ||= q; });
  const wall = M.Crypt || M.Stone, floor = M.Floor || wall, step = M.Stone || wall, oak = M.Oak || M.Walnut || wall, B = new Map(), G = new THREE.Group();
  const quad = (m, a, b, c, d, n) => { const e = [0, 1, 2].map(i => b[i] - a[i]), f = [0, 1, 2].map(i => c[i] - a[i]), g = [e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]]; if (g[0] * n[0] + g[1] * n[1] + g[2] * n[2] < 0) [b, d] = [d, b];   // turned to face the way n says
    const L = B.get(m) || B.set(m, { p: [], n: [], u: [] }).get(m), ax = abs(n[0]) > .5 ? [2, 1] : abs(n[1]) > .5 ? [0, 2] : [0, 1]; for (const q of [a, b, c, a, c, d]) { L.p.push(...q); L.n.push(...n); L.u.push(q[ax[0]] / 1.6, q[ax[1]] / 1.6); } };
  const X = (m, u, v0, v1, y0, y1, f) => quad(m, [u, y0, v0], [u, y0, v1], [u, y1, v1], [u, y1, v0], [f, 0, 0]), Z = (m, v, u0, u1, y0, y1, f) => quad(m, [u0, y0, v], [u1, y0, v], [u1, y1, v], [u0, y1, v], [0, 0, f]), Y = (m, y, u0, u1, v0, v1, f) => quad(m, [u0, y, v0], [u1, y, v0], [u1, y, v1], [u0, y, v1], [0, f, 0]);
  const [a0, a1, b0, b1] = WELL, n = 24, run = (a1 - a0) / n, rise = -DEEP / n;
  for (let k = 0; k < n; k++) { const u = a0 + k * run, y = -(k + .5) * rise; Y(step, y, u, u + run, b0, b1, 1); X(step, u, b0, b1, y, y + rise, 1); }   // treads and risers
  Z(wall, b1, a0, a1, DEEP, 0, -1); Z(wall, b0, a0, a1, DEEP, 0, 1); X(wall, a0, b0, b1, DEEP, 0, 1); X(wall, a1, b0, b1, LID, 0, -1);   // the shaft, and the wall over the passage where it goes on under the floor
  for (const [v, f] of [[b1, 1], [b0, -1]]) { Z(step, v + f * .2, a0, a1 + .2, 0, .9, f); Y(step, .9, a0, a1 + .2, min(v, v + f * .2), max(v, v + f * .2), 1); } X(step, a1 + .2, b0 - .2, b1 + .2, 0, .9, 1); Y(step, .9, a1, a1 + .2, b0, b1, 1);   // the low wall round it
  const [c0, c1, d0, d1] = LAND, [, e1, f0, f1] = TUN; Y(floor, DEEP, c0, e1 - .3, d0, d1, 1); Y(wall, LID, c0, c1, d0, d1, -1); Y(wall, LID, c1, e1 - .3, f0, f1, -1); Y(floor, DEEP, c1, e1 - .3, f0, f1, 1);
  X(wall, c0, d0, b0, DEEP, LID, 1); Z(wall, d1, c0, c1, DEEP, LID, -1); Z(wall, d0, c0, c1, DEEP, LID, 1); X(wall, c1, f1, d1, DEEP, LID, -1); Z(wall, f1, c1, e1 - .3, DEEP, LID, -1); Z(wall, f0, c1, e1 - .3, DEEP, LID, 1);   // the passage to the crypt
  for (const [m, L] of B) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(L.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(L.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(L.u, 2)); const o = new THREE.Mesh(g, m); o.receiveShadow = true; G.add(o); }
  { const W = new THREE.Group(); W.add(...G.children.map(o => o.clone())); W.scale.x = -1; G.add(W); }   // the same stairs on the other side
  const rev = M.Weathered || wall; for (const e of [-1, 1]) X(rev, e * 1.9, 34, 35.6, 0, 4.6, -e); Y(rev, 4.6, -1.9, 1.9, 34, 35.6, -1);   // the sides and top of the doorway through the thick west wall
  for (const [m, L] of B) if (m === rev) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(L.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(L.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(L.u, 2)); G.add(new THREE.Mesh(g, m)); }
  for (const e of [-1, 1]) { const d = new THREE.Mesh(new THREE.BoxGeometry(1.9, 4.3, .12), oak), h = new THREE.Group(); h.position.set(e * 1.92, 0, 35.65); h.rotation.y = e * 1.75; d.position.set(-e * .95, 2.15, 0); d.castShadow = true; h.add(d); G.add(h); }   // the west doors, open outwards
  return G; }
const load = async url => { const g = new GLTFLoader(); g.setMeshoptDecoder(MeshoptDecoder); return (await g.parseAsync(await (await fetch(url)).arrayBuffer(), '')).scene; };
const dress = (o, cast) => o.traverse(m => { if (m.isMesh) { m.castShadow = cast; m.receiveShadow = true; } });
/* at the start only the lamp of the crypt: a light that came later would have every shader in the game built again */
const g = new THREE.Group(); let scene = null; export const make = s => { scene = s; g.position.set(P.x, .05, P.z); g.rotation.y = P.t; g.scale.setScalar(S); lamp.position.set(0, -3.4, -27.5); g.add(lamp); s.add(g); };
/* The models are opened on the way to Lund, before they can be seen (2600 m), or as soon as one sits on a train. Shaders and pictures are made a piece at a time in the game's list, and nothing is shown before all of it is ready: the first look at each house used to stop the game for more than a second */
let away = 1e9, stage = 0; export const jobs = (later, renderer, make, soon) => { if (stage || !(soon || away < 3200)) return; stage = 1; models().then(top => { const seen = new Set(), mine = [], J = []; for (const t of top) t.traverse(o => { for (const m of [].concat(o.material || [])) { const k = m.uuid + !!o.isInstancedMesh; if (seen.has(k)) continue; seen.add(k); mine.push(m); J.push(() => make(o)); for (const t of Object.values(m)) if (t && t.isTexture && t.image && !seen.has(t)) { seen.add(t); J.push(() => renderer.initTexture(t)); } } });
  const wait = () => { if (mine.every(m => [...renderer.properties.get(m).programs?.values() || []].every(p => p.isReady()))) stage = 2; else later.splice(1, 0, wait); }; later.unshift(...J, wait); }); };
async function models() {
  const [a, b, c, d] = await Promise.all([UTE, INNE, GN, GF].map(load));
  dress(a, true); dress(b, false); a.visible = b.visible = false; g.add(a, b); ute = a; inne = b; b.traverse(o => { if (o.isMesh && /^(Sky|Panel34)$/.test(o.material.name)) panes.add(o.material); });
  if (ready()) { giant = makeFinn(); giant.g.position.set(...FINN); g.add(giant.g); rest(); nun = makeNun(); nun.g.rotation.order = 'YXZ'; g.add(nun.g); giant.g.visible = nun.g.visible = false; }
  steps = stairs(a, b); steps.visible = false; g.add(steps);
  hotel = new THREE.LOD(); hotel.visible = false; dress(c, true); dress(d, true); hotel.addLevel(c, 0).addLevel(d, 140); hotel.position.set(H.x, .02, H.z); hotel.rotation.y = H.t; hotel.scale.setScalar(HS); scene.add(hotel);
  { const wood = new THREE.MeshStandardMaterial({ color: '#4a2a1a', roughness: .7 }), cloth = new THREE.MeshStandardMaterial({ color: '#f1ece2', roughness: .9 }), top = new THREE.CylinderGeometry(.42, .42, .04, 16), leg = new THREE.CylinderGeometry(.05, .05, .72, 6), seat = new THREE.BoxGeometry(.42, .05, .42), back = new THREE.BoxGeometry(.42, .5, .04), T = new THREE.Group();
    for (const [u, v] of TABLES) { const t = new THREE.Mesh(top, cloth), l = new THREE.Mesh(leg, wood); t.position.set(u, FLOOR + .74, v); l.position.set(u, FLOOR + .37, v); T.add(t, l);
      for (const k of [-1, 1]) { const c = new THREE.Mesh(seat, wood), b = new THREE.Mesh(back, wood); c.position.set(u + k * .62, FLOOR + .45, v); b.position.set(u + k * .84, FLOOR + .7, v); b.rotation.y = Math.PI / 2; T.add(c, b); } }
    T.traverse(m => { if (m.isMesh) m.castShadow = m.receiveShadow = true; }); c.add(T); }   // tables and chairs in the near model only
  return [g, hotel]; }
let last = 0, dim = 0; export const gloom = () => dim;
export function tick(x, z, y) { const d = away = hypot(x - P.cx, z - P.cz); if (stage < 2) return; const now = performance.now() / 1e3, dt = min(.1, now - last); last = now; const low = d < 45 && y < -1.5 && abs(loc(P, S, x, z)[0]) < .5 - WELL[1];   /* dark down in the crypt and its passage, not on the stairs */ dim += ((low ? 1 : 0) - dim) * min(1, dt * 3); if (dim < .01) dim = 0; lamp.intensity = d < 45 && y < -1.5 ? 8 * (.82 + .1 * sin(now * 9.1) * sin(now * 4.3) + .08 * sin(now * 23)) : 0;   // candle flicker
  /* there is one Finn and one nun: they go after whoever is nearest, the same one on every computer */ if (giant) { const me = inCrypt(x, z, y), who = (a, b) => [me, ...(woken.others?.() || []).map(q => inCrypt(...q))].filter(Boolean).sort((p, q) => hypot(p[0] - a, p[1] - b) - hypot(q[0] - a, q[1] - b))[0], on = (f, a, b) => { const to = who(a, b); f(dt, ...(to || loc(P, S, x, z)), !!to, to === me); };
    if (finn.t >= 0) on(wake, giant.g.position.x, giant.g.position.z); if (y > -1.5 && her.t < 0) her.done = 0; her.here = me ? her.here + dt : 0;
    if (me && !her.done && her.t < 0 && finn.t < 0) { const k = woken.curse?.(her.here), q = k >= 0 && spot(...me, her.here > 5); if (q) { haunt(k, ...q, 1); woken.haunt?.(k, ...q); } }
    if (her.t >= 0) on(stalk, her.u, her.v);
    /* the only light down here goes out for a moment, and comes back in her face */ if (her.t >= 0 && her.dark < 0) { /* when she attacks it hangs as high as her face, and close by a little to the side: not inside him she goes for */ const up = her.set === 2, l = her.near < 2 ? max(.55, her.near * .6) : 1.2, s = up && her.near < 2 ? .5 : 0; lamp.position.set(her.u + sin(her.a) * l + cos(her.a) * s, up ? -3.4 : -3.75, her.v + cos(her.a) * l - sin(her.a) * s); lamp.color.set('#ff8a52'); lamp.intensity *= (up ? .5 : .34) * (hypot(l, s) / 1.2) ** 1.8; } else { lamp.position.set(0, -3.4, -27.5); lamp.color.set('#ffb070'); if (her.t >= 0) lamp.intensity = 0; } }
  ute.visible = steps.visible = d < 2600; inne.visible = d < 75; for (const m of panes) m.emissiveIntensity = 1 - .95 * min(1, wx.night * 2.5); /* they are never outside the picture as far as three knows, so they were drawn in the whole game */ if (giant) { giant.g.visible = d < 75; nun.g.visible = d < 75 && her.t >= 0; } hotel.visible = hypot(x - H.x, z - H.z) < 2600; }
