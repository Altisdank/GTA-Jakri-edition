// two players on the published test page, through the server on the internet.  node online.js <url of the page>
const { chromium } = require('playwright'), wait = ms => new Promise(r => setTimeout(r, ms)); let bad = 0; const ok = (n, v, x = '') => { if (!v) bad++; console.log(v ? 'ok ' : 'FEL', n, typeof x === 'string' ? x : JSON.stringify(x)); };
(async () => { const room = 'p' + Math.random().toString(36).slice(2, 6), br = await chromium.launch({ args: ['--use-gl=angle'] }), errs = [];
  const open = async namn => { const p = await (await br.newContext()).newPage(); await p.setViewportSize({ width: 800, height: 520 }); p.on('pageerror', e => errs.push(namn + ' ' + e.message)); await p.goto(process.argv[2] + `?rum=${room}&namn=${namn}`); await p.waitForFunction(() => window.twin && twin.G, null, { timeout: 240000 }); return p; };
  const a = await open('Ett'), b = await open('Tva'), t0 = Date.now();
  const both = await Promise.all([a, b].map(p => p.waitForFunction(() => twin.G.net?.lobby?.players.length === 2, null, { timeout: 120000 }).then(() => 1, () => 0)));
  ok('båda i lobbyn över internet', both.every(Boolean), Math.round((Date.now() - t0) / 1000) + ' s'); await a.screenshot({ path: 'ut/o_lobby.png' });
  await a.locator('#lobstart').click(); const on = await Promise.all([a, b].map(p => p.waitForFunction(() => twin.G.net.players?.size === 1 && !document.getElementById('lobby'), null, { timeout: 30000 }).then(() => 1, () => 0)));
  ok('spelet startar hos båda och de ser varandra', on.every(Boolean)); await wait(3000); await b.screenshot({ path: 'ut/o_spel.png' });
  ok('inga fel på sidorna', !errs.length, errs); await br.close(); console.log(bad ? 'FEL ' + bad : 'ALLT OK'); process.exit(bad ? 1 : 0); })().catch(e => { console.log('AVBRÖTS', e.message); process.exit(1); });
