# ROADMAP

Raw, long-term ideas for the fork — not yet refined into bounded TODO_LIST rows.

- **play.html watch-list simulation**: drive the Traffic panel (tags, filter,
  watched flights, data blocks) with synthetic traffic so the whole ATC surface
  can be exercised without a Home Assistant instance.
- **Card i18n**: every string is English-only. Any move here starts upstream —
  the fork follows the upstream decision.
- **HACS render verification**: confirm the fork's README (self-hosted images,
  fork install URLs) renders correctly on the HACS side; needs a real HACS
  instance.
- **Upstream re-sync ritual**: after PR #2 merges and upstream ships a release,
  re-sync fork `main` onto upstream and retire fork-only duplicates (SECURITY
  table, timeout, dispose) so the fork shrinks back toward upstream.
- **Scenario share links**: encode camera, area and watch state into the URL so
  a view can be shared from `test/play.html`.
- **Replay mode**: record a hass feed for a minute and replay it deterministically
  for demos and regression checks.
