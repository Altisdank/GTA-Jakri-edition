# TAF server

The small server the players of TAF meet on when they play together: rooms, the lobby, who sits where, the shared clock. Plain Node 20, no packages.

The game itself is on the `gh-pages` branch; how playing together works is described in `docs/MULTIPLAYER.md` on the game's branches.

- `render.yaml`: a free web service on Render. It answers on `/` and takes WebSocket connections from the game's own page only (`ORIGIN`).
- On your own computer: `node server/taf-server.js` (this computer only) or `--host 0.0.0.0` (the same network).
