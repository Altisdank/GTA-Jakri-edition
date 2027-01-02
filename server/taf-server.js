#!/usr/bin/env node
// TAF: the small server two or more players meet on. Plain Node, nothing to install.   node server/taf-server.js
// It owns what must have one answer: who sits where, the game clock, shared events, and where cars that somebody has touched stand. Everything else is described in docs/MULTIPLAYER.md.
// Whatever a client sends is checked here (size, type, range, rate) and built anew before it goes to anybody else.
'use strict';
const http = require('http'), net = require('net'), fs = require('fs'), path = require('path'), { createHash, randomBytes } = require('crypto');
const VERSION = 1, MOST = 4 /* players in a room (the owner's number) */, ROOMS = 50, CONNS = 100, GRACE = 10e3, KEEP = 600e3, EMPTY = 60e3 /* a game everybody has left is over */, BIG = 8192, RATE = 60, BURST = 120, EVENTS = 32;
const num = (v, lo, hi) => typeof v === 'number' && v >= lo && v <= hi, int = (v, lo, hi) => Number.isInteger(v) && v >= lo && v <= hi, ID = /^[a-z0-9_-]{1,32}$/i;
const nums = (a, n) => Array.isArray(a) && a.length === n && a.every(v => num(v, -1e5, 1e5)), spot = (x, y, z, a) => num(x, -2e4, 2e4) && num(y, -60, 600) && num(z, -2e4, 2e4) && num(a, -1e5, 1e5);
/* modes: 0 on foot, 1 bicycle, 2 driving, 3 riding along, 4 falling; how many numbers each one brings */
const FIELDS = [9, 10, 11, 0, 33];

/* ---- WebSocket, as much as a browser needs (RFC 6455) ---- */
function upgrade(req, sock, onText, onClose) {
  const key = req.headers['sec-websocket-key']; if (!key || req.headers['sec-websocket-version'] !== '13') return sock.end('HTTP/1.1 400 Bad Request\r\n\r\n');
  sock.write('HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: ' + createHash('sha1').update(key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').digest('base64') + '\r\n\r\n'); sock.setNoDelay(true);
  let buf = Buffer.alloc(0), parts = [], size = 0, over = false;
  const frame = (op, data) => { const n = data.length, h = n < 126 ? Buffer.from([128 | op, n]) : n < 65536 ? Buffer.from([128 | op, 126, n >> 8, n & 255]) : (() => { const b = Buffer.alloc(10); b[0] = 128 | op; b[1] = 127; b.writeBigUInt64BE(BigInt(n), 2); return b; })(); if (!over && sock.writable) sock.write(Buffer.concat([h, data])); };
  const ws = { seen: Date.now(), send(o) { if (sock.writableLength > 1 << 20) return ws.close(1008, 'slow'); frame(1, Buffer.from(typeof o === 'string' ? o : JSON.stringify(o))); }, ping() { frame(9, Buffer.alloc(0)); }, close(code = 1000, why = '') { if (over) return; const b = Buffer.alloc(2 + Buffer.byteLength(why)); b.writeUInt16BE(code); b.write(why, 2); frame(8, b); done(); } };
  const done = () => { if (over) return; over = true; sock.end(); setTimeout(() => sock.destroy(), 500).unref(); onClose(ws); };
  sock.on('data', d => { if (over) return; ws.seen = Date.now(); buf = buf.length ? Buffer.concat([buf, d]) : d;
    while (buf.length >= 2 && !over) { const fin = buf[0] & 128, op = buf[0] & 15; let n = buf[1] & 127, at = 2; if (buf[0] & 112 || !(buf[1] & 128)) return ws.close(1002); if (n === 126) { if (buf.length < 4) return; n = buf.readUInt16BE(2); at = 4; } else if (n === 127) return ws.close(1009); if (n > BIG || size + n > BIG) return ws.close(1009); if (buf.length < at + 4 + n) return;
      const data = Buffer.from(buf.subarray(at + 4, at + 4 + n)); for (let i = 0; i < n; i++) data[i] ^= buf[at + (i & 3)]; buf = buf.subarray(at + 4 + n);
      if (op === 8) return ws.close(1000); if (op === 9) { if (n > 125 || sock.writableLength > 1 << 20) return ws.close(1008, 'slow'); frame(10, data); continue; } if (op === 10) continue; if (op > 2) return ws.close(1002); if (op === 0 ? !parts.length : parts.length) return ws.close(1002);
      parts.push(data); size += n; if (!fin) { if (parts.length > 64) return ws.close(1009); continue; } const text = Buffer.concat(parts).toString('utf8'); parts = []; size = 0; onText(ws, text); } });
  sock.on('error', done); sock.on('close', done); sock.on('end', done); return ws; }

/* ---- rooms ---- */
const clean = s => typeof s === 'string' ? [...s.normalize('NFC').replace(/[^\p{L}\p{N} ._-]/gu, '').trim()].slice(0, 16).join('') : '';
function makeRooms() {
  const rooms = new Map();
  /* the four figures a player can be (FIGS in src/hjalte.js); anything else is no choice */ const FIGS = ['bla', 'rod', 'gron', 'gul'], fig = f => FIGS.includes(f) ? f : '';
  const face = p => ({ id: p.id, slot: p.slot, name: p.name, fig: p.fig || '', away: p.ws ? 0 : 1 }), all = (R, o, but) => { const t = JSON.stringify(o); for (const p of R.players.values()) if (p.ws && p !== but) p.ws.send(t); };
  const carOut = r => ({ c: r.c, s: r.s, x: r.x, y: r.y, z: r.z, a: r.a, tk: r.tk }), tell = (R, r, but) => all(R, { t: 'car', r: carOut(r) }, but);
  const seatOf = (R, id) => { for (const r of R.cars.values()) { const k = r.s.indexOf(id); if (k >= 0) return [r, k]; } return [null, -1]; };
  const stand = (R, p) => { const [r, k] = seatOf(R, p.id); if (r) { r.s[k] = null; tell(R, r); } };
  const drop = (R, p) => { stand(R, p); if (p.here) { p.here = false; all(R, { t: 'left', id: p.id }); } };
  const active = p => p && p.ws && Date.now() - p.heard < 3000, host = R => { const now = R.players.get(R.host); if (active(now)) return; const q = [...R.players.values()].find(active) || (now && now.ws ? now : [...R.players.values()].find(p => p.ws)); if (q && q.id !== R.host) { R.host = q.id; all(R, { t: 'host', id: q.id }); } };

  function hello(ws, m) {
    const no = why => { ws.send({ t: 'no', why }); ws.close(4000, why); };
    if (m.v !== VERSION) return no('version'); if (typeof m.rum !== 'string' || !ID.test(m.rum)) return no('room'); if (!int(m.nc, 1, 2000) || !int(m.nf, 1, 5000)) return no('hello');
    let R = rooms.get(m.rum); if (!R) { /* a mistyped code must not open a room of its own */ if (m.join) return no('none'); if (rooms.size >= ROOMS) return no('full'); R = { id: m.rum, nc: m.nc, nf: m.nf, t0: Date.now(), h0: num(m.h, 0, 24) ? m.h : 12, players: new Map(), cars: new Map(), events: new Map(), world: null, host: null, empty: 0, on: false /* false: the lobby, true: the game has started */ }; rooms.set(m.rum, R); }
    /* the numbers of cars and people are the same only in the same build of the game */ if (R.nc !== m.nc || R.nf !== m.nf) return no('build');
    let p = typeof m.id === 'string' ? R.players.get(m.id) : null, back = false; if (p && p.token !== m.token) p = null;
    if (p) { back = true; if (p.ws) { const old = p.ws; p.ws = null; old.p = null; old.close(4001, 'replaced'); } if (m.fresh) stand(R, p); }
    else { /* nobody new in the middle of a game; whoever lost the line has his key and comes back above */ if (R.on) return no('started'); if (R.players.size >= MOST) return no('full');
      const used = new Set([...R.players.values()].map(q => q.slot)); let slot = 0; while (used.has(slot)) slot++; p = { id: randomBytes(4).toString('hex'), token: randomBytes(16).toString('hex'), slot, state: null }; R.players.set(p.id, p); }
    p.name = clean(m.namn) || p.name || 'Spelare ' + (p.slot + 1); p.fig = fig(m.figur) || p.fig || ''; p.ws = ws; p.heard = Date.now(); p.here = true; ws.R = R; ws.p = p; R.empty = 0; if (!R.on) return lobby(R); host(R);
    welcome(R, p, back && m.fresh); all(R, { t: 'join', p: face(p) }, p); }
  const welcome = (R, p, back) => p.ws.send({ t: 'welcome', id: p.id, token: p.token, slot: p.slot, now: Date.now(), h0: R.h0, t0: R.t0, host: R.host, back: back ? p.state : null, players: [...R.players.values()].filter(q => q !== p && q.here).map(q => ({ ...face(q), s: q.state })), cars: [...R.cars.values()].map(carOut), events: [...R.events.values()], world: R.world });
  /* the lobby: everybody in it gets the whole list each time it changes. The one who has been there longest starts the game */
  const boss = R => R.players.values().next().value, lobby = R => { for (const p of R.players.values()) p.ws.send({ t: 'lobby', id: p.id, token: p.token, boss: boss(R).id, most: MOST, players: [...R.players.values()].map(face) }); };

  const LOBBY = {
    ping: () => {}, namn(R, p, m) { const n = clean(m.namn); if (n) { p.name = n; lobby(R); } }, figur(R, p, m) { const f = fig(m.figur); if (f) { p.fig = f; lobby(R); } },
    go(R, p) { if (p !== boss(R)) return; R.on = true; R.t0 = Date.now(); for (const q of R.players.values()) q.heard = R.t0; host(R); for (const q of R.players.values()) welcome(R, q, false); } };
  const ON = {
    ping: (R, p, m) => { if (num(m.c, 0, 1e15)) p.ws.send({ t: 'pong', c: m.c, now: Date.now() }); },
    /* where somebody is. Only the one who has the wheel can move a car */
    s(R, p, m) { if (!int(m.m, 0, 4) || !spot(m.x, m.y, m.z, m.a) || !num(m.v, -300, 300) || !nums(m.d, FIELDS[m.m]) || !nums(m.b, 4) || !num(m.ts, 0, 1e15)) return 1; const [r, k] = seatOf(R, p.id); if (m.m === 2 && k !== 0 || m.m === 3 && k !== 1) return; const now = Date.now(); p.heard = now;
      const s = p.state = { ts: Math.max(now - 1000, Math.min(now, m.ts)), m: m.m, x: m.x, y: m.y, z: m.z, a: m.a, v: m.v, d: m.d, b: m.b }; if (m.m === 2) { Object.assign(r, { x: m.x, y: m.y, z: m.z, a: m.a }); if (m.d[8]) r.tk = 1; } all(R, { t: 's', id: p.id, s }, p); },
    sit(R, p, m) { if (!int(m.c, 0, R.nc - 1) || !int(m.k, 0, 1) || !spot(m.x, m.y, m.z, m.a)) return 1; let r = R.cars.get(m.c); const [o, j] = seatOf(R, p.id), no = why => p.ws.send({ t: 'sit', ok: 0, c: m.c, k: m.k, why });
      if (r && r.s[m.k] && r.s[m.k] !== p.id) return no('taken'); if (m.k === 1 && !(r && r.s[0] && r.s[0] !== p.id)) return no('nobody'); if (r && Math.hypot(r.x - m.x, r.z - m.z) > 20 && r.s[0]) return no('far');
      if (o && (o !== r || j !== m.k)) { o.s[j] = null; if (o !== r) tell(R, o); } if (!r) R.cars.set(m.c, r = { c: m.c, s: [null, null], tk: 0 }); if (!r.s[0]) Object.assign(r, { x: m.x, y: m.y, z: m.z, a: m.a }); r.s[m.k] = p.id; p.ws.send({ t: 'sit', ok: 1, c: m.c, k: m.k }); tell(R, r); },
    out(R, p) { stand(R, p); },
    /* a car nobody drives has been moved: pushed, or left rolling */
    push(R, p, m) { if (!int(m.c, 0, R.nc - 1) || !spot(m.x, m.y, m.z, m.a)) return 1; let r = R.cars.get(m.c); if (r && r.s[0] || !p.state || Math.hypot(p.state.x - m.x, p.state.z - m.z) > 90) return; if (!r) R.cars.set(m.c, r = { c: m.c, s: [null, null], tk: 0 }); Object.assign(r, { x: m.x, y: m.y, z: m.z, a: m.a }); tell(R, r, p); },
    /* traffic and walkers, from the one client that is the host */
    w(R, p, m) { if (p.id !== R.host) return; const ok = (l, n, most) => Array.isArray(l) && l.length <= most && l.every(q => Array.isArray(q) && q.length === 3 && int(q[0], 0, n - 1) && num(q[1], -10, 1e5) && num(q[2], -60, 60)); if (!ok(m.c, R.nc, 80) || !ok(m.f, R.nf, 200) || typeof m.w !== 'string' || !/^[a-z]{1,8}$/.test(m.w)) return 1; R.world = { w: m.w, c: m.c, f: m.f, at: Date.now() }; all(R, { t: 'w', ...R.world }, p); },
    /* the police chasing a player, so the others see them too: up to 3 cars and 6 officers, each [x, z, a, v]; only passed on */
    k(R, p, m) { const ok = (l, most) => Array.isArray(l) && l.length <= most && l.every(q => nums(q, 4) && num(q[0], -2e4, 2e4) && num(q[1], -2e4, 2e4)); if (!ok(m.c, 3) || !ok(m.f, 6)) return 1; all(R, { t: 'k', id: p.id, c: m.c, f: m.f }, p); },
    /* shared events: a change counts only if the sender knew the phase it started from, so of two who act at once exactly one gets through */
    ev(R, p, m) { if (typeof m.id !== 'string' || !ID.test(m.id) || !int(m.from, 0, 99) || !int(m.phase, 0, 99) || !int(m.q, 0, 1e9) || m.out !== null && !(typeof m.out === 'string' && ID.test(m.out))) return 1; const data = m.data === null || typeof m.data === 'object' && JSON.stringify(m.data).length <= 2000 ? m.data : undefined; if (data === undefined) return 1;
      const e = R.events.get(m.id); if ((e ? e.phase : 0) !== m.from || !e && R.events.size >= EVENTS) return p.ws.send({ t: 'evno', q: m.q, e: e || null }); const n = { id: m.id, phase: m.phase, start: Date.now(), out: m.out, by: p.id, data }; R.events.set(m.id, n); p.ws.send({ t: 'evok', q: m.q }); all(R, { t: 'ev', e: n }); } };

  const api = { rooms,
    text(ws, text) { const now = Date.now(); ws.tok = Math.min(BURST, (ws.tok ?? BURST) + (now - (ws.tokT ?? now)) / 1000 * RATE); ws.tokT = now; if (--ws.tok < 0) return ws.close(1008, 'rate'); let m; try { m = JSON.parse(text); } catch { return ws.close(1007); } if (!m || typeof m !== 'object' || Array.isArray(m)) return ws.close(1007);
      if (!ws.p) return m.t === 'hello' ? hello(ws, m) : ws.close(1008, 'hello'); const T = ws.R.on ? ON : LOBBY, f = Object.hasOwn(T, m.t) && T[m.t]; /* now and then something broken is thrown away, many in a row is not a player */ let bad = !f; if (f) try { bad = f(ws.R, ws.p, m); } catch { bad = true; } if (bad) { if (m.t === 'ev' && int(m.q, 0, 1e9)) ws.send({ t: 'evno', q: m.q, e: null }); if ((ws.bad = (ws.bad || 0) + 1) > 20) ws.close(1008, 'bad'); } },
    gone(ws) { const p = ws.p, R = ws.R; if (!p || p.ws !== ws) return; if (!R.on) { R.players.delete(p.id); return R.players.size ? lobby(R) : rooms.delete(R.id); } p.ws = null; p.gone = Date.now(); all(R, { t: 'away', id: p.id }); host(R); },
    tick() { const now = Date.now(); for (const R of rooms.values()) { if (R.on) host(R); let here = 0; for (const p of R.players.values()) { if (p.ws) { here++; if (now - p.ws.seen > 15e3) p.ws.close(1001, 'silent'); continue; } if (p.here && now - p.gone > GRACE) drop(R, p); if (now - p.gone > KEEP) R.players.delete(p.id); } if (here) R.empty = 0; else if (!R.empty) R.empty = now; else if (now - R.empty > EMPTY) rooms.delete(R.id); } } };
  return api; }

function start({ port = 8787, host = '127.0.0.1', file, mobil, origins = [] } = {}) {
  const G = makeRooms(), open = new Set(), page = file || [path.join(__dirname, '../ut/jakriborg.html'), path.join(__dirname, '../jakriborg.html')].find(f => fs.existsSync(f)), phone = mobil || (page && [path.join(path.dirname(page), 'mobil.html')].find(f => fs.existsSync(f)));
  /* a page on some other site must not be able to talk to a server on this computer. The page's own address counts only as a number: a name can be pointed here by a stranger. A page from disk says 'null', and so does a hidden frame on any site: --origin null lets both in */
  const may = req => { const o = req.headers.origin; if (!o || origins.includes(o)) return true; try { const u = new URL(o); return ['localhost', '127.0.0.1', '[::1]'].includes(u.hostname) || u.host === req.headers.host && net.isIP(u.hostname.replace(/^\[|\]$/g, '')) > 0; } catch { return false; } };
  const srv = http.createServer((req, res) => { const p = req.url.split('?')[0], f = p === '/' ? page : p === '/mobil' || p === '/mobil.html' ? phone : null; if (req.method !== 'GET' || !f) { /* a server with no game beside it, on a hosting service: a short answer on / shows it is up */ if (p === '/' && req.method === 'GET') { res.writeHead(200, { 'Content-Type': 'text/plain; charset=utf-8' }); return res.end('TAF server ' + VERSION + ', rooms: ' + G.rooms.size); } res.writeHead(404); return res.end('Not found'); } res.writeHead(200, { 'Content-Type': 'text/html; charset=utf-8', 'X-Content-Type-Options': 'nosniff' }); fs.createReadStream(f).on('error', () => res.destroy()).pipe(res); });
  srv.on('upgrade', (req, sock) => { sock.on('error', () => {}); if (!may(req) || open.size >= CONNS) return sock.end('HTTP/1.1 403 Forbidden\r\n\r\n'); const ws = upgrade(req, sock, G.text, w => { open.delete(w); G.gone(w); }); if (ws && ws.send) { open.add(ws); setTimeout(() => { if (!ws.p) ws.close(1008, 'hello'); }, 5000).unref(); } });
  const t1 = setInterval(G.tick, 1000), t2 = setInterval(() => { for (const w of open) w.ping(); }, 5000);
  return new Promise((ok, no) => { srv.on('error', no); srv.listen(port, host, () => ok({ port: srv.address().port, page, phone, rooms: G.rooms, stop() { clearInterval(t1); clearInterval(t2); for (const w of [...open]) w.close(1001); srv.close(); srv.closeAllConnections?.(); } })); }); }
module.exports = { start };

if (require.main === module) { const A = process.argv.slice(2), arg = n => { const i = A.indexOf('--' + n); return i < 0 ? undefined : A[i + 1]; }, host = arg('host') || (process.env.PORT ? '0.0.0.0' /* a hosting service gives the port */ : '127.0.0.1');
  start({ port: +(arg('port') || process.env.PORT || 8787), host, file: arg('file'), mobil: arg('mobil'), origins: ((arg('origin') || process.env.ORIGIN || '') + (process.env.PORT ? ',https://altisdank.com,https://altisdank.github.io' /* the game's own pages, always, on a hosting service */ : '')).split(',').filter(Boolean) }).then(s => { const at = `${host}:${s.port}`; console.log(`TAF server on ${at}` + (host === '127.0.0.1' ? ' (this computer only)' : ' (open to others)') + (s.page ? `\nPlay: http://${host === '0.0.0.0' ? 'localhost:' + s.port : at}/?rum=jakri&namn=Ett  and the same address with namn=Tva in another window` + (s.phone ? '\nPhone build: the same address with /mobil before the ?' : '') : `\nNo built game found. Build it, or open your file with ?rum=jakri&server=ws://${at}`)); }, e => { console.error(e.message); process.exit(1); }); }
