// Auto steer (the riding help, option `steer`): the bike follows the direction of the road it is on, in whatever lane it is, stays away from the edges and slows down before bends.
// The rider's own steering always counts. At walking pace, across a road, inside a city junction and away from any road there is no help.
import * as THREE from 'three';
import { locate, head, halfW, pos, MED, MED_W, SH, FAR, CITY0, siteAt, spurAt, linkInfo, paved } from './terrain.js';
import { streetsNear, streetE, onStreet, AT, leave, nodeAt } from './kota.js';
import { near, ISLES } from './simpang.js';
import { ruasDekat } from './pantai.js';
const G9 = 9.81, clamp = (v, a, b) => Math.max(a, Math.min(b, v)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, ang = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const loc = {}, V = new THREE.Vector3(), A = { key: null, d: 0 }; export const HELP = A; // the road followed now and the place across it that the bike is steered to
// Roads near the bike, each in its own direction: { key, d (metres to the right of the centre line), hw (half width the wheels may use), out (metres outside the surface), on (0 inside a junction .. 1),
// med (half width of a median to stay off, or 0), at(a) (heading a metres further on), open(side, a) (true where a side road joins on that side),
// stop(dir) (streets only: metres to the junction where this street ends with nothing straight on, in its own direction or against it) }
function main(P) {
  const l = locate(P.x, P.z, loc); if (!l) return null; const s = l.s, w = halfW(s);
  return { key: 'm', d: l.d, hw: w - 0.5, out: Math.abs(l.d) - w - SH, on: 1, med: P.x < FAR && MED[l.i] ? MED_W + 0.7 : 0, at: (a) => head(s + a), open: (side, a) => { for (const b of [0, a]) { pos(s + b, side * (w + SH + 2.6), 0, V); if (V.x > FAR ? paved(V.x, V.z) : streetE(V.x, V.z) < 0 || linkInfo(V.x, V.z) < 0 || near(V.x, V.z).length > 0) return true; } return false; } };
}
function ways(P) { const O = []; if (P.x > FAR || P.z < CITY0) return O; for (const q of near(P.x, P.z)) { const w = q.w, out = Math.abs(q.d) - w.hw; if (Math.abs(q.y - P.y) > 1.6 || out > 1) continue; O.push({ key: 'w' + w.id, d: q.d, hw: w.hw - 0.9, out, on: 1, med: 0, at: (a) => { const i = q.i + Math.round(a / w.step); return w.h[w.closed ? ((i % w.n) + w.n) % w.n : clamp(i, 0, w.n - 1)]; }, open: () => false }); } return O; }
// true when a street or a way goes on from node n for someone who arrives there over street e
const goesOn = (e, n) => { const h = leave(e, n) + Math.PI, [x, z] = nodeAt(n); return AT[n].some((f) => f !== e && Math.cos(leave(f, n) - h) > 0.8) || near(x, z).some((q) => Math.abs(Math.cos(q.w.h[q.i] - h)) > 0.8); };
function streets(P) { const O = []; if (P.x > FAR || P.z < CITY0) return O; for (const q of streetsNear(P.x, P.z, 24, (e) => !e.main)) { const e = q.e, t = q.t; O.push({ key: 'k' + e.k, d: q.d, hw: e.hw - 0.7, out: q.dist - e.hw, on: smooth(0, 5, Math.min(t - e.ja, e.L - t - e.jb)), med: 0, at: (a) => onStreet(e, clamp(t + a, 0, e.L)).h, open: () => false, stop: (dir) => ((e.go ||= [goesOn(e, e.a), goesOn(e, e.b)])[dir > 0 ? 1 : 0] ? 1e9 : dir > 0 ? e.L - t - e.jb : t - e.ja) }); } return O; }
// the streets of Pulau Golf and of the mangrove (pantai.js)
function pantai(P) { if (P.x > FAR || P.z < CITY0) return []; const L = ruasDekat(P.x, P.z, true); return L.filter((q) => q.out < 2).map((q) => { const R = q.R, m = (i) => (R.closed ? ((i % R.n) + R.n) % R.n : clamp(i, 0, R.n - 1)); return { key: 'p' + R.k, cabang: R.baru || (R.id === 'bakau' && L.some((o) => o.R.baru && o.out < 0.3)), d: q.d, hw: R.hw - 0.5, out: q.out, on: R.closed ? 1 : smooth(4, 13, Math.min(R.terus?.[0] ? 99 : q.t, R.terus?.[1] ? 99 : R.len - q.t)), med: 0, at: (a) => R.h[m(q.i + Math.round(a / R.step))], open: (side, a) => [0, a].some((b) => { const i = m(q.i + Math.round(b / R.step)), w = side * (R.hw + 2); return ruasDekat(R.x[i] - Math.cos(R.h[i]) * w, R.z[i] + Math.sin(R.h[i]) * w, true).some((o) => o.R !== R && o.out < 0); }), ...(R.closed ? {} : { stop: (dir) => (R.terus?.[dir > 0 ? 1 : 0] ? 1e9 : dir > 0 ? R.len - q.t : q.t) }) }; }); }
function spur(P) { const q = spurAt(siteAt(P.x, P.z), P.x, P.z); if (!q || q.d > 1) return null; const h = Math.atan2(q.L.ux, q.L.uz); return { key: 's', d: q.w, hw: q.hw - 0.8, out: q.d, on: smooth(2, 12, q.t - q.L.e), med: 0, at: () => h, open: () => false }; }
// metres straight ahead to the island of a roundabout, or 1e9
function isle(P) { let r = 1e9; if (P.x > FAR || P.z < CITY0) return r; const ux = Math.sin(P.yaw), uz = Math.cos(P.yaw); for (const [x, z, R] of ISLES) { const dx = x - P.x, dz = z - P.z, t = dx * ux + dz * uz, q = Math.abs(dx * uz - dz * ux); if (t > 0 && t < 200 && q < R + 1) r = Math.min(r, t - Math.sqrt((R + 1) ** 2 - q * q)); } return r; }
// the road the bike is on: of the roads under the wheels, the one that runs most like the bike does; the road of the moment before is kept when in doubt
// where the mangrove road parts from the road to the airport both run the same way for a while: there the rider's steering (x) picks the one that turns more to that side
const arah = (c, P, x) => { if (!c.cabang || Math.abs(x) < 0.12) return 0; const s = Math.cos(P.yaw - c.at(0)) >= 0 ? 1 : -1; return 0.6 * clamp(-6 * Math.sign(x) * ang(c.at(22 * s) + (s < 0 ? Math.PI : 0) - P.yaw), -1, 1); };
function road(P, x) {
  let F = null, best = -9; for (const c of [main(P), ...ways(P), ...streets(P), ...pantai(P), spur(P)]) { if (!c) continue; const sc = (c.out < 0.3 ? 2 : -0.25 * c.out) + Math.abs(Math.cos(P.yaw - c.at(0))) + (A.key && A.key.slice(0, -1) === c.key ? 0.3 : 0) + arah(c, P, x); if (sc > best) { best = sc; F = c; } }
  if (!F || F.out > 6) return null; F.dir = Math.cos(P.yaw - F.at(0)) >= 0 ? 1 : -1; return F;
}
let JL = null; // the road bantu() found in this step
// Where the rider looks: the road ahead, as auto steer follows it. O.a: rad to turn the head to see the place on the road about a second further on (in the sense of P.yaw; the mean heading of the stretch is the direction of its chord),
// O.w: how much that counts, 0..1 (nothing at walking pace, across a road, inside a junction and away from any road). cari: bantu() did not run in this step (auto steer is off), so the road is looked up here.
export function pandang(P, cari, O) {
  O.a = O.w = 0; const v = P.v; if (!(v > 1) || P.air || P.down > 0) return O; const F = cari ? road(P, 0) : JL; if (!F) return O;
  const dir = F.dir, b = dir < 0 ? Math.PI : 0, a = clamp(v, 6, 36) / 4; let t = 0; for (let i = 0; i < 4; i++) t += ang(F.at((i + 0.5) * a * dir) + b - P.yaw);
  O.a = t / 4; O.w = smooth(3, 7, v) * smooth(0.5, 0.8, Math.cos(ang(P.yaw - F.at(0) - b))) * F.on * (1 - smooth(2, 6, F.out)); return O;
}
// Changes the rider's input I = { x, g, b }. lean: the lean this bike may use here, gain: its turning force (both from main.js). Returns how much it helped, 0..1.
export function bantu(P, I, lean, gain) {
  const v = P.v; JL = null; if (!(v > 1) || P.air || P.down > 0) { A.key = null; return 0; } const F = (JL = road(P, I.x)); if (!F) { A.key = null; return 0; }
  const dir = F.dir, h = (a) => F.at(a * dir) + (dir < 0 ? Math.PI : 0), d = F.d * dir, err = ang(P.yaw - h(0)), on = smooth(3, 7, v) * smooth(0.5, 0.8, Math.cos(err)) * F.on * (1 - smooth(2, 6, F.out));
  // the edge: what counts is where the bike would end up if it turned back now (the lean takes a moment, then the sideways speed has to be taken away), so the help starts while the road is still wide enough
  const lim = Math.max(0.3, F.hw), vl = -v * Math.sin(clamp(err - ((G9 * gain * Math.tan(P.lean)) / v) * 0.4, -1.5, 1.5)) /* sideways speed once the lean it has now is taken back */, dp = d + vl * 0.45 + (vl * Math.abs(vl)) / (1.4 * G9 * gain * Math.tan(lean)), side = dp < 0 ? -1 : 1, fork = F.open(side * dir, v * 0.5 * dir), edge = fork ? 0 : smooth(lim - 1.6, lim, Math.abs(dp)) * on;
  // no line to hold: the bike stays where it is across the road and only follows the road's direction. A.d is the place it is steered to, which differs from its own only at an edge or beside the median
  A.key = F.key + (dir > 0 ? '+' : '-'); A.d = d; let lo = -Math.max(0, lim - 0.3), hi = -lo; if (F.med) { if (d < 0) hi = Math.min(hi, -F.med); else lo = Math.max(lo, F.med); } if (!(fork && I.x * side > 0.12)) A.d = clamp(A.d, Math.min(lo, hi), Math.max(lo, hi)); // a rider who steers into a side road is not pulled back
  // steering: the turn of the road itself plus a correction of the heading (and of the place, at an edge); the bike turns by leaning, so the wanted turn becomes a lean
  const a0 = v * 0.35, kc = ang(h(a0 + 3) - h(a0 - 3)) / 6, k = kc / Math.max(0.5, 1 + kc * d) /* the bend of the bike's own lane: wider than the centre line's on the outside, tighter on the inside */, om = v * k + 2.2 * ang(h(0) - clamp(Math.atan2(A.d - d, Math.max(7, v * 0.9) * (1 - 0.45 * edge)), -0.4, 0.4) - P.yaw), maxL = Math.min(lean, Math.atan((v * v) / (G9 * 3 * gain))), sx = clamp(Math.atan((-om * v) / (G9 * gain)) / maxL, -1, 1);
  A.on = on; A.edge = edge; let x = I.x; if (x * side > 0) x *= 1 - edge; I.x = clamp(x + sx * on * (1 - 0.65 * Math.abs(x)), -1, 1);
  // speed: no faster than the bends ahead allow, counted back from each bend with gentle braking
  const cap = G9 * gain * Math.tan(lean) * 0.6; let vm = 99; for (let a = 0, n = (v * v) / 7 + 14; a < n; a += 6) { const kk = Math.abs(ang(h(a + 3) - h(a - 3))) / 6; if (kk > 0.004) vm = Math.min(vm, Math.sqrt(cap / kk + 7 * Math.max(0, a - 4 - v * 0.4))); }
  { const r = Math.min(F.stop ? F.stop(dir) : 1e9, isle(P)); if (r < 1e8) vm = Math.min(vm, Math.sqrt(36 + 7 * Math.max(0, r - 6))); } // a street that ends, or a roundabout: slow enough to turn
  const o = v - vm; if (o > -1.5) { I.g *= 1 - on * (1 - clamp(-o / 1.5, 0, 1)); I.b = Math.max(I.b, clamp(o / 4, 0, 0.7) * on); }
  return on;
}
