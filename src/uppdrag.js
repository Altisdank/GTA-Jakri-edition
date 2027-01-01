// The missions: a shady man on the square, the robbery he wants done, and shaking off the police by getting to Lund.
// main.js calls tick (before the physics), film (the camera during the talk) and goal (what the arrow points at).
import { rob } from './kunder.js';
import { shop, out } from './butik.js';
import { places } from './land.js';
import { cheat } from './cheat.js';
import { talk, hush } from './mun.js';
import clip from './film/uppdrag1.mp4';
const { sin, cos, tan, atan, atan2, hypot, min, max, PI } = Math;
/* tuning: where he stands and looks, how close you come before he speaks (m), how fast you may pass (m/s), how far off before he speaks again */
export const MAN = { x: -5, z: 6, a: 1.89 }; const NEAR = { foot: 3, bike: 3.6, car: 5 }, FAST = 9, AWAY = 8, APART = 1.55, LUND = places.Lund, TOWN = 2000; /* m from the middle: further out it is still fields */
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
const PASS = { ran: 'Matöppet, sa jag. Skynda dig!', lund: 'Stå inte här! Stick till Lund!', klar: 'Snyggt jobbat. Jag hör av mig.' };
let G, life, man, drop; export const M = { step: 'mot', first: 'hej', on: false }; /* his first line is a real film: at which second he says each word */ const SAID = [5.7, 6.05, 6.22, 6.4, 6.55, 6.82, 6.98]; let reel = null, node, who, text, t = 0, shot = 0, sel = 0, done = 0, near = 0, sum = 0, fell = 0;

const css = document.createElement('style'); css.textContent = `[data-film]>:not(canvas:not(#map),#film,#paus,#osm){visibility:hidden!important}[data-film]>#osm{z-index:9}#film{position:fixed;inset:0;z-index:8;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;touch-action:manipulation;cursor:pointer;padding:0 max(16px,env(safe-area-inset-left)) calc(30px + env(safe-area-inset-bottom));text-align:center;background:linear-gradient(#000 0 7%,#0000 7.2% 55%,#000c)}#film[hidden]{display:none}#film video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain;background:#000;z-index:-1}#film p{margin:0;max-width:760px;font-size:clamp(17px,2.4vw,24px);font-weight:700;line-height:1.35;text-shadow:0 2px 6px #000}#film p b{color:#ffc93c}#film div{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:14px}#film div:empty{display:none}#film button{min-height:48px;padding:0 18px;border:3px solid #0000;border-radius:16px;background:#fffdf6;color:#23282b;font:700 16px system-ui,sans-serif;touch-action:manipulation}#film button.nu{border-color:#ffb52e}#film i{font-style:normal;background:#23282b;color:#fff;border-radius:6px;padding:1px 8px;margin-right:9px}@media(pointer:coarse){#film i{display:none}}`;
const box = document.createElement('div'), line = document.createElement('p'), row = document.createElement('div'); box.id = 'film'; box.hidden = true; box.append(line, row); document.head.append(css); document.body.append(box);
/* o: G, life, and drop, which lets go of every key and finger */
export const link = o => { ({ G, life, drop } = o); man = life.folk.find(f => f.skum); };

const paint = () => [...row.children].forEach((b, i) => b.classList.toggle('nu', i === sel));
function speak(w, s, picks = []) { who = w; text = s; t = 0; w === 'm' ? talk(man, s) : hush(man); sel = 0; shot++; line.innerHTML = `<b>${w === 'm' ? 'Skum typ' : 'Du'}:</b> `; line.append(s); row.replaceChildren(...picks.map(([a, to], i) => { const b = document.createElement('button'), k = document.createElement('i'); k.textContent = i + 1; b.append(k, a); b.onclick = e => { e.stopPropagation(); answer(a, to); }; return b; })); paint(); }
const say = k => { node = TALK[k]; speak('m', node.m, node.pick); };
/* a moment's pause first, so that a tap meant for the last line does not choose for you */
const answer = (a, to) => { if (t < .35) return; node = { go: to }; speak('d', a); };
const next = () => { if (t < .35 || node.pick) return; cut(); if (node.go) say(node.go); else end(node.do); };
box.onclick = next;
addEventListener('keydown', e => { if (!M.on || !document.getElementById('paus').hidden || e.code === 'Escape' || e.code === 'KeyP') return; e.stopImmediatePropagation(); e.preventDefault(); if (e.repeat) return; const n = row.children.length, k = +(e.code.match(/^(?:Digit|Numpad)([1-9])$/) || [])[1]; if (n && k && k <= n) row.children[k - 1].click(); else if (n && /^(Arrow(Left|Up)|Key[AW])$/.test(e.code)) { sel = (sel + n - 1) % n; paint(); } else if (n && /^(Arrow(Right|Down)|Key[SD])$/.test(e.code)) { sel = (sel + 1) % n; paint(); } else if (/^(Enter|Space|KeyE)$/.test(e.code)) n ? row.children[sel].click() : next(); }, true);

/* the film lies over the game until it ends or is skipped; if the browser cannot play it, the talk in the game goes on as usual */
function roll() { const v = document.createElement('video'), url = URL.createObjectURL(new Blob([clip], { type: 'video/mp4' })), words = node.m.split(' '), said = line.lastChild; v.muted = v.playsInline = true; v.src = url; said.data = ''; line.hidden = true;
  const step = () => { if (reel !== v) return; if (!document.getElementById('paus').hidden) v.pause(); const n = SAID.filter(s => v.currentTime >= s).length; said.data = words.slice(0, n).join(' '); line.hidden = !n; requestAnimationFrame(step); };
  reel = v; v.onended = next; v.onerror = cut; box.prepend(v); v.play().catch(e => e.name === 'NotAllowedError' && cut()); step(); }
function cut() { if (!reel) return; const v = reel; reel = null; v.pause(); URL.revokeObjectURL(v.src); v.remove(); line.hidden = false; line.lastChild.data = text; talk(man, text); }
function begin() { const c = G.car; if (c) c.vx = c.vz = c.r = c.u = c.v = 0; G.me.v = G.mode === 'bike' ? 0 : G.me.v; if (G.mode !== 'foot') G.act(); if (G.mode !== 'foot') return; M.on = true; box.hidden = false; document.body.dataset.film = 1; drop(); if (document.pointerLockElement) document.exitPointerLock();
  for (const f of life.folk) if (f.m === 'chase') life.mood(f, 'mad', 1); G.armed = false; Object.assign(G.F, { x: MAN.x + sin(MAN.a) * APART, z: MAN.z + cos(MAN.a) * APART, a: MAN.a + PI, vx: 0, vz: 0 }); say(M.first); if (M.first === 'hej') roll(); }
function end(to) { M.on = false; box.hidden = true; delete document.body.dataset.film; man.gest = 0; hush(man); near = 1; G.yaw = G.F.a; G.pitch = 0; G.cut = 1; drop(); M.step = to; if (to === 'mot') { M.first = 'igen'; return; } M.first = 'fast'; rob.wait = 0; sum = rob.n; G.note('Uppdrag: råna Matöppet', 4); }

export function tick(dt, I) { if (!man) return;
  if (M.on) { t += dt; I.steer = I.pedal = I.gas = I.brk = I.push = I.jump = I.up = I.down = I.sprint = 0; man.a = MAN.a; man.gest = who === 'm' && (!man.q || man.q.said) /* his hands rest when he waits for an answer */ ? node.wide ? 1 : 8 : 0; if (reel?.paused && !reel.ended && reel.currentTime) reel.play().catch(cut); if (!node.pick && t > (reel ? 14 : 1.3 + text.length * .06)) next(); return; }
  const pl = G.pl, W = G.W, out_ = G.dead > 0 || G.busted > 0;
  /* caught or knocked out: back to the man */
  if (out_) { if (M.step === 'ran' || M.step === 'lund') { M.step = 'mot'; fell = 1; } return; } if (fell) { fell = 0; G.note('Uppdraget misslyckades. Prata med mannen igen', 4); }
  if (M.step === 'ran' && rob.n > sum) { M.step = 'lund'; done = 4; }
  if (M.step === 'lund') { if (done > 0 && (done -= dt) <= 0) G.note('Skaka av dig polisen: ta tåget eller kör till Lund', 5); if (!cheat.calm && W.heat < 1) W.heat = 1; if (!shop.on && hypot(pl.x - LUND[0], pl.z - LUND[1]) < TOWN) { M.step = 'klar'; W.clear(); G.note('Du är i Lund. Polisen har tappat bort dig!', 5); } }
  const d = hypot(pl.x - man.x, pl.z - man.z); if (d > AWAY) near = 0; if (near || shop.on || man.m || man.off || G.mode === 'fall' || G.frozen > 0 || Math.abs(pl.v) > FAST || d > (NEAR[G.mode] || 0) || Math.abs(G.mode === 'foot' ? G.F.y : (G.car || G.me).fy || 0) > .6) return;
  near = 1; if (M.step !== 'mot') life.on.say(man, PASS[M.step], 1); else if (W.heat > 0) life.on.say(man, 'Inte nu, snuten är efter dig!', 1); else begin(); }

/* three shots: both from the side, over your shoulder, over his. All from the same side of the two, so nobody changes place in the picture */
export function film(cam) { if (!M.on) return; const s = sin(MAN.a), c = cos(MAN.a), k = min(1, t / 6), wide = who === 'm' && node.wide, y = .06, at = (f, l, h) => [MAN.x + s * f + c * l, y + h, MAN.z + c * f - s * l]; const [from, to, f] = wide ? [at(APART / 2 + .5 - k * .5, 3.5 - k * .7, 1.45), at(APART / 2, 0, 1.3), 44] : who === 'm' ? [at(APART + .85 - k * .15, .62, 1.68), at(0, -.05, 1.5), 40] : [at(-.85, .62, 1.7), at(APART, -.05, 1.5), 40];
  cam.position.set(...from); cam.lookAt(...to); cam.fov = max(f, 2 * atan(tan((wide ? 24 : 17) * PI / 180) / cam.aspect) * 180 / PI); }
/* for the arrow: [name, place, how close counts as there], or nothing when the missions are over */
export const goal = () => !man || M.step === 'klar' ? null : M.step === 'mot' ? ['Mannen på torget', [man.x, man.z], 3] : M.step === 'lund' ? ['Lund', LUND, 25] : shop.on ? ['Kassan', out(2.75, -3.2), 1.5] : ['Matöppet', [shop.door.x, shop.door.z], 3];
