// Clock and weather of online mode as pure functions of the shared time (serempak.js): every device works out the same game hour, clouds, rain and wet road from the same milliseconds,
// so no server sends them and a rider who joins in the middle of a shower sees the shower. waktu.js draws from it while the rider is online; offline it only takes the numbers below.
// Nothing here knows about drawing, so node can test it (tools/cek_serempak.mjs).
import { undi, bibit } from './serempak.js';
export const mul = (a, b, t) => { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t); };
// ---------- all numbers of the clock and the rain ----------
export const SEHARI = 24, MALAM = 1.6; // real minutes for a whole day; how much faster the clock runs in the dark (20:00 to 4:00)
export const LAJU = (16 + 8 / MALAM) / SEHARI / 60; // game hours for one real second by day
export const cepat = (h) => 1 + (MALAM - 1) * mul(19.5, 20.5, h < 12 ? h + 24 : h) * (1 - mul(27.5, 28.5, h < 12 ? h + 24 : h)); // the clock's speed at an hour, 1 by day
export const HUJAN = {
  peluang: [[0, 0.03], [5, 0.02], [10, 0.03], [13, 0.22], [17, 0.2], [19, 0.08], [22, 0.03], [24, 0.03]], // chance per game hour that clouds gather, by the hour
  tanpa: 0.3, // share of the clouds that bring no rain
  kumpul: 0.7, mulai: 0.35, lama: [0.4, 1.4], reda: 0.5, cerah: 1, // game hours: clouds gather, rain grows, rain lasts, rain thins out, sky clears
  deras: [0.6, 1], basah: 0.35, kering: 2.2, // strength of a shower; game hours until the road is wet, and until it is dry again
  kabut: 0.45, // share of the mornings with mist in the hills
};
// ---------- the zones of Indonesia ---------- game hours ahead of WIB, by area; an area that is not here is in WIB (Sumatra, Java, the main map). WIT (2) has no area yet
export const ZONA = { bali: 1, balitimur: 1, lombok: 1, mandalika: 1 }, NAMA_ZONA = ['WIB', 'WITA', 'WIT'];
export const zonaDari = (id) => (Object.hasOwn(ZONA, id) ? ZONA[id] : 0);
// ---------- the clock ---------- a game day is exactly 24 real minutes, so 60 of them fill a real day, and game midnight in WIB falls on real midnight in WIB
const HARI = SEHARI * 60, JAM = (() => { // the game hour for every real second of a game day: the running clock of waktu.js, laid out once
  const n = 14400, C = new Float64Array(n + 1), T = new Float64Array(HARI + 1); for (let i = 0; i < n; i++) C[i + 1] = C[i] + 1 / cepat(((i + 0.5) * 24) / n);
  for (let s = 0, i = 0; s <= HARI; s++) { const c = (C[n] * s) / HARI; while (i < n - 1 && C[i + 1] < c) i++; T[s] = ((i + (c - C[i]) / (C[i + 1] - C[i])) * 24) / n; } return T;
})();
// ms: shared time, zona: hours ahead of WIB (may be a fraction while the clock moves over to another zone). hari: number of the game day there
export function jamBersama(ms, zona = 0, o = {}) { const w = ms / 1000 + 25200 /* UTC+7 */, d = Math.floor(w / HARI), s = w - d * HARI, i = Math.min(HARI - 1, Math.floor(s)), H = d * 24 + JAM[i] + (JAM[i + 1] - JAM[i]) * (s - i) + zona; o.hari = Math.floor(H / 24); o.jam = H - o.hari * 24; return o; }
// ---------- the rain ---------- each area has its own list of clouds for each of its game days, drawn with the chances of HUJAN
const peluang = (h) => { const L = HUJAN.peluang; let i = 1; while (i < L.length - 1 && L[i][0] < h) i++; const [h0, p0] = L[i - 1], [h1, p1] = L[i]; return p0 + ((p1 - p0) * (h - h0)) / (h1 - h0); };
const habis = (a) => HUJAN.kumpul + HUJAN.mulai + a.lama + HUJAN.reda + HUJAN.cerah; // game hours until the sky is clear again
export function awanHari(id, hari) { // [{ h: hour at which clouds begin to gather, deras, lama }]
  const H = HUJAN, b = bibit('hujan ' + id), L = [], q = 0.05; let h = 0;
  for (let k = 0; ; k++) { let e = -Math.log(1 - undi(b, hari, k, 0)), p = 0; while (h < 24 && (p = peluang(h + q / 2) * q) < e) { e -= p; h += q; } if (h >= 24) return L; // the hour at which the chances add up to the drawn number
    const a = { h: h + (q * e) / p, deras: undi(b, hari, k, 1) < H.tanpa ? 0 : H.deras[0] + (H.deras[1] - H.deras[0]) * undi(b, hari, k, 2), lama: H.lama[0] + (H.lama[1] - H.lama[0]) * undi(b, hari, k, 3) }; if (a.h >= 24) return L; L.push(a); h = a.h + habis(a); }
}
function tingkat(L, h, o) { // clouds and rain at hour h, the same curves as jalan() in waktu.js
  const H = HUJAN, t1 = H.kumpul, t2 = t1 + H.mulai; o.awan = o.hujan = 0; for (const a of L) { const t = h - a.h, t3 = t2 + a.lama, t4 = t3 + H.reda; if (t <= 0 || t >= t4 + H.cerah) continue; o.awan = Math.max(o.awan, mul(0, t1, t) * (1 - mul(t4, t4 + H.cerah, t))); o.hujan = Math.max(o.hujan, a.deras * mul(t1 * 0.9, t2, t) * (1 - mul(t3, t4, t))); } return o;
}
const N = 60; let rc = null; // steps per game hour of the wet road; the day worked out last
function rencana(id, hari) { // the clouds of a day, with those of the day before that may last past midnight, and the wet road for every minute, counted from a dry start one day earlier (a road dries in 2.2 hours)
  if (rc && rc.id === id && rc.hari === hari) return rc; const H = HUJAN, L = [...awanHari(id, hari - 1).map((a) => ({ ...a, h: a.h - 24 })), ...awanHari(id, hari)], W = new Float32Array(24 * N + 1), q = {}, dt = 1 / N; let b = 0;
  for (let i = -24 * N; i <= 24 * N; i++) { tingkat(L, i / N, q); const w = Math.min(1, q.hujan * 1.3); b = w > b ? Math.min(w, b + (dt * q.hujan) / H.basah) : Math.max(w, b - dt / H.kering); if (i >= 0) W[i] = b; } const m = bibit('kabut ' + id);
  return (rc = { id, hari, L: L.filter((a) => a.h + habis(a) > 0), W, kabut: undi(m, hari, 0) < H.kabut ? 0.5 + 0.5 * undi(m, hari, 1) : 0 });
}
// clouds, rain, wet road and morning mist (0..1 each) of an area on its game day hari at hour jam
export function cuacaBersama(id, hari, jam, o = {}) { const r = rencana(id, hari), x = Math.min(jam, 23.99999) * N, i = Math.floor(x); tingkat(r.L, jam, o); o.basah = r.W[i] + (r.W[i + 1] - r.W[i]) * (x - i); o.kabut = r.kabut; return o; }
