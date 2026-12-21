# FEATURES

Honest inventory of the fork's feature state, by status. Last verified
2026-12-21 (full Playwright suite green on v0.2.4, two consecutive runs).

## DONE

- 3D terrain around home: contour lines, wireframe grid and area-switch
  (wide/near) layouts, from open elevation tiles
- Terrain DEM cache in IndexedDB (tiles survive reloads)
- Terrain download timeout (30 s) with the flat-terrain fallback; no more
  infinite "Loading terrain"
- Texture disposal on rebuild — no per-rebuild GPU texture leak
- Live aircraft from the Flightradar24 integration: triangles, heading, data
  blocks, tap-to-select data card
- Ticker of nearest aircraft with distance/direction/altitude/elevation angle
- Watch list (highlight, add/remove from the card, entity-driven), watched
  flights first in the ticker and always labelled
- ATC plan view: ground traffic as dim dots, heading-faded data blocks,
  private strips by short name
- Vertical stretch band that keeps cruise traffic in view at high scales
- Escape closes the help overlay and the Traffic panel (a11y parity)
- Status line surfaces the 400-aircraft draw cap ("showing 400")
- Demo playground `test/play.html` without Home Assistant
- Playwright suite (4 scenarios, 12 check blocks) green in a real browser,
  portable: `CHROME_PATH` browser override, ephemeral server port
- Bundle smoke test + CI build verification on every push
- Releases with the `airspace-3d-card.js` asset HACS installs (v0.2.4)

## PARTIALLY DONE

- Fork README: install URLs point at the fork; the rest of the prose still
  describes the shared card and can trail upstream wording

## PLANNED

See `TODO_LIST.md` for the bounded list (terrain cache eviction, airport tile
caching, per-frame allocation pooling, rings/ticker docs polish) and
`ROADMAP.md` for the raw ideas (watch-list simulation, scenario share links,
replay mode, i18n via upstream).

## WORTH CONSIDERING

- Porting every fork fix upstream so the fork can shrink back toward it
  (PR #2 carries the first two)
- Splitting the monolithic `src/scene.js` (~2,200 lines) into scene/labels/ATC
  modules — upstream-scale refactor, only worth it with upstream buy-in
