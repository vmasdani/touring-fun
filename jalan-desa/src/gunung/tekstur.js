// Smaller pictures for "Ultra ringan" and for phones (knobs `tekstur`, `motor`, `atlas`, `papan` and `langit` of hemat.js): graphics memory. A picture is drawn into a smaller canvas as soon as it has arrived, so the full one never reaches the graphics chip.
// With the knobs at their baseline nothing here does anything. Imported by world.js before the first picture is loaded.
import * as THREE from 'three';
import { H } from './hemat.js';
// the picture with its longest side at most `sisi` pixels (0 = as it is). Halved step by step: one big step would skip pixels and leave the small picture grainy
export function kecil(p, sisi) {
  while (sisi && p && Math.max(p.width, p.height) > sisi) { const k = Math.max(0.5, sisi / Math.max(p.width, p.height)), c = document.createElement('canvas'); c.width = Math.max(1, Math.round(p.width * k)); c.height = Math.max(1, Math.round(p.height * k)); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(p, 0, 0, c.width, c.height); p = c; } return p;
}
// one sheet of many small pictures: its side times k. atlas: plants and mountains, papan: sheets with writing on them
const lembar = (p, k) => (k < 1 ? kecil(p, Math.max(p.width, p.height) * k) : p);
export const atlas = (p) => lembar(p, H.atlas), papan = (p) => lembar(p, H.papan);
// every photograph comes through one of these loaders (TextureLoader uses the first, GLTFLoader the second for pictures inside a model), so no caller has to know
const sisi = (url) => (/veg\.webp$/.test(url) ? 0 : /\/p_\w+\.jpg$/.test(url) ? H.motor : H.tekstur); // plants: veg.js; p_*.jpg: the bikes to ride
if (H.tekstur || H.motor) for (const { prototype: P } of [THREE.ImageLoader, THREE.ImageBitmapLoader]) { const muat = P.load; P.load = function (url, ok, ...r) { return muat.call(this, url, (p) => ok?.(kecil(p, sisi(url))), ...r); }; }
// a sky of half floats at half the side, again and again until it is at most `sisi` wide: the mean of four pixels
export function kecilLangit(t, sisi) {
  const F = THREE.DataUtils.fromHalfFloat, T = THREE.DataUtils.toHalfFloat;
  while (t.image.width > sisi) { const { data: d, width: W, height: h } = t.image, w = W >> 1, n = h >> 1, o = new Uint16Array(w * n * 4); for (let y = 0; y < n; y++) for (let x = 0; x < w; x++) { const a = (y * 2 * W + x * 2) * 4, b = a + W * 4, i = (y * w + x) * 4; for (let k = 0; k < 4; k++) o[i + k] = T((F(d[a + k]) + F(d[a + 4 + k]) + F(d[b + k]) + F(d[b + 4 + k])) / 4); } t.image = { data: o, width: w, height: n }; }
}
