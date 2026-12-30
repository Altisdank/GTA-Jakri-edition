// Playing together: who is in the room and what they last said about themselves. Nothing here touches the network before create() or join().
// Two carriers behind one face. 'peer' on the website: browser to browser, a public matchmaker only introduces them; one is host and passes the others' words on. 'rum' on a claude.ai page: the page's own room.
// Everybody always sends their whole state, never changes to it, so a lost packet does not matter. All that is heard goes through clean().
const { min, max, round } = Math, fin = Number.isFinite, TAG = 'taf-jakri-', ABC = 'abcdefghjkmnpqrstuvwxyz23456789', LEN = 8, ID = /^[a-z0-9][\w-]{0,39}$/i;
export const MAX = 4, SILENT = 12000, SIZE = 4000;
const MODES = ['foot', 'bike', 'car', 'fall', 'sit'];
const rnd = n => { let s = ''; while (s.length < n) for (const b of crypto.getRandomValues(new Uint8Array(16))) if (b < 248 && s.length < n) s += ABC[b % 31]; return s; };
const plain = o => !!o && typeof o === 'object' && !Array.isArray(o), num = (v, k) => round(max(-k, min(k, v)) * 1e4) / 1e4;
/* no control characters, nothing invisible or that turns the writing round, and never half a pair */
const str = (s, n) => [...s.slice(0, 200).normalize('NFC').replace(/[\p{C}\p{Zl}\p{Zp}]/gu, '')].slice(0, n).join('');
const flat = (o, n) => { const r = {}; let k = 0; if (!plain(o)) return r; for (const q of Object.keys(o).slice(0, 40)) { if (k >= n) break; if (!/^[a-z][a-z0-9_]{0,11}$/i.test(q) || q in Object.prototype) continue; const v = o[q]; if (typeof v === 'number' && fin(v)) r[q] = num(v, 1e6); else if (typeof v === 'string') r[q] = str(v, 24); else continue; k++; } return r; };
/* the only way in (and out): a new object with known fields, or null when it is nothing to go by */
export function clean(o) { if (!plain(o) || !MODES.includes(o.m)) return null; for (const k of ['x', 'y', 'z', 'a']) if (typeof o[k] !== 'number' || !fin(o[k])) return null;
  const s = { n: typeof o.n === 'string' ? str(o.n, 12).trim() : '', p: o.p ? 1 : 0, m: o.m, x: num(o.x, 2e4), y: num(o.y, 5e3), z: num(o.z, 2e4), a: num(o.a, 1e4), s: Array.isArray(o.s) ? o.s.slice(0, 24).map(v => typeof v === 'number' && fin(v) ? num(v, 1e6) : 0) : [], c: plain(o.c) ? flat(o.c, 10) : null, w: typeof o.w === 'string' && ID.test(o.w) ? o.w : '', u: flat(o.u, 8), h: flat(o.h, 4) };
  return JSON.stringify(s).length > SIZE ? null : s; }
const seqOk = q => Number.isSafeInteger(q) && q >= 0;

export function makeNet({ onData = () => {}, onLeave = () => {}, onChange = () => {} } = {}) {
  let run = 0, car = null, mine = null, q = 0, sentT = 0, beat = 0, quiet = SILENT; const mates = new Map(), gone = new Map(), now = () => performance.now();
  const net = { kind: null, state: 'av', err: '', code: '', me: '', host: false, get count() { return net.state === 'på' ? mates.size + 1 : 0; } };
  const tell = () => { try { onChange(); } catch (e) { console.error(e); } }, set = o => { Object.assign(net, o); tell(); };
  const drop = id => { if (!mates.delete(id)) return; try { onLeave(id); } catch (e) { console.error(e); } tell(); };
  /* one state from one player: old or repeated packets are thrown away. A player that has just left is not brought back by a late packet */
  const hear = (id, n, d) => { if (net.state !== 'på' || !ID.test(id) || id === net.me || !seqOk(n)) return null; const t = now(); if (gone.get(id) > t) return null; gone.delete(id); let m = mates.get(id); if (m && n <= m.q) return null; const s = clean(d); if (!s) return null; const fresh = !m; if (fresh) { if (mates.size >= MAX - 1) return null; mates.set(id, m = {}); } m.q = n; m.t = t; if (fresh) tell(); try { onData(id, s); } catch (e) { console.error(e); } return s; };
  const bye = id => { gone.set(id, now() + 3000); drop(id); };
  const stop = (state, err) => { const c = car; run++; car = null; quiet = SILENT; clearInterval(beat); mine = null; c?.end(); for (const id of [...mates.keys()]) { mates.delete(id); try { onLeave(id); } catch (e) { console.error(e); } } gone.clear(); set({ state, err, host: false, code: state === 'av' ? '' : net.code, me: '' }); };
  const fail = err => stop('fel', err), push = () => { sentT = now(); car?.send(++q, mine); };
  /* a hidden tab draws no pictures and calls no send(), so the last word is repeated here */
  const begin = c => { car = c; clearInterval(beat); beat = setInterval(() => { const t = now(); if (net.state === 'på' && mine && t - sentT > 800) push(); car?.tick?.(t); for (const [id, m] of mates) if (t - m.t > quiet) { if (car?.lost?.(id)) return; drop(id); } }, 1000); };

  // ---- the website: browser to browser
  const peer = async (code, host) => { const my = ++run, live = () => my === run; begin({ send() {}, end() {} }); set({ state: 'kopplar', err: '', code, host, me: '' }); let lib; try { lib = (await import('peerjs')).Peer; } catch { if (live()) fail('Det gick inte att spela ihop i den här webbläsaren.'); return; } if (!live()) return;
    const T = window.TAF_NET, opt = { debug: 0 }; if (plain(T)) for (const k of ['host', 'port', 'path', 'secure', 'config']) if (T[k] !== undefined) opt[k] = T[k];
    const me = host ? code : rnd(LEN), P = new lib(TAG + me, opt), cons = new Map(); let up = null, wait, again = 0, tries = 0;
    const say = (c, o) => { try { if (c.open && !(c.dataChannel?.bufferedAmount > 65536)) c.send(o); } catch {} }, shut = (c, o) => { if (o) say(c, o); setTimeout(() => { try { c.close(); } catch {} }, o ? 300 : 0); };
    const late = s => { clearTimeout(wait); wait = setTimeout(() => live() && net.state === 'kopplar' && fail('Det gick inte att få kontakt. Prova igen, eller ett annat nät.'), s * 1000); }; late(25);
    begin({ send(n, d) { if (host) for (const c of cons.values()) say(c, { i: me, q: n, d }); else if (up) say(up, { q: n, d }); },
      end() { clearTimeout(wait); const l = host ? [...cons.values()] : up ? [up] : []; for (const c of l) say(c, { k: 'hej då' }); const f = () => { try { P.destroy(); } catch {} }; leaving ? f() : setTimeout(f, 300); },
      /* the host stays reachable for new friends also when the matchmaker has been away */
      tick(t) { if (host && !mine) for (const c of cons.values()) say(c, { k: 'hej' }); if (host && P.disconnected && !P.destroyed && t > again) { again = t + 5000; try { P.reconnect(); } catch {} } for (const [id, c] of cons) if (!mates.has(id) && t - c.taf_ > SILENT * 3) { cons.delete(id); shut(c); } },
      lost(id) { if (!host && id === code) { fail('Värden lämnade spelet'); return true; } if (host) for (const c of cons.values()) say(c, { k: 'bort', i: id }); } });
    P.on('error', e => { if (!live()) return; const t = e && e.type; if (t === 'peer-unavailable') { if (!host && net.state === 'kopplar') fail('Det finns inget rum med den koden.'); return; }
      if (t === 'unavailable-id' && net.state === 'kopplar' && host && tries++ < 1) { try { P.destroy(); } catch {} clearTimeout(wait); peer(rnd(LEN), true); return; }
      if (net.state !== 'kopplar') return; /* those already together do not need the matchmaker */ fail(t === 'browser-incompatible' ? 'Det gick inte att spela ihop i den här webbläsaren.' : 'Det gick inte att få kontakt. Kolla nätet och prova igen.'); });
    const away = id => { const c = cons.get(id); if (!c) return; cons.delete(id); bye(id); for (const o of cons.values()) say(o, { k: 'bort', i: id }); };
    if (host) { P.on('open', () => { if (!live()) return; if (net.state === 'kopplar') { clearTimeout(wait); set({ state: 'på', me }); if (mine) push(); } });
      P.on('connection', c => { if (!live()) return c.close(); const id = typeof c.peer === 'string' && c.peer.startsWith(TAG) ? c.peer.slice(TAG.length) : ''; if (!ID.test(id) || id === me || cons.has(id) || c.serialization !== 'json') return c.close(); let n = 0, n0 = 0;
        c.on('open', () => { if (!live()) return c.close(); if (cons.size >= MAX - 1) return shut(c, { k: 'fullt' }); c.taf_ = now(); cons.set(id, c); say(c, { k: 'hej' }); if (mine) push(); });
        c.on('data', m => { if (!live() || cons.get(id) !== c || !plain(m)) return; const t = now(); if (t - n0 > 1000) { n0 = t; n = 0; } if (++n > 90) return; if (m.k === 'hej då') { away(id); return shut(c); } const s = hear(id, m.q, m.d); if (s) { c.taf_ = t; for (const [o, k] of cons) if (o !== id) say(k, { i: id, q: m.q, d: s }); } });
        const off = () => { if (live() && cons.get(id) === c) away(id); }; c.on('close', off); c.on('error', () => {}); }); }
    else P.on('open', () => { if (!live() || up) return; late(20); up = P.connect(TAG + code, { reliable: false, serialization: 'json' });
      up.on('data', m => { if (!live() || !plain(m)) return; { const h = mates.get(code); if (h) h.t = now(); } if (m.k === 'fullt') return fail('Rummet är fullt'); if (m.k === 'hej då') return fail('Värden lämnade spelet'); if (net.state === 'kopplar') { clearTimeout(wait); set({ state: 'på', me }); mates.set(code, { q: -1, t: now() }); tell(); if (mine) push(); } if (m.k === 'bort') { if (typeof m.i === 'string' && m.i !== code) bye(m.i); return; } if (typeof m.i === 'string') hear(m.i, m.q, m.d); });
      up.on('close', () => { if (live()) fail(net.state === 'på' ? 'Värden lämnade spelet' : 'Det gick inte att få kontakt. Prova igen, eller ett annat nät.'); }); up.on('error', () => {}); }); };

  // ---- a claude.ai page: everyone who has it open is in the page's room, those who have pressed the button carry `taf`
  let room = null; const rum = () => { const my = ++run, live = () => my === run, t0 = Date.now(), here = new Map(); let off = null, self = '', shown = false, wait; /* the page tells when somebody closes it; a tab hidden for long may speak only once a minute */ quiet = 75000;
    begin({ send(n, d) { if (shown) room.presence({ taf: { q: n, t: t0, d } }).catch(() => {}); }, end() { clearTimeout(wait); try { off?.(); } catch {} room.presence({ taf: null }).catch(() => {}); } }); set({ state: 'kopplar', err: '', code: '', host: false, me: '' });
    /* the four who came first play */ const look = l => { if (!live()) return; const in_ = [], t = now(); for (const p of l) { if (!p) continue; if (p.sameTab) { self = String(p.peer); continue; } const v = p.presence?.taf; if (p.kind !== 'viewer' || !plain(v) || !seqOk(v.q) || typeof v.t !== 'number' || !fin(v.t) || !ID.test(p.peer)) continue; let h = here.get(p.peer); if (!h) here.set(p.peer, h = { q: -1, t }); if (v.q !== h.q) { h.q = v.q; h.t = t; } if (t - h.t > quiet) continue; in_.push([v.t, p.peer, v]); }
      in_.sort((a, b) => a[0] - b[0] || (a[1] < b[1] ? -1 : 1)); if (net.state !== 'på') return in_; if (in_.filter(e => e[0] < t0 || e[0] === t0 && e[1] < self).length >= MAX) { fail('Rummet är fullt'); return; } const ok = in_.slice(0, MAX - 1), ids = new Set(ok.map(e => e[1])); for (const id of [...mates.keys()]) if (!ids.has(id)) drop(id); for (const id of here.keys()) if (!l.some(p => p && p.peer === id)) here.delete(id);
      const first = !ok.length || t0 < ok[0][0] || t0 === ok[0][0] && self < ok[0][1]; if (first !== net.host || net.me !== self) set({ host: first, me: self }); for (const [, id, v] of ok) hear(id, v.q, v.d); };
    const bad = () => { if (live()) fail('Det gick inte att spela ihop här. Ni behöver vara inloggade på Claude.'); }; try { off = room.onPeers(c => { look(c.peers); }, bad); } catch { return bad(); }
    /* the others need a moment to answer before one can tell whether there is a place left */ const t1 = now(), go = () => { if (!live()) return; if (!room.connected()) { if (now() - t1 > 15000) return bad(); wait = setTimeout(go, 300); return; } const l = look(room.peers()) || []; if (l.length >= MAX) return fail('Rummet är fullt'); shown = true; set({ state: 'på', me: self }); if (mine) push(); look(room.peers()); }; wait = setTimeout(go, 1500); };

  let leaving = false; net.ready = (async () => { const C = window.claude; if (C && typeof C.use === 'function') { try { room = await C.use('room'); } catch {} net.kind = room ? 'rum' : null; } else net.kind = /^https?:$/.test(location.protocol) && typeof RTCPeerConnection === 'function' ? 'peer' : null; tell(); return net.kind; })();
  const start = async (code, host) => { if (net.state === 'kopplar' || net.state === 'på') return; const my = ++run; set({ state: 'kopplar', err: '', code: '', host: false, me: '' }); const k = await net.ready; if (run !== my) return; if (!k) return fail('Det går inte att spela ihop härifrån. Öppna spelet på hemsidan.'); if (k === 'rum') return rum(); return CODE.test(code) ? peer(code, host) : fail('Det finns inget rum med den koden.'); };
  net.create = () => start(rnd(LEN), true);
  /* takes a code or a whole invite link */ net.join = c => start(String(c ?? '').trim().toLowerCase().replace(/^.*#rum=/, ''), false);
  net.leave = () => { if (net.state !== 'av') stop('av', ''); };
  net.send = o => { if (net.state !== 'på' && net.state !== 'kopplar') return; const s = clean(o); if (!s) return; mine = s; if (net.state === 'på') push(); };
  net.link = () => net.kind === 'peer' && net.code && net.state === 'på' ? location.href.split('#')[0] + '#rum=' + net.code : '';
  addEventListener('pagehide', () => { if (net.state === 'av') return; leaving = true; net.leave(); leaving = false; });
  return net; }
const CODE = new RegExp(`^[${ABC}]{${LEN}}$`); makeNet.codeFromUrl = () => { const m = /^#rum=([a-z0-9]+)$/i.exec(location.hash), c = m && m[1].toLowerCase(); return c && CODE.test(c) ? c : ''; };
