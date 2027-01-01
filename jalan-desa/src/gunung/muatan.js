// The load of a job in career mode: a parcel box, a thermal food bag or a tied pair of cartons on the passenger seat, and a square courier backpack for the bikes with a saddle for one.
// Built in code, one mesh and one material for everything: every colour and roughness is in the corners (color, and uv1.x = roughness). Looks only: the bike rides the same with or without.
// main.js fits it: setMuatan(jenis) there keeps the choice, fitBox() asks pasangMuatan() for the mesh. No logo and no word on any of them.
// +z is forward, metres. A load stands on y = 0 (the top of its base plate) with its front edge at z = 0.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { grain, lay, shell } from './boks.js';
import { band, cord, soft } from './tas.js';
import { DUDUK } from './bonceng.js';
import { cocokkan, maju, putar, salin } from './wanita.js';
// w, h, l: the outer size; the colours are muted, a little darker than they should look (the picture grade makes them lighter)
export const MUATAN = {
  paket: { w: 0.5, h: 0.45, l: 0.5, badan: '#4a5456', tutup: '#9a6a4c', garis: '#bdb7a6' },
  makanan: { w: 0.45, h: 0.43, l: 0.45, badan: '#5f6a55', tutup: '#505a48', garis: '#b4b5a6' },
  oleh: { w: 0.47, h: 0.44, l: 0.42, badan: '#a98458', tutup: '#b8946a', garis: '#9c6a5e' },
};
const GELAP = '#1b1d1f', TALI = '#26282a', BESI = '#3a3d3f', LAKBAN = '#c6a878';

// ---------- parts ----------
// one look for all: corner colours, roughness per corner, the plastic grain of the luggage very faint
export function bahanRupa(key = 'rupa') { const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, normalMap: grain, normalScale: new THREE.Vector2(0.12, 0.12), envMapIntensity: 0.9 }); m.onBeforeCompile = (s) => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1; varying vec2 vKR;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvKR=uv1;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vKR;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vKR.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vKR.y;'); }; m.customProgramCacheKey = () => key; return m; }
const _c = new THREE.Color();
// a geometry ready to be merged: loose corners with position, normal, uv, color, uv1. teduh: the lower part darker by this much, as light falls on things that stand
export function warnai(g, col, kasar = 0.75, logam = 0, teduh = 0) { if (!g.attributes.uv || g.index) g = lay(g, 9); const n = g.attributes.position.count, C = new Float32Array(n * 3), R = new Float32Array(n * 2); _c.set(col); let y0 = 1e9, y1 = -1e9; if (teduh) for (let i = 0; i < n; i++) { const y = g.attributes.position.getY(i); y0 = Math.min(y0, y); y1 = Math.max(y1, y); } for (let i = 0; i < n; i++) { const k = teduh ? 1 - teduh * (1 - (g.attributes.position.getY(i) - y0) / (y1 - y0 || 1)) : 1; C[i * 3] = _c.r * k; C[i * 3 + 1] = _c.g * k; C[i * 3 + 2] = _c.b * k; R[i * 2] = kasar; R[i * 2 + 1] = logam; } const o = new THREE.BufferGeometry(); o.setAttribute('position', g.attributes.position); o.setAttribute('normal', g.attributes.normal); o.setAttribute('uv', g.attributes.uv); o.setAttribute('color', new THREE.BufferAttribute(C, 3)); o.setAttribute('uv1', new THREE.BufferAttribute(R, 2)); return o; }
export const gabung = (L) => mergeGeometries(L);
const V = (a, b, c) => new THREE.Vector3(a, b, c), kotak = (w, h, l, x, y, z) => new THREE.BoxGeometry(w, h, l).translate(x, y, z);
export const tabung = (P, r, n = 12, sisi = 6, tutup = false) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P.map((p) => (p.isVector3 ? p : V(...p))), tutup, 'catmullrom', 0.4), n, r, sisi, tutup);
// a flat ribbon of width `lebar` and thickness t along the points P = [[a, b], ...] in the plane across x (sumbu 'x': [x, y] at a fixed z) or across z ('z': [z, y] at a fixed x)
function pita(P, lebar, t, di, sumbu) { const L = []; for (let i = 0; i + 1 < P.length; i++) { const [a, b] = P[i], [c, d] = P[i + 1], n = Math.hypot(c - a, d - b), q = new THREE.BoxGeometry(n + t, t, lebar).rotateZ(Math.atan2(d - b, c - a)); if (sumbu === 'z') q.rotateY(-Math.PI / 2); q.translate(...(sumbu === 'z' ? [di, (b + d) / 2, (a + c) / 2] : [(a + c) / 2, (b + d) / 2, di])); L.push(q); } return L; }

const duaSisi = (g) => { const b = g.clone(), I = b.index.array.slice(), n = b.attributes.normal; for (let i = 0; i < I.length; i += 3) [I[i], I[i + 1]] = [I[i + 1], I[i]]; b.setIndex([...I]); for (let i = 0; i < n.count; i++) n.setXYZ(i, -n.getX(i), -n.getY(i), -n.getZ(i)); return [g, b]; }; // a ribbon seen from both sides

// ---------- the loads ---------- each returns the parts of one load, its middle at z = 0
const BENTUK = {
  // a hard box with a lid that overhangs, feet, a latch, a pale strip round the lid and two straps
  paket({ w, h, l, badan, tutup, garis }) {
    const L = [], t = h * 0.72; L.push(warnai(shell(w - 0.045, l - 0.045, 0.006, t, 0.06, -0.03, 0.012), badan, 0.62, 0, 0.25)); L.push(warnai(shell(w - 0.03, l - 0.03, t - 0.014, 0.02, 0.064, 0, 0.004), GELAP, 0.9)); // seam under the lid
    L.push(warnai(shell(w, l, t + 0.002, h - t, 0.072, 0.1, 0.02), tutup, 0.55)); L.push(warnai(shell(w + 0.004, l + 0.004, t + 0.012, 0.022, 0.074, 0, 0.004), garis, 0.5)); // lid and its strip
    L.push(warnai(shell(w * 0.66, l * 0.66, h - 0.006, 0.014, 0.05, 0.05, 0.005), tutup, 0.62)); // raised field on top
    L.push(warnai(kotak(0.075, 0.07, 0.02, 0, t, -l / 2 + 0.002), BESI, 0.4, 0.5)); for (const s of [-1, 1]) { L.push(warnai(kotak(0.1, 0.032, 0.012, s * 0.13, t * 0.42, -l / 2 + 0.018), '#7c2f2a', 0.35)); L.push(warnai(kotak(0.014, 0.05, 0.15, s * (w / 2 - 0.018), t * 0.72, 0), GELAP, 0.8)); } // latch, reflectors, handles
    for (const z of [-0.11, 0.11]) L.push(...sabuk(w, h, t, z, 0.026)); return L;
  },
  // a soft thermal bag: rounded, a flap over the rear side, a zip line round it, silver piping
  makanan({ w, h, l, badan, tutup, garis }) {
    const L = [], b = soft(w, h, l, 0.05); L.push(warnai(b.g, badan, 0.82, 0, 0.3)); L.push(warnai(cord(b, h * 0.86, 0.0045), garis, 0.35)); L.push(warnai(cord(b, h * 0.8, 0.003), GELAP, 0.6)); L.push(warnai(cord(b, h * 0.06, 0.006), GELAP, 0.8));
    { const f = soft(w * 0.72, h * 0.5, 0.03, 0.014); f.g.translate(0, h * 0.36, -l / 2 - 0.012); L.push(warnai(f.g, tutup, 0.85)); L.push(warnai(kotak(w * 0.6, 0.014, 0.006, 0, h * 0.44, -l / 2 - 0.029), garis, 0.35)); } // the flap with a reflecting line
    { const p = soft(w * 0.52, h * 0.24, 0.028, 0.012); p.g.translate(0, h * 0.06, -l / 2 - 0.008); L.push(warnai(p.g, tutup, 0.85)); } for (const s of [-1, 1]) L.push(warnai(tabung([[s * (w / 2 + 0.004), h * 0.62, -0.08], [s * (w / 2 + 0.03), h * 0.5, -0.05], [s * (w / 2 + 0.03), h * 0.5, 0.05], [s * (w / 2 + 0.004), h * 0.62, 0.08]], 0.009, 14), TALI, 0.8));
    L.push(warnai(tabung([[-0.07, h + 0.004, 0], [-0.055, h + 0.034, 0], [0.055, h + 0.034, 0], [0.07, h + 0.004, 0]], 0.009, 14), TALI, 0.8)); for (const z of [-0.11, 0.11]) L.push(...duaSisi(band(b, z, 0.026)).map((g) => warnai(g, TALI, 0.75))); return L;
  },
  // two cartons, the smaller on the larger, closed with tape and tied crosswise with raffia, a bow on top
  oleh({ w, h, l, badan, tutup, garis }) {
    const L = [], h1 = h * 0.6, h2 = h - h1, w2 = w * 0.84, l2 = l * 0.82, miring = 0.07, dus = (a, b, c) => { const g = new THREE.BoxGeometry(a, b, c, 4, 4, 4), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const k = (1 - Math.min(1, (2 * Math.abs(p.getY(i))) / b)) * 0.006; p.setX(i, p.getX(i) * (1 + k * 2)); p.setZ(i, p.getZ(i) * (1 + k * 1.5)); } g.computeVertexNormals(); return g; }; // the sides bulge a little
    L.push(warnai(dus(w, h1, l).translate(0, h1 / 2, 0), badan, 0.95, 0, 0.3)); L.push(warnai(kotak(0.055, 0.002, l + 0.002, 0, h1, 0), LAKBAN, 0.4)); for (const s of [-1, 1]) L.push(warnai(kotak(0.055, 0.075, 0.002, 0, h1 - 0.037, s * (l / 2 + 0.002)), LAKBAN, 0.4)); // tape
    L.push(warnai(dus(w2, h2, l2).rotateY(miring).translate(0.01, h1 + h2 / 2, 0.005), tutup, 0.95, 0, 0.16)); for (const s of [-1, 1]) L.push(warnai(kotak(w2 * 0.995, 0.003, 0.003, 0, h, s * 0.001).rotateY(miring).translate(0.01, 0, 0.005), '#5e482e', 1)); // the line between the flaps
    const r = 0.006, tali = (a1, b2, sb, di) => pita([[-a1, 0], [-a1, h1], [-b2, h1 + 0.012], [-b2, h], [b2, h], [b2, h1 + 0.012], [a1, h1], [a1, 0]], 0.014, r, di, sb).map((g) => warnai(g, garis, 0.5)); for (const d of [-0.006, 0.012]) L.push(...tali(w / 2 + 0.008, w2 / 2 + 0.016, 'x', d)); L.push(...tali(l / 2 + 0.008, l2 / 2 + 0.014, 'z', 0.01));
    for (const s of [-1, 1]) { L.push(warnai(tabung([[0.01, h + 0.006, 0], [0.01 + s * 0.045, h + 0.034, 0.014], [0.01 + s * 0.078, h + 0.016, 0.02], [0.01 + s * 0.04, h + 0.008, 0.008], [0.01, h + 0.006, 0]], 0.0045, 18, 5), garis, 0.5)); L.push(warnai(tabung([[0.01, h + 0.008, 0], [0.01 + s * 0.03, h + 0.012, -0.03], [0.01 + s * 0.062, h + 0.007, -0.062]], 0.0045, 8, 5), garis, 0.5)); } return L;
  },
};
// strap of a hard box: up one side, over the lid, down the other, with a buckle
function sabuk(w, h, t, z, lebar) { const a = w / 2, L = pita([[-a + 0.018, 0], [-a + 0.014, t - 0.01], [-a - 0.005, t + 0.004], [-a - 0.003, t + 0.05], [-a + 0.03, h + 0.004], [-a + 0.07, h + 0.014], [a - 0.07, h + 0.014], [a - 0.03, h + 0.004], [a + 0.003, t + 0.05], [a + 0.005, t + 0.004], [a - 0.014, t - 0.01], [a - 0.018, 0]], lebar, 0.005, z, 'x').map((g) => warnai(g, TALI, 0.75)); L.push(warnai(kotak(0.05, 0.012, 0.04, a * 0.55, h + 0.02, z), GELAP, 0.45)); return L; }

const BADAN = {}, badan = (j) => (BADAN[j] ||= gabung(BENTUK[j](MUATAN[j])));
let bahan = null; const bahanku = () => { if (!bahan) { bahan = bahanRupa('muatan'); bahan.defines = { ...bahan.defines, SHARP: 1 }; } return bahan; }; // SHARP: what main.js (tajam) gives everything on the bike; set here it needs no second shader
export const contoh = (m) => Object.assign(new THREE.Mesh(warnai(new THREE.BoxGeometry(), '#fff'), m), { receiveShadow: true, castShadow: true }), contohMuatan = () => contoh(bahanku()); // a small thing with that material, to make its shader ahead of time
// ---------- on the seat ----------
// height of the bike within 16 cm of its middle, by distance along it in steps of 2 cm, from corners and middles of the faces: one pass over the model, where rays took half a second
const PUNCAK = new WeakMap(); function puncak(g) {
  let T = PUNCAK.get(g); if (!T) { PUNCAK.set(g, (T = new Map())); const p = g.attributes.position, I = g.index.array, c = (x, y, z) => { if (Math.abs(x) > 0.16) return; const k = Math.round(z * 50); if (!(T.get(k) > y)) T.set(k, y); }; for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], d = I[i + 2], z = p.getZ(a); if (z > 0) continue; c(p.getX(a), p.getY(a), z); c((p.getX(a) + p.getX(b) + p.getX(d)) / 3, (p.getY(a) + p.getY(b) + p.getY(d)) / 3, (z + p.getZ(b) + p.getZ(d)) / 3); for (const [u, v] of [[a, b], [b, d], [d, a]]) c((p.getX(u) + p.getX(v)) / 2, (p.getY(u) + p.getY(v)) / 2, (p.getZ(u) + p.getZ(v)) / 2); } }
  return (z) => T.get(Math.round(z * 50)) ?? 0;
}
const RAK = { kurir: { jok: [0.6, -0.72] } }, dudukan = (k) => DUDUK[k] || RAK[k]; // a scooter with a saddle for one but a carrier behind it: the load stands there
// back of the seated rider g between the heights a and b, over the shapes he takes while the load is right behind him: at rest, leaning to either side, braking, foot down
function punggung(g, a, b) { const p = g.attributes.position, M = g.morphAttributes.position || [], S = [null, M[0], M[1], M[3], M[4]].filter((m) => m !== undefined); let z = 9; for (let i = 0; i < p.count; i++) for (const m of S) { const x = p.getX(i) + (m ? m.getX(i) : 0), y = p.getY(i) + (m ? m.getY(i) : 0); if (Math.abs(x) < 0.24 && y > a && y < b) z = Math.min(z, p.getZ(i) + (m ? m.getZ(i) : 0)); } return z; }
// Where a load stands on bike k: { y: top of the base plate, z: its front edge, s: size, top: [[z, height of the bike there], ...] }. sepeda, orang: the geometries of bike and rider. Kept per bike and load
const TEMPAT = new Map();
export function tempatMuatan(k, jenis, sepeda, orang) {
  const key = k + jenis; if (TEMPAT.has(key)) return TEMPAT.get(key); const T = dudukan(k); if (!T) return null; const { l, h } = MUATAN[jenis], atas = puncak(sepeda); if (!sepeda.boundingBox) sepeda.computeBoundingBox();
  const ekor = sepeda.boundingBox.min.z, belakang = punggung(orang, T.jok[0] + 0.02, T.jok[0] + h) - 0.045, z = Math.min(belakang, T.jok[1] + 0.3), lewat = ekor - 0.2, s = Math.min(1, Math.max(0.8, (z - lewat) / l)), L = []; // at most 20 cm past the end of the bike, then it gets smaller
  for (let q = z - 0.03; q > z - l * s + 0.02; q -= 0.04) { L.push([q, Math.max(atas(q - 0.01), atas(q + 0.01))]); } const ada = L.filter(([, y]) => y > T.jok[0] - 0.16), y = Math.max(T.jok[0] - 0.02, ...ada.map(([, y]) => y)) + 0.022;
  const o = { y, z, s, top: L, belakang, ekor, jok: T.jok[0] }; TEMPAT.set(key, o); return o;
}
// the whole load for bike k as one mesh, in the space of the bike; userData.kotak: its box without plate and stays (main.js lets it hide the glow of the rear lamp)
export function pasangMuatan(k, jenis, sepeda, orang) {
  const o = tempatMuatan(k, jenis, sepeda, orang); if (!o) return null; const { w, h, l } = MUATAN[jenis], { s, y, z } = o, D = l * s, mid = z - D / 2, g = badan(jenis).clone().scale(s, s, s).translate(0, y, mid), L = [g], rel = 0.1 * s;
  L.push(warnai(shell(w * s * 0.72, D * 0.86, -0.016, 0.016, 0.03, 0, 0.003).translate(0, y, mid), GELAP, 0.7)); for (const x of [-1, 1]) L.push(warnai(tabung([[x * rel, y - 0.022, z - 0.02], [x * rel, y - 0.022, mid], [x * rel, y - 0.022, z - D + 0.03]], 0.008, 2), BESI, 0.4, 0.6)); // base plate and the two bars of the rack
  for (const f of [0.1, 0.5, 0.9]) { const q = z - D * f, t = o.top.reduce((a, b) => (Math.abs(b[0] - q) < Math.abs(a[0] - q) ? b : a))[1], d = y - 0.02 - t; if (t > o.jok - 0.16 && q > o.ekor + 0.06 && d > 0.015 && d < 0.4) for (const x of [-1, 1]) L.push(warnai(tabung([[x * rel, y - 0.02, q], [x * rel * 0.9, y - 0.02 - d * 0.5, q], [x * rel * 0.75, t - 0.012, q]], 0.0075, 3), BESI, 0.4, 0.6)); } // stays down to the seat and the tail
  for (const f of [-0.11, 0.11]) for (const x of [-1, 1]) L.push(...pita([[x * (w / 2 - 0.018) * s, y + 0.004], [x * w * s * 0.36, y - 0.02], [x * 0.125, y - 0.09]], 0.024, 0.005, mid + f * s, 'x').map((q) => warnai(q, TALI, 0.75))); // the ends of the straps, hooked under the seat
  const q = new THREE.Mesh(gabung(L), bahanku()); q.castShadow = q.receiveShadow = true; q.frustumCulled = false; q.userData.kotak = new THREE.Box3(V((-w / 2) * s, y, z - D), V((w / 2) * s, y + h * s, z)); return q;
}

// ---------- on the back ---------- for a bike with a saddle for one
// The rider has no skeleton: where his back is in each shape is found from the corners of his back (one rigid fit per shape), and the bag gets the same shapes, moved as one piece. It shares the strengths of the rider's shapes, so nothing is worked out while riding.
const TAS = {}; export const RANSEL = { w: 0.37, h: 0.4, l: 0.27 };
function tasnya(j) { return (TAS[j] ||= (() => { const c = MUATAN[j], { w, h, l } = RANSEL, L = [], b = soft(w, h, l, 0.04); L.push(warnai(b.g, c.badan, 0.82, 0, 0.25)); L.push(warnai(cord(b, h * 0.9, 0.0042), c.garis, 0.35)); L.push(warnai(cord(b, h * 0.84, 0.003), GELAP, 0.6));
  { const f = soft(w * 0.8, h * 0.56, 0.026, 0.012); f.g.translate(0, h * 0.3, -l / 2 - 0.008); L.push(warnai(f.g, c.tutup, 0.82)); L.push(warnai(kotak(w * 0.62, 0.016, 0.006, 0, h * 0.42, -l / 2 - 0.023), c.garis, 0.35)); } for (const s of [-1, 1]) { const q = soft(0.02, h * 0.42, l * 0.6, 0.009); q.g.translate(s * (w / 2 + 0.012), h * 0.12, 0); L.push(warnai(q.g, c.tutup, 0.82)); const z = l / 2; L.push(warnai(tabung([[s * 0.1, h - 0.05, z - 0.01], [s * 0.118, h + 0.012, z + 0.05], [s * 0.13, h - 0.005, z + 0.125], [s * 0.135, h - 0.1, z + 0.2], [s * 0.14, h - 0.22, z + 0.19], [s * 0.15, 0.1, z + 0.1], [s * 0.13, 0.05, z - 0.01]], 0.014, 26), TALI, 0.8)); } // side pockets; the straps over the shoulders
  L.push(warnai(tabung([[-0.05, h + 0.002, 0.07], [-0.04, h + 0.026, 0.07], [0.04, h + 0.026, 0.07], [0.05, h + 0.002, 0.07]], 0.008, 12), TALI, 0.8)); return gabung(L).translate(0, 0, -l / 2); })()); } // its front face at z = 0
const RANGKA = new WeakMap(); // geometry of a rider -> the fit of his back
function punggungnya(g, kepala) { // kepala: { y } the middle of the head at rest
  if (RANGKA.has(g)) return RANGKA.get(g); const p = salin(g.attributes.position), n = p.length / 3, y1 = kepala.y - 0.2, y0 = y1 - 0.42, B = []; // the strip of the back between belt and shoulders: the rearmost corner of each centimetre of height in three columns
  for (const [a, b] of [[-0.14, -0.05], [-0.05, 0.05], [0.05, 0.14]]) { const R = new Map(); for (let i = 0; i < n; i++) { const x = p[i * 3], y = p[i * 3 + 1]; if (x < a || x > b || y < y0 || y > y1) continue; const q = Math.round(y * 60), j = R.get(q); if (j === undefined || p[i * 3 + 2] < p[j * 3 + 2]) R.set(q, i); } B.push(...R.values()); }
  let sy = 0, sz = 0, syy = 0, syz = 0; for (const i of B) { sy += p[i * 3 + 1]; sz += p[i * 3 + 2]; } sy /= B.length; sz /= B.length; for (const i of B) { const y = p[i * 3 + 1] - sy; syy += y * y; syz += y * (p[i * 3 + 2] - sz); } const k = syz / syy; let d = 0; for (const i of B) d = Math.min(d, p[i * 3 + 2] - (sz + k * (p[i * 3 + 1] - sy))); // z = sz + k (y - sy): the line of the back, moved out to its rearmost point
  const X = [], W = []; for (const i of B) { X.push(p[i * 3], p[i * 3 + 1], p[i * 3 + 2]); W.push(1); } const T = (g.morphAttributes.position || []).map((M) => { const Y = []; for (const i of B) Y.push(p[i * 3] + M.getX(i), p[i * 3 + 1] + M.getY(i), p[i * 3 + 2] + M.getZ(i)); return cocokkan(X, Y, W); });
  const o = { miring: Math.atan(k), y: y1, z: sz + k * (y1 - sy) + d, T }; RANGKA.set(g, o); return o;
}
// the backpack for the rider mesh `orang`; kepala: mata() of his geometry (kokpit.js). bungkus: lets main.js add what hides it in first person to the material
let bahanTas = null; const kainTas = (bungkus) => { if (!bahanTas) { bahanTas = bungkus(bahanRupa('ransel')); bahanTas.defines = { ...bahanTas.defines, SHARP: 1 }; } return bahanTas; };
export function contohRansel(bungkus, n) { const m = contoh(kainTas(bungkus)), g = m.geometry; g.morphTargetsRelative = true; for (const k of ['position', 'normal']) g.morphAttributes[k] = Array.from({ length: n }, () => g.attributes[k]); m.updateMorphTargets(); return m; } // n: how many shapes the rider has
export function pasangRansel(jenis, orang, geo, kepala, bungkus) {
  const R = punggungnya(geo, kepala), c = Math.cos(R.miring), s = Math.sin(R.miring), { h } = RANSEL, g = tasnya(jenis).clone(), p = g.attributes.position, n = g.attributes.normal; g.rotateX(R.miring); g.translate(0, R.y - h * c - 0.01, R.z - h * s - 0.026); // the jacket lies over the rider: 26 mm of room
  const A = p.count, morf = R.T.map((T) => { const a = new Float32Array(A * 3), b = new Float32Array(A * 3); for (let i = 0; i < A; i++) { const x = p.getX(i), y = p.getY(i), z = p.getZ(i), q = maju(T, x, y, z), u = n.getX(i), v = n.getY(i), w = n.getZ(i), r = putar(T, u, v, w); a.set([q[0] - x, q[1] - y, q[2] - z], i * 3); b.set([r[0] - u, r[1] - v, r[2] - w], i * 3); } return [new THREE.BufferAttribute(a, 3), new THREE.BufferAttribute(b, 3)]; });
  g.morphTargetsRelative = true; g.morphAttributes.position = morf.map((q) => q[0]); g.morphAttributes.normal = morf.map((q) => q[1]); const q = new THREE.Mesh(g, kainTas(bungkus)); q.morphTargetInfluences = orang.morphTargetInfluences; /* the same list, not a copy */ q.castShadow = q.receiveShadow = true; q.frustumCulled = false; return q;
}
