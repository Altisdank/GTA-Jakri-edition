# Handover: folkB (branch v4-folkB). Town figures kofta, dunjacka, lopare, kappa, bud, huva
Replaces folk2.md. WORK IN PROGRESS, stopped early: all six exist and are committed (src/fo_<name>.bin + src/img/fo_<name>.webp), but have only been judged in my own offline pictures.

## Two tools
helper folkA improved the same tool in another direction (verktyg/folk/ on their branch). To avoid a clash mine lives in verktyg/folkB/ with its own folk_form.py, folk_bild.py, uvkarta.py and settings; verktyg/folk/ is untouched here. My settings only work with verktyg/folkB. The .bin layout is the frozen one (FOLK_FORMAT_folk2.md).
Worth borrowing between them: mine has `lik` (colour rules per part), `cuffs` (cuff rows that differ between front and side), `legpaint`, `shoeline`, `donor`, views joined by visibility; theirs has `srow`, `bands`, `wipe`, `cover`, an own path for the face seam and a light mesh that keeps the picture in place.

## State per figure (triangles / light 1500, bin + webp)
All: face front good (one pair of eyes, sharp), armpits and crotch bend cleanly in still poses, no webs between hand and thigh.
- kofta 234 kB: grey shirt smear on the cardigan beside the neck, ragged hair above the ears, small dark notch in the cuff at the back.
- dunjacka 232 kB: patch with a dotted pattern on the shoulder behind the scarf, small red notch in the scarf's left edge, thumb short, ragged scarf edge under the hair.
- lopare 227 kB (7042 triangles before; now about 7000): step in the headband at the temple, blurred hair patch on the crown, a few hair-coloured specks on the shoulder, light patch on the cheek from the side.
- kappa 212 kB: small spike at the back of the trouser hem, ragged/smeared edge between scarf and lapel, slightly too blue scarf edge by the cheek. Coat follows the legs (torso + both thighs).
- bud 229 kB: WORST SPOT = shoulder straps are smeared on top of the shoulders and look torn; vest side under the arm blurred; hair strand on the cheek ends with a straight edge; brown under the visor. The lid of the bag is painted in one plain colour.
- huva 203 kB: greyish cheek between front and side picture, bluish spot at the temple, hood opening is a flat surface, faint ear edge.

## Not tested
- The figures have never been drawn by the engine (folkkropp.js), folkM's studio page or the game. Bone signs, shadow, far mesh in motion, phone size: unknown.
- The light mesh has only been looked at once, on an early kofta.
- Coat with bent legs was seen in walking and sitting poses only before the last changes to weights (hip band moved down 25 px) and hem.
- The scripts were moved here from a work folder at the end; alla.sh with its new paths has not been run.

## Next steps
1. Draw all six with the engine studio (folk_se.js + LAS.md from folkM) and compare with the pictures here.
2. bud's straps: take the strap from front and back only (folkA's rule for shoulders), or paint it as its own part.
3. Cheek seam on lopare and huva (folkA's seam path), headband step (`sidey` in lopare.py), scarf edges on dunjacka and kappa.
4. kappa's hem spike: `hemlip` or a longer LEG part.

## Commands (python: numpy scipy opencv scikit-image pillow fast_simplification xatlas; gcc)
    mkdir -p W/work && cd W/work && python3 -I <repo>/verktyg/folkB/klipp.py <folder with NNN.bin> 011 012 013 014 018 022
    mv 011 kofta; mv 012 dunjacka; mv 013 lopare; mv 014 kappa; mv 018 bud; mv 022 huva
    <repo>/verktyg/folkB/alla.sh W [names]      # about 40 s per figure
Files land in W/out; pictures in W: se_<name>_body/_face/_pose/_grey, zo_<name> (close), or_<name> (source beside mesh, same scale; best for finding faults). Copy W/out into src when good. Never commit W.
