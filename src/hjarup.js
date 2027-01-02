// The second mission: a man on the train, whichever way it goes, hands over a taped bag that is to be left at a back door in Lund, near the station.
// resa.js draws him in his seat. uppdrag.js runs the talk. main.js calls tick and goal, game.js asks near about the action button.
import * as THREE from 'three';
import * as KR from './folkkropp.js';
import { M, meet, busy as works, goal as job } from './uppdrag.js'; import * as Jobs from './jobs.js'; import * as Gang from './gang.js';
import { host, ride, place, seat, GUEST } from './resa.js';
import { shop } from './butik.js';
import { places } from './land.js';
import { sheet, pic } from './canv.js';
import { light } from './latt.js';
import { sign, show } from './ikon.js';
const { sin, cos, hypot, PI } = Math;
/* tuning: middle of the door in Lund and the way it faces, what the job pays, how close one must be to him and to the door */
const YARD = [3350.25, -3477.88, .024], PAY = 5000, TALK_AT = 2.2, DOOR_AT = 2;
const own = KR.NAMES.indexOf('hjarup'); host.fig = KR.ON(own) ? own : 9; host.q = Object.assign(KR.state(), { i: 4 }); host.on = true;
/* mot: not taken, hem: the bag is carried to the door, klar: left there and paid */
export const H = { step: 'mot', first: 'hej' }; let G = null, mark, clock = 0, body, say, no = null, told = null, told2 = 0, fell = 0, yard, bag, track, left = true /* the bag is gone from the step */;

const YES = ['Jag fixar det.', 'ja'], WHAT = ['Vad är det i väskan?', 'vad'], PAID = ['Vad får jag för det?', 'betalt'], NO = ['Nej tack.', 'nej'];
const TALK = {
  hej: { m: 'Tjena. Du ser ut som en som kan hålla tyst.', go: 'jobb', wide: 1 },
  jobb: { m: '', pick: [YES, WHAT, PAID, ['Lämna den själv, du.', 'själv']] },
  vad: { m: 'Inget du behöver tänka på. Öppna den inte, bara.', pick: [YES, PAID, NO] },
  betalt: { m: 'Fem tusen. Kuvertet ligger innanför dörren. Knacka, så får du det.', pick: [YES, WHAT, NO] },
  själv: { m: 'Ha! Modigt. Men jag är inte välkommen på den gatan längre. Fråga inte varför.', pick: [YES, PAID, NO] },
  ja: { m: '', do: 'hem' },
  nej: { m: 'Då har vi aldrig pratat. Jag sitter här om du ångrar dig.', do: 'mot' },
  igen: { m: 'Har du ångrat dig?', pick: [YES, WHAT, PAID, NO], wide: 1 },
  fast: { m: 'Jag hörde att det gick snett. Men jag har en väska till. Ett försök till?', pick: [YES, WHAT, PAID, NO], wide: 1 },
};
/* his lines for the train he is met on: the bag always goes to Lund */
const lines = w => { TALK.jobb.m = 'Jag har en svart väska med silvertejp här. Den ska till en bakgård i Lund, nära stationen. ' + (w < 0 ? 'Lämna den vid dörren där när vi är framme.' : 'Åk in till Lund sen och lämna den vid dörren där.');
  TALK.ja.m = 'Bra. Här har du den. ' + (w < 0 ? '' : 'Åk in till Lund sen. ') + 'Det är dörren med lampan över, på bakgården vid stationen. Knacka och lämna väskan.'; };
/* he sits by the window */
const act = { name: 'Mannen på tåget', man: host, talk: TALK, at: () => ({ x: host.x, y: host.y, z: host.z, a: host.a, d: Math.abs(GUEST.other.f - GUEST.seat.f), side: -Math.sign(GUEST.seat.l), sit: 1 }),
  end(to) { host.gest = 0; if (to === 'mot') { no = ride.t; H.first = 'igen'; } else { H.first = 'fast'; told2 = 0; /* he keeps his seat to the end of this ride */ host.stay = ride.t; G.note('Uppdrag: lämna väskan på bakgården i Lund', 5); } H.step = to; host.on = to === 'mot'; } };

/* the bag lies along x, its handle up */
function makeBag() { const g = new THREE.Group(), map = pic('vaska') && sheet('vaska', 512, 256), m = new THREE.MeshStandardMaterial({ map, color: map ? '#fff' : '#17181a', roughness: .85 }), R = .16, L = .62, tube = new THREE.CylinderGeometry(R, R, L, light ? 12 : 20, 1, true).rotateZ(PI / 2), p = tube.attributes.position, u = tube.attributes.uv;
  /* the side picture laid on from the front and the back; the lower 64 % of it is the bag, the rest the handle */ for (let i = 0; i < p.count; i++) u.setXY(i, (.03 + .94 * (p.getX(i) / L + .5)) * .6875, .03 + .6 * (p.getY(i) / R / 2 + .5)); const o = [new THREE.Mesh(tube, m)];
  for (const s of [-1, 1]) { const c = new THREE.CircleGeometry(R, light ? 12 : 20), q = c.attributes.position, v = c.attributes.uv; for (let i = 0; i < q.count; i++) v.setXY(i, .6875 + .3125 * (.5 + q.getX(i) / R * .46), .35 + q.getY(i) / R * .31); const e = new THREE.Mesh(c, m); e.position.x = s * L / 2; e.rotation.y = s * PI / 2; o.push(e); }
  for (const s of [-1, 1]) { const h = new THREE.Mesh(new THREE.TorusGeometry(.13, .013, 6, light ? 8 : 14, PI), new THREE.MeshStandardMaterial({ color: '#17181a', roughness: .9 })); h.scale.y = 1.25; h.position.set(0, R * .8, s * .035); h.rotation.x = -s * .2; o.push(h); }
  for (const q of o) { q.castShadow = true; /* no snow on it */ (q.material.defines ||= {}).TORR = ''; g.add(q); } return g; }
/* the back door in Lund, built on the wall of the house there, between two of its windows: frame, door with panels and a lit pane, a lamp, a small roof and a stone step */
function makeDoor(scene) { const g = new THREE.Group(), mat = (color, o) => { const m = new THREE.MeshStandardMaterial({ color, roughness: .85, ...o }); /* no snow on it */ m.defines = { TORR: '' }; return m; }, box = (w, h, d, x, y, z, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = b.receiveShadow = true; g.add(b); return b; };
  g.position.set(YARD[0], 0, YARD[1]); g.rotation.y = YARD[2]; const trim = mat('#ece6d6'), leaf = mat('#25463a', { roughness: .6 }), panel = mat('#2e5748', { roughness: .6 }), iron = mat('#1b1c1e', { roughness: .5, metalness: .6 }), glow = mat('#ffd9a0', { emissive: '#ffb45e', emissiveIntensity: 1.6, roughness: .4 });
  /* frame */ for (const s of [-1, 1]) box(.13, 2.2, .16, s * .565, 1.24, .08, trim); box(1.26, .15, .16, 0, 2.415, .08, trim);
  /* leaf, two panels, a pane, handle and letter slot */ box(1, 2.2, .06, 0, 1.24, .07, leaf); box(.72, .5, .03, 0, .55, .11, panel); box(.72, .62, .03, 0, 1.2, .11, panel); box(.6, .34, .02, 0, 1.86, .105, glow); box(.04, .16, .06, .39, 1.12, .13, iron); box(.26, .04, .02, 0, .93, .13, iron);
  /* lamp */ box(.05, .05, .24, 0, 2.8, .12, iron); box(.16, .2, .16, 0, 2.7, .28, glow); box(.2, .03, .2, 0, 2.815, .28, iron);
  /* a small roof over it on two iron brackets, and the step */ box(1.56, .07, .7, 0, 2.98, .34, new THREE.MeshStandardMaterial({ color: '#3a3d40', roughness: .9 })).rotation.x = .2; for (const s of [-1, 1]) box(.05, .05, .66, s * .7, 2.72, .31, iron).rotation.x = -.57; box(1.5, .14, .62, 0, .07, .42, new THREE.MeshStandardMaterial({ color: '#8b877f', roughness: .9 })); scene.add(g); return g; }

/* G, the scene, the town (for the platform), say = a bubble over somebody's head, body = the player's figure */
export function link(o) { ({ G, say, body } = o); Jobs.link(o); Gang.link({ ...o, yard: YARD, other: () => H.step === 'hem' }); yard = makeDoor(o.scene); bag = makeBag(); mark = sign(o.scene); /* the same sign for the man on the square */ M.mark = sign(o.scene); o.scene.add(bag); /* the platform in Hjärup where the trains to Lund stop, for the arrow */ const e = o.W.furn.filter(e => e[3] > 0); track = e[e.length >> 1]; }
const close = (F, x, z, y, r) => hypot(F.x - x, F.z - z) < r && Math.abs(F.y - y) < 1.2;
/* the action button: talk to him, leave the bag at the door */
export function near(F) { const q = G && (Jobs.near(F) || Gang.near(F)); if (q) return q; if (!G || M.on || shop.on) return null;
  if (H.step === 'mot') { const p = place(F); /* not while he lies on the floor: he gets up and the offer stands */ if (!p || host.down || p.i !== GUEST.car || ride.sit && (ride.sit.up || no === p.t) || hypot(F.x - host.x, F.z - host.z) > TALK_AT) return null; return { t: 'Prata', go: () => { if (ride.sit?.s !== GUEST.other) seat(GUEST.car, GUEST.other); lines(p.t.dir); meet(act, H.first); } }; }
  return H.step === 'hem' && !ride.t && close(F, YARD[0], YARD[1], 0, DOOR_AT) ? { t: 'Lämna väskan', go: () => { H.step = 'klar'; left = false; G.loot += PAY; G.note(`Väskan lämnad. Du fick ${PAY} kr`, 5); } } : null; }

export function tick(dt) { if (!G) return; Gang.tick(dt); Jobs.tick(Gang.clockOf()); clock += dt; /* a job to give: his sign, while his train is drawn */ show(mark, H.step === 'mot' && !M.on && host.on && host.seen-- > 0, host.x, host.y + .95, host.z, clock); const F = G.F, foot = G.mode === 'foot', pl = G.pl, d = hypot(pl.x - YARD[0], pl.z - YARD[1]);
  /* caught or knocked out with the bag: back to the man */ if (G.dead > 0 || G.busted > 0) { if (H.step === 'hem') { H.step = 'mot'; host.on = true; no = null; fell = 1; } } else if (fell) { fell = 0; G.note('Väskan är borta. Prata med mannen på tåget igen', 5); }
  /* he calls out once on every ride */ if (!ride.t) told = no = host.stay = null; else if (H.step === 'mot' && told !== ride.t && ride.t.v > 3 && hypot(F.x - host.x, F.z - host.z) < 9 && host.x) { told = ride.t; say(host, 'Psst! Du. Kom hit ett tag.', 1); }
  if (H.step === 'hem' && !told2 && foot && !ride.t && d < 25) { told2 = 1; G.note('Knacka på dörren med lampan över', 4); }
  yard.visible = d < 400; if (H.step === 'klar' && d > 40) left = true; const held = (H.step === 'hem' || Gang.bag() === 'hand') && foot; bag.visible = held ? body.visible && !F.sit : H.step === 'klar' && !left || Gang.bag() === 'dorr';
  if (held) Jobs.hang(bag, .36);
  else if (bag.visible) { /* on the step by the door */ const a = YARD[2]; bag.position.set(YARD[0] + sin(a) * .42 + cos(a) * .3, .3, YARD[1] + cos(a) * .42 - sin(a) * .3); bag.rotation.set(0, a, 0); }
  host.q.act = host.gest || 0; }

/* something goes on that the arrow must not leave for a shelter (main.js) */ export const busy = () => works() || H.step === 'hem' || Gang.busy();
/* for the arrow, before goal in uppdrag.js: the player's own trial, then the job they all have, then the bag, then somebody in this town who has something to say. After that the man on the square, and when he has nothing either the others and the way to the train, which waits for the first job to be done. Aboard: where the man with the bag sits */
export const goal = () => { if (!G) return null; const own = Gang.goal(); if (works() && !Gang.clockOf() && Jobs.clock()) return null; /* the arrow goes with the clock that runs */ if (own || works()) return own; const pl = G.pl, lund = hypot(pl.x - places.Lund[0], pl.z - places.Lund[1]) < 2500, ask = H.step === 'mot';
  if (H.step === 'hem') return lund || ride.t ? ['Bakgården i Lund', [YARD[0], YARD[1]], 2.5] : ['Tåget till Lund', track, 6]; if (ask && ride.t && host.x && no !== ride.t) return ['Mannen på tåget', [host.x, host.z], 1.5];
  return Gang.call(1) || (job() ? null : Gang.call() || (ask && M.job > 1 && !lund && !ride.t ? ['Tåget till Lund', track, 6] : null)); };
/* for the tests */ export const man = () => host.q, at = () => ({ x: YARD[0], z: YARD[1], a: YARD[2] }); export { Gang }; export { MARKS } from './tatuering.js';
