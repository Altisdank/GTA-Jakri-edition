// Cheats that can be switched on and off while playing, and the roofs they make reachable.
export const cheat = { fly: false, float: false, strong: false, god: false, calm: false, high: false }, air = { g: 1 };
export const LIST = [['fly', 'Flyga', 'Mellanslag upp, C ner', 'FLYG'], ['float', 'Ingen tyngdkraft', 'Allt svävar, du med', 'SVAV'], ['strong', 'Superstyrka', 'Slå iväg bilar, hoppa högt', 'STARK'], ['god', 'Odödlig', 'Inget kan skada dig', 'ODOD'], ['calm', 'Ingen polis', 'De bryr sig inte', 'LUGN']];

/* roofs: every flat or sloping triangle above head height, sorted into 4 m squares the first time a cheat is used */
let grid; const key = (i, j) => (i + 512) * 1024 + j + 512;
export function roofs(scene) { if (grid) return; grid = new Map(); scene.updateMatrixWorld(true); const a = [0, 0, 0, 0, 0, 0, 0, 0, 0];
  for (const o of scene.children) o.traverse(m => { if (!m.isMesh || m.isInstancedMesh || !m.visible || !m.userData.still) return; const p = m.geometry.attributes.position, ix = m.geometry.index, e = m.matrixWorld.elements, n = ix ? ix.count : p.count;
    for (let t = 0; t < n; t += 3) { for (let k = 0; k < 3; k++) { const i = ix ? ix.getX(t + k) : t + k, x = p.getX(i), y = p.getY(i), z = p.getZ(i); a[k * 3] = e[0] * x + e[4] * y + e[8] * z + e[12]; a[k * 3 + 1] = e[1] * x + e[5] * y + e[9] * z + e[13]; a[k * 3 + 2] = e[2] * x + e[6] * y + e[10] * z + e[14]; }
      if (Math.max(a[1], a[4], a[7]) < 2.2) continue; const ux = a[3] - a[0], uy = a[4] - a[1], uz = a[5] - a[2], vx = a[6] - a[0], vy = a[7] - a[1], vz = a[8] - a[2], nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx, l = Math.hypot(nx, ny, nz); if (Math.abs(ny) < .12 * l || Math.abs(ny) < .12) continue;
      const T = [a[0], a[2], a[3], a[5], a[6], a[8], a[1], -nx / ny, -nz / ny], x0 = Math.min(a[0], a[3], a[6]) >> 2, x1 = Math.max(a[0], a[3], a[6]) >> 2, z0 = Math.min(a[2], a[5], a[8]) >> 2, z1 = Math.max(a[2], a[5], a[8]) >> 2; if ((x1 - x0) * (z1 - z0) > 4000) continue; for (let i = x0; i <= x1; i++) for (let j = z0; j <= z1; j++) { const q = key(i, j); let c = grid.get(q); if (!c) grid.set(q, c = []); c.push(T); } } }); }
/* the highest roof over a point that is not above `max`; 0 when there is none */
export function top(x, z, max = 1e9) { const c = grid && grid.get(key(x >> 2, z >> 2)); let b = 0; if (c) for (const t of c) { const s = (t[2] - t[0]) * (z - t[1]) - (t[3] - t[1]) * (x - t[0]), u = (t[4] - t[2]) * (z - t[3]) - (t[5] - t[3]) * (x - t[2]), v = (t[0] - t[4]) * (z - t[5]) - (t[1] - t[5]) * (x - t[4]); if ((s < 0 || u < 0 || v < 0) && (s > 0 || u > 0 || v > 0)) continue; const y = t[6] + (x - t[0]) * t[7] + (z - t[1]) * t[8]; if (y <= max && y > b) b = y; } return b; }

export function panel(set) { const b = document.getElementById('fusk'), box = document.getElementById('fuskbox'), rows = {}; let open = false, typed = '';
  const show = o => { open = o; box.hidden = !o; b.setAttribute('aria-expanded', o); if (o && document.pointerLockElement) document.exitPointerLock(); };
  const paint = () => { for (const [k] of LIST) rows[k].setAttribute('aria-pressed', cheat[k]); b.classList.toggle('on', LIST.some(([k]) => cheat[k])); };
  const flip = k => { set(k, !cheat[k]); paint(); };
  LIST.forEach(([k, name, tip], i) => { const r = document.createElement('button'); r.innerHTML = `<kbd>${i + 1}</kbd><span><b>${name}</b><small>${k === 'fly' && matchMedia('(pointer:coarse)').matches ? 'Styr med Upp och Ner' : tip}</small></span><i></i>`; r.onclick = () => { flip(k); r.blur(); }; rows[k] = r; box.append(r); });
  b.onclick = () => { show(!open); b.blur(); }; paint();
  addEventListener('keydown', e => { if (e.repeat || e.ctrlKey || e.metaKey) return; if (e.code === 'KeyM') return show(!open); if (e.code === 'Escape') return show(false); const d = /^(?:Digit|Numpad)([1-5])$/.exec(e.code); if (d) return flip(LIST[d[1] - 1][0]); if (e.key.length === 1) { typed = (typed + e.key.toUpperCase().replace('Ä', 'A').replace('Ö', 'O')).slice(-8); const c = LIST.find(q => typed.endsWith(q[3])); if (c) { typed = ''; flip(c[0]); } } }); return { show, flip }; }
