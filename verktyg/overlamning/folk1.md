# Handover folk1: the town's people as soft bodies (branch v3-folk1)
Owner of the ENGINE and of the figures 005, 006, 007, 008, 009, 010. Helper folk2 makes 011, 012, 013, 014, 018, 022 with the same tool and waits for it.
Which sheet is which figure, the file names and the .bin layout: verktyg/folk/FOLK_FORMAT.md. The matching to src/figurer.js was done by looking at clothes and colours.

## State: nothing is visible in the game yet
Done and seen to work
- verktyg/folk/folk_vyer.py: cuts a sheet into front, left, back, right in one common measure and finds by itself where the big face sits on the front picture. Run on all six sheets; eyes, mouth and chin line up in the pictures I looked at (left/right outlines agree 92 to 99 %). Prints pictures with rulers: read off the numbers for the settings from those.
Written, NOT proven
- verktyg/folk/folk_form.py: shape + picture + joints + .bin/.webp. Only run once, on rutig. It got to "mc 356654 pieces 4" and then hung for minutes, so no .bin or picture has ever come out. Stopped by me; the cause was not found. Everything after that line (smoothing, thinning, xatlas, painting, weights, light mesh, writing) has never run: expect ordinary bugs too.
- verktyg/folk/folk/rutig.json (009): first guess of the settings, result never seen. The other five have no settings yet.
- src/folkben.js: reads the .bin and turns the old limb matrices into 14 bones. Loads without errors, never run on a figure. Signs of the turns (elbow, fingers, shoulder twist, `down`) must be checked by eye. Not imported by the game.
- verktyg/folk/folk_se.js: studio pictures (all sides, grey, head, walking/running/hands up/aiming). Never run.
Not started: src/folkkropp.js (the drawing), hooks in life.js and kunder.js, all tests, before/after numbers for draw calls and frame time.

## Engine design (decided, not built)
- src/folkkropp.js: per figure two THREE.InstancedMesh with the same points, full index near and light index (about 1500 triangles) far away and on phones. Bones in one float DataTexture, 14 x 3 texels wide, one row per person that is drawn; the vertex shader reads 3 bones per point. Same shader for shadows via customDepthMaterial. Set `defines.TORR = ''` (no snow on people) as figurer.js does. Texture 1024, 512 on phones, loaded with sheet() and flipY = false as in hjalte.js.
- life.js: B (torso, leg, shin, arm, hand, head, shoe) stays as the source of movement, also when lying (`lying`) and with cheat.head (big heads: folkben takes the size from the head matrix). In `cull` pick visible people, fill rows, choose near/light. Pool entries for a figure that has both files must be switched off through `own`; a figure without files keeps the old tubes. Arrays are [right, left] (k = -1, 1).
- kunder.js: same, but its matrices are in the shop's own frame, so the mesh goes in the group G and needs its own rows. Staff are fig 5.
- Police, royals and the frog keep their drawing.
- folkben sets the lower foot on the ground. The old gait lifts both feet by `bob` while walking; for soft bodies multiply bob by `run` in stride/pose, else they float about 3 cm.
- Arms are straight in the old gait; folkben adds the elbow bend. Coats and apron follow torso + both thighs (`hem`, `coat` in the settings).

## Next steps
1. Find the hang in folk_form.py: print after lap, normals, simplify, xatlas. My guesses, untested: xatlas chart options (max_iterations 4, high max_cost), or the 350 000 point smoothing while the machine was overloaded (load about 9 on 4 cores). Try xatlas.parametrize as in figur_form.py and voxel 2.
2. Get rutig right with folk_se.js (face, armpits, crotch, hands), then tell folk2 that the tool is ready.
3. Settings for 005 astrid (hem about y 608, bag as `boxes` + `stiff`, bun as `blobs`), 006 skinn (hair pieces, head line down to y 145), 007 varsel, 008 lila (rucksack and headphones as `boxes`), 010 kassa (apron hem about y 552).
4. folkkropp.js, then life.js and kunder.js, then the tests from the task: err.js, ran.js, hit_gore.js, hit_cops.js bike/gun, folk.js, boom.js kids; draw calls and frame time against the commit before.
Budget per figure: about 7000 triangles, 1024 atlas, .bin + .webp under 230 kB.

## Commands
pip install xatlas fast_simplification scikit-image opencv-python scipy meshoptimizer   (meshoptimizer was not there from the start)
export ARK=<folder with 005.bin ... >/        (the sheets; the default path is the old machine's)
python3 verktyg/folk/folk_vyer.py 009 <out>/009                      -> 009_kropp.png, 009_huvud.png, 009_hfram.png
python3 verktyg/folk/folk_form.py verktyg/folk/folk/rutig.json <work>/rutig [src]     (with src: copies into the game)
SRC=$PWD/src node verktyg/folk/folk_se.js <work>/rutig               -> se*.jpg (needs playwright and src/node_modules)
bash build.sh src ut/ny.html
Also here: verktyg/se.js, se_kor.js (studio for the player) and hj.js (the player in the game).
