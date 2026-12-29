# Smooth town figures: file format (owner: folk1). Version 1
Tool: verktyg/folk/ (folk_vyer.py, folk_form.py, folk_se.js, settings in verktyg/folk/folk/<name>.json). STATUS at the bottom.
Files per figure: `src/fo_<name>.bin` + `src/img/fo_<name>.webp` (1024 x 1024). Together under 230 kB, about 7000 triangles + a light index of about 1500.

| fig | name | sheet | who |
|---|---|---|---|
| 0 | rutig | 009 | folk1 |
| 1 | kappa | 014 | folk2 (coat, blue scarf) |
| 2 | astrid | 005 | folk1 |
| 3 | kofta | 011 | folk2 (yellow cardigan, cap) |
| 4 | dunjacka | 012 | folk2 (red jacket) |
| 5 | kassa | 010 | folk1 (shop clerk) |
| 6 | varsel | 007 | folk1 |
| 7 | lila | 008 | folk1 |
| 8 | bud | 018 | folk2 (orange vest, cap) |
| 9 | skinn | 006 | folk1 |
| 10 | huva | 022 | folk2 (blue hoodie, the grown-up one, not 016) |
| 11 | lopare | 013 | folk2 |

fig = number in src/figurer.js. The engine (src/folkkropp.js) picks up a figure when both files are there; the others keep the old drawing.

## .bin, little endian, tightly packed
- Uint32 x 4: n points, k full index count, k2 light index count, 32
- Float32 x 32: the left (+x) joints as x,y,z in metres: hip, knee, ankle, shoulder, elbow, wrist, knuckles, neck (pivot of the head); [24] height, [25] how far out the arms hang (radians), rest 0
- Int16 n*3 position * 16000, Uint16 n*2 uv * 65535 (v from the top), Uint16 k index, Uint16 k2 light index (same points), Int8 n*3 normal * 127, Uint8 n*3 bones, Uint8 n*2 weights of the first two bones * 255 (third = the rest)
- metres, y up, soles at 0, +z is where the face looks, +x is the person's left. Arms stay as in the picture (A-pose).
- bones: 0 torso, 1 head, left: 2 thigh 3 shin 4 foot 5 upper arm 6 forearm 7 fingers, right: 8..13. Coats/skirts: torso + both thighs.

## Tool status
NOT WORKING YET: folk_form.py stops responding after the line "mc ..." (never seen to finish). See verktyg/overlamning/folk1.md.
