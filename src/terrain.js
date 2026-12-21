const DB = "airspace-3d-card",
  STORE = "dem",
  VER = 1;
export const DEFAULT_TERRAIN_URL =
  "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png";

function idb() {
  return new Promise((res, rej) => {
    const r = indexedDB.open(DB, 1);
    r.onupgradeneeded = () => r.result.createObjectStore(STORE);
    r.onsuccess = () => res(r.result);
    r.onerror = () => rej(r.error);
  });
}
async function cacheGet(key) {
  try {
    const db = await idb();
    return await new Promise((res) => {
      const q = db.transaction(STORE).objectStore(STORE).get(key);
      q.onsuccess = () => res(q.result || null);
      q.onerror = () => res(null);
    });
  } catch {
    return null;
  }
}
async function cachePut(key, val) {
  try {
    const db = await idb();
    await new Promise((res) => {
      const t = db.transaction(STORE, "readwrite");
      t.objectStore(STORE).put(val, key);
      t.oncomplete = t.onerror = () => res();
    });
  } catch {}
}

const TILE = 256;
const lon2px = (lon, z) => ((lon + 180) / 360) * TILE * 2 ** z;
const lat2px = (lat, z) => {
  const s = Math.sin((lat * Math.PI) / 180);
  return (0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI)) * TILE * 2 ** z;
};

function pickZoom(lat0, half, step, maxTiles) {
  const span = (2 * half) / (40075016.686 * Math.cos((lat0 * Math.PI) / 180));
  let best = 4;
  for (let z = 4; z <= 13; z++) {
    const mpp = (40075016.686 * Math.cos((lat0 * Math.PI) / 180)) / (TILE * 2 ** z);
    const n = Math.ceil(span * 2 ** z) + 1;
    if (n * n > maxTiles) break;
    best = z;
    if (mpp <= step * 0.75) break;
  }
  return best;
}

async function loadTile(url) {
  const r = await fetch(url, {
    mode: "cors",
    credentials: "omit",
    signal: AbortSignal.timeout(30000),
  });
  if (!r.ok) throw new Error("tile HTTP " + r.status);
  const bmp = await createImageBitmap(await r.blob());
  const c =
    typeof OffscreenCanvas !== "undefined"
      ? new OffscreenCanvas(bmp.width, bmp.height)
      : Object.assign(document.createElement("canvas"), { width: bmp.width, height: bmp.height });
  const g = c.getContext("2d", { willReadFrequently: true });
  g.drawImage(bmp, 0, 0);
  const d = g.getImageData(0, 0, bmp.width, bmp.height).data;
  const out = new Float32Array(bmp.width * bmp.height);
  for (let k = 0, p = 0; k < out.length; k++, p += 4)
    out[k] = d[p] * 256 + d[p + 1] + d[p + 2] / 256 - 32768;
  return { w: bmp.width, h: bmp.height, e: out };
}

export async function loadDEM({
  lat0,
  lon0,
  half,
  step,
  url = DEFAULT_TERRAIN_URL,
  zoom,
  onProgress,
}) {
  const n = 2 * Math.round(half / step) + 1;
  half = ((n - 1) / 2) * step;
  const key = [VER, lat0.toFixed(4), lon0.toFixed(4), half, step, zoom || "a", url].join("|");
  const hit = await cacheGet(key);
  if (hit && hit.byteLength === n * n * 2)
    return { dem: new Int16Array(hit), n, half, step, cached: true };

  const z = zoom || pickZoom(lat0, half, step, 64);
  const mLat = 111320,
    mLon = 111320 * Math.cos((lat0 * Math.PI) / 180);
  const latN = lat0 + half / mLat,
    latS = lat0 - half / mLat,
    lonW = lon0 - half / mLon,
    lonE = lon0 + half / mLon;
  const tx0 = Math.floor(lon2px(lonW, z) / TILE),
    tx1 = Math.floor(lon2px(lonE, z) / TILE);
  const ty0 = Math.floor(lat2px(latN, z) / TILE),
    ty1 = Math.floor(lat2px(latS, z) / TILE);
  const tiles = new Map(),
    jobs = [];
  let done = 0;
  const total = (tx1 - tx0 + 1) * (ty1 - ty0 + 1);
  for (let ty = ty0; ty <= ty1; ty++)
    for (let tx = tx0; tx <= tx1; tx++) {
      const u = url.replace("{z}", z).replace("{x}", tx).replace("{y}", ty);
      jobs.push(
        loadTile(u).then((t) => {
          tiles.set(tx + "," + ty, t);
          onProgress?.(++done, total);
        }),
      );
    }
  await Promise.all(jobs);

  const sample = (px, py) => {
    const tx = Math.floor(px / TILE),
      ty = Math.floor(py / TILE),
      t = tiles.get(tx + "," + ty);
    if (!t) return 0;
    const fx = ((px - tx * TILE) * t.w) / TILE - 0.5,
      fy = ((py - ty * TILE) * t.h) / TILE - 0.5;
    const x0 = Math.max(0, Math.min(t.w - 1, Math.floor(fx))),
      y0 = Math.max(0, Math.min(t.h - 1, Math.floor(fy)));
    const x1 = Math.min(t.w - 1, x0 + 1),
      y1 = Math.min(t.h - 1, y0 + 1),
      a = Math.max(0, Math.min(1, fx - x0)),
      b = Math.max(0, Math.min(1, fy - y0));
    return (
      t.e[y0 * t.w + x0] * (1 - a) * (1 - b) +
      t.e[y0 * t.w + x1] * a * (1 - b) +
      t.e[y1 * t.w + x0] * (1 - a) * b +
      t.e[y1 * t.w + x1] * a * b
    );
  };
  const dem = new Int16Array(n * n);
  for (let j = 0; j < n; j++) {
    const lat = lat0 - (-half + j * step) / mLat,
      py = lat2px(lat, z);
    for (let i = 0; i < n; i++)
      dem[j * n + i] = Math.round(sample(lon2px(lon0 + (-half + i * step) / mLon, z), py));
  }
  cachePut(key, dem.buffer.slice(0));
  return { dem, n, half, step, cached: false, zoom: z, tiles: total };
}

export function flatDEM(half, step) {
  const n = 2 * Math.round(half / step) + 1;
  return { dem: new Int16Array(n * n).fill(1), n, half: ((n - 1) / 2) * step, step, flat: true };
}
