# AGENTS.md — airspace-3d-card (fork)

Personal fork of `Eastyuk/airspace-3d-card`: a Home Assistant Lovelace card
that draws live aircraft (Flightradar24 integration) over 3D vector terrain.

## Layout

- `src/airspace-3d-card.js` — card element: config, lifecycle, hass feed
- `src/scene.js` — everything visual: 3D scene, labels, ATC canvas, help
- `src/terrain.js` — tile download, Mercator sampling, IndexedDB cache
- `test/index.html` + `test/run.py` — Playwright harness over the built bundle
- `test/play.html` — interactive playground without Home Assistant
- `docs/reviews/`, `docs/planning/` — review series artifacts

## Commands

```
npm install
npm run build   # -> dist/airspace-3d-card.js (the shipped artifact, committed)
node test/run.py  # needs playwright + google-chrome at /usr/bin/google-chrome (TODO_LIST 1: make portable)
```

The test suite downloads real terrain tiles (curl to the AWS tile server) on
first run. `python3 -m http.server 8777 --bind 127.0.0.1` serves
`test/play.html` for manual play.

## Gotchas

- `dist/` is gitignored by BuildFlow but the file is TRACKED: it is what HACS
  attaches from releases and what Marketplace users execute. Always rebuild
  and commit it when `src/` changes.
- Release flow: bump `package.json` version, `VERSION` in
  `src/airspace-3d-card.js` and the table in `SECURITY.md`, rebuild, commit,
  tag (`git -c tag.gpgsign=false tag vX.Y.Z`, signing config makes plain
  `git tag` open an editor), push to the `fork` remote, then
  `gh release create vX.Y.Z dist/airspace-3d-card.js` — the asset name must
  stay exactly `airspace-3d-card.js` (matches `hacs.json`).
- Remotes: `origin` = upstream (Eastyuk, no push access), `fork` =
  `LarsArtmann/airspace-3d-card` (push here). Local `main` tracks upstream;
  the fork line is branch `fork-superb` (pushed as fork `main`).
- Upstream contribution: branch from `origin/main`, push to `fork`,
  `gh pr create --repo Eastyuk/airspace-3d-card`. PR #2 (terrain fetch
  timeout + texture disposal) was open as of 2026-12-20.
- BuildFlow: covered via `.buildflow.yml`; `binary-check` is skipped because
  of `docs/demo.gif` (see the rationale there). Run quality passes on the
  fork line, not on `main`.
