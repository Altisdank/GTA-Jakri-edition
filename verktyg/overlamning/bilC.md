# bilC: catalogue cars 043-050 (branch v4-bilC)
## Done
- s043-s050: `src/hd_sNNN.bin`, `src/img/hd_sNNN.webp`, `verktyg/fordon/sNNN.json`. 5900-6004 triangles, 136-150 kB per car. All eight seen in the game by day, four by night.
- `verktyg/bil_form_c.py` = `bil_form.py` (one baked colour per point) + what these cars needed. Tried against `bil_form_b.py` on s043: b gave a doubled rear window and smeared lamps. `bil_form.py` and `bil_form_b.py` are untouched.
- New keys in version c (also at the top of the file): `lampT` lamp outline in the top view, removed there; up to the top of the lamps the nose is painted by the front view only, so no eyebrow or fading lamp edge. `erase`/`erasex` paint over an area with what lies above and below/beside. `grille` plain grille with bars and a thin frame. `flank` flat colour patches. `rail` {from, to, x, gap, r, rgb, posts} rail tubes that follow the roof of the finished body. `ARK` = folder with the sheets. Aerials leave the front and back outlines by themselves.
- Grilles that gave the make away repainted as plain dark ones: 043, 044, 046, 047, 049, 050 (also in the side and top views on 046, 047, 049). 045 and 048 keep theirs, there is no emblem or special shape. Hubs made plain, badges and marks on wing and tailgate removed, plates blank.
## Rebuild
`ARK=<folder with NNN.bin> python3 verktyg/bil_form_c.py verktyg/fordon/s043.json` (5 s). Build and draw without a browser: `ARK=... T=verktyg/bil_form_c.py V=fl,s,nf,bl,t,nb verktyg/bilvisare/gor.sh s043 s044` gives `ut/v.jpg`. Ruler pictures: `mkdir -p ut; ARK=... UT=ut python3 verktyg/bilvisare/ruta.py 43`.
In the game: `verktyg/bilar_bild.js ut/ny.html ut/a.jpg s043,s044,s045,s046 [night]`. The old scratch paths in `verktyg/bilvisare` are gone except in `visa.sh`, which `bilar_bild.js` replaces.
## Known faults
- s043: the headlamps are dark on the sheet and hardly glow at night (the lamp glow in `hd.js` needs bright pixels).
- 043, 048, 049: a light smear at the upper corner of the rear window by the spoiler, seen from close behind.
- Do not add `rail` in `OWN` in `hd.js` for 043, 047, 048, 050: their rails are already in the body.
- Mirrors are dark on all, drawn by `hd.js` (`cap: 1` there gives them the colour of the paint).
