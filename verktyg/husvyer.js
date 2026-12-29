// node v.js html outprefix views [mobil] [WxH] [hour] ; views: names comma sep or all
const { chromium, devices } = require('playwright'), fs = require('fs');
const [,, html, out, vs = 'all', mob = 'dator', size = '1280x720', hr = '16.67', kind = 'sol'] = process.argv;
const V = { bugg: [10, 1.7, 1, -1, 0], start: 'start', mat: ['mat', 11, 3], pizza: ['pizza', 11, -3], cafe: ['cafe', 9, 3], nara: ['cafe', 4.2, 5], hansa: 'hansa', port: 'port', gata: ['pizza', 3.5, 12, 1.1], tak: 'tak', far: 'far', ost: 'ost' };
(async () => { const [W, H] = size.split('x').map(Number), b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
 const ctx = await b.newContext(mob === 'mobil' ? { ...devices['iPhone 13 landscape'], deviceScaleFactor: 1.5 } : { viewport: { width: W, height: H } }), p = await ctx.newPage();
 p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (m.type() === 'error' || /warn/.test(m.type()) && /THREE|shader/i.test(m.text())) console.log('CON', m.text().slice(0, 900)); });
 await p.goto('file://' + require('path').resolve(html)); await p.waitForFunction(() => window.twin, null, { timeout: 55000 });
 const names = vs === 'all' ? Object.keys(V) : vs.split(',').filter(n => V[n] || /^@/.test(n));
 await p.evaluate(([hr, kind]) => { const T = twin; T.renderer.setAnimationLoop(null); T.SKY.h = hr; T.SKY.pick(kind); T.SKY.left = 999; while (T.later.length) T.later.shift()(); T.sim(.3, true); }, [+hr, kind]);
 for (const n of names) { const r = await p.evaluate(([v, n]) => { const T = twin, G = T.G, C = T.CITY; let x, y = 1.7, z, tx, ty, tz;
   if (n[0] === '@') { [x, y, z, tx, ty, tz] = n.slice(1).split('/').map(Number); }
   else if (v === 'start') { x = T.me.x; z = T.me.z; const a = T.me.a; tx = x + Math.sin(a) * 9; tz = z + Math.cos(a) * 9; ty = 2.6; }
   else if (v === 'hansa') { x = 77.2 + 56.05*.8857 + 10.88*.4642 - 20*.8857 + 14*.4642; z = -59.34+56.05*.4642-10.88*.8857 - 20*.4642 - 14*.8857; tx = x - 9 - 12*.4642; tz = z - 5 + 12*.8857; ty = 4; }
   else if (v === 'port') { x = 77.2 + 56.05*.8857 + 10.88*.4642 - 49*.8857 + 6*.4642; z = -59.34+56.05*.4642-10.88*.8857 - 49*.4642 - 6*.8857; tx = x - 6*.4642-1; tz = z + 6*.8857; ty = 2.6; }
   else if (v === 'tak') { const d = T.W.doors.pizza; x = d.x; z = d.z; y = 24; tx = x + 28; tz = z + 22; ty = 5; }
   else if (v === 'far') { x = 300; z = 700; y = 20; tx = 380; tz = 760; ty = 5; }
   else if (v === 'ost') { x = 110; z = -8; tx = 140; tz = 12; ty = 4; const e = C.buildings.filter(b => b.e && b.A > 60 && b.A < 300)[3]; x = e.x + 12; z = e.z + 14; tx = e.x; tz = e.z; }
   else if (typeof v[0] === 'string') { const d = T.W.doors[v[0]], s = Math.sin(d.a), c = Math.cos(d.a), f = v[1], l = v[2]; x = d.x + s * f + c * l; z = d.z + c * f - s * l; const q = v[3] || 0; tx = d.x - c * l * (q ? 1.6 : .2); tz = d.z + s * l * (q ? 1.6 : .2); ty = 3; }
   else { x = v[0]; y = v[1]; z = v[2]; tx = x + Math.sin(v[3]) * 9; tz = z + Math.cos(v[3]) * 9; ty = y + 1.2 + v[4]; }
   G.F && Object.assign(G.F, { x, z }); if (G.mode === 'foot') ; T.me.x = x - (tx-x)*.15; T.me.z = z - (tz-z)*.15; T.sim(.05, true); T.view(.02); T.cam.position.set(x, y, z); T.cam.lookAt(tx, ty, tz); T.cam.updateMatrixWorld(); T.scene.traverse(o => { if (o.isLOD) o.update(T.cam); });
   T.renderer.shadowMap.needsUpdate = true; T.renderer.info.autoReset = false; const px = new Uint8Array(4), gl = T.renderer.getContext(); T.draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); T.info.reset(); const ts = []; for (let i = 0; i < 3; i++) { T.info.reset(); const t = performance.now(); T.draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); ts.push(performance.now() - t); }
   const c = T.info.render.calls, tr = T.info.render.triangles; T.draw(); return { u: T.renderer.domElement.toDataURL('image/jpeg', .93), c, tr, ms: Math.round(Math.min(...ts)), at: [x, z].map(e => +e.toFixed(1)) }; }, [V[n], n]);
  const fn = n[0] === '@' ? 'x' + names.indexOf(n) : n; fs.writeFileSync(`${out}_${fn}.jpg`, Buffer.from(r.u.split(',')[1], 'base64')); console.log(fn, r.c, r.tr, r.ms + 'ms', r.at.join()); }
 console.log(JSON.stringify(await p.evaluate(() => twin.scene.userData.fasad || 0))); await b.close(); })();
