import * as THREE from 'three'; import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
THREE.ShaderChunk.common += '\nfloat wxK;\n';
import { dress, ON } from '../../src/hd.js';
const N = window.KINDS, r = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true }); r.setSize(720, 420); r.toneMapping = THREE.ACESFilmicToneMapping; document.body.appendChild(r.domElement);
const pm = new THREE.PMREMGenerator(r), env = pm.fromScene(new RoomEnvironment(), .04).texture;
window.shoot = (k, V) => { const s = new THREE.Scene(); s.background = new THREE.Color('#9fb0bd'); s.environment = env; s.environmentIntensity = .75; const d = new THREE.DirectionalLight(0xffffff, 1.6); d.position.set(4, 6, 5); s.add(d); const f = new THREE.Mesh(new THREE.PlaneGeometry(60, 60).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#666' })); s.add(f); const lb = [0, 0].map(() => new THREE.MeshStandardMaterial({ color: '#24f' })), g = dress(k, {}, s, lb); g.visible = true; g.matrixAutoUpdate = true; g.userData.move(); const cam = new THREE.PerspectiveCamera(24, 720 / 420, .1, 100);
  return V.map(([a, D, h, look, fx = 0]) => { cam.position.set(Math.sin(a) * D, h, Math.cos(a) * D); cam.lookAt(0, look, fx); r.render(s, cam); return r.domElement.toDataURL('image/jpeg', .93); }); };
window.ready = 1;
