# Överlämning till "TAF - Bygget" (skriven 2026-12-29)

## Senaste (läs detta först)
- Alla åtta grenarna v4-* är inlagda i `matoppet` och bygget startar. Filen `pagaende.bundle` är borttagen, allt finns i historiken. Rättning och tester pågår, avsnitten nedan om grenarna gäller som lista över fel.
- Det som ligger ute på datorn är commit 0a3ec42, inte senaste `matoppet`.
- `mobil.html` (ute sedan 2026-12-29, gh-pages d38c57a) är bygget av commit 4a46bf6 plus `verktyg/mobil_start.patch` (starten på torget): `git worktree add mob 4a46bf6`, `git apply`, bygg. Mobilen sköts i en egen chatt, "TAF - Bygget mobil", datorn i "TAF - Bygget dator".

- Inlagt i `matoppet`: w5-natur, w5-hus, w5-bil och mobilchattens flyg_pil_dator + spar_dator (test: `node landa.js <html> dator`, `node sparet.js <html> fot,bil`). Kvar: w5-butik, w5-folk, sedan alla tester. Senare idé: första uppdraget, en man i Jakriborg ber om ett rån och pilen leder dit.

## Läget
- Ute på hemsidan (gh-pages): 37 bilmodeller i 3D, nya spelaren, start på torget, fusk och väder bakom koden. Datorer får den nya `index.html`. Mobiler skickas av ett litet skript överst i `index.html` till `mobil.html`, som är den gamla versionen utan ändring (användarens önskan: mobilen ska inte bli tyngre). `test/index.html` är den nya för alla, även mobil. `?ny` på vanliga adressen ger den nya på mobil.
- `matoppet` är samma sak som ligger ute.
- Åtta delar är halvfärdiga eller otestade och ligger INTE i spelet. De finns som grenar i `pagaende.bundle`:
  `git fetch verktyg/overlamning/pagaende.bundle 'refs/heads/*:refs/heads/*'`
  Ta bort filen ur repot när allt är inlagt.

## Grenarna (läs först `verktyg/overlamning/<namn>.md` på grenen)
| Gren | Vad | Kvar |
|---|---|---|
| v4-bilA | Runda backspeglar med glas, kupé bakom rutorna, lyktor med djup, spelarens röda bil i fin kaross | Sista rundan tester. Ska in först |
| v4-tank | Pansarvagn och åkgräsklippare i 3D | Inget test kört. Krockar med bilA i `dress` i `tank.js`, lösning i lappen. Göm röda bilen när `c.tank` |
| v4-natur | Granen, träd, bänkar, räcken, mark, snö | Tester, mobil. Granen har lite för mycket snö |
| v4-hus | Fönster med djup, dörrar, tak, stuprör, Hansavägen | Tester, hål i väggar, tunn mörk linje mellan några tak. Använd inte b4c30fb |
| v4-tag | Tåget klart; varor och ljus i Matöppet | Butiken för tung på mobil, rånet otestat, påsen aldrig sedd |
| v4-folkM | Motorn för mjuka människor | Aldrig körd med riktiga figurer i spelet. Kolla först att folk som faller syns |
| v4-folkA | Figurerna 005 till 010 | Småfel i lappen |
| v4-folkB | Figurerna 011 till 022, eget verktyg i `verktyg/folkB` | Budets axelremmar är värst |

## Ordning
1. bilA, sedan tank. 2. natur. 3. hus. 4. tag. 5. folkM + folkA + folkB. Efter varje steg: bygg, titta på bilder, kör testerna. Mät tiden per bild före och efter allt, datorns bild får inte bli hackig.
6. Mobilen: gör en lättare version, inte bråttom. Till dess ligger `mobil.html` kvar.

## Bygga, testa, lägga ut
- `bash build.sh src ut/ny.html`, kopiera till `jakriborg.html` (testerna läser den, återställ med git checkout). `export NODE_PATH=$(npm root -g)`, fuskkoden i miljövariabeln KOD.
- Högst två testwebbläsare samtidigt: `S=<scratchpad> verktyg/overlamning/web.sh timeout 280 node <test>`.
- Körda och godkända på det som ligger ute: err, ran, boom hit, boom kids, gta drive, inne (lift doors, nyckel tank cars), rutsno bil passat, hit_cops bike och gun, butik, hit_gore, snabb (Pixel 7, iPhone 13), fuskkoll, cykel, roligt bil, handbroms dator.
- Inte prövat: hastigheten på ett riktigt grafikkort, och de svarta strecken som bara användaren sett.
- Utläggning bara efter ett ja: ny `test/index.html`, sedan `index.html` med mobilskriptet överst (kopiera raden från den som ligger ute), rör inte `mobil.html` och filmerna. Prova med `node verktyg/prov_sida.js <mapp>` och jämför sedan med curl.

## Regler
Se `REGLER.md` (fyll i S) och uppdraget i chatten. `bilar_bild.js` visar bilar, `gata.js` gatan, `verktyg/ark/oversikt.py` alla ark i en bild.

- Grafikval i pausmenyn (bara dator): Auto, Hög, Mellan, Låg. `src/latt.js`: `light` = mobil eller Låg, styr modeller och bilder vid start; `STEP` = steg i `LV` i main.js. Test: `node graf.js <html> <ut>`. Låg: ca 1,6 GB mot 2,3 GB på testmaskinen.
- w5-butik, w5-folk, insida_dator.patch inlagda. Tid per bild mäts med vyer.js. Husens `updateMatrixWorld` är tom efter bygget, eftersom de står still.
