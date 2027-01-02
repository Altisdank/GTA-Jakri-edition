// The gangs. Three of them want the player (gangtext.js: who they are and all they say): a message on the phone, a talk with the recruiter, a trial, and last of all the mark on the neck and back. The player may say no to one, or to all.
// All of it is each player's own. One shared event for each place in the room, gang0 to gang3, tells how far its player has come, so that the friends see the right mark and a lost connection or a reload changes nothing.
// hjarup.js calls link, near, tick, goal, call and clock. life.js makes the recruiters.
import * as THREE from 'three';
import { M, meet } from './uppdrag.js';
import { GANGS, ALONE, STARE } from './gangtext.js';
import { shop } from './butik.js';
import { ride } from './resa.js';
import * as Inn from './inside.js';
import { bake, crew } from './forare.js';
import { places } from './land.js';
import { sign, show } from './ikon.js';
import { cheat } from './cheat.js';
const { sin, cos, atan2, hypot, max, min, abs, exp, PI, random } = Math, wrap = a => atan2(sin(a), cos(a)), IDS = Object.keys(GANGS), LUND = places.Lund;
/* tuning, in seconds, metres and m/s. The messages: the first after the EPA, the next after an answer or without one. How near to talk */
const FIRST = 15, NEXT = 20, AGAIN = 600, TALK_AT = 2.6, APART = 1.55;
/* Muren: how long with two stars, and how far out Jakriborg goes (as in placeAt, land.js) */ const STAND = 90, BORDER = 330;
/* Klockarna: a look from somebody this near when one goes faster than a walk, at most one in so many seconds, and how many are too many */ const EYES = 2.5, RUN = 3.4, BLINK = 1.5, LOOKS = 3;
/* Hamnrådet: the paved square before the entrance of the Turning Torso (torso.js), how near is there, and the time: DRIVEN metres of road from the middle of Lund (measured along the roads of land.js: 13.0 to 13.4 km) at 25 m/s and a quarter more */
const SQUARE = [-4877, 1885], THERE = 15, DRIVEN = 13300, DRIVE = Math.round(DRIVEN / 25 * 1.25) /* eleven minutes */, DARK = .02 /* a paint no lighter than this is black */;
/* what the members get (G.perk, read by cops.js and game.js): calm = seconds out of sight before the stars begin to fall, fall = stars a second, mag = shots in the pistol */
const PERK = { calm: 8, fall: .22, mag: 12 }, BONUS = { muren: { calm: 4, fall: .44 }, klockarna: { mag: 24 } };

/* of: how far each offer has come: '' not made, hej made, mot thinks it over, nej turned down, fast trial lost, klar trial won, marke won but waits with the mark. trial: whose trial I am in, step, at = since when its clock runs (G.net.now()), n = a count, car = which car; told = has turned down all three */
export const P = { of: Object.fromEntries(IDS.map(g => [g, ''])), trial: '', step: '', at: 0, n: 0, car: -1, told: 0 };
let G, B, renderer, life, say, yard, other, signs, mark, keys, wait = FIRST, slow = 0, clock = 0, dark = 0, joins = '', lost = '', warned = 0, blink = 0, half = 0, touched = 0, old = -1, net = false, last = 0, seen = new Set();
const el = (id, css) => { const d = document.createElement('div'), s = document.createElement('style'); d.id = id; s.textContent = css; document.head.append(s); document.body.append(d); return d; };
const blund = el('blund', '#blund{position:fixed;inset:0;background:#000;opacity:0;pointer-events:none;z-index:6;transition:opacity .45s}#blund.pa{opacity:1}');
const sms = el('sms', '#sms{position:fixed;left:50%;top:calc(26px + env(safe-area-inset-top));width:min(430px,46vw);box-sizing:border-box;padding:11px 16px 13px;border-radius:18px;background:#14191ef0;color:#fff;font:500 16px/1.35 system-ui,sans-serif;box-shadow:0 8px 28px #0007;pointer-events:none;visibility:hidden;transform:translate(-50%,calc(-100% - 200px));transition:transform .4s cubic-bezier(.2,.9,.3,1),visibility 0s .4s}#sms.pa{visibility:visible;transform:translate(-50%,0);transition-delay:0s}#sms b{display:flex;justify-content:space-between;margin-bottom:4px;font:700 13px/1.2 system-ui,sans-serif;color:#9fb0bd}@media(pointer:coarse) and (orientation:landscape){#sms{font-size:14px;padding:8px 14px 10px}}@media(orientation:portrait){#sms{top:calc(172px + env(safe-area-inset-top));width:calc(100vw - 24px)}}'); sms.setAttribute('role', 'status');
const message = t => { const b = document.createElement('b'), n = document.createElement('span'), i = document.createElement('span'); n.textContent = 'Okänt nummer'; i.textContent = 'nu'; b.append(n, i); sms.replaceChildren(b, t); sms.classList.add('pa'); clearTimeout(sms.t); sms.t = setTimeout(() => sms.classList.remove('pa'), 9500); G.S.buzz(); };

const now = () => G.net.now(), since = () => (now() - P.at) / 1000, foot = () => G.mode === 'foot', from = (x, z) => hypot(G.pl.x - x, G.pl.z - z), ev = s => G.net.get('gang' + s)?.data, of = p => { const d = ev(p.slot); return d?.id === p.id && d.gang || ''; };
/* the player has something to come back to her or him with */ const late = (d, g) => d.trial === g || /^(fast|klar)$/.test(d.of[g]), man = g => GANGS[g].man, here = g => { const f = man(g); return f && !f.off && f.x !== undefined; }, note = (g, k, s = 5) => G.note(GANGS[g].note[k], s);
/* somebody waits for the player: his sign is up */ const open = g => !M.gang && P.trial !== g && !/^(nej)?$/.test(P.of[g]);

/* ---- the trials ---- */
const tone = new THREE.Color(), black = c => { if (c.cop || c.full || c.klipp || c.wreck || c.off || c.x === undefined) return false; if (c.dark === undefined) { tone.set(life.tone(c)); c.dark = max(tone.r, tone.g, tone.b) < DARK; } return c.dark; }, inLund = c => hypot(c.x - LUND[0], c.z - LUND[1]) < 3000;
const indoors = () => shop.on || !!ride.t || foot() && !!(Inn.cell(G.F.x, G.F.z, G.F.y) || {}).in;
const start = g => { if (P.trial) P.of[P.trial] = 'mot'; Object.assign(P, { trial: g, step: 'hamta', n: 0, car: -1 }); half = warned = 0; old = -1; sms.classList.remove('pa') /* it lies where the clock is */; TRIALS[g].start?.(); note(g, 'go'); };
/* lost: talk to the recruiter to try again */ const lose = k => { const g = P.trial; P.of[g] = 'fast'; P.trial = P.step = ''; note(g, k); }, won = () => { const g = P.trial; P.of[g] = 'klar'; P.trial = P.step = ''; note(g, 'won', 7); };
const TRIALS = {
  /* two stars for a while without leaving Jakriborg */
  muren: { start() { P.step = 'sta'; P.at = Math.round(now()); G.W.warn = 0; G.W.add(2); }, out: () => lose('out'),
    tick(dt) { const d = from(0, 0); /* the police are gone at midnight */ if (G.night?.st.phase === 'night') return lose('late'); if (d > BORDER) { G.W.clear(); return lose('left'); } if (since() >= STAND) { G.W.clear(); return won(); } if (!half && since() > STAND / 2) { half = 1; note('muren', 'half', 3); }
      if (d > BORDER - 40) { if (!warned) { warned = 1; G.note('Tillbaka! Du får inte lämna Jakriborg', 3); } } else if (warned === 1) warned = 0;
      if (!indoors()) { if (!cheat.calm) G.W.heat = max(G.W.heat, 2); if (warned === 2) warned = 0; return; } /* nobody sees you indoors: that time does not count */ P.at += dt * 1000; if (warned !== 2) { warned = 2; G.note('Inomhus står klockan still', 3); } },
    goal: () => ['Jakriborg', [0, 0], BORDER - 40], clock: () => [STAND - since(), 'Stanna i Jakriborg'] },
  /* a bag through the alleys, on foot, and nobody may remember who carried it */
  klockarna: { out: () => P.step === 'bar' && lose('out'),
    take() { if (G.W.heat > 0) return note('klockarna', 'hot', 3); if (G.night?.st.phase === 'night') return note('klockarna', 'natt', 4); P.step = 'bar'; P.n = 0; touched = half = blink = 0; seen.clear(); note('klockarna', 'bag', 6); },
    tick(dt) { if (P.step !== 'bar') return; const F = G.F, k = man('klockarna'), d = from(k.x, k.z); if (touched) return lose('hit'); if (G.W.heat > 0) return lose('star'); if (ride.t || G.mode !== 'foot' && G.mode !== 'fall') return lose('ride'); if (G.night?.st.phase === 'night') return lose('late');
      if (!half && d < hypot(k.x - yard[0], k.z - yard[1]) / 2) { half = 1; note('klockarna', 'half', 4); } if (d < 3 && here('klockarna')) return won();
      blink -= dt; if (!foot() || abs(G.pl.v) < RUN || blink > 0) return; const f = life.folk.find(f => !f.off && !f.cop && !f.royal && !f.keep && !f.cafe && !f.zom && (!f.m || f.m === 'back') && !seen.has(f) && hypot(f.x - F.x, f.z - F.z) < EYES && abs((f.y || 0) - F.y) < 1.5); if (!f) return;
      seen.add(f); blink = BLINK; life.mood(f, 'mad', 3); f.kind = 'glo'; f.sh = 6; if (++P.n >= LOOKS) lose('look'); else say(f, STARE[random() * STARE.length | 0], 1); },
    goal: () => P.step === 'bar' ? ['Klockaren', [man('klockarna').x, man('klockarna').z], 3] : ['Bakgården i Lund', [yard[0], yard[1]], 2.5],
    clock: () => P.step === 'bar' && [`${P.n} av ${LOOKS}`, 'har vänt sig om', P.n === LOOKS - 1] },
  /* a black car from Lund to the Turning Torso. What goes wrong begins again with the next black car there */
  hamnradet: { fail(k) { P.of.hamnradet = 'fast'; old = P.car; P.step = 'hamta'; P.car = -1; note('hamnradet', k); }, out() { if (P.step === 'kor') TRIALS.hamnradet.fail('out'); },
    tick() { const c = G.car; if (!c) old = -1; if (c && c.i !== P.car && c.i !== old && inLund(c) && black(c)) { Object.assign(P, { step: 'kor', car: c.i, at: Math.round(now()) }); half = 0; return note('hamnradet', 'car'); } if (P.step !== 'kor') return;
      const q = life.cars[P.car], v = q.mine ? hypot(q.vx, q.vz) : hypot(q.bx || 0, q.bz || 0); if (q.wreck) return this.fail('wreck'); if (since() > DRIVE) return this.fail('late'); if (!half && since() > DRIVE / 2) { half = 1; note('hamnradet', 'half', 4); }
      if (hypot(q.x - SQUARE[0], q.z - SQUARE[1]) < THERE && v < .4 && (c === q || !q.mine && foot() && from(q.x, q.z) < 6)) won(); },
    goal() { const c = P.step === 'kor' ? life.cars[P.car] : life.cars.filter(c => c.i !== old && black(c) && inLund(c)).sort((a, b) => from(a.x, a.z) - from(b.x, b.z))[0]; return P.step === 'kor' && c === G.car /* not when a friend has driven off with it */ ? ['Turning Torso', SQUARE, THERE] : c ? ['Den svarta bilen', [c.x, c.z], 3] : ['Lund', LUND, 25]; },
    clock: () => P.step === 'kor' && [DRIVE - since(), 'Turning Torso'] },
};

/* ---- the talks ---- */
const act = g => { const q = GANGS[g], [x, z, a] = q.at; return { name: q.name, man: q.man, talk: q.talk, asked: q.asked ||= new Set(), at: () => ({ x, y: 0, z, a, d: APART, side: q.side || 1 }), end(to) { const won = /^(klar|marke)$/.test(P.of[g]); q.man.gest = 0;
  if (to === 'prov') start(g); else if (to === 'tat') { dark = .01; joins = g; } else if (to !== 'stum') { if (P.trial === g) P.trial = P.step = ''; P.of[g] = to === 'mot' && won ? 'marke' : to; wait = min(wait, NEXT); } } }; };
function talk(g, k) { const [x, z, a] = GANGS[g].at; Object.assign(G.F, { x: x + sin(a) * APART, z: z + cos(a) * APART, a: a + PI, vx: 0, vz: 0 }); man(g).a = a; meet(act(g), k); }
/* which line the talk begins with */ const line = g => M.gang ? 'annan' : { mot: 'igen', nej: 'igen' }[P.of[g]] || (P.of[g] === 'hej' && [...G.net.players.values()].some(p => of(p) && of(p) !== g) ? 'van' : P.of[g]);

/* o: what hjarup.js got from main.js, its back door in Lund (yard) and if the player carries the other bag there (other) */
export function link(o) { ({ G, B, renderer, life, say, yard, other } = o); mark = sign(o.scene); signs = IDS.map(() => sign(o.scene)); for (const g of IDS) GANGS[g].man = life.folk.find(f => f.keep === g);
  /* everybody the player knocks down */ const count = life.on.count; life.on.count = (f, k) => { touched = 1; count(f, k); }; o.scene.add(keys = makeKeys()); }
/* the action button */
export function near(F) { if (dark) return { t: '...', go() {} }; if (M.on || shop.on || !foot()) return null; if (P.trial === 'klockarna' && P.step === 'hamta' && !other() && hypot(F.x - yard[0], F.z - yard[1]) < 2 && abs(F.y) < 1.2) return { t: 'Ta väskan', go: () => TRIALS.klockarna.take() };
  const g = IDS.find(g => { const f = man(g); return here(g) && !f.m && (P.trial !== g || P.of[g] === 'fast') && M.gang !== g && (M.gang || P.of[g]) && hypot(F.x - f.x, F.z - f.z) < TALK_AT && abs(F.y - (f.y || 0)) < 1.2; }); return g ? { t: 'Prata', go: () => G.W.heat > 0 ? G.note('Skaka av dig polisen först', 3) : talk(g, line(g)) } : null; }

/* ---- what the players bear ---- */
/* a body whose player has another gang than it shows; q collects the figures that bear a mark */
let shown = '{}'; const wear = (b, gang, q) => { const u = b.rider.userData; if ((u.gang || '') !== gang) b.brand(gang); if (gang) q[u.fig || ''] = gang; };
function wears() { const q = {}; for (const p of G.net.players.values()) if (p.B) wear(p.B, of(p), q); wear(B, M.gang, q); Object.assign(G.perk, PERK, BONUS[M.gang]);
  /* the windows of the cars show one picture for each figure, not for each player: where two wear the same figure, the mark is the player's own */ const s = JSON.stringify(q); if (s === shown || crew.value.image.width < 2) return; const old = JSON.parse(shown); shown = s; for (const k in old) q[k] ??= ''; bake(renderer, B, q); }
/* my place in the room tells what I have come to. Back after a reload it gives it back */
let asking = 0, known = null, sent = ''; function share() { const N = G.net; if (!N.on || !N.id) return; const key = 'gang' + N.slot;
  if (known !== N.id) { known = N.id; sent = ''; const d = ev(N.slot); if (d?.id === N.id && !M.gang && !P.trial && !P.told && IDS.every(g => !P.of[g])) { const { id, gang, ...rest } = d; M.gang = gang; Object.assign(P, rest); if (P.trial === 'muren') P.at = Math.round(now()); /* the time away does not count either: from the start */ } }
  const s = JSON.stringify({ id: N.id, gang: M.gang, ...P }); if (s === sent || asking || P.trial === 'muren' && warned === 2) return; asking = 1; const ph = N.get(key)?.phase || 0; N.event(key, ph, ph % 99 + 1, { data: JSON.parse(s) }).then(ok => { asking = 0; if (ok) sent = s; }, () => { asking = 0; }); }

/* a ring of keys for the one who carries them */
function makeKeys() { const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#b9a06a', roughness: .35, metalness: .8 }); m.defines = { ...m.defines, TORR: '' }; const add = (geo, x, y, r) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, 0); o.rotation.z = r; g.add(o); }; add(new THREE.TorusGeometry(.045, .005, 6, 20), 0, 0, 0); for (const [i, l] of [.07, .09, .075, .06].entries()) { const r = (i - 1.5) * .32, k = .045 + l / 2; add(new THREE.BoxGeometry(.012, l, .004), sin(r) * k, -cos(r) * k, r); add(new THREE.BoxGeometry(.03, .016, .004), sin(r) * (.045 + l), -cos(r) * (.045 + l), r); } g.visible = false; return g; }
/* how they stand when nobody talks to them: Vaktmästaren keeps still with his keys, Klockaren looks up at the tower until you are near, Ombudet at the sea */
function pose(dt) { for (const g of IDS) { const f = man(g), q = GANGS[g]; if (!here(g) || f.m || f.asleep) continue; const d = from(f.x, f.z), mine = M.on && f.gest; if (!mine) { f.a += wrap((q.turns && d < 5 ? atan2(G.pl.x - f.x, G.pl.z - f.z) : q.at[2]) - f.a) * (1 - exp(-3 * dt)); } if (f.q) { f.q.nod = g === 'klockarna' && d > 6 ? -.42 : 0; f.q.stand = M.on && mine ? 0 : q.stand; } }
  const f = man('muren'); keys.visible = here('muren') && !f.m && !(M.on && f.gest) && from(f.x, f.z) < 60; if (keys.visible) { const s = sin(f.a), c = cos(f.a), l = -.27, n = .39; keys.position.set(f.x + c * l + s * n, 1.09 * f.h, f.z - s * l + c * n); keys.rotation.set(0, f.a + .5, 0); } }

/* ---- every frame ---- */
/* not before it has begun: a trial may wait for days */ export const busy = () => !!P.trial && P.step !== 'hamta', clockOf = () => P.trial && TRIALS[P.trial].clock() || null, goal = () => P.trial && TRIALS[P.trial].goal?.() || null;
/* where the bag of the trial is: by the door, in the hand, or nowhere */ export const bag = () => P.trial !== 'klockarna' ? '' : P.step === 'bar' ? 'hand' : other() ? '' : 'dorr';
/* who waits for the player, for the arrow. close: only one in this town who has something new to say */
export const call = close => { const l = IDS.filter(g => open(g) && here(g) && (!close || /hej|fast|klar/.test(P.of[g]) && from(man(g).x, man(g).z) < 1500)).sort((a, b) => from(man(a).x, man(a).z) - from(man(b).x, man(b).z))[0]; return l ? [P.of[l] === 'hej' ? GANGS[l].call : GANGS[l].name, [man(l).x, man(l).z], 3] : null; };
export function tick(dt) { if (!G.net) return; clock += dt; { /* the clock of a trial goes on when the game goes from alone to together and back: then now() is another clock. And Muren counts only what is played, not the pause menu */ const t = now(); if (G.net.on !== net) { net = G.net.on; P.at += t - last; } else if (P.trial === 'muren' && t - last > 1000) P.at += t - last; last = t; } const down = G.dead > 0 || G.busted > 0;
  if (dark) { /* it goes dark for a moment, and then the mark is there */ const was = dark; dark += dt; G.F.vx = G.F.vz = 0; blund.classList.add('pa'); if (was < .8 && dark >= .8) { M.gang = joins; for (const g of IDS) P.of[g] = ''; P.trial = P.step = ''; slow = 0; } if (dark > 2.6) { dark = 0; blund.classList.remove('pa'); talk(joins, 'efter'); } }
  /* caught or knocked out: what is lost is said when the player is on his feet again */ if (down) { if (P.trial && !lost) { const n = G.note, g = P.trial; G.note = t => { lost = t; }; TRIALS[g].out(); G.note = n; } } else { if (lost) { G.note(lost, 5); lost = ''; } if (P.trial && !M.on) TRIALS[P.trial].tick(dt); }
  /* the messages */ if (!M.gang && !P.trial && (M.job > 2 || M.step === 'klar')) { wait -= dt; if (wait <= 0 && !M.on && !down && !dark && !G.W.heat && !document.querySelector('#tid.pa')) { const g = IDS.find(g => !P.of[g]); if (g) { if (here(g)) { P.of[g] = 'hej'; wait = AGAIN; message(GANGS[g].sms); } } else if (!P.told && IDS.every(g => P.of[g] === 'nej')) { P.told = 1; message(ALONE); } } }
  /* each of them waits outside until midnight for whoever is out on the trial or has just done it (natt.js sends people home) */ for (const g of IDS) man(g).until = [...G.net.players.values()].some(p => { const d = ev(p.slot); return d?.id === p.id && late(d, g); }) || late(P, g) || dark && joins === g ? 24 : 0;
  pose(dt); IDS.forEach((g, i) => { const f = man(g); show(signs[i], open(g) && here(g) && !M.on && from(f.x, f.z) < 400, f.x, (f.gy || 0) + 1.85 * (f.h || 1), f.z, clock + i); });
  const q = P.trial && !M.on && P.step !== 'sta' && !(P.step === 'kor' && life.cars[P.car] === G.car && from(...SQUARE) > 900) ? goal() : null; show(mark, q, ...q ? [q[1][0], P.trial === 'klockarna' && P.step === 'hamta' ? 2.9 : 1.9, q[1][1]] : [], clock); G.calls = [...IDS.filter(g => open(g) && here(g)).map(g => [man(g).x, man(g).z]), ...q ? [q[1]] : []];
  share(); if ((slow -= dt) > 0) return; slow = .3; wears();
  /* the black cars: no owner comes running after a member, and one that was taken stands there again when nobody is near to see it */ for (const c of life.cars) if (c.waits && !(P.step === 'kor' && c.i === P.car)) { if (M.gang === 'hamnradet') c.robbed = 1; if (!G.net.on && !c.wreck && !c.mine && hypot(c.x - c.o.x, c.z - c.o.z) > 3 && from(c.x, c.z) > 150 && from(c.o.x, c.o.z) > 150) Object.assign(c, c.o, { vx: 0, vz: 0, set: 0 }); } }
