// The glass door of the food shop as a short film, in and out: the player walks up, the door slides open, a cut in the dark, and the walk goes on at the other side until the camera is back behind the player.
// All places are in the shop's own frame (butik.js): x inwards from the street, z along it. The glass is at x -4.7, z 4.5.
import { shop, loc, out, swing, Folk } from './butik.js';
const { min, max, abs, exp, hypot, atan2, PI } = Math, ease = v => { v = min(1, max(0, v)); return v * v * (3 - 2 * v); }, wrap = a => atan2(Math.sin(a), Math.cos(a));
/* speed m/s, the rest in seconds. A shot: the walk from x to x, where the camera stands, and what it looks at besides the player: [x, y, z, share] */
const Z = 4.5, SPEED = 2.4, DARK = .2, HOLD = .06, BLEND = [.55, .8], SHOTS = {
  in: [{ to: -4.1, eye: [-8.6, 1.75, 6.1], at: [-4.7, 1.25, 4.5, .6] }, { from: -5.3, to: -1, eye: [-2.05, 1.7, 5.85], at: [-4.6, 1.15, 4.4, .3] }],
  out: [{ to: -5.2, eye: [-2, 1.7, 5.7], at: [-4.6, 1.2, 4.5, .5] }, { from: -4, to: -8.4, eye: [-7.6, 1.6, 7], at: [-4.7, 1.2, 4.5, .3] }] };
/* q comes from through() */
export const begin = (q, F) => { const [x, z] = loc(F.x, F.z); if (shop.on) shop.swish?.(); return { shots: SHOTS[q.shop ? 'in' : 'out'], n: 0, t: 0, dir: q.shop ? 1 : -1, a: q.a, x, z, v: max(1, min(4, hypot(F.vx, F.vz))), dark: 0 }; };
/* one physics step of the walk. cut() is called in the dark; clear(x, z) says if the street is free there. True when the film is over */
export function walk(f, F, dt, cut, clear) { const s = f.shots[f.n], x0 = F.x, z0 = F.z; f.t += dt; f.v += (SPEED - f.v) * (1 - exp(-5 * dt)); f.x += f.dir * f.v * dt; f.z += (Z - f.z) * (1 - exp(-5 * dt)); f.left = (s.to - f.x) * f.dir / f.v;
  if (f.n) f.dark = 1 - ease((f.t - HOLD) / DARK); else { f.dark = ease(1 - (f.left - HOLD) / DARK); if (f.left <= 0) { cut(); swing(); f.n = 1; f.t = 0; f.x = f.shots[1].from; f.z = Z; f.left = 9; } }
  [F.x, F.z] = out(f.x, f.z); F.vx = Math.sin(f.a) * f.v; F.vz = Math.cos(f.a) * f.v; F.a += wrap(f.a - F.a) * (1 - exp(-10 * dt)); if (shop.on) Folk.part(f.x, f.z, dt);
  if (!f.n || f.left > 0 && (shop.on || f.x > -6 || clear(F.x, F.z))) return false; if (f.left > 0) { F.x = x0; F.z = z0; } return true; }
/* moves the camera cam, which already stands where it stands in play, into the film: all the way in the middle, softly in the beginning and at the end */
export function shoot(f, cam, T) { const s = f.shots[f.n], k = f.n ? ease(f.left / BLEND[1]) : ease(f.t / BLEND[0]), p = cam.position, d = cam.getWorldDirection(p.clone()).multiplyScalar(3).add(p), [ex, ez] = out(s.eye[0], s.eye[2]), [ax, ay, az, w] = s.at, [lx, lz] = out(ax, az), m = (a, b, q = k) => a + (b - a) * q, w_ = f.n ? w * (1 - ease(f.t / .9)) : w;
  p.set(m(p.x, ex), m(p.y, s.eye[1] + T.y), m(p.z, ez)); cam.lookAt(m(d.x, m(T.x, lx, w_)), m(d.y, m(1.2, ay, w_) + T.y), m(d.z, m(T.z, lz, w_))); cam.fov = m(cam.fov, max(50, min(78, Math.atan(.5 / cam.aspect) * 360 / PI))); }
