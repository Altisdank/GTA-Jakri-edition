// Jobs 2 to 4 from the man on the square (uppdrag.js runs them): an EPA tractor to Hjärup, three pizzas by bicycle, and his cash box behind the giant Finn in Lund.
// hjarup.js calls link, near and tick.
import * as THREE from 'three';
import { JOBS, M, go, win, lose } from './uppdrag.js';
import { shop } from './butik.js';
import * as Pizza from './pizzeria.js';
import * as Dom3 from './dom3d.js';
import { DOM } from './land.js';
const { sin, cos, atan2, hypot, abs, min, max, ceil, PI } = Math;
/* tuning, in metres, seconds and kronor: where the EPA is to stand in Hjärup and how near is there; the three doors and how near and how slow (m/s) one must be; how long Finn needs to let go of his pillar */
const PIN = [318, 684], THERE = 7, DOORS = [[-41, -94], [99, -25], [-12, 284]], AT_DOOR = 4, SLOW = 3, PIZZA = 180, LETS_GO = 4.5;
let G, life, say, B, body, box, pies, poked = 0, still = 0, again = 0;
const now = () => G.net ? G.net.now() : 0, left = s => s - (M.at ? now() - M.at : 0) / 1000, NO = ['Inte nu.', 'nej'], YES = ['Jag är med.', 'ja'], PAY = ['Vad får jag för det?', 'lön'];

/* ---- 2. the EPA tractor: the slow pick-ups of life.js ---- */
const epa = c => c.max && !c.klipp && c.x !== undefined && !c.off && !c.wreck, nearest = () => life.cars.filter(epa).sort((a, b) => hypot(a.x - G.pl.x, a.z - G.pl.z) - hypot(b.x - G.pl.x, b.z - G.pl.z))[0], mine = () => life.cars[M.car];
JOBS.push({ first: 'epa', pay: 3000, won: 'EPA:n är levererad. Du fick 3000 kr', start: () => ({ car: -1 }), spot: PIN,
  pass: { epa: 'Ett flak och en trött motor, sa jag. Leta!', kor: 'Inte hit med den! Till Hjärup!' }, news: { epa: 'Uppdrag: sno en EPA och kör den till Hjärup', kor: 'Ägaren kommer! Kör EPA:n till nålen i Hjärup' },
  talk: {
    hej: { m: 'Matöppet var bara ett prov. Nu har jag ett riktigt jobb.', go: 'jobb', wide: 1 },
    jobb: { m: 'Jag behöver en EPA. Blå eller röd spelar ingen roll. Sno en och kör den till Hjärup.', pick: [YES, ['Varför en EPA?', 'varför'], PAY, NO] },
    varför: { m: 'Den går i trettio. Ingen misstänker en flyktbil som blir omkörd av cyklar.', pick: [YES, PAY, NO] },
    lön: { m: 'Tre tusen. Kör du sönder den får du noll.', pick: [YES, ['Och ägaren?', 'ägare'], ['Varför en EPA?', 'varför'], NO] },
    ägare: { m: 'Sextiotvå år och förvånansvärt snabb. Stanna inte för att be om ursäkt.', pick: [YES, ['Varför en EPA?', 'varför'], NO] },
    ja: { m: 'Bra. Leta efter ett flak och en trött motor. Nålen på kartan visar vart den ska.', do: 'epa' },
    nej: { m: 'Synd. Jag hade redan övat på att säga tack.', do: 'mot' },
    igen: { m: 'EPA:n då? Den har knappt hunnit någonstans.', pick: [YES, ['Varför en EPA?', 'varför'], PAY, NO], wide: 1 },
    fast: { m: 'Det sket sig, i trettio. Det är nästan ett rekord. Ett försök till?', pick: [YES, PAY, NO], wide: 1 } },
  tick() { const c = G.car; if (c && epa(c) && M.car !== c.i) return go('kor', { car: c.i }); if (M.step !== 'kor') return; const q = mine(); if (q.wreck) return lose('EPA:n är skrot. Prata med mannen igen'); if (!epa(q)) { M.step = 'epa'; M.car = -1; return; }
    /* it stands still at the pin, with the player in it or just out of it */ const v = q.mine ? hypot(q.vx, q.vz) : hypot(q.bx || 0, q.bz || 0); if (hypot(q.x - PIN[0], q.z - PIN[1]) < THERE && v < .4 && (c === q || !q.mine && G.mode === 'foot' && hypot(G.F.x - q.x, G.F.z - q.z) < 6)) win(); },
  goal() { const c = M.step === 'kor' ? mine() : nearest(); return !c ? null : M.step === 'kor' && c.mine ? ['Hjärup', PIN, THERE] : ['EPA-traktorn', [c.x, c.z], 3]; },
  mark() { const c = M.step === 'kor' && mine().mine ? null : M.step === 'kor' ? mine() : nearest(); return c ? [c.x, 1.9, c.z] : [PIN[0], 1.6, PIN[1]]; } });

/* ---- 3. the pizzas: fetched at the counter, they ride on the bicycle's rack ---- */
JOBS.push({ first: 'hamta', pay: 1500, won: 'Tre varma pizzor levererade. Du fick 1500 kr', start: () => ({ n: 0 }),
  pass: { hamta: 'Pizzerian ligger på andra sidan granen. Ugnen väntar inte.', lever: 'Stå inte här! De kallnar!' }, news: { hamta: 'Uppdrag: hämta tre pizzor i pizzerian', lever: 'Tre dörrar, tre minuter. Ta cykeln!' },
  talk: {
    hej: { m: 'Pizzerian är kort på folk. Tre pizzor, tre dörrar, tre minuter. Du tar cykeln.', pick: [YES, ['Varför cykeln?', 'cykel'], PAY, NO], wide: 1 },
    cykel: { m: 'Bilar har nummerskyltar. En cykel har bara en hård sadel.', pick: [YES, PAY, NO] },
    lön: { m: 'Femton hundra. Dricksen behåller du, men det här är Skåne.', pick: [YES, ['Varför cykeln?', 'cykel'], NO] },
    ja: { m: 'Hämta dem i pizzerian. Ingen betalar för kall pizza. Inte ens turister.', do: 'hamta' },
    nej: { m: 'Då får folk laga mat själva. Det slutar aldrig väl.', do: 'mot' },
    igen: { m: 'Degen jäser fortfarande. Har du ändrat dig?', pick: [YES, ['Varför cykeln?', 'cykel'], PAY, NO], wide: 1 },
    fast: { m: 'De fick äta den kall. En av dem sa tack ändå. Ett försök till?', pick: [YES, PAY, NO], wide: 1 } },
  tick() { if (M.step !== 'lever') return; /* the clock starts when somebody gets on the bicycle */ if (!M.at && G.mode === 'bike') M.at = Math.round(now()) || 1; if (left(PIZZA) <= 0) return lose('Pizzorna hann bli kalla. Prata med mannen igen'); const d = DOORS[M.n], me = B.me, pl = G.pl; if (shop.on || hypot(pl.x - d[0], pl.z - d[1]) > AT_DOOR || abs(pl.v) > SLOW || abs(G.F.y) > 1 && G.mode === 'foot') return;
    if (hypot(me.x - d[0], me.z - d[1]) > 12 || G.mode === 'car') { if (!still) G.note('Pizzorna ligger kvar på cykeln', 4); still = 1; return; } still = 0; G.S.door(); if (M.n === 2) return win(); M.n++; G.note(M.n === 1 ? 'Den första är framme. Två kvar' : 'Den andra är framme. En kvar', 3); },
  goal() { if (M.step === 'hamta') return shop.on && shop.pz ? ['Disken', Pizza.out(2.7, -2.2), 1.2] : Pizza.P.door && ['Pizzerian', [Pizza.P.door.x, Pizza.P.door.z], 3]; const me = B.me; return G.mode !== 'bike' && hypot(G.pl.x - me.x, G.pl.z - me.z) > 4 && hypot(me.x - DOORS[M.n][0], me.z - DOORS[M.n][1]) > 12 ? ['Cykeln', [me.x, me.z], 2] : [`Pizza ${M.n + 1} av 3`, DOORS[M.n], AT_DOOR]; },
  mark: () => shop.on ? null : M.step === 'lever' ? [DOORS[M.n][0], 2.1, DOORS[M.n][1]] : Pizza.P.door && [Pizza.P.door.x, 2.3, Pizza.P.door.z],
  clock: () => M.step === 'lever' && [left(PIZZA), `Pizza ${M.n + 1} av 3`] });

/* ---- 4. his cash box in the crypt under the cathedral: between Finn and his pillar, out of reach until he lets go ---- */
const S = 1.06, T = atan2(-cos(DOM[4]), -sin(DOM[4])), OX = DOM[0] + 2.4 * S * sin(T), OZ = DOM[1] + 2.4 * S * cos(T), FLOOR = -4.9 * S; /* the church's own frame, as in dom3d.js */
const inDom = (u, v) => [OX + S * (u * cos(T) + v * sin(T)), OZ + S * (-u * sin(T) + v * cos(T))], CASE = inDom(-2.9, -24.75), FINN = inDom(-2.15, -23.75), WEST = inDom(0, 39), ALTAR = inDom(0, -29.7), UP = inDom(4.1, -26.7);
const crypt = F => F.y < -1.5 * S && !!Dom3.cell(F.x, F.z, F.y), awake = () => M.n > 0 /* somebody has poked him for the box */, far = () => hypot(G.pl.x - DOM[0], G.pl.z - DOM[1]) > 70, own = () => !M.who || M.who === me_(), me_ = () => G.net?.id || 'jag';
JOBS.push({ first: 'finn', pay: 10000, won: 'Kassan är ute. Du fick 10 000 kr', start: () => ({ n: 0, who: '' }),
  pass: { finn: 'Domkyrkan i Lund. Ner i kryptan med dig.', klar: 'Snyggt jobbat. Jag hör av mig.' }, news: { finn: 'Uppdrag: hämta kassan i kryptan under domkyrkan i Lund', ut: 'Du har kassan. Ut ur kryptan!' },
  talk: {
    hej: { m: 'Jag har en kassa i kryptan under domkyrkan, bakom en stenkarl som kramar en pelare.', pick: [YES, PAY, ['Hur kom den dit?', 'hur'], NO], wide: 1 },
    hur: { m: 'Jag behövde ett kassaskåp. Han var billigare, och han har aldrig skvallrat.', pick: [YES, PAY, NO] },
    lön: { m: 'Tio tusen. Resten är gamla kvitton.', pick: [YES, ['Hur kom den dit?', 'hur'], NO] },
    ja: { m: 'Peta på honom, så flyttar han sig. Lugn, han är av sten. Vad kan hända?', do: 'finn' },
    nej: { m: 'Då får den stå. Stenkarlen har ingen brådska.', do: 'mot' },
    igen: { m: 'Kassan står kvar. Det gör stenkarlen också. Har du ändrat dig?', pick: [YES, PAY, NO], wide: 1 },
    fast: { m: 'Jaha. Han var visst inte av sten hela vägen igenom. Ett försök till?', pick: [YES, PAY, NO], wide: 1 } },
  on: { finn() { poked = 0; } },
  /* the nun has made it evening and the man has gone home, so a blow does not lose this job: the box stands there again */ safe() { if (own() && (M.n || M.step === 'ut')) { again = 1; go('finn', { n: 0, who: '' }); } return true; },
  tick(dt) { if (again) { again = 0; G.note('Kassan står kvar i kryptan. Väck Finn igen', 5); } if (M.step === 'finn') { poked = awake() ? poked + dt : 0; return; } if (!own()) { /* a friend carries it: if that friend is gone it stands there again */ if (!G.net.players.has(M.who)) go('finn', { who: '' }); return; } if (!crypt(G.F)) win(); },
  goal() { const F = G.F; if (G.mode !== 'foot' || !Dom3.cell(F.x, F.z, F.y)) return ['Domkyrkan i Lund', WEST, 3]; if (!crypt(F)) return ['Ner i kryptan', ALTAR, 2]; return M.step === 'ut' ? ['Ut ur kryptan', UP, 1] : poked ? ['Kassan', CASE, 1] : ['Stenkarlen', FINN, 2]; },
  mark: () => M.step === 'finn' && poked > LETS_GO && crypt(G.F) ? [CASE[0], FLOOR + .35, CASE[1]] : null });
const poke = F => { const n = Dom3.near(F); return n && /Finn/.test(n.t) ? { t: n.t, go() { n.go(); M.n = 1; } } : null; };

/* ---- what is seen of it: the clock, the box and the pizzas ---- */
const el = (id, css) => { const d = document.createElement('div'), s = document.createElement('style'); d.id = id; s.textContent = css; document.head.append(s); document.body.append(d); return d; };
const tid = el('tid', `#tid{position:fixed;left:50%;top:calc(30px + env(safe-area-inset-top));transform:translateX(-50%);padding:5px 16px 7px;border-radius:16px;background:#10151ad9;color:#ffd98a;text-align:center;font:800 34px/1 system-ui,sans-serif;font-variant-numeric:tabular-nums;pointer-events:none;white-space:nowrap}#tid small{display:block;margin-top:4px;font:600 13px/1 system-ui,sans-serif;color:#fff}#tid.ont{background:#a51d12e6;color:#fff}#tid:not(.pa){display:none}@media(pointer:coarse){#tid{font-size:26px;padding:4px 12px 6px}#tid small{font-size:12px}}@media(pointer:coarse) and (orientation:portrait){#tid{top:calc(116px + env(safe-area-inset-top));left:auto;right:12px;transform:none}}`); tid.append('', document.createElement('small'));
/* the clock of the job, if one runs */ export const clock = () => JOBS[M.job - 1].clock?.();
function show(own) { const j = clock(), q = own || j; if (q && !tid.classList.contains('pa')) /* a message (gang.js) lies in the same place */ document.getElementById('sms')?.classList.remove('pa'); tid.classList.toggle('pa', !!q); if (!q) return; const T = n => { const s = max(0, ceil(n)); return `${s / 60 | 0}:${String(s % 60).padStart(2, '0')}`; }, s = max(0, ceil(q[0])), t = q[0] >= 0 || q[0] < 0 ? T(q[0]) : q[0], l = q[1] + (own && j ? ` · Pizza ${T(j[0])}` : ''); if (tid.firstChild.data !== t) tid.firstChild.data = t; if (tid.lastChild.textContent !== l) tid.lastChild.textContent = l; tid.classList.toggle('ont', q[2] ?? s <= 15); }
const mat = (color, o) => { const m = new THREE.MeshStandardMaterial({ color, roughness: .6, ...o }); /* no snow on it */ m.defines = { ...m.defines, TORR: '' }; return m; }, put = (g, geo, m, x, y, z) => { const o = new THREE.Mesh(geo, m); o.position.set(x, y, z); o.castShadow = true; g.add(o); return o; };
/* the box lies along x, its handle up, a label on the front */
function makeBox() { const g = new THREE.Group(), red = mat('#9c1f1a', { roughness: .45, metalness: .25 }), steel = mat('#c9ced2', { roughness: .35, metalness: .7 }), c = document.createElement('canvas'); c.width = 256; c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#9c1f1a'; x.fillRect(0, 0, 256, 128); x.translate(128, 64); x.rotate(-.05); x.fillStyle = '#efe6cf'; x.fillRect(-96, -36, 192, 72); x.fillStyle = '#23282b'; x.font = '800 52px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('RÖR EJ', 0, 3); const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace;
  put(g, new THREE.BoxGeometry(.36, .15, .24), red, 0, .075, 0); put(g, new THREE.BoxGeometry(.375, .055, .255), red, 0, .185, 0); put(g, new THREE.BoxGeometry(.368, .012, .248), steel, 0, .154, 0); put(g, new THREE.TorusGeometry(.055, .009, 6, 14, PI), steel, 0, .212, 0); put(g, new THREE.CylinderGeometry(.018, .018, .012, 14).rotateX(PI / 2), steel, .12, .1, .125); put(g, new THREE.PlaneGeometry(.26, .13), mat('#fff', { map }), -.03, .077, .1215); g.visible = false; return g; }
/* three cartons on the rack */
function makePies() { const g = new THREE.Group(), c = document.createElement('canvas'); c.width = c.height = 256; const x = c.getContext('2d'); x.fillStyle = '#e9dcc3'; x.fillRect(0, 0, 256, 256); x.strokeStyle = '#a5241b'; x.lineWidth = 9; x.beginPath(); x.arc(128, 128, 92, 0, 7); x.stroke(); x.fillStyle = '#a5241b'; x.font = '900 62px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('PIZZA', 128, 133); const map = new THREE.CanvasTexture(c); map.colorSpace = THREE.SRGBColorSpace; const side = mat('#d5bd94', { roughness: .9 }), top = mat('#fff', { map, roughness: .85 });
  for (let i = 0; i < 3; i++) { put(g, new THREE.BoxGeometry(.33, .042, .33), [side, side, top, side, side, side], (i - 1) * .006, .762 + i * .046, -.575).rotation.y = (i - 1) * .05; } g.visible = false; return g; }

/* a thing in the player's right hand: o is moved down from it and a little out from the leg (also the bag of hjarup.js) */
const V = new THREE.Vector3(); export function hang(o, down, out = .07) { const F = G.F, a = F.a, h = body.userData.hand; body.updateMatrixWorld(); h ? h.getWorldPosition(V) : V.set(F.x - cos(a) * .25, F.y + .8, F.z + sin(a) * .25); o.position.set(V.x - cos(a) * out, V.y - down, V.z + sin(a) * out); o.rotation.set(0, a + PI / 2, 0); }
/* o: what hjarup.js got from main.js */
export function link(o) { ({ G, life, say, B, body } = o); box = makeBox(); pies = makePies(); o.scene.add(box); /* the cartons ride where the basket hangs */ B.korg.parent.add(pies); }
/* in front of the baker */ const counter = F => { if (!shop.on || !shop.pz) return false; const [x, z] = Pizza.loc(F.x, F.z); return x > 1.4 && x < 3.5 && z > -4.6 && z < .2 && !Pizza.people[0]?.m; };
/* the action button */
export function near(F) { if (M.on) return null;
  if (M.step === 'hamta' && counter(F)) return { t: 'Ta pizzorna', go() { const me = B.me, d = Pizza.P.door, p = Pizza.people[0]; /* too far to run for it: somebody has put it by the door */ if (hypot(me.x - d.x, me.z - d.z) > 40) { const [x, z] = Pizza.out(-3.2, 2.4); Object.assign(me, { x, z, a: d.a + PI / 2, v: 0, fy: 0, lean: 0, down: 0 }); B.hold(); } if (p) say(p, 'Tre kartonger. Osten väntar inte!', 1); go('lever', { at: 0, n: 0 }); } };
  if (M.step !== 'finn') return null; if (poked > LETS_GO && abs(F.y - FLOOR) < 1 && hypot(F.x - CASE[0], F.z - CASE[1]) < 1.9) return { t: 'Ta kassan', go() { G.S.door(); go('ut', { who: me_() }); } }; return poke(F); }
/* trial: the clock of the player's own trial (gang.js), before the one of the job that all share */
export function tick(trial) { show(trial);
  const q = M.step === 'lever'; pies.visible = q; if (q) pies.children.forEach((o, i) => o.visible = i < 3 - M.n);
  const held = M.step === 'ut' && own() && G.mode === 'foot'; box.visible = held ? body.visible : M.step === 'finn' && !far() && Math.abs(G.F.y - FLOOR) < 4; if (held) hang(box, .24, .1); else if (box.visible) { box.position.set(CASE[0], FLOOR + .05, CASE[1]); box.rotation.set(0, T - .5, 0); } }
