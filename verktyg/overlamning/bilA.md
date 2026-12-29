# bilA: src/hd.js and the kinds polis, s019, s020, s021, s023, s024, s026, s034, s036, the player's car (branch v4-bilA, holds v3-bilar)
## Done
- hd.js: rounded mirrors with glass on the back (paint colour with `cap: 1`), interior and driver behind the windows, lamps as boxes with a beam (`FRONT`), rails and beacon that stand on the roof, a small fin where one is painted (`fin`), clear lacquer. s037, s038, s039, s054 are never repainted (`one: 1`).
- Glass is marked in the alpha of the picture (150 = glass). hd.js guesses by darkness if it is missing.
- The nine kinds are rebuilt with `bil_form.py`, which got `deck` (pick-ups) and `bed` (flatbed). polis too.
- The player's car (`c.full`) is the body of s057, painted red when the page starts (`redden`), with the plate meshes of tank.js on it. Without hd_s057 the old estate is drawn.
- Shared files: life.js (one word: kind 'full'), tank.js `dress` (old body only as fallback).
## Commands
- `python3 verktyg/bil_form.py verktyg/fordon/s019.json`, then ALWAYS `python3 verktyg/bil_mask.py s019` (bil_form overwrites the alpha). `-v` draws the mask. Exceptions per kind in verktyg/glas.json; the black cars have outlines by hand.
- `node verktyg/bilar_bild.js page.html out.jpg polis,s019,full [night|brake|far]`: seen in the game. The first car in the list has its lamps off at night, that is the script.
- verktyg/bilvy/visa.js + visa_kor.js: hd.js without the game, close-ups, `:driver :brake :burnt :wreck :col#rrggbb`. vv.sh shows how it is started (paths to be adjusted).
- New kind: two files, name in KAT/TYP, a line in FRONT, `cap`/`fin` in OWN, bil_mask.py.
## Round 5 (after the merge)
- Every kind except s024, s026, s034-s038, s053, s054, s056 closely, seen in the game by day; s021, polis, full, s027, s029, s043, s055, s058 at night; polis, full, s036 braking; full burnt and wreck. Entering, driving, every camera, leaving: seen.
- Glass outlines: s023, s047, s051 by hand, s029, s043 with `off` (glas.json). The plates of the red car tilted the wrong way and sank into the bumper; `plates` now clears the highest point behind them.
- Bonnet view: the camera stood inside most cars (only wheels and arches to be seen). `c.eye` [z, y] is now set per kind from the foot of the windscreen; the mower has the rider's eyes. Check: `node verktyg/huv.js out.jpg`.
## Known faults
- Small dark rest of the painted mirror beside the mirror housing, seen only at 2 to 3 metres. s023 in a pale colour has a slightly mottled line on the pillar and under the windows.
- FRONT and KEEP are measured by eye.
- No measurement of draw calls, triangles and frame time. Phone (LITE) not looked at.
