// Windows, doors and plants on the houses: flat pieces cut out of two picture sheets, all in one mesh each.
import * as THREE from 'three';
import { pic, sheet } from './canv.js';
import * as Fas from './fasad.js';
import { season } from './sky.js';
export const has = () => !!pic('fasad');
let s = 4242; const r = () => (s = (s * 16807) % 2147483647) / 2147483647;   // own row of random numbers: the town itself does not change
const AW = 1024, AH = 1696, PW = 1024, PH = 1024, CW = 204, CH = 308;
const COL = { '#f1eee4': 0, '#fbfaf5': 0, '#f4f2ec': 0, '#f8f6ef': 0, '#2e2a26': 1, '#3c4247': 1, '#2f4a3c': 2, '#2e4a5a': 3, '#7a2a22': 4 };
const DOOR = { '#1f6b3c': 0, '#2f4a3c': 0, '#2c6a66': 0, '#7a2a22': 1, '#6c3a2c': 1, '#2e4a5a': 2, '#4a5a60': 2, '#2e3c42': 2, '#38444a': 2, '#c8c2b2': 3, '#2e2a26': 4, '#3c4247': 4 };
const cut = (x, y, w, h, W, H) => [x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H];
const WIN = (c, k) => cut(c * CW + 4, k * CH + 4, 196, 300, AW, AH), DR = c => cut(c * CW + 4, 4 * CH + 4, 196, 428, AW, AH);
export const PL = { rose: [cut(0, 0, 256, 344, PW, PH), .74], holly: [cut(260, 0, 300, 340, PW, PH), .9], ivy: [cut(564, 0, 250, 340, PW, PH), .75], hang: [cut(818, 0, 206, 220, PW, PH), .97], bush: [cut(0, 348, 200, 175, PW, PH), 1.14], box: [cut(204, 348, 260, 150, PW, PH), 1.75], pot: [cut(468, 348, 210, 108, PW, PH), 1.95], grass: [cut(682, 348, 230, 200, PW, PH), 1.15], lamp: [cut(916, 348, 106, 140, PW, PH), .75] };
const WINTER = { rose: 'ivy', holly: 'bush' };   // on computers: no roses in the snow
const buf = () => ({ p: [], u: [], n: [] }), F = buf(), G = buf();
/* a..b along the ground, y0..y1 up, n the way it faces */
const put = (B, ax, az, bx, bz, y0, y1, [u0, v0, u1, v1], nx, ny, nz) => { B.p.push(ax, y0, az, bx, y0, bz, bx, y1, bz, ax, y1, az); B.u.push(u0, v0, u1, v0, u1, v1, u0, v1); for (let i = 0; i < 4; i++) B.n.push(nx, ny, nz); };
/* the ground in front of every door, for those who hurry home (natt.js) */
export const homes = [];
/* one wall: from A to B in the world, facing (nx, nz); things sit at u metres along it. cover(x, z) = another house stands there */
export const wall = (A, B, nx, nz, cover, shop, rec) => { const L = Math.hypot(B[0] - A[0], B[1] - A[1]), dx = (B[0] - A[0]) / L, dz = (B[1] - A[1]) / L, at = (u, o) => [A[0] + dx * u + nx * o, A[1] + dz * u + nz * o];
  const piece = (B, u, w, y, h, uv, o, up = 0) => { const a = at(u - w / 2, o), b = at(u + w / 2, o); put(B, a[0], a[1], b[0], b[1], y, y + h, uv, nx * (up ? .5 : 1), up, nz * (up ? .5 : 1)); };
  const hid = (u, w, o = .25) => [-.3, .3].some(k => cover(...at(u + k * w, o)));
  return { L, hid,
    win(u, y, w, h, frame) { if (hid(u, w)) return false; const q = r(); if (rec) { rec.open.push({ u, y, w, h, frame, shape: frame === '#7a2a22' ? 1 : 0 }); return true; } piece(F, u, w, y, h, WIN(COL[frame] ?? 0, q < .42 ? 0 : q < .56 ? 1 : q < .7 ? 2 : 3), .035); return true; },
    door(u, w, h, c) { if (hid(u, w)) return false; homes.push(at(u, .9)); if (rec) { rec.open.push({ u, y: .14, w, h: h - .14, frame: c, door: 1, shape: 1 + (Math.abs(u * 7.3 + A[0]) | 0) % 2 }); return true; } piece(F, u, w, 0, h, DR(DOOR[c] ?? 4), .04); return true; },
    /* roses climb flat on the wall, hollyhocks stand in front of it, boxes hang under a window */
    plant(kind, u, h, y = 0) { if (rec && season()) kind = WINTER[kind] || kind; if (rec && kind === 'bush' && h > 1) h *= .62; const [uv, k] = PL[kind], w = h * k; if (hid(u, w, 1.1) || shop(...at(u, .5))) return; if (rec && kind === 'box') { (rec.boxes ??= []).push([u, y + .12, .84]); if (season()) { r(); for (const e of [-.21, .21]) piece(G, u + e, .44, y + .2, .36, PL.bush[0], .12, .6); return; } } const flip = r() < .5 ? uv : [uv[2], uv[1], uv[0], uv[3]]; if ('rose ivy box hang lamp'.includes(kind)) { piece(G, u, w, y, h, flip, kind === 'box' ? .2 : kind === 'hang' ? .16 : .09, .6); return; } for (const [e, q] of [[.8, .1], [-.7, .16]]) { const c = at(u, .3), ca = Math.cos(e), sa = Math.sin(e), vx = dx * ca + nx * sa * .4, vz = dz * ca + nz * sa * .4; put(G, c[0] - vx * w / 2 + nx * q, c[1] - vz * w / 2 + nz * q, c[0] + vx * w / 2 + nx * q, c[1] + vz * w / 2 + nz * q, y, y + h, flip, nx * .5, .8, nz * .5); } },
    r }; };
const mesh = (B, map, o) => { const g = new THREE.BufferGeometry(), n = B.p.length / 12, ix = new Uint32Array(n * 6); for (let i = 0; i < n; i++) ix.set([0, 1, 2, 0, 2, 3].map(k => k + i * 4), i * 6); g.setAttribute('position', new THREE.Float32BufferAttribute(B.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(B.n, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(B.u, 2)); g.setIndex(new THREE.BufferAttribute(ix, 1)); const m = new THREE.Mesh(g, new THREE.MeshStandardMaterial({ map, side: THREE.DoubleSide, alphaTest: .45, roughness: .75, ...o })); m.receiveShadow = true; m.userData.still = 1; B.p = B.u = B.n = null; return m; };
/* a shop front goes here: take away what it would cover */
export const clear = (x, z, nx, nz, half) => { Fas.clear(x, z, nx, nz, half); for (const B of [F, G]) for (let i = 0; i < B.p.length; i += 12) { const cx = (B.p[i] + B.p[i + 3]) / 2 - x, cz = (B.p[i + 2] + B.p[i + 5]) / 2 - z; if (B.p[i + 1] < 2.6 && Math.abs(cx * nx + cz * nz) < 1 && Math.abs(cx * nz - cz * nx) < half) for (let k = 0; k < 12; k++) B.p[i + k] = 0; } };
export const plantTex = () => plantTex.t ||= sheet('plant', PW, PH);
/* every window has its own number, which decides if somebody is at home in the evening; doors stay dark */
const lit = m => { const p = m.geometry.attributes.position, a = new Float32Array(p.count); for (let i = 0; i < a.length; i += 4) a.fill(p.getY(i) < .1 ? 1 : Math.random(), i, i + 4); m.geometry.setAttribute('aL', new THREE.BufferAttribute(a, 1)); m.material.defines = { ...m.material.defines, GLAS: 1, GLASV: 1, GLAS_RND: 'vL' }; return m; };
export const finish = scene => { const t = sheet('fasad', AW, AH); if (Fas.desk()) { Fas.finish(scene); scene.add(mesh(G, plantTex(), { roughness: .9 })); return t; } scene.add(lit(mesh(F, t, { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 })), mesh(G, plantTex(), { roughness: .9 })); return t; };
