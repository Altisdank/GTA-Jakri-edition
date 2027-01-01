// Falling bodies: 11 points, verlet, distance constraints. Side 0 is the person's right (-x), 1 the left. Used for townsfolk and the player.
// index: 0 head, 1/2 shoulders, 3/4 hands, 5/6 hips, 7/8 knees, 9/10 feet
import { air } from './cheat.js';
export const STAND = [[0, 1.6, .01], [-.2, 1.38, 0], [.2, 1.38, 0], [-.24, .84, .08], [.24, .84, .08], [-.09, .85, 0], [.09, .85, 0], [-.09, .45, .02], [.09, .45, .02], [-.09, .06, 0], [.09, .06, 0]];
const CROUCH = [[0, .92, .42], [-.2, .8, .22], [.2, .8, .22], [-.26, .28, .42], [.26, .28, .42], [-.09, .42, -.12], [.09, .42, -.12], [-.12, .38, .27], [.12, .38, .27], [-.1, .06, 0], [.1, .06, 0]];
const RAD = [.11, .12, .12, .05, .05, .12, .12, .07, .07, .05, .05], D = (a, b) => Math.hypot(...[0, 1, 2].map(k => STAND[a][k] - STAND[b][k])), H = 1 / 90;
const LINK = [[1, 2, 1], [5, 6, 1], [1, 5, 1], [2, 6, 1], [1, 6, 1], [2, 5, 1], [0, 1, 1], [0, 2, 1], [0, 5, .25], [0, 6, .25], [5, 7, 1], [6, 8, 1], [7, 9, 1], [8, 10, 1], [1, 3, 1], [2, 4, 1]].map(([a, b, s]) => [a, b, D(a, b), s]);
const APART = [[7, 8, .14], [9, 10, .13], [5, 9, .4], [6, 10, .4], [3, 5, .2], [4, 6, .2], [0, 7, .55], [0, 8, .55], [3, 4, .2]];
export const place = (pose, x, z, a, h = 1, y = 0) => pose.map(([u, v, w]) => [x + (Math.cos(a) * u + Math.sin(a) * w) * h, y + v * h, z + (-Math.sin(a) * u + Math.cos(a) * w) * h]);
/* moving cars, set once per frame: bodies slide up the bonnet, over the roof and off the sides */
export const hulls = [];
const roof = f => f > 1 ? 1.08 : f > .05 ? 1.08 + (1 - f) / .95 * .54 : f > -1.4 ? 1.62 : 1.14;
function ride(p, q, j, h) { for (const c of hulls) { const x = p[j] - c.x, z = p[j + 2] - c.z; if (x * x + z * z > 6) continue; const s = Math.sin(c.a), k = Math.cos(c.a), f = x * s + z * k, l = x * k - z * s, y = p[j + 1], t = roof(f); if (y < .26 || y > t || Math.abs(l) > .95 || Math.abs(f) > 2.18) continue; const u = c.vx * s + c.vz * k, up = t - y, sd = .95 - Math.abs(l), fr = 2.18 - f, bk = 2.18 + f, m = Math.min(up, sd, fr, bk);
    let vx = p[j] - q[j], vy = p[j + 1] - q[j + 1], vz = p[j + 2] - q[j + 2]; const cx = c.vx * h, cz = c.vz * h;
    if (m === up) { p[j + 1] = t; vy = Math.max(vy, f < 1 && f > .05 ? Math.max(0, u) * .3 * h : 0); vx += (cx - vx) * .05; vz += (cz - vz) * .05; } else if (m === sd) { const n = Math.sign(l) || 1, v = (vx * k - vz * s) * n; p[j] += k * n * sd; p[j + 2] -= s * n * sd; if (v < 0) { vx -= k * n * v; vz += s * n * v; } } else { const n = m === fr ? 1 : -1, d = m; p[j] += s * n * d; p[j + 2] += k * n * d; const v = ((vx - cx) * s + (vz - cz) * k) * n; if (v < 0) { vx -= s * n * v; vz -= k * n * v; } }
    q[j] = p[j] - vx; q[j + 1] = p[j + 1] - vy; q[j + 2] = p[j + 2] - vz; } }
export class Rag {
  constructor(pts, h = 1) { this.p = Float64Array.from(pts.flat()); this.q = this.p.slice(); this.h = h; this.t = 0; this.still = 0; this.acc = 0; this.speed = 9; }
  push(vx, vy, vz, w) { for (let i = 0; i < 11; i++) { const k = w ? w(i) : 1; this.q[i * 3] -= vx * k * H; this.q[i * 3 + 1] -= vy * k * H; this.q[i * 3 + 2] -= vz * k * H; } this.still = 0; }
  relax(n) { const p = this.p; for (let it = 0; it < n; it++) { for (const [a, b, d0, s] of LINK) { const i = a * 3, j = b * 3, x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2], d = Math.hypot(x, y, z) || 1e-6, k = (d - d0 * this.h) / d * .5 * s; p[i] += x * k; p[i + 1] += y * k; p[i + 2] += z * k; p[j] -= x * k; p[j + 1] -= y * k; p[j + 2] -= z * k; }
    for (const [a, b, m] of APART) { const i = a * 3, j = b * 3, x = p[j] - p[i], y = p[j + 1] - p[i + 1], z = p[j + 2] - p[i + 2], d = Math.hypot(x, y, z) || 1e-6; if (d < m * this.h) { const k = (d - m * this.h) / d * .5; p[i] += x * k; p[i + 1] += y * k; p[i + 2] += z * k; p[j] -= x * k; p[j + 1] -= y * k; p[j + 2] -= z * k; } } } }
  front() { const p = this.p, X = [0, 1, 2].map(k => p[6 + k] - p[3 + k]), Y = [0, 1, 2].map(k => p[3 + k] + p[6 + k] - p[15 + k] - p[18 + k]), Z = [X[1] * Y[2] - X[2] * Y[1], X[2] * Y[0] - X[0] * Y[2], X[0] * Y[1] - X[1] * Y[0]], l = Math.hypot(...Z) || 1; return Z.map(v => v / l); }
  update(dt, blocked, floor) { const { p, q } = this; this.acc = Math.min(this.acc + dt, .1); this.t += dt;
    this.o ??= p.slice(); while (this.acc >= H) { this.acc -= H; let sp = 0; this.o.set(p);
      for (let i = 0; i < 33; i += 3) { const vx = (p[i] - q[i]) * .9985, vy = (p[i + 1] - q[i + 1]) * .9985, vz = (p[i + 2] - q[i + 2]) * .9985; q[i] = p[i]; q[i + 1] = p[i + 1]; q[i + 2] = p[i + 2]; p[i] += vx; p[i + 1] += vy - 9.81 * H * H * air.g; if (air.g < .5 && p[i + 1] > 34) p[i + 1] = q[i + 1]; p[i + 2] += vz; sp = Math.max(sp, Math.hypot(vx, vy, vz) / H); }
      this.relax(5); const Z = this.front(); for (const [a, b, c] of [[5, 7, 9], [6, 8, 10]]) { let d = 0; for (let k = 0; k < 3; k++) d += (p[b * 3 + k] - (p[a * 3 + k] + p[c * 3 + k]) / 2) * Z[k]; if (d < 0) for (let k = 0; k < 3; k++) p[b * 3 + k] -= Z[k] * d * .4; }
      for (let i = 0; i < 11; i++) { const j = i * 3; if (hulls.length) ride(p, q, j, H); const r = RAD[i] * this.h + (floor ? Math.max(-9, floor(p[j], p[j + 2]) > p[j + 1] + 1.3 ? -9 : floor(p[j], p[j + 2])) : 0); if (p[j + 1] < r) { p[j + 1] = r; const f = i > 2 && i < 5 || i > 8 ? .3 : .13; q[j] += (p[j] - q[j]) * f; q[j + 2] += (p[j + 2] - q[j + 2]) * f; const vy = p[j + 1] - q[j + 1]; q[j + 1] = p[j + 1] + (vy < 0 ? vy * .15 : 0); } if (blocked(p[j], p[j + 2]) && !blocked(q[j], q[j + 2])) { const vx = p[j] - q[j], vz = p[j + 2] - q[j + 2]; p[j] = q[j]; p[j + 2] = q[j + 2]; q[j] += vx * .25; q[j + 2] += vz * .25; } }
      this.speed = sp; this.still = sp < .5 ? this.still + H : Math.max(0, this.still - H * .5); } this.pose(); }
  pose() { const k = this.acc / H, d = this.d ??= this.p.slice(); for (let i = 0; i < 33; i++) d[i] = this.o[i] + (this.p[i] - this.o[i]) * k; }
  at(i) { const p = this.d || this.p; return [p[i * 3], p[i * 3 + 1], p[i * 3 + 2]]; }
  hub() { const p = this.d || this.p; return [(p[15] + p[18]) / 2, (p[16] + p[19]) / 2, (p[17] + p[20]) / 2]; }
  /* getting up: hands and knees first, then upright; `at` = beside whatever one lies on. rise(k) with k 0..1 */
  begin(g = 0, at) { if (this.d) { this.p.set(this.d); this.d = null; } const [x, , z] = this.hub(), p = this.p, sx = (p[3] + p[6]) / 2 - x, sz = (p[5] + p[8]) / 2 - z, s = this.front()[1] > 0 ? -1 : 1; this.from = p.slice(); [this.x, this.z] = at || [x, z]; this.a = Math.atan2(sx * s, sz * s); this.g = g; this.c = place(CROUCH, this.x, this.z, this.a, this.h, g).flat(); this.s = place(STAND, this.x, this.z, this.a, this.h, g).flat(); }
  rise(k) { const e = t => t * t * (3 - 2 * t), A = k < .5 ? this.from : this.c, B = k < .5 ? this.c : this.s, t = e(k < .5 ? k * 2 : k * 2 - 1); for (let i = 0; i < 33; i++) this.p[i] = A[i] + (B[i] - A[i]) * t; if (k < .98) this.relax(4); for (let i = 0; i < 11; i++) this.p[i * 3 + 1] = Math.max(this.p[i * 3 + 1], this.g + RAD[i] * this.h * .9); this.q.set(this.p); this.d = null; }
}
