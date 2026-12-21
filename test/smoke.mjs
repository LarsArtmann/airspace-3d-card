// Bundle smoke test: run after `npm run build` (also runs in CI).
// Guards the three invariants a release depends on: the version string is
// consistent across package.json, the source and the bundle; the robustness
// fixes are in the bundle; the bundle is a complete card definition.
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const pkg = JSON.parse(readFileSync(new URL("../package.json", import.meta.url), "utf8"));
const src = readFileSync(new URL("../src/airspace-3d-card.js", import.meta.url), "utf8");
const dist = readFileSync(new URL("../dist/airspace-3d-card.js", import.meta.url), "utf8");

const version = src.match(/const VERSION = "([^"]+)"/)?.[1];
assert.ok(version, "VERSION const missing in src/airspace-3d-card.js");
assert.equal(version, pkg.version, "package.json and src VERSION disagree");
assert.ok(dist.includes(version), `dist does not carry version ${version}`);
for (const marker of ["customElements.define", "AbortSignal.timeout(", "map?.dispose"]) {
  assert.ok(dist.includes(marker), `dist is missing marker: ${marker}`);
}
assert.ok(dist.length > 100000, "dist looks truncated");
console.log(`smoke ok: v${version}, dist ${Math.round(dist.length / 1024)} KiB, markers present`);
