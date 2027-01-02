// Time of day and weather: one day in the game is one hour for real. Sun, moon, stars, clouds, rain, snow, wind, wet and white ground, lit windows and lamps.
import { light, phone } from './latt.js';
import * as THREE from 'three';
import { cheat } from './cheat.js';
const { sin, cos, min, max, abs, exp, PI, hypot, floor, random: R } = Math, clamp = (x, a, b) => min(b, max(a, x)), sm = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
/* shared by every lit material: [snow on the ground, wet, night, time], [lamps: x y z strength] and the player's headlights */
export const SW = new Float32Array(2), FINE = new Float32Array(2);   // FINE[0]: relief in walls and ground, for computers that manage it
export const NL = 6; const W = new Float32Array(4); export const LP = new Float32Array(NL * 4), HL = new Float32Array(8);   // the lamps, and the headlights of the player's car: also read by the fog in look.js
{ const L = THREE.ShaderLib.standard, add = { wxW: { value: W }, wxL: { value: LP }, wxH: { value: HL }, wxS: { value: SW }, wxQ: { value: FINE } }; Object.assign(L.uniforms, add); Object.assign(THREE.ShaderLib.physical.uniforms, add);
  L.vertexShader = L.vertexShader.replace('#include <common>', '#include <common>\n#ifdef GLASV\nattribute float aL;varying float vL;\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\n#ifdef GLASV\nvL=aL;\n#endif'); THREE.ShaderLib.physical.vertexShader = L.vertexShader;
  const head = `#ifndef GLAS_MASK
#define GLAS_MASK 1.
#endif
#ifndef RELIEF
#define RELIEF .05
#endif
float wxK=1.,wxHt=.5;
#ifdef GLASV
varying float vL;
#endif
uniform vec2 wxQ;uniform vec4 wxW;uniform vec4 wxL[${NL}];uniform vec4 wxH[2];/* whole numbers, so every graphics card gives the same answer: sin() of large numbers does not, and then the noise breaks along the edges of its squares */float wxR(vec2 q){uvec2 u=uvec2(ivec2(floor(q+.5)));uint h=u.x*1597334677u^u.y*3812015801u;h=(h^(h>>15))*2246822519u;h=(h^(h>>13))*3266489917u;return float((h^(h>>16))>>8)*5.9604645e-8;}/* wxR of the four corners at once: the same numbers, but a shader is built in half the time */float wxN(vec2 q){vec2 i=floor(q),f=fract(q);f=f*f*(3.-2.*f);uvec2 u=uvec2(ivec2(floor(i+.5)));uvec4 h=(u.x+uvec4(0u,1u,0u,1u))*1597334677u^(u.y+uvec4(0u,0u,1u,1u))*3812015801u;h=(h^(h>>15))*2246822519u;h=(h^(h>>13))*3266489917u;vec4 r=vec4((h^(h>>16))>>8)*5.9604645e-8;return mix(mix(r.x,r.y,f.x),mix(r.z,r.w,f.x),f.y);}
float wxS_(vec2 q,float k){return wxN(q*.9)*.075+wxN(q*3.7+3.)*.022+wxN(q*13.)*.0045*k;}
#include <common>`;
  L.fragmentShader = L.fragmentShader.replace('#include <common>', head).replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
  #if defined(USE_MAP) && !defined(USE_ALPHATEST) && !defined(GROUND)
  { /* brick, plaster, tiles and stones stand out: the picture's own light and dark is read as height, close to the camera */
    vec2 ux=dFdx(vMapUv),uy=dFdy(vMapUv);vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);float vd=length(vViewPosition),near_=1.-smoothstep(18.,42.,vd);
    if(wxQ.x>0.){/* no branch on the distance: some cards drew black dashes along its edge */const vec3 L_=vec3(.3,.59,.11);float h0=dot(textureGrad(map,vMapUv,ux,uy).rgb,L_),hx=dot(textureGrad(map,vMapUv+ux,ux,uy).rgb,L_)-h0,hy=dot(textureGrad(map,vMapUv+uy,ux,uy).rgb,L_)-h0;vec3 r1=cross(sy,normal),r2=cross(normal,sx);float det=dot(sx,r1);vec3 g=sign(det)*(hx*r1+hy*r2)*RELIEF*near_;vec3 n_=abs(det)*normal-g;float q_=dot(n_,n_);if(q_>1e-20&&q_<1e20)normal=n_*inversesqrt(q_);}
  }
  #endif
  { vec3 wp=transpose(mat3(viewMatrix))*(-vViewPosition)+cameraPosition,wn=normalize(transpose(mat3(viewMatrix))*normal),base=diffuseColor.rgb;
    float up=smoothstep(.45,.85,wn.y);
    if(wp.y<.34&&up>.9){float m=wxN(wp.xz*.09)*.6+wxN(wp.xz*.41+7.)*.4;diffuseColor.rgb*=.80+.40*m;}
    if(wxW.y>.01){float k=wxW.y*(.35+.65*up);diffuseColor.rgb*=1.-.38*k;roughnessFactor=mix(roughnessFactor,min(roughnessFactor,.34),k*up*.75);}
#ifndef TORR
    if(wxW.x>.01){up=smoothstep(.25,.6,wn.y);float n=wxN(wp.xz*.55)*.55+wxN(wp.xz*2.3)*.3+wxN(wp.xz*9.)*.15,c=up*smoothstep(1.-wxW.x*1.25,1.25-wxW.x*1.1,n+wxW.x*.12)*wxK;
#ifdef USE_ALPHATEST
c*=.1;
#endif
vec3 sn_=vec3(.80,.84,.90)*(.70+.42*n);
#ifndef USE_ALPHATEST
      if(wxQ.x>0.){/* drifts and small bumps, bluish in the hollows, and now and then a crystal that catches the light */float vd=length(vViewPosition),k=1.-smoothstep(16.,48.,vd),k2=1.-smoothstep(5.,15.,vd);vec2 q=wp.xz;float h=wxS_(q,k2);vec2 g=vec2(wxS_(q+vec2(.03,0.),k2)-h,wxS_(q+vec2(0.,.03),k2)-h)/.03;vec3 nn=normal-mat3(viewMatrix)*vec3(g.x,0.,g.y)*k*min(c,1.)*1.5;normal=nn*inversesqrt(max(dot(nn,nn),1e-6));
        sn_=mix(sn_,vec3(.86,.89,.94)*mix(vec3(.62,.75,.95),vec3(1.08,1.06,1.03),smoothstep(.025,.085,h)),k*.85);vec2 e=wp.xz*70.,ei=floor(e),ef=fract(e)-.5;float r=wxR(ei),s_=fract(r*91.7+dot(vViewPosition,vec3(1.9,2.7,1.3))*.35);totalEmissiveRadiance+=vec3(1.,.98,.94)*step(.982,r)*smoothstep(.93,1.,s_)*smoothstep(.45,.1,length(ef))*c*(1.-smoothstep(5.,13.,vd))*(1.-wxW.z)*1.6;}
#endif
diffuseColor.rgb=mix(diffuseColor.rgb,sn_,min(c,1.)*.95);roughnessFactor=mix(roughnessFactor,.85,min(c,1.));}
#endif
    if(wxW.z>.01){vec3 add_=vec3(0.);for(int i=0;i<${NL};i++){vec3 d=wxL[i].xyz-wp;float q=dot(d,d);if(q<420.&&wxL[i].w>0.){float l=sqrt(q);add_+=vec3(1.,.54,.20)*1.25*wxL[i].w*(.25+.75*max(dot(wn,d/l),0.))/(1.+q*.15)*(1.-q/420.);}}
      if(wxH[1].w>0.){vec3 d=wp-wxH[0].xyz;float l=length(d);if(l<60.){float k=smoothstep(.86,.985,dot(d/l,wxH[1].xyz));add_+=vec3(1.,.93,.78)*k*wxH[1].w*(.3+.7*max(dot(wn,-d/l),0.))/(1.+l*l*.012)*(1.-l/60.);}}
      totalEmissiveRadiance+=diffuseColor.rgb*add_*wxW.z;
      #ifdef GLAS
        float on_=step(GLAS_RND,.42)*GLAS_MASK,lum_=dot(base,vec3(.3,.59,.11));totalEmissiveRadiance+=mix(vec3(1.,.55,.2),vec3(1.,.78,.5),fract(GLAS_RND*37.))*on_*(1.-smoothstep(.03,.26,lum_))*wxW.z*.8+base*vec3(1.,.66,.34)*on_*wxW.z*.22;
      #endif
    } }`); THREE.ShaderLib.physical.fragmentShader = L.fragmentShader; }
/* a broken number (not a number, endless) in one pixel must never leave the material: glow and motion blur would smear it into black streaks. Read as bits, because compilers may throw a comparison away */
export const BAD = 'bool bad_(vec3 c){uvec3 u=floatBitsToUint(c)&0x7f800000u;return u.x==0x7f800000u||u.y==0x7f800000u||u.z==0x7f800000u;}';
{ const C = THREE.ShaderChunk, q = '#include <opaque_fragment>', L = THREE.ShaderLib.standard; if (!L.fragmentShader.includes(q)) throw Error('opaque_fragment'); L.fragmentShader = L.fragmentShader.replace('void main() {', BAD + '\nvoid main() {').replace(q, 'if (bad_(outgoingLight)) outgoingLight = bad_(diffuseColor.rgb) ? vec3(.2) : diffuseColor.rgb * .4; outgoingLight = clamp(outgoingLight, 0., 6e4);\n' + q); THREE.ShaderLib.physical.fragmentShader = L.fragmentShader; }
/* potted plants are lit from above on both faces, otherwise half the bush is black and the other half pale */
{ const C = THREE.ShaderChunk, q = 'float faceDirection = gl_FrontFacing ? 1.0 : - 1.0;'; if (!C.normal_fragment_begin.includes(q)) throw Error('normal_fragment_begin'); C.normal_fragment_begin = C.normal_fragment_begin.replace(q, '#ifdef UPP\nfloat faceDirection = 1.0;\n#else\n' + q + '\n#endif'); }
/* two shadow maps: a sharp one close by and a coarse one for the whole town, faded into each other so that no edge is seen where the sharp one ends */
{ const C = THREE.ShaderChunk, a = C.lights_fragment_begin.indexOf('#pragma unroll_loop_start', C.lights_fragment_begin.indexOf('DirectionalLightShadow directionalLightShadow')), e = '#pragma unroll_loop_end', b = C.lights_fragment_begin.indexOf(e, a) + e.length;
  C.lights_fragment_begin = C.lights_fragment_begin.slice(0, a) + `#if defined(USE_SHADOWMAP) && NUM_DIR_LIGHT_SHADOWS == 2
  directionalLight=directionalLights[0];getDirectionalLightInfo(directionalLight,directLight);
  if(receiveShadow){vec3 s0=vDirectionalShadowCoord[0].xyz/vDirectionalShadowCoord[0].w,s1=vDirectionalShadowCoord[1].xyz/vDirectionalShadowCoord[1].w;vec2 e0=abs(s0.xy-.5),e1=abs(s1.xy-.5);float k=s0.z>1.?1.:smoothstep(.36,.49,max(e0.x,e0.y)),n=1.,f=1.;
    if(k<1.){directionalLightShadow=directionalLightShadows[0];n=getShadow(directionalShadowMap[0],directionalLightShadow.shadowMapSize,directionalLightShadow.shadowIntensity,directionalLightShadow.shadowBias,directionalLightShadow.shadowRadius,vDirectionalShadowCoord[0]);}
    if(k>0.){directionalLightShadow=directionalLightShadows[1];f=mix(getShadow(directionalShadowMap[1],directionalLightShadow.shadowMapSize,directionalLightShadow.shadowIntensity,directionalLightShadow.shadowBias,directionalLightShadow.shadowRadius,vDirectionalShadowCoord[1]),1.,smoothstep(.38,.49,max(e1.x,e1.y)));}
    directLight.color*=mix(n,f,k);}
  RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
#else
` + C.lights_fragment_begin.slice(a, b) + '\n#endif' + C.lights_fragment_begin.slice(b); }
/* winter in the game: December and January by the player's own calendar. Tree, lights and hats are out and snow lies on the ground; the rest of the year it never snows. ?jul=1 or ?jul=0 decides by hand */
export const season = (d = new Date(), q = new URLSearchParams(location.search).get('jul')) => q ? q === '1' : d.getMonth() === 11 || d.getMonth() === 0;
/* places that burn (fire.js), [x, y, z, strength]: at night they light what stands around them in the same way as the street lamps */ export const fires = [];
export const pools = { m: null }, wx = { grip: 1, wind: 0, gx: 0, gz: 0, night: 0, wet: 0, white: 0, snow: 0 };
const KIND = { sol: ['Sol', .12, 0, 0, .12, 0], moln: ['Molnigt', .8, 0, 0, .25, .1], regn: ['Regn', .97, 1, 0, .4, .35], blast: ['Blåst', .5, 0, 0, 1, 0], sno: ['Snö', .93, 0, 1, .22, .55] }, NAMES = Object.keys(KIND);
const C = s => new THREE.Color(s), mix3 = (out, stops, e) => { let i = 0; while (i < stops.length - 2 && e > stops[i + 1][0]) i++; const [a, p] = stops[i], [b, q] = stops[i + 1]; return out.copy(p).lerp(q, clamp((e - a) / (b - a), 0, 1)); };
const HEMI = [[-14, C('#6f88cc')], [-4, C('#7480bd')], [2, C('#a89fb8')], [12, C('#c6d0e6')], [40, C('#d8e6f6')]], GR = [[-14, C('#3a4468')], [-4, C('#3a3a50')], [2, C('#8a6a58')], [12, C('#a5825f')], [40, C('#a99a80')]], FOG = [[-14, C('#0d1426')], [-5, C('#222b4a')], [0, C('#a06a5c')], [7, C('#d9ad84')], [18, C('#cfd2cd')], [40, C('#c4d8e4')]], SUNC = [[0, C('#ff7a32')], [8, C('#ffa458')], [20, C('#ffd2a0')], [40, C('#fff0dc')]], GREY = C('#8d98a3'), WHITE = C('#c9d1da'), MIST = [C('#414f58'), C('#aeb9c2')];   // the night fog, in the dark and by day
export function makeSky({ renderer, scene, sun, hemi, lux, SUN, basis, lamps, snd, thunder, start = 16.6 }) {
  const WINTER = season(), WIN = WINTER, USE = WIN ? ['sno', 'sol', 'sno', 'moln', 'blast'] : ['sol', 'moln', 'regn', 'blast'], S = { h: start, kind: 'sol', left: WIN ? 70 : 200, cloud: .12, rain: 0, snow: 0, wind: .12, haze: 0, wet: 0, white: WIN ? .85 : 0, flash: 0, speed: 1, /* the night fog: set mist to 1 and it comes in ten seconds (dim is how far it has come); haze above is the weather's own. reach: with thick fog nothing further off needs to be drawn, otherwise 0 */ mist: 0, dim: 0, reach: 0 }; let bag = WIN ? ['blast', 'sno', 'moln', 'sno'] : ['regn', 'blast', 'moln'], envT = 0, stepT = 0, now = 0, lampT = 0; const day = new THREE.Vector3(), moon = new THREE.Vector3(), col = C('#fff'), tmp = C('#fff');
  /* rain, snow and leaves in the wind: a box of drops that follows the camera; the picture card moves them */
  const N = light ? 1500 : 3200, drops = () => { const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('q', new THREE.InstancedBufferAttribute(Float32Array.from({ length: N * 4 }, R), 4)); g.instanceCount = 0; return g; };
  const U = { t: { value: 0 }, w: { value: new THREE.Vector3() }, c: { value: C('#fff') }, a: { value: 1 }, off: { value: new THREE.Vector3() } }, mk = (box, vs, fs) => { const m = new THREE.Mesh(drops(), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, fog: false, uniforms: { ...U }, vertexShader: `attribute vec4 q;uniform float t;uniform vec3 w,off;varying vec2 k;varying float f;void main(){k=vec2(position.x,position.y);vec3 B=${box};${vs} vec3 e=p-cameraPosition;f=(1.-smoothstep(.35,.5,length(e/B)))*smoothstep(1.2,3.2,length(e));gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);}`, fragmentShader: `uniform vec3 c;uniform float a;varying vec2 k;varying float f;void main(){${fs}\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}` })); m.frustumCulled = false; m.renderOrder = 1200; m.visible = false; scene.add(m); return m; };
  const wrapB = 'vec3 p=mod(o-cameraPosition+B*.5,B)+cameraPosition-B*.5;';
  const rain = mk('vec3(26.,16.,26.)', `vec3 V=vec3(w.x,-15.-q.w*4.,w.z);vec3 o=q.xyz*B+off*(.9+.2*q.w)+vec3(0.,V.y*t,0.);${wrapB}vec3 d=normalize(V),s=normalize(cross(d,p-cameraPosition));vec3 P=p+s*position.x*.007-d*position.y*(.45+.35*q.w);`, 'gl_FragColor=vec4(c,a*f*(1.-abs(k.x))*sin(k.y*3.14)*.42);');
  const snow = mk('vec3(24.,14.,24.)', `vec3 o=q.xyz*B+off*(.6+.4*q.w)+vec3(sin(t*(.6+q.x)+q.y*40.)*.5,-(1.1+q.w*.9)*t,cos(t*(.5+q.z)+q.x*40.)*.5);${wrapB}vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float z=.018+.026*q.w;vec3 P=p+r*position.x*z+u*(position.y*2.-1.)*z;`, 'float d=length(vec2(k.x,k.y*2.-1.));gl_FragColor=vec4(c,a*f*smoothstep(1.,.35,d)*.95);');
  const leaf = mk('vec3(34.,9.,34.)', `float l=t*(1.+q.w);vec3 o=q.xyz*B+off*(.7+.5*q.w)+vec3(0.,sin(l*1.7+q.x*30.)*.9,0.);${wrapB}p.y=max(p.y,.06+q.y*3.5);vec3 x=normalize(vec3(cos(l*4.+q.y*9.),sin(l*5.+q.x*9.),sin(l*3.))),y=normalize(cross(x,vec3(.3,1.,.2)));vec3 P=p+x*position.x*.05+y*(position.y-.5)*.15;`, 'float d=length(vec2(k.x,k.y*2.-1.));if(d>1.)discard;gl_FragColor=vec4(mix(vec3(.55,.25,.05),vec3(.45,.42,.08),k.y)*(c.r*.8+.15),a);');
  S.next = k => { if (!k) { if (!bag.length) bag = USE.filter(q => q !== S.kind).sort(() => R() - .5); k = bag.shift(); } S.kind = k; S.left = 150 + R() * 110; if (k === 'sno') S.thaw = false; return KIND[k][0]; };
  /* chosen by hand: comes in a couple of seconds and stays for a good while. Rain takes the snow away, until it snows again */
  S.pick = k => { k ||= NAMES[(NAMES.indexOf(S.kind) + 1) % NAMES.length]; const t = S.next(k); S.left = 420; S.quick = 5; if (k === 'regn') S.thaw = true; return t; };
  /* wind and rain are one noise buffer through two filters */
  let au; const sound = (v, w, dry) => { if (!au) { const [ac, out] = snd(); if (!ac) return; const b = ac.createBuffer(1, ac.sampleRate * 3, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = R() * 2 - 1; const line = (type, f, q) => { const s = ac.createBufferSource(), F = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = b; s.loop = true; F.type = type; F.frequency.value = f; F.Q.value = q; g.gain.value = 0; s.connect(F).connect(g).connect(out); s.start(); return { F, g }; }; au = { ac, r: line('highpass', 1900, .3), w: line('bandpass', 320, .9) }; } const t = au.ac.currentTime; au.r.g.gain.setTargetAtTime(v * (dry ? .035 : .13), t, .4); au.r.F.frequency.setTargetAtTime(dry ? 500 : 1900, t, .4); au.w.g.gain.setTargetAtTime(w * w * (dry ? .1 : .34) * (.7 + .5 * sin(now * .7) * sin(now * .31)), t, .5); au.w.F.frequency.setTargetAtTime(240 + w * 260 + 130 * sin(now * .9), t, .5); };
  let was; /* the whole change at once, also while the game is paused */ S.settle = () => { if (was) for (let i = 0; i < 60; i++) S.tick(.1, ...was); };
  S.tick = (dt, x, z, dry, car, far) => { const full = scene.fog.far; was = [x, z, dry, car, far]; now += dt; S.h = (S.h + dt * (cheat.fast ? 60 : 1) / 150) % 24; if ((S.left -= dt) < 0) S.next(); const real = dt; if (S.quick > 0) { S.quick -= dt; dt *= 9; }
    const K = KIND[S.kind], go = (k, v, T) => { S[k] += clamp(v - S[k], -dt / T, dt / T); }; go('cloud', K[1], 14); go('rain', S.cloud > .6 ? K[2] : 0, 12); go('snow', S.cloud > .6 ? K[3] : 0, 12); go('wind', K[4], 10); go('haze', K[5], 20);
    const WIN = WINTER && !S.thaw; if (S.rain > .1) S.wet = min(1, S.wet + dt * S.rain / 35); else S.wet = max(0, S.wet - dt / 160 * (S.snow > .2 ? .3 : 1)); if (S.snow > .1) S.white = min(1, S.white + dt * S.snow / 55); else if (!WIN || S.white > .8) S.white = max(WIN ? .8 : 0, S.white - dt / (S.rain > .3 ? S.thaw ? 9 : 35 : 110)); else S.white = min(.8, S.white + dt / 60); dt = real;
    const q = (S.h - 5) / 16, el = S.h > 5 && S.h < 21 ? sin(q * PI) * 50 : -sin(((S.h + 3) % 24) / 8 * PI) * 30, az = -1.1 + q * 3.3; { const e = el * PI / 180, a = 2.35 - az; day.set(cos(e) * sin(a), sin(e), cos(e) * cos(a)); const m = .62; moon.set(cos(m) * sin(2.2 + now * .0006), sin(m), cos(m) * cos(2.2 + now * .0006)); }
    const night = 1 - sm(-5, 4, el), dark = max(night, S.cloud > .9 ? sm(9, 2, el) : 0); wx.night = night; const isDay = el > -1.5, src = isDay ? day : moon; if ((stepT -= dt) < 0 || S.was !== isDay) { stepT = cheat.fast ? 0 : 1.5; S.was = isDay; SUN.copy(src); if (SUN.y < .07) { SUN.y = .07; SUN.normalize(); } basis(); }
    const ov = 1 - .93 * sm(.45, .95, S.cloud); S.flash = max(0, S.flash - dt * 1.6); if (S.rain > .9 && !dry && R() < dt / 38) { S.flash = 1; thunder(.8 + R() * 2); }
    if (isDay) { mix3(sun.color, SUNC, el); sun.intensity = sm(-1.5, 5, el) * (7 - sm(10, 40, el) * 2) * ov; } else { sun.color.set('#8fa9e6'); sun.intensity = sm(-1.5, -7, el) * 1.5 * ov; }
    mix3(hemi.color, HEMI, el).lerp(tmp.copy(GREY).multiplyScalar(.35 + .75 * (1 - night)), sm(.4, 1, S.cloud) * .6); mix3(hemi.groundColor, GR, el); hemi.intensity = (1.25 + 1.05 * (1 - night)) * (1 + S.flash * 1.6) * (1 + .15 * S.white) * (1 + .75 * sm(.4, 1, S.cloud));
    /* lamps are on indoors: the same light in there all day */
    S.in = clamp((S.in || 0) + (dry ? dt : -dt) * 2.5, 0, 1); if (S.in) { hemi.color.lerp(tmp.set('#e6dfd2'), S.in); hemi.groundColor.lerp(tmp.set('#a5825f'), S.in); hemi.intensity += (2 - hemi.intensity) * S.in; }
    mix3(col, FOG, el).lerp(tmp.copy(S.snow > .3 ? WHITE : GREY).multiplyScalar(.05 + .95 * (1 - night)), sm(.4, 1, S.cloud) * .85); scene.fog.color.copy(col); if (S.haze > .02) { scene.fog.near *= 1 - .75 * S.haze; scene.fog.far *= 1 - .55 * S.haze; }
    /* houses fade away at 90 to 110 m; from high up one sees further, as always */ S.dim += clamp(S.mist - S.dim, -dt / 10, dt / 10); const mk_ = S.dim * S.dim * (3 - 2 * S.dim); S.reach = 0; if (mk_ > 0) { const f = scene.fog, to = min(f.far, 108 * max(1, full / (phone ? 570 : 950))); f.near += (-30 - f.near) * mk_; f.far *= (to / f.far) ** mk_; f.color.lerp(tmp.copy(MIST[1]).lerp(MIST[0], night), mk_ * .94); col.copy(f.color); if (mk_ > .97) S.reach = f.far + 20; }
    scene.environmentIntensity = .1 + .5 * (1 - night) * (.6 + .4 * ov); scene.environmentIntensity += (.55 - scene.environmentIntensity) * S.in; lux.weather({ mist: mk_, day, moon, night, cloud: S.cloud, fog: col, ov, el, flash: S.flash, wind: S.wind, t: now, wet: S.wet, snow: S.white, inn: S.in, sunc: sun.color });
    if ((envT -= dt * (cheat.fast ? 8 : 1)) < 0) { envT = 14; lux.env(); }
    wx.white = S.white; wx.snow = S.snow; wx.wet = max(0, S.wet - S.white); if (pools.m) { pools.m.opacity = sm(.3, .9, wx.wet) * .8; pools.m.visible = pools.m.opacity > .01; } W[0] = dry ? 0 : S.white; W[1] = dry ? 0 : S.wet; W[2] = dark; W[3] = now;
    if ((lampT -= dt) < 0) { lampT = .3; const L = lamps().map(p => [hypot(p[0] - x, p[2] - z), p]).sort((a, b) => a[0] - b[0]); for (let i = 0; i < NL; i++) { const e = L[i]; if (e) LP.set([e[1][0], e[1][1], e[1][2], 2.6 * sm(60, 42, e[0])], i * 4); else LP[i * 4 + 3] = 0; } } /* a fire takes the place of the lamp furthest away */ fires.forEach((f, i) => LP.set(f, (NL - 1 - i) * 4)); if (fires.length < S.fn) lampT = 0; S.fn = fires.length;
    if (car) { const s = sin(car.a), c = cos(car.a); HL.set([car.x + s * 2.2, .75 + (car.fy || 0), car.z + c * 2.2, 0, s * .985, -.13, c * .985, 22]); } else HL[7] = 0;
    /* gusts */
    const g = S.wind * (.65 + .35 * sin(now * .9) * sin(now * .37 + 1)), a = .7 + .3 * sin(now * .05); wx.wind = S.wind; SW[0] = .02 + .3 * g * g; SW[1] = now; wx.gx = sin(a) * g * 9; wx.gz = cos(a) * g * 9; wx.grip = 1 - .16 * sm(.3, 1, S.wet) - .46 * sm(.25, .9, S.white);
    U.t.value = now; U.w.value.set(wx.gx, 0, wx.gz); U.off.value.x += wx.gx * dt; U.off.value.z += wx.gz * dt; U.c.value.setRGB(.75, .82, .95).multiplyScalar(.16 + .84 * (1 - night)); const put = (m, k) => { m.visible = k > .01 && !dry && !far; m.geometry.instanceCount = N * k | 0; }; put(rain, S.rain); put(snow, S.snow); put(leaf, sm(.55, 1, S.wind) * .07); sound(S.rain, S.wind, dry); };
  S.label = () => `${String(floor(S.h)).padStart(2, '0')}:${String(floor(S.h % 1 * 6) * 10).padStart(2, '0')} ${S.dim > .5 ? 'Dimma' : wx.night > .6 && S.kind === 'sol' ? 'Klar natt' : KIND[S.kind][0]}`; S.warm = v => { for (const m of [rain, snow, leaf]) { m.visible = v; m.geometry.instanceCount = v ? 1 : 0; } }; return S; }
