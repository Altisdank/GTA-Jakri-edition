// Playing together: the menu for inviting a friend, and the glue between the network (natet.js), the drawn friends (van.js) and the shared mission (uppdrag.js).
// Nothing here touches the network until somebody presses the button. No accounts, no chat, only a nickname that is kept on this device.
import { makeNet } from './natet.js';
import { makeFriends } from './van.js';
import { makeMission } from './uppdrag.js';
const { hypot, sin, cos, PI, abs } = Math, $ = i => document.getElementById(i), el = (t, x, c) => { const e = document.createElement(t); if (x) e.textContent = x; if (c) e.className = c; return e; };
export function makeTogether({ scene, start, env, G, B, life, me, cam, W, Inn, Shop, say, stop, SKY, pause, isPaused }) {
  const box = $('flera'), note = (t, s) => G.note(t, s), names = new Map(); let name = '', acc = 0, wrote = '', placed = false; try { name = localStorage.jnamn || ''; } catch {}
  const net = makeNet({ onData, onLeave, onChange: paint }), friends = makeFriends({ scene, start, env, G, B, life, me, cam, note });
  const mission = makeMission({ scene, G, life, W, note, say, players: () => [{ id: net.me || 'jag', n: name, x: G.pl.x, z: G.pl.z, m: friends.sit ? 'sit' : G.mode, heat: G.W.heat }, ...friends.list()] });
  const clean = t => t.replace(/[\p{C}<>]/gu, '').trim().slice(0, 12), on = () => net.state === 'på', code = makeNet.codeFromUrl();
  function onData(id, s) { if (!names.has(id)) { names.set(id, s.n || 'Vän'); note(`${names.get(id)} är med!`, 4); paint(); } else if (s.n && s.n !== names.get(id)) { names.set(id, s.n); paint(); } if (s.u) mission.merge(id, s.u); friends.put(id, s); sky(s.h); if (!placed && !net.host) { placed = true; if (hypot(s.x - G.pl.x, s.z - G.pl.z) < 60) goTo(id, true); } }
  function onLeave(id) { if (names.has(id)) note(`${names.get(id)} lämnade`, 4); names.delete(id); friends.drop(id); paint(); }
  /* the host decides the time and the weather */
  const sky = h => { const t = h.t; if (net.host || !(t >= 0 && t < 24)) return; if (abs(((t - SKY.h + 36) % 24) - 12) > .12) SKY.h = t; if (['sol', 'moln', 'regn', 'blast', 'sno'].includes(h.v)) { if (h.v !== SKY.kind) SKY.pick(h.v); SKY.left = 60; } };
  /* beside a friend, on free ground */
  function goTo(id, quiet) { const f = friends.list().find(q => q.id === id); if (!f) return; if (f.y < -.8 || f.y > 1.6 || Shop.shop.on) { if (!quiet) note('Det går inte att hoppa dit just nu'); return; } const o = [...Array(24)].map((_, i) => [1.7 + (i >> 3) * .9, i * PI / 4]).map(([d, a]) => [f.x + sin(a) * d, f.z + cos(a) * d]).find(([x, z]) => !stop(x, z) && !(Inn.cell(x, z, 0) || {}).in); if (!o) return; if (G.mode === 'fall' || G.dead || G.busted) return; G.place(o[0], o[1], f.a); if (isPaused() && !quiet) pause(false); }
  const button = (t, f, c) => { const b = el('button', t, c); b.type = 'button'; b.onclick = f; return b; };
  async function go(how) { const inp = box.querySelector('input'); name = clean(inp ? inp.value : name) || 'Vän'; try { localStorage.jnamn = name; } catch {} placed = how === 'create'; try { await (how === 'join' ? net.join(code) : net.create()); } catch {} paint(); }
  async function share() { const url = net.link(); if (matchMedia('(pointer:coarse)').matches && navigator.share) { try { await navigator.share({ title: 'TAF', text: 'Spela TAF med mig!', url }); return; } catch (e) { if (e.name === 'AbortError') return; } } try { await navigator.clipboard.writeText(url); wrote = 'Länken är kopierad. Skicka den till din vän.'; } catch { wrote = 'Markera länken och kopiera den.'; } paint(); }
  function paint() { if (!box) return; const kept = box.querySelector('input')?.value; box.replaceChildren(el('h2', 'Spela tillsammans')); const add = (...a) => box.append(...a);
    if (!net.kind) { add(el('p', 'Det går när spelet är öppnat på hemsidan, inte i en sparad fil.')); return; }
    if (net.state === 'kopplar') { add(el('p', 'Kopplar ihop er …'), button('Avbryt', () => { net.leave(); paint(); }, 'tyst')); return; }
    if (!on()) { if (net.err) add(el('p', net.err, 'fel')); const l = el('label', 'Smeknamn'), i = el('input'); i.maxLength = 12; i.autocomplete = 'off'; i.spellcheck = false; i.value = kept ?? name; i.onkeydown = e => { e.stopPropagation(); if (e.key === 'Enter') go(code && net.kind === 'peer' ? 'join' : 'create'); }; l.append(i); add(l);
      if (net.kind === 'rum') add(button('Spela tillsammans', () => go('create')), el('p', 'Alla som har den här sidan öppen och trycker på knappen hamnar i samma spel.')); else { if (code) add(button('Gå med hos din vän', () => go('join'))); add(button('Bjud in en vän', () => go('create'), code ? 'tyst' : ''), el('p', 'Du får en länk att skicka. Bara den som har länken kommer in. Kopplingen går via en gratis tjänst på nätet.')); } return; }
    if (net.kind === 'peer') { const i = el('input'); i.readOnly = true; i.value = net.link(); i.setAttribute('aria-label', 'Länk till din vän'); i.onfocus = () => i.select(); add(i, button('Skicka länken', share)); if (wrote) add(el('p', wrote)); }
    const ul = el('ul'); ul.append(el('li', `${name} (du)`)); for (const [id, n] of names) { const li = el('li', n); li.append(button('Hoppa dit', () => goTo(id), 'tyst')); ul.append(li); } add(ul); if (!names.size) add(el('p', net.kind === 'rum' ? 'Väntar på att någon mer trycker på knappen.' : 'Väntar på din vän. Du kan spela under tiden.')); add(button('Lämna', () => { net.leave(); for (const id of [...names.keys()]) { friends.drop(id); names.delete(id); } friends.clear(); paint(); }, 'tyst')); }
  Promise.resolve(net.ready).then(paint); paint(); let last = '';
  return { net, friends, mission, paint, code, on, near: F => friends.near(F) || mission.near(F), goal: () => mission.goal(),
    /* the link opens the menu by itself, so one press is enough */ hello() { if (code) { pause(true); paint(); box.scrollIntoView({ block: 'center' }); } },
    tick(dt) { mission.tick(dt); if (net.state !== last) { if (last === 'på' && net.state === 'fel') { note(net.err || 'Kopplingen bröts', 5); for (const id of [...names.keys()]) { friends.drop(id); names.delete(id); } friends.clear(); } last = net.state; paint(); } if (on()) friends.tick(dt); }, 
    /* also while paused: the others must know that you are still there */ beat(ms) { if (!on() || (acc += ms) < 66) return; acc = 0; const s = friends.mine(); s.n = name; s.p = isPaused() ? 1 : 0; s.u = mission.state(); s.h = net.host ? { t: +SKY.h.toFixed(3), v: SKY.kind } : null; net.send(s); } };
}
