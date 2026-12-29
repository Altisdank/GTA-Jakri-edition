# Handover: catalogue cars, sheets 027-033, 037-039, 041, 042 (branch v3-bil2)

## Done
- `verktyg/bil_form.py` rewritten; file format unchanged. It now finds by itself: roof line without aerials (closing), roof rows, wheel centres and tyre radius (circle fit), rim edge, mirror rows in the front and back view, height and width in metres from the length `L`. It writes straight to `src/hd_<out>.bin` and `src/img/hd_<out>.webp`.
- New in the tool: (1) one colour per surface point is baked back into all five pictures, so no double lamps where side and front blend; (2) the outer lamp edge in the front/back picture is moved to where the lamp ends on the body in the side picture (`lampF`, `lampB`); (3) tail corners get squarer higher up; (4) wheel arch triangles have their own points, no black spikes over the paint; (5) smoother normals; (6) mirrors painted out in the side views by copying the glass/door behind them; (7) hubs made plain, emblems painted out (`emblem`); (8) the two spare header numbers now hold the mirror position (z, y in metres, 0 = unknown).
- All 12 cars exist: `src/hd_sNNN.bin` + `src/img/hd_sNNN.webp` + `verktyg/fordon/sNNN.json`, about 6000 triangles, 140 px/m, 136 to 164 kB together per car.
- Settings were read by hand from pictures with a ruler; meaning of the keys is at the top of `bil_form.py`. Lamp rows, glass rows and mirror outlines are not found automatically.

## For whoever owns src/hd.js
- Read the mirror position: in `load` take `[L, W, H, hv, zf, zb, r, TW, TH, wh, mz, my] = q`, return them, and in `dress` use `mz = d.mz || .72, my = d.my || d.H * .69`. Without it the mirrors sit too far forward. The preview script patches this in by itself, so its pictures show the car WITH the change.
- `dress` calls `sheet(..., d.TW * 200, d.TH * 200)`: these pictures are 140 px/m, so 200 only wastes memory.
- The rim in `hd.js` is .635 of the tyre; the real ones on the sheets are .67 to .78 (printed as `rim`). A larger rim in `wheel()` needs the same number in the tool (`/.635`).

## Not done, known faults
- Not checked in the real game at all, only in the preview page. 031, 037, 039 were rendered with the last settings but NOT looked at; 042 was looked at before the last change of the tail corners.
- Over 150 kB: 028 (just), 030, 037, 038, 039, 042. Lower `q` (84) or `ppm` (140) in the json.
- 029: dark leftovers of the roof rails at the roof edge and on the tailgate top, jagged D pillar. Wipe the rails in the top view (`wipe.top`, rails at rows 67-81 and 183-197, columns 225-427) and check again.
- 028, 030, 032, 038: roof rails are only painted, smears at the upper rear corner by the spoiler (seen on 030, 033, 038).
- 027: a dark smear at the lower rear side window corner/tail pillar and ragged edge behind the rear wheel arch.
- Lower edge of the sill is a little ragged on several cars. Rear tyres stick out slightly past the rear bumper seen from behind.
- 032 has a hub emblem on the sheet: the tool covers it, look closely in the game. 033: emblems on bonnet, boot and seen from above are painted out in the settings, check. Look for other small marks on front wings and tailgates (028 has a tiny mark on the front wing at side view about x 153, y 92).
- `polis.json` was test-run through the new tool only to see that it finishes; `hd_polis` in the repo is still made by the OLD tool (commit 88f13dd). Do not rebuild it without looking.
- The other half of the cars (branch v3-bil3) has its own copy of `bil_form.py`: choose one when merging, the json keys differ.

## Commands
- Build one car (the sheet path in the json is relative to where you stand; now `../delad/v3/NNN.bin`, so stand beside the worktree): `python3 bil2/verktyg/bil_form.py bil2/verktyg/fordon/s027.json` (4 s). Needs numpy, scipy, opencv, pillow, scikit-image, fast_simplification.
- Preview in four angles, `ut/r_s027.jpg`: `WEB=<web.sh> verktyg/bilvy/run.sh s027,s028` (needs src/node_modules and playwright; 3 s per car).
- Ruler pictures for reading rows and columns: `mkdir -p ut; ARK=<folder with NNN.bin> python3 verktyg/bilvy/rutnat.py 027` gives `ut/v027.png` (front, back, side, top).

## Next steps
1. Look at 031, 037, 039, 042, fix the faults above, bring the six large ones under 150 kB.
2. Check at least three in the game with `verktyg/bilbild.js` (local, uncommitted change in src/hd.js: import the bin, add it to RAW).
