// open places near the shopping street: distance to the nearest wall on a 2 m grid, and a drawn map
const { chromium } = require('playwright'); (async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1000, height: 1000 } }); const fs = require('fs'), s = fs.readFileSync(__dirname + '/jakriborg.html', 'utf8');
await p.goto('file://' + __dirname + '/jakriborg.html?jul=1'); await p.waitForFunction(() => window.twin && twin.G, null, { timeout: 50000 });
console.log(await p.evaluate(() => { twin.renderer.setAnimationLoop(null); const C = twin.CITY; return C ? 'city' : Object.keys(twin).join(' '); })); await b.close(); })();
