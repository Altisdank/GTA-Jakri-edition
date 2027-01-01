# Överlämning: bilder till Lund (läs först)

Ägaren skriver svenska och vill ha korta svar med enkla ord. Den här chatten gör BARA bilder till Lund. Spelet byggs i den lokala chatten "TAF: version 4": ändra ingen spelkod.

## Läget nu
Allt under "Ordning" är klart: hela Lund C och de nio butiksbilderna.

## Ordning
1. Lund C klart först: LC2 dörrväggen, LC3 golvet, LC4 taket. Text i `PROMPTER_LUND_C.md`, referenser i `skicka_lund_c/`.
2. Sedan butikerna: nio bilder. Bokhandel, kafé och klädaffär behöver prompt 3, 4 och 5 var ur `PROMPTER.md` (texten mellan citattecknen plus `flat` och `tail`; strunta i resten av koden). Referens: `-a-rum` och `-b-rum` för varje butik.

## Klart, gör inte om
Se `LÄSMIG.md`. LC1 fönsterväggen är `lund-c-c-fonstervagg.png`. `aldre-*` ska inte användas.

## Hur bilderna görs
- Ägaren ville ha ChatGPT, annars Gemini. Det gick via hans Chrome och hans inloggning. En molnchatt når normalt inte dem. Kolla vilka bildverktyg som finns i molnet. Säg rakt ut om bara andra verktyg finns (till exempel Canva) och fråga honom innan något annat än ChatGPT eller Gemini används.
- Saknas verktyg: ge honom en prompt i taget att klistra in själv, med vilka referensbilder som ska med. Han kan skicka bilden i chatten.
- Datorn har 8 GB minne och Chrome frös av ChatGPT. Lägg inget nytt arbete på datorn.
- ChatGPT-chatten "Skapa stationsvägg" har redan referenserna, så LC2-LC4 kan skrivas där utan uppladdning.

## Granska varje bild
Rakt framifrån, inget perspektiv, samma kakel och färger som `lund-c-c-kafefasad.jpeg`. Golv och tak: lägg 2 x 2 och leta skarvar. Spara som `lund-c-c-dorrvagg`, `lund-c-c-golv`, `lund-c-c-tak`, och en rad var i `LÄSMIG.md`.

## Osäkert
- Avgjort: ägaren vill ha kiosken inne i Lund C-hallen. Bara den exakta platsen är gissad.
- `lund-c-b-rum` är nästan en spegelbild av A.
- Avgjort: ägaren tycker att de tre påhittade butikerna är bra.
- Utsidor, gator och perrong har prompter i chatten "TAF: bildprompter". Gör inte dem.

## Regler
- Bara grenen `lund-bilder`. Rör inte main, matoppet eller gh-pages. Ingen pull request.
- Inga människor, riktiga märken, loggor eller registreringsnummer.
- Ägarens namn, mejl, adress och egna foton aldrig i prompter, filer eller commits. Ladda inte upp andras bilder.
- Köp inget, ingen uppgradering, inga betalkrediter utan hans ja.
- Spelets fuskkod aldrig i repot.
