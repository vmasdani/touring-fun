// Soft luggage for the seat behind the rider: a sport tail bag, a dry bag roll and a touring seat bag. Built in code, no loaded models.
// +z is forward. A bag stands on y = 0 with its middle at z = 0; `len` is its length, used to find its place on the seat.
import * as THREE from 'three';
import { grain } from './boks.js';
import { mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
export const BAGS = { ekor: { len: 0.36, half: 0.1 }, dry: { len: 0.27, half: 0.1 }, tur: { len: 0.4, half: 0.12 } };
let weave = null;
function cloth(color, rough = 0.85, bump = 1.2) { // woven fabric
  if (!weave) { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'); for (let y = 0; y < 32; y++) for (let x = 0; x < 32; x++) { const v = ((x + y) % 2 ? 150 : 95) + Math.random() * 25; g.fillStyle = `rgb(${v},${v},${v})`; g.fillRect(x * 4, y * 4, 4, 4); if (x % 16 === 0 || y % 16 === 0) { g.fillStyle = 'rgba(235,235,235,.55)'; g.fillRect(x * 4, y * 4, 4, 4); } } /* thicker threads, as in ripstop */ weave = new THREE.CanvasTexture(c); weave.wrapS = weave.wrapT = THREE.RepeatWrapping; weave.anisotropy = 4; }
  return new THREE.MeshStandardMaterial({ color, roughness: rough, bumpMap: weave, bumpScale: bump });
}
export const fabric = cloth(0x1b1d20), panel = cloth(0x33373b), strap = cloth(0x0c0d0e, 0.7), cover = cloth(0xe8590c, 0.55, 0.4), tarp = cloth(0xe2570d, 0.42, 0.35);
// colours of the cloth: [bag, pockets]. A colour is set on the material when the bag is put on: no picture, shape or draw call of its own. Straps, zips and buckles stay dark
export const KAIN = { hitam: [0x1b1d20, 0x33373b], abu: [0x565a5d, 0x46494c], army: [0x4a5231, 0x3a4127], cokelat: [0x67472c, 0x503621], biru: [0x2b3d56, 0x223044], merah: [0x6a2623, 0x541e1c] }, TERPAL = { oranye: 0xe2570d, hitam: 0x1c1f23, kuning: 0xe9b200, merah: 0xb91812, biru: 0x1552a6, hijau: 0x1f7d38 };
export function warnaKain(tone, bag = fabric, pocket = panel) { const [a, b] = KAIN[tone] || KAIN.hitam; bag.color.set(a); pocket.color.set(b); }
export function warnaTas(kind, tone) { if (kind === 'dry') tarp.color.set(TERPAL[tone] ?? TERPAL.oranye); else if (tone !== 'cover') warnaKain(tone); }
export const bentukTas = (kind, tone) => kind + (tone === 'cover' ? '+' : ''); // bags of one shape are built once
export const piping = new THREE.MeshStandardMaterial({ color: 0xd4d8da, roughness: 0.3, emissive: 0x3a3d3f }), buckle = new THREE.MeshStandardMaterial({ color: 0x0a0b0c, roughness: 0.45, normalMap: grain, normalScale: new THREE.Vector2(0.4, 0.4) });
// cloth has no seams in its shading, so the box is welded first; the texture is laid on from the position
function finish(g, scale = 4.5) { const p = g.attributes.position, uv = new Float32Array(p.count * 2); for (let i = 0; i < p.count; i++) { uv[i * 2] = (p.getX(i) + p.getZ(i)) * scale; uv[i * 2 + 1] = (p.getY(i) - p.getZ(i)) * scale; } g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.computeVertexNormals(); return g; }
// a stuffed box: rounded by r, then shaped by bend(point)
export function soft(w, h, l, r, bend) {
  const map = (x, y, z) => { const q = new THREE.Vector3(x, y - h / 2, z), c = new THREE.Vector3(THREE.MathUtils.clamp(q.x, r - w / 2, w / 2 - r), THREE.MathUtils.clamp(q.y, r - h / 2, h / 2 - r), THREE.MathUtils.clamp(q.z, r - l / 2, l / 2 - r)); const d = q.clone().sub(c); if (d.lengthSq() > 1e-9) q.copy(c).add(d.setLength(Math.min(d.length(), r))); q.y += h / 2; const s = 1 + 0.035 * Math.sin((q.y / h) * Math.PI); q.x *= s; q.z *= s; bend?.(q); return q; };
  let g = new THREE.BoxGeometry(w, h, l, 16, 12, 18); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g, 1e-4); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const q = map(p.getX(i), p.getY(i) + h / 2, p.getZ(i)); const n = 0.0022 * Math.sin(q.x * 47 + q.y * 31) * Math.sin(q.z * 41 - q.y * 23); p.setXYZ(i, q.x + n, Math.max(0, q.y + n), q.z + n); }
  return { g: finish(g), map, w, h, l };
}
const out = (q, d, h) => { const m = new THREE.Vector3(q.x, q.y - h / 2, q.z); return q.clone().add(m.setLength(d)); };
export function cord(b, y, r, inset = 0) { const P = []; const { w, l } = b, n = 40; for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), k = Math.min(w / 2 / Math.max(1e-6, Math.abs(c)), l / 2 / Math.max(1e-6, Math.abs(s))); P.push(out(b.map(c * k * (1 - inset), y, s * k * (1 - inset)), 0.001, b.h)); } return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P, true), 90, r, 5, true); }
// a flat strap from the seat over the top and down again, at distance z from the middle
export function band(b, z, width) { const { w, h } = b, V = [], I = [], S = []; for (let i = 0; i <= 8; i++) S.push([-w / 2, (h * i) / 8]); for (let i = 1; i < 12; i++) S.push([-w / 2 + (w * i) / 12, h]); for (let i = 8; i >= 0; i--) S.push([w / 2, (h * i) / 8]); S.forEach(([x, y], i) => { for (const e of [-1, 1]) { const q = b.map(x, y, z + (e * width) / 2), d = new THREE.Vector2(q.x, q.y - h * 0.4).setLength(0.005); V.push(q.x + d.x, q.y + d.y, q.z); } if (i) { const a = i * 2; I.push(a - 2, a, a - 1, a - 1, a, a + 1); } }); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setIndex(I); return finish(g, 10); }
strap.side = THREE.DoubleSide;

export function makeBag(kind, tone) {
  const G = new THREE.Group(), add = (g, m) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; G.add(o); return o; }, box = (w, h, l, x, y, z, m) => add(new THREE.BoxGeometry(w, h, l).translate(x, y, z), m);
  const handle = (y, z, w = 0.12) => add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([[-w / 2, y - 0.006, z], [-w / 2 + 0.015, y + 0.022, z], [w / 2 - 0.015, y + 0.022, z], [w / 2, y - 0.006, z]].map((q) => new THREE.Vector3(...q))), 16, 0.007, 6), strap);
  if (kind === 'ekor') { // wedge: tall and wide behind the rider, low and narrow at the tail
    const h = 0.19, l = BAGS.ekor.len, bend = (q) => { const t = THREE.MathUtils.clamp(0.5 - q.z / l, 0, 1); q.y *= 1 - 0.34 * t * t; q.x *= 1 - 0.26 * t; q.z += (q.y / h) * 0.02; }, b = soft(0.27, h, l, 0.055, bend);
    add(b.g, fabric); add(cord(b, h * 0.72, 0.0035), piping); add(cord(b, h * 0.6, 0.0028), buckle); add(cord(b, h * 0.1, 0.005), strap);
    for (const s of [-1, 1]) { const p = soft(0.03, 0.095, 0.2, 0.014); p.g.rotateY(-s * 0.17).translate(s * 0.128, 0.03, 0.02); add(p.g, panel); const q = b.map(s * 0.135, h * 0.3, -l * 0.42); box(0.016, 0.02, 0.05, q.x * 0.98, q.y, q.z, buckle); }
    const t = b.map(0, h, 0.03); handle(t.y, t.z); const e = b.map(0, h * 0.45, -l / 2); box(0.09, 0.016, 0.006, 0, e.y, e.z - 0.002, piping);
  } else if (kind === 'dry') { // a roll across the seat, closed at both ends, held by two straps
    const R = 0.125, W = 0.5, P = [], n = 26; for (let i = 0; i <= n; i++) { const u = (i / n) * 2 - 1, a = Math.abs(u), end = a > 0.86 ? Math.sqrt(Math.max(0, 1 - ((a - 0.86) / 0.14) ** 2)) : 1, pinch = 1 - 0.07 * Math.exp(-(((a - 0.45) / 0.07) ** 2)); P.push(new THREE.Vector2(Math.max(0.0005, R * (0.35 + 0.65 * end) * pinch * (a === 1 ? 0 : 1)), (u * W) / 2)); }
    let g = new THREE.LatheGeometry(P, 36).rotateZ(-Math.PI / 2); g.deleteAttribute('uv'); g.deleteAttribute('normal'); g = mergeVertices(g, 1e-4); const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const x = p.getX(i), a = Math.atan2(p.getZ(i), p.getY(i)), k = 1 + 0.014 * Math.sin(a * 5 + x * 26) * Math.sin(x * 34 + 1), y = p.getY(i) * k; p.setXYZ(i, x, Math.max(y, -R * 0.86) + R * 0.86, p.getZ(i) * k * 1.04); }
    finish(g); tarp.side = THREE.DoubleSide; add(g, tarp); const cy = R * 0.86;
    for (const s of [-1, 1]) { const x = s * 0.1125; add(new THREE.CylinderGeometry(R * 0.955, R * 0.955, 0.028, 40, 1, true, Math.PI * 0.18, Math.PI * 1.64).rotateZ(Math.PI / 2).scale(1, 1, 1.04).translate(x, cy, 0), strap); box(0.036, 0.012, 0.045, x, cy + R * 0.9, 0.045, buckle);
      box(0.022, 0.03, 0.19, s * 0.262, cy, 0, strap); box(0.03, 0.036, 0.03, s * 0.262, cy, 0.09, buckle); }
    box(0.17, 0.0035, 0.045, 0, cy + R * 1.0, 0, piping);
  } else { // touring seat bag, about 40 litres
    const h = 0.29, l = BAGS.tur.len, wrap = tone === 'cover', b = soft(0.36, h, l, 0.06, (q) => { const t = THREE.MathUtils.clamp(0.5 - q.z / l, 0, 1); q.y *= 1 - 0.07 * t; q.x *= 1 - 0.1 * (q.y / h); });
    add(b.g, wrap ? cover : fabric); if (!wrap) { add(cord(b, h * 0.8, 0.004), piping); add(cord(b, h * 0.7, 0.003), buckle); }
    for (const s of [-1, 1]) { const p = soft(0.09, 0.19, 0.29, 0.034); p.g.translate(s * 0.205, 0.012, 0); add(p.g, wrap ? cover : panel); if (!wrap) box(0.004, 0.006, 0.2, s * 0.252, 0.145, 0, piping); }
    for (const z of [-0.1, 0.1]) { add(band(b, z, 0.026), strap); box(0.045, 0.014, 0.036, 0.07, b.map(0.07, h, z).y + 0.006, z, buckle); }
    { const e = b.map(0, h * 0.5, -l / 2), p = soft(0.2, 0.13, 0.05, 0.02); p.g.translate(0, 0.045, e.z - 0.008); add(p.g, wrap ? cover : panel); box(0.15, 0.014, 0.004, 0, 0.118, e.z - 0.036, piping); } handle(b.map(0, h, 0).y, 0, 0.15);
  }
  return G;
}
// place on the seat: top(x, z) = height of the bike there, back = z of the rider's back, tail = z of the end of the bike. Returns [y, z, tilt]
export function seat(kind, top, back, tail) {
  const { len, half } = BAGS[kind], z = Math.min(back - 0.03 - len / 2, tail + len * 0.5 + 0.1), S = []; for (let i = -4; i <= 4; i++) { const d = (i / 4) * len * 0.42; let y = 0; for (const x of [0.02, half * 0.6]) y = Math.max(y, top(x, z + d), top(-x, z + d)); S.push([d, y]); } { const hi = Math.max(...S.map((q) => q[1])); for (let i = S.length - 1; i >= 0; i--) if (S[i][1] < Math.max(0.3, hi - 0.1)) S.splice(i, 1); } // where the bag hangs over the end of the bike there is no seat
  if (!S.length) return null; const n = S.length, mx = S.reduce((a, q) => a + q[0], 0) / n, my = S.reduce((a, q) => a + q[1], 0) / n, k = n > 2 ? S.reduce((a, q) => a + (q[0] - mx) * (q[1] - my), 0) / S.reduce((a, q) => a + (q[0] - mx) ** 2, 0) : 0, m = THREE.MathUtils.clamp(k, -0.28, 0.1); // the seat may rise towards the tail
  return [Math.max(...S.map(([d, y]) => y - m * d)) - 0.012, z, -Math.atan(m)];
}
