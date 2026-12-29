# Handover: the tank (sheet 035) and the ride-on mower (sheet 025), branch v4-tank

## State: both are built, driven and looked at in the game. The tests have NOT been run.
- `src/hd_vagn.js`: the shapes (made when the page loads, no .bin) and the materials. `tank(fine)`, `link`, `roadWheel`, `sprocket`, `mower(fine)`, `handwheel`, `mowerWheel`, `mats(sn)`. fine: 2 = computer, 1 = phone close by, 0 = far away.
- `src/pansar.js`: `dressTank(c, scene)` puts the tank together: hull, `c.tur`, `c.gun` as separate parts, two belts of loose links, wheels, lamps. `c.roll()` moves each belt by its own side's distance; called from `K.tick`.
- `src/tank.js`: the old tank drawing in `dress` is replaced by one line, `Object.assign(c, { full: 1, kit: g, kitA: g }); dressTank(c, scene);`. `K.fire` now starts the shell exactly at the mouth (GUN, PIVOT, MUZZLE), about 0.27 m higher than before; the automatic aim is lowered to match.
- `src/klipp.js`: rewritten. Wheels, steering, handwheel, lamps, and the player's own body (hjalte.js on bones of its own, made at the first drive). Speed limits unchanged.
- `src/img/hd_vagn.webp` (75 kB): paint, steel, tread, rim, lamps. The red paint and the steel are tiles made from pieces of the sheet plus painted wear, not whole views laid on.
- Triangles, tank: 25552 close (budget 25000, slightly over), 16758 phone, about 3900 far. Mower: about 11900 close, without the driver.

## Seen in pictures
Tank: day, snow, night, phone size, far, turret turned and gun lifted. Mower: day, snow, night. Shadows on both.

## Not checked
- err.js, boom.js (hit, kids, touch), inne.js tank, gta.js drive, snabb.js: none run. No frame time or draw call measurement.
- Shooting with the new muzzle height and aim: never fired in a picture or a test.
- Lamps lit at night: the night pictures were taken with the lamps still off (the script set the hour too late; it is corrected, the new pictures were stopped). Brightness (`n * 4` in klipp.js, `n * 3.2` in pansar.js) is therefore a guess.
- Belts and wheels moving: only still pictures. Brake lamps, recoil, burnt mower, mower far away and on a phone: not looked at.

## For the one who merges
- Helper bilA works in `dress` in the same file. Keep bilA's car and end `dress` with the line above. If the red car becomes one of the fine cars (`c.hd`), it must be hidden when `c.tank` is set, otherwise it is drawn inside the tank.

## Commands
- Picture sheet: `python3 -I verktyg/vagn_bild.py <folder with 035.bin and 025.bin> src/img/hd_vagn.webp`
- Build: `bash build.sh src ut/ny.html`
- Look: `NODE_PATH=$(npm root -g) node verktyg/vagnbild.js ut/ny.html ut/a.jpg tank|klipp [night] [snow] [mobil] [far]`
- Tests read jakriborg.html in the root: copy the build there, then `git checkout jakriborg.html`.

## Next
1. Run the tests above. 2. Night pictures, set the lamps. 3. Fire with the turret turned and look at the first frames. 4. Take away some 600 triangles on the tank.
