// Walks the station in Lund: stairs, both bridges, railings, trains in the way. node lundga.js <html>
const {chromium}=require('playwright');(async()=>{const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader']}),p=await (await b.newContext({viewport:{width:480,height:270}})).newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto('file://'+require('path').resolve(process.argv[2]));await p.waitForFunction(()=>window.twin,null,{timeout:240000});
console.log(await p.evaluate(()=>{const T=twin,G=T.G,F=G.F,O=[3226.2055,-3695.8993],out=[];T.renderer.setAnimationLoop(null);T.me.v=0;G.act();T.sim(.2,true);const at=()=>`${(F.x-O[0]).toFixed(1)},${(F.z-O[1]).toFixed(1)} höjd ${F.y.toFixed(2)}`;
const put=(x,z,y)=>{Object.assign(F,{x:O[0]+x,z:O[1]+z,y,on:true,vx:0,vz:0,vy:0});T.G.cut=1};const go=(x,z,s=40)=>{T.K.KeyW=1;let n=0;for(;n<s*30;n++){const d=[O[0]+x-F.x,O[1]+z-F.z];if(Math.hypot(...d)<.8)break;G.yaw=Math.atan2(d[0],d[1]);G.idle=0;T.sim(1/30,true)}T.K.KeyW=0;return n<s*30?'framme':'FASTNADE'};
const W=(n,l)=>{const r=[];for(const q of l)r.push(go(...q)+' '+at());out.push(n+': '+r.join(' | '))};
put(-29.6,162,.42);W('mittenbron från perrong 2/3 till gatan',[[-30,150],[-31.9,131],[-32,125.6],[-6,122.6],[13,120]]);
put(-95,133,0);W('mittenbron från väster ner till perrong 6',[[-90,132],[-73,130],[-65.6,129.3],[-65.4,133],[-63.5,154]]);
put(-120,-77,0);W('norra bron från Kristallen till perrong 4/5',[[-112,-73],[-85,-61.5],[-67.6,-61.5],[-67.6,-57],[-67.2,-34]]);
put(-40,126,7);T.K.KeyW=1;G.yaw=0;for(let i=0;i<120;i++){G.yaw=0;T.sim(1/30,true)}T.K.KeyW=0;out.push('räcket: '+at()+(F.y>6?' ok':' FEL föll'));
put(3.2,350,0);W('från hallens baksida till perrong 1',[[1,312],[-.6,294],[-2.4,274],[-4,262]]);out.push('text på perrong 1: '+(G.near&&G.near.t));
T.frame(1/60);const m=T.Shop.lund.lines;out.push('tåg: '+m.length+' '+m.map(t=>t.w.filter(w=>w.b.visible).length+' vagnar, '+Math.round(t.d)+' av '+Math.round(t.l)));
{const w=T.life.folk.filter(f=>!f.off&&T.Shop.lund.floor(f.x,f.z,1)>.3);out.push('folk på perrongerna: '+w.length)}
{let lo=9;m[0].w[2].b.updateMatrixWorld(true);m[0].w[2].b.traverse(o=>{if(!o.isMesh||!o.geometry.attributes.position||o.isInstancedMesh)return;const P=o.geometry.attributes.position,v=o.position.clone();for(let i=0;i<P.count;i++){v.fromBufferAttribute(P,i).applyMatrix4(o.matrixWorld);lo=Math.min(lo,v.y)}});out.push('hjulens underkant: '+lo.toFixed(3))}
T.renderer.info.autoReset=false;T.renderer.info.reset();T.lux.render(1/60);const I=T.renderer.info;out.push('ritning: '+I.render.calls+' delar, '+I.render.triangles+' trianglar');return out.join('\n')}));await b.close()})();
