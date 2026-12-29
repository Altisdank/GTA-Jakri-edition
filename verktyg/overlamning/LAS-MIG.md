# Överlämning, version 3 (snygg datorversion)
Huvudgren `matoppet`. Allt nedan är halvfärdigt och ligger på egna grenar, med en egen lapp per gren i `verktyg/overlamning/<namn>.md`.

| Gren | Läge |
|---|---|
| v3-bil1 | Ny motor för många 3D-bilar i `hd.js`/`life.js`, tabell för alla bilar, 8 bilar i första version. Aldrig sedda i spelet; enda körningen kraschade på ett ogiltigt ljudvärde. Pansarvagn, åkgräsklippare och röd nyckelbil inte påbörjade |
| v3-bil2 | 12 katalogbilar och omskrivet `bil_form.py`. Inte sedda i spelet |
| v3-bil3 | s057 (spelarens kombi) klar i egen visare. 043 till 056 och 058 inte påbörjade. Egen version av `bil_form.py`, måste slås ihop med bil2:s |
| v3-folk1 | Skiss till motor för folket, arkklippare. Formverktyget hängde sig, ingen figur klar |
| v3-folk2 | Inställningar för sex figurer. Ingen figur klar |
| v3-hus | Bara plan, mätvärden och kameraverktyg. Hittat: glipa på cirka 11 cm mellan tak som står rygg mot rygg i `houses.js`, trolig orsak till streckade taklinjer. Inte lagad |
| v3-natur | Se lappen |

Ordning: slå ihop bil1, bil2, bil3 först och titta på dem i spelet, sedan folket, husen och naturen.

Bilderna: 96 ark hämtas igen med `verktyg/ark/hamta.js <delningslänk>` (kör i en egen mapp med `lista.txt` och en tom mapp `v3`). Numren används överallt. 016 används inte (ser ut som ett barn). Arken får inte in i repot.
`verktyg/overlamning/REGLER.md` är uppdragsreglerna till hjälparna, `web.sh` ser till att högst två testwebbläsare körs; sökvägarna i dem pekar på den gamla maskinen och måste bytas.

Senast på `matoppet`: rörelseoskärpan växer mjukt med avståndet (förut en skarp kant på marken fem meter fram), reliefen har ingen gren på avståndet (troligen de svarta strecken 42 m bort, kunde inte återskapas här), gatstenen ligger rakt över gatan på Köpmannagatan och gatorna med samma riktning. Test: `node verktyg/gata.js <html> <bild.png>`.
