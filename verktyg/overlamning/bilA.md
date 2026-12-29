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
## Known faults
- s029: painted roof rails count as glass (needs `off` in glas.json). s043, s047, s051: a little roof counts as glass. s023 in a pale colour: ragged glass edge at the waist line. Small dark blobs beside the mirrors (shadow or remains of the mirror in the picture).
- FRONT and KEEP are measured by eye.
## Not tested
- Seen in the game, day: polis, s019, s021, s023, s024, s026, s038, full, s027, s055. Night: s019, s020, s023, s026, s027, s037, s043, s054, s055, s056, polis, full. The other kinds have not been seen in the game with the new hd.js.
- Not seen: brake, burnt, wreck, far mesh and phone (LITE) with the final version; entering, leaving, driving, first-person view and the tank change of the red car.
- No measurement of draw calls, triangles and frame time against 14af3a5.
- Of the test scripts only err.js has been run (no errors). Left: gta.js, rutsno.js, hit_cops.js, boom.js, inne.js, handbroms.js, traffic.js, snabb.js. Some need the variable KOD.
