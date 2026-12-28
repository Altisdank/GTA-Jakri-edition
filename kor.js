// real touches: one-thumb driving, near-miss of the pedal, look swipe, stick speeds; then the adapt() logic with made-up frame times
const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']});const p=await(await b.newContext({...devices['Pixel 7'],deviceScaleFactor:1})).newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+(process.argv[2]||__dirname)+'/jakriborg.html');await p.waitForFunction(()=>window.twin,null,{timeout:50000});const c=await p.context().newCDPSession(p),T=(type,...q)=>c.send('Input.dispatchTouchEvent',{type,touchPoints:q});
// freeze the picture loop so the software renderer does not eat the test; the game itself is stepped by hand
await p.evaluate(()=>{const T=twin;T.renderer.setAnimationLoop(null);window.go=s=>{for(let i=0;i<s*60;i++)T.frame(1/60,false)}});
const go=s=>p.evaluate(s=>go(s),s),st=()=>p.evaluate(()=>{const G=twin.G;return{m:G.mode,v:+(G.mode==='foot'?Math.hypot(G.F.vx,G.F.vz):G.pl.v).toFixed(1),a:+(G.pl.a*57.3).toFixed(0),yaw:+((G.yaw||0)*57.3).toFixed(0),s:+twin.I.steer.toFixed(2),g:twin.I.gas,b:twin.I.brk}});
const hold=async(n,x,y,dx,dy,s)=>{await T('touchStart',{x,y,id:1});await T('touchMove',{x:x+dx,y:y+dy,id:1});await go(s);console.log(n,JSON.stringify(await st()));await T('touchEnd');};
await hold('cykel fram',90,560,0,-55,2);await hold('cykel fram+vänster',90,560,-35,-45,1);await hold('cykel broms',90,560,0,58,1.5);
await hold('bredvid pedalen',250,420,60,0,.5);
await p.evaluate(()=>{const G=twin.G;go(2);G.act();go(.3)});
for(const q of [10,20,30,40,50,60])await hold('gå '+q+'px',90,560,0,-q,1);
const y0=(await st()).yaw;await T('touchStart',{x:220,y:400,id:1});for(let i=1;i<=12;i++){await T('touchMove',{x:220+i*14,y:400,id:1})}await T('touchEnd');await go(.05);console.log('svep 168 px vred',(await st()).yaw-y0,'grader');
console.log(await p.evaluate(()=>{const T=twin,f=(ms,sec,j=0)=>{for(let t=0;t<sec*1000;t+=ms)T.adapt(ms+(Math.random()-.5)*j);return T.lv};const o={};o.jämna30=f(33.4,40);o.sen16=f(16.7,60);return JSON.stringify(o)}));
console.log(await p.evaluate(()=>{const T=twin,o=[];const cost=()=>[42,36,30,25,19,17,15][T.lv];for(let t=0;t<60000;){const m=cost();T.adapt(m+(Math.random()-.5)*9);t+=m}o.push('långsam mobil lv',T.lv);return o.join(' ')}));
await b.close()})()
