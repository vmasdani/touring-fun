// The kinds of helmet: today's full face (`penuh`, part of every rider model) and three that take its place. Their models stand ready for the head of model 2 of the people (w_helm_<kind>.bin, tools/helm_jenis.py) and are fetched when a kind is first worn.
// On foot and on the passenger the helmet is put on the head bone (orang.js). On the rider of a bike, who has no skeleton, the old helmet tells where the head is: its corners lie in the same order as those of w_helm.bin, so place, turn and size
// of the head are known in every pose, and the new helmet follows them. The rider's own head is cut off above the chin: under an open helmet he gets the whole one of model 2. The eye of first person is not measured anew (kokpit.js).
import * as THREE from 'three';
import { helm } from './orang.js';
import { INTERKOM_U, interkom, milikInterkom } from './interkom.js';
import { acuan, arah, balik, cocokkan, maju, putar, salin, titik } from './wanita.js';
export const MUKA = { bogo: 1 }; // the mouth shows: a cloth mask for the women
export const HELM = { penuh: 'Full face', klasik: 'Klasik', half: 'Half face', bogo: 'Bogo' }, TERBUKA = { half: 1, bogo: 1 }; // kind -> name in the menu; the ones without a chin bar: the head must be there
const HURUF = { penuh: 'f', klasik: 'k', half: 'h', bogo: 'b' }, dari = (h) => Object.keys(HURUF).find((k) => HURUF[k] === h) || 'penuh';
// The kinds of rider and passenger in the look of online mode, as a tail of a word that is there already ('-kb'; nothing with the full face on both): of `s` beside the clothes, in the race suit, where `s` must stay a colour, of `o`. A page from before reads past it (docs/DEVELOPER_NOTES.md)
export const kataHelm = (a, b) => (a === 'penuh' && (b || 'penuh') === 'penuh' ? '' : '-' + HURUF[a] + (b ? HURUF[b] : ''));
export function bacaHelm(l) { const m = [l.s, l.o].map((w) => /-([a-z])([a-z])?$/.exec(typeof w === 'string' && w.length <= 24 ? w : '')).find((q) => q) || []; return { helmJ: dari(m[1]), helmJB: dari(m[2]) }; } // whatever is not known is a full face

const BIN = {}, jalan = {}, gagal = {};
export function muatHelm(j) { // resolves when the kind is there, or when it cannot be had (offline and never worn before): then the full face stays on, and it is asked for again after 20 s
  if (j === 'penuh' || !Object.hasOwn(HELM, j) || BIN[j]) return Promise.resolve(); if (gagal[j] > performance.now() - 2e4) return Promise.resolve();
  return (jalan[j] ||= fetch('assets/models/w_helm_' + j + '.bin').then((r) => { if (!r.ok) throw new Error('helmet ' + r.status); return r.arrayBuffer(); }).then((b) => { BIN[j] = satukan(Object.assign(helm(b), { id: j, buka: !!TERBUKA[j], muka: !!MUKA[j] }), interkom(j), j); }).catch(() => { gagal[j] = performance.now(); }).finally(() => { delete jalan[j]; }));
}
// the helmet j as a person of this kind wears it, with the cloth mask of the women under the bogo; H0: the full face (people.helm), L: geometry of model 2. The full face as long as the other is not there. All of them with the intercom; the full face has no id
export function helmUntuk(j, kind, H0, L) { if (!H0) return H0; const F = (H0.berinterkom ||= satukan(H0, interkom('penuh'))); if (j === 'penuh' || !j) return F; const H = BIN[j]; if (!H) { muatHelm(j); return F; } return H.muka && kind !== 'pria' ? (H.topeng ||= satukan(H, topeng(L), j + 'T')) : H; }
export const idHelm = (H) => H?.id || 'penuh';

// the full face as it is in its file, without the intercom: the measure of every seated rider. One request, for people.js and the riders
let asli = null; export const helmPenuh = () => (asli ||= fetch('assets/models/w_helm.bin').then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null).then((b) => { if (!b) asli = null; return b && helm(b); }));
// puts the intercom on the full face that is part of the rider g, once, before g is drawn for the first time: player, opponents and online riders share g. helmDuduk() takes it off again with the old helmet
export async function pasangInterkom(g) {
  const H0 = await helmPenuh(); if (!H0 || g.userData.interkom) return g; const lama = cari5(g, H0), I = interkom('penuh'); if (lama.length < H0.n) return g; g.userData.interkom = true; const n = g.attributes.position.count, m = I.n, TT = letakHelm(g, H0, lama), N = I.nor.map((v) => v / 127);
  const taruh = ({ T, s }, a, fn, k) => { const r = new Float32Array(m * 3); for (let i = 0; i < m * 3; i += 3) r.set(fn(T, ...[0, 1, 2].map((j) => a[i + j] * (k ? s : 1))), i); return r; }, x = TT.map((t) => taruh(t, I.p, maju, 1)), y = TT.map((t) => taruh(t, N, putar, 0)), isi = { position: (i, j) => x[0][i * 3 + j], normal: (i, j) => y[0][i * 3 + j], uv: (i, j) => (j ? 0.75 : INTERKOM_U), color: (i, j) => I.col[i * 4 + j] / 255, uv1: (i, j) => I.rm[i * 2 + j] / 255 };
  for (const k in g.attributes) { const a = g.attributes[k], z = a.itemSize, C = a.isInterleavedBufferAttribute ? a.data.array.constructor : a.array.constructor, b = new THREE.BufferAttribute(new C((n + m) * z), z, a.normalized), f = isi[k]; if (a.isInterleavedBufferAttribute) for (let i = 0; i < n; i++) for (let j = 0; j < z; j++) b.setComponent(i, j, a.getComponent(i, j)); else b.array.set(a.array); if (f) for (let i = 0; i < m; i++) for (let j = 0; j < z; j++) b.setComponent(n + i, j, f(i, j)); g.setAttribute(k, b); }
  const sambung = (M, v) => M?.map((a, k) => { const r = new Float32Array((n + m) * 3); r.set(salin(a)); for (let i = 0; i < m * 3; i++) r[n * 3 + i] = v[k + 1][i] - v[0][i]; return new THREE.BufferAttribute(r, 3); }); g.morphAttributes.position = sambung(g.morphAttributes.position, x); if (g.morphAttributes.normal) g.morphAttributes.normal = sambung(g.morphAttributes.normal, y);
  g.setIndex([...g.index.array, ...I.ix.map((i) => i + n)]); return g;
}

// ---------- head and mask ----------
function kepala(L) { // the faces of model 2 that a full face hides (pejalan() of orang.js leaves them out there): { ada: marks of the corners, ix }
  if (L.userData.kepala) return L.userData.kepala; const A = L.attributes, n = A.position.count, I = L.index.array, ada = new Uint8Array(n), ix = []; for (let i = 0; i < n; i++) ada[i] = A.skinIndex.getX(i) === 5 && A.skinWeight.getX(i) > 0.95 && A.position.getY(i) > 1.5 ? 1 : 0;
  for (let t = 0; t < I.length; t += 3) if (ada[I[t]] && ada[I[t + 1]] && ada[I[t + 2]]) ix.push(I[t], I[t + 1], I[t + 2]); return (L.userData.kepala = { ada, ix });
}
// the back of the neck and the lower back of the head: seen below the rim of a helmet when the rider crouches
const tengkuk = (L) => (L.userData.tengkuk ||= (() => { const A = L.attributes.position, I = L.index.array, ix = [], d = (i) => A.getY(i) > 1.47 && A.getY(i) < 1.605 && A.getZ(i) < 0.025 && Math.abs(A.getX(i)) < 0.08; for (let t = 0; t < I.length; t += 3) if (d(I[t]) && d(I[t + 1]) && d(I[t + 2])) ix.push(I[t], I[t + 1], I[t + 2]); return ix; })());
// where the seated rider's own head is, from what is left of it (the helmet sits up to 15 degrees otherwise on it): like letakHelm()
function letakKepala(g, L) {
  const { P, cari } = acuan(L), LA = L.attributes, uv = g.attributes.uv, X = [], W = [], S = [], p = salin(g.attributes.position); for (let i = 0; i < uv.count; i++) { if (putih(uv, i) || uv.getX(i) < 0.5 || uv.getY(i) > 0.5) continue; let best = 1, j = -1; cari(uv.getX(i), uv.getY(i), 0, 8e-4, (q, d) => { if (d < best) { best = d; j = q; } }); if (j < 0 || LA.skinIndex.getX(j) !== 5 || LA.skinWeight.getX(j) < 0.95 || P[j * 3 + 1] < 1.46) continue; S.push(i); W.push(1); X.push(P[j * 3], P[j * 3 + 1], P[j * 3 + 2]); }
  return S.length < 20 ? null : [null, ...g.morphAttributes.position].map((M) => { const d = M && salin(M), Y = []; for (const i of S) for (let j = 0; j < 3; j++) Y.push(p[i * 3 + j] + (d ? d[i * 3 + j] : 0)); return letakkan(X, Y, W); });
}
const halus = (a, b, v) => { const t = Math.max(0, Math.min(1, (v - a) / (b - a))); return t * t * (3 - 2 * t); };
// A dark cloth over nose, mouth and chin: the face itself again, cut along smooth lines and lifted 3 mm, less at its edge. It is drawn over the white pixel like the helmet, so first person leaves it out too.
const TEPI = [(x, y) => 1.589 + 0.009 * Math.exp(-((x / 0.02) ** 2)) - 0.12 * Math.max(0, Math.abs(x) - 0.03) - y, (x, y, z) => y - 1.474 - 0.05 * (0.1 - z), (x, y, z) => z + 0.005]; // inside where all three are above 0: below the eyes, above the throat, in front of the ears
function topeng(L) {
  const kepalanya = (i) => { let w = 0; for (let j = 0; j < 4; j++) if (L.attributes.skinIndex.getComponent(i, j) === 5) w += L.attributes.skinWeight.getComponent(i, j); return w; }; // how much corner i goes with the head
  const { P, n } = acuan(L), A = L.attributes, I = L.index.array, N = arah(P, I, titik(P)), p = [], nor = [], ix = [], at = new Map(), tebal = [];
  for (let t = 0; t < I.length; t += 3) { const T = [I[t], I[t + 1], I[t + 2]]; if (!T.every((i) => P[i * 3 + 1] > 1.44 && kepalanya(i) > 0.5)) continue; let S = T.map((i) => [0, 1, 2, 3, 4, 5].map((j) => (j < 3 ? P[i * 3 + j] : N[i * 3 + j - 3])));
    for (const f of TEPI) { const o = []; for (let i = 0; i < S.length; i++) { const a = S[i], b = S[(i + 1) % S.length], fa = f(a[0], a[1], a[2]), fb = f(b[0], b[1], b[2]); if (fa >= 0) o.push(a); if (fa >= 0 !== fb >= 0) { const u = fa / (fa - fb); o.push(a.map((v, j) => v + (b[j] - v) * u)); } } S = o; } // cut along each line in turn
    const k = S.map((v) => { const key = v.slice(0, 3).map((q) => Math.round(q * 5e3)).join(); let i = at.get(key); if (i == null) { at.set(key, (i = tebal.length)); const d = Math.min(...TEPI.map((f) => f(v[0], v[1], v[2]))); tebal.push(0.0012 + 0.0016 * halus(0, 0.006, d)); p.push(v[0], v[1], v[2]); nor.push(v[3], v[4], v[5]); } return i; }); for (let i = 2; i < k.length; i++) ix.push(k[0], k[i - 1], k[i]); }
  const m = tebal.length; for (let i = 0; i < m; i++) { const l = Math.hypot(nor[i * 3], nor[i * 3 + 1], nor[i * 3 + 2]) || 1; for (let j = 0; j < 3; j++) { nor[i * 3 + j] /= l; p[i * 3 + j] += nor[i * 3 + j] * tebal[i]; } if (Math.abs(p[i * 3]) < 0.035 && p[i * 3 + 1] > 1.525 && p[i * 3 + 1] < 1.57) { nor[i * 3] = p[i * 3] * 12; nor[i * 3 + 1] = 0; nor[i * 3 + 2] = Math.sqrt(1 - nor[i * 3] ** 2); } } // flat light over the folds of the lips, which shone at a low angle
  const B = [[-0.034, 0.094], [-0.024, 0.111], [-0.012, 0.1185], [0, 0.121], [0.012, 0.1185], [0.024, 0.111], [0.034, 0.094]], b = B.length; for (const y of [1.53, 1.56]) for (const [x, z] of B) { p.push(x, y, z); nor.push(0, 0, 1); } for (let a = m; a < m + b - 1; a++) ix.push(a, a + 1, a + b, a + 1, a + b + 1, a + b); // behind the lips, which are a slit in the face
  const tutup = new Uint8Array(n); for (let i = 0; i < n; i++) tutup[i] = Math.min(...TEPI.map((f) => f(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]))) > 0.001 && kepalanya(i) > (P[i * 3 + 1] > 1.51 ? 0.5 : 0.9) ? 1 : 0; /* skin under the cloth: left out, or the lips would show through */
  return { tutup, n: m + 2 * b, ix, p, nor: nor.map((v) => Math.round(v * 127)), col: Array.from({ length: (m + 2 * b) * 4 }, (_, i) => (i % 4 === 3 ? 255 : 6)), rm: Array.from({ length: (m + 2 * b) * 2 }, (_, i) => (i % 2 ? 0 : 242)) };
}
function satukan(H, Q, id) { const o = { ...H, id, tutup: Q.tutup, n: H.n + Q.n, ix: [...H.ix, ...Q.ix.map((i) => i + H.n)] }; for (const k of ['p', 'nor', 'col', 'rm']) { const a = new H[k].constructor(H[k].length + Q[k].length); a.set(H[k]); a.set(Q[k], H[k].length); o[k] = a; } return o; }

// ---------- on the seated rider ----------
const putih = (uv, i) => Math.abs(uv.getX(i) - 0.25) < 1e-4 && Math.abs(uv.getY(i) - 0.75) < 1e-4; // the white pixel: helmet, hair and headscarf
// place, turn and size that take the points X to Y: [9 numbers of the turn, 3 of the place], size
function letakkan(X, Y, W) { const m = W.length, c = (Z) => { const a = [0, 0, 0]; for (let i = 0; i < m * 3; i++) a[i % 3] += Z[i] / m; let s = 0; for (let i = 0; i < m * 3; i++) s += (Z[i] - a[i % 3]) ** 2; return s; }, s = Math.sqrt(c(Y) / c(X)); return { T: cocokkan(X.map((v) => v * s), Y, W), s }; }
const cari5 = (g, H0) => { const uv = g.attributes.uv, lama = []; for (let i = 0; i < uv.count && lama.length < H0.n; i++) if (putih(uv, i)) lama.push(i); return lama; }; // the corners of the full face in g, in the order of H0: hair and scarf stand behind them in the list
// where the head of the seated rider g is, from his helmet: [place, turn and size for the base and for each shape]
export function letakHelm(g, H0, lama = cari5(g, H0)) {
  const X = [], W = [], cuplik = lama.filter((_, i) => i % 5 === 0), P = salin(g.attributes.position); cuplik.forEach((_, i) => { for (let j = 0; j < 3; j++) X.push(H0.p[i * 15 + j]); W.push(1); });
  return [null, ...g.morphAttributes.position].map((M) => { const d = M && salin(M), Y = []; for (const i of cuplik) for (let j = 0; j < 3; j++) Y.push(P[i * 3 + j] + (d ? d[i * 3 + j] : 0)); return letakkan(X, Y, W); });
}
// The rider g (a man, or a woman with her hair or scarf) with the helmet H instead of the full face H0: a new geometry with all shapes of g, kept with it. g itself is only read. leher: also close the nape (a headscarf does that itself).
export function helmDuduk(g, L, H, H0, leher) {
  const simpan = (g.userData.helm ||= {}); if (simpan[H.id]) return simpan[H.id]; const A = g.attributes, uv = A.uv, n = uv.count, lama = cari5(g, H0); if (lama.length < H0.n) return g; const TT = letakHelm(g, H0, lama);
  const buang = new Uint8Array(n), K = H.buka ? kepala(L) : { ix: [] }; for (const i of lama) buang[i] = 1; for (let i = 0; i < n; i++) if (milikInterkom(uv, i)) buang[i] = 1; if (H.buka) { const { cari } = acuan(L); for (let i = 0; i < n; i++) if (!putih(uv, i) && uv.getX(i) > 0.5 && uv.getY(i) < 0.5) { const s = TT[0].s, v = balik(TT[0].T, A.position.getX(i), A.position.getY(i), A.position.getZ(i)); if (!leher && v[1] > 1.43 * s && Math.hypot(v[0], v[2]) < 0.13 * s) { buang[i] = 2; continue; } /* the neck under a headscarf */ if (v[1] < 1.49 * s) continue; let best = 1, j = -1; cari(uv.getX(i), uv.getY(i), 0, 0.02, (q, d) => { if (d < best) { best = d; j = q; } }); if (j >= 0 && K.ada[j]) buang[i] = 2; } } // what is left of his head goes where the whole one comes
  const I = g.index.array, ix = [], ke = new Int32Array(n).fill(-1), asal = []; for (let t = 0; t < I.length; t += 3) { const a = buang[I[t]]; if (a && a === buang[I[t + 1]] && a === buang[I[t + 2]]) continue; for (let j = 0; j < 3; j++) { const i = I[t + j]; if (ke[i] < 0) { ke[i] = asal.length; asal.push(i); } ix.push(ke[i]); } }
  const n0 = asal.length, kpl = [], kk = new Map(); for (const i of H.ix) ix.push(i + n0); for (let t = 0; t < K.ix.length; t++) { const i = K.ix[t], t0 = t - (t % 3); if (H.tutup?.[K.ix[t0]] && H.tutup[K.ix[t0 + 1]] && H.tutup[K.ix[t0 + 2]]) continue; let j = kk.get(i); if (j == null) { kk.set(i, (j = kpl.length)); kpl.push(i); } ix.push(n0 + H.n + j); }
  const m1 = H.n + kpl.length, TK = leher && letakKepala(g, L); if (TK) { kk.clear(); for (const i of tengkuk(L)) { let j = kk.get(i); if (j == null) { kk.set(i, (j = kpl.length)); kpl.push(i); } ix.push(n0 + H.n + j); } } /* the nape goes with his own head, from corner m1 on */
  const m = H.n + kpl.length, LA = L.attributes, B = (k, i, j) => LA[k].getComponent(kpl[i - H.n], j); // the new corners: the helmet, then the head, then the nape
  const isi = { position: (i, j) => (i < H.n ? H.p[i * 3 + j] : B('position', i, j)), normal: (i, j) => (i < H.n ? H.nor[i * 3 + j] / 127 : B('normal', i, j)), uv: (i, j) => (i < H.n ? (j ? 0.75 : 0.25) : B('uv', i, j)), color: (i, j) => (i < H.n ? H.col[i * 4 + j] / 255 : B('color', i, j)), uv1: (i, j) => (i < H.n ? H.rm[i * 2 + j] / 255 : B('uv1', i, j)) };
  const MP = g.morphAttributes.position, MN = g.morphAttributes.normal;
  const o = new THREE.BufferGeometry(), x = new Float32Array(m * 3), y = new Float32Array(m * 3); for (let i = 0; i < m; i++) for (let j = 0; j < 3; j++) { x[i * 3 + j] = isi.position(i, j); y[i * 3 + j] = isi.normal(i, j); }
  const taruh = (e, arahnya, a, fn) => { const r = new Float32Array(m * 3); for (let i = 0; i < m; i++) { const { T, s: s0 } = (i < m1 ? TT : TK)[e], s = arahnya ? 1 : s0, v = fn(T, a[i * 3] * s, a[i * 3 + 1] * s, a[i * 3 + 2] * s); r[i * 3] = v[0]; r[i * 3 + 1] = v[1]; r[i * 3 + 2] = v[2]; } return r; }, x0 = taruh(0, false, x, maju), y0 = taruh(0, true, y, putar);
  for (const k in A) { const a = A[k], z = a.itemSize, C = a.isInterleavedBufferAttribute ? a.data.array.constructor : a.array.constructor, b = new THREE.BufferAttribute(new C((n0 + m) * z), z, a.normalized), f = k === 'position' ? (i, j) => x0[i * 3 + j] : k === 'normal' ? (i, j) => y0[i * 3 + j] : isi[k] || (() => 0) /* a mark the helmet knows nothing of (_lengan of siku.js): none on the helmet */; for (let i = 0; i < n0; i++) for (let j = 0; j < z; j++) b.setComponent(i, j, a.getComponent(asal[i], j)); for (let i = 0; i < m; i++) for (let j = 0; j < z; j++) b.setComponent(n0 + i, j, f(i, j)); o.setAttribute(k, b); } o.setIndex(ix);
  const sambung = (M, v, v0) => { const r = new Float32Array((n0 + m) * 3); for (let i = 0; i < n0; i++) for (let j = 0; j < 3; j++) r[i * 3 + j] = M.getComponent(asal[i], j); for (let i = 0; i < m * 3; i++) r[n0 * 3 + i] = v[i] - v0[i]; return new THREE.BufferAttribute(r, 3); };
  o.morphTargetsRelative = true; o.morphAttributes.position = MP.map((M, k) => sambung(M, taruh(k + 1, false, x, maju), x0)); if (MN) o.morphAttributes.normal = MN.map((M, k) => sambung(M, taruh(k + 1, true, y, putar), y0)); return (simpan[H.id] = o);
}
