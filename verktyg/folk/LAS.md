# Studio for the town figures (from folkM, the engine helper)
Draws a finished figure with the game's own shader, bones and gait. About 5 s per figure, no game, no build.

    export NODE_PATH=$(npm root -g)
    S=/tmp/claude-0/s/540157013416/scratchpad
    SRC=$S/wt/<your worktree>/src  $S/web.sh timeout 100 node $S/folkdel/folk_se.js <folder> <name> [more names]

`<folder>` holds `fo_<name>.bin` and `img/fo_<name>.webp`: exactly the <src folder> you give to folk_bild.py (a work folder is fine). SRC is only used for three, esbuild, canv.js and rag.js.
Writes into <folder>: se_<name>_sta (all sides, the last two are the light mesh), _huvud (face, last = light mesh), _gang (one walking cycle), _spring (running + walking towards you), _gor (hands up, fleeing, aiming, angry, at the shelf, head turned, dancing), _ligger (fallen).
VY=sta,huvud,gang,gor picks some (gang gives gang+spring, gor gives gor+ligger). GRA=1 = grey clay, shows the shape without the picture.

What the engine wants from a .bin (layout unchanged, FOLK_FORMAT):
- HANDS MUST NOT BE GROWN TOGETHER WITH THE THIGHS, nor the sleeve with the body below the armpit. In the first kofta both are: the skin is pulled out like a curtain as soon as an arm moves (see /tmp/claude-0/s/540157013416/scratchpad/folkM/work/src/se_kofta_gor.jpg). Points of hand/arm and of trunk/leg must be separate surfaces (cut the marching cubes field between the labels, or build the arms as a separate piece below the armpit).
- Every point: arm bones (5,6,7 / 11,12,13) never mixed with thigh bones (2, 8). Shoulder mix torso + upper arm over 6 to 8 cm, elbow and knee over 5 to 7 cm, both sides of the joint.
- Head bone 1 from the neck up; neck a soft mix with 0. Collar mostly 0.
- Joints in the middle of the limb. The foot is planted by its lowest points: soles at y = 0.
- Skin gets soft shading by colour and bone (head, forearm, hand, neck): do not paint shine into it.
