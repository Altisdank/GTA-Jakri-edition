// The night. 21.00 a bell warns and the town's people hurry home, 00.00 those still outdoors turn into zombies, 06.00 everyone is back to normal.
// Nobody is made or removed: a zombie is the same person in life.folk with `zom` set, somebody who is indoors has `off` and `hem`. So nobody can come back twice.
// All that matters is in `st`, one plain object: give a copy of it to N.set() on another computer and the same night goes on there (see "Natten" in UTVECKLING.md).
import { X0, Z0, NW, NH } from './nav.js';
import { shop } from './butik.js';
import * as Inn from './inside.js';
import { PLAN, out as spot } from './hansa.js';
import { homes } from './front.js';
import { onPath } from './world.js';
import { light } from './latt.js';
import { M as talk } from './uppdrag.js';
import { ride } from './resa.js';
const { sin, cos, abs, min, max, hypot, atan2, floor, PI, random: R } = Math, wrap = a => atan2(sin(a), cos(a)), NO = 65535, LIFE = 7, MOST = light ? 26 : 40;
/* the same answer everywhere for the same night, person and question */
const dice = (a, b, c = 0) => { let h = Math.imul(a + 1, 1597334677) ^ Math.imul(b + 7, 3812015801) ^ Math.imul(c + 3, 2246822519); h = Math.imul(h ^ h >>> 15, 2246822519); h = Math.imul(h ^ h >>> 13, 3266489917); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const phaseAt = h => h >= 21 ? 'dusk' : h < 6 ? 'night' : 'day';
export function makeNight({ G, life, nav, note, tone, hiss, ear, puff, blocked, noGun }) {
  const folk = life.folk, pl = G.pl, st = { world: 1, n: 0, seed: 0, phase: 'day', h: 12, warned: 0, turned: [], extra: [] }, N = { st, mob: [] }, town = folk.filter(f => !f.cop); for (const f of town) /* never a zombie: the children, and the man with the mission */ f.kept = !!(f.royal || f.skum);
  const inn = (x, z) => { const q = Inn.cell(x, z, 0); return !!(q && q.in); }, taboo = (x, z) => noGun(x, z) || inn(x, z);

  /* ---- finding the way: how far every square metre is from the nearest of some places ---- */
  const DIR = [1, -1, NW, -NW, NW + 1, NW - 1, 1 - NW, -1 - NW], id = (x, z) => { const i = Math.round(x) - X0, j = Math.round(z) - Z0; return i < 3 || j < 3 || i >= NW - 3 || j >= NH - 3 ? -1 : j * NW + i; }, at = c => [c % NW + X0, (c / NW | 0) + Z0]; let free = null;
  const grid = () => { free = new Uint8Array(NW * NH); for (let c = 0; c < free.length; c++) { const [x, z] = at(c); if (nav.ok(0, x, z)) free[c] = taboo(x, z) ? 1 : 3; } };
  const field = bit => { let d = null, nx, Q, h = 0, t = 0, busy = false; const near = (x, z) => { const c = id(x, z); if (c < 0) return -1; if (d[c] < NO) return c; let b = -1; for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) if (d[c + i + j * NW] < (b < 0 ? NO : d[b])) b = c + i + j * NW; return b; };
    return { get ok() { return !!d; }, get busy() { return busy; }, stop() { d = null; busy = false; }, start(goals) { nx = new Uint16Array(NW * NH).fill(NO); Q ||= new Int32Array(NW * NH); h = t = 0; for (const [x, z] of goals) { const s = nav.snap(0, x, z, 4), c = s ? id(...s) : -1; if (c >= 0 && free[c] & bit && nx[c]) { nx[c] = 0; Q[t++] = c; } } busy = t > 0; },
      work(n) { if (!busy) return; for (const end = h + n; h < t && h < end;) { const c = Q[h++], v = nx[c] + 1; for (let e = 0; e < 8; e++) { const o = DIR[e], q = c + o; if (nx[q] === NO && free[q] & bit && (e < 4 || free[c + (o > 0 ? NW : -NW)] & bit) && id(...at(q)) >= 0) { nx[q] = v; Q[t++] = q; } } } if (h >= t) { d = nx; busy = false; } },
      dist(x, z) { const c = d ? near(x, z) : -1; return c < 0 ? NO : d[c]; },
      /* the furthest point of the next few metres that can be reached in a straight line */
      way(x, z, n = 6) { let c = d ? near(x, z) : -1; if (c < 0) return null; let b = at(c); for (let i = 0; i < n && d[c]; i++) { let q = c; for (const o of DIR) if (d[c + o] < d[q]) q = c + o; if (q === c) break; c = q; const p = at(c); if (i < 2 || nav.line(0, [x, z], p)) b = p; else break; } return b; } }; };
  const toHome = field(1), toMeet = field(2), toPrey = field(2);

  /* ---- who the zombies are after. The multiplayer adds its players to the list; only `me` is hurt here ---- */
  let noise = 0, ammo = G.ammo; const mine = { me: 1, x: 0, z: 0, y: 0, noise: 0, safe: false }; N.noise = r => { noise = max(noise, r); };
  N.players = () => [mine]; N.safe = () => shop.on || talk.on || !!ride.t || G.mode === 'foot' && !!(Inn.cell(G.F.x, G.F.z, G.F.y) || {}).in || noGun(pl.x, pl.z);
  const self = dt => { const v = abs(pl.v), down = G.dead || G.busted; if (G.ammo < ammo) N.noise(75); ammo = G.ammo; noise = max(0, noise - dt * 30); Object.assign(mine, { x: pl.x, z: pl.z, y: G.mode === 'foot' ? G.F.y : G.car ? G.car.fy || 0 : 0, safe: !!down || N.safe(), noise: max(noise, G.mode === 'car' ? 14 + v * 1.6 : G.mode === 'bike' ? v * 1.5 : v > 4 ? 15 : v > .5 ? 6 : 0) }); };
  { const bell = life.bell; life.bell = () => { bell.call(life); N.noise(45); }; const fire = G.tank.fire; G.tank.fire = (...a) => { N.noise(110); return fire(...a); }; const add = G.W.add; /* no police out at night */ G.W.add = n => { if (st.phase !== 'night') add(n); }; }

  /* ---- walking: like the police, but not through cars, and zombies never onto the preschool's ground or indoors ---- */
  const step = (f, dt, sp, h, turn = 8) => { f.a += wrap(h - f.a) * min(1, dt * turn); const d = sp * dt, in_ = life.hit(f.x, f.z), r0 = nav.room(f.x, f.z), t0 = f.zom && taboo(f.x, f.z); for (const o of [0, .5, -.5, 1.1, -1.1, 1.7, -1.7, 2.4, -2.4]) { const q = f.a + o * (f.i % 2 ? 1 : -1), X = f.x + sin(q) * d, Z = f.z + cos(q) * d, r = nav.room(X, Z); if ((r > .26 || r > r0) && (in_ || !life.hit(X + sin(q) * .3, Z + cos(q) * .3)) && (!f.zom || t0 || !taboo(X, Z))) { f.x = X; f.z = Z; if (abs(o) > 1) f.a += wrap(q - f.a) * min(1, dt * 5); return sp; } } return 0; };
  const los = (a, b) => { const d = hypot(b.x - a.x, b.z - a.z); for (let s = .6; s < d - .5; s += .7) if (blocked(a.x + (b.x - a.x) * s / d, a.z + (b.z - a.z) * s / d)) return false; return true; };

  /* ---- indoors and out again ---- */
  const gone = f => { f.off = 1; f.m = 0; f.rag = null; f.zom = 0; if (f.q) f.q.zom = 0; f.frog = 0; life.hide(f.i); const k = life.kit[f.royal]; if (k) k.visible = false; if (f.royal === 'gro') life.kit.frog.visible = false; };
  const inside = f => { f.hem = f.extra ? 0 : 1; f.dx = f.x; f.dz = f.z; gone(f); };
  const back = f => { f.hem = 0; f.off = 0; f.zom = 0; if (f.q) f.q.zom = 0; f.rag = null; f.wound = null; f.gy = undefined; if (f.low || f.dx === undefined) { if (!f.p) { f.x = f.x0; f.z = f.z0; f.a = f.a0; } f.m = 0; } else { f.x = f.dx; f.z = f.dz; life.home(f); } f.a ??= 0; f.dx = f.dz = undefined; life.pose(f); };
  /* when each one starts for home. About one in eight does not listen. The children go at once */
  const leaves = f => f.kept ? 21 : dice(st.seed, f.i) < .12 ? 99 : 21 + dice(st.seed, f.i, 1) ** 1.4 * 2;
  life.on.hem = (f, dt) => { if (f.low) { /* those on the platform take the train */ for (const t of life.trains) if (t.on && t.v < .2) for (const c of t.cars) { const dx = f.x - c.x, dz = f.z - c.z, l = dx * cos(c.a) - dz * sin(c.a), u = dx * sin(c.a) + dz * cos(c.a); if (abs(u) > 9.5 || abs(l) > 9) continue; if (abs(l) < 1.9) { inside(f); return [0, 0]; } const s = -Math.sign(l); f.a += wrap(atan2(cos(c.a) * s, -sin(c.a) * s) - f.a) * min(1, dt * 8); f.x += cos(c.a) * s * 1.5 * dt; f.z -= sin(c.a) * s * 1.5 * dt; return [1.5, 0]; } return [0, 0]; }
    if (f.frog) life.frog(f, false); const w = toHome.way(f.x, f.z); if (!w) return [0, 0]; if (toHome.dist(f.x, f.z) < 1.5) { inside(f); return [0, 0]; } const late = st.phase === 'night' || st.h > 23 || f.kept; return [step(f, dt, late ? 3.3 : 1.7 + f.temper * .9, atan2(w[0] - f.x, w[1] - f.z)), 0]; };

  /* ---- the dead ---- */
  const turn = f => { if (f.zom || f.kept) return; f.zom = 1; f.hem = 0; f.zh = LIFE; f.al = 0; f.cd = 0; f.slow = 0; f.zt = R(); f.say = 0; if (f.q) f.q.zom = 1; if (f.m !== 'rag' && f.m !== 'up') f.m = 'zom'; };
  const places = () => town.filter(f => f.p && !f.low); let slot = -1;
  /* three meeting places among the streets, new ones every half hour of the game: that is what makes hordes of them */
  const meets = k => { const w = places(), o = []; for (let j = 0; o.length < 3 && j < 40; j++) { const f = w[dice(st.seed, k * 50 + j, 2) * w.length | 0], p = f.p[dice(st.seed, k * 50 + j, 3) * f.p.length | 0]; if (!taboo(...p) && nav.snap(0, ...p, 3)) o.push(p); } return o; };
  const lay = (f, x, z) => { const s = nav.snap(0, x, z, 5) || [x, z]; Object.assign(f, { off: 0, x: s[0] + R() * .6 - .3, z: s[1] + R() * .6 - .3, a: R() * 6.28, rag: null, wound: null, gy: undefined, m: 'zom', dx: undefined, dz: undefined }); };
  /* away with those who stand too close, when nobody can see it */ const scatter = r => { const w = meets(slot).sort((a, b) => hypot(b[0] - pl.x, b[1] - pl.z) - hypot(a[0] - pl.x, a[1] - pl.z))[0]; for (const f of N.mob) { f.al = 0; if (w && f.m === 'zom' && hypot(f.x - pl.x, f.z - pl.z) < r) lay(f, w[0] + R() * 6 - 3, w[1] + R() * 6 - 3); } };
  life.on.zhit = (f, kind) => { /* true: falls over. A bullet only makes one stagger until nothing is left */ f.zh -= kind === 'gun' ? 1 : kind === 'car' ? 3 : kind === 'shove' ? G.cheats.strong ? 3 : .34 : 0; f.al = 14; f.slow = .7; groan(f, 1); return f.zh <= 0 || kind === 'car' || kind === 'npc' || kind === 'bike' || !!G.cheats.strong; };
  const groan = (f, big) => { const e = ear(f.x, f.z) * (big ? 1.5 : 1); if (e < .03) return; const q = 62 + f.temper * 38, t = big ? .9 : 1.5; tone('sawtooth', q * 1.25, q * .7, t, .55 * e, 0, 430); tone('sawtooth', q * 1.32, q * .66, t, .4 * e, .04, 950); hiss('bandpass', 700, t * .8, .22 * e, .05); if (big) tone('sawtooth', q * 3.4, q * 2, .55, .3 * e, .08, 1500); };
  const bite = f => { f.pu = 1; f.cd = 1 + R() * .5; if (G.mode === 'fall') return; life.on.punch(f); if (G.car ? !G.car.tank && abs(pl.v) < 4 : 1) G.hurt(G.car ? 3 : 7); };
  life.on.zom = (f, dt) => { f.cd -= dt; f.al -= dt; f.slow -= dt; let p = null, pd = 1e9; for (const q of N.players()) { const d = q.safe ? 1e9 : hypot(q.x - f.x, q.z - f.z); if (d < pd) { pd = d; p = q; } }
    if ((f.zt -= dt) < 0) { f.zt = .22 + R() * .12; f.see = !!p && pd < 32 && los(f, p); if (p && (f.see && (pd < 8 || abs(wrap(atan2(p.x - f.x, p.z - f.z) - f.a)) < 1.25) || pd < p.noise)) { if (f.al <= 0) { groan(f, 1); for (const o of N.mob) if (o !== f && o.al <= 0 && hypot(o.x - f.x, o.z - f.z) < 14) o.al = 7; } f.al = 11; } if (!p) f.al = min(f.al, 1.5); }
    /* never two in one place */ for (const o of N.mob) { if (o === f || o.m !== 'zom') continue; const dx = f.x - o.x, dz = f.z - o.z, d = dx * dx + dz * dz; if (d < .5 && d > 1e-6) { const l = Math.sqrt(d), k = (.71 - l) * min(1, dt * 5), X = f.x + dx / l * k, Z = f.z + dz / l * k; if (nav.room(X, Z) > .26 && !taboo(X, Z)) { f.x = X; f.z = Z; } } }
    const lame = f.slow > 0 ? .25 : 1; if (f.al > 0 && p) { const h = atan2(p.x - f.x, p.z - f.z), reach = p.me && G.car ? 1.95 : 1.05; if (pd < reach) { f.a += wrap(h - f.a) * min(1, dt * 7); if (p.me && f.cd <= 0 && abs((f.y || 0) - p.y) < 1.4 && !f.slow_) bite(f); return [0, 11]; } const w = f.see ? null : toPrey.way(f.x, f.z); return [step(f, dt, (3.25 + f.temper * 1.05) * lame, w ? atan2(w[0] - f.x, w[1] - f.z) : h, 5), 11]; }
    const w = toMeet.dist(f.x, f.z) > 5 ? toMeet.way(f.x, f.z) : null, v = w ? .95 + f.temper * .4 : sin(st.h * 90 + f.i) > .2 ? .5 : 0; return [v && step(f, dt, v * lame, w ? atan2(w[0] - f.x, w[1] - f.z) : f.a + sin(st.h * 140 + f.i * 3) * .6, 2.5), 12]; };

  /* ---- the three times of the day ---- */
  const toll = () => { for (let i = 0; i < 7; i++) for (const [k, v, t] of [[.5, .3, 4.5], [1, .34, 3.2], [1.19, .2, 2.4], [1.5, .13, 1.9], [2, .16, 1.5], [2.74, .07, .8], [5.4, .04, .3]]) tone('sine', 262 * k, 261 * k, t, v, i * 1.5); N.bells = (N.bells || 0) + 1; };
  const clear = () => { st.turned = []; st.extra = []; };
  const dusk = quiet => { st.n++; st.seed = floor(dice(st.world, st.n) * 1e9); clear(); if (!free && nav.ready) grid(); toHome.start(homes); if (!quiet) { st.warned = st.n; toll(); note(st.h < 21.25 ? 'Tre timmar kvar till midnatt. Ta skydd!' : 'Snart midnatt. Ta skydd!', 7); } };
  const midnight = late => { G.W.clear(); const out = []; for (const f of town) { if (f.off) continue; if (f.kept || f.x === undefined && !f.p || noGun(f.x, f.z) || late && leaves(f) < 99) inside(f); else if (!f.extra || !f.off) out.push(f); }
    /* a phone cannot draw any number of them: the ones furthest away got home after all */ out.sort((a, b) => hypot(a.x - pl.x, a.z - pl.z) - hypot(b.x - pl.x, b.z - pl.z)).forEach((f, i) => { if (i < MOST) { turn(f); st.turned.push(f.i); } else inside(f); });
    const spare = town.filter(f => f.extra && f.off), n = min(spare.length, 8 + floor(dice(st.seed, 1, 4) * 7)), m = meets(0); for (let i = 0; i < n; i++) { const p = m[i % m.length]; if (p) { const q = dice(st.seed, i, 5) * 6.28; st.extra.push([spare[i].i, p[0] + sin(q) * 3, p[1] + cos(q) * 3]); } } bring(); note('Midnatt. De döda går på gatorna!', 5); tone('sine', 131, 130, 6, .5); tone('sine', 65, 64, 5, .5); tone('sawtooth', 300, 92, 2.6, .12, .8, 700); };
  const bring = () => { for (const [i, x, z] of st.extra) { const f = folk[i]; if (!f.zom) { lay(f, x, z); turn(f); } } slot = -1; mob(); }, mob = () => { N.mob = folk.filter(f => f.zom && !f.off); };
  const dawn = () => { toHome.stop(); for (const f of town) { if (!f.zom) continue; if (f.rag) { const [x, , z] = f.rag.hub(); f.x = x; f.z = z; } const near = hypot(f.x - pl.x, f.z - pl.z) < 60; if (near) puff(f.x, 1, f.z, '#c9c4b6', 7, 2); if (f.extra) gone(f); else { f.dx = f.x; f.dz = f.z; back(f); } } N.mob = []; clear(); note('Klockan är sex. Faran är över.', 5); };
  /* the cars that nobody sees go home too, and come back where they left off */ let ct = 0; const P = [0, 0, 0], traffic = night => { for (const c of life.cars) { if (night && c.p && !c.st && !c.off && !c.mine && !c.ai && !c.cop && hypot(c.x - pl.x, c.z - pl.z) > 85) Object.assign(c, { off: 1, natt: 1, set: 0, v: 0, rear: null, x: undefined, z: undefined, a: undefined }); else if (!night && c.natt && (onPath(c.p, c.d, P), hypot(P[0] - pl.x, P[1] - pl.z) > 85)) { c.off = 0; c.natt = 0; } } };

  /* another computer's night: take it over as it is. Done twice it changes nothing */
  N.set = o => { const same = o.seed === st.seed && o.phase === st.phase; G.sky.h = o.h; if (!same) for (const f of town) if (f.zom) { if (f.extra) gone(f); else { f.dx = f.x; f.dz = f.z; back(f); } } Object.assign(st, JSON.parse(JSON.stringify(o))); if (!free && nav.ready) grid(); if (st.phase !== 'day' && !same) toHome.start(homes); if (st.phase === 'night') { const T = new Set(st.turned); for (const f of town) { if (T.has(f.i)) { if (f.off) { f.off = 0; f.a ??= 0; if (f.x === undefined) { const [x, z] = onPath(f.p, f.d); f.x = x; f.z = z; } } turn(f); } else if (!f.off && !f.zom) inside(f); } G.W.clear(); bring(); } };

  /* where the arrow points from the bell to the morning */
  const SAFE = () => [shop.door && ['Skydd: Matöppet', [shop.door.x, shop.door.z]], ['Skydd: trapphuset', spot(PLAN.E + 1, -1.6)]].filter(Boolean); /* (no arrow from Lund) */ N.goal = () => st.phase === 'day' || N.safe() || hypot(pl.x, pl.z) > 1500 ? null : SAFE().sort((a, b) => hypot(a[1][0] - pl.x, a[1][1] - pl.z) - hypot(b[1][0] - pl.x, b[1][1] - pl.z))[0];
  const box = document.getElementById('natt'), show = () => { const d = st.phase === 'day' ? 0 : (st.phase === 'dusk' ? 24 : 6) - st.h, m = max(1, Math.ceil(d * 60)), t = d ? `${st.phase === 'dusk' ? 'Midnatt' : 'Gryning'} om ${m >= 60 ? (m / 60 | 0) + ' h ' : ''}${m % 60} min${N.safe() ? ', du är i skydd' : ''}` : ''; if (box.textContent !== t) box.textContent = t; const k = !t ? '' : N.safe() ? 'skydd' : st.phase; if (box.dataset.f !== k) box.dataset.f = k; };

  let ut = 0, gt = 2, wasDead = 0, shopT = 0, lost = 0; N.tick = dt => { if (!G.sky || !nav.ready) return; st.h = G.sky.h; const to = phaseAt(st.h), was = st.phase; if (to !== was) { st.phase = to; if (was === 'night') dawn(); if (to === 'dusk') dusk(); if (to === 'night') { if (was === 'day') dusk(1); midnight(was === 'day'); } if (was === 'dusk' && to === 'day') toHome.stop(); }
    self(dt); const n = light ? 9000 : 24000; if (toHome.busy) toHome.work(n); else if (toMeet.busy) toMeet.work(n); else toPrey.work(n);
    if ((ut -= dt) < 0) { ut = .25; show(); mob(); if ((ct += .25) >= 1) { ct = 0; traffic(to === 'night'); }
      if (to === 'day') { /* out of the doors again, one after another */ for (const f of town) if (f.hem && st.h > 6 + dice(st.seed, f.i, 6) * .8) back(f); }
      else { if (!toHome.ok && !toHome.busy) toHome.start(homes); for (const f of town) { if (f.off || f.zom) continue; if (f.x === undefined) { if (to === 'night') inside(f); continue; } if ((!f.m || f.m === 'back') && !(f.skum && talk.on) && (to === 'night' || st.h >= leaves(f))) { f.m = 'hem'; f.since = st.h; } /* the town stands still while one is in the shop: whoever has had time enough is indoors */ if (f.m === 'hem' && shop.on && (shopT > 60 || f.kept) || f.kept && st.h > 22.5) inside(f); } } shopT = shop.on ? shopT + .25 : 0; }
    if (to !== 'night') return; const k = floor(st.h * 2); if (k !== slot && !toMeet.busy) { slot = k; const m = meets(k); if (m.length) toMeet.start(m); }
    if (!toPrey.busy && (lost -= dt) < 0 && N.mob.some(f => f.al > 0)) { lost = .35; const g = N.players().filter(p => !p.safe).map(p => [p.x, p.z]); if (g.length) toPrey.start(g); }
    if (wasDead && !G.dead) scatter(45); wasDead = G.dead; if (shop.on && shopT > 15) { scatter(30); shopT = .01; }
    if (!shop.on && (gt -= dt) < 0) { gt = .6 + R() * 1.6; const c = N.mob.filter(f => f.m === 'zom' && hypot(f.x - pl.x, f.z - pl.z) < 45); if (c.length) groan(c[R() * c.length | 0]); } };
  return N; }
