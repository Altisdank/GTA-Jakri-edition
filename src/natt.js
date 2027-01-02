// The night. Nothing happens before somebody has woken Finn in the crypt: then the clock jumps to 21.00 for everybody, and from that evening every night belongs to the dead.
// 21.00 a bell warns and the towns' people hurry home, 00.00 those still outdoors turn into zombies, 06.00 everyone is back to normal.
// Nobody is made or removed: a zombie is the same person in life.folk with `zom` set, somebody who is indoors has `off` and `hem`. So nobody can come back twice.
// Playing together (see "Natten" in UTVECKLING.md) the shared events are: natt (the clock and the seed), zombier (who turned, decided by the host), zhit0-3 (what each player has shot).
// The host moves the dead and sends where they are; every computer decides for itself if they bite its own player.
import { NW, NH } from './nav.js';
import { shop } from './butik.js';
import * as Inn from './inside.js';
import * as Skydd from './skydd.js';
import { homes } from './front.js';
import { onPath } from './world.js';
import { light } from './latt.js';
import { porches } from './land.js';
import { M as talk } from './uppdrag.js';
import { ride } from './resa.js';
const { sin, cos, abs, min, max, hypot, atan2, floor, round, PI, random: R } = Math, wrap = a => atan2(sin(a), cos(a)), NO = 65535, LIFE = 7, FAR = 170 /* m: this close to another player the host tells where a zombie is */, LUND = [3213, -3557];
/* the same answer everywhere for the same night, person and question */
const dice = (a, b, c = 0) => { let h = Math.imul(a + 1, 1597334677) ^ Math.imul(b + 7, 3812015801) ^ Math.imul(c + 3, 2246822519); h = Math.imul(h ^ h >>> 15, 2246822519); h = Math.imul(h ^ h >>> 13, 3266489917); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
export const phaseAt = h => h >= 21 ? 'dusk' : h < 6 ? 'night' : 'day';
/* which town: 0 Jakriborg (and all that is not Lund), 1 Lund */ const side = (x, z) => x > 1500 && z < -1500 ? 1 : 0;
const WARN = ['Tre timmar kvar till midnatt. Ta skydd!', 'Domkyrkan ringer, och det är inte till mässa. Ta skydd före midnatt!', 'Gå hem. Har du inget hem, gå hem till någon annan. Tre timmar kvar.'];
const DAWN = ['Klockan är sex. De är människor igen. Fråga inte vad de minns.', 'Solen är uppe. Alla går till jobbet som om inget har hänt.', 'God morgon. Du överlevde natten. Kaffet är slut, annars är allt som vanligt.'];

export function makeNight({ G, life, nav, note, tone, hiss, ear, puff, blocked, noGun }) {
  const folk = life.folk, pl = G.pl, st = { on: 0, world: 1, n: 0, seed: 0, phase: 'day', h: 12, warned: 0, cast: 0 /* this night's dead are chosen */, turned: [], extra: [] }, N = { st, mob: [], sweep: f => f() /* a dark moment in which the clock may jump (krakor.js) */ }, town = folk.filter(f => !f.cop); for (const f of town) /* never a zombie: the children, and the man with the mission */ f.kept = !!(f.royal || f.skum);
  const inn = (x, z) => { const q = Inn.cell(x, z, 0); return !!(q && q.in); }, taboo = (x, z) => noGun(x, z) || inn(x, z), net = () => G.net, clock = () => performance.now();

  /* ---- a town: a grid of where the dead may go, and how far every square metre is from the nearest of some places ---- */
  const makeTown = (nv, doors) => { let free = null, row = 0; const X0 = nv.X0, Z0 = nv.Z0, DIR = [1, -1, NW, -NW, NW + 1, NW - 1, 1 - NW, -1 - NW], id = (x, z) => { const i = round(x) - X0, j = round(z) - Z0; return i < 3 || j < 3 || i >= NW - 3 || j >= NH - 3 ? -1 : j * NW + i; }, at = c => [c % NW + X0, (c / NW | 0) + Z0];
    const field = bit => { let d = null, nx, Q, h = 0, t = 0, busy = false; const near = (x, z) => { const c = id(x, z); if (c < 0) return -1; if (d[c] < NO) return c; let b = -1; for (let i = -3; i <= 3; i++) for (let j = -3; j <= 3; j++) if (d[c + i + j * NW] < (b < 0 ? NO : d[b])) b = c + i + j * NW; return b; };
      return { get ok() { return !!d; }, get busy() { return busy; }, stop() { d = null; busy = false; }, start(goals) { nx = new Uint16Array(NW * NH).fill(NO); Q ||= new Int32Array(NW * NH); h = t = 0; for (const [x, z] of goals) { const s = nv.snap(0, x, z, 4), c = s ? id(...s) : -1; if (c >= 0 && free[c] & bit && nx[c]) { nx[c] = 0; Q[t++] = c; } } busy = t > 0; },
        work(n) { if (!busy) return; for (const end = h + n; h < t && h < end;) { const c = Q[h++], v = nx[c] + 1; for (let e = 0; e < 8; e++) { const o = DIR[e], q = c + o; if (nx[q] === NO && free[q] & bit && (e < 4 || free[c + (o > 0 ? NW : -NW)] & bit) && id(...at(q)) >= 0) { nx[q] = v; Q[t++] = q; } } } if (h >= t) { d = nx; busy = false; } },
        dist(x, z) { const c = d ? near(x, z) : -1; return c < 0 ? NO : d[c]; },
        /* the furthest point of the next few metres that can be reached in a straight line */
        way(x, z, n = 6) { let c = d ? near(x, z) : -1; if (c < 0) return null; let b = at(c); for (let i = 0; i < n && d[c]; i++) { let q = c; for (const o of DIR) if (d[c + o] < d[q]) q = c + o; if (q === c) break; c = q; const p = at(c); if (i < 2 || nv.line(0, [x, z], p)) b = p; else break; } return b; } }; };
    return { nav: nv, get ready() { return row >= NH; }, slot: -1, lost: 0, doors: [], toHome: field(1), toMeet: field(2), toPrey: field(2),
      /* some rows of the grid at a time, so that no picture has to wait for it */ prep(n) { if (!nv.ready) return nv.build(n); free ||= new Uint8Array(NW * NH); for (; n-- > 0 && row < NH; row++) for (let c = row * NW, e = c + NW; c < e; c++) { const [x, z] = at(c); if (nv.ok(0, x, z)) free[c] = taboo(x, z) ? 1 : 3; } if (row >= NH) this.doors = doors(); } }; };
  const T = [makeTown(nav, () => homes), makeTown(nav.at(...LUND), () => porches(LUND[0], LUND[1], LUND[0] + NW, LUND[1] + NH))], of = f => T[side(f.x, f.z)];

  /* ---- the players. `me` is the one at this computer, and only he is hurt here ---- */
  let noise = 0, ammo = G.ammo, grace = 0, P = []; const mine = { me: 1, x: 0, z: 0, y: 0, noise: 0, safe: false }; N.noise = r => { noise = max(noise, r); };
  N.players = () => { const o = [mine]; if (net().on) for (const p of net().players.values()) { const s = p.now; if (!s || p.away) continue; const v = abs(s.v || 0), room = s.m === 0 && s.d[6] < -.5 /* in the food shop or the pizzeria */; o.push({ x: s.x, z: s.z, y: s.y, noise: s.m > 1 && s.m < 4 ? 14 + v * 1.6 : s.m === 1 ? v * 1.5 : s.d[5] > .2 ? 75 /* he shoots */ : v > 4 ? 15 : v > .5 ? 6 : 0, safe: room || s.m === 0 && !!(Inn.cell(s.x, s.z, s.y) || {}).in || noGun(s.x, s.z) }); } return o; };
  N.safe = () => shop.on || talk.on || grace > 0 || !!ride.t || G.mode === 'foot' && !!(Inn.cell(G.F.x, G.F.z, G.F.y) || {}).in || noGun(pl.x, pl.z);
  /* how far from the nearest player */ const near = (x, z) => { let d = 1e9; for (const p of P) d = min(d, hypot(p.x - x, p.z - z)); return d; };
  const self = dt => { const v = abs(pl.v), down = G.dead || G.busted; if (down) grace = 6; else grace -= dt; if (G.ammo < ammo) N.noise(75); ammo = G.ammo; noise = max(0, noise - dt * 30); Object.assign(mine, { x: pl.x, z: pl.z, y: G.mode === 'foot' ? G.F.y : G.car ? G.car.fy || 0 : 0, safe: !!down || N.safe(), noise: max(noise, G.mode === 'car' ? 14 + v * 1.6 : G.mode === 'bike' ? v * 1.5 : v > 4 ? 15 : v > .5 ? 6 : 0) }); P = N.players(); };
  { const bell = life.bell; life.bell = () => { bell.call(life); N.noise(45); }; const fire = G.tank.fire; G.tank.fire = (...a) => { N.noise(110); return fire(...a); }; const add = G.W.add; /* no police out at night */ G.W.add = n => { if (st.phase !== 'night') add(n); }; }

  /* ---- walking: like the police, but not through cars, and zombies never onto the preschool's ground or indoors ---- */
  const step = (f, dt, sp, h, turn = 8) => { f.a += wrap(h - f.a) * min(1, dt * turn); const d = sp * dt, in_ = life.hit(f.x, f.z), r0 = nav.room(f.x, f.z), t0 = f.zom && taboo(f.x, f.z); for (const o of [0, .5, -.5, 1.1, -1.1, 1.7, -1.7, 2.4, -2.4]) { const q = f.a + o * (f.i % 2 ? 1 : -1), X = f.x + sin(q) * d, Z = f.z + cos(q) * d, r = nav.room(X, Z); if ((r > .26 || r > r0) && (in_ || !life.hit(X + sin(q) * .3, Z + cos(q) * .3)) && (!f.zom || t0 || !taboo(X, Z))) { f.x = X; f.z = Z; if (abs(o) > 1) f.a += wrap(q - f.a) * min(1, dt * 5); return sp; } } return 0; };
  const los = (a, b) => { const d = hypot(b.x - a.x, b.z - a.z); for (let s = .6; s < d - .5; s += .7) if (blocked(a.x + (b.x - a.x) * s / d, a.z + (b.z - a.z) * s / d)) return false; return true; };

  /* ---- indoors and out again ---- */
  const gone = f => { f.off = 1; f.m = 0; f.rag = null; f.zom = 0; if (f.q) f.q.zom = 0; f.frog = 0; life.hide(f.i); const k = life.kit[f.royal]; if (k) k.visible = false; if (f.royal === 'gro') life.kit.frog.visible = false; };
  const inside = f => { f.hem = f.extra ? 0 : 1; f.dx = f.x; f.dz = f.z; gone(f); };
  const back = f => { f.hem = 0; f.off = 0; f.zom = 0; if (f.q) f.q.zom = 0; f.rag = null; f.wound = null; f.gy = undefined; if (f.low || f.cafe !== undefined || f.dx === undefined) { if (!f.p) { f.x = f.x0; f.z = f.z0; f.a = f.a0; } f.m = 0; } else { f.x = f.dx; f.z = f.dz; life.home(f); } f.a ??= 0; f.dx = f.dz = undefined; life.pose(f); };
  /* when each one starts for home. About one in eight does not listen. The children go at once, and so do the guests on the hotel's verandas: they have their rooms there */
  const leaves = f => f.kept ? 21 : f.cafe ? 21.2 + dice(st.seed, f.i, 1) : dice(st.seed, f.i) < .12 ? 99 : 21 + dice(st.seed, f.i, 1) ** 1.4 * 2;
  life.on.hem = (f, dt) => { if (f.cafe) { inside(f); return [0, 0]; } if (f.low) { /* those on the platform take the train */ for (const t of life.trains) if (t.on && t.v < .2) for (const c of t.cars) { const dx = f.x - c.x, dz = f.z - c.z, l = dx * cos(c.a) - dz * sin(c.a), u = dx * sin(c.a) + dz * cos(c.a); if (abs(u) > 9.5 || abs(l) > 9) continue; if (abs(l) < 1.9) { inside(f); return [0, 0]; } const s = -Math.sign(l); f.a += wrap(atan2(cos(c.a) * s, -sin(c.a) * s) - f.a) * min(1, dt * 8); f.x += cos(c.a) * s * 1.5 * dt; f.z -= sin(c.a) * s * 1.5 * dt; return [1.5, 0]; } return [0, 0]; }
    if (f.frog) life.frog(f, false); const t = of(f), late = st.phase === 'night' || st.h > 23 || f.kept, sp = late ? 3.3 : 1.7 + f.temper * .9; if (!t.toHome.ok) return [0, 0]; const w = t.toHome.way(f.x, f.z);
    /* outside the middle of the town nobody knows the way: he walks on, and is home when no one looks */ if (!w) { if (near(f.x, f.z) > 55 || st.h - f.since > .7) { inside(f); return [0, 0]; } const v = step(f, dt, sp, f.a); if (!v) f.a += 1; return [v, 0]; }
    if (t.toHome.dist(f.x, f.z) < 1.5) { inside(f); return [0, 0]; } return [step(f, dt, sp, atan2(w[0] - f.x, w[1] - f.z)), 0]; };

  /* ---- the dead ---- */
  const turn = f => { if (f.zom || f.kept) return; f.zom = 1; f.hem = 0; f.zh = left(f.i); f.al = 0; f.cd = 0; f.slow = 0; f.zt = R(); f.say = 0; f.nt = -1e9; f.gv = 0; if (f.q) f.q.zom = 1; if (f.m !== 'rag' && f.m !== 'up') f.m = 'zom'; };
  const places = k => town.filter(f => f.p && !f.low && f.town === k);
  /* three meeting places among the streets, new ones every half hour of the game: that is what makes hordes of them. Never right outside a shelter */
  const meets = (k, s) => { const w = places(k), o = []; for (let j = 0; o.length < 3 && j < 60 && w.length; j++) { const f = w[dice(st.seed, s * 50 + j, 2) * w.length | 0], p = f.p[dice(st.seed, s * 50 + j, 3) * f.p.length | 0]; if (!taboo(...p) && !Skydd.DOORS.some(d => hypot(d.x - p[0], d.z - p[1]) < 25) && T[k].nav.snap(0, ...p, 3)) o.push(p); } return o; };
  const lay = (f, x, z) => { const s = T[side(x, z)].nav.snap(0, x, z, 5) || [x, z]; Object.assign(f, { off: 0, x: s[0] + R() * .6 - .3, z: s[1] + R() * .6 - .3, a: R() * 6.28, rag: null, wound: null, gy: undefined, m: 'zom', dx: undefined, dz: undefined }); };
  /* away with those who stand too close, when nobody can see it */ const scatter = r => { const k = side(pl.x, pl.z), w = meets(k, T[k].slot).sort((a, b) => near(...b) - near(...a))[0]; for (const f of N.mob) { f.al = 0; if (w && f.m === 'zom' && hypot(f.x - pl.x, f.z - pl.z) < r) lay(f, w[0] + R() * 6 - 3, w[1] + R() * 6 - 3); } };

  /* what each player has done to each of them this night: added up it is the same everywhere */
  const harm = [0, 1, 2, 3].map(() => ({ n: -1, h: {} })), slot = () => net().slot || 0, left = i => { let v = LIFE; for (const q of harm) if (q.n === st.n) v -= q.h[i] || 0; return v; }; let told = 0, telling = 0, tt = 0;
  life.on.zhit = (f, kind) => { /* true: falls over. A bullet only makes one stagger until nothing is left */ const v = kind === 'gun' ? 1 : kind === 'car' ? 3 : kind === 'shove' ? G.cheats.strong ? 3 : .34 : 0, q = harm[slot()]; if (v) { if (q.n !== st.n) { q.n = st.n; q.h = {}; } q.h[f.i] = round(((q.h[f.i] || 0) + v) * 100) / 100; told = 1; f.zh = left(f.i); } f.al = 14; f.slow = .7; groan(f, 1); return f.zh <= 0 || kind === 'car' || kind === 'npc' || kind === 'bike' || !!G.cheats.strong; };
  const tell = dt => { if (!net().on || !told || telling || (tt -= dt) > 0) return; tt = .4; told = 0; telling = 1; const id = 'zhit' + slot(), from = net().get(id)?.phase || 0; net().event(id, from, from % 99 + 1, { data: harm[slot()] }).then(ok => { telling = 0; if (!ok) told = 1; }, () => { telling = 0; told = 1; }); };
  const groan = (f, big) => { const e = ear(f.x, f.z) * (big ? 1.5 : 1); if (e < .03) return; const q = 62 + f.temper * 38, t = big ? .9 : 1.5; tone('sawtooth', q * 1.25, q * .7, t, .55 * e, 0, 430); tone('sawtooth', q * 1.32, q * .66, t, .4 * e, .04, 950); hiss('bandpass', 700, t * .8, .22 * e, .05); if (big) tone('sawtooth', q * 3.4, q * 2, .55, .3 * e, .08, 1500); };
  const bite = f => { f.pu = 1; f.cd = 1 + R() * .5; if (G.mode === 'fall') return; life.on.punch(f); if (G.car ? !G.car.tank && abs(pl.v) < 4 : 1) G.hurt(G.car ? 3 : 7); }, reach = p => p.me && G.car ? 1.95 : 1.05;
  /* somebody else's computer moves them: glide to where it says */
  const led = (f, dt) => { const dx = f.nx - f.x, dz = f.nz - f.z, d = hypot(dx, dz), hunts = f.ns === 2, k = d > 6 ? 1 : min(1, dt * 5); f.x += dx * k; f.z += dz * k; f.a += wrap((d > .2 ? atan2(dx, dz) : f.na) - f.a) * min(1, dt * 8); f.gv += (min(4.5, d * 5) - f.gv) * min(1, dt * 4); if (hunts && f.al <= 0) groan(f, 1); f.al = hunts ? 2 : 0;
    /* he lies there but stands here */ f.nl = f.ns === 3 ? (f.nl || 0) + dt : 0; if (f.nl > .4) { f.nl = 0; life.knock(f, 0, 0, .6, 'npc'); return [0, 0]; }
    const pd = hypot(mine.x - f.x, mine.z - f.z); if (hunts && !mine.safe && pd < reach(mine) + .15 && f.cd <= 0 && abs((f.y || 0) - mine.y) < 1.4) bite(f); return [f.gv > .2 ? f.gv : 0, hunts ? 11 : 12]; };
  life.on.zom = (f, dt) => { f.cd -= dt; f.al -= dt; f.slow -= dt; if (!net().host && clock() - f.nt < 1500) return led(f, dt); let p = null, pd = 1e9; for (const q of P) { const d = q.safe ? 1e9 : hypot(q.x - f.x, q.z - f.z); if (d < pd) { pd = d; p = q; } }
    if ((f.zt -= dt) < 0) { f.zt = .22 + R() * .12; f.see = !!p && pd < 32 && los(f, p); if (p && (f.see && (pd < 8 || abs(wrap(atan2(p.x - f.x, p.z - f.z) - f.a)) < 1.25) || pd < p.noise)) { if (f.al <= 0) { groan(f, 1); for (const o of N.mob) if (o !== f && o.al <= 0 && hypot(o.x - f.x, o.z - f.z) < 14) o.al = 7; } f.al = 11; } if (!p) f.al = min(f.al, 1.5); }
    /* never two in one place */ for (const o of N.mob) { if (o === f || o.m !== 'zom') continue; const dx = f.x - o.x, dz = f.z - o.z, d = dx * dx + dz * dz; if (d < .5 && d > 1e-6) { const l = Math.sqrt(d), k = (.71 - l) * min(1, dt * 5), X = f.x + dx / l * k, Z = f.z + dz / l * k; if (nav.room(X, Z) > .26 && !taboo(X, Z)) { f.x = X; f.z = Z; } } }
    const t = of(f), lame = f.slow > 0 ? .25 : 1; if (f.al > 0 && p) { const h = atan2(p.x - f.x, p.z - f.z); if (pd < reach(p)) { f.a += wrap(h - f.a) * min(1, dt * 7); if (p.me && f.cd <= 0 && abs((f.y || 0) - p.y) < 1.4) bite(f); return [0, 11]; } const w = f.see ? null : t.toPrey.way(f.x, f.z); return [step(f, dt, (3.25 + f.temper * 1.05) * lame, w ? atan2(w[0] - f.x, w[1] - f.z) : h, 5), 11]; }
    const w = t.toMeet.dist(f.x, f.z) > 5 ? t.toMeet.way(f.x, f.z) : null, v = w ? .95 + f.temper * .4 : sin(st.h * 90 + f.i) > .2 ? .5 : 0; return [v && step(f, dt, v * lame, w ? atan2(w[0] - f.x, w[1] - f.z) : f.a + sin(st.h * 140 + f.i * 3) * .6, 2.5), 12]; };
  /* the host's words about where they are (natverk.js puts them in its message about the people of the town). Packed in the three numbers that one has: who, where (x in the whole part, z in the decimals, both in steps of 10 cm), heading + 10 walks / 20 hunts / 30 lies */
  N.tell = () => { if (st.phase !== 'night') return null; const o = P.filter(p => !p.me), L = []; if (o.length) for (const f of N.mob) if (f.x !== undefined && o.some(p => hypot(p.x - f.x, p.z - f.z) < FAR)) L.push([f.i, round((f.x + 1000) * 10) + round((f.z + 5000) * 10) / 1e5, round((wrap(f.a) + (f.m === 'zom' ? f.al > 0 ? 20 : 10 : 30)) * 100) / 100]); return L.length ? L : null; };
  N.news = (i, q, w) => { const f = folk[i]; if (!f || !f.zom) return; const k = floor(q), s = round(w / 10); f.nx = k / 10 - 1000; f.nz = round((q - k) * 1e5) / 10 - 5000; f.na = w - s * 10; f.ns = s; f.nt = clock(); };

  /* ---- the three times of the day ---- */
  const toll = () => { for (let i = 0; i < 7; i++) for (const [k, v, t] of [[.5, .3, 4.5], [1, .34, 3.2], [1.19, .2, 2.4], [1.5, .13, 1.9], [2, .16, 1.5], [2.74, .07, .8], [5.4, .04, .3]]) tone('sine', 262 * k, 261 * k, t, v, i * 1.5); N.bells = (N.bells || 0) + 1; };
  const clear = () => { st.turned = []; st.extra = []; st.cast = 0; };
  /* which night it is: together counted from when the room was opened, so that it is the same for everybody */
  const dusk = quiet => { st.n = net().on ? floor((net().hours() + 3) / 24) : st.n + 1; st.seed = floor(dice(st.world, st.n) * 1e9); clear(); for (const t of T) if (t.ready) t.toHome.start(t.doors); if (!quiet) { st.warned = st.n; toll(); note(st.h < 21.25 ? WARN[(st.n - 1) % 3] : 'Snart midnatt. Ta skydd!', 7); } };
  const whereis = f => { if (f.x === undefined && f.p) { const [x, z] = onPath(f.p, f.d); f.x = x; f.z = z; } f.a ??= 0; };
  /* only the host chooses. In a town where nobody is, the dice say who got home */
  const midnight = late => { const out = [[], []]; for (const f of town) { if (f.off) continue; whereis(f); if (f.kept || f.cafe || f.x === undefined || noGun(f.x, f.z) || (late || life.asleep(f)) && leaves(f) < 99) inside(f); else out[side(f.x, f.z)].push(f); }
    /* a phone cannot draw any number of them: the ones furthest away got home after all */ const most = light ? 26 : net().on ? 32 : 40; st.turned = out.flatMap(l => l.sort((a, b) => near(a.x, a.z) - near(b.x, b.z)).slice(0, most).map(f => f.i));
    const spare = town.filter(f => f.extra && f.off), n = min(spare.length, 8 + floor(dice(st.seed, 1, 4) * 7)), K = [0, 1].filter(k => life.awake[k] && T[k].ready), m = K.map(k => meets(k, 0)); st.extra = []; for (let i = 0; i < n && K.length; i++) { const l = m[i % K.length], p = l[(i / K.length | 0) % l.length]; if (p) { const q = dice(st.seed, i, 5) * 6.28; st.extra.push([spare[i].i, round(p[0] + sin(q) * 3), round(p[1] + cos(q) * 3)]); } }
    share(); N.take(st); };
  /* the list of the night, mine or the host's: done twice it changes nothing */
  N.take = o => { st.turned = [...o.turned]; st.extra = o.extra.map(e => [...e]); st.cast = 1; const S = new Set(st.turned), E = new Set(st.extra.map(e => e[0])); for (const f of town) { if (S.has(f.i) && !f.kept) { if (f.zom) continue; f.off = 0; whereis(f); turn(f); } else if (!f.off && !E.has(f.i)) inside(f); } for (const [i, x, z] of st.extra) { const f = folk[i]; if (f && !f.zom && f.extra) { lay(f, x, z); turn(f); } } for (const t of T) t.slot = -1; /* shot before I came */ for (const f of town) if (f.zom && f.zh <= 0 && f.m === 'zom') inside(f); mob(); G.W.clear(); };
  const share = () => { const S = net(); if (!S.on) return; const from = S.get('zombier')?.phase || 0; S.event('zombier', from, from % 99 + 1, { data: { n: st.n, turned: st.turned, extra: st.extra } }); };
  const strike = () => { note('Midnatt. De döda går på gatorna!', 5); tone('sine', 131, 130, 6, .5); tone('sine', 65, 64, 5, .5); tone('sawtooth', 300, 92, 2.6, .12, .8, 700); }, /* and none on the preschool's ground, however it got there */ mob = () => { N.mob = folk.filter(f => { if (!f.zom || f.off) return false; if (f.m === 'zom' && noGun(f.x, f.z)) { inside(f); return false; } return true; }); };
  const dawn = () => { for (const t of T) t.toHome.stop(); for (const f of town) { if (!f.zom) continue; if (f.rag) { const [x, , z] = f.rag.hub(); f.x = x; f.z = z; } if (hypot(f.x - pl.x, f.z - pl.z) < 60) puff(f.x, 1, f.z, '#c9c4b6', 7, 2); if (f.extra) gone(f); else { f.dx = f.x; f.dz = f.z; back(f); } } N.mob = []; clear(); note(DAWN[(st.n + 2) % 3], 6); };
  /* the cars that nobody sees go home too, and come back where they left off */ let ct = 0; const Q = [0, 0, 0], traffic = night => { for (const c of life.cars) { if (night && c.p && !c.st && !c.off && !c.mine && !c.ai && !c.cop && near(c.x, c.z) > 85) Object.assign(c, { off: 1, natt: 1, set: 0, v: 0, rear: null, x: undefined, z: undefined, a: undefined }); else if (!night && c.natt && (onPath(c.p, c.d, Q), near(Q[0], Q[1]) > 85)) { c.off = 0; c.natt = 0; } } };

  /* ---- the clock that Finn sets, and the others' news ---- */
  N.wake = (h = 21) => { const S = net(), e = S.get('natt'), d = e?.data; if (h === 21 && st.on && st.phase !== 'day') return; const from = e?.phase || 0; S.event('natt', from, from % 99 + 1, { data: { h, s: d?.s || 1 + floor(R() * 1e6), o: round(((d?.o || 0) + (h - S.hour() + 24) % 24) * 1e4) / 1e4 } }); };
  const jump = d => { st.on = 1; st.world = d.s; if (net().on) net().skip = d.o; else G.sky.h = d.h; }, hear = e => { const d = e.data; if (e.id === 'natt') { if (!e.phase || !d) { st.on = 0; net().skip = 0; } else if (net().now() - e.start < 8000) N.sweep(() => jump(d), d.h); else jump(d); }
    const k = /^zhit([0-3])$/.exec(e.id); if (k && d && +k[1] !== slot()) { const was = harm[+k[1]]; harm[+k[1]] = d; if (d.n === st.n) for (const i in d.h) { const f = folk[i]; if (!f || !f.zom || was.n === d.n && was.h[i] === d.h[i]) continue; f.zh = left(f.i); f.al = 14; f.slow = .7; if (f.m === 'zom' && f.zh <= 0) life.knock(f, 0, 0, 1, 'npc'); } } };
  /* in the food shop the town stands still, but not when others play on in it and it is my computer that moves it */ N.keeps = () => net().on && net().host && st.phase !== 'day' && net().players.size > 0;
  /* the shops are locked at night; who is in there when it strikes twelve may stay */ N.locked = () => st.phase === 'night';

  /* where the arrow points from the bell to the morning */
  N.goal = () => { if (st.phase === 'day' || N.safe()) return null; const d = Skydd.best(pl, N); return d && [`Skydd: ${d.name}`, [d.x, d.z], 2.5]; };
  const box = document.getElementById('natt'), show = () => { const d = st.phase === 'day' ? 0 : (st.phase === 'dusk' ? 24 : 6) - st.h, m = max(1, Math.ceil(d * 60)), t = d ? `${st.phase === 'dusk' ? 'Midnatt' : 'Gryning'} om ${m >= 60 ? (m / 60 | 0) + ' h ' : ''}${m % 60} min${mine.safe && !G.dead ? ', du är i skydd' : ''}` : ''; if (box.textContent !== t) box.textContent = t; const k = !t ? '' : mine.safe ? 'skydd' : st.phase; if (box.dataset.f !== k) box.dataset.f = k; };

  let ut = 0, gt = 2, wasDead = 0, shopT = 0, ears = 0; N.tick = dt => { if (!G.sky || !nav.ready || !net()) return; if (!ears) { ears = 1; net().listen(hear); } st.h = G.sky.h; const to = st.on ? phaseAt(st.h) : 'day', was = st.phase;
    /* the grids: Jakriborg's at once, Lund's when somebody is near or the nights have begun */ for (const t of T) if (!t.ready && (t === T[0] || st.on || life.awake[1] && pl.x > 1500)) { t.prep(light ? 3 : 6); if (to !== 'day' && t.ready) t.toHome.start(t.doors); break; }
    self(dt); if (to !== was) { st.phase = to; if (was === 'night') dawn(); if (to === 'dusk') dusk(); if (to === 'night') { if (was === 'day') dusk(1); strike(); N.late = was === 'day'; } if (was === 'dusk' && to === 'day') for (const t of T) t.toHome.stop(); }
    if (to === 'night' && !st.cast) { const e = net().get('zombier'); if (e?.data && e.data.n === st.n && net().on) N.take(e.data); else if (net().host) midnight(N.late); }
    const n = light ? 9000 : 24000; for (const t of T) for (const q of [t.toHome, t.toMeet, t.toPrey]) if (q.busy) { q.work(n); break; } tell(dt);
    if ((ut -= dt) < 0) { ut = .25; show(); mob(); G.sky.mist = to === 'night' ? 1 : to === 'dusk' ? min(.5, (st.h - 21) / 5) : 0; if ((ct += .25) >= 1) { ct = 0; traffic(to === 'night'); }
      if (to === 'day') { /* out of the doors again, one after another */ for (const f of town) if (f.hem && st.h > 6 + dice(st.seed, f.i, 6) * .8) back(f); }
      else { for (const t of T) if (t.ready && !t.toHome.ok && !t.toHome.busy) t.toHome.start(t.doors); for (const f of town) { if (f.off || f.zom || life.asleep(f)) continue; if (f.x === undefined) { if (to === 'night' && st.cast) inside(f); continue; } if ((!f.m || f.m === 'back') && !(f.skum && talk.on) && (to === 'night' || st.h >= leaves(f)) && !(f.cafe && st.h < 23 && near(f.x, f.z) < 25)) { f.m = 'hem'; f.since = st.h; } /* the town stands still while one is in the shop: whoever has had time enough is indoors */ if (f.m === 'hem' && shop.on && (shopT > 60 || f.kept) || f.kept && st.h > 22.5) inside(f); } } shopT = shop.on && !N.keeps() ? shopT + .25 : 0; }
    if (to !== 'night') return; T.forEach((t, j) => { if (!t.ready || !life.awake[j]) return; const k = floor(st.h * 2); if (k !== t.slot && !t.toMeet.busy) { t.slot = k; const m = meets(j, k); if (m.length) t.toMeet.start(m); }
      if (!t.toPrey.busy && (t.lost -= dt) < 0 && N.mob.some(f => f.al > 0 && side(f.x, f.z) === j)) { t.lost = .35; const g = P.filter(p => !p.safe && side(p.x, p.z) === j).map(p => [p.x, p.z]); if (g.length) t.toPrey.start(g); } });
    if (wasDead && !G.dead) scatter(45); wasDead = G.dead; if (shop.on && shopT > 15) { scatter(30); shopT = .01; }
    if (!shop.on && (gt -= dt) < 0) { gt = .6 + R() * 1.6; const c = N.mob.filter(f => f.m === 'zom' && hypot(f.x - pl.x, f.z - pl.z) < 45); if (c.length) groan(c[R() * c.length | 0]); } };
  N.towns = T; N.leaves = leaves; return N; }
