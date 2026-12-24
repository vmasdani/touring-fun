// City interchanges inside the Jakarta street grid: raised ways, underpasses and round islands, as data and heights only (drawn by simpul.js).
// The rider can be above or below the same point, so every question about height needs the height the rider has now.
export const G0 = 5, STEP = 2; // street level, distance between samples
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
// 0..1 with short soft ends and an even slope between them
const ease = (u) => { u = clamp(u, 0, 1); const e = 0.2, k = 1 / (1 - e); return u < e ? (k * u * u) / (2 * e) : u > 1 - e ? 1 - (k * (1 - u) ** 2) / (2 * e) : k * (u - e / 2); };
export const WAYS = [], ISLES = []; // ways: { id, kind: 'up' | 'dig', hw, line, closed, n, x, z, y, h, len, mid, cover }; islands: [x, z, r]
const C = 16, grid = new Map(), key = (a, b) => a * 4096 + b;
// at(s) gives [x, z, height above the street]
function way(id, kind, len, hw, line, at, o = {}) {
  const n = Math.round(len / STEP) + 1, w = { id, kind, hw, line, len, n, step: len / (n - 1), x: [], z: [], y: [], h: [], ...o }, k = WAYS.push(w) - 1;
  for (let i = 0; i < n; i++) { const p = at(i * w.step); w.x.push(p[0]); w.z.push(p[1]); w.y.push(G0 + p[2]); }
  for (let i = 0; i < n; i++) { const a = w.closed ? (i - 1 + n - 1) % (n - 1) : Math.max(0, i - 1), b = w.closed ? (i + 1) % (n - 1) : Math.min(n - 1, i + 1); w.h.push(Math.atan2(w.x[b] - w.x[a], w.z[b] - w.z[a])); }
  const R = hw + 14; for (let i = 0; i < n; i++) for (let a = Math.floor((w.x[i] - R) / C); a <= Math.floor((w.x[i] + R) / C); a++) for (let b = Math.floor((w.z[i] - R) / C); b <= Math.floor((w.z[i] + R) / C); b++) { const q = key(a, b), L = grid.get(q) || grid.set(q, new Map()).get(q); if (!L.has(k)) L.set(k, []); L.get(k).push(i); }
}
// a straight way over (h > 0) or under (h < 0) the point x, z: level for `flat` metres to both sides, then ramps
function cross(id, x, z, dir, h, flat, ramp, hw, o = {}) { const len = 2 * (flat + ramp), ux = Math.sin(dir), uz = Math.cos(dir); way(id, h > 0 ? 'up' : 'dig', len, hw, 1, (s) => { const t = s - len / 2; return [x + ux * t, z + uz * t, h * ease((len / 2 - Math.abs(t)) / ramp)]; }, { mid: len / 2, ...o }); }
export const RING = { x: 0, z: 3240, r: 46, h: 7.4 };
{ const { x, z, r, h } = RING; way('lingkar', 'up', 2 * Math.PI * r, 4.7, 0, (s) => [x + Math.sin(s / r) * r, z + Math.cos(s / r) * r, h], { closed: true });
  for (let k = 0; k < 4; k++) { const a = (k * Math.PI) / 2, ux = Math.round(Math.sin(a)), uz = Math.round(Math.cos(a)); way('lengan' + k, 'up', 126, 4.7, 1, (s) => [x + ux * (r - 2 + s), z + uz * (r - 2 + s), h * ease((126 - s) / 118)]); } }
cross('layang', 360, 2880, 0, 7, 38, 108, 4.7);
{ const R = 34, L = 1.5 * Math.PI * R; for (const q of [1, -1]) way('putar' + q, 'up', L, 3.4, 3, (s) => { const a = s / R; return [360 + q * (R - Math.cos(a) * R), 2880 + q * (R + Math.sin(a) * R), 7 * (1 - ease((s - 6) / (L - 14)))]; }); } // loop ramps
cross('bawah1', -360, 2880, 0, -4.6, 15, 80, 7.2, { cover: 8 });
cross('bawah2', -540, 3240, Math.PI / 2, -4.6, 15, 80, 7.2, { cover: 8 });
export const ROUND = { x: 0, z: 3600, r: 28.5, hw: 6.8 }; ISLES.push([ROUND.x, ROUND.z, 21.1]);
// places for the loaded models: [model, x, z, width, length, yaw, height above the street]
export const LOTS = [['hi', 0, 3600, 42, 42], ['gbk', 270, 3510, 154, 130], ['monas', 630, 3330, 123, 123], ['peak', 626, 3510, 96, 96], ['peak', -632, 3510, 96, 96, Math.PI], ['thamrin', 99, 3692, 118, 47], ['sky', 628, 3690, 60, 57], ['sky', -806, 3510, 57, 60, Math.PI / 2], ['halte', 741.5, 3510, 10, 73.4, Math.PI / 2], ['halte', -921.5, 3510, 10, 73.4, Math.PI / 2]];
export const lot = (x, z, m = 0) => LOTS.some((q) => Math.abs(x - q[1]) < q[3] / 2 + m && Math.abs(z - q[2]) < q[4] / 2 + m);
export const MALL = { x: -455, z: 2972, w: 128, l: 130 };

// every way near a point: { w, i, d (to the right), t (along), y }
export function near(x, z) {
  const L = grid.get(key(Math.floor(x / C), Math.floor(z / C))); if (!L) return []; const R = [];
  for (const [k, I] of L) { const w = WAYS[k]; let b = 1e9, i = 0; for (const j of I) { const q = (w.x[j] - x) ** 2 + (w.z[j] - z) ** 2; if (q < b) { b = q; i = j; } } if (b > (w.hw + 14) ** 2) continue;
    const h = w.h[i], dx = x - w.x[i], dz = z - w.z[i], f = Math.sin(h) * dx + Math.cos(h) * dz; if (!w.closed && ((i === 0 && f < -0.8) || (i === w.n - 1 && f > 0.8))) continue;
    const j = clamp(i + Math.sign(f), 0, w.n - 1); R.push({ w, i, d: -Math.cos(h) * dx + Math.sin(h) * dz, t: i * w.step + f, y: w.y[i] + (w.y[j] - w.y[i]) * Math.min(1, Math.abs(f) / w.step) }); }
  return R;
}
const covered = (q) => q.w.cover && Math.abs(q.t - q.w.mid) < q.w.cover;
// height of the surface under a rider at height y (null = put down from the street), or null where only the plain street is
export function surface(x, z, y) {
  let b = null, flat = false;
  for (const q of near(x, z)) { const a = Math.abs(q.d) - q.w.hw; if (q.w.kind === 'up') { if (a < 0.35 && (y === null ? q.y < G0 + 0.3 : y > q.y - 2.2) && (b === null || q.y > b)) b = q.y; } else if (a < 0.35 && !(covered(q) && (y === null || y > G0 - 2.4))) return q.y; else if (a < 13) flat = true; }
  return b ?? (flat ? G0 : null);
}
// Walls: the rider went from px, pz to x, z at height y. Returns the corrected point and the wall's normal, or null.
const EDGE = 0.34;
export function rail(x, z, px, pz, y) {
  for (const [a, b, r] of ISLES) { const d = Math.hypot(x - a, z - b) || 0.01; if (d < r + 0.3 && y < G0 + 2) return { x: a + ((x - a) / d) * (r + 0.31), z: b + ((z - b) / d) * (r + 0.31), nx: (x - a) / d, nz: (z - b) / d }; }
  const L = near(x, z); if (!L.length) return null; const deep = y < G0 - 2.4;
  const best = (N) => { let b = null; for (const q of N) { if (q.w.kind === 'dig' && covered(q) && !deep) continue; if (Math.abs(q.y - y) > 1.7) continue; q.m = q.w.hw - Math.abs(q.d); if (!b || q.m > b.m) b = q; } return b; };
  const was = best(near(px, pz)), out = (q, d) => { const h = q.w.h[q.i], s = Math.sign(q.d) || 1, k = Math.abs(q.d) - d, nx = Math.cos(h) * s, nz = -Math.sin(h) * s; return { x: x + nx * k, z: z + nz * k, nx: nx * Math.sign(k), nz: nz * Math.sign(k) }; };
  if (was && was.m > 0 && Math.abs(was.y - G0) > 0.25) { const q = best(L); return q && q.m < EDGE && Math.abs(q.y - G0) > 0.25 ? out(q, q.w.hw - EDGE) : null; }
  for (const q of L) { const a = Math.abs(q.d) - q.w.hw; if (a > 0.6) continue; const o = near(px, pz).find((k) => k.w === q.w); if (o && Math.abs(o.d) < q.w.hw && Math.abs(o.y - y) < 0.7) continue; // already riding on it, just past its open end
    if (q.w.kind === 'up') { if (q.y - G0 > 0.25 && q.y - G0 < 2.7 && y < q.y - 0.12) return out(q, q.w.hw + 0.61); }
    else if (q.y < G0 - 0.25 && !deep && !covered(q)) { if (o && covered(o)) { const h = q.w.h[q.i], s = Math.sign(q.t - q.w.mid), k = Math.abs(q.t - q.w.mid) - q.w.cover + 0.3; return { x: x - Math.sin(h) * s * k, z: z - Math.cos(h) * s * k, nx: -Math.sin(h) * s, nz: -Math.cos(h) * s }; } return out(q, q.w.hw + 0.61); } }
  return null;
}
// free distance for buildings and trees beside all this
export function clear(x, z) {
  let m = Math.min(Math.hypot(x - RING.x, z - RING.z) - 62, Math.hypot(x - ROUND.x, z - ROUND.z) - 46, Math.max(Math.abs(x - MALL.x) - MALL.w / 2 - 8, Math.abs(z - MALL.z) - MALL.l / 2 - 8)); if (Math.max(Math.abs(x - 360), Math.abs(z - 2880)) < 76 && ((x - 360) * (z - 2880) > 0)) m = Math.min(m, 0);
  for (const q of LOTS) m = Math.min(m, Math.max(Math.abs(x - q[1]) - q[3] / 2, Math.abs(z - q[2]) - q[4] / 2) - 5);
  for (const w of WAYS) { if (w.closed || w.id.startsWith('putar')) continue; const e = w.n - 1, ax = w.x[0], az = w.z[0], dx = w.x[e] - ax, dz = w.z[e] - az, L = Math.hypot(dx, dz), t = clamp(((x - ax) * dx + (z - az) * dz) / L, 0, L); m = Math.min(m, Math.hypot(x - ax - (dx / L) * t, z - az - (dz / L) * t) - w.hw - (w.kind === 'dig' ? 11 : 8.5)); }
  return m;
}
// lowers the ground grid under the underpasses: calls set(ix, iz, y) for every grid point that must not be higher than y
export function dig(xa, za, cell, set) { for (const w of WAYS) if (w.kind === 'dig') { const R = w.hw + 4.3, D = new Map(); for (let i = 0; i < w.n; i++) for (let a = Math.ceil((w.x[i] - R - xa) / cell); a <= (w.x[i] + R - xa) / cell; a++) for (let b = Math.ceil((w.z[i] - R - za) / cell); b <= (w.z[i] + R - za) / cell; b++) { const d = Math.hypot(a * cell + xa - w.x[i], b * cell + za - w.z[i]), k = key(a, b), o = D.get(k); if (d < R && (!o || d < o[0])) D.set(k, [d, a, b, w.y[i] - Math.min(0.6, (G0 - w.y[i]) * 0.5)]); } for (const [, a, b, y] of D.values()) set(a, b, y); } }
