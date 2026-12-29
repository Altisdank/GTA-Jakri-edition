# Handover: train and shop goods (branch of worktree wt/tag; steps 7 and 8 of natur.md)
Last commit seen as pictures and good: the train commit "Trains built from the front and side views". The shop commit after it (WIP) builds; its look was checked in pictures except for the last small changes listed below. NONE of the repo's tests has been run on the final state.

## Train (done, src/tag.js, src/img/tag.webp 236 kB, verktyg/tag_bild.py)
- Body in level slices (table SEC, printed by tag_bild.py), nose unrolled to its own picture, lit carriage with seats and people behind the side windows (per pixel, computers only; phones show the painted windows, lit at night), bogies with real wheels, roof boxes, pantograph, white lamps first and red lamps last, snow from sky.js.
- life.js, one line: trains going the other way had their noses turned inwards; now wagon(k, i ? i === n - 1 ? -1 : 0 : 1, i === 1, last). Fourth argument = red lamps.
- Seen: day, night, snow, grey train, both directions, phone.
## Shop (WIP: src/varor.js, src/varor.json, butik.js, butik_rum.js, src/img/varor.webp 432 kB, verktyg/varor_bild.py)
- varor.js: shapes per ware, one mesh per room (stock), shared light (gloss: lamps mirrored in floor, tiles and goods; shade map on the floor), paper bag. Alpha in varor.webp = where the paint may get another colour, not a cut-out. STOCK in butik.js says what stands where.
- The red bottle and red can are teal, no white wave. All words on goods are plain Swedish words, no brands.
- Paper bag: carry() in butik.js, uses only u w a k ph sp m act off staff of the people in kunder.js; kunder.js is not touched. NEVER SEEN in a picture (view "s" in butik_vy.js is meant for it).
## Not verified / next
1. Look at butik_vy.js views s, n (computer) and a, k, m (phone): new since the last look are simpler shapes on phones, and goods in the till rack less deep (they poked through its back).
2. Phone: 240 578 triangles in the whole shop against 133 138 before; just cut further, not measured. Goal: at or below the old number.
3. One run of butik.js got "STOPP 0.00,17.09" at 5mejeri on the way to (0, 17.5); 22 of 23 stops were ok. Probably a customer in the way, not confirmed: run it a few times.
4. Tests not run: err.js, ran.js, hit_cops.js, gta.js, snabb.js, butik.js mobil. butik.js was run once, on an earlier shop state.
5. Pictures 668 kB together, 510 kB more than before (budget 700).
## Measured (software renderer, noisy: calls, triangles, ms)
- Shop, computer, before: view a 25 / 121 066 / 131, g 62 / 233 486 / 111, m 38 / 233 104 / 132, whole shop 192 418 triangles.
- Shop, computer, after (one small change ago): a 25 / 498 994 / 241, g 69 / 927 226 / 226, m 43 / 928 052 / 281, whole shop 889 124.
- Station: only after, close views: 783-1316 calls, 1.0-1.9 M triangles, about 1000-2000 ms; before, other views: vyer.js tag 1177 / 1 604 009 / 959. Not the same places, so no real comparison yet: run vyer.js tag,tagnos,tagsida 0 on the new build.
## Commands
- python3 -I verktyg/tag_bild.py <sheets> src/img/tag.webp
- git show ef98b89:src/img/varor.webp > /tmp/old.webp ; python3 -I verktyg/varor_bild.py <sheets> /tmp/old.webp src/img/varor.webp src/varor.json
- bash build.sh src ut/ny.html ; export NODE_PATH=$(npm root -g) ; node verktyg/tag_vy.js ut/ny.html ut/t [a..m] [phone] ; node verktyg/butik_vy.js ut/ny.html ut/b [a..s] [phone]
