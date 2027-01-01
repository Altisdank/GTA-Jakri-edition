# Playing together

The smallest complete version: join the same world, see each other walk, cycle and drive, ride in the same car, leave and come back. Without `?rum=` in the address nothing of this touches the network; the offline file works as before.

- `server/taf-server.js`: the server. Plain Node (20 or later), no packages to install.
- `src/natverk.js`: everything on the client. `G.net` exists in every game, also alone.
- `tva.js`: the test with two pages against the real server.

## Start it on your own computer

```
bash build.sh src ut/jakriborg.html
node server/taf-server.js
```

At most four players in a room. Everybody first meets in the lobby (the game stands still meanwhile); the one who opened the room presses Starta, or the next in line if that player leaves. After that nobody new gets in ("Spelet har redan börjat"): start a new room, or leave all of you for a minute. Whoever loses the line or reloads the page comes back to the same game. A fifth player in the lobby reads "Rummet är fullt".

Pause menu, "Spela tillsammans": open a room (a code of five signs) or join with a code. "Kopiera länk" in the lobby copies an address that joins at once; `&ga=1` in it means join only, so a mistyped code does not open an empty room.

Open `http://127.0.0.1:8787/?rum=jakri&namn=Ett` in one window and the same with `namn=Tva` in another. The name of the room is up to you (letters, digits, `-`, `_`, at most 32); those who write the same name meet.

The file can also be opened from disk, `ut/jakriborg.html?rum=jakri&server=ws://127.0.0.1:8787`, if the server is started with `--origin null`. A browser says `null` for a page from disk, but also for a hidden frame on any web site, so it is off from the start.

| Option | Meaning | Default |
|---|---|---|
| `--port` | port | 8787 |
| `--host` | address to listen on; `0.0.0.0` lets others on the same network in | `127.0.0.1`, this computer only |
| `--file` | the built game to serve at `/` | `ut/jakriborg.html` |
| `--mobil` | the phone build to serve at `/mobil` | `mobil.html` beside the game file |
| `--origin` | extra web addresses, comma between, whose pages may connect. Pages from this computer and from the server's own address written as numbers always may | none |

A phone on the same Wi-Fi: build the phone build too (`bash build.sh src ut/mobil.html mobil`), start with `--host 0.0.0.0`, open `http://<the computer's address>:8787/mobil?rum=jakri` on the phone. The computer and the phone build meet in the same room. Windows asks about the firewall; that is for the owner to answer.

## In the game

Walk up to a car and press the usual button. Nobody at the wheel: you drive. Another player at the wheel: you ride along ("Åk med"). Tanks and the mower have one seat. If two press at once the server gives the seat to the first and the other reads "Platsen är tagen" or can ride along.

## Who owns what

| State | Owner | Notes |
|---|---|---|
| Who sits where | server | the client asks, the server answers |
| Clock (hour of the day) | server | one day in the game is one hour, same for all |
| Shared events | server | see below |
| Last place of every car somebody has touched, and whether it is a tank | server | |
| Player number, name, jacket colour | server | number 0 keeps the original blue |
| Place and movement of a player | that player | sent 15 times a second |
| Place and movement of a car | its driver | messages from anybody else are ignored |
| A pushed or rolling empty car | whoever pushed it | until it lies still |
| Traffic, walkers, weather | the host, one of the players | once a second; the others follow. If the host is silent for 3 s the next one takes over |
| Health, stamina, weapons, wanted level, police, missions, loot, camera, cheats | each player | not sent |

Stable numbers: a car is its index in `life.cars` and a walker its index in `life.folk`. Both are made from the same seed, so they agree in the same build. The server refuses a client whose counts differ from the room's. Players get a random id from the server.

## Leave and come back

- A lost line: the game goes on alone and tries again by itself. The seat is held for 10 seconds.
- Reload: same player, same place, but out of the car. Id and a secret key lie in `sessionStorage`, so two tabs are two players.
- A player who has gone is forgotten after 10 minutes, a game everybody has left after one minute, a lobby at once. Nothing is saved on disk: a restart of the server empties all rooms, and every event that was under way is then told to the game once more with `phase: 0`.
- A player who comes back gets players, cars, seats, clock and events in the first message. Events keep the phase and the start time they have, nothing starts over.

## Shared events, for the night, the giant and whatever comes next

Write it once against `G.net`; alone it is answered on the spot, together by the server.

```js
G.net.listen(e => { /* e = { id, phase, start, out, by, data } : every change, and at once everything that already is */ });
const mine = await G.net.event('natt', 0, 1, { data: { shelter: 2 } });  // from phase 0 to 1; true only for the one who did it
await G.net.event('natt', 1, 2, { out: 'klarad' });
const t = (G.net.now() - G.net.get('natt').start) / 1000;  // seconds into the phase, the same for all
```

- `id`: letters, digits, `-`, `_`, at most 32. `phase`: a whole number 0 to 99, 0 = has not happened. `out`: the outcome, same signs as an id, or null. `data`: anything JSON up to 2000 characters. At most 32 events per room.
- A change gets through only if the phase you name is the present one. So everybody may try, and it happens once.
- Place things from `start`, never from when the message came: a late player then sees the same moment.
- `G.net.hour()` is the shared hour. `G.net.host` is true for one player (and always when alone): let only that one decide random things, and put the result in `data`.
- `event` gives false when somebody else was first, when the line is down and when the server finds the event impossible. So ask again later if it still matters, from the phase `G.net.get(id)` shows.
- Text in `data` comes from another player. Never put it in `innerHTML`.

## Safety

The server checks type, range, size (8 kB) and rate (60 messages a second) of everything and builds its own message from it. It refuses pages from other web sites (also through a frame without an address or a name pointed at this computer), more than 4 players per room, 50 rooms and 100 connections. Names are stripped to letters, digits and `. _ -`, 16 characters, and are only drawn with `fillText` and `textContent`. There is no chat.

A player's own place is trusted, so somebody with a changed client can jump around. That is acceptable among friends, not in an open game.

## What real hosting needs (the owner's decision)

Nothing is hosted and nothing has been signed up for. To play over the internet:

1. A computer that is always on and runs Node. A static host such as GitHub Pages can hold the game file but not the server.
2. `wss://`, that is HTTPS with a certificate: a page on `https` may not talk to `ws://`. Usually a proxy in front (Caddy, nginx) or the host's own.
3. Start with `--origin https://<the page's address>`, and the link `https://<page>/?rum=<hard to guess>&server=wss://<server>`. Whoever has the link gets in; there is no other lock.
4. Traffic: roughly 5 kB/s out from the server per pair of players who see each other, by calculation, not measured.

Price and supplier are not looked up here. A hosting account costs money or needs a sign-up.

## Not shared yet

- People who are knocked down, broken furniture and fences, wrecked cars and blasted walls: each sees their own.
- Police chase each player by themselves; the other does not see the police cars.
- Players cannot hurt each other, and shots and the pistol out of the car window are not seen by the other. Whoever rides along cannot draw a weapon.
- Inside a house or the shop you are seen at the door or at the same coordinates, without the room.
- The player's figure is the ordinary one in another jacket. The picture Ref-11 with the intended figures is not among the files.
