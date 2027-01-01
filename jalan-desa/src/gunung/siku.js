// Elbows in at speed (user's wish). The poses of the rider are shapes stored in its model (rl_<bike>.glb); this adds one more when the model is loaded:
// both elbows moved in toward the tank and a little down, while the hands stay on the grips and the shoulders where they are.
// A corner belongs to an arm by its distance from the hand along the surface (as tools/lengan.py measures it), so the body and the knees never move.
// A jacket (jk_<shape>_<bike>.bin) takes the move of the nearest corner of its rider. No model file changes; the cost is a few ms per rider, once.
// The same distance along the arm says how much a corner goes with the handlebar when it steers (setir.js): attribute _lengan, 1 for the hand, less up the arm, 0 from the shoulder on. The rider's material does the turn (main.js).
import * as THREE from 'three';
const K = 8192, key = (x, y, z, q) => Math.round(x / q) + 4096 + K * (Math.round(y / q) + 4096 + K * (Math.round(z / q) + 4096)), clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const NEAR = 0.012, ARM = 0.57, START = 0.05; // the glove is a piece of its own: corners this close count as joined; metres of arm from the hand that move; the hand itself stays
const more = (g, D) => { g.morphAttributes.position.push(new THREE.BufferAttribute(D, 3)); g.morphAttributes.normal?.push(new THREE.BufferAttribute(new Float32Array(D.length), 3)); return g.morphAttributes.position.length - 1; };
export function siku(g) { // g: the geometry of a rider; returns the number of the new shape
  if (g.userData.siku) return g.userData.siku.k; const p = g.attributes.position, n = p.count, I = g.index.array, T = g.morphAttributes.position[2] /* the crouch: there the elbows stand out most */, id = new Int32Array(n), at = new Map(), X = [], adj = [], D = new Float32Array(n * 3), Lg = new Float32Array(n);
  for (let i = 0; i < n; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), k = key(x, y, z, 0.001); let j = at.get(k); if (j == null) { at.set(k, (j = adj.length)); adj.push([]); X.push(x, y, z); } id[i] = j; } // corners at one spot are one point
  const m = adj.length, far = (a, b) => Math.hypot(X[a * 3] - X[b * 3], X[a * 3 + 1] - X[b * 3 + 1], X[a * 3 + 2] - X[b * 3 + 2]), link = (a, b) => { if (a === b) return; const w = far(a, b); adj[a].push(b, w); adj[b].push(a, w); };
  for (let i = 0; i < I.length; i += 3) { const a = id[I[i]], b = id[I[i + 1]], c = id[I[i + 2]]; link(a, b); link(b, c); link(c, a); }
  const arm = (a) => Math.abs(X[a * 3]) > 0.1 && X[a * 3 + 1] > 0.75, cell = new Map(); for (let a = 0; a < m; a++) if (arm(a)) { const k = key(X[a * 3], X[a * 3 + 1], X[a * 3 + 2], NEAR), L = cell.get(k); if (L) L.push(a); else cell.set(k, [a]); }
  for (let a = 0; a < m; a++) if (arm(a)) { const cx = Math.round(X[a * 3] / NEAR), cy = Math.round(X[a * 3 + 1] / NEAR), cz = Math.round(X[a * 3 + 2] / NEAR); for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (let w = -1; w <= 1; w++) { const L = cell.get(cx + u + 4096 + K * (cy + v + 4096 + K * (cz + w + 4096))); if (L) for (const b of L) if (b > a && far(a, b) < NEAR) link(a, b); } }
  for (const s of [1, -1]) { // each side: the hand is the foremost 9 cm of what is at the side and above the knees
    let zm = -9, hx = 0, ex = 0, ez = 0, en = 0; const side = (a) => X[a * 3] * s > 0.15 && X[a * 3 + 1] > 0.8; for (let a = 0; a < m; a++) if (side(a)) zm = Math.max(zm, X[a * 3 + 2]); const d = new Float32Array(m).fill(9), q = []; for (let a = 0; a < m; a++) if (side(a) && X[a * 3 + 2] > zm - 0.09) { d[a] = 0; q.push(a); hx += X[a * 3] * s; } if (!q.length) continue; hx /= q.length;
    for (let h = 0; h < q.length; h++) { const a = q[h], L = adj[a]; for (let e = 0; e < L.length; e += 2) { const w = d[a] + L[e + 1]; if (w < d[L[e]] - 1e-5 && w < ARM + 0.05) { d[L[e]] = w; q.push(L[e]); } } }
    for (let i = 0; i < n; i++) { const t = d[id[i]]; if (t > 0.27 && t < 0.33) { ex += (p.getX(i) + T.getX(i)) * s; ez += p.getZ(i) + T.getZ(i); en++; } } const u = en ? clamp((ez / en + 0.03) / 0.13, 0, 1) : 0, A = en ? clamp(Math.min(ex / en - hx + 0.035, ex / en - 0.3 + 0.1 * u * u * (3 - 2 * u)), 0.02, 0.15) : 0.08; // how far the elbow stands out beyond the hand, plus a little: it ends up just inside the hand. With a narrow handlebar that would be inside the chest: an elbow beside the body stops 30 cm from the middle, one in front of it (a sport bike) 20 cm
    for (let i = 0; i < n; i++) { const t = (d[id[i]] - START) / (ARM - START); if (t > 0 && t < 1) { const w = Math.sin(Math.PI * t) * A; D[i * 3] -= s * w; D[i * 3 + 1] -= 0.3 * w; } const e = Math.min(1, Math.max(0, (d[id[i]] - 0.06) / 0.46)); Lg[i] = Math.max(Lg[i], 1 - e * e * (3 - 2 * e)); }
  }
  g.setAttribute('_lengan', new THREE.BufferAttribute(Lg, 1)); g.userData.siku = { k: more(g, D), D, Lg }; return g.userData.siku.k;
}
export function ikut(g, rider) { // g: the geometry of a jacket of that rider; returns the number of the new shape
  siku(rider); const D0 = rider.userData.siku.D, L0 = rider.userData.siku.Lg, Lg = new Float32Array(g.attributes.position.count), r = rider.attributes.position, p = g.attributes.position, n = p.count, D = new Float32Array(n * 3), cell = new Map(), Q = 0.04;
  for (let i = 0; i < r.count; i++) { const k = key(r.getX(i), r.getY(i), r.getZ(i), Q), L = cell.get(k); if (L) L.push(i); else cell.set(k, [i]); }
  for (let i = 0; i < n; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), cx = Math.round(x / Q), cy = Math.round(y / Q), cz = Math.round(z / Q); let best = 1e9, j = -1;
    for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (let w = -1; w <= 1; w++) { const L = cell.get(cx + u + 4096 + K * (cy + v + 4096 + K * (cz + w + 4096))); if (L) for (const b of L) { const q = (r.getX(b) - x) ** 2 + (r.getY(b) - y) ** 2 + (r.getZ(b) - z) ** 2; if (q < best) { best = q; j = b; } } }
    if (j >= 0) { D[i * 3] = D0[j * 3]; D[i * 3 + 1] = D0[j * 3 + 1]; Lg[i] = L0[j]; } }
  g.setAttribute('_lengan', new THREE.BufferAttribute(Lg, 1)); return more(g, D);
}
