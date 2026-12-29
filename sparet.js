// down in the railway trench: bicycle, car, tank and on foot; land on the track, drive under the bridge, stay inside the sides, get out and in, fly up again, and be hit by a train
const {chromium,devices}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),x=await b.newContext({...devices['Pixel 7 landscape'],deviceScaleFactor:1}),p=await x.newPage();p.on('pageerror',e=>console.log('ERR',e.stack.slice(0,500)));await p.goto('file://'+process.argv[2]);await p.waitForFunction(()=>window.twin,null,{timeout:120000});await p.waitForTimeout(500);
for(const m of (process.argv[3]||'fot,cykel,bil,tank').split(',')){const r=await p.evaluate(m=>{const T=twin,G=T.G,F=G.F,K=T.K,o=[];T.renderer.setAnimationLoop(null);const hold=()=>{for(const t of T.life.trains){t.sv??=t.on;t.on=false}};
for(const k in K)K[k]=0;T.sim(.2,true);while(G.mode==='fall')T.sim(1,true);for(const k of['fly','car','god'])if(G.cheats[k])G.cheat(k,false);if(G.mode!=='foot'){(G.car||T.me).fy=0;if(G.car)G.car.vx=G.car.vz=0;T.me.v=0;G.act();T.sim(.2,true)}F.y=0;
if(m==='cykel'){F.x=T.me.x+.6;F.z=T.me.z;T.me.fy=0;F.y=0;T.sim(.05,true);G.act()}
if(m==='bil'||m==='tank'){const q=T.life.cars.find(q=>m==='tank'?q.full||q.tank:q.st&&!q.off&&!q.tank&&!q.full&&!q.klipp);if(m==='tank')G.tank.key=true;F.x=q.x+Math.cos(q.a)*1.6;F.z=q.z-Math.sin(q.a)*1.6;T.sim(.05,true);G.act();T.sim(.1,true);o.push('  fordon: '+(G.car.tank?'pansarvagn':'bil'))}
G.cheat('god',true);G.cheat(m==='fot'?'fly':'car',true);
const at=()=>G.mode==='foot'||G.mode==='fall'?F:G.car||T.me,y=()=>G.mode==='foot'||G.mode==='fall'?F.y:at().fy||0,put=(x,z,h,a)=>{const c=at();c.x=x;c.z=z;c.a=a;if(c===F){F.y=h;F.vx=F.vz=F.vy=0;F.on=false;F.air=true}else{c.fy=h;c.fvy=0;c.vx=c.vz=0;c.v=0;c.r=0;c.st_=0}G.yaw=a};
const st=n=>o.push('  '+n+': '+G.mode+' '+at().x.toFixed(0)+','+at().z.toFixed(0)+' y '+y().toFixed(2)+' fart '+(at().v??Math.hypot(F.vx,F.vz)).toFixed(1));
const go=(n,s)=>{let nan=0;for(let i=0;i<s*20;i++){hold();T.frame(1/20)}st(n)};const eye=v=>{if(G.mode==='foot')G.pitch=v;else G.fp=v};
/* along the track towards the bridge */const B=[-29.3,182],A=[33,107],dir=Math.atan2(B[0]-A[0],B[1]-A[1]);
put(A[0],A[1],6,dir);go('ovanför',.1);eye(-.9);K.KeyW=1;go('blick ner',2.5);K.KeyW=0;go('står',1);put(A[0],A[1],-4.4,dir);K.KeyW=1;go('kör längs spåret',4);let mn=9,mx=-9;for(let i=0;i<240;i++){hold();T.frame(1/20);mn=Math.min(mn,y());mx=Math.max(mx,y())}st('vidare, y '+mn.toFixed(2)+' till '+mx.toFixed(2));
K.KeyW=0;K.KeyS=1;T.sim(1.5,true);K.KeyS=0;put(A[0],A[1],-4.4,dir+1.57);K.KeyW=1;go('rakt mot kanten',4);K.KeyW=0;put(A[0],A[1],-4.4,dir);go('still',1);
T.view(.5);T.view(.5);T.draw();const img=T.renderer.domElement.toDataURL('image/png');
if(m!=='fot'){G.act();go('kliver av',.5);o.push('  nära: '+JSON.stringify(G.near&&(G.near.bike?'cykeln':G.near.c?'bilen':'annat')));G.act();go('på igen',.3)}
K.UP=1;go('håller Upp',1.5);K.UP=0;
put(A[0],A[1],-4.4,dir);T.sim(.1,true);for(const t of T.life.trains)t.on=t.sv;let hit=0,mode0=G.mode;for(let i=0;i<20&&!hit;i++){const t=T.life.trains.find(t=>t.on&&t.v>2&&t.cars[0].x!==undefined);if(!t){T.sim(1,true);continue}const q=t.cars[0],d=t.dir*13;put(q.x+Math.sin(q.a)*d,q.z+Math.cos(q.a)*d,-4.4,q.a);for(let j=0;j<40&&!hit;j++){T.frame(1/20);if(G.mode==='fall')hit=1}}
o.push('  tåg: '+(hit?'påkörd':'INTE påkörd'));for(let i=0;i<8;i++)T.sim(1,true);st('efter tåget');return {o:o.join('\n'),img}},m);console.log(m+'\n'+r.o);require('fs').writeFileSync(`${process.env.TMP_||'/tmp'}/sp_${m}.png`,Buffer.from(r.img.split(',')[1],'base64'))}
await b.close()})()
