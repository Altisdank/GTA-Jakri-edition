# Handover: cars s027-s033, s037, s038, s039, s041, s042 and `verktyg/bil_form.py` (branch bilB; replaces bil2.md)
## Done
- All twelve rebuilt, each under 150 kB (.bin + .webp), about 6000 triangles, 140 px/m, seen in the game from four sides.
- New in `bil_form.py` (keys are explained at the top of the file):
  - `rail` + `rails`: real roof rails with sloping ends and feet on s028, s029, s030, s032, s037, s038, s039. The painted rails are removed (`rail.under`, `wipe.top`). Do NOT add `rail` in OWN in hd.js for these kinds.
  - `grille`: the front made neutral. All kinds except s029 and s031 (already plain) have one plain dark grille with a thin frame, no maker's shape.
  - `lampT`: headlamps wiped in the top view (they gave a second lamp or a white eyebrow). Not used on s037, s039, s042, where the lamp really goes far up.
  - rear corners: the rear window and spoiler are painted from the back view, the bright outline beside them and the tyres beside the bumper are masked away, rails and aerial are taken out of the strip of roof seen from the front and back (`roofrows`, `brake`).
  - wheel arch points sit exactly on the arch, no white flecks on the edge; tail corner limited so that the tyre stays covered.
  - dark glass is made grey on strongly coloured cars, otherwise it took the new colour in patches when the game paints the car over (s031 white).
## Commands (stand in the repo folder)
- `ARK=<folder with NNN.bin> python3 verktyg/bil_form.py verktyg/fordon/s027.json` (4 s; ARK optional, otherwise the path in the json).
- `V=nf,rc,nb verktyg/bilvisare/gor.sh s027 s028`: builds and draws ut/v.jpg without a browser (needs gcc). Views in rit.py. Views come three in a row.
- `ARK=... python3 verktyg/bilvisare/ruta.py 27`: ut/r027.png, the views with a ruler.
- `verktyg/bilvy` does not work any more (it uses `dress`, gone from hd.js); use bilvisare and bilar_bild.js.
- Do not name anything `q` in new code outside functions: `field` uses the global `q`.
## Known faults
- s039: the spoiler corner is a little ragged; pale streak under the tail lamp. s042: small dark wisps above the tail lamp. s028, s030: small pale spot at the lower corner of the rear window. Aerial left as a flat drawing on the roof.
- hd.js (not the pictures): s037 and s038 in another colour keep orange/red patches round the tail lamps and bumper, because the paint is taken for a red lamp; s039 in another colour tints glass, plates and plastic, because the light blue is close to grey.
- polis.json is not run with this tool; do not rebuild it without looking.
