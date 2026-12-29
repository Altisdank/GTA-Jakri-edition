# bil3: catalogue cars 043-058 as 3D bodies (branch v3-bil3)
Task: for each sheet NNN in 043..058 make `src/hd_sNNN.bin`, `src/img/hd_sNNN.webp`, `verktyg/fordon/sNNN.json` with `verktyg/bil_form.py`. File format unchanged. Do NOT edit `src/hd.js`, `src/life.js` or the mapping (another helper). Budget per car: about 6000 triangles, ppm 130-150, .bin + .webp under 150 kB. s057 (player's car, plate EEX 832): up to 300 kB, 12000 triangles, ppm 200. No makes or emblems, blank plates, neutral names.

## Done
- s057: 11552 triangles, 124 + 151 kB. Looks good in the offline renderer. NOT checked in the real game. Grille emblem and slash painted out (`fill.front`).
- Plate areas s057 (car local, metres, centred on x = 0): front 0.536 wide, height 0.43-0.542, at the front end; back 0.564 wide, height 0.789-0.901, at the tail. Front/back picture is stretched by about 1/G at the ends (front_x/back_x), so measure again in the game when placing the text.
- Tool changes in `verktyg/bil_form.py` (bil2 has its own copy, merge by hand):
  - finds itself: rim centre and radius (`wheel_px`), tyre radius `r`, mirror rows in front and back (`mirror_y`, `mirror_b`), roofline without aerials. Printed; settings override. `front_map`, `back_map` and `size` are still by hand, and `roofline` too on cars with rails.
  - `mirror`: [x0,y0,x1,y1(,dx,dy)] in the side crop: the mirror is covered with the picture beside it, in both side pictures; `wipe`, `fill`, `copy` for side also carry over to side2.
  - `rail`: real roof rail tubes with posts inside the mesh, painted from the side picture; `hv` grows to fit.
  - `corner`: [front, back low, back high], default [.42,.3,.12]. The small high value brought the tall rear lamps back.
  - front/back pictures widened by 1/G at the ends so lamps land at the corners; mirrors masked out of front, back and top.
  - `copy`: [dx,dy,polygon] or ["flip",axis,polygon]; `top_map`; hub emblem always painted over; `src` writes straight to src/ and src/img/; `quality`, `sharp`, `crown`, `plate` (prints plate position).
  - the two spare header floats (index 10, 11) now hold mirror z and y. `src/hd.js` ignores them (it uses z .72 and H*.69); suggested: `mz = q[10] || .72, my = q[11] || d.H * .69`, needed most for the vans.

## Not started: 043-056 and 058
Only sizes were thought about, from the type of car (L, W, H to try): 043 4.93x1.85x1.50, 044 4.95x1.93x1.91 van, 045 4.28x1.83x1.82 small van, 046 4.65x1.76x1.45, 047 4.81x1.79x1.52, 048 4.65x1.79x1.48, 049 4.0x1.73x1.47, 050 4.6x1.86x1.69, 051 4.0x1.75x1.50, 052 4.69x1.81x1.49, 053 4.26x1.80x1.46, 054 4.05x1.75x1.45, 055 4.69x1.9x1.66, 056 4.9x1.9x1.98 van, 058 4.76x1.85x1.46. The printed `height scale` should be near .93-1.
Rails: 043, 047, 048, 050, 052, 055, 057, 058. Aerial or fin to wipe in the top view: 045, 046, 048-051, 053-056, 058. Badge to paint out: 055 has the same grille slash as 057; 050 has a dark blank oval in the grille; look at the others zoomed in.

## How to do a car
1. `python3 verktyg/bilvisare/ruta.py 43` draws the front, back, side and top crops at 3x with a ruler in crop pixels (r043.png in the current folder). All settings use these coordinates.
2. Copy s057.json (smaller `tri` and `ppm`); write front_map/back_map as [row in front/back picture, row in side picture] for roof, windscreen top, windscreen base, lamp top, lamp bottom, bumper, body bottom, ground. Set `roofline`, `mirror`, `rail`; in `wipe.top` cover the headlamps (otherwise a second lamp shows as an eyebrow) and the aerial.
3. `V=fl,nf,nl,nr,nb,s verktyg/bilvisare/gor.sh s043` builds and draws v.jpg in seconds without a browser. More views: f, b, bl, t, r, fr, up. `k` = the names after gor.sh, several allowed.
4. Then check in the real game with `verktyg/bilbild.js` through web.sh, with a local uncommitted hd.js change.

## Scratch scripts (verktyg/bilvisare)
They have the old scratchpad path written in: change `S`/`D`/`cd` at the top (rit.py, ruta.py, gor.sh, visa.sh). They expect to lie together in one folder, r.so built with `gcc -O2 -shared -fPIC r.c -o r.so -lm`. `sheet` in the json files is relative to the repo folder where the tool is run. gor.sh rewrites `"../delad` to `"../../delad`. visa.sh (three.js page with the real shader) was never seen to work; the browser queue was full.

## Known faults
- s057: small dark line at the lower front bumper corner; mirrors are dark, not body colour (drawn by hd.js).
- polis.json has not been run with the changed tool; its defaults (corner, front_x, automatic mirror cover) may give another result, so do not rebuild the police car without comparing.
