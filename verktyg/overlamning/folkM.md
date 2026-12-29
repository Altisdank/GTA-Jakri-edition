# Handover: the town people (replaces the status parts of folkA.md, folkB.md and the old folkM.md)
All 12 figures are in the game and have been looked at there: walking, standing, crowd, falling, lying, getting up, fleeing, blinking, night, snow, bridge, platform, shop.

## How it works
- src/folkkropp.js: per figure two instanced meshes (full within 22 m, phones 6.5 m; light beyond and for ALL shadows). Bones of everyone in sight in one float picture, 14 bones x 3 texels + 2. TORR = no snow on people. NAMES = figure number in figurer.js; a figure missing fo_<name>.bin or img/fo_<name>.webp keeps the old drawing. EYES = eye places for blinking (from ex, ey, cx, H in the settings files).
- RELIEF (sky.js reads light and dark in a picture as height) is a formula here: .015 on cloth, a fifth of that on skin, none round the eyes. At .022 all over the faces looked crinkled. hjalte.js (the player) uses .01.
- spots() in folkkropp.js: soft dark under each shoe and the hips, one draw call, within 45 m. The big shadow map has normalBias .12 and loses the last 10 cm, so without this people float.
- src/mark.js: the real ground height (setts 0, slabs .05, pavements .11) in half metre squares, surveyed once from `later` in main.js. life.js (`f.gy`) and the walking player (`lift` in bike.js) use it. Royals keep .06. Shop floor is .02 (kunder.js).
- src/folkben.js: `gait` = standing/walking/running, `bones` = falling/lying from the old limb matrices, `settle`, `rate`.
- verktyg/folk/laga.py <src> [names]: paints over faults in the finished pictures by place on the body. Rebuilding a figure with folk_bild.py wipes that: run laga.py once afterwards, never twice on the same picture. Needs ras.so (see folkA.md).

## Known faults left
- bud: a few ragged points where collar meets vest, a dark hair end on the cheek. lopare: faint purple patch in the headband. skinn: earring printed twice, short ragged neck edge. varsel, dunjacka: ragged collar/scarf edge at the back. lila: glasses stretch from the side. kappa: coat opens a little when running.
- Police, royals and children keep the old bodies.

## Commands
    UT=<picture folder> HIT=1 node verktyg/folk/folk_prov.js $PWD/ut/ny.html <tag>     game: pictures, calls, triangles, ms, ground heights (FEL = fault)
    SRC=$PWD/src node verktyg/folk/folk_se.js <folder> <name>                          studio, see verktyg/folk/LAS.md
