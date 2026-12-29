# Handover: the houses of Jakriborg (branch v4-hus)

Computers get real walls from `src/fasad.js`; phones keep the old flat pictures (`desk()` in `fasad.js` decides). Pictures added: `dorrar.webp` 113 kB, `roof.webp` 8 to 23 kB. Budget 900 kB.

## State per step
1. Roof gap: walls and roofs reach the middle of the block (`back` in `houses.js`). The dashed gap was not seen again in the software renderer. A thin dark line, a few cm, is STILL there where two eave-to-street roofs meet (view `@4/14/26/-8/8/36`); lining up the ridges did not remove it. The relief guard already existed in `sky.js`.
2. Openings, recessed windows, frames, sills, plinth, cornice, steps, doors from 067/069 tinted by the house colour: done.
3. Glass: rooms, curtains, lamps, candle arches and stars in winter, pot plants in summer, sky and roofline reflections, own shadow of the recess: done, all in the shader `GLASS_`.
4. Brick, plaster, dirt, soot under sills: done. The hard patches from `under` are gone on computers, not on phones.
5. Roof tiles, tile ends, ridge tiles, gutters, pipes, chimneys (they used to float), dormers: done.
6. Beams, lanterns (built as geometry after 066, the picture itself is not used), window boxes: done. The flower box and climbing plants still use the old plant sheet, not 072/081/082 anew. In winter roses become ivy and hollyhocks become bushes.
7. `hansa.js`: `real()` builds the same facades from the list `H`. Pictures 074/077 are not used. The x-pattern windows and the ring on the gable are not made. Backs and the sides above lower neighbours are still plain.

## How it works
- `houses.js`, `front.js` and `hansa.js` hand over walls and openings; `Front.finish` calls `Fas.finish`. Shop fronts remove openings through `Fas.clear`.
- 107 cells of 34 m. Flat version made at the start, detailed one when the player comes within about 90 m, one cell at a time. Real openings under 75 m, frames and lanterns under 24 m, shorter when `FINE[0]` is 0.
- Two shared materials (`solid`, `pane`). `breakable(m, name)` is called there, so the shell holes should show.
- An invisible mesh with the old plain walls takes rays, shells and the cheats' roofs (`scene.userData.houses`).
- The random numbers of the old path are used up in the same amounts. `twin.scene.userData.fasad` has counts and build time.

## Numbers (software renderer, busy machine: times are only a rough guide)
Before (1280x720): bugg 293 calls, 401991 triangles | mat 245, 386827 | nara 612, 797379.
After (900x560): bugg 253, 501849 | mat 213, 466978 | hansa gate 573 to 585, about 850000 | nara 585, 886379 (measured before cells were made on demand).
Milliseconds are not comparable, the picture sizes differ. Building at the start took 255 to 383 ms. The other views of the old table are not measured after.

## Checked and not checked
- `huslik.js` old against new: 2244 walls on both sides, 361 moved, at most .19 m (all four corner numbers together); from the code this is the reach to the middle, but that every front stands still was not checked one by one. Shop doors same to about .00001 m, the car park identical. The street things (`props`, 729 each) did not compare equal digit for digit and were not compared with a tolerance; the tool now rounds to cm, run it again.
- Looked at: winter day, winter night, summer day.
- NOT run: err, butik, ran, vagg, tri, boom hit, hall, snabb. Holes from shells, a lost graphics card, the flat-to-real change while moving and a real graphics card are not tried.
- Commit b4c30fb BREAKS PHONES (crash at the start, a mistake in `door` in `front.js`). Use the commit after it.
- The shop windows on the street stay dark at night (`front` in `world.js`, not touched).

## Next
1. Run the tests above (they read jakriborg.html in the root; `git checkout jakriborg.html` before committing). 2. `huslik.js` again. 3. Measure all views at 1280x720 before and after. 4. The dark roof line. 5. What is missing in 6 and 7.

## Commands
    export NODE_PATH=$(npm root -g); mkdir -p ut; bash build.sh src ut/b.html
    node verktyg/husvyer.js ut/b.html ut/d bugg,mat,nara dator 900x560 16.67      # hour 22.6 = night; 'ut/b.html?jul=0' = summer; "@x/y/z/tx/ty/tz" = any camera
    node verktyg/huslik.js old.html new.html
    python3 -I verktyg/dorrar.py <folder with 062 067 069 .bin> src/img
