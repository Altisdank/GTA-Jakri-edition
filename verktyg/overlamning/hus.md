# Handover: the houses of Jakriborg (branch v3-hus)

## State
No game code has been changed yet. Done: read the code, measured today's version, found the cause of a black dashed line, worked out a design. Committed: two camera tools and this note.

## The black lines
Reproduced (software renderer, 1280x720, x 10 z 1, a = -1, 16:40, sun, winter), with the not-a-number guard in `look.js` already in place, so this line is NOT bad pixels.
- **Roof line from ridge to eave: cause found, seen in close-up, about 95 % sure for that one.** It is a real open gap between two roofs standing back to back. In `build` (`houses.js`) the rows of a deep block get depth `dd - .02 - r() * .25` but keep their centre, so each house may end up to .135 m short of the middle; the roof only reaches `zz = D + .08` past the wall. A gap of up to about .11 m remains. Behind it the neighbour's end wall shows: pale plaster crossed by dark timber beams, hence the dashes.
- Still unproven for the wall corner and the ground lines. Same leftover gap is the first suspect (dark slit down to the ground between the back walls), then the .1 m black pipe box `blk` at `W - .07`, and coplanar walls. I did not see those two lines myself.
- Second possible cause, from reading only: the relief in `sky.js` ends in `normalize(abs(det)*normal-g)`; at an edge-on pixel det and g are 0 and that gives not-a-number, black after antialiasing. Guard it (use the old normal when the length is about 0).
- **Fix to make:** keep the front wall where it is, let only the back wall and the roof reach the middle of the block (extra reach per house = half of the missing depth). Keep the same number of `r()` calls. Not written, not tested.

## Traps found
- The town comes out of one row of random numbers (`r()` in `houses.js`, another in `front.js`). Any new path must use up the same count: painted wall 350, brick `ceil(256/11)*(ceil(w/32)+1)*2`, roof 80. `hansa.js` `win` uses one per window (curtain) plus one for `lit`. Compare house positions before/after.
- `world.js` `hit` finds the shop walls with a ray at y 1.4 against `scene.userData.houses`. If walls get holes, keep a flat invisible copy there, otherwise the shop fronts sink into a window.
- Shop fronts are added after the houses (`Front.clear` then removes what they cover). So cut the holes for windows late, in `Front.finish`.
- `breakable` in `blast.js` REPLACES `material.onBeforeCompile` on every mesh lying directly in the scene with `userData.still`. Put wall shader code in `ShaderLib.standard` behind a `#define` (as `sky.js` does), not in onBeforeCompile. Meshes inside a `THREE.LOD` are not found by it: call `breakable(m)` on their materials yourself.
- The relief from the picture in `sky.js` skips materials with alphaTest (today's windows and doors), and runs only when `FINE[0]` is 1 (computers, quality step 0 to 3).
- Phones: `matchMedia('(pointer:coarse)').matches`. Keep the present code path untouched for them.
- The red windows (sheet column 4, rows 0 and 3) and the green one in row 1 have a round top, the rest a low arch.
- `under` paints rain streaks for every window place, also where no window stands: hard-edged ghost patches on some walls (seen on the east side houses).

## Plan (desktop only)
1. Gap fix and relief guard, look at the bug view again.
2. New file `src/fasad.js`: `houses.js` hands over each wall (ends A and B, normal, height, gable, colour, list of openings from `F_.win`, `F_.door`, `pane`). At finish: wall outline with holes through `ShapeUtils.triangulateShape`, reveals about .11 m deep, dark backing behind each opening (stops sun leaking through), sills, plinth .04 m out broken at doors, cornice at `FL`, door step and frame. Vertex colours, so all plaster walls share one material; pieces of about 48 m so that they can be culled.
3. Windows near (about 55 m, less when `FINE[0]` is 0): real frame ring, sash, middle post and bars; the picture from `fasad` in the recess further away. Swap with `THREE.LOD`. Same random number per window in both, so the same windows are lit (`step(aL,.42)`).
4. Glass shader (define): box room behind the pane, curtains, lamp, advent candle arch in winter (`season()`), stronger sky reflection with a slight tilt per pane, warm light through `wxW.z`.
5. Wall surface: brick normal map made at start in code (75 mm courses, 2.1 m tile, 1024 px, no picture cost), a smooth plaster variant, dirt near the ground and soft decals under sills in place of `under`.
6. Roof: picture 062 made grey (9 by 7 tiles, tint per house) with a normal map from a calculated tile profile; near by scalloped tile ends, ridge tiles, gutters where no neighbour stands (`cover`), round downpipes, verge boards, chimney caps with pots, better dormers.
7. Timber houses: real beams about .03 m out. Wall lantern (066), flower box (072), doors from 067 and 069 in five colours in one small sheet.
8. `hansa.js`: cut the same kind of openings in each facade shape, keep the painted sheet for colour, brick normal map on a second uv.
9. Far houses in `land.js`: not looked at yet.
Snow settles by itself on anything facing up (shader in `sky.js`). Budget 900 kB of pictures, none used.

## Numbers before (software renderer on a busy machine, so times are only a rough guide; 1280x720)
view: draw calls, triangles, ms
bugg 293, 401991, 2368 | start 293, 401195, 1924 | mat 245, 386827, 2312 | pizza 246, 347329, 1909 | cafe 610, 944244, 2024 | nara 612, 797379, 1822 | hansa 625, 850302, 1912 | port 589, 844190, 2180
Counts cover all passes of a picture, shadows included. Phone numbers were not measured. View `hansa` gave a very small picture file and was not looked at; `ost` points straight into a wall. Correct both before relying on them.

## Commands
    export NODE_PATH=$(npm root -g); mkdir -p ut
    bash build.sh src ut/a.html
    node verktyg/husvyer.js ut/a.html ut/a bugg,mat,nara          # pictures + numbers; add: mobil, or dator 1280x720 21.5 sol
    node verktyg/husvyer.js ut/a.html ut/a "@x/y/z/tx/ty/tz"       # any camera
    node verktyg/huszoom.js ut/a.html ut/z "150,80,90"            # close-up of a box (left, top, width) in the bug view; "box::js" runs js first
Run them through the shared browser queue if other helpers work on the same machine. All views take over two minutes.
Tests to run when something is built (none run yet): err.js, butik.js, ran.js, vagg.js, tri.js, boom.js hit, snabb.js "iPhone 13 landscape" (they read jakriborg.html in this folder; do not commit it).
