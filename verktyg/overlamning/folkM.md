# Handover folkM: the engine for the soft town people (replaces the engine part of folk1.md)
WIP: works in the studio, seen in the game once; the task's test scripts have NOT been run.

## How it works
- src/folkkropp.js: per figure two instanced meshes (full, light) with the same points. Bones of everyone in sight in one float picture, one row per person: 14 bones x 3 texels + 2 (breathing and tint; blinking). Near mesh within 22 m, on phones 6.5 m; everything beyond that and ALL shadows use the light mesh (instanceCount is changed in onBeforeShadow/onBeforeRender). Phones use 512 pictures. TORR = no snow on people. Shader: soft warm shadow edge on skin, dull cloth with a faint nap, slight tint per person, threads close by (not phones), eyelids.
- NAMES = figure number in figurer.js. Files fo_<name>.bin + img/fo_<name>.webp are found when the page is built; a figure missing either keeps the old drawing. No figure files are committed on this branch: folkA and folkB own them.
- EYES (in folkkropp.js) = eye places for blinking, from ex, ey, cx, H in the settings files. Update if those change.
- src/folkben.js: `gait` = standing/walking/running (feet planted, legs by two-bone reach, hips as high as the legs let them, arm swing, head turn, breathing, weight shift). `bones` = falling/lying, from the old limb matrices. `rate` = steps per second from speed. `read` corrects impossible hip joints (kappa's hip was at .64 m, lila's .18 m in front).
- life.js (people part) and kunder.js: a person with a figure has `q` (state); the old limbs still move but are only bones. Hooks: crowd() after `fig` is given, cull, stride, lying, people (look at the player). Police, royals and the frog: untouched code path.

## Seen
- Studio, all 12 figures as they were at about 02:00 on 29 Dec: standing, face; walking, running, arms, lying on several of them. Good.
- Game, first run with the OLD broken kofta in all 12 places: walking, close, crowd, big head, dance drew. The knocked-down person was invisible there; cause found (the clock jumped backwards in the test script and blew up the glide between standing and lying) and guarded in folkkropp.js, but the fix has NOT been seen in the game.
- Numbers from that run, desktop 760x460, before -> after: start 316 -> 322 calls, 360k -> 321k triangles; crowd 356 -> 365 calls, 504k -> 488k. People update 1.05 -> .63 ms, cull .13 -> .57 ms. Picture time 780-970 -> 1250-1500 ms in the software renderer on a loaded machine: noisy, MUST be measured again, it may be a real slowdown.

## Not done / not tested
- err.js, ran.js, hit_gore.js, hit_cops.js bike and gun, folk.js, boom.js kids, butik.js, snabb.js "iPhone 13 landscape": none run. Shop people and staff (kunder.js) never seen. A build without any figure files builds but has not been opened.
- Phones: never run. Frame time as above.
- Eyelids: colour was toned down after the last look; check (VY=huvud, fifth head has closed eyes).
- Lying bodies: check that they touch the ground in the game, and getting up.
- Coat of kappa opens a little at the front when running; armpits of the folkB figures tear when arms go up (folkA's newer tool fixes that, see folkdel/verktyg_folkA/ANDRAT.md).

## Next steps
1. Put in the figures from folkA and folkB, build, run folk_prov.js with HIT=1, look at fall, ligg, upp, flykt.
2. Look inside the shop (butik.js pics), then all tests above, then frame time before/after with nothing else running.

## Commands
    export NODE_PATH=$(npm root -g)
    SRC=$PWD/src node verktyg/folk/folk_se.js <folder with fo_*.bin and img/> <name>      studio, 4 s, see verktyg/folk/LAS.md
    bash build.sh src ut/ny.html
    UT=<picture folder> HIT=1 node verktyg/folk/folk_prov.js $PWD/ut/ny.html <tag>         game: pictures + calls, triangles, ms (about 5 min)
Browser runs through web.sh as in REGLER.md.
