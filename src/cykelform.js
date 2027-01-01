// The plain town bicycle: in the racks (world.js) and where one is left (cyklar.js). Metres, faces +z.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
export const FARG = ['#23456b', '#7d1f24', '#e8e4d8', '#2f5b46', '#1f2224', '#c98f2b'], KORG = '#8f6f45';
const V = a => new THREE.Vector3(...a), tube = (a, b, R = .018) => { const D = V(b).sub(V(a)), l = D.length(), g = new THREE.CylinderGeometry(R, R, l, 4, 1, true); g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(V([0, 1, 0]), D.normalize())); return g.translate((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2); };
export const hjulen = () => mergeGeometries([.53, -.53].flatMap(z => [new THREE.TorusGeometry(.33, .024, 3, 14).rotateY(Math.PI / 2).translate(0, .35, z), ...[0, 1, 2].map(k => new THREE.BoxGeometry(.008, .64, .012).rotateX(k * 1.047).translate(0, .35, z))]));
export const styre = () => mergeGeometries([tube([-.28, 1.03, .3], [.28, 1.03, .3], .016), new THREE.BoxGeometry(.15, .06, .25).translate(0, .95, -.22), tube([0, .3, 0], [0, .3, .02], .09)]);
export const ram = () => mergeGeometries([tube([0, .78, .36], [0, .3, 0], .024), tube([0, .62, .4], [0, .52, -.1], .02), tube([0, .3, 0], [0, .93, -.21], .02), tube([0, .35, -.53], [0, .3, 0]), tube([0, .35, -.53], [0, .75, -.16]), tube([0, .35, .53], [0, 1.03, .3], .02), new THREE.BoxGeometry(.1, .015, .6).translate(0, .71, .5), new THREE.BoxGeometry(.13, .015, .38).translate(0, .73, -.5)]);
export const korg = () => new THREE.BoxGeometry(.34, .22, .26).translate(0, .95, .52);
