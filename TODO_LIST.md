# TODO_LIST

Open work from the 2026-12-20 full code review (see
`docs/reviews/2026-12-20_23-59_full-code-review.html`). Items fixed during
that review are not listed here.

| # | Task                                                                                                                                                                                        | Status  |
| - | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- |
| 1 | `test/run.py` hardcodes `/usr/bin/google-chrome` and imports playwright at module top; make the browser path overridable (env var) and fail with a clear message when playwright is missing | pending |
| 2 | Pressing Escape does not close the Traffic panel (`.pop` has `role="dialog"`); wire Escape like the help overlay already does                                                               | pending |
| 3 | The terrain tile cache in IndexedDB grows without eviction across locations and area sizes; add a simple size cap or per-location cleanup                                                   | pending |
| 4 | `frame()` allocates a `THREE.Vector3` plus several array literals per aircraft per frame; pool them to cut GC churn on busy scopes                                                          | pending |
| 5 | Aircraft beyond `MAXA` (400) are silently not drawn while the summary line counts all traffic; surface the cap in the status line                                                           | pending |
| 6 | `UNIT` (mi/km/nm metres-per-unit) is defined twice, in `src/airspace-3d-card.js` and `src/scene.js`; export one shared definition                                                           | pending |
| 7 | `radius_wide_km: "0"` (string) falls back to 40 instead of disabling the area switch, because `+"0"                                                                                         |         |
| 8 | `esbuild` is pinned `^0.24.0`; caret ranges on 0.x majors block minor updates, so bump deliberately when 0.x minor bumps are wanted                                                         | pending |
| 9 | `loadAirports()` refetches airport tiles on every rebuild (area switch, config change); cache tiles per location like the terrain DEM already does                                          | pending |
