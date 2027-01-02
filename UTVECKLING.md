# Hur spelet är byggt

    bash build.sh src jakriborg.html      # hämtar three 0.170 och esbuild 0.24 första gången
    node check.js jakriborg.html chk.png

Allt hamnar i en enda HTML-fil som fungerar utan internet.

Webbsidan är grenen `gh-pages`: lägg den byggda `jakriborg.html` där som `index.html` och pusha.

## Filer i `src/`
- `city.json`: kartan (byggnader, gator, mur, järnväg, bro, förskola, butikslägen, torg).
- `houses.js`: husen. `ST` är färgerna i Jakriborg (index 0 = mataffärens hus, 1 = rosa hörnhuset), `EAST` andra sidan järnvägen. Sätter `CITY.corner` = `{w, p, at, dir}` för hörnet vid Hansavägen.
- `world.js`: mark, järnväg, Stationsbron, stadsmur, skyltfönster, skyltar, lyktor, förskola. Returnerar bland annat `spots` och `doors` (`doors.mat` = `{x, z, a}` framför Matöppets dörr, tänkt för rånet).
- `life.js`: folk, bilar, tåg. `create(...)` ger `{folk, cars, hit, bump, bell, update}`. Folk är instansade kroppsdelar (`B.*`), bilar `A.*`. Barnen har `kid: 1`. I dag kliver folk åt sidan för cykeln.
- `bike.js`: cykelfysik, cyklist, ljud. `env = {segs, posts, cars, people, surface, bounds}`.
- `main.js`: styrning, kamera, minikarta, målpil, spelslinga. `window.twin` är testkroken (`sim(sek, tyst, fps)` med flera).

Koordinater: x öster, z söder, y upp, meter. Riktning `a`: framåt = (sin a, cos a), lokal +x = förarens vänster. Fysik i fast 120 Hz.


## Tester
Kräver Playwright och Chromium. Kör högst två eller tre samtidigt, de flesta tar under en minut.
`check.js` (startar, inga fel), `phys.js` (cykel), `ride.js` (cykla genom byn), `traffic.js` (bilar), `gta.js` (gå, slåss, köra), `input.js` (styrning), `hall.js` och `inne.js` (inomhus), `perf.js` (fart).

## Spelets delar
- `src/ice.js`: isprinsessans trick (isfläckar, isskott, hagel, istaggar, infrysning). `src/cops.js`: efterlyst-stjärnor, polisbilar som hittar vägen, poliser till fots, gripen. `src/nav.js`: rutnät för vägval (gående/bil).
- `src/game.js`: ny bilmotor i `drive(c, I)` (växlar, viktförskjutning, däckkurva, sladdhjälp), samma motor driver polisbilarna. Barnen: `on.royal` kastar omkull spelaren, inget biter på dem.
- `src/world.js`: trappor, perronger, höjd via `floorAt`, bänken `bench`, vete och vägskylt vid Hansavägen. `src/life.js`: fyra tåg, trafikslingor runt och in i Jakriborg.
- Rättat: ett platt lock (rälsband i markhöjd) låg över spåren och dolde dem.
- Test: `node new.js [kids kidcar ice cops chase train traf close corner]`.

## Svarta hus och hack (rättat)
- Orsak: ritade bilder låg i grafikminnet och blev tomma när grafiken startade om. Nu skapas alla 2D-canvasar med `willReadFrequently: true`, och texturerna skickas om vid `webglcontextrestored`. `node tri.js` härmar felet (lost.png).
- `life.cull(cam)` kopierar bara synliga personer och bilar till de ritade meshlistorna. Anropa alltid `cull()` i main.js före `renderer.render`, annars visar three förra bildens lista.
- `STEPS` i main.js sänker kvaliteten i sex steg när det går trögt. `node lv.js` mäter varje steg.

## Version 3: fysik, polis, saker som går sönder, blod

- `src/smash.js`: allt som går att köra ner (`props` i `world.js`: vikt, fart som bil/cykel behöver, form). Bakas in i stadens stora modeller; vid träff nollas just den biten, kollisionen tas bort och saken blir en egen tumlande låda. Lagas efter 90 s när spelaren är långt bort. Träd, hus, spårkant, lekplats och barnens bänk är fasta.
- `src/gore.js`: droppar, fläckar, släpspår, pölar, sår och fläckar på bilen. Aldrig på prinsen och prinsessan.
- `src/rag.js`: `hulls` är bilar i rörelse, så att kroppar glider upp på huv och tak.
- Bilen tappar ungefär 1 % fart per person, cykeln ungefär 10 %. Slowmotion är borttagen.
- `src/cops.js`: 1 bil vid 1 till 2 stjärnor, högst 2 vid 3. Skickas efter 8 s, letar där du senast sågs, ger upp efter 8 s utan att se dig.
- Hack: shaders, texturer och modeller laddas så här: det som syns före start, resten en bit i taget medan man spelar (`later` i `main.js`), cykeln glider längs väggar, skuggor stängs av utan att shaders byggs om.
- Placeringen av cykelställ, staket, papperskorgar och kafébord är gissad och bör rättas efter foton.
- Tester: `hit_props.js`, `hit_gore.js`, `hit_cops.js`, `jank.js`, `load.js <fil>`. Kör högst två webbläsare samtidigt.

## Fusk

`src/cheat.js`: listan med fusk. Den öppnas bara med en hemlig kod som inte står i repot; testerna får den i miljövariabeln `KOD`. `top(x, z, max)` ger takhöjden och byggs första gången ett fusk slås på. `air.g` är tyngdkraften för kroppar och lösa saker. Bilar och cykel stannar på marken. Test: `node fusk.js`.

## Fotokartan

`fotokarta/` är en egen sida där bilder läggs på rätt plats. `topview.js` ritar spelet rakt uppifrån till `ovan0-3.jpg`. Platserna sparas i samlingen `spots` med samma koordinater som spelet: x österut, z söderut i meter, `dir` i radianer medurs från norr. Test: `TMP_=<mapp> node fototest.js`.

## Hansavägen och trapphuset (utkast)
Byggt efter foton. Allt ligger i `src/hansa.js`: `H` är listan med husen från öster till väster (bredd, färger, fönster, balkonger, rör), `prepare` flyttar vägen lite och öppnar husets golvyta så att man kan gå in, `inner` är portik, hall, trappa och korridorer med ljuset målat i hörnfärgerna. `room(x, z)` ger golvhöjd och takhöjd inomhus. Husen 1–8 är gjorda efter foton, 9–15 är delvis gissade. Foton, namn, husnummer och bilnummer ska aldrig in i spelet (utom Passatens skylt).
Test: `node hall.js` går hela vägen in, upp och ut igen. `node draft.js ost tre port valv hall trapp korr upp` tar bilder.

## Version 5: hiss, lägenheter, Passaten, kafeterian
- `src/inside.js`: allt som rör sig inomhus. `cell(x, z, y)` ger golv och tak per våning, `step` är kollisionen, `doors` de tio lägenhetsdörrarna, `lift` hissen (E, 2, 3), `HATCH` luckan till taket. Byggs efter att staden bakats ihop, så att dörrar och hiss kan röra sig. Möblerna är påhittade.
- `src/tank.js`: röda Passaten (`HOME` är parkeringen) och pansarvagnen. Nyckeln (`KEY`) hänger i hissen och åker med den. Kanonen fungerar inte vid förskolan och barnen kan aldrig träffas.
- Hjärups Cafeteria i `src/world.js`: skylt, meny och bord. Adressen är Köpmannagatan 12-14, men vilket hus i spelet det är och hur fasaden ser ut är gissat.
- Hissens speglar (`mir` i `src/inside.js`) ritas bara när spelaren är i eller precis utanför hissen, och visar bara det som är nära. Test: `node inne.js spegel`.
- Barnen och pansarvagnen: `G.yikes` i `src/game.js`. De blir förskräckta och åker undan, men blir aldrig träffade. Test: `node boom.js kids`.
- `src/blast.js`: explosioner. Eld och rök ritas i ett svep, hål i husen klipps i shadern (högst 10 samtidigt, äldst försvinner), brända bilar (`c.wreck`) går inte att köra och lagas efter en stund när ingen är nära. Barnen påverkas aldrig. Test: `node boom.js [hit pics touch perf]`.
- Test: `node inne.js [lift doors nyckel tank cars caf pics]`.
- `jank.js` behöver filnamn och tar för lång tid i ett svep: `node jank.js jakriborg.html load car`, sen `bike foot`, `wall bwall`, `cam prog`, `cpu cost`.

## Kvar
Gården med de röda husen, resten av Hansavägen, rån i Matöppet, APK och EXE.

## TAF, version 6
- `src/land.js` och `src/land.bin`: Lomma, Hjärup och Lund från OpenStreetMap, laddas i rutor på 400 m runt spelaren. Filen görs av `karta/packa.py`. Tanken är att bygga vidare på Lund och Nova senare: där finns hus, vägar, träd, domkyrkan och Novas skylt, men inga människor eller bilar.
- `src/torso.js`: Turning Torso vid Malmövägen, helt i kod. Byggs när starten är klar, torget, entrén och stenarna först när man är nära. Längre bort än kameran ritar flyttas tornet närmare och krymps (`tick`), så att det syns från hela kartan. Huset vrider sig, därför har det egna väggar för den som går eller flyger (`wall`, `top`). `TORSO.door` är entrédörren.
- `src/cheat.js` är listan med fusk, `src/fun.js` är de knasiga: flygande bil, raketturbo, jätte, pytteliten, disko, pizzaregn och koregn. Barnen träffas aldrig. `roligt.js` testar dem.
- Startbilden är fasta former i `src/index.html`. Typsnittet (Pricedown) får inte läggas i repot, bara den färdiga loggan.
- Den gamla adressen `/GTA-Jakri-edition/` står på tryckta QR-koder. Den skickas vidare från repot `Altisdank.github.io`. Ta aldrig bort den, och skapa inget nytt repo med det gamla namnet.

## TAF, version 7: vinter
- `src/look.js`: bilden efter ritningen (glöd, rörelseoskärpa, film-toner, speglingar). `STEPS` i `main.js` sänker kvaliteten på svaga enheter.
- `src/sky.js`: himmel, dygn (en timme i verkligheten) och väder, årstid och snö. `src/jul.js`: gran och julbelysning. Granen och snön försvinner efter januari.
- Snö och is gör vägen halare. `node halka.js` mäter.
- `src/car.js`: bilarnas karosser, förare och vyer.
- Mobil: vänster tumme gasar, bromsar och backar. Snabb är av och på och drar ork. Helskärm startas med `pointerup`, eftersom en dragande tumme aldrig ger `click`. Test: `node back.js`, `node snabb.js`.
- Webben: `gh-pages` har `index.html` (alla spelar den) och `test/index.html` (provversion).
- `bash ko.sh ut.txt "err" "gta drive"` kör tester i rad. `hit_cops.js`, `hit_props.js` och `hit_gore.js` startar en webbläsare per del, så ange delar, annars blir datorn överlastad och de ger falska fel.
- Handbroms: `K.Space` eller knappen `#hb` (`K.HB`). Bilen använder `I.hand` i `drive`. Cykeln låser bakhjulet när `I.hard` och styrning hålls: `me.dr` är vinkeln mellan nosen och färdriktningen. Test: `node handbroms.js "Pixel 7 landscape" dator`.
- Snö på bilrutor: `snowOn` i `src/life.js` (`c.sn`, 1 till 0). Blåser av när bilen rullar, kommer bara tillbaka på parkerade bilar när det snöar. Test: `node rutsno.js bil passat`.

## Matöppet invändigt (utkast)
- `src/butik.js` (kassan, gröna rummet, varor, dörren in och ut) och `src/butik_rum.js` (vindfång, entré, svartvita rummet, skyltar, glasdörrar och grindar). Rummen är en slinga och större än huset: inne ritas bara lager 1, staden står still och man kan inte skjuta.
- `shelf` och `fridge` räknas från framkanten, ryggen hamnar bakom. Alla varor och människor är påhittade.
- Test: `node butik.js [fil] [pics] [mobil]` går hela rundan, in och ut.
- Dörren är en kort film i spelet, `src/dorr.js`: två promenader med ett mörkt klipp emellan, alla mått överst i filen. `through` i `butik.js` säger när den börjar, `film` i `game.js` kör den, `G.film` är satt under tiden (då går man inte att skada, gripa eller styra). Bakom glaset ligger ett riktigt vindfång, sett genom ett hål i husväggen (`uDoor` i `blast.js`). Test: `node dorr.js [fil] [mobil] [tall] [night]`.
- Dörren öppnas av sig själv när man går rakt mot den; lyktor (`lamp`) flyttas från dörrar.
- Snö: material med `defines.TORR` får ingen snö (folk, spelaren, krukväxter). `UPP` = växtplan som lyses uppifrån på båda sidor.
- Skuggor: `sun` är skarp nära, `sun2` grov över hela stan; `sky.js` tonar mellan dem så att ingen kant syns.

## Version 2: figurer, fordon och varor efter bilderna
- `src/figurer.js` + `src/img/folk.webp`: tolv figurer. Varje kroppsdel är ett rör vars form och bildutsnitt läses ur en tabell i shadern, så alla tolv delar samma sju meshar och samma rörelser som förut. Poliser, prinsessan och prinsen har kvar sina gamla kroppar. Samma figurer står i Matöppet.
- `src/fordon.js`: åtta bilmodeller (`c.ty` 0–7), två delade material. Polisbilar och Passaten är som förut.
- `src/img/varor.webp`: sexton varor, `WARE`/`STOCK` i `butik.js` styr vad som står var.

- Omgång två: nya texturer och växter (`src/img/`), tågen i `src/tag.js`, ny kombikaross för Passaten och polisbilarna i `src/car.js`, ny pansarvagn i `src/tank.js`. Inga riktiga bilmärken.
- Vägarna utanför stan (även den från Matöppet ut i åkern) är plogade: `wxK` sänks på asfalten i `land.js` och `main.js`. `Land.lines` ritar dem på minikartan.
- Bilkatalogen: `src/bilar.js` ritar 26 civila bilar i ett enda ritanrop. Formen ligger i `src/bilar.bin` (en rad per modell), bilderna i `src/img/bilar.webp` och lackmasken i `src/img/bilmask.webp`. `c.kat` är modellen, `c.pal` lacken. Märken är bortmålade.
- Bara pansarvagnens skott gör hål i väggar och förstör bilar (`src/blast.js`). Ett vrak går inte att ta. Pistolen skadar inte bilar.
- Introt medan spelet laddar: `intro.mp4` (dator) och `intro-mobil.mp4` (mobil) ligger bara på `gh-pages`, bredvid `index.html` och i `test/`. Saknas filen visas titeln som förut. `introSlut()` tar bort filmen när spelet är klart.
- Bildkvalitet: steg 0 i `LV` är bara för datorer (skarpare bild och skuggor), mobiler börjar på steg 1. Går det för långsamt sänks den av sig själv.
- Långsamma fordon: två epor (`c.kat` 26 blå, 27 röd, 30 km/h, back 10) i `bilar.js`, och åkgräsklipparen i `src/klipp.js` (8 km/h, back 3, föraren syns när man kör). `c.max`/`c.back` begränsar farten i `drive`.

- Matöppet: glasdörren öppnas av sig själv och `through` i `butik.js` släpper in och ut utan knapp. Filmen (`dorr.js`) slutar med kameran rakt bakom spelaren och `G.hold` låter den hållna knappen fortsätta leda framåt, annars studsar man i dörren. `shop.lock` spärrar dörren en stund.
- `src/kunder.js`: kunderna kommer in då och då, går rundan `N`, betalar och går ut. De kan knuffas, skjutas och skrämmas. Rånet: `start`, cirka 5,5 sekunder vid kassan, sedan väntar polisen utanför. `warm` i `butik.js` laddar butiken i bakgrunden. Test: `node ran.js`.
- Folk på gatan flyttar sig bara för ringklocka och tuta, i gångtakt. Kommer man sakta stannar de, annars blir de påkörda.
- Väder: knappar i pausmenyn, utan kod (`S.pick` i `sky.js`). Byter på ett par sekunder. Regn tinar snön tills det snöar igen.

## Version 3: snyggare för dator (första delen utlagd, resten i `verktyg/overlamning/LAS-MIG.md`)
- Spelaren är en enda mjuk kropp, `src/hjalte.js` + `src/hjalte.bin` + `src/img/hjalte.webp`. De gamla delarna i `bike.js` är bara skelettet. Utan bilden används den gamla figuren. Mobilen får halva bildstorleken.
- Görs av tre bilder (front.png, side.png, back.png, 1024 x 1536, genomskinlig bakgrund): `verktyg/figur_form.py` räknar fram formen, `verktyg/figur_bild.py` målar den och skriver filerna. Ansiktet går genom punkter som syns i både fram- och sidbilden (`DS`, `ZS`), annars blir det dubbla remmar och ögon.

- Fina bilar: `src/hd.js` ritar dem, `src/hd_<namn>.bin` är formen och `src/img/hd_<namn>.webp` bilden. En bil dyker upp av sig själv när båda filerna finns och namnet står i `KAT` eller `TYP` överst i `hd.js`. Görs med `verktyg/bil_form.py` (varianter `_a` till `_d`, varje bils lapp säger vilken) och `verktyg/fordon/<namn>.json`. Titta: `node verktyg/bilar_bild.js <html> <bild.jpg> s027,s028 [night|brake|far]`.

- Start: torget vid Södra Tvärvägen, med granen till vänster och pizzerian rakt fram (`start` i `main.js`). Cykeln svänger tvärare, vänder på stället när den nästan står still (`pv_` i `bike.js`), och fusket Flygande bil gäller även cykeln (`wing` i `fun.js`). Test: `node cykel.js`.

- Fusken och väderknapparna syns bara efter rätt kod (enheten minns koden tills man trycker Lås fusken). Vädret byts direkt, även i pausen (`settle` i `sky.js`). Flygande bil och cykel: X upp, C ner, mellanslag är alltid handbroms. Test: `KOD=... node fuskkoll.js`.

## Idéer till senare (inte påbörjade)
- Välj karaktär när spelet börjar: hur spelaren ser ut.
- En påhittad klädaffär som man kan gå in i och byta kläder och utseende på sin karaktär.

## Flyga, pilen och första uppdraget (mobilen 2026-12-29)
- Flygfusk: man lyfter bara med Upp (X/mellanslag på dator). I luften styr blicken höjden, `G.pitch` till fots och `G.fp` i bil och på cykel (`X.air` i `fun.js`). Nära marken sjunker man ner, och landad är landad (`F.air`, `X.up`). Upp-knappen syns bara nära mark eller tak (`data-luft`). Test: `node landa.js`.
- "Byt väder" finns bara i pausmenyn, öppet för alla. Fusklistan kräver koden.
- Pilen (`GOALS`) går bara till Jakriborg, torget där spelet börjar.
- Uppdragen: `src/uppdrag.js`. `M.step`: `mot` (mannen på torget, `MAN`), `ran` (råna Matöppet, räknas med `rob.n` i `kunder.js`), `lund` (minst en stjärna tills man är inom `TOWN` meter från Lunds mitt, bil eller tåg spelar ingen roll), `klar`. Gripen eller utslagen: tillbaka till `mot`. Replikerna står i `TALK`, kameran i `film`, pilen i `goal`. Inget sparas mellan besöken. Test: `node uppdrag_prov.js <fil> [mobil]`.
- Mannens fyra jobb, ett i taget (`M.job` 1-4): rånet ovan, EPA:n till nålen i Hjärup (3000), tre pizzor på cykel på tre minuter, klockan startar när någon sätter sig på cykeln (1500), kassan bakom Finn i kryptan (10000). Jobb 2-4 står i `src/jobs.js` med alla mått överst. Misslyckas man pratar man med honom igen. Två spelare delar jobbet genom händelsen `uppdrag`. På natten är han inne och har ingen pil, men en klocka som går fortsätter gå. Test: `node jobb.js <fil> ran epa pizza kassa natt samtal [phone]` och `node jobb2.js <fil>` (två spelare), båda i `TAF-v3/arb`.
- De tre gängen (`src/gang.js`, all text i `src/gangtext.js`): Muren, Klockarna och Hamnrådet hör av sig en i taget med ett meddelande när EPA:n är levererad. Prata med deras kontakt, klara provet, säg ja till märket (halsen och ryggen, ritat i `src/tatuering.js`). Man kan bara vara med i ett gäng, och kan säga nej till alla. Måtten står överst i `gang.js`. Varje spelare har sitt eget gäng: en händelse per plats i rummet, `gang0`-`gang3`, med allt om spelarens gäng. Det man får (`G.perk`): Murens stjärnor faller fortare, Klockarnas pistol har 24 skott, Hamnrådets svarta bilar har ingen ägare som springer efter. Kontakterna har `keep` i `life.js`: de flyr inte, blir aldrig zombies och går in klockan 21 (`natt.js`, `until`: den som spelaren har ett prov hos, eller ska tillbaka till, väntar till midnatt; ingen går mitt i ett samtal). Ett prov man sagt ja till men inte börjat (`step: 'hamta'`) tar inte pilen från skyddsrummen eller från en klocka som går. Murens prov räknar bara tid man spelar, inte pausmenyn, och slutar vid midnatt. Test: `node gang.js <fil> muren|klockarna|hamnradet|nej|natt|samtal|marken|fonster [phone]` och `node gang2.js <fil>` i `TAF-v3/arb`.

## Spåret och förarplatsen (mobilen 2026-12-29)
- Allt kommer ner på spåret: `deep` i `main.js` ger marken i spårdiket (även under bron när man är under -1), `X.under` i `fun.js` använder den. Bil, cykel och pansarvagn har då negativ `fy`; `X.sides` är dikets kanter. Upp går bara med flygfusk eller trapporna till fots. Tåg kör på spelaren även i fordon, men förstör aldrig bilar. Test: `node sparet.js <fil>`.
- Ögonkameran i katalogbilarna: karossen är ett skal som är svart inifrån, så `c.eye` gömmer bilen och `src/forarplats.js` visar bräda, ratt med händer och huv i stället. Gräsklipparen: kameran sitter vid förarens ögon (`mow`) och huvudet göms (`userData.eye`).
- Flyger man till fots med ögonkameran syns armarna (`makeArms` i `forarplats.js`): framåt i fart, sänkta när man svävar.
- Slår man med ögonkameran syns nävarna, varannan hand (`makeArms`, `F.pu`). På dator även krokar och uppercuts (`rich`).
- Insidor från bild på datorn: redan i `matoppet` (även pansarvagnens siktspringa, `makeHatch`). Rattar: bilden görs om med `verktyg/bilratt.py` till `src/img/ratt_<bokstav>.webp`. Bilden (gröna rutor) görs om med `verktyg/bilinsida.py` till `src/img/in_<bokstav>.webp`; `INSIDE` i `forarplats.js` säger vilken bil som får vilken. Saknas bilden visas den enkla. Rattarna har märkena kvar, så vill användaren ha det (`verktyg/marken_dator.patch`). Vill man måla över ett märke: ge `bilratt.py` en ruta.
- Plan, senare: kunna gå in i tågen. Först tågen mot Lund, på Jakriborgssidan av stationen.
- Lapp till datorn: `verktyg/spar_dator.patch` (spåret, tågen och förarplatsen), ovanpå `flyg_pil_dator.patch`: `git apply` i den ordningen.
- Plan, bara datorn: en egen insida per bilsort och en för pansarvagnen, från en bild var (utan ratt, genomskinliga rutor, inga märken). Även polisbil och epa får egna. Ratt och händer finns redan i `forarplats.js`. Mobilen behåller den enkla förarplatsen.

## Önskemål till version 3 (får börja nu, sagt av användaren 2026-12-29; inte byggt, gäller både mobil och dator)
- KLART: tvärstopp kastar av en. Gränserna står i `CRASH` i `src/game.js`: cykel 2,8 m/s (10 km/h) rakt in i något fast, bil 12 m/s (43 km/h) om minst 45 % av farten försvinner i en enda smäll. Sådant som går att köra ner stoppar inte bilen. Inte pansarvagnen eller gräsklipparen. Test: `node krasch.js [fil]`.
- KLART: ägaren till en stulen bil (`src/agare.js`, siffrorna i `OWNER`). Föraren man drog ut, eller ägaren till en parkerad bil, springer efter och slänger ut en om bilen står still eller kryper. Samma figur som bakom rutan (`c.fig` från `forare.js`). En gång per bil. Test: `node agare.js [fil]`.
- Dörren till Matöppet ska se snyggare ut, både när man går in och när man går ut (öppna dörren, kliva igenom). Går det inte att göra snyggt i spelet: en kort filmsekvens. Det som finns i dag: `through` i `src/butik.js`, `pass` i `src/game.js`.
- Dubbelkolla alla bilar, en i taget, och deras backspeglar: man ska kunna se bakåt i dem från förarplatsen. Byggt, se nedan.
- Föraren i bilen (användaren har bett om det mer än en gång, senast 2026-12-29): när föraren har hoppat eller kastats ut ska ingen längre synas inne i bilen. Den som kommer ut ska vara samma person som satt vid ratten: samma ansikte, hår och kläder. Prova i alla bilar, även polisbilen, med kameran både utanför och inne, och när man själv kliver ur igen.
- Folk som cyklar, så att man kan ta deras cykel också (användaren vill vänta med det, 2026-12-29). Bara vuxna, inga fler barn. Ett oprovat utkast mot `src/cyklar.js` ligger i `verktyg/cyklister.patch`.
- Senare, efter cyklarna: mopeder och motorcyklar.
- Multiplayer (önskat 2026-12-29): bjuda in en vän med en länk. Datorn först, mobilen om den orkar. Första steget: se varandra gå, cykla, köra och flyga, med namn ovanför huvudet, och kunna åka i samma bil. Därefter krockar, och uppdrag tillsammans (bygg därför det första uppdraget så att två kan göra det). Bara den som har länken kommer in, ingen chatt. Samma trafik, polis och trasiga väggar hos båda är ett senare, mycket större steg.

## Sno parkerade cyklar (gäller mobil och dator)
- `src/cyklar.js`: cyklarna i ställen (`look` på `props`: färg och korg), omkullvälta cyklar och de man själv har lämnat går att ta. Det finns bara en cykel att köra (`bike.js`), den byter färg och korg; den gamla ritas kvar där den stod (högst åtta). Stället fylls på igen när man är långt borta. Formen delas i `src/cykelform.js`.
- Prov: `node cykelstold.js <fil> <bild.jpg | alla> [tel]`. `alla` tar varje cykel i stan; någon enstaka kan bli "fast" om en person råkar gå i vägen.

## Speglar, folk i bilarna och hela insidan (version 3)
- `src/speglar.js`: en enda liten bild av det som syns bakåt (1024 x 292, telefon 512 x 146), ritad varannan bild (telefon var tredje) och bara från förarplatsen. Mittspegeln är det målade glaset (`MID`), sidospeglarna hängs upp (`hang`), avklippta målade tas bort (`GONE`). En telefon som kraschat två gånger får målat glas. Ny bild i `in_<x>.webp` kräver rader i `MID` och kanske `GONE`. Test: `node speglar.js <fil> <ut> all [right] [phone]`, `GPU=d3d11` framför går mycket fortare på Windows.
- `src/kupe.js`: dörrar, fönster, tak, golv, säten och spelarens ben runt den målade bilden. Färgerna tas ur bildens kanter, så varje sort får sina egna. Test: `node inuti.js <fil> <ut> all [phone|desk]`.
- `src/forare.js`: stans figurer och spelaren fotograferas en gång från sju håll till en liten bild, som bilrutorna i `hd.js` visar. Inga extra ritanrop. `c.fig` är förarens figur (samma nummer som `f.fig`), `c.pas` den som sitter bredvid. `life.spawn(x, z, a, fig)` gör att just den föraren kommer ut. Tom bil visar ingen. Test: `node folkbil.js <fil> <bild.jpg> [phone]`.

## Mobilbygget (samma kod som datorn sedan 2026-12-29)
- `bash build.sh src mobil.html mobil` gör telefonsidan: stora bilder krymps vid bygget (`SMALL` i `build.sh`), 15 MB i stället för 21. Utan `mobil` blir det datorsidan.
- Kraschskydd: `weak` i `src/latt.js`. Dog sidan medan den syntes startar nästa besök enklare (steg 4, sedan 6, och mindre bilder i `canv.js`). Glöms efter två veckor.
- Mät: `node matt.js <absolut fil>` (grafikminne, minne, ritanrop på låtsastelefon).

## Tågen till Lund (version 3)
- `src/resa.js`: tågen (flyttade från `life.js`), banan till Lund, perrongen där och resenären. Lila tåg mot Lund tar passagerare i Jakriborg (spåret `o` 7.5, närmast Jakriborg), lila tåg mot Jakriborg tar passagerare i Lund. Ingen knapp: man går in och ut genom de öppna dörrarna. Tåget väntar vid slutstationen tills man klivit av.
- Fart, broms, väntetid och mått står överst (`RIDE`, `STAND`, `SEATED`). Resan tar ungefär två minuter. Banan byggs av spåren i `land.bin` (`LINES` är vilka bitar som hör ihop). `rise` i `world.js` lyfter spåret ur diket.
- Vagnen är ett rum som rör sig: `cell` och `step` anropas från `inside.js`, `rail` flyttar med spelaren. Ögonkameran används alltid ombord. `lux.still` stänger av rörelseoskärpan och låter snön ligga kvar utanför fönstren. Inga nya bilder till inredningen.
- Dörrarna på utsidan är hål i skuggaren (`dO`, `dZ` i `tag.js`). Tåg stannar bara i Lund när spelaren är inom 900 m.
- Gissat: perrongen i Lund (läge, tak, bänkar, plankövergångarna) och inredningen. Norr om stationen går banan genom ett hus från kartan, där åker bara tomma tåg.
- Test: `node tagresa.js <fil> [phone]` (dit, av, ut på gatan, hem, påkörd). Tappar testwebbläsaren grafiken blir bilderna svarta: det händer även med version 2 i mjukvarurendering.

## Rättat efter spelkritikerna (gäller mobil och dator)
- Speglarna fungerar redan: `mirror` i `forarplats.js` ritar en liten bild bakåt var tredje ruta (320 x 80) till innerspegeln och en sidospegel. `GLAS` = var glaset sitter i varje kupébild, `SIDO` = speglar i bildkanten som skärs bort. Prov: `spegel.js`.
- Regn och snö stannar utanför rutorna (`regnin.js`), kupén tar inte slut åt sidorna, insidan försvinner inte högt uppe.
- Pansarvagnen har sikte (`K.mark` i `tank.js`, prov `tanktest.js`). Affärsdörren släpper in den som går mot den (`dorr.js`). Ett fel i en bildruta stoppar inte spelet. Bred sladd tvärstannar inte bilen. Kamera nära/långt gäller även fordon.

## Kupén runt föraren, gripen och däckad (gäller mobil och dator)

- Kupébilden viks bakåt längs dörrarna. Därefter målas en dörr, en stolpe, en bakdörr med ruta, bakrutan, taket och golvet i bildens egna färger (`door_` i `forarplats.js`). Passagerarsätet är riktigt 3D. Gör inte om detta till en utdragen bildkant.
- Speglarna är på även på svaga telefoner, men ritas mer sällan (`slow`).
- Gripen och utslagen: `body[data-slut]` gör bilden svartvit och visar ordet i `#slut` i `index.html`. Bokstäverna är former tagna ur startloggan, så typsnittsfilen behövs inte. Ä och C är byggda av A och O.
- Kupén ritas sist, efter regnet (1200), på tömt djup och sex gånger större runt ögat (`BIG`). Ändras ordningen regnar det in: kör `regnin.js`. Flygvyn: `flyvy.js`.
- Prov: `runt.js` (titta runt i bilen) och `slut.js` (gripen och däckad).

## Småfel rättade 2026-12-29 (gäller mobil och dator)
- Titta bakåt: i bil vrids huvudet över höger axel inne i kupén (`vt` i `main.js`) innan bakrutan visas. På cykel och gräsklippare glider kameran mellan ögonen och vyn ovanifrån (`bl`, `from`, `seen`), och bara när man verkligen backar.
- Kartan är vit när det ligger snö (`MAP` och `paintMap` i `main.js`).
- Tummen rakt åt sidan på cykel trampar lite, så att man cyklar runt i stället för att snurra på stället. Tangenterna A och D vänder fortfarande på stället.
- Affärsdörren tar emot lite bredare (`through` i `butik.js`), även den som går snett mot karmen.

## Dörrar, säten, golv och tak i bilarna (gäller mobil och dator)
- Tre ark gjorda av användarens bilder med `verktyg/bilkupe.py`: `kupe.webp` (moderna bilar), `kupe_gammal.webp` (äldre bilar) och `kupe_epa.webp` (epan, bara framdel). `own` i `src/forarplats.js` väljer ark, `KUPE` är delarnas platser, `EGEN` de äldres mått och bakdörrens fönster. Saknas arket målas en enkel insida (`gammal`).
- Tidningen på baksätet är borttagen ur `kupe_gammal.webp`. Den ligger bara i 740:n, den röda herrgårdsvagnen (s026): `tidning.webp` (`bilkupe.py <bild> <ut> 740`), ett eget lager på sätet (`tidn` och `TIDN` i `src/forarplats.js`). Epan har inget baksäte. Råbilderna ligger inte i repot.
- Sidospegeln (`ute`) har en fot som går in bakom stolpen vid rutans framkant, annars ser den lös ut. `UT` flyttar den utåt i bilar med tjock stolpe.
- Prov: `node kupe.js <html> <ut> s020,s034` visar insidan runt om.

## Pistolen i förstapersonsvyn (gäller mobil och dator)
- `makeArms` i `src/forarplats.js` håller den med båda händerna (`pist` i `set`): den följer siktet, rekylerar och sänks när man laddar. Svaret är pipans mynning (`G.nos`), därifrån ritas flamma och skottlinje. Bakifrån används figurens egen pistol som förut.
- Prov: `node pist.js <html> <bild.jpg> [tel]`.

## Paus och överlämning 2026-12-29
Användaren vill vänta med mer bygge tills användningsgränsen har återställts. Datorchatten heter nu "TAF - Bygget dator version 3". Baksätet med tidning i s026 är klart. Sidospegeln är fäst. Därefter: läs "Önskemål till version 3" och fråga användaren vem som gör vad. Kvar från kritiken: det första uppdraget och ljusa prickar runt rattens kant (inte utredda). Inte provat på riktig telefon.
- `check.js` kan få tidsgräns på skärmbilden i molnet, även med äldre byggen. Kör det ensamt, eller använd `err.js`.

## Kungabarnen, uppdragsgivaren och munnarna (version 3)
- Prinsen, prinsessan och mannen på torget är egna figurer: `fo_prins`, `fo_prinsessa`, `fo_skum` (`.bin` i `src`, `.webp` i `src/img`, hör alltid ihop två och två). De bakas med `verktyg/folk`. Kronan görs aldrig lättare på håll, då faller den i bitar.
- Mannen på tåget heter `hjarup` (`fo_hjarup`, `who('hjarup')` ger hans nummer). Sitter han på ett säte: `act` 9 i folkben.js och `q.seat` = sätets höjd + .17 m, delat med `h`. Han pratar med `talk()` ur mun.js som alla andra; guldtanden syns när munnen är öppen.
- Munnarna: `src/mun.js`. `talk(f, text)` låter vem som helst med mjuk kropp säga en text, `hush(f)` stänger munnen. Bokstäverna blir form 0 till 4 i `q.mun`. Pratbubblorna (`say` i `main.js`) och uppdragens repliker går redan dit. Ny figur: läs av ögon och mun med `verktyg/folk/ansikten.py` och fyll i `EYES` (`folkkropp.js`) och `MOUTHS` (`mun.js`).
- Barnen kan aldrig skadas. Nya faror ska läggas till i `figurer.js`. Test: `node figurer.js <fil> [phone] [pics]`.

## Natten (version 4)
- `src/natt.js`. Nätterna är lugna tills nunnan i kryptan har sagt sin förbannelse bakom ryggen på någon (`woken.by` i `dom3d.js` -> `N.wake`). Då hoppar klockan till 21.00 för alla, och från den kvällen går zombier varje natt. `N.wake(h)` med en annan timme än 21 används av sängarna i skyddsrummet och av testerna.
- Kl 21.00 ringer klockan (sju slag) och en varning kommer, en gång per kväll. Rutan `#natt` räknar ner till midnatt och sedan till gryningen. Kl 00.00 blir de som är kvar ute zombier, kl 06.00 är allt som vanligt. En timme i spelet är 150 sekunder.
- Ingen person skapas eller tas bort. En zombie är samma person i `life.folk` med `zom` = 1, den som hunnit in har `off` och `hem`. Därför kan ingen komma tillbaka dubbelt.
- **Så återställs de kl 06.00:** `dawn()` tar bort `zom`, sår och fall, och personen går hem till sin vanliga runda från platsen där den stod (`back`). De extra zombierna (`extra`) försvinner och blir lediga igen. De som var inne kommer ut en efter en till ungefär 06.50.
- `f.kept` = blir aldrig zombie: barnen (`royal`) och mannen med uppdraget (`skum`). De går in direkt kl 21 och är inne hela natten. `turn()` vägrar dem även om en annan dator säger något annat. Zombier letar bara efter dem som står i `N.players()`, och bara `me` skadas här.
- **Två städer:** `T` i `natt.js`, en med Jakriborgs rutnät och en med Lunds (`nav.at`), som byggs några rader per bild när nätterna har börjat eller någon är i Lund. Vägen hem går till `homes` i Jakriborg och till `porches` (`land.js`) i Lund. I en stad där ingen spelare är avgör tärningen vilka som hann hem.
- Horderna: tre mötesplatser per stad som byts varje halvtimme i spelet, samma på alla datorer (`dice` räknar ut dem ur kvällens tal), aldrig intill en skyddsrumsdörr. De ser 32 m framåt, hör steg, motorer och skott, och väcker varandra. Tre skott fäller en, en bil välter den men den reser sig (två gånger räcker). Per stad högst 40 på datorn, 32 när man spelar ihop, 26 på mobilen.
- **Skydd** (`N.safe`): skyddsrummen, trapphuset, kyrkan, förskolans område och tåget. Zombier går aldrig in där. Affären och pizzerian är låsta från midnatt (`N.locked`).
- **Skyddsrummen:** `src/skydd.js`. Dörrarna står i `DOORS`. Alla har samma rum, 40 m under dörren man gick in genom (`DEEP`), ritat på kameralager 1. `mood(d)`: `in` före midnatt eller när en kompis redan är inne, `ask` 00-02 (man får prata sig in), `no` efter 02. En dörr i varje stad lyssnar hela natten, en ny varje natt (`kept`). Det egna gängets dörrar öppnar alltid (`mine`, efter `M.gang`). Den trettonde dörren står vid Turning Torso och är Hamnrådets. Bilder på alla dörrar: `arb/dorrar.js`.
- **Två spelare**, utan ändring i servern: `natt` = klockan och kvällens tal, `zombier` = vilka som blev zombier (värden väljer), `zhit0`-`zhit3` = vad varje spelare har skjutit, `finn` = att han är väckt, `nunna` = var hon står (`u`, `v`) och om hon börjar med orden eller med anfallet (`k`). Värden flyttar zombierna och skickar var de är i ett extra `w`-meddelande var 220:e ms (`N.tell`, `N.news`); tredje talet är riktningen + 10 går, + 20 jagar, + 30 ligger. Varje dator avgör själv om de biter den egna spelaren. Finn är en och nunnan är en: de går efter den som är närmast.
- Utseendet: `DEAD` i `folkkropp.js` målar om den vanliga figuren (hud, sår, trasiga kläder, ögon), munnen är den ur mun.js. Gång och armar: `act` 11 (jagar) och 12 (går) i `folkben.js`.
- **Ljud:** `src/ljud.js` spelar inspelade klipp ur `src/ljud/` (30 st, upphov i `CREDITS.md`). De packas upp första gången något behövs. Tills dess, och om webbläsaren inte kan läsa dem, hörs de uträknade ljuden i `game.js` och `natt.js` (`play` svarar då falskt). `play(namn, { x, z, y, v, half, most, gap })`: `half` = avstånd där ljudet är hälften så starkt, `most` = hur många samtidigt. Gatan låter dovt nerifrån skyddsrummet och kryptan. Allt går genom en kompressor. Kråkorna har inga riktiga ljud än. Prov: `node ljud.js <fil>`, som också spelar in vad som hörs i `ut/ljud_*.webm`.
- **Dimma, kråkor och eld:** `SKY.mist` (0-1, sätts av `natt.js`) rullar in på tio sekunder och gömmer hus efter ungefär 100 m; långt bort ritas då inte, så dimman är billigare än klar natt. `src/krakor.js`: flocken över torget och domkyrkans torn, och `G.crows.sweep(f)` som sveper över hela bilden när nunnan har talat till punkt (`f` körs i mörkret). `src/fire.js`: brinnande vrak i ett enda ritanrop, `G.tank.blast.FIRE`. Bilder: `arb/dimma.js`, hela vägen in: `arb/nunna.js`.
- **Bett:** hur många som än står runt spelaren biter de en i taget, högst tre gånger i sekunden (`calm` i `natt.js`). Ett bett tar 7 liv till fots och 5 på cykel (`on.punch` i `game.js`), 3 i en bil som står still.
- **Texten "du är i skydd"** och pilen går efter `hid` i `natt.js`, alltså om man verkligen är inne. `N.safe` är vidare: den gäller också sekunderna efter att man slagits ut. Inne i ett skyddsrum pekar pilen på sängarna.
- **Nunnan** (`her`, `stalk`, `spot`, `shoot` i `dom3d.js`, figuren i `krypta_figur.js`) syns inte när man går ner. Efter 2,2 sekunder i kryptan (`woken.curse` i `main.js`) står hon bakom en, utanför bilden. På dagen säger hon förbannelsen (`CURSE`, tiderna hör till `ljud/nun.mp3`), första gången som en film där spelaren står still (`G.film.nun`). Sedan sveper kråkorna, klockan blir 21, hon skriker och anfaller. Efter mörkrets inbrott talar hon inte, hon anfaller direkt. Hon kommer en gång per besök, slår för 25 liv, håller på i nio sekunder och ger upp när ingen är kvar i kryptan. En halv sekund före varje slag skriker hon och lyfter armarna (`her.wind`): den som hinner ut ur räckhåll blir inte träffad, och hon slår aldrig den som ligger eller just rest sig. Under jakten (`hunting`) står det "Spring! Upp ur kryptan!" och pilen går till trappan (`wayUp`), texten om midnatt kommer efteråt. Munnen följer röstens styrka (`LOUD`, en siffra per tiondels sekund: räkna om den om `nun.mp3` byts). Hon söker en plats bakom en som inte syns i bilden; finns ingen på fem sekunder får hon komma från sidan (`any` i `spot`). Kryptans enda lampa flyttas till hennes ansikte, den får aldrig tas bort eller gömmas. Ansiktena och armarna görs av `verktyg/krypta_figurer.py`. Test: `arb/nunna.js`, två spelare: `arb/dela_nunna.js`.
- **Den som sitter fast** kommer loss av sig själv (`unstick` i `game.js`): tre sekunder åt alla fyra hållen utan att flytta sig, eller två sekunder inne i ett hus utan insida, ger tillbaka en fri plats. Den som kastas i kryptan studsar mot pelarna och stannar på sitt golv. Test: `arb/fastna.js` (kast), `arb/loss.js` (hus, bilar, trappor), `arb/nunna_kom.js` (kommer hon överallt).
- **Finn** sover tills någon petar på honom. Han vrålar och jagar som förut men rör inte klockan. Han kan inte petas på medan nunnan är framme.
- Test: `node natt.js <fil> [phone] kvall`, samma med `natt`, `lund`, `skydd` och `bild`. Två spelare: `arb/dela_natt.js`.
