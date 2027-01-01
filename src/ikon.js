// The sign over the head of somebody who has a job for the player: a yellow badge with an exclamation mark that floats and bobs, seen from afar and through walls.
import * as THREE from 'three';
let tex = null;
const draw = () => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#1d2124'; x.beginPath(); x.arc(64, 64, 60, 0, 7); x.fill(); x.fillStyle = '#ffc928'; x.beginPath(); x.arc(64, 64, 52, 0, 7); x.fill(); x.fillStyle = '#1d2124'; x.font = '900 84px system-ui,sans-serif'; x.textAlign = 'center'; x.textBaseline = 'middle'; x.fillText('!', 64, 68); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
export function sign(scene) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex ||= draw(), depthTest: false, fog: false })); s.renderOrder = 9; s.scale.setScalar(.42); s.visible = false; scene.add(s); return s; }
/* put it over a head at (x, top of the head, z), or hide it */
export function show(s, on, x, y, z, t) { s.visible = !!on; if (on) s.position.set(x, y + .45 + Math.sin(t * 3) * .07, z); }
