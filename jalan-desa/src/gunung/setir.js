// The front end that steers (user's wish): which corners of a bike model turn with the handlebar. No model has a front end of its own, so it is found when the model is loaded.
// Corners at one spot are one point, points joined by faces are one piece, and a piece turns when (nearly) all of it lies where a front end can be, seen from the side along the steering axis
// (through the front axle, leaning back): round the wheel, along the fork, round the handlebar (which is where the rider's hands are), and on bikes with a lamp on the fork in front of it.
// A fairing, a tank or a leg shield reaches out of those places and so stays, whatever of it lies inside. What is left of the old way: a corner of a piece that stays still bends with the wheel
// when it is close to the tyre (the bottom of a fork that is one piece with the frame). KHUSUS holds what a bike needs beyond its kind. Checked with tools/cek_setir.js, which paints what turns.
// The turn itself is done by the bike material (fleet.js, attribute _setir) and for the rider's arms by the rider's (main.js, attribute _lengan from siku.js). Costs 7 to 20 ms per bike, once.
import * as THREE from 'three';
const RAD = Math.PI / 180, halus = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
// per kind: values of Z in tandai(). rake: degrees the axis leans back. lampu: pieces in front of the fork turn too (lamp, instruments, turn signals: a bike whose lamp sits on the fork).
// sd: how far ahead of the axis the handlebar's place reaches: little on a bike with a fairing, whose instruments and screen stay, more where lamp or instruments sit on the handlebar.
// gd: the same for the fork: little on a bike whose fork stands behind a front panel, which stays.
const TUTUP = { gd: 0.06, sd: 0.22 }, TELANJANG = { lampu: 1, sd: 0.22 }, JENIS_S = { bebek: TUTUP, skuter: TUTUP, listrik: TUTUP, maxi: { gd: 0.06, sd: 0.1 }, harian: TELANJANG, klasik: TELANJANG, naked: TELANJANG, fairing: { sd: 0.07 }, cruiser: { ...TELANJANG, rake: 30 }, trail: { sd: 0.07, rake: 27 } };
// K in the answer of tandai(): the pieces, each { n corners, m of them inside, putar: it turns, b its box, z corners per place (0 outside, 1 wheel, 2 mudguard, 3 fork, 4 handlebar, 5 lamp, 6 tambah) }: tools/cek_setir.mjs lists them.
// per bike: the values of Z below, and boxes [x0, y0, z0, x1, y1, z1] in the bike's space: tambah: a place more where a turning piece may lie. buang: a piece with a corner in it stays.
// lebur: metres. The handlebar of this model is one piece with its body: every corner in the handlebar's place turns, less and less over the lowest lebur metres of that place (sb sets how far below the hands it begins), so the stem twists instead of tearing
export const KHUSUS = { glide: { lampu: 0, sd: 0.07 }, wing: { lampu: 0, sd: 0.07 }, bros: { ...TELANJANG, tambah: [[-0.08, 0.58, 0.26, 0.08, 0.87, 0.91]] /* its high mudguard hangs on the fork */ }, satria: TELANJANG, revo: { ...TUTUP, lebur: 0.05 }, siam: { ...TUTUP, lebur: 0.05 }, kurir: { ...TUTUP, lebur: 0.05 }, volta: { ...TUTUP, sb: 0.2 }, raya: { ...TUTUP, sb: 0.2 }, mxking: { ...TUTUP, buang: [[-0.1, 0.42, 0.32, 0.1, 0.6, 0.392]] /* its radiator stands close behind the wheel, but on the frame */ }, supragtr: { ...TUTUP, tambah: [[-0.4, 0.87, 0.19, 0.4, 1.3, 0.46]], buang: [[0.064, 0.708, 0.392, 0.19, 0.84, 0.6], [-0.19, 0.708, 0.392, -0.064, 0.84, 0.6], [-0.039, 0.708, 0.46, 0.039, 0.84, 0.6], [-0.109, 0.6, 0.36, 0.109, 0.66, 0.436], [0.155, 0.795, 0.284, 0.185, 0.89, 0.34], [-0.185, 0.795, 0.284, -0.155, 0.89, 0.34], [0.08, 0.17, 0.3, 0.11, 0.46, 0.4]] /* its headlamp cover turns, the lamps, horn and radiator of the cowl stay */ } }, aturan = (k, kind) => ({ ...JENIS_S[kind], ...KHUSUS[k] });
// H: the middle of the rider's right hand [x, y, z] (+x is the left of the bike, but the hands are the same on both sides). Returns the strength per corner (1 turns, 0 stays) and the measures.
export function tandai(P, I, W, H, o = {}) {
  const n = P.length / 3; let zf = -9, rf = 0, zr = 9; for (let i = 0; i < n; i++) { const y = W[i * 2]; if (y <= 0) continue; const z = W[i * 2 + 1]; if (z > zf) { zf = z; rf = y; } if (z < zr) zr = z; } // the axles, from the marks of the wheels
  const w = new Float32Array(n); if (!(rf > 0) || zf - zr < 0.6) return { w, r: 0, z: 0, L: 1.3, dy: 0.9004, dz: -0.435, nt: 0, K: [] };
  const rho = (o.rake ?? 25.8) * RAD, c = Math.cos(rho), s = Math.sin(rho), [hx, hy, hz] = H, U = (y, z) => (y - rf) * c - (z - zf) * s, V = (y, z) => (y - rf) * s + (z - zf) * c, uG = U(hy, hz), vG = V(hy, hz); // u: along the axis from the axle, v: ahead of it
  const id = new Int32Array(n), at = new Map(), par = []; for (let i = 0; i < n; i++) { const k = (Math.round(P[i * 3] * 2000) + 4096) * 67108864 + (Math.round(P[i * 3 + 1] * 2000) + 4096) * 8192 + Math.round(P[i * 3 + 2] * 2000) + 4096; let j = at.get(k); if (j == null) { at.set(k, (j = par.length)); par.push(j); } id[i] = j; }
  const akar = (a) => { while (par[a] !== a) a = par[a] = par[par[a]]; return a; }; for (let i = 0; i < I.length; i += 3) { const a = akar(id[I[i]]); par[akar(id[I[i + 1]])] = a; par[akar(id[I[i + 2]])] = a; }
  // roda: metres outside the tyre that count as the wheel. spat: the same for what is narrow (a mudguard). g*: the fork: behind, ahead, to the side, above the hands. s*: the handlebar: below, above, ahead, behind the hands or the axis, beyond the hands. l*: the lamp: ahead, to the side
  const Z = { roda: 0.09, spat: 0.14, gb: 0.1, gd: 0.12, gx: 0.2, ga: 0.1, sb: 0.13, sa: 0.32, sd: 0.14, sv: 0.13, sx: 0.17, lampu: 0, ld: 0.36, lx: 0.3, ...o }, kotak = (b, x, y, z) => x >= b[0] && y >= b[1] && z >= b[2] && x <= b[3] && y <= b[4] && z <= b[5];
  const diStang = (ax, u, v) => u >= uG - Z.sb && u <= uG + Z.sa && v >= Math.min(vG, 0) - Z.sv && v <= Math.max(vG, 0) + Z.sd && ax <= hx + Z.sx;
  const dalam = (x, y, z) => { const ax = Math.abs(x), q = Math.hypot(y - rf, z - zf); if (q <= rf + Z.roda) return 1; if (q <= rf + Z.spat && ax <= 0.13) return 2; const u = U(y, z), v = V(y, z);
    if (u >= -0.02 && u <= uG + Z.ga && v >= -Z.gb && v <= Z.gd && ax <= Z.gx) return 3; if (diStang(ax, u, v)) return 4;
    if (Z.lampu && u >= rf + 0.1 && u <= uG + 0.25 && v >= 0 && v <= Z.ld && ax <= Z.lx) return 5; for (const b of Z.tambah || []) if (kotak(b, x, y, z)) return 6; return 0; };
  const K = new Map(); for (let i = 0; i < n; i++) { const a = akar(id[i]); let k = K.get(a); if (!k) K.set(a, (k = { n: 0, m: 0, b: [9, 9, 9, -9, -9, -9], buang: 0, z: [0, 0, 0, 0, 0, 0, 0] })); const x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2], e = dalam(x, y, z); k.n++; k.z[e]++; if (e) k.m++; for (let j = 0; j < 3; j++) { k.b[j] = Math.min(k.b[j], P[i * 3 + j]); k.b[j + 3] = Math.max(k.b[j + 3], P[i * 3 + j]); } for (const b of Z.buang || []) if (kotak(b, x, y, z)) k.buang = 1; }
  for (const k of K.values()) k.putar = !k.buang && k.n - k.m <= 0.05 * k.n; // a few corners outside are forgiven: a cable end, the foot of a mirror
  let nt = 0; for (let i = 0; i < n; i++) { const k = K.get(akar(id[i])), x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2]; if (k.putar) { w[i] = 1; nt++; continue; } w[i] = 1 - halus(rf + 0.045, rf + 0.09, Math.hypot(y - rf, z - zf)); // a piece that stays: only what is close to the tyre bends
    if (Z.lebur) { const u = U(y, z); if (diStang(Math.abs(x), u, V(y, z))) w[i] = Math.max(w[i], halus(uG - Z.sb, uG - Z.sb + Z.lebur, u)); } }
  return { w, r: rf, z: zf, L: zf - zr, dy: c, dz: -s, nt, K: [...K.values()], uG, vG };
}
// the middle of a hand of rider g (its geometry): the foremost 9 cm of what is at the side and above the knees, as siku.js finds it
export function genggam(g) { if (g.userData.genggam) return g.userData.genggam; const p = g.attributes.position, n = p.count; let zm = -9, x = 0, y = 0, z = 0, m = 0; for (let i = 0; i < n; i++) if (p.getX(i) > 0.15 && p.getY(i) > 0.8) zm = Math.max(zm, p.getZ(i)); for (let i = 0; i < n; i++) if (p.getX(i) > 0.15 && p.getY(i) > 0.8 && p.getZ(i) > zm - 0.09) { x += p.getX(i); y += p.getY(i); z += p.getZ(i); m++; } return (g.userData.genggam = m ? [x / m, y / m, z / m] : [0.3, 1, 0.25]); }
// marks the geometry g of bike k (kind: jenis(k)) with its rider's geometry; returns { r, z, L, dy, dz, w, H, ... }: radius and place of the front axle, wheelbase, the way the axis points (0, dy, dz), the strengths, the rider's hand
export function depan(g, rider, k, kind) {
  if (g.userData.setir) return g.userData.setir; const wa = g.attributes._wheel, n = g.attributes.position.count, W = new Float32Array(n * 2); for (let i = 0; wa && i < n; i++) { W[i * 2] = wa.getX(i); W[i * 2 + 1] = wa.getY(i); }
  const H = genggam(rider), S = tandai(g.attributes.position.array, g.index.array, W, H, aturan(k, kind)); S.p = g.attributes.position; S.H = H; g.setAttribute('_setir', new THREE.BufferAttribute(S.w, 1)); return (g.userData.setir = S);
}
// how strongly the bike turns at a point of its space: the strength of its nearest corner within R metres, or -1 when there is none
const Q = 0.05, sel = (x, y, z) => Math.round(x / Q) + 4096 + 8192 * (Math.round(y / Q) + 4096 + 8192 * (Math.round(z / Q) + 4096));
export function ikutDi(S, x, y, z, R = 0.06) {
  if (!S.sel) { S.sel = new Map(); const p = S.p; for (let i = 0; i < p.count; i++) { const k = sel(p.getX(i), p.getY(i), p.getZ(i)), L = S.sel.get(k); if (L) L.push(i); else S.sel.set(k, [i]); } }
  const p = S.p, m = Math.ceil(R / Q), cx = Math.round(x / Q), cy = Math.round(y / Q), cz = Math.round(z / Q); let best = R * R, j = -1; for (let a = -m; a <= m; a++) for (let b = -m; b <= m; b++) for (let c = -m; c <= m; c++) { const L = S.sel.get(cx + a + 4096 + 8192 * (cy + b + 4096 + 8192 * (cz + c + 4096))); if (L) for (const i of L) { const d = (p.getX(i) - x) ** 2 + (p.getY(i) - y) ** 2 + (p.getZ(i) - z) ** 2; if (d < best) { best = d; j = i; } } }
  return j < 0 ? -1 : S.w[j];
}
// does a part that is fixed to the bike go with the front end? geo: its geometry, M: its place on the bike (a Matrix4, or none). The corners of the part that touch the bike (3 cm) vote; a part that touches nothing asks round its middle.
let v3, sumbu, geserA, geserB; const alat = () => { v3 ||= new THREE.Vector3(); sumbu ||= new THREE.Vector3(); geserA ||= new THREE.Matrix4(); geserB ||= new THREE.Matrix4(); }; // made when first used: tools/cek_setir.mjs loads this file without the whole of three
export function ikutBenda(S, geo, M) {
  if (!S.r) return false; alat(); const p = geo.attributes.position, langkah = Math.max(1, Math.floor(p.count / 400)); let ya = 0, tidak = 0, x = 0, y = 0, z = 0, m = 0; for (let i = 0; i < p.count; i += langkah) { v3.fromBufferAttribute(p, i); if (M) v3.applyMatrix4(M); x += v3.x; y += v3.y; z += v3.z; m++; const t = ikutDi(S, v3.x, v3.y, v3.z, 0.03); if (t > 0.5) ya++; else if (t >= 0) tidak++; }
  if (ya + tidak) return ya > tidak; for (const R of [0.08, 0.16]) { const t = ikutDi(S, x / m, y / m, z / m, R); if (t >= 0) return t > 0.5; } return false;
}
// the turn as a matrix: sv the Vector4 of the bike material (x angle, y and z the axle), sb its axis (a Vector2: dy, dz)
export const matriksSetir = (sv, sb, out) => (alat(), out).makeRotationAxis(sumbu.set(0, sb.x, sb.y), sv.x).premultiply(geserA.makeTranslation(0, sv.y, sv.z)).multiply(geserB.makeTranslation(0, -sv.y, -sv.z));
// a point of the bike's space after the turn, when it lies on the front end (ikut: from ikutDi); into out (a Vector3)
export const titikSetir = (sv, sb, x, y, z, out) => (alat(), out).set(x, y - sv.y, z - sv.z).applyAxisAngle(sumbu.set(0, sb.x, sb.y), sv.x).add(v3.set(0, sv.y, sv.z));
