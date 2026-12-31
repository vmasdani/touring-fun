// Time of day and rain, in the way of the old GTA games: a clock, and one table per kind of weather with a row of values for every key hour. Each picture blends the two
// rows around the present hour, and blends clear, cloudy and rainy by two numbers that move slowly. Nothing switches, so nothing jumps.
// A fixed sky from the menu is one single row that does not move; changing the choice blends from the present values to the new ones.
// While the rider is online, hour and weather are not counted here: they come from cuaca.js, the same for every rider (daring(), bareng()), and the choice of the menu waits until the rider is offline again.
import * as THREE from 'three';
import { WEATHER, shared } from '../world.js';
import { vegU } from '../veg.js';
import { uCl, CLOUDS, aces, hazeSun } from '../awan.js';
import { CITY0, siteAt } from './terrain.js';
import { night } from './city.js';
import { GRADE } from './pasca.js';
import { Langit, LAPIS, NL } from './langit.js';
import { HUJAN, SEHARI, MALAM, LAJU, cepat, mul, NAMA_ZONA, zonaDari, jamBersama, cuacaBersama } from './cuaca.js';
import { kini } from './serempak.js';
const NAMA = Object.keys(LAPIS), clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export { HUJAN, SEHARI, MALAM }; // all numbers of the clock and the rain are in cuaca.js
// ---------- the tables ---------- lapis: layers of the sky; sun, sc: strength and colour of the sun, or of the moon in the dark; fog, haze: density and colour (none: from the sky); exp: brightness of the picture
// a layer's weight may be three numbers, its strength in red, green and blue: so the glow around the sun can be orange while the rest of the sky stays blue
// lamp: vehicle lamps, night: how dark, pju: street lamps, jen: lit windows, mist: clearness of the far mountains, cl: cloud shadows, vs: light through leaves
const BIRU = { biru: 1 }, MLM = { malam: [0.69, 0.82, 1] }, PUTIH = [1, 1, 1], BULAN = [0.58, 0.75, 1], HM = [0.35, 0.49, 0.86], JB = [0.5, 0.79, 1.32]; // MLM: deep blue night, JB: colour of the clear sky in the blue hour
const emas = (w, m = 0) => [w * (1.18 + m), w * (0.88 - m), w * (0.58 - m)], biru = (w, q = JB) => q.map((v) => v * w); // the sunset photo in orange (m: redder), the clear sky in blue
const CERAH = [
  [0, { lapis: MLM, sun: 1.9, sc: BULAN, haze: HM, fog: 0.0015, exp: 0.24, lamp: 1, night: 1, pju: 1, jen: 0.6, mist: 0.5, cl: 0.3, g: 'malam' }],
  [4.4, { lapis: MLM, sun: 1.4, sc: BULAN, haze: HM, fog: 0.0016, exp: 0.24, lamp: 1, night: 1, pju: 1, jen: 0.5, mist: 0.5, cl: 0.3, g: 'malam' }],
  [5.1, { lapis: { malam: biru(0.4), biru: biru(0.35), timur: emas(0.25) }, sun: 0, sc: BULAN, haze: [0.4, 0.48, 0.74], fog: 0.0018, exp: 0.36, lamp: 1, night: 0.95, pju: 1, jen: 0.6, mist: 0.6, cl: 0.3, g: 'biru' }],
  [5.65, { lapis: { timur: emas(0.68, 0.03), biru: biru(0.32) }, sun: 0, sc: [1, 0.36, 0.12], haze: [0.6, 0.44, 0.42], fog: 0.0019, exp: 0.57, lamp: 0.92, night: 0.55, pju: 0.72, jen: 0.5, mist: 0.8, cl: 0.4, vs: 1.9, g: 'senja' }],
  [6, { lapis: { timur: emas(0.7), biru: biru(0.3, [0.7, 0.9, 1.3]) }, sun: 3.2, sc: [1, 0.46, 0.17], haze: [0.78, 0.5, 0.36], fog: 0.0019, exp: 0.66, lamp: 0.72, night: 0.3, pju: 0.35, jen: 0.33, mist: 0.85, cl: 0.4, vs: 1.5, g: 'emas' }],
  [6.4, { lapis: { timur: emas(0.55), biru: biru(0.45, [0.8, 0.95, 1.2]) }, sun: 4.4, sc: [1, 0.56, 0.26], haze: [0.8, 0.58, 0.42], fog: 0.0018, exp: 0.76, lamp: 0.47, night: 0.1, pju: 0, jen: 0.13, mist: 0.9, cl: 0.45, vs: 1.35, g: 'emas' }],
  [7.2, { lapis: { timur: emas(0.18), biru: biru(0.82, [0.95, 1, 1.07]) }, sun: 3.6, sc: [1, 0.73, 0.46], fog: 0.0015, exp: 0.94, lamp: 0.22, night: 0, pju: 0, jen: 0, cl: 0.6, vs: 1.15, g: 'emas' }],
  [8.2, { lapis: BIRU, sun: 2.8, sc: [1, 0.86, 0.68], fog: 0.0013, exp: 1.03, lamp: 0.2, cl: 0.7, vs: 1.05, g: 'cerah' }],
  [9, { lapis: BIRU, sun: 2.5, sc: [1, 0.91, 0.77], fog: 0.0012, exp: 1.06, lamp: 0.2, cl: 0.72, g: 'cerah' }],
  [12, { lapis: BIRU, sun: 2.7, sc: [1, 0.95, 0.85], fog: 0.0012, exp: 1.08, lamp: 0.2, cl: 0.72, g: 'cerah' }],
  [15.3, { lapis: BIRU, sun: 2.6, sc: [1, 0.89, 0.72], fog: 0.0012, exp: 1.05, lamp: 0.2, cl: 0.72, g: 'cerah' }],
  [16.3, { lapis: { biru: biru(0.92, [0.92, 0.99, 1.08]), barat: emas(0.08) }, sun: 3.2, sc: [1, 0.77, 0.5], fog: 0.0013, exp: 0.98, lamp: 0.2, cl: 0.65, vs: 1.15, g: 'cerah' }],
  [17, { lapis: { biru: biru(0.62, [0.8, 0.97, 1.2]), barat: emas(0.38) }, sun: 4.6, sc: [1, 0.64, 0.34], haze: [0.82, 0.62, 0.46], fog: 0.0015, exp: 0.85, lamp: 0.32, night: 0, pju: 0, jen: 0.06, mist: 0.95, cl: 0.5, vs: 1.25, g: 'emas' }],
  [17.5, { lapis: { biru: biru(0.42, [0.62, 0.92, 1.3]), barat: emas(0.58) }, sun: 5.2, sc: [1, 0.53, 0.24], haze: [0.8, 0.5, 0.33], fog: 0.0017, exp: 0.74, lamp: 0.5, night: 0.1, pju: 0, jen: 0.2, mist: 0.9, cl: 0.45, vs: 1.35, g: 'emas' }],
  [17.85, { lapis: { biru: biru(0.38), barat: emas(0.62, 0.02) }, sun: 4, sc: [1, 0.41, 0.15], haze: [0.7, 0.4, 0.3], fog: 0.0018, exp: 0.62, lamp: 0.85, night: 0.42, pju: 0.38, jen: 0.52, mist: 0.82, cl: 0.4, vs: 1.5, g: 'emas' }],
  [18.15, { lapis: { biru: biru(0.42), barat: emas(0.58, 0.06) }, sun: 0, sc: [1, 0.35, 0.12], haze: [0.5, 0.38, 0.42], fog: 0.0018, exp: 0.53, lamp: 1, night: 0.67, pju: 0.75, jen: 0.77, mist: 0.75, cl: 0.35, vs: 1.6, g: 'senja' }],
  [18.6, { lapis: { biru: biru(0.54), barat: emas(0.26, 0.05), malam: biru(0.2) }, sun: 0, sc: BULAN, haze: [0.35, 0.44, 0.72], fog: 0.0017, exp: 0.4, lamp: 1, night: 0.88, pju: 1, jen: 0.95, mist: 0.65, cl: 0.3, g: 'biru' }],
  [19.1, { lapis: { biru: biru(0.18), malam: [0.56, 0.68, 0.88] }, sun: 0.7, sc: BULAN, haze: [0.33, 0.48, 0.88], fog: 0.0016, exp: 0.29, lamp: 1, night: 0.97, pju: 1, jen: 1, mist: 0.55, cl: 0.3, g: 'biru' }],
  [19.8, { lapis: MLM, sun: 1.8, sc: BULAN, haze: HM, fog: 0.0015, exp: 0.24, lamp: 1, night: 1, pju: 1, jen: 1, mist: 0.5, cl: 0.3, g: 'malam' }],
  [22, { lapis: MLM, sun: 1.9, sc: BULAN, haze: HM, fog: 0.0015, exp: 0.24, lamp: 1, night: 1, pju: 1, jen: 1, mist: 0.5, cl: 0.3, g: 'malam' }],
];
// clouds: grey, flat light. L = 'malam': brightness counted from the night sky, so that lit signs keep their strength
const AWAN = { mendung: 1 }, GM = [0.54, 0.72, 1.08], HMG = [0.35, 0.5, 0.8];
const MENDUNG = [
  [0, { lapis: AWAN, tint: GM, L: 'malam', sun: 0.35, sc: BULAN, haze: HMG, fog: 0.002, exp: 0.2, lamp: 1, night: 1, pju: 1, jen: 0.6, mist: 0.4, cl: 0, g: 'malam' }],
  [4.6, { lapis: AWAN, tint: GM, L: 'malam', sun: 0.2, sc: BULAN, haze: HMG, fog: 0.0022, exp: 0.2, lamp: 1, night: 1, pju: 1, jen: 0.5, mist: 0.4, cl: 0, g: 'malam' }],
  [5.2, { lapis: AWAN, tint: [0.72, 0.84, 1.18], sun: 0, sc: PUTIH, fog: 0.0024, exp: 0.32, lamp: 1, night: 0.88, pju: 0.98, jen: 0.5, mist: 0.55, cl: 0, g: 'biru' }],
  [5.8, { lapis: AWAN, tint: [0.96, 0.9, 1.04], sun: 0, sc: PUTIH, fog: 0.0024, exp: 0.56, lamp: 1, night: 0.6, pju: 0.8, jen: 0.5, mist: 0.7, cl: 0, g: 'mendung' }],
  [6.5, { lapis: AWAN, tint: [1.03, 0.97, 0.95], sun: 0.45, sc: [1, 0.85, 0.7], fog: 0.0024, exp: 0.88, lamp: 0.7, night: 0.1, pju: 0, jen: 0.3, mist: 0.9, cl: 0.1, g: 'mendung' }],
  [8, { lapis: AWAN, sun: 0.5, sc: PUTIH, fog: 0.0021, exp: 1.1, lamp: 0.35, cl: 0.18, g: 'mendung' }],
  [15.5, { lapis: AWAN, sun: 0.55, sc: PUTIH, fog: 0.0021, exp: 1.12, lamp: 0.4, cl: 0.18, g: 'mendung' }],
  [17.2, { lapis: AWAN, tint: [1.06, 0.96, 0.88], sun: 0.7, sc: [1, 0.76, 0.52], fog: 0.0023, exp: 0.88, lamp: 0.7, night: 0.1, pju: 0, jen: 0.3, mist: 0.8, cl: 0.1, g: 'mendung' }],
  [17.85, { lapis: AWAN, tint: [1.12, 0.86, 0.8], sun: 0.4, sc: [1, 0.6, 0.36], fog: 0.0024, exp: 0.6, lamp: 0.95, night: 0.55, pju: 0.6, jen: 0.7, mist: 0.65, cl: 0, g: 'senja' }],
  [18.2, { lapis: AWAN, tint: [0.92, 0.8, 0.96], sun: 0, sc: [1, 0.6, 0.4], fog: 0.0024, exp: 0.44, lamp: 1, night: 0.8, pju: 0.95, jen: 0.95, mist: 0.55, cl: 0, g: 'senja' }],
  [18.6, { lapis: AWAN, tint: [0.62, 0.76, 1.16], sun: 0, sc: BULAN, fog: 0.0022, exp: 0.32, lamp: 1, night: 0.93, pju: 1, jen: 1, mist: 0.48, cl: 0, g: 'biru' }],
  [19.3, { lapis: AWAN, tint: GM, L: 'malam', sun: 0.25, sc: BULAN, haze: HMG, fog: 0.002, exp: 0.21, lamp: 1, night: 1, pju: 1, jen: 1, mist: 0.4, cl: 0, g: 'malam' }],
  [22, { lapis: AWAN, tint: GM, L: 'malam', sun: 0.35, sc: BULAN, haze: HMG, fog: 0.002, exp: 0.2, lamp: 1, night: 1, pju: 1, jen: 1, mist: 0.4, cl: 0, g: 'malam' }],
];
// rain is the cloudy table, darker and with thicker air
const DERAS = MENDUNG.map(([h, r]) => { const n = r.night || 0; return [h, { ...r, sun: r.sun * 0.4, fog: 0.0044 - 0.0014 * n, exp: r.exp * (0.86 + 0.06 * n), lamp: Math.max(0.85, r.lamp), jen: Math.max(0.35, r.jen || 0), mist: 0.4, cl: 0, g: n > 0.5 ? r.g : 'hujan' }]; });
// ---------- a row as plain numbers ---------- place of each value in the array
const G = 0, AVG = NL * 3, FOG = AVG + 3, SC = FOG + 3, SUN = SC + 3, DEN = SUN + 1, EXP = DEN + 1, LN = EXP + 1, LAMP = LN + 1, NIGHT = LAMP + 1, PJU = NIGHT + 1, JEN = PJU + 1, MIST = JEN + 1, CL = MIST + 1, VS = CL + 1, WET = VS + 1, RAIN = WET + 1, WAR = RAIN + 1, CAK = WAR + 1, BLN = CAK + 1, GR = BLN + 1, N = GR + 15;
const campur = (o, a, b, t) => { for (let i = 0; i < N; i++) o[i] = a[i] + (b[i] - a[i]) * t; return o; };
// strength of one street lamp, p = how far the lamps have come on (0..1): each has its own moment, so they come on one after another
export function pijar(i, p) { if (p >= 1) return 1; if (p <= 0) return 0; const a = (i.ta ??= Math.abs(Math.sin(i.p.x * 12.9898 + i.p.z * 78.233) * 43758.5453) % 1); return clamp((p * 1.12 - a) / 0.12, 0, 1); }

export class Waktu {
  // opt: the choices of the menu (opt.sky), store: where they are kept
  constructor(world, opt, store) {
    Object.assign(this, { world, opt, store, langit: new Langit(world.scene, world.r), jam: store.get('jam', 6.5), speed: 1, mode: null, awan: 0, hujan: 0, basah: 0, kabut: 0, bukit: 0, acara: null, simpan: 0, k: 1, bersama: false, daerah: null, zona: 0, B: {}, C: {} }); // bersama: online, the hour and the weather are everybody's
    this.v = new Float64Array(N); this.a = new Float64Array(N); this.b = new Float64Array(N); this.c = new Float64Array(N); this.t = new Float64Array(N); this.dari = new Float64Array(N); this.sun = new THREE.Vector3(0, 1, 0); this.dir = new THREE.Vector3(0, 1, 0); this.dariDir = new THREE.Vector3(0, 1, 0);
    this.W = world.weather = { night: 0, lamp: 0.2, wet: 0, rain: 0, mist: 0, pju: 0, jendela: 0, warung: 0 }; this.el = document.getElementById('jam'); addEventListener('pagehide', () => this.catat());
  }
  catat() { if (this.mode === 'jalan' && !this.bersama) this.store.set('jam', +this.jam.toFixed(3)); }
  // one row of a table as numbers; the sky layers are measured against their own brightness, so that a dark and a bright picture mix evenly
  baris(r) {
    const o = new Float64Array(N), I = this.langit.info, t = r.tint || PUTIH; let hz = [0, 0, 0], ln = 0;
    for (const k in r.lapis) { const W = [r.lapis[k]].flat(), w = [0, 1, 2].map((j) => W[j] ?? W[0]), i = NAMA.indexOf(k), q = I[k]; ln += ((w[0] + w[1] + w[2]) / 3) * Math.log(q.L); for (let j = 0; j < 3; j++) { o[G + i * 3 + j] = (w[j] * t[j]) / q.L; o[AVG + j] += w[j] * t[j] * q.avg[j]; hz[j] += w[j] * t[j] * q.hz[j] * 0.92; } }
    const f = r.haze || hz, g = GRADE[r.g] || GRADE.mendung; for (let j = 0; j < 3; j++) { o[FOG + j] = f[j]; o[SC + j] = r.sc[j]; }
    for (const [i, x] of [[SUN, r.sun], [DEN, r.fog], [EXP, r.exp], [LN, r.L ? Math.log(I[r.L].L) : ln], [LAMP, r.lamp], [NIGHT, r.night || 0], [PJU, r.pju || 0], [JEN, r.jen || 0], [MIST, r.mist ?? 1], [CL, r.cl], [VS, r.vs ?? 1], [WET, r.wet || 0], [RAIN, r.rain || 0], [WAR, r.war ?? Math.max(r.pju || 0, 0)], [BLN, this.langit.sh.malam]]) o[i] = x; [g.th, g.k, ...g.tint, g.sat, g.con, g.vig, ...g.gelap, ...g.terang, g.batas].forEach((x, i) => { o[GR + i] = x; }); return o;
  }
  // the fixed skies of the menu, with exactly the numbers of WEATHER
  tetap(k) {
    const w = WEATHER[k], n = w.night ? 1 : 0, l = k === 'malam' || k === 'cerah' || k === 'senja' ? k : 'mendung';
    return this.baris({ lapis: w.lapis || { [l]: 1 }, sun: w.sun, sc: w.sc || (k === 'senja' ? [1, 0.55, 0.3] : k === 'cerah' ? [1, 0.93, 0.8] : PUTIH), haze: w.haze, fog: w.fog, exp: w.exp, lamp: w.lamp, night: w.night, pju: n, jen: n, mist: w.mist ?? 1, cl: CLOUDS[k] || 0, vs: k === 'senja' ? 1.9 : 1, wet: w.wet, rain: w.rain || 0, war: w.night || w.mist ? 1 : 0, g: k });
  }
  async siap() { if (this.T) return; await this.langit.load(); const T = (L) => L.map(([h, r]) => [h, this.baris(r)]); this.T = [T(CERAH), T(MENDUNG), T(DERAS)]; }
  // k: a fixed sky, or 'jalan' for running time; detik: length of the blend, 0 = at once
  async pilih(k, detik = 2.5) {
    await this.siap(); if (!this.bersama) this.pakai(k, detik);
  }
  pakai(k, detik = 2.5) {
    if (k !== 'jalan' && !WEATHER[k]) k = 'jalan'; this.catat(); this.dari.set(this.v); this.dariDir.copy(this.dir); this.k = this.mode && detik ? 0 : 1; this.detik = detik; this.mode = k; this.F = k === 'jalan' ? null : this.tetap(k);
    if (this.F) { const u = this.langit.info[k === 'malam' || k === 'cerah' || k === 'senja' ? k : 'mendung'], w = k === 'senja' ? 0.35 : 2.2; this.Fdir = new THREE.Vector3(Math.sin(w) * Math.cos(u.el), Math.sin(u.el), Math.cos(w) * Math.cos(u.el)); } if (this.el) this.el.hidden = !!this.F; if (this.k === 1) this.update(0);
  }
  // online or not, told before every picture. Going online blends to the shared hour and weather; going offline brings back the player's own hour, weather and choice of sky as they were
  daring(on) {
    if (on === this.bersama || !this.T || !this.mode) return; this.tulis = -1; if (on) { this.catat(); const { jam, awan, hujan, basah, kabut, acara } = this; this.punya = { jam, awan, hujan, basah, kabut, acara }; this.bersama = true; this.daerah = null; this.pakai('jalan'); } else { this.bersama = false; Object.assign(this, this.punya); this.pakai(this.opt.sky); }
  }
  // the shared hour and weather where the rider is. Another area has its own weather and perhaps another zone: within 3 s the clock runs through the hour between them and the clouds change over
  bareng(dt, P) {
    const id = P ? siteAt(P.x, P.z)?.id || 'puncak' : this.daerah || 'puncak', t = kini(); if (id !== this.daerah) { this.dr = { zona: this.zona, awan: this.awan, hujan: this.hujan, basah: this.basah, kabut: this.kabut }; this.g = this.daerah ? 0 : 1; this.daerah = id; this.zk = zonaDari(id); }
    const B = jamBersama(t, this.zk, this.B), C = cuacaBersama(id, B.hari, B.jam, this.C); if (this.g < 1) this.g = Math.min(1, this.g + dt / 3); if (this.g < 1) { const u = mul(0, 1, this.g), D = this.dr; this.zona = D.zona + (this.zk - D.zona) * u; for (const k of ['awan', 'hujan', 'basah', 'kabut']) this[k] = D[k] + (C[k] - D[k]) * u; this.jam = jamBersama(t, this.zona).jam; } else { this.zona = this.zk; this.jam = B.jam; this.awan = C.awan; this.hujan = C.hujan; this.basah = C.basah; this.kabut = C.kabut; }
  }
  // the hour as the HUD writes it; online with the zone, and at once in the new zone while the sky is still on its way
  teks(zona = true) { const m = Math.floor((this.bersama && this.daerah ? this.B.jam : this.jam) * 60); return String(Math.floor(m / 60)).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0') + (zona && this.bersama ? ' ' + NAMA_ZONA[this.zk || 0] : ''); }
  // for tests: __g.waktu.set(17.5), .speed = 60, .rain(1), .rain(0), .rain(1, true) = at full strength right now
  set(h) { this.jam = ((h % 24) + 24) % 24; this.tulis = -1; }
  rain(on, langsung) { const H = HUJAN; if (on) { this.acara = { t: langsung ? H.kumpul + H.mulai : 0, deras: 1, lama: H.lama[1] }; if (langsung) this.awan = this.hujan = this.basah = 1; } else if (langsung) { this.acara = null; this.awan = this.hujan = this.basah = 0; } else if (this.acara) { const a = this.acara; a.t = Math.max(a.t, H.kumpul + H.mulai + a.lama); } }
  // the clock and the chance of rain; dt in game hours
  jalan(dt) {
    const j0 = this.jam; this.jam = (j0 + dt) % 24; if (j0 < 3 && this.jam >= 3) this.kabut = Math.random() < HUJAN.kabut ? 0.5 + 0.5 * Math.random() : 0;
    const H = HUJAN, a = this.acara; if (!a) { const L = H.peluang; let i = 1; while (i < L.length - 1 && L[i][0] < this.jam) i++; const [h0, p0] = L[i - 1], [h1, p1] = L[i]; if (Math.random() < 1 - Math.exp(-(p0 + ((p1 - p0) * (this.jam - h0)) / (h1 - h0)) * dt)) this.acara = { t: 0, deras: Math.random() < H.tanpa ? 0 : H.deras[0] + (H.deras[1] - H.deras[0]) * Math.random(), lama: H.lama[0] + (H.lama[1] - H.lama[0]) * Math.random() }; }
    else { a.t += dt; const t1 = H.kumpul, t2 = t1 + H.mulai, t3 = t2 + a.lama, t4 = t3 + H.reda; this.awan = a.t < t4 ? Math.max(this.awan, mul(0, t1, a.t)) : 1 - mul(t4, t4 + H.cerah, a.t); this.hujan = a.deras * mul(t1 * 0.9, t2, a.t) * (1 - mul(t3, t4, a.t)); if (a.t > t4 + H.cerah) { this.acara = null; this.awan = this.hujan = 0; } }
    const w = Math.min(1, this.hujan * 1.3); this.basah = w > this.basah ? Math.min(w, this.basah + (dt * this.hujan) / H.basah) : Math.max(w, this.basah - dt / H.kering);
  }
  // values of one table at the present hour
  dariTabel(T, o) { const h = this.jam; let i = 0; while (i < T.length - 1 && T[i + 1][0] <= h) i++; const [h0, a] = T[i], [h1, b] = i + 1 < T.length ? T[i + 1] : [24 + T[0][0], T[0][1]]; return campur(o, a, b, (h - h0) / (h1 - h0)); }
  sasaran() {
    const o = this.dariTabel(this.T[0], this.t), h = this.jam; if (this.awan > 0) campur(o, o, this.dariTabel(this.T[1], this.a), this.awan); if (this.hujan > 0) campur(o, o, this.dariTabel(this.T[2], this.b), this.hujan);
    const a = (Math.PI * (h - 5.75)) / 12.25; this.sun.set(-Math.cos(a), Math.sin(a) * 0.86, Math.sin(a) * -0.51); // rises in the east (-x), stands 59 degrees high in the south at noon (as in December), sets in the west
    o[CAK] = mul(-0.06, 0.03, this.sun.y) * (1 - this.awan) ** 2; o[WET] = this.basah; o[RAIN] = this.hujan; o[WAR] = Math.max(o[PJU], this.hujan);
    const m = this.kabut * this.bukit * mul(4, 5.4, h) * (1 - mul(6.8, 8.6, h)) * (1 - this.hujan); if (m > 0) { o[DEN] += 0.0024 * m; o[MIST] *= 1 - 0.5 * m; o[WAR] = Math.max(o[WAR], m); } // mist in the hills
    const mt = ((h + 24 - 18.4) % 24) / 11, az = -1.87 - 2.54 * clamp(mt, 0, 1), q = this.langit.info.malam; o[BLN] = this.langit.putar(q.bu, az); if (h > 5.65 && h < 18.35) { this.dir.copy(this.sun); this.dir.y = Math.max(0.13, this.dir.y); this.dir.normalize(); o[SUN] *= mul(-0.04, 0.1, this.sun.y); } else this.dir.set(Math.sin(az) * Math.cos(q.el), Math.sin(q.el), Math.cos(az) * Math.cos(q.el)); return o; // the moon crosses the sky during the night
  }
  // called for every picture. main: the ride is going on; tahan: hold the clock (a race)
  update(dt, main = false, tahan = false, P = null) {
    if (!this.T) return; if (P) { const y = siteAt(P.x, P.z) || P.z < CITY0 ? mul(25, 80, P.y) : 0; this.bukit += (y - this.bukit) * Math.min(1, dt * 0.5); }
    if (this.bersama) { this.bareng(dt, P); const m = Math.floor(this.B.jam * 60) + 1e4 * (this.zk + 1); if (this.el && m !== this.tulis) { this.tulis = m; const z = document.createElement('small'); z.textContent = ' ' + NAMA_ZONA[this.zk]; this.el.replaceChildren(this.teks(false), z); this.el.classList.add('zona'); } }
    else if (this.mode === 'jalan') { if (main && !tahan) { const h = this.jam; this.jalan(dt * this.speed * LAJU * cepat(h)); if ((this.simpan += dt) > 5) { this.simpan = 0; this.catat(); } } const m = Math.floor(this.jam * 60); if (this.el && m !== this.tulis) { this.tulis = m; this.el.textContent = this.teks(); this.el.classList.remove('zona'); } }
    let s = this.F ? this.F : this.sasaran(), sinar = 1; if (this.F) { this.dir.copy(this.Fdir); }
    if (this.k < 1) { this.k = Math.min(1, this.k + dt / this.detik); const k = this.k; s = campur(this.c, this.dari, s, k * k * (3 - 2 * k)); if (this.dir.dot(this.dariDir) < 0.9998) { sinar = Math.abs(1 - 2 * k); if (k < 0.5) this.dir.copy(this.dariDir); } } // the shadows fade out, turn, and fade in
    this.v.set(s); this.terap(this.v, sinar);
  }
  terap(v, sinar) {
    const w = this.world, r = w.r, L = Math.exp(v[LN]), E = (r.toneMappingExposure = (0.62 * v[EXP]) / L), A = this.langit, W = this.W, fog = [v[FOG] * L, v[FOG + 1] * L, v[FOG + 2] * L], I = v[SUN] * L * 1.6, c = [v[SC], v[SC + 1], v[SC + 2]], avg = [v[AVG] * L, v[AVG + 1] * L, v[AVG + 2] * L];
    A.G.forEach((g, i) => g.set(v[i * 3] * L, v[i * 3 + 1] * L, v[i * 3 + 2] * L, i === 3 ? v[BLN] : i === 4 ? A.sh.biru + (this.jam - 12) * 0.004 : A.sh[NAMA[i]])); A.u.uSun.value.copy(this.sun); A.u.uC.value.set(...c).multiplyScalar(v[CAK] * L * 1.7); A.u.uD.value.set(1.6, 0.22, 0.02).multiplyScalar(1 / E); A.u.uK.value = v[CAK]; /* the low sun's disc: the same orange on the screen whatever the exposure */ A.u.uB.value = mul(0.7, 1, v[9] * A.info.malam.L); A.segar();
    w.sunDir.copy(this.dir); w.sun.color.setRGB(...c); w.sun.intensity = I * sinar; const S = I * sinar;
    { const f = w.scene.fog, k = (w.fogS ||= new THREE.Color()); f.color.setRGB(...fog); k.setRGB(...aces(fog, E)); if (this.fogOK !== f) { this.fogOK = f; f.color.getRGB = (o, q) => k.getRGB(o, q); } f.density = v[DEN]; vegU.uFogC.value.setRGB(...fog); const q = k.getRGB(this.q ||= {}, THREE.SRGBColorSpace); vegU.uFogS.value.set(q.r, q.g, q.b); vegU.uFogD.value = v[DEN]; } // why the tone mapped colour: see setWeather in ../world.js
    vegU.uLight.value.setRGB(...avg.map((x, i) => x * 1.25 + S * c[i] * 0.22)); vegU.uSunC.value.setRGB(...c).multiplyScalar(S * 0.22 * v[VS]); vegU.uAmb.value.setRGB(...avg).multiplyScalar(1.25); vegU.uSun.value.copy(this.dir); hazeSun(vegU.uHz.value, c, S, E); uCl.value.z = v[CL]; shared.uWet.value = v[WET]; shared.uRain.value = v[RAIN]; w.mt.uniforms.uK.value = v[MIST]; w.mt.uniforms.uL.value.setRGB(...avg);
    W.night = v[NIGHT]; W.lamp = v[LAMP]; W.wet = v[WET]; W.rain = v[RAIN]; W.pju = v[PJU]; W.jendela = v[JEN]; W.warung = v[WAR];
    night.value = 1.6 * (0.55 / E) * v[JEN]; w.lit?.(); if (w.bridge) w.bridge.emissiveIntensity = night.value * 0.35;
  }
  // the picture finishing, blended like everything else. dalam: the rider is in a tunnel
  warna(pasca, dt, dalam) { pasca.atur(this.v, GR); pasca.mata(dt, dalam ? 1 - this.v[NIGHT] : 0); }
  // lamps of one vehicle: every driver switches on at an own moment around dusk, and off again a little later than that
  lampu(c, dt) {
    const L = this.W.lamp; if (this.F) return L; const g = (c.lj ??= 0.35 + 0.45 * Math.random()); if (c.ln === undefined) { c.ln = L > g; c.lk = c.ln ? 1 : 0; } else if (c.ln ? L < g - 0.08 : L > g + 0.03) c.ln = !c.ln; c.lk += ((c.ln ? 1 : 0) - c.lk) * Math.min(1, dt * 5); return 0.2 + (Math.max(0.9, L) - 0.2) * c.lk;
  }
}
