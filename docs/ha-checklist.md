# Real Home Assistant validation checklist — v0.2.4

Manual steps for the user's Home Assistant instance after installing the
fork release. The automated suite covers the bundle's behavior in a plain
browser; nothing here can be verified without a real HA + Flightradar24 setup.

## Install

1. Settings → **Marketplace** → **Add from link** → paste
   `https://github.com/LarsArtmann/airspace-3d-card` (type: **Dashboard** if
   asked). On older HA: HACS → Custom repositories, same URL.
2. Install, reload the browser, confirm the resource
   `/local/airspace-3d-card.js` was added.

## Verify (10 minutes)

1. Add the card to a dashboard with no config beyond `type:` — home location
   must come from HA automatically.
2. Terrain appears within ~30 s; devtools network shows terrarium tile fetches
   succeed (a 30 s stall now falls back to flat terrain with an error note —
   check that path once by blocking the tile host).
3. Live traffic appears; tap an aircraft → data card opens; Escape closes it
   and closes the Traffic panel (new in v0.2.4).
4. Watch a flight via the Traffic panel; confirm colour, always-on label and
   ticker priority.
5. Switch area wide ↔ near a few times; the map stays interactive after each
   rebuild (texture-disposal leak fix — GPU memory should stay flat in
   devtools memory over ~10 switches).
6. Reload the page: the last area choice persists (localStorage).
7. If you have >400 aircraft in range: status line reads "… aircraft (showing
   400)" (new in v0.2.4).
8. Console: no errors during a 5-minute idle orbit.

## Report back

- Anything broken vs the upstream card → GitHub Security Advisory or issue on
  `Eastyuk/airspace-3d-card` (and tell the fork), per `SECURITY.md`.
