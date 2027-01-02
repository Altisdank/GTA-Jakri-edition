// The gangs. Every player belongs to one of them or to none: mine is M.gang (its id, '' = none), the others are told by the shared event gang-<player>, and each player's body bears that player's own mark (tatuering.js has the drawings).
// hjarup.js calls link and tick.
import { M, win, lose } from './uppdrag.js';
import { shop } from './butik.js';
import { ride } from './resa.js';
import * as Inn from './inside.js';
import { bake, crew } from './forare.js';
const { hypot, max } = Math;
let G, B, renderer, shown = '{}', wait = 0, asking = 0, known = null;
const of = id => G.net.get('gang-' + id)?.data?.gang || '';
export const link = o => { ({ G, B, renderer } = o); };
/* a body whose player has another gang than it shows; q collects the figures that bear a mark */
const wear = (b, gang, q) => { const u = b.rider.userData; if ((u.gang || '') !== gang) b.brand(gang); if (gang) q[u.fig || ''] = gang; };
export function tick(dt) { if ((wait -= dt) > 0 || !G.net) return; wait = .3; const N = G.net;
  if (N.on && N.id) { const key = 'gang-' + N.id; /* back after a lost connection or a reload: still the same member */ if (known !== N.id) { known = N.id; M.gang ||= of(N.id); } if (M.gang !== of(N.id) && !asking) { asking = 1; const ph = N.get(key)?.phase || 0, done = () => { asking = 0; }; N.event(key, ph, ph % 99 + 1, { data: { gang: M.gang } }).then(done, done); } }
  const q = {}; for (const p of N.players.values()) if (p.B) wear(p.B, of(p.id), q); wear(B, M.gang, q);
  /* the windows of the cars show one picture for each figure, not for each player: where two wear the same figure, the mark is the player's own */ const s = JSON.stringify(q); if (s === shown || crew.value.image.width < 2) return; const old = JSON.parse(shown); shown = s; for (const k in old) q[k] ??= ''; bake(renderer, B, q); }

/* a trial for one of the gangs, in the form of the jobs in uppdrag.js, not in use yet: two stars for 90 s without leaving Jakriborg (as far as placeAt in land.js reaches) */
const BORDER = 330, TEST = 90, now = () => G.net.now(), left = () => TEST - (now() - M.at) / 1000, indoors = () => shop.on || !!ride.t || G.mode === 'foot' && !!(Inn.cell(G.F.x, G.F.z, G.F.y) || {}).in; let warned = 0, here = 0;
export const TRIAL = { first: 'prov', pay: 0, won: 'Provet klarat', start: () => ({ at: Math.round(now()) }), pass: { prov: 'Titta inte på mig! Göm dig!' }, news: { prov: 'Två stjärnor i nittio sekunder. Lämna inte Jakriborg' },
  on: { prov() { warned = here = G.W.warn = 0; if (hypot(G.pl.x, G.pl.z) < BORDER) G.W.add(2); } },
  /* a friend who is somewhere else is not put to the test */ safe: () => !here, quiet: () => here && indoors(),
  tick(dt) { const d = hypot(G.pl.x, G.pl.z); if (d < BORDER - 40) { here = 1; if (warned === 1) warned = 0; } if (left() <= 0) { G.W.heat = 0; return win(); } if (!here) return; if (d > BORDER) return lose('Du lämnade Jakriborg. Provet gäller inte');
    if (d > BORDER - 40 && !warned) { warned = 1; G.note('Tillbaka! Du får inte lämna Jakriborg', 3); } if (!indoors()) { G.W.heat = max(G.W.heat, 2); if (warned === 2) warned = 0; return; } /* nobody sees you indoors: that time does not count */ M.at += dt * 1000; if (warned !== 2) { warned = 2; G.note('Inomhus står klockan still', 3); } },
  goal: () => null, clock: () => here && [left(), 'Stanna i Jakriborg'] };
