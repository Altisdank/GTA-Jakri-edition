// The four tracks: trains through Jakriborg, the line on to Lund with its platform, and being a passenger. Purple trains towards Lund can be boarded in Jakriborg, those towards Jakriborg in Lund.
// A carriage is a room that moves: `cell` and `step` answer for it the way inside.js does for the house, and `rail` takes the player along when the train rolls.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import CITY from './city.json';
import { RAIL, LANES } from './land.js';
import { cum, onPath, rise } from './world.js';
import { wagons, DOOR } from './tag.js';
import * as Rum from './vagnrum.js';
import * as KR from './folkkropp.js';
import { light } from './latt.js';
import { wx } from './sky.js';
const { abs, sin, cos, min, max, hypot, sign, sqrt, floor, PI } = Math, wrap = a => Math.atan2(sin(a), cos(a));
/* everything one may want to tune: metres, seconds, m/s */
const TL = 18.65, RIDE = { top: 60, acc: 2, brake: 1.7 }, PASS = { top: 24, acc: 1, brake: 1.05 }, STAND = 13, SEATED = 3, SLIDE = 1.1;
const FLOOR = 1.69, STEP = 1, HULL = 1.5, GAP = .44, OUT = 2.5, { HIGH, SIDE, ENDS, REACH, NECK, SEATS, Y0 } = Rum;
/* Lund: middle of the platform, its two ends, edge from the track, height of the rails' bed and of the platform */
const LUND = [3203, -3470], PZ = [-3527, -3420], EDGE = 2.42, BED = -.14, PH = BED + STEP, RAMP = 9, BASE = -4.4;

/* ---- the way: from the far side of Lund, through its station, into the trench and out to the south ---- */
const chain = (p, ids) => { for (const i of ids) { let q = RAIL[i]; const e = p[p.length - 1], d = a => hypot(a[0] - e[0], a[1] - e[1]); if (d(q[0]) > d(q[q.length - 1])) q = [...q].reverse(); for (const a of q) if (hypot(a[0] - p[p.length - 1][0], a[1] - p[p.length - 1][1]) > .5) p.push([...a]); } return p; };
const LINES = { '7.5': chain([[3160.8, -3884.8]], [24, 32, 37, 34, 23, 92, 94, 102, 101, 104, 103]), '-7.5': chain([[3163.8, -3912.3]], [30, 36, 35, 29, 96, 95, 107, 97, 98, 99]) };
const way = o => { const far = LINES[o] || [], p = [...far, ...LANES(o)]; return { p, J: far.length ? cum(p)[far.length] : 0 }; };
const along = (p, [x, z]) => { let b = 1e9, at = 0; const c = cum(p); for (let i = 1; i < p.length; i++) { const [ax, az] = p[i - 1], X = p[i][0] - ax, Z = p[i][1] - az, t = max(0, min(1, ((x - ax) * X + (z - az) * Z) / (X * X + Z * Z))), d = hypot(x - ax - X * t, z - az - Z * t); if (d < b) { b = d; at = c[i - 1] + t * (c[i] - c[i - 1]); } } return at; };
const atZ = (p, z) => { for (let i = 1; i < p.length; i++) if (p[i - 1][1] <= z && p[i][1] > z) return p[i - 1][0] + (p[i][0] - p[i - 1][0]) * (z - p[i - 1][1]) / (p[i][1] - p[i - 1][1]); return 0; };
const edgeW = z => atZ(LINES['7.5'], z) + EDGE, edgeE = z => atZ(LINES['-7.5'], z) - EDGE, slope = z => max(0, min(1, (z - PZ[0]) / RAMP, (PZ[1] - z) / RAMP));
/* height of the platform in Lund, 0 beside it */
export const plat = (x, z) => z > PZ[0] && z < PZ[1] && x > 3150 && x < 3260 && x > edgeW(z) && x < edgeE(z) ? PH * slope(z) : 0;

const col = new THREE.Color(), part = (w, h, d, x, y, z, c, lit) => { const g = new THREE.BoxGeometry(w, h, d).translate(x, y, z), n = g.attributes.normal, p = g.attributes.position, k = new Float32Array(p.count * 3); g.deleteAttribute('uv'); for (let i = 0; i < p.count; i++) { col.set(c); if (!lit) col.multiplyScalar((n.getY(i) > .5 ? .92 : n.getY(i) < -.5 ? .5 : abs(n.getX(i)) > .5 ? .8 : .68) * (.72 + .28 * min(1, max(0, (p.getY(i) - Y0) / 1.4)))); else col.multiplyScalar(lit); col.toArray(k, i * 3); } g.setAttribute('color', new THREE.BufferAttribute(k, 3)); return g; };

/* ---- the platform in Lund ---- */
function station(scene, W) { const o = [], slab = (z0, z1, l, r, y0, y1, c) => { const f = [], g = new THREE.BufferGeometry(), P = [[l(z0), z0, y0], [r(z0), z0, y0], [r(z1), z1, y1], [l(z1), z1, y1]].map(([x, z, y]) => [x, y, z]), D = P.map(([x, y, z]) => [x, -.1, z]), q = (a, b, c_, d) => f.push(...a, ...b, ...c_, ...a, ...c_, ...d); q(P[0], P[3], P[2], P[1]); q(P[0], D[0], D[3], P[3]); q(P[1], P[2], D[2], D[1]); g.setAttribute('position', new THREE.Float32BufferAttribute(f, 3)); g.computeVertexNormals(); const k = new Float32Array(f.length); col.set(c); for (let i = 0; i < k.length; i += 3) col.toArray(k, i); g.setAttribute('color', new THREE.BufferAttribute(k, 3)); o.push(g); };
  const cuts = [PZ[0], PZ[0] + RAMP, PZ[1] - RAMP, PZ[1]], lift = (n, e) => q => n(q) + e; for (let i = 0; i < 3; i++) { const [a, b] = [cuts[i], cuts[i + 1]], h = z => PH * slope(z); slab(a, b, edgeW, edgeE, h(a), h(b), '#a9a69e'); slab(a, b, edgeW, lift(edgeW, .5), h(a) + .012, h(b) + .012, '#dedbd2'); slab(a, b, lift(edgeE, -.5), edgeE, h(a) + .012, h(b) + .012, '#dedbd2'); if (i === 1) { slab(a, b, lift(edgeW, .8), lift(edgeW, .95), h(a) + .015, h(b) + .015, '#e8c02f'); slab(a, b, lift(edgeE, -.95), lift(edgeE, -.8), h(a) + .015, h(b) + .015, '#e8c02f'); } }
  /* planks over the tracks at both ends: north to the west side, south out to the street (the station house stands in the way of the rest) */ for (const [z, l, r] of [[PZ[0] - 2.2, 3176, 3212], [PZ[1] + 2.2, 3192, 3258]]) slab(z - 2, z + 2, () => l, () => r, .09, .09, '#8d8a83');
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .9 }), x = z => (edgeW(z) + edgeE(z)) / 2, b = (w, h, d, X, y, z, c, turn = 0) => { const g = part(w, h, d, 0, 0, 0, c, 1).rotateY(turn).translate(X, y, z).toNonIndexed(); o.push(g); }, posts = [], a = .11;
  for (let z = -3504; z <= -3444; z += 12) { b(.26, 3.5, .26, x(z), PH + 1.75, z, '#3d4a45', a); b(6.2, .14, .2, x(z), PH + 3.45, z, '#3d4a45', a); posts.push([x(z), z, .16]); } { const z = -3474; b(7.4, .16, 66, x(z), PH + 3.62, z, '#55625c', a); b(.12, .2, 66, x(z) + 3.7, PH + 3.6, z + .4, '#e9e4d6', a); b(.12, .2, 66, x(z) - 3.7, PH + 3.6, z - .4, '#e9e4d6', a); }
  for (const z of [-3498, -3486, -3462, -3450]) for (const e of [-1, 1]) { b(.5, .07, 2.2, x(z) + e * .62, PH + .46, z, '#9a7146', a); b(.07, .5, 2.2, x(z) + e * .34, PH + .78, z, '#9a7146', a); b(.36, .44, .1, x(z) + e * .62, PH + .22, z, '#3a3f42', a); }
  const g = new THREE.Mesh(mergeGeometries(o.map(q => { q = q.index ? q.toNonIndexed() : q; q.deleteAttribute('uv'); return q; })), m); m.side = THREE.DoubleSide; g.castShadow = g.receiveShadow = true; g.matrixAutoUpdate = false; scene.add(g);
  const put = (w, h, bg, fg, t, X, y, z, turn, s) => { const q = W.sign(w / s, h / s, W.text(bg, fg, t, '700', .6), X, y, z, turn, scene), back = q.clone(); q.scale.setScalar(s); back.scale.setScalar(s); back.rotation.y += PI; scene.add(back); }; put(4.4, .9, '#1d2f6b', '#fff', 'Lund C', x(-3468), PH + 2.7, -3468, a, 5); put(4.4, .9, '#1d2f6b', '#fff', 'Lund C', x(-3492), PH + 2.7, -3492, a, 5); for (const z of [-3456, -3480]) put(3.4, .5, '#14171b', '#ffd65a', 'Mot Jakriborg', x(z) + 2.4, PH + 2.95, z, a, 4);
  /* wheels stay down on the ground */ const E = []; for (let z = PZ[0]; z < PZ[1]; z += 4) for (const f of [edgeW, edgeE]) E.push([[f(z), z], [f(min(PZ[1], z + 4)), min(PZ[1], z + 4)]]); for (const z of PZ) E.push([[edgeW(z + (z === PZ[1] ? -.01 : .01)), z], [edgeE(z + (z === PZ[1] ? -.01 : .01)), z]]);
  return { posts, edges: E }; }

/* ---- the trains, left-hand running: purple ones stop on the outer tracks, grey ones run through on the inner ---- */
/* t: the train the player is in; sit: the seat (see near) */
export const ride = { t: null, sit: null }; let beside = [], G = null, hero = [];
export const link = (g, B) => { G = g; for (const o of [B.walker, B.rider]) o.traverse(m => m.isSkinnedMesh && hero.push(m.material)); };
/* where a point is in a carriage, along and across, as the carriage itself sees it */
const local = (q, x, z) => { const dx = x - q.x, dz = z - q.z, s = sin(q.a) * q.e, k = cos(q.a) * q.e; return [dx * k - dz * s, dx * s + dz * k]; }, world = (q, l, f) => { const s = sin(q.a) * q.e, k = cos(q.a) * q.e; return [q.x + l * k + f * s, q.z - l * s + f * k]; };
const gate = (q, f) => { const D = DOOR[q.k]; return abs(f - D[0]) < abs(f - D[1]) ? D[0] : D[1]; }, way_ = (t, q, l, f) => t.door > .75 && sign(l) === q.s && abs(f - gate(q, f)) < GAP;
/* the bottom of a carriage at a point f metres along it: it leans with the slope out of the trench */
const deck = (q, f) => q.y + f * q.g, within = (k, l, f, pad) => { const [lo, hi] = ENDS[k], [a, b] = REACH[k]; return abs(l) < (f < lo || f > hi && !k ? NECK : 1.13) + pad && f > a && f < b; };
const find = (x, z, y, pad = 0) => { for (const t of beside) for (const q of t.cars) { const [l, f] = local(q, x, z), h = y - deck(q, f); if (h < STEP - .4 || h > FLOOR + 2.3) continue; if (within(q.k, l, f, pad) || abs(l) < OUT && way_(t, q, l, f)) return { t, q, l, f }; } return null; };
export const cell = (x, z, y) => { if (!beside.length) return null; const h = find(x, z, y); if (!h) return null; const o = max(0, min(1, (OUT - abs(h.l)) / (OUT - 1.35))), y0 = deck(h.q, h.f); return { f: y0 + STEP + (FLOOR - STEP) * o, top: y0 + FLOOR + HIGH - .02, in: true }; };
const ease = t => t * t * (3 - 2 * t);
export const step = (ox, oz, x, z, y) => { const h = find(ox, oz, y, .2); if (!h) return null; const { t, q } = h, S = ride.sit; let [l, f] = local(q, x, z); const l0 = l, f0 = f, g = gate(q, f);
  if (S) { const k = ease(S.u); return [...world(S.q, S.from[0] + (S.s.l - S.from[0]) * k, S.from[1] + (S.s.f - S.from[1]) * k), 1]; }
  if (way_(t, q, h.l, h.f) && abs(h.l) > SIDE) { if (abs(l) >= OUT) return [x, z, 0]; f = max(g - GAP + .02, min(g + GAP - .02, f)); }
  else if (!(way_(t, q, l, f) && abs(l) > SIDE - .1)) [l, f] = Rum.walk(q.k, q.i, l, f, h.l, h.f, 1);
  return [...world(q, l, f), l !== l0 || f !== f0 ? 1 : 0]; };
/* where a place aboard (GUEST.seat, a passenger) is right now, and which way it faces. i: number of the carriage */
export const spot = (t, i, s) => { const q = t.cars[i], [x, z] = world(q, s.l, s.f); return { x, z, y: deck(q, s.f) + FLOOR, a: q.a + (q.e < 0 ? PI : 0) + s.a }; }, GUEST = Rum.GUEST;
/* the man who has a job for the player (hjarup.js): always in his seat on the trains to Lund as long as he is on */ export const host = { on: false, fig: 0, q: null, x: 0, y: 0, z: 0, a: 0, h: 1 }, place = F => { const h = F.on && find(F.x, F.z, F.y); return h && abs(h.l) <= SIDE + .02 ? { t: h.t, i: h.q.i } : null; }, seat = (i, s) => { const h = find(G.F.x, G.F.z, G.F.y); if (h) ride.sit = { q: h.q, i, s, u: 0, up: 0, from: [h.l, h.f] }; };
/* sitting down and getting up with the action button. u: 0 standing, 1 seated */
const taken = (i, s) => i === GUEST.car && s === GUEST.seat || Rum.GUESTS[i].includes(s);
export const near = F => { if (ride.sit) return ride.sit.up ? null : { t: 'Res dig', go: () => { ride.sit.up = 1; } }; const h = F.on && find(F.x, F.z, F.y); if (!h || abs(h.l) > SIDE + .02) return null; const { t, q } = h, look = G.yaw - q.a - (q.e < 0 ? PI : 0); let b = 9, s = null; for (const e of SEATS[q.k]) { const l = e.l - h.l, f = e.f - h.f, d = hypot(l, f), v = d - .4 * (l * sin(look) + f * cos(look)) / (d + .1); if (d < .85 && v < b && !taken(q.i, e)) { b = v; s = e; } }
  /* by the window if nobody sits there */ const w = s && SEATS[q.k].find(e => e.in && e.a === s.a && abs(e.f - s.f) < .01 && e.l * s.l > 0); if (w && !taken(q.i, w)) s = w;
  return s && { t: 'Sätt dig', go: () => { ride.sit = { q, i: q.i, s, u: 0, up: 0, from: [h.l, h.f] }; G.armed = false; } }; };
const seated = (dt, F, on) => { const S = ride.sit; if (!F) return; if (!on) ride.sit = null; if (!S || !on) { F.sit = 0; return; } const a = spot(ride.t, S.i, S.s).a; if (S.up) { if ((S.u -= dt / .45) <= 0) { S.u = 0; ride.sit = null; } } else { const k = 1 - Math.exp(-dt * 8); F.a += wrap(a - F.a) * k; if (S.u < 1) G.yaw += wrap(a - G.yaw) * k; S.u = min(1, S.u + dt / .6); } F.sit = ease(S.u); };
/* a train that stands still is a wall, except at its open doors */
export const wall = F => { for (const t of beside) for (const q of t.cars) { if (t.v > 1 || F.y > q.y + 3.9) continue; const [l, f] = local(q, F.x, F.z), w = HULL + .27; if (abs(l) >= w || abs(f) > TL / 2 || way_(t, q, l, f)) continue; [F.x, F.z] = world(q, (sign(l) || 1) * w, f); } };
/* does a rolling train hit something at this spot? w: how much wider than a person. Gives the way it is thrown */
export const struck = (x, z, y, w) => { for (const t of trains) if (t.on && t.v > 1 && t !== ride.t) for (const q of t.cars) { if (y > q.y + .7) continue; const [l, f] = local(q, x, z); if (abs(l) < 1.7 + w * .7 && abs(f) < 9.4 + w * 1.4) return [sin(q.a) * t.dir, cos(q.a) * t.dir]; } return null; };
export let trains = [], stop = null;
/* the man of the second mission rides both ways until the deal, and stays in his seat to the end of the ride it was made on */
const aboard = t => host.on || host.stay === t; let hit = () => null; export const punch = F => hit(F);
/* the passengers of the train one is in, or stands beside: the town's own people */
function crew(scene) { const figs = [...new Set([...Rum.FIGS, host.fig])].filter(KR.ON); if (!figs.length) return () => {}; let C = null, now = 0; const men = Rum.GUESTS.flatMap((g, i) => g.map((s, j) => ({ i, s, fig: Rum.FIGS[(i * 3 + j) % Rum.FIGS.length], q: Object.assign(KR.state(), { i: i * 5 + j, sit: s.up ? 0 : .56 }) }))); /* the fist of the player aboard: the nearest passenger in front of him. Returns where that one is, for the sound and the bubble. No children ride (Rum.FIGS) */
  hit = F => { const t = ride.t; let b = 1.35, m = null; if (t) for (const e of men) { if (e.host && !aboard(t)) continue; const p = spot(t, e.i, e.s), d = hypot(p.x - F.x, p.z - F.z); if (d < b && abs(p.y - F.y) < 1.5 && abs(wrap(Math.atan2(p.x - F.x, p.z - F.z) - F.a)) < 1.1) { b = d; m = e; e.f = Object.assign(e.f || { q: e.q, h: 1.1, temper: e.q.i % 7 / 7 }, p); } } if (m) { m.hurt = 1; m.hx = sin(F.a); m.hz = cos(F.a); } return m && m.f; };
  if (host.q) men.push({ i: GUEST.car, s: GUEST.seat, fig: host.fig, q: host.q, host: 1 });
  return (dt, t, F, lit) => { if (!t && !C) return; if (!C) { C = KR.crowd(scene, men.length, figs); for (const { near, lite } of C.sets.values()) { lite.castShadow = false; near.material.emissiveMap = near.material.map; } } now += dt; C.begin(); if (t) { for (const { near } of C.sets.values()) near.material.emissive.copy(lit); for (const e of men) { const { i, s, fig, q, host: him } = e; if (him && !aboard(t)) continue; const p = spot(t, i, s), d = hypot(p.x - F.x, p.z - F.z); if (d > (light ? 14 : 40)) continue;
      /* struck: thrown back, hands up, then back in place */ const w = e.hurt > 0 ? min(1, (1 - e.hurt) * 12) * e.hurt : 0, far = w * (s.up ? .45 : .12); if (e.hurt > 0) { e.hurt -= dt / 2.5; p.x += e.hx * far; p.z += e.hz * far; Object.assign(e.f, p); q.act = 2; } else if (!him) q.act = 0;
      Object.assign(q, p); q.floor = p.y; q.now = now; if (him) { Object.assign(host, p); host.seen = 2; q.sit = .56; } q.look = him ? 0 : .5 * sin(now * .13 + q.i * 2); q.nod = .06 + .1 * sin(now * .21 + q.i) - w * .45; KR.settle(q, dt); C.add(fig, q, d, dt); } } C.end(); }; }
export function make(scene, W, r) { const wagon = wagons(), [inM, glass] = Rum.paint(), rooms = [0, 1].map(Rum.room), leaves = [0, 1].map(k => [-1, 1].map(s => [-1, 1].map(h => Rum.leaf(k, s, h)))), shut = leaves.map(q => mergeGeometries(q.flat())), plates = [0, 1].map(k => [-1, 1].map(s => Rum.stairs(k, s))), people = crew(scene), glow = new THREE.Color();
  stop = station(scene, W); const STOP = W.kn + 125;
  trains = [[-7.5, 1, 'paga', 4, 3], [7.5, -1, 'paga', 4, 24], [-2.8, 1, 'ore', 6, 14], [2.8, -1, 'ore', 6, 0]].map(([o, dir, k, n, wait]) => { const { p, J } = way(o), m = [], cars = [], cab = [], L = LINES[o] && along(p, LUND); for (let i = 0; i < n; i++) { const b = wagon(k, i ? i === n - 1 ? -1 : 0 : 1, i === 1, i === (dir > 0 ? n - 1 : 0)), e = i && i === n - 1 ? -1 : 1, kind = i && i < n - 1 ? 0 : 1; b.visible = false; scene.add(b); m.push(b); b.rotation.order = 'YXZ'; cars.push({ x: 0, z: 0, a: 0, y: BASE, g: 0, e, i, k: kind, s: 0 });
      if (k !== 'paga') continue; const g = new THREE.Group(), add = (q, mt = inM) => { const u = new THREE.Mesh(q, mt); g.add(u); return u; }; g.rotation.y = e < 0 ? PI : 0; g.visible = false; add(rooms[kind][0]); add(rooms[kind][1], glass).renderOrder = 2; b.add(g); cab.push({ g, shut: add(shut[kind]), leaf: leaves[kind].map(q => q.map(w => add(w))), plate: plates[kind].map(q => add(q)), open: b.userData.open }); }
    return { o, dir, k, n, m, cars, cab, p, J, stop: [J + STOP, L], lo: J + W.kn - 430, hi: J + W.kn + 760, t: wait, on: 0, at: 0, d: 0, v: 0, held: 0, door: 0, told: 0 }; });
  const off = (t, w) => { t.on = 0; t.t = w; t.door = 0; for (const b of t.m) b.visible = false; };
  return dt => { Rum.day.value = 1 - wx.night; const F = G && G.F, foot = G && G.mode === 'foot' && !G.dead, pl = G ? G.pl : { x: 0, z: 0 }, here = hypot(pl.x - LUND[0], pl.z - LUND[1]) < 900 ? 1 : 0, in_ = foot && find(F.x, F.z, F.y), was = in_ && { ...in_.q }, whole = in_ && abs(in_.l) <= SIDE + .02; ride.t = in_ ? in_.t : null; /* no weapons among the passengers */ if (in_) G.armed = false; beside = [];
    for (const t of trains) { const paga = t.k === 'paga', mine = ride.t === t, V = mine ? RIDE : PASS;
      if (t.on && !mine && t.at !== here) off(t, 2 + r() * 4);
      if (!t.on) { if ((t.t -= dt) > 0 || here && !paga) continue; t.on = 1; t.at = here; t.told = 0; t.d = here ? t.dir > 0 ? 45 : t.stop[1] + 600 : t.dir > 0 ? t.lo : t.hi; t.v = paga ? 24 : 38; t.held = paga ? 0 : 1; for (const b of t.m) b.visible = true; }
      const on = t.stop[1 - t.at], ahead = paga && (on - t.d) * t.dir > 0;   // the next station lies ahead: this one takes passengers
      if (!t.held) { const s = (t.stop[t.at] - t.d) * t.dir; t.v = min(t.v + dt * V.acc, max(V.top, t.v - dt * V.brake), sqrt(max(0, 2 * V.brake * s)) + .15); if (s < .15) { t.v = 0; t.held = .01; if (mine) { G.note(t.at ? 'Lund C. Kliv av här.' : 'Jakriborg. Kliv av här.', 4); t.far = 1; } } }
      else if (t.held < 1) { t.v = 0; const wait = in_ && mine && (!whole || !ahead); if (!wait) t.held = min(1, t.held + dt / (mine ? SEATED : STAND)); if (t.held === 1) t.held = .999; const open = (ahead || t.far) && t.held < .9; t.door = max(0, min(1, t.door + (open ? dt : -dt) / SLIDE)); if (t.held > .99 && !t.door) { t.far = 0; if (mine && ahead) { t.at = 1 - t.at; t.held = 0; G.note(t.at ? 'Nästa station: Lund C' : 'Nästa station: Jakriborg', 4); } else t.held = 1; } }
      else t.v = min(paga ? PASS.top : 38, t.v + dt * 1.1);
      if (t.door > 0 !== !!t.was) { t.was = t.door > 0; if (G && hypot(pl.x - t.cars[0].x, pl.z - t.cars[0].z) < 90) G.S.door(); }
      t.d += t.v * t.dir * dt; if (!mine && (t.at ? t.dir > 0 ? t.d > t.stop[1] + 600 : t.d < 45 : t.dir > 0 ? t.d > t.hi : t.d < t.lo)) { off(t, 4 + r() * 14); continue; }
      const y = BASE + rise(t.d - t.J); t.cars.forEach((c, i) => { const s = t.d + ((t.n - 1) / 2 - i) * TL, [x0, z0] = onPath(t.p, s - 6.4), [x1, z1] = onPath(t.p, s + 6.4), b = t.m[i]; c.x = (x0 + x1) / 2; c.z = (z0 + z1) / 2; c.a = Math.atan2(x1 - x0, z1 - z0); c.y = BASE + rise(s - t.J); const gr = (rise(s + 6.4 - t.J) - rise(s - 6.4 - t.J)) / 12.8; c.g = gr * c.e; c.s = (t.at ? 1 : -1) * sign(t.o) * c.e; b.position.set(c.x, c.y + 2.75, c.z); b.rotation.set(-Math.atan(gr), c.a, 0);
        const q = t.cab[i]; if (!q) return; q.g.visible = mine || t.door > 0 && hypot(c.x - pl.x, c.z - pl.z) < 32; q.shut.visible = !t.door; q.open.set(c.s < 0 ? t.door : 0, c.s > 0 ? t.door : 0); if (q.g.visible) for (const j of [0, 1]) { const o = c.s === j * 2 - 1 ? t.door : 0; q.leaf[j].forEach((u, h) => { u.visible = t.door > 0; u.position.z = (h * 2 - 1) * o * DOOR[c.k][2]; }); q.plate[j].visible = o > 0; q.plate[j].position.x = (1 - j * 2) * (1 - o) * 1.1; } });
      if (mine || t.v < 1.5 && paga) beside.push(t);
      /* a word on the platform the first time a train stands there */ if (foot && !in_ && paga && !t.told && t.held > 0 && t.held < .9 && !t.v && t.cars.some(c => hypot(c.x - F.x, c.z - F.z) < 9)) { t.told = 1; if (ahead) G.note(t.at ? 'Tåget till Jakriborg. Gå in genom dörren.' : 'Tåget till Lund. Gå in genom dörren.', 4); else if (!t.at) G.note('Tågen till Lund går från andra perrongen.', 3.5); } }
    /* the passenger comes along: same place in the carriage, same way to look relative to it */
    if (in_) { const c = in_.q, da = wrap(c.a - was.a); if (c.x !== was.x || c.z !== was.z) for (const o of [F, G.pf]) { const [l, f] = local(was, o.x, o.z); [o.x, o.z] = world(c, l, f); o.y += deck(c, f) - deck(was, f); } F.a += da; G.yaw += da; }
    seated(dt, F, in_); const seen = ride.t || beside.find(t => t.door > 0 && t.cars.some(c => hypot(c.x - pl.x, c.z - pl.z) < 14)); people(dt, seen, pl, glow.set('#fff1da').multiplyScalar(.1 + .45 * wx.night)); for (const m of hero) { m.emissiveMap ??= m.map; if (ride.t) m.emissive.copy(glow); else m.emissive.set(0); } }; }
