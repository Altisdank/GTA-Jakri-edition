// Somebody stole my car: the owner comes running, and throws the thief out if the car is standing still or crawling.
const { sin, cos, max, min, abs, hypot, random: R } = Math;
/* metres, m/s and seconds: how far off the owner starts, how slow the car must be, how close the owner must get, how long the door takes, when the owner gives up */
export const OWNER = { from: 11, to: 16, slow: 2.5, reach: 1.3, grab: .8, time: 25, lost: 45 };
export function makeOwner({ G, life, stop, blocked, note, S, step }) {
  const O = { f: null, c: null, t: 0, grab: 0 }, any = a => a[R() * a.length | 0], say = a => life.on.say(O.f, any(a), 1);
  const free = (c, x, z) => { const d = hypot(x - c.x, z - c.z); if (stop(x, z)) return false; for (let s = 1; s < d; s += .6) if (blocked(c.x + (x - c.x) * s / d, c.z + (z - c.z) * s / d)) return false; return true; };
  /* from behind if there is room, so that the road ahead is open; c.fig: the same person as behind the glass (seats in forare.js) */
  const arrive = c => { for (let i = 0; i < 40; i++) { const a = c.a + Math.PI + (R() - .5) * min(6.28, 1 + i * .2), d = OWNER.from + R() * (OWNER.to - OWNER.from), x = c.x + sin(a) * d, z = c.z + cos(a) * d; if (free(c, x, z)) return life.spawn(x, z, a + Math.PI, c.fig); } return null; };
  const quit = () => { if (O.f && !O.f.off && O.f.m === 'chase') life.mood(O.f, 'mad', 3); O.f = O.c = null; O.grab = 0; };
  /* driver: whoever was just pulled out; without one the owner of a parked car comes running, once per car */
  O.steal = (c, driver) => { const f = driver || (O.c === c ? O.f : c.robbed ? null : arrive(c)); c.robbed = 1; if (!driver) c.fig = c.pas = undefined; /* he is out in the street now, not behind the glass */ if (O.f && O.f !== f) quit(); if (!f) return; if (O.f !== f) { O.f = f; O.c = c; f.temper = .9; if (!driver) say(['Hallå! Det där är min bil!', 'Stopp! Min bil!']); note('Ägaren kommer! Kör!', 2.4); } O.t = 0; O.grab = 0; };
  O.tick = dt => { const { f, c } = O; if (!f) return; O.t += dt; const d = hypot(f.x - c.x, f.z - c.z); if (f.off || f.x === undefined || G.dead || c.wreck || O.t > OWNER.time || d > OWNER.lost) { if (!f.off && f.x !== undefined && G.car === c) say(['Jag vill ha tillbaka min bil!', 'Tjuv!']); return quit(); }
    if (f.m === 'rag' || f.m === 'up' || G.drag) { O.grab = 0; return; } if (G.car !== c) return; if (f.m !== 'chase') { life.mood(f, 'chase', OWNER.time); f.kind = 'thief'; }
    const s = sin(c.a), k = cos(c.a), x = f.x - c.x, z = f.z - c.z, gap = hypot(max(0, abs(x * s + z * k) - 2.12), max(0, abs(x * k - z * s) - .89)); if (gap > OWNER.reach || hypot(c.vx, c.vz) > OWNER.slow || abs(c.fy || 0) > 1) { O.grab = 0; return; }
    const [X, Z] = step(c); if (!O.grab) { S.door(); life.door(c, (X - c.x) * cos(c.a) - (Z - c.z) * sin(c.a) < -.5 ? -1 : 1, OWNER.grab + .2); say(['Ut ur min bil!', 'Ut med dig!']); } if ((O.grab += dt) < OWNER.grab) return;
    const l = hypot(X - c.x, Z - c.z) || 1; c.vx = c.vz = c.r = 0; S.door(); G.shake = max(G.shake, .3); G.fall((X - c.x) / l * 4, (Z - c.z) / l * 4, 2.2); G.hurt(6); life.mood(f, 'mad', 8); O.t = 0; O.grab = 0; };
  return O; }
