// The glass door of the food shop as a short film, in and out: the player walks up, the door slides open, a cut in the dark, and the walk goes on at the other side until the camera is back behind the player.
// All places are in the shop's own frame (butik.js): x inwards from the street, z along it. The glass is at x -4.7, z 4.5.
import { shop, loc as loc_, out as out_, swing, Folk } from './butik.js'; import * as Pizza from './pizzeria.js';
const { min, max, abs, exp, hypot, atan2, PI } = Math, ease = v => { v = min(1, max(0, v)); return v * v * (3 - 2 * v); }, wrap = a => atan2(Math.sin(a), Math.cos(a));
/* speed m/s, the rest in seconds. A shot: the walk from x to x, where the camera stands, and what it looks at besides the player: [x, y, z, share] */
const SPEED = 2.4, DARK = .2, HOLD = .06, BLEND = [.55, .8], MAT = { Z: 4.5, free: -6, loc: loc_, world: out_, 

  in: [{ to: -4.1, eye: [-8.6, 1.75, 6.1], at: [-4.7, 1.25, 4.5, .6] }, { from: -5.3, to: -1, eye: [-2.05, 1.7, 5.85], at: [-4.6, 1.15, 4.4, .3] }],
  out: [{ to: -5.2, eye: [-2, 1.7, 5.7], at: [-4.6, 1.2, 4.5, .5] }, { from: -4, to: -8.4, eye: [-7.6, 1.6, 7], at: [-4.7, 1.2, 4.5, .3] }] },
  /* the pizzeria: the door is at 0, 0 */ PIZZA = { Z: 0, free: 0, loc: Pizza.loc, world: Pizza.out,
  in: [{ to: -.25, eye: [-3.7, 1.7, 1.5], at: [-.1, 1.25, 0, .6] }, { from: -.2, to: 1.5, eye: [2.5, 1.72, -1.5], at: [.3, 1.15, 0, .3] }],
  out: [{ to: .05, eye: [2.5, 1.7, -1.3], at: [.2, 1.2, 0, .5] }, { from: -.1, to: -2.6, eye: [-3.9, 1.6, 1.8], at: [-.1, 1.2, 0, .3] }] };
/* q comes from through() */
export const begin = (q, F) => { const at = q.at /* a shelter brings its own (skydd.js) */ || (q.pz ? PIZZA : MAT), [x, z] = at.loc(F.x, F.z); if (shop.on && !q.pz) shop.swish?.(); return { at, sk: q.sk, pz: !!q.pz, shots: at[q.shop ? 'in' : 'out'], n: 0, t: 0, dir: q.shop ? 1 : -1, a: q.a, x, z, v: max(1, min(4, hypot(F.vx, F.vz))), dark: 0 }; };
/* one physics step of the walk. cut() is called in the dark; clear(x, z) says if the street is free there. True when the film is over */
export function walk(f, F, dt, cut, clear) { const { Z, world: out, free } = f.at, s = f.shots[f.n], x0 = F.x, z0 = F.z; f.t += dt; f.v += (SPEED - f.v) * (1 - exp(-5 * dt)); f.x += f.dir * f.v * dt; f.z += (Z - f.z) * (1 - exp(-5 * dt)); f.left = (s.to - f.x) * f.dir / f.v;
  if (f.n) f.dark = 1 - ease((f.t - HOLD) / DARK); else { f.dark = ease(1 - (f.left - HOLD) / DARK); if (f.left <= 0) { cut(); f.sk || swing(); f.n = 1; f.t = 0; f.x = f.shots[1].from; f.z = Z; f.left = 9; } }
  [F.x, F.z] = out(f.x, f.z); F.vx = Math.sin(f.a) * f.v; F.vz = Math.cos(f.a) * f.v; F.a += wrap(f.a - F.a) * (1 - exp(-10 * dt)); if (shop.on && !shop.pz) Folk.part(f.x, f.z, dt);
  if (!f.n || f.left > 0 && (shop.on || f.x > free || clear(F.x, F.z))) return false; if (f.left > 0) { F.x = x0; F.z = z0; } return true; }
/* moves the camera cam, which already stands where it stands in play, into the film: all the way in the middle, softly in the beginning and at the end */
export function shoot(f, cam, T) { const { world: out } = f.at, s = f.shots[f.n], k = f.n ? ease(f.left / BLEND[1]) : ease(f.t / BLEND[0]), p = cam.position, d = cam.getWorldDirection(p.clone()).multiplyScalar(3).add(p), [ex, ez] = out(s.eye[0], s.eye[2]), [ax, ay, az, w] = s.at, [lx, lz] = out(ax, az), m = (a, b, q = k) => a + (b - a) * q, w_ = f.n ? w * (1 - ease(f.t / .9)) : w;
  p.set(m(p.x, ex), m(p.y, s.eye[1] + T.y), m(p.z, ez)); cam.lookAt(m(d.x, m(T.x, lx, w_)), m(d.y, m(1.2, ay, w_) + T.y), m(d.z, m(T.z, lz, w_))); cam.fov = m(cam.fov, max(50, min(78, Math.atan(.5 / cam.aspect) * 360 / PI))); }
