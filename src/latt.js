// How heavy the graphics may be. Phones always get the light models and pictures; on a computer the player chooses in the pause menu.
let g = 'auto'; try { g = localStorage.jgraf || g; } catch {}
export const phone = matchMedia('(pointer:coarse)').matches, graf = { v: phone ? 'auto' : g };
export const light = phone || g === 'lag';   // read once, while the town is built: a change of models needs a restart
/* the choice -> step in the ladder of main.js; auto finds its own */
export const STEP = { hog: 0, mellan: 4, lag: 6 };
export function chooser(box, note, set) { const paint = () => { for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.g === graf.v); note.hidden = (graf.v === 'lag') === light; }; paint();
  for (const b of box.children) b.onclick = () => { graf.v = b.dataset.g; try { localStorage.jgraf = graf.v; } catch {} paint(); set(graf.v); b.blur(); }; note.onclick = () => location.reload(); }
