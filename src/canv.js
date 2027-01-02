// painted pictures: one place that makes them, lets go of the drawing once the graphics chip has it, and paints it again if the chip loses it
import * as THREE from 'three'; import { weak } from './latt.js';
const K = weak ? .6 : 1;   // a phone that has crashed gets smaller pictures
const all = [];
export const paint = (w, h, f, k = 1) => { const c = document.createElement('canvas'), draw = () => { c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); const g = c.getContext('2d', { willReadFrequently: true }); if (k !== 1) g.scale(c.width / w, c.height / h); f(g, w, h); }; draw(); const t = new THREE.CanvasTexture(c); all.push({ c, t, draw, off: false }); return t; };
/* a ready picture (src/img, put into the page by build.sh), or nothing if the browser could not read it: then the painted one is used */
export const pic = k => (window.PIC || {})[k], photo = (k, w, h = w) => { const t = paint(w, h, g => g.drawImage(pic(k), 0, 0, w, h), K); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
export const sheet = (k, w, h, more) => { const t = paint(w, h, g => { g.drawImage(pic(k), 0, 0, w, h); more?.(g); }, K); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
let roof_; export const roofTex = () => roof_ ||= photo('roof', 256);   // 8 by 5 pantiles, 1.5 by 1.3 m, light grey: the colour comes from the material
export const lift = (c, k = 1.3) => new THREE.Color(c).multiplyScalar(k);
export const coat = (g, x, y, w, h, s) => { const p = pic('plaster'); if (!p) return; g.save(); g.beginPath(); g.rect(x, y, w, h); g.clip(); g.globalCompositeOperation = 'multiply'; for (let i = x; i < x + w; i += s) for (let j = y; j < y + h; j += s) g.drawImage(p, i, j, s, s); g.restore(); };
export const release = renderer => { let n = 0; for (const e of all) if (!e.off && renderer.properties.get(e.t).__webglTexture) { n += e.c.width * e.c.height * 4; e.c.width = e.c.height = 1; e.off = true; } return n; };
/* paint one picture again and let go of the drawing as soon as the chip has it; or leave it out from now on, when it is used no more */
export const redo = t => { const e = all.find(e => e.t === t); if (!e) return; e.draw(); e.off = false; t.needsUpdate = true; t.onUpdate = () => { e.c.width = e.c.height = 1; e.off = true; t.onUpdate = null; }; }, forget = t => { const i = all.findIndex(e => e.t === t); if (i >= 0) all.splice(i, 1); };
export const repaint = () => { for (const e of all) if (e.off) { e.draw(); e.off = false; e.t.needsUpdate = true; } };
