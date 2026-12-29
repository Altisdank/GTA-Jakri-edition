# Handover: plants, ground, snow (branch v4-natur)
Train and shop goods (old steps 7 and 8) belong to another helper. Looked at in the software renderer only.

## State per step
1. Pictures and trees in the town: DONE. `src/gront.js` is wired in main.js (`Green.init`, `green.tick(cam)` in view(), `twin.green`). Places, trunks and the number of rnd() calls are unchanged. December and January (`season()`): bare trees with snowy twigs (`bare()`, twigs painted by `twig()` into the leaf sheet). Rest of the year: leaves. Near (48 m, phone 24 m) real shapes, further away one card photographed at start.
2. land.js: DONE. `cards()` per square, `near()` for the real ones, squares dispose their instances. trunks() untouched.
3. jul.js spruce: DONE (needles, dark heart, bulbs, baubles, star).
4. world.js: DONE. Benches (platform, bridge, square, royals), barrels with plants (winter: clipped bush or small spruce), real iron railing near the camera along the trench (picture further off, `Green.railC`), every third run of picket fence is a hedge. All props still go through prop(); smashing tested.
5. Ground: DONE. `patchy()` in main.js: two mixed samples (grass, asphalt), relief from the picture in world x/z, no branch on distance, own program key per texture. Cobble join repaired in verktyg/gront_bild.py. Lawns and the preschool yard have grass.
6. Snow in sky.js: DONE. Bumps, blue hollows, sparkle, desktop only; stones look through where people walk; broken edges on ploughed roads.
9. Tests: see the end.

Touched outside the task's files: houses.js (`cobble(k)` takes a size), look.js (one line: the sky follows the camera; before, Lund had a black sky).
New materials that patch the shader and are baked into the town need `userData.holes = 1`, otherwise blast.js throws their onBeforeCompile away.

## Since the merge (branch w5-natur)
- Spruce: less snow, clearly green, brighter bulbs a little outside the needles. Looked at day and night.
- Fields (`rows` in land.js): stubble or crop rows along the field's longest side (`aF`), wheel tracks every 12 m, straw through the snow. Base grass (`patchy`, option `tuft`): tufts through the snow. Everything fades by size of a pixel on the ground.
- Black dashes in the ground, seen only by the player: never reproduced, so these are the possible causes, all removed:
  1. noise used sin() of large numbers, which differs between graphics cards and breaks along its squares: whole-number hash in sky.js (`wxR`); same look, but patches lie elsewhere
  2. road cracks and patch edges thinner than a pixel became dashes: they fade with `fwidth`
  3. crossing streets lay at exactly the same height: up to 14 mm apart, wider on top
  4. a broken number (NaN) in one pixel was spread by motion blur, glow and reflections: stopped in the material (`opaque_fragment`) and at every read in look.js (`ok_`, read as bits)
  5. motion blur divided by zero for points beside the previous camera
  6. folded road pieces could be lit from below: ground materials have `UPP`
  7. camera near grows above 22 m, so flying leaves depth for the sheets
- Crossings: `meet` in main.js takes away snow bank and dust where another street joins. The wheat at Hansavägen is stubble in winter. Blood gets no snow (`TORR`).
- Tests on the last build: err, vader, snabb (iPhone 13 landscape), hit_cops smash, hit_props smash. On the build before the crossings, stubble and blood: jul, dygn, halka, rutsno (bil, passat), cykel, land, gata, the other parts of hit_props. A hedge being smashed was not looked at on its own. dygn.js now ignores the missing intro.mp4, which lies beside the page and not in the repo.
- Phone still shows hollyhocks in winter: front.js swaps them only on computers.
- Checked and fine: textures under conditions use textureGrad or uniform conditions only; the shadow maps have no mipmaps; the seam between `sun` and `sun2` (40 to 54 m from the shadow centre, which lies 22 m ahead) blends, and the ground casts no shadow; sheets are 1 cm or more apart, near .1 gives 1 mm at 40 m.
- If the dashes come back: ask for a photo and whether they move with the camera; try setLv 3 (relief stays) and 4 (relief off), then `L.blur = 0`.

## Numbers, desktop winter, draw calls / triangles / ms (noisy), before -> now
gran 552/707k/1032 -> 535/856k/1152; gran2 558/668k/1515 -> 531/809k/2316; alle 790/752k/942 -> 740/959k/982; gata 663/829k/1349 -> 632/970k/1221; mark 865/987k/1335 -> 801/1201k/908; kruka 771/921k/1161 -> 703/1065k/1062. park, torg, lund had their camera inside houses before and cannot be compared.

## Commands
bash build.sh src ut/ny.html ; export NODE_PATH=$(npm root -g)
node verktyg/vyer.js ut/ny.html ut/ny gran,gran2,tunna,racke,hack,nattgran 1 [phone] ; python3 verktyg/ark.py ut/ark.jpg 3 640 ut/ny_*.jpg
node verktyg/gront_prov.js ut/p 1   (plants alone, no town, quick; 0 = summer)
python3 verktyg/gront_bild.py <folder with NNN.bin> <out>   (then copy to src/img; jord.webp is not used)
