// Side panniers: a pair of aluminium cases or soft bags on a tube rack, one on each side of the rear wheel. Built in code.
// Made in the space of the bike: +z is forward, +x is the left side, y = 0 is the road. Few meshes: all parts of one material are joined.
import * as THREE from 'three';
import { mergeGeometries, toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
import { black, lay } from './boks.js';
import { fabric as kain, panel as kantong, strap, piping, soft, cord, warnaKain } from './tas.js';
const fabric = kain.clone(), panel = kantong.clone(); // the side bags have a colour of their own
// what the key of a choice stands for: the colour of the cloth (null: a hard case), and the shape, which the colours of the cloth share
const tona = (s) => (s === 'kain' ? 'hitam' : s.startsWith('kain') ? s.slice(4) : null); export const bentukSamping = (s) => (tona(s) ? 'kain' : s); export function warnaSamping(s) { const t = tona(s); if (t) warnaKain(t, fabric, panel); }
// menu row, in the form of KINDS in boks.js, and what the first version stored in the one luggage option: [tail, sides]
export const SIDES = { Tanpa: [['tanpa']], Boks: [['hitam', 'Hitam'], ['perak', 'Perak'], ['merah', 'Merah']], Kain: [['kain', 'Hitam'], ['kainabu', 'Abu'], ['kainarmy', 'Army'], ['kaincokelat', 'Cokelat'], ['kainbiru', 'Biru'], ['kainmerah', 'Merah']] }, LAMA = { sperak: ['tanpa', 'perak'], shitam: ['tanpa', 'hitam'], skain: ['tanpa', 'kain'], set: ['perak', 'perak'] };
// where they hang on each bike: [x of the inner side, y of the bottom, z of the middle]. Clear of wheel, swing arm, exhaust and the rider's heels, and high enough for the deepest lean of that bike
export const SISI = { cub: [0.185, 0.37, -0.7], cb125: [0.17, 0.46, -0.66], vino: [0.215, 0.4, -0.68], ola: [0.245, 0.43, -0.7], nmax: [0.225, 0.5, -0.7], pulsar: [0.215, 0.56, -0.72], cb: [0.235, 0.67, -0.72], mt: [0.215, 0.57, -0.71], naked: [0.215, 0.57, -0.7], rxk: [0.17, 0.5, -0.73], r15: [0.215, 0.59, -0.7], r3: [0.215, 0.6, -0.71] };
Object.assign(SISI, { pcx: [0.235, 0.47, -0.72], skywave: [0.305, 0.48, -0.78], ybr: [0.18, 0.49, -0.7], bros: [0.205, 0.56, -0.74], siam: [0.195, 0.44, -0.65], kurir: [0.225, 0.38, -0.72], mxking: [0.175, 0.555, -0.7] });
Object.assign(SISI, { revo: [0.165, 0.42, -0.69] });
Object.assign(SISI, { suprax: [0.175, 0.44, -0.69] });
Object.assign(SISI, { kirana: [0.175, 0.42, -0.68] });
Object.assign(SISI, { supragtr: [0.19, 0.58, -0.7] });
Object.assign(SISI, { jupiterz: [0.17, 0.43, -0.69] });
Object.assign(SISI, { grand: [0.165, 0.42, -0.69] });
Object.assign(SISI, { xsr: [0.2, 0.52, -0.7] });
Object.assign(SISI, { xsrcafe: [0.2, 0.52, -0.7] });
Object.assign(SISI, { cbr: [0.215, 0.625, -0.7] });
Object.assign(SISI, { r15v2: [0.215, 0.62, -0.7] });
Object.assign(SISI, { cbrkyj: [0.215, 0.625, -0.7] });
Object.assign(SISI, { es2: [0.165, 0.42, -0.74] });
Object.assign(SISI, { win: [0.19, 0.47, -0.74] });
Object.assign(SISI, { tiger: [0.19, 0.54, -0.72] });
Object.assign(SISI, { thunder: [0.19, 0.53, -0.72] });
Object.assign(SISI, { satria: [0.19, 0.555, -0.7] });
Object.assign(SISI, { sonic: [0.19, 0.54, -0.68] });
Object.assign(SISI, { xadv: [0.31, 0.52, -0.76] });
Object.assign(SISI, { srgt: [0.235, 0.52, -0.7] });
Object.assign(SISI, { xmax: [0.3, 0.57, -0.72] });
Object.assign(SISI, { zx6r: [0.225, 0.68, -0.7] });
Object.assign(SISI, { bandit: [0.215, 0.6, -0.7] });
Object.assign(SISI, { mio: [0.165, 0.455, -0.7] });
Object.assign(SISI, { beat: [0.19, 0.455, -0.7] });
Object.assign(SISI, { vario: [0.215, 0.5, -0.7] });
Object.assign(SISI, { skywave125: [0.195, 0.52, -0.72] });
Object.assign(SISI, { omo: [0.262, 0.43, -0.66] });
Object.assign(SISI, { foxr: [0.25, 0.44, -0.67] });
Object.assign(SISI, { alva: [0.245, 0.48, -0.68] });
Object.assign(SISI, { fox500: [0.29, 0.57, -0.72] });
Object.assign(SISI, { gesits: [0.215, 0.46, -0.68] });
Object.assign(SISI, { raya: [0.2, 0.46, -0.66] });
Object.assign(SISI, { cervo: [0.235, 0.44, -0.62] });
Object.assign(SISI, { fox350: [0.262, 0.5, -0.72] });
Object.assign(SISI, { tx3000: [0.2, 0.47, -0.72] });
Object.assign(SISI, { volta: [0.215, 0.46, -0.7] });
Object.assign(SISI, { forza: [0.3, 0.5, -0.72] });
Object.assign(SISI, { gs: [0.285, 0.56, -0.8] });
Object.assign(SISI, { cb150x: [0.23, 0.6, -0.72] });
Object.assign(SISI, { vstrom: [0.235, 0.62, -0.74] });
Object.assign(SISI, { versys: [0.235, 0.64, -0.74] });
Object.assign(SISI, { aerok: [0.315, 0.5, -0.7] });
Object.assign(SISI, { iron: [0.21, 0.46, -0.74] });
Object.assign(SISI, { wing: [0.3, 0.56, -0.8] });
Object.assign(SISI, { ninjar: [0.23, 0.59, -0.71] });
Object.assign(SISI, { ninjarr: [0.23, 0.6, -0.71] });
const W = 0.18, H = 0.27, L = 0.38; // one case
const sheet = { perak: new THREE.MeshStandardMaterial({ color: 0xb4b9bd, roughness: 0.42, metalness: 0.55 }), hitam: new THREE.MeshStandardMaterial({ color: 0x1d1f22, roughness: 0.5, metalness: 0.35 }), merah: new THREE.MeshStandardMaterial({ color: 0x9c1414, roughness: 0.42, metalness: 0.3 }) }, steel = new THREE.MeshStandardMaterial({ color: 0xc9ced2, roughness: 0.3, metalness: 0.85 }), glow = new THREE.MeshStandardMaterial({ color: 0x9c0a0c, roughness: 0.35, emissive: 0x3a0202 });
const box = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z);
// a folded sheet: outline in x, y drawn out along z, edges slightly rounded
function fold(P, l, r = 0.006) { const s = new THREE.Shape(P.map((q) => new THREE.Vector2(...q))); return toCreasedNormals(new THREE.ExtrudeGeometry(s, { depth: l - 2 * r, bevelEnabled: true, bevelThickness: r, bevelSize: r, bevelOffset: -r, bevelSegments: 2 }).translate(0, 0, r - l / 2), 0.7); }
const rod = (P, r, closed) => new THREE.TubeGeometry(P.length < 3 ? new THREE.LineCurve3(...P) : new THREE.CatmullRomCurve3(P, closed, 'catmullrom', 0.5), P.length < 3 ? 1 : 48, r, 7, !!closed);
// the same part for the right side of the bike
function mirror(g) { const m = g.clone(), n = m.attributes.position.count; m.scale(-1, 1, 1); for (const a of Object.values(m.attributes)) for (let i = 0, A = a.array, k = a.itemSize; i < n; i += 3) for (let j = 0; j < k; j++) { const t = A[(i + 1) * k + j]; A[(i + 1) * k + j] = A[(i + 2) * k + j]; A[(i + 2) * k + j] = t; } return m; }
// the case hangs from x = 0 outwards and stands on y = 0; the lower outer edge is cut away for the lean
function hard(put, tone) {
  const c = sheet[tone], lid = H * 0.8, cut = [0.075, 0.1]; // width and height of the cut-away edge
  put(fold([[0, 0], [W - cut[0], 0], [W, cut[1]], [W, lid], [0, lid]], L), c); put(fold([[-0.003, lid + 0.004], [W + 0.004, lid + 0.004], [W + 0.004, H - 0.012], [W - 0.008, H], [0.009, H], [-0.003, H - 0.012]], L + 0.008), c); put(box(W - 0.01, 0.01, L - 0.01, W / 2, lid, 0), black); // tub, lid, seal
  for (const y of [0.125, 0.155, 0.185]) put(box(0.006, 0.009, L * 0.62, W, y, 0), c); // pressed ribs
  for (const e of [-1, 1]) { const z = e * (L / 2 - 0.012); put(fold([[W - 0.03, lid + 0.002], [W + 0.008, lid + 0.002], [W + 0.008, H - 0.01], [W - 0.006, H + 0.004], [W - 0.03, H + 0.004]], 0.038, 0.004).translate(0, 0, z), black); put(fold([[W - cut[0] - 0.02, -0.004], [W - cut[0] + 0.002, -0.004], [W + 0.004, cut[1] - 0.002], [W + 0.004, cut[1] + 0.03], [W - 0.01, cut[1] + 0.03], [W - cut[0] - 0.02, 0.02]], 0.034, 0.004).translate(0, 0, z), black); // corner guards
    put(box(0.008, 0.06, 0.03, W + 0.005, lid - 0.004, e * 0.105), steel); put(box(0.012, 0.014, 0.036, W + 0.007, lid + 0.024, e * 0.105), black); } // latches
  put(rod([[0, -0.075], [0.022, -0.055], [0.022, 0.055], [0, 0.075]].map(([y, z]) => new THREE.Vector3(W * 0.5, H + y - 0.003, z)), 0.006), black); // handle on the lid
  put(box(0.05, 0.032, 0.006, W - 0.045, 0.165, -L / 2 - 0.002), glow); put(box(0.06, 0.042, 0.004, W - 0.045, 0.165, -L / 2 - 0.0005), black); // reflector to the rear
}
function cloths(put) {
  const w = W - 0.005, l = L - 0.02, b = soft(w, H, l, 0.05, (q) => { const t = THREE.MathUtils.clamp(1 - q.y / H, 0, 1), o = q.x / w + 0.5; q.x -= Math.max(0, o) * 0.075 * t * t; q.z *= 1 - 0.06 * t; }), at = (g) => g.translate(w / 2, 0, 0);
  put(at(b.g), fabric); put(at(cord(b, H * 0.8, 0.0035)), piping); put(at(cord(b, H * 0.7, 0.003)), strap);
  { const p = soft(0.035, 0.12, 0.23, 0.015); put(p.g.rotateZ(-0.16).translate(w - 0.008, 0.075, 0), panel); put(box(0.004, 0.006, 0.17, w + 0.011, 0.165, 0), piping); } // outer pocket
  put(box(0.05, 0.02, 0.005, w * 0.55, H * 0.45, -l / 2 - 0.007), piping);
}
// highest line over the points, as a tight strap lies
function taut(P) { const U = []; for (const q of P) { while (U.length > 1) { const a = U[U.length - 2], b = U[U.length - 1]; if ((b[0] - a[0]) * (q[1] - a[1]) - (b[1] - a[1]) * (q[0] - a[0]) < 0) break; U.pop(); } U.push(q); } return U; }
// top(x, z) = height of the bike there; side(y, z, from) = x of the bike's left side there, seen from x = from, or -1
export function makeSides(bike, tone, top, side) {
  const [X, Y, Z] = SISI[bike] || SISI.r3, S = new Map(), G = new THREE.Group(), put = (g, m, both = true) => { const q = lay(g.deleteAttribute('uv'), tone === 'kain' ? 5 : 15); for (const k of Object.keys(q.attributes)) if (!['position', 'normal', 'uv'].includes(k)) q.deleteAttribute(k); if (!S.has(m)) S.set(m, []); S.get(m).push(q); if (both) S.get(m).push(mirror(q)); };
  const hang = (g, m) => put(g.translate(X, Y, Z), m), V = (x, y, z) => new THREE.Vector3(x, y, z), x = X - 0.012, lo = Y + 0.035, hi = Y + H - 0.03, a = L / 2 - 0.05, r = 0.025;
  if (tone === 'kain') { cloths(hang); let b = Z - 0.06; while (b < Z && top(0, b) < Y + H) b += 0.03; /* the rear strap needs a tail below it */ for (const z of [b, Math.min(Z + 0.13, b + 0.17)]) { const P = [[X + 0.05, Y + H - 0.004]], n = 5; for (let i = n; i >= -n; i--) { const q = (i / n) * X, y = top(q, z); if (y > Y) P.push([q, y + 0.004]); } P.push([-X - 0.05, Y + H - 0.004]); // two straps over the tail
      const T = taut(P.sort((p, q) => q[0] - p[0]).map((q) => [-q[0], q[1]])), s = new THREE.Shape(); T.forEach((q, i) => (i ? s.lineTo(...q) : s.moveTo(...q))); for (const q of T.slice().reverse()) s.lineTo(q[0], q[1] - 0.004); put(new THREE.ExtrudeGeometry(s, { depth: 0.028, bevelEnabled: false }).translate(0, 0, z - 0.014), strap, false); } }
  else hard(hang, tone);
  // the rack: a hoop behind each case and two or three stays to the bike
  put(rod([[lo, r - a], [lo, a - r], [lo + r, a], [hi - r, a], [hi, a - r], [hi, r - a], [hi - r, -a], [lo + r, -a]].flatMap(([y, z], i, A) => { const [y2, z2] = A[(i + 1) % 8]; return i % 2 ? [V(x, y, Z + z)] : [V(x, y, Z + z), V(x, (y + y2) / 2, Z + (z + z2) / 2)]; }), 0.0065, true), black);
  for (const z of [Z + a - 0.03, Z, Z - a + 0.03]) { let best = null; for (let y = hi; y > lo; y -= 0.02) { const q = side(y, z, x); if (q > 0.03 && (!best || q > best[1] + 0.03)) best = [y, q]; } if (best) put(rod([V(x, best[0], z), V(best[1] - 0.025, best[0], z)], 0.0075), black); }
  for (const [m, A] of S) { const o = new THREE.Mesh(mergeGeometries(A), m); o.castShadow = o.receiveShadow = true; G.add(o); }
  return G;
}
