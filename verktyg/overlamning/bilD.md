# bilD: catalogue cars 051-056, 058 and the small fault on 057 (branch v4-bilD)
## Done
- s051, s052, s053, s054, s055, s056, s058: about 6000 triangles, 134-150 kB each together. All seen in the game (`verktyg/bilar_bild.js`), in their own colour and, where the game repaints them, in one other colour.
- s057: dark line at the lower front bumper corner reduced (`copy.side`), made with `bil_form_b.py`; same triangles, same plate position.
- Both tools were tried on 051. `bil_form.py` won: clean lamp and tail corners, where `bil_form_b.py` left a white haze over the headlamps and a torn rear corner. `verktyg/bil_form_d.py` = `bil_form.py` with extras, listed on its first line: `rail` (real tubes), `low`/`lowb`/`highb`/`topb` (which picture wins where), `trimb`, `er`, `even` + `hue` + `keep` (calmer highlights so that repainted cars look right), `grey` + `tint` (glass), `lampk` (rear lamps on the orange car). wipe.side counts for both sides.
- Emblems: hubs plain, grilles of 052, 055 and 058 repainted as a plain dark grille with thin frame and level bars (055 without slash). Plates blank.
## Rebuild
`TOOL=bil_form_d.py verktyg/bilvisare/gor.sh s051 s052` from anywhere; draws ut/v.jpg without a browser (NOBUILD=1 only draws, V=views, OUT=name). `python3 verktyg/bilvisare/ruta.py 51` draws the crops with a ruler to ut/r051.png (ARK=folder with NNN.bin). s057: `python3 verktyg/bil_form_b.py verktyg/fordon/s057.json`. Sheets are read from ../../ark/v3.
## Known faults
- White cars at night (seen on 055 and the older 027; 056 was only seen with its lamps off): a hard-edged bright block round the headlamps. This is the lamp mask in `src/hd.js` (`front`: everything light in a box counts as lamp), not the pictures.
- 054 in another colour: rear lamps get a thin orange edge. `s054: { one: 1 }` in OWN would keep all orange.
- 058: tiny light dot at the rear bumper corner. Ragged highlight borders on dark paint in the offline drawing only, not in the game.
