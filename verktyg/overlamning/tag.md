# Handover: train and shop goods (branch of worktree wt/tag; steps 7 and 8 of natur.md)
Last commit seen as pictures and good: the train commit "Trains built from the front and side views". The shop commit after it (WIP) builds; its look was checked in pictures except for the last small changes listed below. See the second round below.

## Train (done, src/tag.js, src/img/tag.webp 236 kB, verktyg/tag_bild.py)
- Body in level slices (table SEC, printed by tag_bild.py), nose unrolled to its own picture, lit carriage with seats and people behind the side windows (per pixel, computers only; phones show the painted windows, lit at night), bogies with real wheels, roof boxes, pantograph, white lamps first and red lamps last, snow from sky.js.
- life.js, one line: trains going the other way had their noses turned inwards; now wagon(k, i ? i === n - 1 ? -1 : 0 : 1, i === 1, last). Fourth argument = red lamps.
- Seen: day, night, snow, grey train, both directions, phone.
## Shop (WIP: src/varor.js, src/varor.json, butik.js, butik_rum.js, src/img/varor.webp 432 kB, verktyg/varor_bild.py)
- varor.js: shapes per ware, one mesh per room (stock), shared light (gloss: lamps mirrored in floor, tiles and goods; shade map on the floor), paper bag. Alpha in varor.webp = where the paint may get another colour, not a cut-out. STOCK in butik.js says what stands where.
- The red bottle and red can are teal, no white wave. All words on goods are plain Swedish words, no brands.
- Paper bag: carry() in butik.js, uses only u w a k ph sp m act off staff of the people in kunder.js; kunder.js is not touched. NEVER SEEN in a picture (view "s" in butik_vy.js is meant for it).
## Shop, second round (branch w5-butik)
- varor.js: goods lie in pieces of 2.8 m floor, each in two versions; the full shapes are drawn within 3 m of the camera, simpler ones further off (three calls update() on them itself, isLOD). shape(n, q): q 2 / 1 / 0; phones only have 0.
- Load per view, computer, before -> after: a 476 000 -> 186 000, d 492 000 -> 232 000, g 895 000 -> 361 000, m 895 000 -> 259 000. More calls (about +15 to +40). The number "tri" from butik_vy.js counts both versions and all people, not what is drawn (1.3 million in memory).
- Phone: whole shop without people 128 780 (old goal: at most 133 138). People in every figure add about 102 000 in memory.
- Till racks: the goods stood inside the board; now on small shelves in front of it. Paper bag hangs from the fingers (grip in kunder.js). Hanging signs readable from both sides.
- The stop at 5mejeri was a customer standing at (0, 17.5): waits up to 8.5 s and then 3.5 s for others. Whoever is leaned on for .8 s now makes way (nudge in kunder.js).
- First visit: the soft people were never drawn by warm(), which cost one picture three times as long as the others. Now they are, no long picture at the door (verktyg/butik_dorr.js).
- Police never came after a robbery: they looked for a way to a place inside the shop, which is bigger than its house. spot() in cops.js uses the door instead; ran.js checks it (polis: stars, seconds, metres).
- Trains: the carriages were hollow at the ends (sky seen through them past the bellows): end walls, and the two bellows meet instead of overlapping. verktyg/tag_gang.js: a train coming, standing, leaving, gone.
## Commands
- python3 -I verktyg/tag_bild.py <sheets> src/img/tag.webp
- git show ef98b89:src/img/varor.webp > /tmp/old.webp ; python3 -I verktyg/varor_bild.py <sheets> /tmp/old.webp src/img/varor.webp src/varor.json
- bash build.sh src ut/ny.html ; export NODE_PATH=$(npm root -g) ; node verktyg/tag_vy.js ut/ny.html ut/t [a..m] [phone] ; node verktyg/butik_vy.js ut/ny.html ut/b [a..s] [phone]
