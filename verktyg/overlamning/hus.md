# Handover: the houses of Jakriborg (branch v5-hus, now w5-hus)

Computers get real walls from `src/fasad.js`; phones keep the old flat pictures (`desk()` in `fasad.js` decides). Pictures added: `dorrar.webp` 113 kB, `roof.webp` 8 to 23 kB. Budget 900 kB.

## State per step
1. Roof gap and the dark lines at the roofs: gone. They were beams of the half-timbered houses: back walls against the other row had beams that came up through the roof, the top beam stuck out above the eave as black dashes, and beam ends lay in the same plane as walls. All in `beams` in `fasad.js` and one word in `houses.js`.
2. Openings, recessed windows, frames, sills, plinth, cornice, steps, doors from 067/069 tinted by the house colour: done.
3. Glass: rooms, curtains, lamps, candle arches and stars in winter, pot plants in summer, sky and roofline reflections, own shadow of the recess: done, all in the shader `GLASS_`.
4. Brick, plaster, dirt, soot under sills: done. The hard patches from `under` are gone on computers, not on phones.
5. Roof tiles, tile ends, ridge tiles, gutters, pipes, chimneys (they used to float), dormers: done.
6. Beams, lanterns (built as geometry after 066, the picture itself is not used), window boxes: done. The flower box and climbing plants still use the old plant sheet, not 072/081/082 anew. In winter roses become ivy and hollyhocks become bushes.
7. `hansa.js`: `real()` builds the same facades from the list `H`. Pictures 074/077 are not used. The x-pattern windows and the ring on the gable are not made. Backs and the sides above lower neighbours are still plain.

## How it works
- `houses.js`, `front.js` and `hansa.js` hand over walls and openings; `Front.finish` calls `Fas.finish`. Shop fronts remove openings through `Fas.clear`.
- 107 cells of 34 m. The flat version is made at the start. The detailed one is built by `boss` in `Fas.finish`: 2 to 4 ms per picture, from 130 m, nearest first and ahead of you; thrown away beyond 260 m. After a jump of more than 25 m the cells within 45 m are built at once (100 to 200 ms). Real openings under 75 m, frames and lanterns under 24 m, shorter when `FINE[0]` is 0.
- Two shared materials (`solid`, `pane`). `breakable(m, name)` is called there, so the shell holes should show.
- An invisible mesh with the old plain walls takes rays, shells and the cheats' roofs (`scene.userData.houses`).
- The random numbers of the old path are used up in the same amounts. `twin.scene.userData.fasad` has counts and build time.

## Numbers (software renderer, busy machine: times are only a rough guide)
Before (1280x720): bugg 293 calls, 401991 triangles | mat 245, 386827 | nara 612, 797379.
After (900x560): bugg 253, 501849 | mat 213, 466978 | hansa gate 573 to 585, about 850000 | nara 585, 886379 (measured before cells were made on demand).
Milliseconds are not comparable, the picture sizes differ. Building at the start took 255 to 383 ms. The other views of the old table are not measured after.

## Stutter (verktyg/ryck.js, main thread only, noisy machine)
Before: one cell took 27 to 81 ms in a single picture (150 for the biggest). After: building at most about 6 ms in a picture (median picture 9 ms). `T.draw` in Köpmannagatan 33 to 10 ms, the square 20 to 9 ms. What is left over 16 ms comes from elsewhere (first use of materials, trees).

## Checked
- err, butik, ran, vagg, tri, boom hit, hall, snabb "iPhone 13 landscape": fine. tri.js skips meshes without points (live version has them too).
- Same town: 2244 walls, doors, car park and 729 things identical (things within .000004 m). 361 walls moved at most .19 m: side walls longer and back walls against the other row or the row at Hansavägen.
- Holes show on the new walls and are still there after a lost graphics context. Shop windows on the street are lit at night (`front(..., night)` in `world.js`).

## Not done or not checked
- A real graphics card. `verktyg/plan.js` still finds 1.6 m2 in the whole town in the same plane, small strips between tiles of nearly the same colour.
- x-pattern windows and the ring on the gable at Hansavägen. From the street the plain sides there look fine.

## Commands
    export NODE_PATH=$(npm root -g); mkdir -p ut; bash build.sh src ut/b.html
    node verktyg/husvyer.js ut/b.html ut/d bugg,mat,nara dator 900x560 16.67      # hour 22.6 = night; 'ut/b.html?jul=0' = summer; "@x/y/z/tx/ty/tz" = any camera
    node verktyg/huslik.js old.html new.html
    node verktyg/ryck.js ut/b.html 13             # stutter along the streets
    node verktyg/plan.js ut/b.html                # surfaces in the same plane
    python3 -I verktyg/dorrar.py <folder with 062 067 069 .bin> src/img
