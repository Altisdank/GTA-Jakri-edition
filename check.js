// node check.js twin.html shot.png : rides 4 s on the road (screenshot there), then steers wildly for 20 s; proves it moves, never stands in a wall, no page errors, OSM credit visible
const { chromium } = require('playwright'), path = require('path');
(async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage({ viewport: { width: 1100, height: 700 } }), errs = [];
  p.on('pageerror', e => errs.push(e.message)); await p.goto('file://' + path.resolve(process.argv[2])); await p.waitForFunction(() => window.twin, null, { timeout: 60000 });
  const r = await p.evaluate(() => { const T = twin, a = [T.me.x, T.me.z]; let wall = 0; T.K.KeyW = 1; T.sim(4); document.getElementById('help').style.display = 'none';
    const mid = { ...T.me }; for (let i = 0; i < 40; i++) { T.K.KeyA = i % 5 === 3 ? 1 : 0; T.sim(.5); if (T.blocked(T.me.x, T.me.z)) wall++; } const moved = Math.hypot(mid.x - a[0], mid.z - a[1]) | 0, kmh = mid.v * 3.6 | 0; Object.assign(T.me, mid); T.K.KeyA = 0; T.sim(.05);
    return { moved, kmh, wall, draws: T.info.render.calls, tris: T.info.render.triangles, credit: document.getElementById('osm').textContent }; });
  await p.screenshot({ path: process.argv[3] || 'shot.png' }); await b.close(); console.log(JSON.stringify(r), errs);
  if (errs.length || r.moved < 10 || r.wall || !/OpenStreetMap/.test(r.credit)) { console.log('FAIL'); process.exit(1); } console.log('OK'); })();
