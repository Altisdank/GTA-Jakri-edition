# TAF – Tillgrepp av fortskaffningsmedel

Ett litet öppet 3D-spel i webbläsaren som utspelar sig i Jakriborg i Hjärup, och går att flyga ända till Lomma och Lund. Byggt med three.js på kartdata.

## [Spela här](https://altisdank.com/TAF-Jakri-edition/)

Det går också att ladda ner `jakriborg.html` och öppna den i en webbläsare. Den fungerar utan internet.

## Styrning
Knapparna visas i spelet. E är av och på cykel, bil, hiss och dörrar. På mobil finns knappar på skärmen.

## Pansarvagnen
Den röda Passaten står vid stadsmuren. Hitta nyckeln, som hänger i en hiss, så blir den en pansarvagn.

## Bygga och testa
    bash build.sh src jakriborg.html
    node check.js jakriborg.html chk.png

Testerna kräver Playwright. Mer om koden och vad som är kvar står i `UTVECKLING.md`.

Karta: © OpenStreetMap contributors. Ljud och övriga upphov: [CREDITS.md](CREDITS.md)
