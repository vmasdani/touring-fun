// Parts that make a bike of the career faster (the tab "Bengkel Modif" of the bike screen, pilih.js). Here are the tables and the arithmetic only: what a level gives, what it costs, and the numbers in use.
// A bike owned in the career keeps its parts as karier.s.punya[k].mod = { mesin, otak, napas, gir, energi, ban }: whole numbers 0 to 3 (gir 0 to 2), a part at 0 is left out, and without parts there is no `mod` at all. Nothing wears.
// setelan(k) gives the numbers of bike k for riding. In casual mode, and for a bike without parts, that is its row of BIKES itself; with parts an object whose prototype is that row and which replaces only top, acc, flick and maxLean and adds basah (the share of the losses on a wet road that is left). It is made again only after a part was bought, another bike was taken, the mode changed or a save was loaded.
import { LISTRIK } from './siluet.js';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const BAGIAN = ['mesin', 'otak', 'napas', 'gir', 'energi', 'ban'], MAKS = { mesin: 3, otak: 3, napas: 3, gir: 2, energi: 3, ban: 3 }, TINGKATAN = ['Standar', 'Street', 'Pro', 'Ultimate'];
export const BAGI = [0, 0.25, 0.6, 1]; // the share of a part's full effect that a level gives
const HARGA_TK = [0, 0.08, 0.15, 0.3], HARGA_GIR = 0.05; // shares of dasar(): each level, and every change of the gearing

// ---------- names ---------- [short name, [the levels from 1 on]] for petrol and for electric bikes. The brands are invented
const BENSIN = { mesin: ['Mesin', ['Porting + noken as Umah Racing', 'Bore up Umah Racing', 'Bore up + stroke up Umah Racing']], otak: ['ECU / CDI', ['Piggyback Jukkon', 'ECU Jukkon racing', 'ECU Jukkon + setel dyno']], napas: ['Napas', ['Filter racing', 'Knalpot slip-on Prolinir', 'Knalpot full system Prolinir']], energi: ['Tangki', ['Tangki tambahan kecil', 'Tangki tambahan sedang', 'Tangki tambahan besar']] };
const SETRUM = { mesin: ['Dinamo', ['Gulung ulang dinamo', 'Dinamo hub KuEs 3 kW', 'Dinamo KuEs 5 kW']], otak: ['Controller', ['Jauhdriver 50 A', 'Jauhdriver 80 A', 'Jauhdriver 150 A, setel lewat HP']], napas: ['Tegangan', ['72 V', '84 V', '96 V']], energi: ['Baterai', ['Sel tambahan', 'Baterai kedua', 'Paket litium besar']] };
const GIR = ['Tarikan', 'Napas panjang'], BAN = ['Ban Waxiw', ['Touring', 'Sport', 'Soft compound']];
export function nama(k, B, b) { // the short name of part b on bike k (B: BIKES), and what its levels are called: [name, [level 0, 1, 2, 3]]
  const ls = LISTRIK.includes(k), [n, L] = b === 'ban' ? BAN : b === 'gir' ? [ls ? 'Rasio' : B[k].cvt ? 'CVT Kawahira' : 'Gir Tri-S', GIR] : (ls ? SETRUM : BENSIN)[b]; return [n, ['Standar', ...(b === 'mesin' && B[k].tak === 2 ? ['Porting + membran Umah Racing', ...L.slice(1)] : L)]];
}

// ---------- scales ---------- the limits of the stock bikes: no tuned bike passes the fastest of them, and the slower a bike, the more a part gives
// The speed a bike reaches on the flat at full throttle is below its `top`: it is where the drive acc * (1 - (v / top)^2) meets the drag of the physics step (main.js: 0.25 + 0.0012 v^2). SERET repeats those two numbers
const SERET = [0.25, 0.0012];
export const imbang = (top, acc) => Math.sqrt(Math.max(0, acc - SERET[0]) / (acc / (top * top) + SERET[1]));
let B = null; export const SKALA = {};
export function siapBengkel(BIKES) { B = BIKES; const V = Object.values(B), x = (n, f) => Math[f](...V.map((b) => b[n])); Object.assign(SKALA, { LAJUMAX: Math.max(...V.map((b) => imbang(b.top, b.acc))), TOPMAX: x('top', 'max'), TOPMIN: x('top', 'min'), ACCMAX: x('acc', 'max'), ACCMIN: x('acc', 'min'), FLICKMAX: x('flick', 'max'), LEANMAX: x('maxLean', 'max') }); }
const ruang = (b) => { const S = SKALA, kt = clamp((S.TOPMAX - b.top) / (S.TOPMAX - S.TOPMIN), 0, 1), ka = clamp((S.ACCMAX - b.acc) / (S.ACCMAX - S.ACCMIN), 0, 1); return [kt, ka, (kt + ka) / 2]; }; // how far a bike is below the best: top speed, acceleration, both
const nol = (m) => !m || BAGIAN.every((b) => !m[b]);
// the numbers of bike k with the parts m
export function rakit(k, m) {
  const b = B[k]; if (nol(m)) return b; const S = SKALA, [kt, ka] = ruang(b), q = (n) => BAGI[m[n] || 0], e = q('mesin'), o = q('otak'), n = q('napas'), t = q('energi'), w = q('ban'), g = m.gir || 0;
  const top = b.top * (1 + 0.3 * kt * e) * (1 + 0.08 * kt * o) * (1 + 0.22 * kt * n) * (g === 1 ? 0.92 : g === 2 ? 1 + 0.08 * kt : 1), acc = b.acc * (1 + 0.25 * ka * e) * (1 + 0.2 * ka * o) * (1 + 0.05 * ka * n) * (g === 1 ? 1 + 0.12 * ka : g === 2 ? 0.9 : 1) * (1 - 0.06 * t);
  // A fully built bike really reaches its number (the user's wish), but never more than the fastest stock bike really reaches (LAJUMAX). c: how much of the possible gain of top speed is fitted; with it the speed reached goes from the plain balance v0 to the number. topGas stands for `top` in the drive of the physics step only, so gears, revs and dials keep the number
  const T = Math.min(S.TOPMAX, top), A = Math.min(S.ACCMAX, acc), penuh = Math.min(S.TOPMAX, b.top * (1 + 0.3 * kt) * (1 + 0.08 * kt) * (1 + 0.22 * kt) * (1 + 0.08 * kt)), c = penuh > b.top ? clamp((T - b.top) / (penuh - b.top), 0, 1) : 0, v0 = imbang(T, A), v1 = Math.min(S.LAJUMAX, Math.max(v0, v0 + c * (Math.min(T, S.LAJUMAX) - v0)));
  return Object.assign(Object.create(b), v1 > v0 + 1e-3 ? { topGas: Math.sqrt(A / Math.max(1e-4, (A - SERET[0]) / (v1 * v1) - SERET[1])) } : null, { top: T, acc: A, flick: Math.min(S.FLICKMAX, b.flick * (1 - 0.05 * t) * (1 + 0.08 * w)), maxLean: Math.min(S.LEANMAX, b.maxLean * (1 + 0.06 * w)), basah: 1 - 0.5 * w });
}
// tank or battery and range with the parts m, from the stock ones s = { isi, km, listrik } (spek of karier.js). Rounded as they are shown
export function rakitSpek(k, m, s) { if (nol(m)) return s; const c = ruang(B[k])[2], q = (n) => BAGI[m[n] || 0], t = 1 + 0.6 * q('energi'); return { ...s, isi: Math.round(s.isi * t * 10) / 10, km: Math.round(s.km * t * (1 - 0.18 * c * q('mesin')) * (1 - 0.06 * c * q('otak')) * (1 - 0.08 * c * q('napas'))) }; }
export const indeks = (b) => Math.round(1000 * ((0.5 * b.top) / SKALA.TOPMAX + (0.3 * b.acc) / SKALA.ACCMAX + (0.2 * b.flick) / SKALA.FLICKMAX)); // one number for a bike

// ---------- prices ---------- h: the price of the bike in million rupiah (HARGA). In rupiah
export const dasar = (h) => (h <= 30 ? h : Math.sqrt(30 * h));
const bulat = (juta) => Math.round(juta * 100) * 1e4; // to Rp 10.000
export function biaya(h, b, dari, ke) { // part b from level dari to level ke; null: not possible (a level is never taken out again)
  if (!Number.isInteger(ke) || ke < 0 || ke > MAKS[b] || ke === dari) return null; if (b === 'gir') return ke ? bulat(dasar(h) * HARGA_GIR) : 0; if (ke < dari) return null; let n = 0; for (let i = dari + 1; i <= ke; i++) n += bulat(dasar(h) * HARGA_TK[i]); return n;
}
export const nilai = (h, m) => BAGIAN.reduce((n, b) => n + (m?.[b] ? biaya(h, b, 0, m[b]) : 0), 0); // all parts of a bike as new

// ---------- what is stored ---------- only known parts and whole levels, always in the same order (the save is compared as text), or null for none
export function rapi(m) { const o = {}; if (m && typeof m === 'object') for (const b of BAGIAN) { const v = clamp(Math.floor(Number(m[b]) || 0), 0, MAKS[b]); if (v) o[b] = v; } return nol(o) ? null : o; }

// ---------- the numbers in use ----------
let K = null, kA = null, sA = null, onA = false, mA = null, hasil = null;
export const bengkelKarier = (karier) => { K = karier; };
export function setelan(k) { // called many times in every picture: nothing but the comparison unless something has changed
  const on = !!K && K.on, s = on ? K.s : null, m = s?.punya[k]?.mod; if (k === kA && on === onA && s === sA && m === mA && hasil) return hasil; kA = k; onA = on; sA = s; mA = m; return (hasil = m ? rakit(k, m) : B[k]);
}
