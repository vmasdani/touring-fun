// The timetable of the traffic: which vehicles exist and where each of them should be at a moment of the shared clock (serempak.js), the same on every device, without a message about any of them. traffic.js and arus.js make the vehicles that ride near the player out of it.
// A slot is one vehicle that goes round the road of its area for ever. Its number decides everything: direction (even or odd), type, colour, kind of driver, and where on its lap it is. The low numbers are the ones a player with little traffic sees.
// All drivers of one group (direction, kind of vehicle, kind of driver) need the same time for a lap, so they never run into each other. The lap is ridden once in advance, alone on the road, with the way of driving of traffic.js.
import { SITES, M, DS, K, ZN, LIM, VIL, CITY, wrap, lanes, laneD, halfW, elev, X, Y, Z, terr } from './terrain.js';
import { kini, undi, bibit } from './serempak.js';
const MIX = ['m_cub', 'm_cub', 'm_ola', 'm_vino', 'm_nmax', 'm_pulsar', 'avanza', 'ace', 'carter', 'urban', 'pajero', 'conquer', 'kiri', 'shvan', 'mikrolet', 'truk_dump', 'truk_lct95', 'truk_lct07', 'truk_dump', 'bus', 'truk_lct07'], TOWN = ['m_cub', 'm_cub', 'm_ola', 'm_ola', 'm_vino', 'm_nmax', 'm_pulsar', 'm_nmax', 'avanza', 'avanza', 'ace', 'carter', 'urban', 'pajero', 'kiri', 'kiri', 'conquer', 'mikrolet', 'mikrolet', 'bus', 'truk_lct07', 'shvan'];
export const COL = [0xffffff, 0xffffff, 0xc4c8cc, 0x1d2024, 0x6d1518, 0x4d5763], R = 620, RAMAI = 52; // R: metres of road to each side of the player with traffic on it; RAMAI: the highest setting of the menu
// how bold the drivers are at the highest traffic setting, by region id: the boldest are in Sumatra
const GALAK = { toba: 1, lampung: 0.9, sumbar: 0.85, aceh: 0.65, sabang: 0.5, maninjau: 0.8 }, SUMATRA = 0.8; export const JAWA = 0.35, galakDi = (st) => (st ? GALAK[st.id] ?? (st.pulau === 'sumatera' ? SUMATRA : JAWA) : JAWA);
export const pecah = (x) => x - Math.floor(x); const clamp = (v, a, b) => (v < a ? a : v > b ? b : v); export const GOLD = 0.6180339887498949; const LEBAR = 2 * R + 140; // LEBAR: metres of road on which the setting of the menu counts vehicles
// the six kinds of driver: pace, boldness, lane where there is more than one (0 is the left one). MOBIL .. BUS: the kinds of vehicle
export const Q = 6, LAJU = [0.95, 1.01, 1.07, 0.98, 1.04, 1.1], BERANI = [0.99, 0.79, 1.11, 0.87, 1.05, 0.93], LAJUR = [0, 0, 0, 1, 1, 2], KOTA = [0.92, 1, 1.05]; const MOBIL = 0, MOTOR = 1, TRUK = 2, BUS = 3, jenis = (t) => (t[0] === 'm' && t[1] === '_' ? MOTOR : t === 'bus' ? BUS : t.startsWith('truk') ? TRUK : MOBIL);
export const lajurDi = (n, lane) => Math.max(0, n - 1 - lane);

// One lap of L metres, ridden alone: v0(p) = the speed wanted at metre p, sisi(p) = length of the lane there for a metre of road. Gives { lap: seconds, S }, S[i] = metres ridden after i / 2 seconds.
// The lap is made a multiple of `bulat` seconds: the last digits of the road differ between browsers, and the clock counts laps since 1970
export function putaran(L, v0, sisi, bulat) {
  const P = [], dt = 0.1; let p = -Math.min(700, L), v = 9, p0 = 0; while (p < L) { const r = v / v0(p), a = Math.max(-7, 1.5 * (1 - r * r * r * r)), u0 = p; v = Math.max(0.5, v + a * dt); p += (v * dt) / sisi(p); if (u0 < 0 && p >= 0) { p0 = -u0 / (p - u0); P.push(0); /* the start is passed p0 of a step before this one ends */ } if (p > 0) P.push(p); }
  const m = P.length - 1, at = (i) => (i ? (i - p0) * dt : 0), raw = at(m - 1) + ((L - P[m - 1]) / (P[m] - P[m - 1])) * (at(m) - at(m - 1)), lap = Math.max(bulat, Math.round(raw / bulat) * bulat), k = Math.round(lap * 2), S = new Float32Array(k + 1); let j = 0;
  for (let i = 0; i < k; i++) { const x = ((i / 2) * raw) / lap; while (j < m - 1 && at(j + 1) <= x) j++; S[i] = P[j] + ((P[j + 1] - P[j]) * (x - at(j))) / (at(j + 1) - at(j)); } S[k] = L; return { lap, S };
}
export const maju = (T, t, ph) => { const x = pecah(t / T.lap + ph) * (T.S.length - 1), i = Math.floor(x), a = T.S[i]; return a + ((T.S[i + 1] ?? a) - a) * (x - i); }; // metres ridden at second t by the one that began at share ph of the lap

// An area: the main map or a region. n samples from b on, L metres, a = s of its first sample. bend, naik: the sharpest bend just ahead and the climb, for each direction
class Wilayah {
  constructor(st) {
    this.st = st; const b = (this.b = st ? st.b : 0), n = (this.n = st ? st.n : M); this.L = n * DS; this.a = b * DS; this.G = galakDi(st); this.jinak = clamp((0.85 - this.G) * 2, 0, 1); /* where the drivers are careful, cars hardly ever pass a truck: there cars and trucks are nearer to each other in pace, or half of the cars would be far behind their slots */ this.sumatera = st?.pulau === 'sumatera'; this.N = 0; this.slot = []; this.kuota = []; if (st?.kind === 'track') return; // circuits have no traffic
    const id = (this.id = bibit(st ? st.id : 'puncak')), A = Math.abs, bend = (this.bend = [new Float32Array(n), new Float32Array(n)]), naik = (this.naik = new Float32Array(n)), z = (this.z = new Uint8Array(n)), step = Math.round(6 / DS), up = Math.round(12 / DS);
    for (let i = 0; i < n; i++) { for (const e of [0, 1]) { let k = 0; for (let a = 0; a <= 5; a++) k = Math.max(k, A(K[wrap(b + i + (e ? a : -a) * step)]) * (1 - a / 10)); bend[e][i] = k; } naik[i] = (elev((b + i + up) * DS) - elev((b + i - up) * DS)) / (2 * up * DS); z[i] = ZN[b + i]; }
    this.T = new Array(2 * 4 * Q).fill(null);
    // how many slots are in use at each place: the city has more than the rest of the main map. The change is spread over 800 m
    const T = this.tabel(1, MOBIL, 1), rapat = (kota) => { let q = 0, t = 0; for (let i = 0; i < T.S.length - 1; i++) if (z[Math.floor(T.S[i] / DS) % n] >= CITY === kota) { q += T.S[i + 1] - T.S[i]; t += 0.5; } return t ? (q / t) * T.lap : 0; }, luar = (((0.42 * RAMAI * (1 + 0.8 * Math.max(0, this.G - JAWA))) / LEBAR) * rapat(false)), kota = st ? 0 : ((1.5 * RAMAI) / LEBAR) * rapat(true);
    const kuota = (this.kuota = new Float32Array(n)); if (kota) { const w = Math.round(400 / DS); let s = 0; for (let j = -w; j <= w; j++) s += z[(j + n) % n] >= CITY ? 1 : 0; for (let i = 0; i < n; i++) { kuota[i] = luar + ((kota - luar) * s) / (2 * w + 1); s += (z[(i + w + 1) % n] >= CITY ? 1 : 0) - (z[(i - w + n) % n] >= CITY ? 1 : 0); } } else kuota.fill(luar); this.luar = luar;
    const N = (this.N = Math.ceil(Math.max(luar, kota))), urut = new Uint16Array(2 * 4 * Q); this.slot = []; for (let i = 0; i < N; i++) { const L = i < luar ? MIX : TOWN, type = L[Math.floor(undi(id, i, 1) * L.length)], kls = jenis(type), q = Math.floor(undi(id, i, 2) * Q), e = i & 1, g = (e * 4 + kls) * Q + q; this.slot.push({ no: i, dir: e ? 1 : -1, type, kls, q, g, tint: COL[Math.floor(undi(id, i, 3) * COL.length)], ph: pecah(undi(id, g, 4) + urut[g]++ * GOLD), acak: Math.floor(undi(id, i, 5) * 2147483647) }); }
  }
  // speeds of a driver at sample i (from the start of the area): out.vb on a straight road, out.v0 with the bends. The same for a slot and for the vehicle on the road
  laju(kls, q, dir, i, out) {
    const z = this.z[i], bend = Math.max(this.bend[dir > 0 ? 1 : 0][i], 0.002); if (z >= CITY) { const l = kls > MOTOR ? 0 : LAJUR[q]; out.vb = LIM[this.b + i] * KOTA[l]; out.v0 = Math.min(out.vb, Math.sqrt((l ? 3.3 : 2.4) / bend)); return out; } // in the city nobody overtakes, so everybody in a lane has the same pace
    const big = kls > MOTOR, m = this.jinak, g = clamp(this.G * BERANI[q] * (big ? (kls === BUS && this.sumatera ? 1.05 : 0.5) : kls === MOTOR ? 1.1 : 1), 0, 1) * (z === VIL ? 0.55 : 1), h = (kls === TRUK ? 1 : 1 + 0.22 * g) * (LAJU[q] - (big ? 0.06 : 0));
    out.vb = Math.min((kls === BUS && g > 0.4 ? 14 : big ? 12 + m : 15 - (kls ? 0 : m)) * h, LIM[this.b + i] * h); if (big) out.vb *= 1 - (2.2 - 0.9 * m) * clamp(this.naik[i] * dir, 0, 0.11); /* loaded: slow uphill */ out.v0 = Math.min(out.vb, Math.sqrt(((big ? 2.3 + 0.4 * m : kls === MOTOR ? 4 : 3.3 - 0.3 * m) * (1 + 0.25 * g)) / bend)); return out;
  }
  // the lap of a group of drivers
  tabel(dir, kls, q) {
    const g = ((dir > 0 ? 4 : 0) + kls) * Q + q; if (this.T[g]) return this.T[g]; const n = this.n, L = this.L, o = { vb: 0, v0: 0 }, D = new Float32Array(n);
    for (let i = 0; i < n; i++) { const s = (this.b + i) * DS, m = lanes(s); D[i] = 1 - K[this.b + i] * dir * (m > 1 ? laneD(s, lajurDi(m, kls > MOTOR ? 0 : LAJUR[q])) : halfW(s) * 0.5); } // the inner side of a bend is shorter
    const at = (p) => { const i = Math.round((dir > 0 ? p : L - p) / DS) % n; return i < 0 ? i + n : i; }; return (this.T[g] = putaran(L, (p) => this.laju(kls, q, dir, at(p), o).v0, (p) => D[at(p)], 2));
  }
  // where slot c (or a vehicle made from it) should be at second t, as s
  tempat(c, t) { const p = maju(this.T[c.g] || this.tabel(c.dir, c.kls, c.q), t, c.ph); return this.a + (c.dir > 0 ? p : p > 0 ? this.L - p : 0); }
  // share of the slots in use at menu setting n: number i is in use at sample k when i < kuota[k] * bagian(n)
  bagian(n) { const g = Math.max(0, this.G - JAWA); return (n / RAMAI) * ((1 + 0.8 * Math.max(0, this.G * (0.3 + (0.7 * Math.min(n, RAMAI)) / RAMAI) - JAWA)) / (1 + 0.8 * g)); }
}
const simpan = []; // the areas visited last
export function wilayah(s) { const i = Math.round(s / DS), st = i < M + 1000 ? null : SITES.find((t) => i < t.b + t.n + 1000) || null; let A = simpan.find((q) => q.st === st); if (!A) { A = new Wilayah(st); simpan.unshift(A); if (simpan.length > 3) simpan.pop(); } return A; }

// The clock of the traffic, in seconds. It runs with the game (a pause stops it, a probe can run it fast). Online, and in the menu, it follows the shared clock.
export class Jam {
  constructor() { this.kini = kini; this.bersama = () => false; this.t = kini() / 1000; }
  setel() { this.t = this.kini() / 1000; }
  // 0: nothing special, 1: the clock was put right by some seconds, 2: by a lot (after a pause, or a sleeping page): the vehicles are to be placed anew
  maju(dt, bebas) { this.t += dt; if (!bebas && !this.bersama()) return 0; const e = this.kini() / 1000 - this.t, a = Math.abs(e); this.t += a > 1.5 ? e : e * Math.min(1, dt * 0.5); return a > 8 ? 2 : a > 1.5 ? 1 : 0; }
}
// is a vehicle at (x, y, z) out of the player's sight: far away, behind the camera, or behind a hill? cam, fwd: position and direction of the camera (fleet.js), used only near the player at (px, pz): after a jump they are those of the place before
export function gelap(p, cam, fwd, P) {
  const c = cam && Math.abs(cam.x - P.x) + Math.abs(cam.z - P.z) < 200, x = c ? cam.x : P.x, z = c ? cam.z : P.z, dx = p.x - x, dz = p.z - z, D = dx * dx + dz * dz; if (D > 313600 || (c && D > 8100 && dx * fwd.x + dz * fwd.z < -25)) return true; if (D < 14400) return false;
  const y = P.y + 2.6, dy = p.y + 2.8 - y; for (let k = 2; k < 19; k++) { const t = k / 20; if (terr(x + dx * t, z + dz * t) > y + dy * t + 0.6) return true; } return false; // asked only when a vehicle is to come or go, a few times a second
}
// how much faster (or slower) than its own pace a vehicle rides that is e metres behind its slot
export const kejar = (e) => 1 + clamp((e > 0 ? Math.max(0, e - 1) : Math.min(0, e + 1)) * 0.02, -0.12, 0.2);
export const titik = (s, o) => { const i = wrap(Math.round(s / DS)); o.x = X[i]; o.y = Y[i]; o.z = Z[i]; return o; };
