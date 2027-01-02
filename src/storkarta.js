// The big map: opened by tapping the round map or with M. North is up. Tap a place to pin it: the arrow top left then leads there ("Nål, 1,2 km"); tap the pin again to take it away.
// Friends (G.net.players) are drawn here and on the round map, in the colour of their figure.
import { FIGS } from './hjalte.js';
/* the same colours as DOT in natverk.js: the jackets by figure, or by player number */
const DOT = ['#2456c4', '#b3201c', '#2c8a4b', '#d99a1c'], PIN = '#e2402f', JOB = '#ffb52e', colour = p => DOT[p.fig ? FIGS.indexOf(p.fig) : p.slot] || '#fff';
const CSS = `#storkarta{position:fixed;inset:calc(8px + env(safe-area-inset-top)) calc(8px + env(safe-area-inset-right)) calc(8px + env(safe-area-inset-bottom)) calc(8px + env(safe-area-inset-left));z-index:15;border-radius:18px;overflow:hidden;background:#10181d;box-shadow:0 6px 30px #000a;touch-action:none;user-select:none;-webkit-user-select:none}
#storkarta canvas{position:absolute;inset:0;width:100%;height:100%;cursor:crosshair}#storkarta button{position:absolute;min-width:48px;min-height:48px;border:0;border-radius:24px;background:#fffdf6;color:#23282b;font:800 24px/1 system-ui,sans-serif;box-shadow:0 2px 8px #0006}
#storkarta .x{top:10px;right:10px}#storkarta .in{right:10px;bottom:70px}#storkarta .ut{right:10px;bottom:14px}#storkarta .hit{left:10px;bottom:14px;font-size:15px;padding:0 16px}#storkarta .bort{left:10px;top:10px;font-size:15px;padding:0 16px}
#storkarta p{position:absolute;left:50%;top:12px;transform:translateX(-50%);margin:0;max-width:calc(100% - 260px);text-align:center;font:600 14px/1.3 system-ui,sans-serif;color:#fff;text-shadow:0 1px 4px #000;pointer-events:none}#storkarta small{position:absolute;left:50%;bottom:6px;transform:translateX(-50%);font:500 11px system-ui,sans-serif;color:#23282bcc;background:#fffdf6b0;padding:1px 6px;border-radius:6px;pointer-events:none}
#map{cursor:pointer}`;

/* base: the city painted at Z pixels a metre, the world's middle in its middle. mp() the colours in use, head() where the player looks */
export function makeBigMap({ base, Z, Land, G, mp, head, town = [] }) {
  const coarse = matchMedia('(pointer:coarse)').matches, el = (t, o = {}) => Object.assign(document.createElement(t), o);
  document.head.append(el('style', { textContent: CSS }));
  const box = el('div', { id: 'storkarta', hidden: true }), cv = el('canvas'), g = cv.getContext('2d'), tip = el('p'), keep = el('canvas'), kg = keep.getContext('2d');
  box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Karta');
  const btn = (c, t, l, f) => { const b = el('button', { className: c, textContent: t, onclick: e => { e.stopPropagation(); f(); } }); b.setAttribute('aria-label', l); return b; };
  const bort = btn('bort', 'Ta bort nålen', 'Ta bort nålen', () => { M.pin = null; tell(); });
  box.append(cv, tip, el('small', { textContent: '© OpenStreetMap contributors' }), btn('x', '✕', 'Stäng kartan', () => M.close()), btn('in', '+', 'Zooma in', () => zoom(1.5)), btn('ut', '−', 'Zooma ut', () => zoom(1 / 1.5)), btn('hit', 'Här är jag', 'Visa var jag är', () => { c = [G().pl.x, G().pl.z]; }), bort);
  document.body.append(box);
  /* the view: middle c (world metres), s pixels a metre. What is drawn into keep was drawn for kc, ks */
  let c = [0, 0], s = 0, W = 0, H = 0, dpr = 1, kc = null, ks = 0, quiet = 0, raf = 0; const P = new Map(); let gest = null;
  const tell = () => { tip.textContent = M.pin ? 'Pilen uppe till vänster leder till nålen.' : `${coarse ? 'Tryck' : 'Klicka'} på kartan för att sätta en nål${coarse ? '' : ', M stänger'}.`; bort.hidden = !M.pin; };
  const fit = () => { const r = box.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; for (const k of [cv, keep]) { k.width = Math.round(W * dpr); k.height = Math.round(H * dpr); } kc = null; };
  const clampS = v => Math.min(3, Math.max(.08, v)), zoom = (k, x = W / 2, y = H / 2) => { const w = world(x, y); s = clampS(s * k); c = [w[0] - (x - W / 2) / s, w[1] - (y - H / 2) / s]; quiet = performance.now(); };
  const world = (x, y) => [c[0] + (x - W / 2) / s, c[1] + (y - H / 2) / s], scr = (x, z) => [W / 2 + (x - c[0]) * s, H / 2 + (z - c[1]) * s];
  /* the map itself, only again when the view has stood still a moment: while a finger moves, the last picture is moved with it */
  const paint = () => { const m = mp(); kg.setTransform(1, 0, 0, 1, 0, 0); kg.fillStyle = m.land; kg.fillRect(0, 0, keep.width, keep.height); kg.setTransform(dpr * s, 0, 0, dpr * s, dpr * (W / 2 - c[0] * s), dpr * (H / 2 - c[1] * s));
    const r = Math.hypot(W, H) / 2 / s; if (Math.hypot(...c) < 512 / Z + r) kg.drawImage(base, -512 / Z, -512 / Z, 1024 / Z, 1024 / Z); Land.sketch(kg, c[0], c[1], r, m); kc = c.slice(); ks = s; names(r); };
  /* street names once zoomed in: each name once on the stretch in view, along its longest piece, none on top of another */
  let tags = []; const names = r => { tags = []; if (s < .45) return; const seen = new Map(), all = [...town.map(q => ({ p: q.p, n: q.n })), ...Land.roadsNear(c[0], c[1], r)];
    for (const q of all) { if (!q.n || q.p.length < 2) continue; let L = 0, best = null; for (let i = 1; i < q.p.length; i++) { const [a, b] = [q.p[i - 1], q.p[i]], l = Math.hypot(b[0] - a[0], b[1] - a[1]), mx = (a[0] + b[0]) / 2, mz = (a[1] + b[1]) / 2; if (l > L && Math.hypot(mx - c[0], mz - c[1]) < r) { L = l; best = [mx, mz, Math.atan2(b[1] - a[1], b[0] - a[0])]; } }
      if (!best || L * s < q.n.length * 6) continue; const o = seen.get(q.n); if (o && Math.hypot(o[0] - best[0], o[1] - best[1]) * s < 400) continue; let a = best[2]; if (a > Math.PI / 2) a -= Math.PI; if (a < -Math.PI / 2) a += Math.PI;
      if (tags.some(t => Math.hypot(t.x - best[0], t.z - best[1]) * s < 70)) continue; seen.set(q.n, best); tags.push({ x: best[0], z: best[1], a, n: q.n }); } };
  const frame = () => { raf = requestAnimationFrame(frame); if (!W) return; const now = performance.now(); if ((!kc || kc[0] !== c[0] || kc[1] !== c[1] || ks !== s) && !P.size && now - quiet > 120) paint();
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = mp().land; g.fillRect(0, 0, W, H); if (kc) { const k = s / ks; g.drawImage(keep, W / 2 - W / 2 * k + (kc[0] - c[0]) * s, H / 2 - H / 2 * k + (kc[1] - c[1]) * s, W * k, H * k); }
    g.lineJoin = 'round'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '600 12px system-ui,sans-serif'; if (s >= .45) for (const t of tags) { const [x, y] = scr(t.x, t.z); g.save(); g.translate(x, y); g.rotate(t.a); g.lineWidth = 3.5; g.strokeStyle = '#ffffffe0'; g.strokeText(t.n, 0, 0); g.fillStyle = '#3a4146'; g.fillText(t.n, 0, 0); g.restore(); }
    g.textBaseline = 'alphabetic'; const pl = G().pl; g.font = '700 14px system-ui,sans-serif';
    for (const p of G().net.players.values()) { if (!p.now) continue; const [x, y] = scr(p.now.x, p.now.z); g.globalAlpha = p.away ? .45 : 1; g.fillStyle = colour(p); g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.arc(x, y, 9, 0, 7); g.fill(); g.stroke(); g.lineWidth = 4; g.strokeStyle = '#10181dcc'; g.strokeText(p.name, x, y - 15); g.fillStyle = '#fff'; g.fillText(p.name, x, y - 15); g.globalAlpha = 1; }
    /* where the job is to be done (uppdrag.js), and the player's own pin */ for (const [q, c_] of [[G().spot, JOB], ...(G().calls || []).map(q => [q, JOB]), [M.pin, PIN]]) if (q) { const [x, y] = scr(...q); g.fillStyle = c_; g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.moveTo(x, y); g.arc(x, y - 22, 10, Math.PI * .8, Math.PI * .2); g.closePath(); g.fill(); g.stroke(); g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y - 22, 3.5, 0, 7); g.fill(); }
    { const [x, y] = scr(pl.x, pl.z); g.save(); g.translate(x, y); g.rotate(Math.PI - head()); g.fillStyle = PIN; g.strokeStyle = '#fff'; g.lineWidth = 2.5; g.beginPath(); g.moveTo(0, -13); g.lineTo(9, 10); g.lineTo(0, 5); g.lineTo(-9, 10); g.closePath(); g.fill(); g.stroke(); g.restore(); } };
  /* fingers and the mouse: one drags, two pinch, a short tap pins */
  const mid = () => { const v = [...P.values()]; return [(v[0].x + v[1].x) / 2, (v[0].y + v[1].y) / 2, Math.hypot(v[0].x - v[1].x, v[0].y - v[1].y)]; }, xy = e => { const r = cv.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
  cv.onpointerdown = e => { e.stopPropagation(); cv.setPointerCapture(e.pointerId); P.set(e.pointerId, xy(e)); gest = P.size === 1 ? { ...xy(e), moved: 0 } : { moved: 1, pinch: mid() }; };
  cv.onpointermove = e => { const o = P.get(e.pointerId); if (!o) return; const n = xy(e); if (P.size === 1) { c = [c[0] - (n.x - o.x) / s, c[1] - (n.y - o.y) / s]; if (gest && Math.hypot(n.x - gest.x, n.y - gest.y) > 8) gest.moved = 1; P.set(e.pointerId, n); }
    else { P.set(e.pointerId, n); const [x, y, d] = mid(), q = gest.pinch; c = [c[0] - (x - q[0]) / s, c[1] - (y - q[1]) / s]; if (q[2] > 10) zoom(d / q[2], x, y); gest.pinch = [x, y, d]; } quiet = performance.now(); };
  cv.onpointerup = cv.onpointercancel = e => { if (!P.delete(e.pointerId)) return; e.stopPropagation(); if (e.type === 'pointerup' && gest && !gest.moved && !P.size) tap(xy(e)); if (P.size === 1) { const [o] = P.values(); gest = { ...o, moved: 1 }; } quiet = performance.now(); };
  cv.onwheel = e => { e.preventDefault(); const p = xy(e); zoom(Math.exp(-e.deltaY * .0015), p.x, p.y); };
  const tap = ({ x, y }) => { if (M.pin) { const [px, py] = scr(...M.pin); if (Math.hypot(px - x, py - y + 14) < 26) { M.pin = null; return tell(); } } M.pin = world(x, y); tell(); };
  /* no click here may reach the game under it */ for (const t of ['pointerdown', 'mousedown', 'touchstart', 'click', 'contextmenu']) box.addEventListener(t, e => e.stopPropagation());
  /* M opens and shuts, Escape shuts (before the pause menu hears it) */
  addEventListener('keydown', e => { if (e.target.tagName === 'INPUT' || e.repeat || document.getElementById('lobby')) return; if (e.code === 'KeyM') { e.preventDefault(); M.on ? M.close() : M.open(); } else if (e.code === 'Escape' && M.on) { e.stopImmediatePropagation(); M.close(); } }, true);
  addEventListener('resize', () => { if (M.on) fit(); });
  const M = { on: false, pin: null,
    open() { if (M.on) return; M.on = true; box.hidden = false; if (document.pointerLockElement) document.exitPointerLock(); fit(); const pl = G().pl; c = [pl.x, pl.z]; s ||= clampS(Math.min(W, H) / 1400); tell(); raf = requestAnimationFrame(frame); },
    close() { if (!M.on) return; M.on = false; box.hidden = true; cancelAnimationFrame(raf); P.clear(); },
    /* the arrow's target while a pin stands: [name, [x, z], how near counts as there]. Reached: the pin goes */
    goal(pl) { if (!M.pin) return null; if (Math.hypot(M.pin[0] - pl.x, M.pin[1] - pl.z) < 15) { M.pin = null; const g_ = G(); g_.msg = 'Framme vid nålen'; g_.msgT = 3; tell(); return null; } return ['Nål', M.pin, 15]; },
    /* on the round map, drawn where it is turned and scaled: world metres times Z, the player in the middle. Far ones sit on the edge */
    mini(mc, pl, k) { const dot = (x, z, f, r) => { let dx = x - pl.x, dz = z - pl.z; const d = Math.hypot(dx, dz), e = 112; if (d > e) { dx *= e / d; dz *= e / d; } mc.fillStyle = f; mc.strokeStyle = '#fff'; mc.lineWidth = 2.5 / k; mc.beginPath(); mc.arc(dx * Z, dz * Z, r / k, 0, 7); mc.fill(); mc.stroke(); };
      for (const q of [G().spot, ...G().calls || []]) if (q) dot(q[0], q[1], JOB, 8); if (M.pin) dot(M.pin[0], M.pin[1], PIN, 8); for (const p of G().net.players.values()) if (p.now) dot(p.now.x, p.now.z, colour(p), 9); } };
  return M;
}
