// The missions: a shady man on the square and the jobs he gives, one after another. Here are the talk, the sharing with friends and the first job: a robbery, and shaking off the police by getting to Lund. Jobs 2 to 4 are in jobs.js.
// main.js calls tick (before the physics), film (the camera during the talk) and goal (what the arrow points at).
import { rob } from './kunder.js';
import { shop, out } from './butik.js';
import { places } from './land.js';
import { cheat } from './cheat.js';
import { talk, hush } from './mun.js';
import { ride } from './resa.js';
import { show } from './ikon.js';
import clip from './film/uppdrag1.mp4';
const { sin, cos, tan, atan, atan2, hypot, min, max, PI } = Math;
/* tuning: where he stands and looks, how close you come before he speaks (m), how fast you may pass (m/s), how far off before he speaks again */
export const MAN = { x: -5, z: 6, a: 1.89 }; const NEAR = { foot: 3, bike: 3.6, car: 5 }, FAST = 9, AWAY = 8, APART = 1.55, LUND = places.Lund, TOWN = 2000, OUT = 700 /* this far from the shop the village is left */; /* m from the middle: further out it is still fields */
/* what is said. m = the man, d = the player; go = next line; pick = [answer, next line]; do = what it leads to */
const NO = ['Inte nu.', 'nej'], POL = ['Och polisen då?', 'polis'];
const TALK = {
  hej: { m: 'Kom, jag har en sak att berätta.', go: 'jobb', wide: 1 },
  jobb: { m: 'Matöppet. Kassan är full och det finns ingen vakt. Jag vill att du rånar den. Är du med?', pick: [['Jag är med.', 'ja'], ['Vad får jag för det?', 'lön'], NO, ['Råna den själv, du.', 'kaxig']] },
  kaxig: { m: 'Ha! Stor i käften. Det gillar jag. Men mig känner de igen, dig har ingen sett förut.', pick: [['Då kör vi.', 'ja'], ['Vad får jag för det?', 'lön'], NO] },
  lön: { m: 'Du behåller varenda krona. Jag vill bara se om du går att lita på.', pick: [['Då kör vi.', 'ja'], POL, NO] },
  polis: { m: 'De kommer, var säker på det. Ta tåget eller en bil till Lund. Där hittar de dig aldrig.', pick: [['Då kör vi.', 'ja'], ['Vad får jag för det?', 'lön'], NO] },
  ja: { m: 'Bra. Gå fram till kassan i Matöppet och ta pengarna. Stick sen, fort.', do: 'ran' },
  nej: { m: 'Som du vill. Du vet var jag står.', do: 'mot' },
  igen: { m: 'Där är du ju. Har du ändrat dig?', pick: [['Jag är med.', 'ja'], ['Vad får jag för det?', 'lön'], NO], wide: 1 },
  fast: { m: 'Det där gick ju inte så bra. Vill du försöka igen?', pick: [['Jag försöker igen.', 'ja'], POL, NO], wide: 1 },
};
/* the jobs in order. talk = his lines, first = the step that begins when the player says yes, pass = what he says to somebody who comes by with the job undone, pay, won = the note when it is done; tick(dt, I) and goal() as for the missions; on[step] = what has to happen as that step begins, whoever brought it about */
export const JOBS = [{ talk: TALK, first: 'ran', pay: 0, pass: { ran: 'Matöppet, sa jag. Skynda dig!', lund: 'Stå inte här! Stick till Lund!' }, won: 'Du är i Lund. Men polisen letar fortfarande efter dig', news: { ran: 'Uppdrag: råna Matöppet', lund: 'Matöppet är rånat. Ta dig till Lund' }, on: { ran: () => { rob.wait = 0; sum = rob.n; } },
  tick(dt) { const pl = G.pl, W = G.W; if (M.step === 'ran' && rob.n > sum) { M.step = 'lund'; done = 4; /* the alarm has gone: the first car is sent at once */ W.call = 0; } stars();
    if (M.step === 'lund') { if (done > 0 && (done -= dt) <= 0) G.note('Skaka av dig polisen: ta tåget eller kör till Lund', 5); if (!shop.on && hypot(pl.x - LUND[0], pl.z - LUND[1]) < TOWN) { away = 0; tail = 1; win(); } } },
  goal: () => M.step === 'lund' ? ['Lund', LUND, 25] : shop.on ? ['Kassan', out(2.75, -3.2), 1.5] : ['Matöppet', [shop.door.x, shop.door.z], 3] }];
/* whom the player talks to: name, lines, man (a body that can talk, or nobody), at() = where he is right now, which way he faces, how far off the player is (d), and the side the camera stands on; end(what the last line leads to) */
const at = () => ({ ...MAN, y: 0, d: APART, side: 1 }); let act = null;
/* job: which one he gives or has given. gang: the id of the player's own gang, '' = none (gang.js). The rest is what a job needs and a friend must know: at = since when a clock runs (G.net.now()), n = how far, car = which car, who = who carries it */
let G, life, man, drop; export const M = { job: 1, step: 'mot', first: 'hej', on: false, gang: '', at: 0, n: 0, car: -1, who: '' }; /* his first line is a real film: at which second he says each word */ const SAID = [5.7, 6.05, 6.22, 6.4, 6.55, 6.82, 6.98]; let reel = null, node, who, text, t = 0, shot = 0, sel = 0, done = 0, near = 0, sum = 0, fell = 0, away = 0 /* on the way to Lund: the stars may fall */, tail = 0 /* the last star, held for the rest of the train ride */;

const css = document.createElement('style'); css.textContent = `[data-film]>:not(canvas:not(#map),#film,#paus,#osm){visibility:hidden!important}[data-film]>#osm{z-index:9}#film{position:fixed;inset:0;z-index:8;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;touch-action:manipulation;cursor:pointer;padding:0 max(16px,env(safe-area-inset-left)) calc(30px + env(safe-area-inset-bottom));text-align:center;background:linear-gradient(#000 0 7%,#0000 7.2% 55%,#000c)}#film[hidden]{display:none}#film video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000;z-index:-1}#film p{margin:0;max-width:760px;font-size:clamp(17px,2.4vw,24px);font-weight:700;line-height:1.35;text-shadow:0 2px 6px #000}#film p b{color:#ffc93c}#film div{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:14px}#film div:empty{display:none}#film button{min-height:48px;padding:0 18px;border:3px solid #0000;border-radius:16px;background:#fffdf6;color:#23282b;font:700 16px system-ui,sans-serif;touch-action:manipulation}#film button.nu{border-color:#ffb52e}#film i{font-style:normal;background:#23282b;color:#fff;border-radius:6px;padding:1px 8px;margin-right:9px}@media(pointer:coarse){#film i{display:none}}`;
const box = document.createElement('div'), line = document.createElement('p'), row = document.createElement('div'); box.id = 'film'; box.hidden = true; box.append(line, row); document.head.append(css); document.body.append(box);
/* o: G, life, and drop, which lets go of every key and finger */
export const link = o => { ({ G, life, drop } = o); man = life.folk.find(f => f.skum); for (const j of JOBS) Object.assign(j, { name: 'Skum typ', man, at }); };

const paint = () => [...row.children].forEach((b, i) => b.classList.toggle('nu', i === sel));
function speak(w, s, picks = []) { who = w; text = s; t = 0; w === 'm' ? talk(act.man, s) : hush(act.man); sel = 0; shot++; line.innerHTML = `<b>${w === 'm' ? act.name : 'Du'}:</b> `; line.append(s); row.replaceChildren(...picks.map(([a, to], i) => { const b = document.createElement('button'), k = document.createElement('i'); k.textContent = i + 1; b.append(k, a); b.onclick = e => { e.stopPropagation(); answer(a, to); }; return b; })); paint(); }
/* a question already put to this man is not offered again, in this talk or a later one; yes and no always are */
const say = k => { node = act.talk[k]; const asked = act.asked ||= new Set(); asked.add(k); speak('m', node.m, node.pick && node.pick.filter(q => !(asked.has(q[1]) && act.talk[q[1]].pick))); };
/* a moment's pause first, so that a tap meant for the last line does not choose for you */
const answer = (a, to) => { if (t < .35) return; node = { go: to }; speak('d', a); };
const next = () => { if (t < .35 || node.pick) return; cut(); if (node.go) say(node.go); else end(node.do); };
box.onclick = next;
addEventListener('keydown', e => { if (!M.on || !document.getElementById('paus').hidden || e.code === 'Escape' || e.code === 'KeyP') return; e.stopImmediatePropagation(); e.preventDefault(); if (e.repeat) return; const n = row.children.length, k = +(e.code.match(/^(?:Digit|Numpad)([1-9])$/) || [])[1]; if (n && k && k <= n) row.children[k - 1].click(); else if (n && /^(Arrow(Left|Up)|Key[AW])$/.test(e.code)) { sel = (sel + n - 1) % n; paint(); } else if (n && /^(Arrow(Right|Down)|Key[SD])$/.test(e.code)) { sel = (sel + 1) % n; paint(); } else if (/^(Enter|Space|KeyE)$/.test(e.code)) n ? row.children[sel].click() : next(); }, true);

/* the film lies over the game until it ends or is skipped; if the browser cannot play it, the talk in the game goes on as usual */
function roll() { const v = document.createElement('video'), url = URL.createObjectURL(new Blob([clip], { type: 'video/mp4' })), words = node.m.split(' '), said = line.lastChild; v.muted = v.playsInline = true; v.src = url; said.data = ''; line.hidden = true;
  const step = () => { if (reel !== v) return; if (!document.getElementById('paus').hidden) v.pause(); const n = SAID.filter(s => v.currentTime >= s).length; said.data = words.slice(0, n).join(' '); line.hidden = !n; requestAnimationFrame(step); };
  reel = v; v.onended = next; v.onerror = cut; box.prepend(v); v.play().catch(e => e.name === 'NotAllowedError' && cut()); step(); }
function cut() { if (!reel) return; const v = reel; reel = null; v.pause(); URL.revokeObjectURL(v.src); v.remove(); line.hidden = false; line.lastChild.data = text; talk(act.man, text); }
function open() { M.on = true; box.hidden = false; document.body.dataset.film = 1; G.armed = false; drop(); if (document.pointerLockElement) document.exitPointerLock(); }
/* a talk with somebody else than the man on the square, from line k */
export const meet = (a, k) => { open(); act = a; say(k); };
function begin() { const c = G.car; if (c) c.vx = c.vz = c.r = c.u = c.v = 0; G.me.v = G.mode === 'bike' ? 0 : G.me.v; if (G.mode !== 'foot') G.act(); if (G.mode !== 'foot') return; open(); for (const f of life.folk) if (f.m === 'chase') life.mood(f, 'mad', 1); act = job(); Object.assign(G.F, { x: MAN.x + sin(MAN.a) * APART, z: MAN.z + cos(MAN.a) * APART, a: MAN.a + PI, vx: 0, vz: 0 }); say(M.first); if (M.first === 'hej' && M.job === 1) roll(); }
function end(to) { M.on = false; box.hidden = true; delete document.body.dataset.film; hush(act.man); G.yaw = G.F.a; G.pitch = 0; G.cut = 1; drop(); if (act.end) return act.end(to); man.gest = 0; near = 1; if (to === 'mot') M.first = 'igen'; else go(job().first, job().start?.()); }
const job = () => JOBS[M.job - 1];
/* a job moves on, is done, or has failed: then he has to be asked again */
export const busy = () => M.step !== 'mot' && M.step !== 'klar';
export function go(step, more) { Object.assign(M, more, { step, first: 'fast' }); const j = job(); j.on?.[step]?.(); if (j.news[step]) G.note(j.news[step], 5); }
export function win() { G.loot += job().pay; G.note(job().won, 6); if (M.job < JOBS.length) { M.job++; M.step = 'mot'; M.first = 'hej'; } else M.step = 'klar'; }
export function lose(why) { M.step = 'mot'; M.first = 'fast'; if (why) G.note(why, 5); }

/* the stars of the first mission: all three until the train to Lund rolls, or the village is left by road; then they fall with the way there, down to one.
   Getting off in Lund is not enough: that one is held for the rest of the train ride and shaken off on foot there, by the ordinary rules */
function stars() { const pl = G.pl, W = G.W; if (cheat.calm) return; if (M.step === 'lund') { const o = shop.door || { x: 0, z: 0 }; if (!away && (ride.t ? ride.t.dir < 0 && ride.t.v > 3 : hypot(pl.x - o.x, pl.z - o.z) > OUT)) away = 1;
    W.heat = away ? min(3, max(1, 1 + 2 * (hypot(pl.x - LUND[0], pl.z - LUND[1]) - TOWN) / (hypot(o.x - LUND[0], o.z - LUND[1]) - TOWN))) : 3; } else if (tail) { if (!ride.t || W.heat <= 0) tail = 0; else { W.heat = max(W.heat, 1); W.calm = 0; } } }

export function tick(dt, I) { if (!man) return; share(); /* the sign over his head while he has a job to give, or where the job is to be done */ if (M.mark) { const q = M.on ? null : busy() ? job().mark?.() : M.step === 'mot' && !man.off ? [man.x, (man.y || 0) + 1.85 * (man.h || 1), man.z] : null; show(M.mark, q, ...q || [], performance.now() / 1000); } /* and on the maps (storkarta.js) */ G.spot = busy() && job().mark ? (job().spot || goal()?.[1]) : null;
  if (M.on) { t += dt; I.steer = I.pedal = I.gas = I.brk = I.push = I.jump = I.up = I.down = I.sprint = 0; if (act.man === man) man.a = MAN.a; act.man.gest = who === 'm' && (!act.man.q || act.man.q.said) /* his hands rest when he waits for an answer */ ? 8 : 0; if (reel?.paused && !reel.ended && reel.currentTime) reel.play().catch(cut); if (!node.pick && t > (reel ? 14 : 1.3 + text.length * .06)) next(); /* the stars keep to their rule while one talks */ stars(); return; }
  const pl = G.pl, W = G.W, out_ = G.dead > 0 || G.busted > 0;
  /* caught or knocked out: back to the man */
  if (out_) { away = tail = 0; if (busy() && !job().safe?.()) { lose(); fell = 1; } return; } if (fell && !(G.msgT > 0) /* the gang's own note is read first */) { fell = 0; G.note('Uppdraget misslyckades. Prata med mannen igen', 4); }
  if (busy()) job().tick(dt, I); else stars();
  const d = hypot(pl.x - man.x, pl.z - man.z); if (d > AWAY) near = 0; if (near || shop.on || man.m || man.off || G.mode === 'fall' || G.frozen > 0 || Math.abs(pl.v) > FAST || d > (NEAR[G.mode] || 0) || Math.abs(G.mode === 'foot' ? G.F.y : (G.car || G.me).fy || 0) > .6) return;
  near = 1; if (M.step !== 'mot') life.on.say(man, job().pass[M.step], 1); else if (W.heat > 0) life.on.say(man, 'Inte nu, snuten är efter dig!', 1); else begin(); }

/* three shots: both from the side, over your shoulder, over his. All from the same side of the two, so nobody changes place in the picture */
/* playing together: the job is the room's. Whoever takes it, robs or gets to Lund moves it on for everybody, and one who comes in later finds it where it is (natverk.js events) */
let seen = 0, asking = 0, net = false, last = 0; const pack = () => { const { job, step, at, n, car, who } = M; return JSON.stringify({ job, step, at, n, car, who }); }; let sent = pack();
function news({ job: k = M.job, step: to, ...more }) { if (k === M.job + 1 && busy() || to === 'klar' && M.step !== 'klar' && k === M.job) return win(); /* done by a friend: both are paid */
  if (k !== M.job) { /* comes in later, or was away */ Object.assign(M, more, { job: k, step: to, first: 'hej' }); if (busy()) go(to, more); } else if (to === M.step) Object.assign(M, more); else if (to === 'mot') lose('Uppdraget misslyckades. Prata med mannen igen'); else go(to, more); }
function share() { const N = G.net; if (!N) return; /* a clock that runs goes on when the game goes from alone to together and back: then now() is another clock */ const now = N.now(); if (N.on !== net) { net = N.on; if (M.at) M.at += now - last; } last = now; if (!N.on) return;
  const e = N.get('uppdrag'); if (e && e.phase !== seen) { seen = e.phase; if (e.data?.step) news(e.data); sent = pack(); }
  const to = pack(); if (to !== sent && !asking) { asking = 1; const ph = seen; N.event('uppdrag', ph, ph % 99 + 1, { data: JSON.parse(to) }).then(ok => { asking = 0; if (ok) { seen = ph % 99 + 1; sent = to; } }, () => { asking = 0; }); } }
export function film(cam) { if (!M.on) return; if (act.shoot) return act.shoot(cam, who, t); const A = act.at(), D = A.d, s = sin(A.a), c = cos(A.a), k = min(1, t / 6), wide = who === 'm' && node.wide, at = (f, l, h) => [A.x + s * f + c * l * A.side, A.y + .06 + h, A.z + c * f - s * l * A.side];
  /* seated on the train: lower, closer, and the long shot from across the aisle */ const [from, to, f] = A.sit ? wide ? [at(D / 2 + .5 - k * .3, 1.72, 1.3), at(D / 2 - .1, 0, .86), 56] : who === 'm' ? [at(D + .42 - k * .1, .5, 1.3), at(0, .02, 1.05), 44] : [at(-.42, .5, 1.3), at(D, .02, 1.05), 44]
    : node.back && who === 'm' ? /* the mark on the player's neck and back */ [at(D + 1.45 - k * .2, .62, 1.66), at(D, -.02, 1.32), 36] : wide ? [at(D / 2 + .5 - k * .5, 3.5 - k * .7, 1.45), at(D / 2, 0, 1.3), 44] : who === 'm' ? [at(D + .85 - k * .15, .62, 1.68), at(0, -.05, 1.5), 40] : [at(-.85, .62, 1.7), at(D, -.05, 1.5), 40];
  cam.position.set(...from); cam.lookAt(...to); cam.fov = max(f, 2 * atan(tan((wide ? 24 : 17) * PI / 180) / cam.aspect) * 180 / PI); }
/* for the arrow: [name, place, how close counts as there], or nothing when the missions are over */
export const goal = () => !man || M.step === 'klar' || M.step === 'mot' && man.off /* gone home for the night */ ? null : M.step === 'mot' ? ['Mannen på torget', [man.x, man.z], 3] : job().goal();
