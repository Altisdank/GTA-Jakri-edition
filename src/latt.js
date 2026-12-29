// How heavy the graphics may be. Phones always get the light models and pictures; on a computer the player chooses in the pause menu.
let g = 'auto'; try { g = localStorage.jgraf || g; } catch {}
export const phone = matchMedia('(pointer:coarse)').matches, graf = { v: phone ? 'auto' : g };
/* a phone that runs out of memory just drops the page. The page says that it is alive while it is in sight; if it was never signed off, the last visit ended in a crash, and then the game starts simpler: `weak` 1, after another crash 2. Two weeks later it tries the good picture again */
const get = k => { try { return localStorage[k]; } catch {} }, put = (k, v) => { try { localStorage[k] = v; } catch {} };
export const weak = (() => { if (!phone) return 0; let [n, t] = (get('jkrasch') || '0 0').split(' ').map(Number); if (Date.now() - t > 12096e5) n = 0; if (get('jlever') === '1') put('jkrasch', `${n = Math.min(2, n + 1)} ${Date.now()}`); const on = () => put('jlever', document.hidden ? '0' : '1'); on(); document.addEventListener('visibilitychange', on); addEventListener('pagehide', () => put('jlever', '0')); addEventListener('pageshow', on); return n; })();
export const light = phone || g === 'lag';   // read once, while the town is built: a change of models needs a restart
/* the choice -> step in the ladder of main.js; auto finds its own */
export const STEP = { hog: 0, mellan: 4, lag: 6 };
export function chooser(box, note, set) { const paint = () => { for (const b of box.children) b.setAttribute('aria-pressed', b.dataset.g === graf.v); note.hidden = (graf.v === 'lag') === light; }; paint();
  for (const b of box.children) b.onclick = () => { graf.v = b.dataset.g; try { localStorage.jgraf = graf.v; } catch {} paint(); set(graf.v); b.blur(); }; note.onclick = () => location.reload(); }
