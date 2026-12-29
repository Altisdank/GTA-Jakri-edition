const { chromium } = require('playwright'), fs = require('fs'), cp = require('child_process'); (async () => { const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] }), p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => m.type() === 'error' && console.log('LOG', m.text().slice(0, 500))); await p.goto('file://' + __dirname + '/p.html'); await p.waitForFunction('window.ready', null, { timeout: 60000 });
 const V = [[.7, 7.6, 1.7, .72], [2.45, 7.6, 1.8, .72], [1.57, 9, 1.1, .75], [3.14, 7.6, 1.3, .75]];
 for (const k of process.env.K.split(',')) { const a = await p.evaluate(([k, V]) => shoot(k, V), [k, V]); a.forEach((u, i) => fs.writeFileSync(`t_${k}_${i}.jpg`, Buffer.from(u.split(',')[1], 'base64'))); cp.execSync(`python3 -c "from PIL import Image
o=Image.new('RGB',(1360,720))
for i in range(4): o.paste(Image.open('t_${k}_%d.jpg'%i).crop((20,30,700,390)),(i%2*680,i//2*360))
o.save('../../ut/r_${k}.jpg',quality=93)"`); } await b.close(); })();
