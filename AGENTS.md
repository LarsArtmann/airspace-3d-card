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
npm run build     # -> dist/airspace-3d-card.js (the shipped artifact, committed)
node test/smoke.mjs  # bundle assertions: version agreement, fix markers, card defined
```

The test suite downloads real terrain tiles (curl to the AWS tile server) on
first run into `test/tiles/` (auto-created). It binds an ephemeral port — no
more fixed 8765 — and takes the browser from `CHROME_PATH` (default
`/usr/bin/google-chrome`). Proven recipe on this NixOS host (2026-12-21):

```
uv venv /tmp/a3d-venv && uv pip install --python /tmp/a3d-venv/bin/python playwright
/tmp/a3d-venv/bin/python -m playwright install chromium --no-shell
CHROME_PATH=/nix/store/swyvvpx6r2hn4vi0g17bry5sjniafbi9-chromium-159.0.8154.107/bin/chromium \
  /tmp/a3d-venv/bin/python test/run.py .
```

(The playwright-downloaded Chromium is a prebuilt binary that needs FHS libs;
the nixpkgs Chromium in the store runs natively. `steam-run` hides host /tmp,
so it cannot see a venv under /tmp.) Full suite: ~1-2 min, four scenarios,
exit 0 = green. `python3 -m http.server 8777 --bind 127.0.0.1` serves
`test/play.html` for manual play.

## CI

`.github/workflows/build.yml` runs `npm ci` + `npm run build` +
`node test/smoke.mjs` on every push/PR. Deliberately NOT a BuildFlow run:
quality gates stay local (buildflow needs the fleet binary); CI only proves
the bundle compiles and its invariants hold. Dependabot updates npm deps and
the workflow's action versions weekly.

## BuildFlow non-fixes (deliberate, re-verify before changing)

- `binary-check` skipped via `.buildflow.yml`: `docs/demo.gif` is the README
  demo animation HACS renders.
- bandit info findings (B404/B603/B607) in `test/run.py`: the harness spawns
  curl for tiles by design, URLs come from the tile route, not user input.
- pytest collects 0 tests: `test/run.py` is a script harness, not a pytest
  tree; the real browser suite is `test/run.py`, the unit smoke is
  `test/smoke.mjs`.
- vulture: unused `a` and `log_message` in the harness — the override exists
  to silence http.server request logging.
- mypy: playwright stub + `H.func` findings need the playwright package
  installed; they clear in the venv recipe above.

## Gotchas

- `dist/` is gitignored by BuildFlow but the file is TRACKED: it is what HACS
  attaches from releases and what Marketplace users execute. Always rebuild
  and commit it when `src/` changes.
- Release flow: bump `package.json` version, `VERSION` in
  `src/airspace-3d-card.js` and the table in `SECURITY.md`, rebuild, commit,
  tag (`git -c tag.gpgsign=false tag vX.Y.Z`, signing config makes plain
  `git tag` open an editor), push to `origin`, then
  `gh release create vX.Y.Z dist/airspace-3d-card.js` — the asset name must
  stay exactly `airspace-3d-card.js` (matches `hacs.json`).
- Remotes (conventional fork layout, 2026-12-21): `origin` =
  `LarsArtmann/airspace-3d-card` (the fork — push here), `upstream` =
  Eastyuk's repo (pull-only). Local `main` IS the fork line (tracks
  `origin/main`); there is no local upstream-mirror branch — the upstream
  tip is the `upstream/main` remote ref
  (`git switch --detach upstream/main` to inspect it).
- Git Town: main branch `main`, dev-remote `origin`, the upstream PR branch
  is typed `contribution` (pull-only, never pushed). `sync-upstream` is
  FALSE on purpose: Git Town v24 hardcodes the upstream sync as a REBASE of
  `main` onto `upstream/main`, which conflicts on every reformatted file
  (proven twice on 2026-12-21; source-verified in v24.0–24.3,
  `sync_perennial_branch.go`). Absorb upstream manually instead:
  `git fetch upstream && git merge upstream/main` — resolve conflicts
  preferring the fork's formatting (`-X ours` when in doubt), then push.
  `sync-perennial-strategy` is `ff-only` so a diverged `main` fails loudly
  instead of silently rewriting pushed SHAs.
- Upstream contribution: branch from `upstream/main`, push to `origin`,
  `gh pr create --repo Eastyuk/airspace-3d-card`. PR #2 (terrain fetch
  timeout + texture disposal) was open as of 2026-12-20.
- BuildFlow: covered via `.buildflow.yml`; `binary-check` is skipped because
  of `docs/demo.gif` (see the rationale there). Quality passes run on
  `main` — which is the fork line.
- BuildFlow writes bookkeeping to `.config/metadata.yaml` — gitignored
  narrowly (not the whole `.config/`), recreated on every run.
- The fork pins `three` at 0.187.0 while upstream pins 0.160.0: 0.187.0 is
  the version the fork line was built and browser-verified against; bumping
  means rerunning the full suite before a release.
- Stale vtsls hints can outlive a fix: the 6133 hint on `src/scene.js:1259`
  kept firing for hours after the unused variable was removed. `lsp_restart`
  before believing a diagnostic.
