// The second mission: a man on the train wants a taped bag fetched in the town the train is going to and brought to him in the other one.
// Met on the way to Lund: the bag lies in a back yard there, he waits on the platform in Hjärup. Met on the way home: the bag lies by the food shop in Jakriborg, he waits in the yard in Lund.
// resa.js draws him in his seat, here he stands on the platform. uppdrag.js runs the talk. main.js calls tick and goal, game.js asks near about the action button.
import * as THREE from 'three';
import * as KR from './folkkropp.js';
import { M, meet } from './uppdrag.js';
import { host, ride, place, seat, trains, GUEST } from './resa.js';
import { shop } from './butik.js';
import { places } from './land.js';
import { onPath } from './world.js';
import { sheet, pic } from './canv.js';
import { light } from './latt.js';
const { sin, cos, atan2, hypot, PI } = Math, P = new THREE.Vector3();
/* tuning: middle of the wall in the yard in Lund and the way it faces, what he pays, how close one must be to him and to the bag */
const YARD = [3350.25, -3477.88, .024], PAY = 5000, TALK_AT = 2.2, BAG_AT = 1.8, D = .95 /* how far out from the wall the bag lies */;
const own = KR.NAMES.indexOf('hjarup'); host.fig = KR.ON(own) ? own : 9; host.q = Object.assign(KR.state(), { i: 4 }); host.on = true;
/* mot: not taken, bag: fetch it, hem: bring it to him, klar: paid */
export const H = { step: 'mot', first: 'hej' }; let G = null, body, say, crowd = null, no = null, told = null, told2 = 0, fell = 0, yard, bag, stand, plat, track, time = 0, way = -1 /* the way the train went when the deal was made: -1 to Lund, 1 home */, heard = -1 /* the way of the train he is spoken to on */, spot = null /* where the bag lies: x, z, turn */, left = true /* gone from the platform after the deal */;

const YES = ['Jag fixar det.', 'ja'], WHAT = ['Vad är det i väskan?', 'vad'], PAID = ['Vad får jag för det?', 'betalt'], NO = ['Nej tack.', 'nej'];
const TALK = {
  hej: { m: 'Tjena. Du ser ut som en som kan hålla tyst.', go: 'jobb', wide: 1 },
  jobb: { m: 'Det ligger en svart väska med silvertejp på en bakgård i Lund, nära stationen. Hämta den och ta hem den till mig.', pick: [YES, WHAT, PAID, ['Hämta den själv, du.', 'själv']] },
  vad: { m: 'Inget du behöver tänka på. Öppna den inte, bara.', pick: [YES, PAID, NO] },
  betalt: { m: 'Fem tusen. I handen, när jag har väskan.', pick: [YES, WHAT, NO] },
  själv: { m: 'Ha! Modigt. Men jag är inte välkommen på den gatan längre. Fråga inte varför.', pick: [YES, PAID, NO] },
  ja: { m: 'Bra. Jag väntar på perrongen i Hjärup. Ta tåget hem när du har den.', do: 'bag' },
  nej: { m: 'Då har vi aldrig pratat. Jag sitter här om du ångrar dig.', do: 'mot' },
  igen: { m: 'Har du ångrat dig?', pick: [YES, WHAT, PAID, NO], wide: 1 },
  fast: { m: 'Jag hörde att det gick snett. Väskan ligger på bakgården igen. Ett försök till?', pick: [YES, PAID, NO], wide: 1 },
  hem: { m: 'Där är du ju. Har du väskan?', pick: [['Här är den.', 'tack'], ['Pengarna först.', 'först'], ['Vad är det i den, egentligen?', 'kika']], wide: 1 },
  först: { m: 'Du lär dig. Här, räkna själv.', pick: [['Det stämmer.', 'tack'], ['Det fattas en hundralapp.', 'hundra']] },
  hundra: { m: 'Lägg av. Det fattas ingenting. Hit med väskan.', pick: [['Jag skojade bara.', 'tack'], ['Värt ett försök.', 'tack']] },
  kika: { m: 'Du öppnade den väl inte?', pick: [['Nej, jag lovar.', 'tack'], ['Jag kanske kikade lite.', 'tvätt']] },
  tvätt: { m: 'Då vet du att det är min tvätt. Det säger du inte till någon.', go: 'tack' },
  tack: { m: 'Snyggt jobbat. Fem tusen, som vi sa. Vi hörs.', do: 'klar' },
};
/* his place right now: in the seat by the window, or on the platform */
/* his lines for the train he is met on */
const lines = w => { heard = w; TALK.jobb.m = w < 0 ? 'Det ligger en svart väska med silvertejp på en bakgård i Lund, nära stationen. Hämta den och ta hem den till mig.' : 'Det ligger en svart väska med silvertejp vid Matöppet i Jakriborg, bredvid dörren. Hämta den och ta den till mig i Lund.';
  TALK.ja.m = w < 0 ? 'Bra. Jag kliver av i Lund, men sen väntar jag på perrongen i Hjärup. Ta tåget hem när du har den.' : 'Bra. Jag kliver av i Hjärup, men sen väntar jag på bakgården vid stationen i Lund. Ta tåget dit när du har den.';
  TALK.fast.m = `Jag hörde att det gick snett. Väskan ligger ${w < 0 ? 'på bakgården i Lund' : 'vid Matöppet'} igen. Ett försök till?`; };
/* the deal is made: where the bag lies and where he waits */
const deal = w => { way = w; const a = YARD[2], d = shop.door; stand = w < 0 ? plat : { x: YARD[0] + sin(a) * 1.5 + cos(a) * 1.3, y: 0, z: YARD[1] + cos(a) * 1.5 - sin(a) * 1.3, a };
  spot = w < 0 || !d ? [YARD[0] + sin(a) * D, YARD[1] + cos(a) * D, a] : /* by the wall of the food shop, beside its door */ [d.x + sin(d.a) * .45 + cos(d.a) * 2.6, d.z + cos(d.a) * .45 - sin(d.a) * 2.6, d.a]; };
const act = { name: 'Mannen på tåget', man: host, talk: TALK, at: () => H.step === 'hem' ? { ...stand, d: 1.55, side: 1 } : { x: host.x, y: host.y, z: host.z, a: host.a, d: Math.abs(GUEST.other.f - GUEST.seat.f), side: -Math.sign(GUEST.seat.l), sit: 1 },
  end(to) { host.gest = 0; if (to === 'mot') { no = ride.t; H.first = 'igen'; } else if (to === 'klar') { G.loot += PAY; left = false; G.note(`Uppdraget klart. Du fick ${PAY} kr`, 5); } else { H.first = 'fast'; told2 = 0; deal(heard); host.stay = ride.t; G.note(way < 0 ? 'Uppdrag: hämta väskan på bakgården i Lund' : 'Uppdrag: hämta väskan vid Matöppet i Jakriborg', 5); } H.step = to; host.on = to === 'mot'; } };

/* the bag lies along x, its handle up */
function makeBag() { const g = new THREE.Group(), map = pic('vaska') && sheet('vaska', 512, 256), m = new THREE.MeshStandardMaterial({ map, color: map ? '#fff' : '#17181a', roughness: .85 }), R = .16, L = .62, tube = new THREE.CylinderGeometry(R, R, L, light ? 12 : 20, 1, true).rotateZ(PI / 2), p = tube.attributes.position, u = tube.attributes.uv;
  /* the side picture laid on from the front and the back; the lower 64 % of it is the bag, the rest the handle */ for (let i = 0; i < p.count; i++) u.setXY(i, (.03 + .94 * (p.getX(i) / L + .5)) * .6875, .03 + .6 * (p.getY(i) / R / 2 + .5)); const o = [new THREE.Mesh(tube, m)];
  for (const s of [-1, 1]) { const c = new THREE.CircleGeometry(R, light ? 12 : 20), q = c.attributes.position, v = c.attributes.uv; for (let i = 0; i < q.count; i++) v.setXY(i, .6875 + .3125 * (.5 + q.getX(i) / R * .46), .35 + q.getY(i) / R * .31); const e = new THREE.Mesh(c, m); e.position.x = s * L / 2; e.rotation.y = s * PI / 2; o.push(e); }
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.TorusGeometry(.13, .013, 6, light ? 8 : 14, PI), new THREE.MeshStandardMaterial({ color: '#17181a', roughness: .9 })); h.scale.y = 1.25; h.position.set(0, R * .8, s * .035); h.rotation.x = -s * .2; o.push(h); }
  for (const q of o) { q.castShadow = true; /* no snow on it */ (q.material.defines ||= {}).TORR = ''; g.add(q); } return g; }
function makeYard(scene) { const g = new THREE.Group(), box = (w, h, d, x, y, z, color) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshStandardMaterial({ color, roughness: .9 })); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); };
  g.position.set(YARD[0], 0, YARD[1]); g.rotation.y = YARD[2]; const W = 6.4, h = W * 534 / 1024, map = pic('gard_vagg') && sheet('gard_vagg', 1024, 534); if (map) { /* the lamp over the door glows by itself at night */ const w = new THREE.Mesh(new THREE.PlaneGeometry(W, h), new THREE.MeshStandardMaterial({ map, emissiveMap: map, emissive: '#fff', emissiveIntensity: .35, roughness: .9 })); w.position.set(0, h / 2, .1); w.receiveShadow = true; g.add(w); box(W + .1, h + .05, .08, 0, h / 2, .05, '#4a2f29'); }
  box(1.5, .14, .62, 0, .07, .42, '#8b877f'); scene.add(g); return g; }

/* G, the scene, the town (for the platform), say = a bubble over somebody's head, body = the player's figure */
export function link(o) { ({ G, say, body } = o); yard = makeYard(o.scene); bag = makeBag(); o.scene.add(bag); crowd = KR.crowd(o.scene, 1, [host.fig]);
  /* on the platform where the trains from Lund stop, a few steps from the edge, facing the track */ const t = trains.find(t => t.k === 'paga' && t.dir > 0), [X, Z] = onPath(t.p, t.stop[0]), [x, z, a] = o.W.furn.filter(e => e[3] < 0).reduce((b, e) => hypot(e[0] - X, e[1] - Z) < hypot(b[0] - X, b[1] - Z) ? e : b);
  plat = { x: x + sin(a) * 4, y: -3.4, z: z + cos(a) * 4, a: atan2(-cos(a), sin(a)) }; deal(-1); const e = o.W.furn.filter(e => e[3] > 0); track = e[e.length >> 1]; }
const bagAt = () => spot, close = (F, x, z, y, r) => hypot(F.x - x, F.z - z) < r && Math.abs(F.y - y) < 1.2;
/* the action button: talk to him, take the bag */
export function near(F) { if (!G || M.on || shop.on) return null;
  if (H.step === 'mot') { const p = place(F); if (!p || p.i !== GUEST.car || ride.sit && (ride.sit.up || no === p.t) || hypot(F.x - host.x, F.z - host.z) > TALK_AT) return null; return { t: 'Prata', go: () => { if (ride.sit?.s !== GUEST.other) seat(GUEST.car, GUEST.other); lines(p.t.dir); meet(act, H.first); } }; }
  if (H.step === 'bag') { const [x, z] = bagAt(); return close(F, x, z, 0, BAG_AT) ? { t: 'Ta väskan', go: () => { H.step = 'hem'; G.note(way < 0 ? 'Ta väskan till perrongen i Hjärup' : 'Ta väskan till mannen på bakgården i Lund', 5); } } : null; }
  return H.step === 'hem' && close(F, stand.x, stand.z, stand.y, 2.4) ? { t: 'Prata', go: () => { Object.assign(F, { x: stand.x + sin(stand.a) * 1.55, z: stand.z + cos(stand.a) * 1.55, a: stand.a + PI, vx: 0, vz: 0 }); meet(act, 'hem'); } } : null; }

export function tick(dt) { if (!G) return; const F = G.F, foot = G.mode === 'foot', pl = G.pl; time += dt;
  /* caught or knocked out with the job on: back to the man */ if (G.dead > 0 || G.busted > 0) { if (H.step === 'bag' || H.step === 'hem') { H.step = 'mot'; host.on = true; no = null; fell = 1; } } else if (fell) { fell = 0; G.note('Väskan är borta. Prata med mannen på tåget igen', 5); }
  /* he calls out once on every ride */ if (!ride.t) told = no = host.stay = null; else if (H.step === 'mot' && told !== ride.t && ride.t.v > 3 && hypot(F.x - host.x, F.z - host.z) < 9 && host.x) { told = ride.t; say(host, 'Psst! Du. Kom hit ett tag.', 1); }
  if (H.step === 'bag' && !told2 && foot && !ride.t && hypot(pl.x - spot[0], pl.z - spot[1]) < 25) { told2 = 1; G.note(way < 0 ? 'Väskan ligger vid dörren på bakgården' : 'Väskan ligger vid väggen bredvid Matöppets dörr', 4); }
  yard.visible = hypot(pl.x - YARD[0], pl.z - YARD[1]) < 400; const held = H.step === 'hem' && foot; bag.visible = held ? body.visible && !F.sit : H.step === 'klar' ? !left : H.step !== 'hem' && hypot(pl.x - spot[0], pl.z - spot[1]) < 400;
  if (held) { /* hangs from the right hand, a little out from the leg */ const a = F.a, h = body.userData.hand; body.updateMatrixWorld(); h ? h.getWorldPosition(P) : P.set(F.x - cos(a) * .25, F.y + .8, F.z + sin(a) * .25); bag.position.set(P.x - cos(a) * .07, P.y - .36, P.z + sin(a) * .07); bag.rotation.set(0, a + PI / 2, 0); } else if (H.step === 'klar') { /* at his feet */ bag.position.set(stand.x + cos(stand.a) * .5, stand.y + .16, stand.z - sin(stand.a) * .5); bag.rotation.set(0, stand.a + PI / 2, 0); } else { const [x, z, a] = spot; bag.position.set(x, .16, z); bag.rotation.set(0, a, 0); }
  crowd.begin(); if (H.step === 'hem' || !left) { const d = hypot(pl.x - stand.x, pl.z - stand.z); if (H.step !== 'hem' && d > 40) left = true; if (d < KR.RANGE) { const q = host.q; Object.assign(q, { x: stand.x, y: stand.y, z: stand.z, a: stand.a, floor: stand.y, now: time, sit: 0, v: 0, act: host.gest || 0, look: 0 }); Object.assign(host, stand); KR.settle(q, dt); crowd.add(host.fig, q, d, dt); } } else host.q.act = host.gest || 0; crowd.end(); }

/* for the arrow, like goal in uppdrag.js: nothing until the first mission is done, except aboard, where he sits */
export const goal = () => { if (!G) return null; const pl = G.pl, lund = hypot(pl.x - places.Lund[0], pl.z - places.Lund[1]) < 2500;
  if (H.step === 'mot') return ride.t && host.x && no !== ride.t ? ['Mannen på tåget', [host.x, host.z], 1.5] : M.step === 'klar' && !lund ? ['Tåget till Lund', track, 6] : null;
  if (H.step === 'bag') return ['Väskan', [spot[0], spot[1]], 1.5]; if (H.step !== 'hem') return null; if (way < 0) return lund && !ride.t ? ['Tåget hem', [3206, -3474], 8] : ['Perrongen i Hjärup', [stand.x, stand.z], 2.5];
  return lund || ride.t ? ['Bakgården i Lund', [stand.x, stand.z], 2.5] : ['Tåget till Lund', track, 6]; };
/* for the tests */ export const man = () => host.q, at = () => stand, lies = () => spot;
