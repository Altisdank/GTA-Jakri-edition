# folkA: six town figures

Done: astrid (005), skinn (006), varsel (007), lila (008), rutig (009), kassa (010) as src/fo_<name>.bin + src/img/fo_<name>.webp.
7000 triangles + 1500 light, 1024 picture, 204-237 kB each. Layout as in verktyg/folk1/FOLK_FORMAT.md, unchanged.

## Rebuild (ARK = folder with the sheets NNN.bin, WORK = a folder outside the repo)
    cd WORK; python3 -I REPO/verktyg/folk/klipp.py ARK 005; mv 005 astrid
    cd REPO/verktyg/folk
    python3 folk_form.py astrid.py WORK/astrid; python3 folk_bild.py astrid.py WORK/astrid REPO/src
    gcc -O3 -shared -fPIC -o ras.so ras.c -lm; python3 titta.py REPO/src astrid WORK/astrid     (pictures, no browser)
Settings are one file per figure; rutig.py is the simplest example, astrid.py has the coat and the bag. Optional settings are explained where they are used in folk_form.py and folk_bild.py.

## Known faults
- The edge between neck and collar is ragged close up (skinn, lila, varsel). lila: purple specks beside the headphones.
- skinn: the earring is printed faintly a second time on the cheek side of the ear.
- Seen straight from the side the glasses of astrid and lila are painted on the face, with no arms back to the ear.
- astrid: a faint level line in the coat under the arm; the glove thumbs are short stubs.
- kassa: the shirt ends in a small square corner over the apron band under the arm.
- The light mesh bends zips and straps a little; it is for distance only.
- folk1/folk_form.py hangs, do not use it.
