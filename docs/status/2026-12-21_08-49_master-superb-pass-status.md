# Session status: airspace-3d-card fork — the "master superb" pass

**2026-12-21 08:49 CET · branch `fork-superb` · pinned commit `b59ea7a`**

Covers the second work block of 2026-12-21 (roughly 03:45–08:49 CET): the
response to "make sure our master is ready and superb". The first block's
state was reported in `docs/status/2026-12-21_03-44_fork-session-status.md`.

**Scope — what this report VERIFIED:** `buildflow --fix` exit 0 on the final
tree; all three docs gates (freshness ×2, annotate) green; the full Playwright
suite exit 0 with 12/12 check blocks, run twice on this machine against the
v0.2.4 bundle; CI's first real run green on GitHub (`gh run list`, run
50740863733, 15 s, on the release push); v0.2.4 release exists with the
`airspace-3d-card.js` asset (HTTP redirect verified); LSP restarted with zero
diagnostics on `src/scene.js` — done twice now; release tree clean at
`b59ea7a`.

**Scope — what this report did NOT verify:** a real Home Assistant install
(manual — `docs/ha-checklist.md` is written for the user); the harness from an
actual fresh clone (the tiles-dir fix was proven by fix-success, TODO 34); the
rendered release-notes markdown (escapes could render wrong, TODO 37);
`test/play.html` in a browser after the v0.2.4 changes (suite covers the card,
not the playground page); upstream PR #2's status beyond it still being open
at last check.

---

## Session narrative

The user asked to make the fork's main line "ready and superb". The pass
closed the remaining review findings, made the test harness portable, ran the
full browser suite for the first time in this card's history (twice, green),
added CI + a bundle smoke test, repaired every false or unverified claim found
in the previous report, harvested the full backlog, and shipped v0.2.4.

## a) FULLY DONE

| Work                                                                                                                                                                                               | Evidence                                                                                                  |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| v0.2.4 released: Escape closes the Traffic panel, "(showing 400)" cap surfacing, `radius_wide_km: "0"` honored, `UNIT` exported once, unused airport elevation binding became a destructuring hole | `5432103`, dist rebuilt, smoke markers verified, asset live                                               |
| First real browser verification in the card's history — suite green twice                                                                                                                          | exit 0, 12/12 blocks (`pop_closed: true` proves the Escape fix in-browser)                                |
| TODO 1: portable harness — `CHROME_PATH`, ephemeral port, tiles dir auto-created                                                                                                                   | `e876060`; the tiles-dir crash was caught by the first suite run and fixed                                |
| CI build verification on every push, first run green                                                                                                                                               | `.github/workflows/build.yml`, run 50740863733 success (15 s); Dependabot picked up the actions ecosystem |
| Bundle smoke test (`test/smoke.mjs`): version agreement across package.json/src/dist + robustness markers                                                                                          | runs locally and in CI                                                                                    |
| SECURITY.md claims made true                                                                                                                                                                       | claims reworded to fork reality; the build-verification claim is backed by a green CI run                 |
| Review report's unverified LSP claim corrected with a dated note; LSP verified clean twice                                                                                                         | `docs/reviews/2026-12-20_23-59_full-code-review.html` annotation; two restarts, zero diagnostics          |
| "Max 6 rings" finding dropped with evidence — no cap exists                                                                                                                                        | `src/airspace-3d-card.js:44` passes all positive radii; ring map draws them all                           |
| Fork README: install URLs point at the fork; ticker row documents the 20 clamp and the ticker+3 watched rule                                                                                       | `README.md` install section, config table                                                                 |
| FEATURES.md, ROADMAP.md, `docs/ha-checklist.md` created                                                                                                                                            | honest inventory, raw ideas, the user's 10-minute HA verify script                                        |
| AGENTS.md: harness recipe (nixpkgs Chromium + uv venv), CI scope, BuildFlow non-fix rationales, three-pin rationale, stale-diagnostic gotcha                                                       | `AGENTS.md`                                                                                               |
| TODO harvest complete: 37 rows, 22 done, 15 pending                                                                                                                                                | TODO_LIST.md; all docs gates FRESH/CLEAN                                                                  |
| `tmp/buildflow-run-main` deleted (superseded by the fork line)                                                                                                                                     | branch gone; TODO 12 done                                                                                 |
| BuildFlow gate exit 0 on the final tree                                                                                                                                                            | session run log                                                                                           |

## b) PARTIALLY DONE

| Work                | Done                                        | Missing                                                                                                                                                                                                                                                                                              |
| ------------------- | ------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TODO_LIST execution | 22 of 37 rows done                          | 15 pending: cache eviction (3), pooling (4), airport tile cache (9), demo.gif weight (20), upstream issues (24, 25), terrain unit tests (28), PR #2 watch (31), esbuild upstream (32), fresh-clone proof (34), CI badge (35), release automation (36), notes render check (37), server decision (16) |
| vtsls trust         | hint verified gone twice after restarts     | the cache resurrects stale output mid-session; every diagnostic read needs a restart first — that is a documented gotcha, not a fix                                                                                                                                                                  |
| Fresh-clone story   | tiles-dir bug found by a real run and fixed | never actually cloned fresh to prove the whole path (TODO 34)                                                                                                                                                                                                                                        |
| README              | install + ticker caps done                  | the rest of the prose is still the upstream-shared card description                                                                                                                                                                                                                                  |
| Release v0.2.4      | asset verified; CI green                    | rendered notes text not re-read (TODO 37)                                                                                                                                                                                                                                                            |

## c) NOT STARTED

| Work                                                                                                | Note                                                              |
| --------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| Watching PR #2 (`gh event listen`) and the upstream re-sync ritual                                  | needs the user's go-ahead; row 31                                 |
| Upstream follow-up issues (MAXA surfacing, Escape a11y)                                             | blocked behind PR #2 merge by design (verify-before-filing gates) |
| HACS-side render verification of the fork README                                                    | needs a real HACS instance                                        |
| Real-HA validation                                                                                  | `docs/ha-checklist.md` written for the user, not executed         |
| demo.gif recompress/LFS, terrain.js unit tests, airport tile cache, DEM eviction, per-frame pooling | backlog rows 3, 4, 9, 20, 28                                      |

## d) TOTALLY FUCKED UP

1. **The stale-hint trap bit me again, hours after I documented it.** I
   verified zero diagnostics once, wrote "DONE" into TODO row 10 and the
   gotcha into AGENTS.md — and then the hint reappeared in tool output for the
   rest of the block while I kept working, without re-checking the final
   state. Only this report's opening `lsp_restart` settled it (clean again).
   The lesson was written down and then half-applied inside the same session:
   end-of-work verification, not mid-work verification.
2. **The CI claim shipped before its first run was checked.** The release went
   out with "automated build verification runs on every push" in SECURITY.md
   while the only evidence was the workflow file existing. The run turned out
   green (checked at this report's start) — lucky-and-late is not a process.
   A claim about a mechanism needs that mechanism's first real result.
3. **Three questions asked, zero answered, and I worked on anyway.** The PR #2
   scope, the branch rename and the server decision all stayed open while I
   proceeded — the right call for reversible work, but the questions then
   vanished instead of being re-asked. They are re-asked in section g.

Minor, caught during writing: TODO row 29 said Dependabot "already covers"
actions — in fact the gate's auto-configure added that entry during the run
(+9 lines); the wording was corrected in the docs commit.

## e) WHAT WE SHOULD IMPROVE

- **Verify mechanisms on their first run, immediately** (CI, hooks, workflows):
  the existence of a file is not the existence of a green check.
- **Re-verify claims at the end of the block, not the middle**: diagnostics,
  CI status and rendered output all go stale while you keep working.
- **Unanswered questions get re-asked** in the next report — a question that
  disappears was never asked.
- **Fresh-clone claims need a fresh clone**; fix-success is strong evidence
  for root cause but weak evidence for the whole path.
- The harness recipe (venv + nixpkgs Chromium) is machine-specific; it lives
  in AGENTS.md, but a `make`-less one-command wrapper would stop the next
  session from re-deriving it.

## f) 35 things we should get done next

Supersedes the prior 40-item list where items landed (all landed ones live in
TODO_LIST rows). Priority: P1 = now, P2 = next session, P3 = backlog.

| #  | Task                                                                                              | P  |
| -- | ------------------------------------------------------------------------------------------------- | -- |
| 1  | Answer the three open questions in section g (they gate rows 16, 31, 32 and the branch layout)    | P1 |
| 2  | Fresh-clone proof of the harness: clone to /tmp, npm ci, full suite (TODO 34)                     | P1 |
| 3  | Re-read rendered v0.2.4 release notes; fix escapes if wrong (TODO 37)                             | P1 |
| 4  | CI badge in README (TODO 35)                                                                      | P1 |
| 5  | Release-automation workflow: attach the dist asset on tag push (TODO 36)                          | P2 |
| 6  | Watch PR #2; poll or `gh event listen` (TODO 31)                                                  | P2 |
| 7  | After PR #2 merges: upstream follow-up issue MAXA surfacing (TODO 24, verify-first)               | P2 |
| 8  | After PR #2 merges: upstream follow-up issue Escape a11y (TODO 25)                                | P2 |
| 9  | Ask Brian about the esbuild 0.25 bump on the PR branch (TODO 32)                                  | P2 |
| 10 | Upstream re-sync ritual after the merge: fork main → upstream, retire duplicates (ROADMAP)        | P2 |
| 11 | DEM cache eviction cap (TODO 3)                                                                   | P2 |
| 12 | Airport tile cache per location (TODO 9)                                                          | P2 |
| 13 | Per-frame Vector3/array pooling (TODO 4)                                                          | P2 |
| 14 | terrain.js unit tests in plain node: Mercator, pickZoom, cache key (TODO 28)                      | P2 |
| 15 | Recompress or LFS demo.gif (TODO 20)                                                              | P3 |
| 16 | Decide the :8777 playground server (TODO 16)                                                      | P2 |
| 17 | play.html: scenic presets / location picker (ROADMAP)                                             | P3 |
| 18 | play.html: watch-list simulation mode (ROADMAP)                                                   | P3 |
| 19 | One-command suite wrapper (`test/run.sh` encoding the venv + chromium recipe)                     | P2 |
| 20 | HACS render verification of the fork README (needs HACS)                                          | P3 |
| 21 | Real-HA checklist execution on the user's instance (docs/ha-checklist.md)                         | P2 |
| 22 | Scenario share links in play.html (ROADMAP)                                                       | P3 |
| 23 | Replay mode: record a hass feed, replay deterministically (ROADMAP)                               | P3 |
| 24 | i18n feasibility note upstream (ROADMAP)                                                          | P3 |
| 25 | Split-brain audit round 2: grep for duplicated constants like UNIT elsewhere                      | P3 |
| 26 | Narrow `.config/` handling further if BuildFlow adds more metadata files (TODO 26 follow-up)      | P3 |
| 27 | FEATURES.md refresh after the next release                                                        | P3 |
| 28 | Smoke-test the smoke test: assert it FAILS on a tampered dist once (mechanism-first-run rule)     | P3 |
| 29 | Tag-protection / branch rules on the fork repo (only main pushes releases)                        | P3 |
| 30 | Consider renovate/dependabot lockfile maintenance mode config                                     | P3 |
| 31 | Card config schema docs: generate the options table from source instead of hand-maintained README | P3 |
| 32 | Audit the remaining hardcoded ports/hosts in docs (8765 references now stale)                     | P3 |
| 33 | try play.html manually after v0.2.4 (suite covers the card, not the playground)                   | P3 |
| 34 | Move `test/tiles/` cache note into README dev section                                             | P3 |
| 35 | After upstream ships a release: retire fork-only commits per the ROADMAP ritual                   | P3 |

## g) Three questions I cannot figure out myself

1. **The playground server** on port 8777 has been running ~5 hours. Keep it
   for your manual testing, or kill it? (Asked before; still open — row 16.)
2. **PR #2 scope**: stay minimal as filed (timeout + dispose only), or push
   the esbuild 0.25 bump and the `_elev` cleanup onto its branch before Brian
   reviews? (Asked before; still open — rows 9/32.)
3. **Branch vocabulary**: rename the fork line to local `main` (upstream's
   line becomes `upstream-main`)? This kills the split brain that made
   BuildFlow run on the wrong line once — but it changes your muscle memory
   and any scripts that assume the current names. (Asked before; still open.)

---

**State pointers:** local branch `fork-superb` = `b59ea7a` (clean) = fork
`main`; local `main` = `baecd88` tracking upstream; upstream PR branch
`fix/tile-timeout-and-texture-dispose` = `ebaa87e`; releases v0.2.2–v0.2.4;
PR #2 open on Eastyuk; CI workflow green; background job 029 still serving
port 8777; venv at `/tmp/a3d-venv`, Chromium from the nix store per the
AGENTS.md recipe. Report left uncommitted for the auto-commit daemon.

> **Update 2026-12-21, later the same day:** the remote and branch layout
> changed after this report was written — `origin` is now the fork,
> `upstream` is Eastyuk, the fork line was renamed to `main`, the local
> upstream-mirror branch was deleted (use the `upstream/main` remote ref),
> and Git Town is configured with `sync-upstream` off (v24 hardcodes the
> upstream sync as a rebase, which breaks the reformatted fork line). The
> branch names and remote names in the pointers above are historical. See
> AGENTS.md for the current layout.

