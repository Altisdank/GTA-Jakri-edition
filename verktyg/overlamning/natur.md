# Handover: plants, ground, train, shop goods (branch v3-natur)
Task: trees with volume, soft spruce, real benches, better ground and snow, rounded train with glass, sharper goods. Helper "hus" owns houses.js, hansa.js, front.js. Budget 1200 kB extra pictures.

## State: the game itself is UNCHANGED. Only tools, pictures and one unused module exist.
Done
- `verktyg/gront_bild.py <folder with NNN.bin> <out folder>` makes all plant and ground pictures. Its results were looked at as pictures and are good. They lie in `verktyg/overlamning/natur_img/` (about 0.9 MB together; they replace grass, cobble, asphalt, bark). NOT in src/img yet, because main.js uses the old bark layout and asphalt scale; everything in src/img goes into the page.
  - lov.webp 1536x1536, 3x3 squares, branches grow left to right: 0 broadleaf, 1 birch, 2 maple, 3 bush, 4 spruce branch (painted), 5 geranium top, 6 hollyhocks, 7 tall grass, 8 broadleaf 2. Cream flowers on 079 are turned into leaves.
  - bark.webp: left half brown bark, right half birch; repeats up and around. ting.webp: top half two bench planks, lower left barrel staves (v 0..0.5), lower right iron. jord = soil with leaves, hack = leaf wall.
- `verktyg/vyer.js <html> <out prefix> [names|alla] [snow 0|1] [phone]`: fixed views, prints draw calls, triangles, ms (software renderer, noisy). `verktyg/ark.py <out> <cols> <width> <jpgs>` puts them on one sheet.
- Baseline before any change, 800x480 desktop, winter: `verktyg/overlamning/natur_bas.txt`. The phone baseline was not measured.

Half done
- `src/gront.js`: bundles, but NEVER run or looked at, not imported anywhere. Trees (4 kinds, near = shapes in instances, far = one turning card photographed from the shape at start), leaf material (wind, snow), spruce, barrel, tub plants, bench. Expect to tune sizes, shade, snow.

Not started: wiring, snow and ground shader, train, goods, customers carrying goods, tall grass, tests.

## Known faults
- vyer.js: camera ends up inside houses in park, torg, lund and falt; the bicycle handlebar shows in bank, mark and tag. Move those points, and put the player some metres behind the camera. There is no shop view.
- cobble: check the join between tiles in the game. Four benches on C.torg are boxes today.
- hack.webp has no use yet (plan: core of the ball bush, maybe hedges; hedges need collision).

## Plan
1. Copy natur_img to src/img. main.js: the tree block `if (T.length) {...}` (blob, C cards) becomes `T.map(([x,z],i) => one(x, z, 5+rnd()*5, kind, rnd()))` + `init(scene, renderer, list, Land.near)`; call `green.tick(cam)` at the end of view() and expose `green` on window.twin (vyer.js calls twin.green.tick). Keep the number of rnd() calls or accept a changed town; T positions are also used for collision. Note `T` name clash.
2. land.js: replace the crossed cards in build() by `cards(list, OX, OZ)` per square, dispose the instances with the square, export `near(x, z, R)` with the same trees. TX/TZ and road() test must stay the same for trunks().
3. jul.js: use spruce(9.5, 2.75) with leaves(), bark() and tips as bulbs. Keep `bulbs`, `spans`, posts, lamps (jul.js test at the root).
4. world.js: benches (platform, bridge, torg, `bench`) with bench(w) + thingM(); tubs with barrel() + plant(). Everything is baked per material, so all geometries of one material need the same attributes (color, aW). prop() must stay so that things can be smashed. Do not change the number of r() calls.
5. Ground, in patchy() of main.js: grass and asphalt mix two shifted samples (choose by noise) so no repeat is seen; asphalt tile about 1.1 m, grass 2.2 m, cobble 2.1 m; relief from three samples of brightness turned into a normal in world x/z, only when wxQ.x > 0; set RELIEF 0 there. Macro light/dark noise stays.
6. Snow in sky.js common shader: bumps by noise gradient near the ground, slight sparkle, blue in hollows; desktop only. Cut-outs get a tenth of the snow, materials raise it with wxK = 10.
7. Train, tag.js: new sheet with 084 front, 085 and 086 sides at 2048 px (today 1024). Body sections from the outline of 084 and the nose line of 085; choose front or side picture per point by the normal, as hd.js does. Glass where the picture is dark: roughness .05. Keep length 18.2, height and wagons() interface; ore = grey version. No operator name.
8. Goods: src/img/varor.webp already has the older small versions of these goods. Raise to 2048x1536 with 087, 089-095 and use tex(..., k = 2) in butik.js on desktop only. The red soda bottle (093) AND the red can `lask` have a white wave: remove the wave and change the red to teal. Customers (kunder.js) carry nothing today: give those past TILL a paper bag (087) in the hand.
9. Tests: err.js, butik.js, ran.js, hit_cops.js smash, jul.js, rutsno.js, snabb.js "iPhone 13 landscape" (they read jakriborg.html in the worktree; do not commit it). Measure again with vyer.js, desktop and phone.

## Commands
bash build.sh src ut/ny.html ; export NODE_PATH=$(npm root -g) ; node verktyg/vyer.js ut/ny.html ut/ny gran,alle,tradnara 1 ; python3 verktyg/ark.py ut/ark.jpg 3 640 ut/ny_*.jpg
