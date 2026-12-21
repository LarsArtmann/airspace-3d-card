## Why

Two robustness gaps from a code review of v0.2.1, at upstream commit `baecd88`:

1. A terrain tile download that stalls (captive portal, laptop sleep) hangs the card forever. `loadTile` fetches with no timeout (`src/terrain.js:39`), `loadDEM` waits on `Promise.all`, and the flat-terrain fallback in `_build` only runs on rejection — the card just sits on "Loading terrain" with no error state.
2. Every rebuild (area switch, config change) leaks three GPU textures. The `dispose()` traversal at `src/scene.js:874` covers geometries and materials, but the three canvas textures `dotTex`, `ringTex` and `haloTex` live on as material maps — three.js does not dispose a material's texture together with the material.

## What changed

- `src/terrain.js`: fetch tiles with `signal: AbortSignal.timeout(30000)`. A timeout rejects like any other tile error and lands in the existing "Terrain download failed ... flat terrain" path.
- `src/scene.js`: `dispose()` also calls `x.material?.map?.dispose?.()` in the same traversal. Double-dispose is a no-op; each texture has exactly one owning material.
- `dist/airspace-3d-card.js` rebuilt from `baecd88` + both changes (esbuild 0.24.2, matching `package.json`'s `^0.24.0`).

## Test plan

- [x] `npm run build` on a clean `baecd88` tree; both fixes verified in the bundle (`AbortSignal.timeout(3e4)`, `map?.dispose`)
- [ ] `node test/run.py` — not run here: the harness needs playwright and a chrome at `/usr/bin/google-chrome`, neither present on this machine

💘 Generated with Crush
