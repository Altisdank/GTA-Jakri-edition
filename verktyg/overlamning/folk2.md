# Handover: folk2 (branch v3-folk2)
Task: town people from sheets 011 kofta, 012 dunjacka, 013 lopare, 014 kappa, 018 bud, 022 huva (the grown-up; never 016). Output `src/fo_<name>.bin` + `src/img/fo_<name>.webp`, about 7000 triangles + 1500 light, 1024 picture, both files together under 230 kB. File format: `FOLK_FORMAT_folk2.md` (copy of version 1 from folk1, who owns the engine; check whether a newer one exists).

## Done
- `verktyg/folk/klipp.py`: cuts a sheet into front, left, back, right, face; each body view 1640 px tall, top at y 20. Run on all six; the soft backdrop of 012 goes away with alpha limit 235, and edge colours are taken 2 px in.
- `verktyg/folk/rut.py`: front/left/back side by side with a pixel grid, for reading off numbers.
- `verktyg/folk/folk_form.py`: views + settings -> mesh.npz (shape, uv, part labels) and skin.npz (joints, three bones per point). About 10 s.
- `verktyg/folk/folk_bild.py`: atlas.png, light index, and writes the .bin/.webp. The close-up is found in the front view by template matching.
- Settings for all six: `verktyg/folk/<name>.py`, every number read off the grids. Rows and widths = front view px, depth = left view px (small = forward).

## Half done
- Only kofta has been run through both steps: 4888 points, 7000 triangles, light 1500, close-up match 0.96 at scale 0.66. The result has NOT been looked at, neither shape nor picture. No fo_ files are committed.
- The other five settings files have never been run; expect mistakes in them.

## Known faults
- kofta is 252 kB (139 + 113), over the 230 kB budget: lower `q` (webp quality, default 84), or fewer uv charts (102 now) / fewer triangles to get fewer points.
- The fine fit of the close-up (findTransformECC) failed for kofta, so only the template match (whole-pixel shift, scale in steps of .01) is used. Check eyes, mouth and chin against the front view.
- 10 % of kofta's picture is seen by no view and is coloured from the nearest seen points (smooth, no cloth texture).
- xatlas gave 1278 x 1191 for a 1024 target; it is scaled down, so padding is thinner than 3 px. Look for colour bleeding at seams.
- Skin finding in folk_bild.py is tuned for light skin (`skinr` 95); huva and kappa probably need a lower value. kofta needs `bare=1` for its bare hands (not set yet).
- Hands are mitts with drawn fingers plus a separate thumb.

## Next steps
1. Build a studio page that reads the .bin: standing, turned, face close, and with arms, knees and hips bent (`verktyg/se.js` + `se_kor.js` are the player's old studio and read mesh.json; `verktyg/hj.js` shows the player in the game).
2. Look at kofta, correct, then run the other five one at a time. Look hardest at: visor (kofta, bud), hair/face edge (dunjacka), ponytail (lopare, bud), coat with bent legs (kappa), hood (huva), box rucksack weights and armpits (bud).
3. Keep skin soft and a little light (`sking`, `gam`, `sat`), no doubled eyes: `lim` is how far out from the nose the front picture is used on the face, `soft` the width of the blend.
4. Write files into src, test with folk1's engine (`src/folkkropp.js`), commit.

## Commands
Python: numpy scipy opencv-python-headless scikit-image pillow fast_simplification xatlas.
```
mkdir work && cd work
python3 ../verktyg/folk/klipp.py <folder with NNN.bin sheets> 011 012 013 014 018 022
cp -r 011 kofta; cp -r 012 dunjacka; cp -r 013 lopare; cp -r 014 kappa; cp -r 018 bud; cp -r 022 huva
python3 ../verktyg/folk/rut.py 011 0 420 2 front,left      # writes rut.png: sheet, first row, last row, zoom, views
cd ../verktyg/folk
python3 folk_form.py kofta.py ../../work/kofta && python3 folk_bild.py kofta.py ../../work/kofta ../../src
```
Do not commit the work folder. The changed path argument in klipp.py is untested (it had a fixed path when it was run).
