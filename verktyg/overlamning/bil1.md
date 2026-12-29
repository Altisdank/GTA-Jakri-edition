# Handover: the car engine (branch v3-bil1)

## Done, and how far it was checked
- `src/hd.js` rewritten. One kind = `src/hd_<name>.bin` + `src/img/hd_<name>.webp`, found by name at build time (glob import, no import list). `KAT` (28 names, place = kind number in bilar.js), `TYP` (the eight in fordon.js) and `OWN` (extras per kind) at the top are the one place that says which car is which. A missing file means the old drawing is used.
- `makeFleet`: all cars of a kind in one instanced draw, wheels, mirrors and trim included. A second, simpler mesh (`rough`, made at load) beyond 34 m, 15 m on phones; phones get half-size pictures. Per car: snow, brake, headlamps, burnt, wreck without wheels, wheel turn, steering, lean, other paint colour (only for kinds with a strong own colour).
- `src/life.js`: a car with a fine kind loses `kat`/`ty` and gets `c.hd`; `fleet.put` in `setCar`, `fleet.cull` in `cull`. `c.kit` on police cars now only holds the blue lamps.
- `verktyg/bil_form.py`: same file format. New optional settings: `smear` (boxes [x0,y0,x1,y1] over the drawn mirrors, `side`/`side2`), `deck` [z, width] (pick-ups: full width behind z), `bed` [z0, z1, floor, side thickness] (open flatbed), `q` (webp quality).
- Settings and files for 019, 020, 021, 023, 024, 026, 034, 036: about 6000 to 7000 triangles, 117 to 162 kB each. Over the 150 kB budget: 023 (158), 024 (154), 026 (151), 036 (162). Lower `ppm` or `q`.
- Checked: the build runs (6.8 MB with the eight cars), `err.js` said ok and the police car looked right, both BEFORE the eight new cars, the new mirror place and the new police roof rails went in.

## Not checked
- The eight new cars have never been looked at in the game. The settings were read off a grid by eye.
- Mirrors (`mir`, guessed from the windscreen in `trim`), rails and the beacon on 024: not looked at.
- Not looked at: other paint colours, tail lamps on red cars (`hK.y`), headlamps at night on white cars, the far mesh, burnt, wreck, flying cheat, phones.
- Not run: hit_cops, gta, inne, rutsno, boom, and the draw call and frame time comparison before/after.

## Which sheet is which old kind (matched by eye against src/img/bilar.webp)
0-27: 027 028 030 032 033 037 039 041 043 044 042 045 046 047 049 052 048 050 051 053 038 054 056 058 057 055 036 034. fordon.js: budbil 021, elbil 019, familjebil 029, kombi 026, pickup 024, sedan 031, smabil 020, suv 023. Files are named `hd_s027` and so on. The catalogue sheets were being made on branches v3-bil2 and v3-bil3.

## Not started
- The red car with the key (`dress` in src/tank.js): the plan was s038, name in `FULL` in hd.js, which nothing uses yet. s038 in traffic only gets other colours, so it is not mistaken for that car.
- 035 tank (turret must still turn and shoot) and 025 ride-on mower (src/klipp.js).
- UTVECKLING.md still describes the old way of adding a car.

## Next steps
1. Build, look at the eight cars, correct the settings, make them again.
2. Merge the files from bil2 and bil3, look at every kind, set `mir`, `cap`, `rail` in `OWN` where needed.
3. Red key car, tank, mower. 4. The tests above and the before/after measurement.

## Commands
- Grid for reading off pixels: `python3 verktyg/bil_rutnat.py 026 <folder with NNN.bin> out.png`
- Make a car: `python3 <repo>/verktyg/bil_form.py <repo>/verktyg/fordon/s026.json`, from a folder where the `sheet` path in the json is right (`../delad/v3/NNN.bin`); then copy `s026.bin` to `src/hd_s026.bin` and `s026.webp` to `src/img/hd_s026.webp`.
- Build: `bash build.sh src ut/ny.html` (src/node_modules is a symlink here, not in git).
- Many cars in one picture, four views each: `NODE_PATH=$(npm root -g) node verktyg/bilar_bild.js ut/ny.html ut/a.jpg s019,s020:1,polis [night|brake|far]` (`:1` = second car of that kind). DOES NOT WORK YET: its only run stopped in `T.sim` inside the loop over the cars, with a non-finite value sent to the sound (`setTargetAtTime`). Cause not found; it may be the script (how it moves the cars) or the new code, so check that first.
- One car, six views: `node verktyg/bilbild.js ut/ny.html ut/p "L.cars.find(c=>c.hd==='s026')"`, then `python3 verktyg/bilbild_mosaik.py ut/p`.
- The tests read jakriborg.html in the repo root: copy the build there, do not commit it. That file IS tracked, so restore it with `git checkout jakriborg.html`.
