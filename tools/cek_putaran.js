/* One lap of a region with auto steer and a steady throttle, without waiting: python tools/shot.py --port 8101 --path "/?d=toba" --js @tools/cek_putaran.js --load 90
   Reports where the bike left the ground (P.air), fell (P.down) or stood still, and the largest step in height between two frames. `&balik=1` rides the other way round. */
const g = __g, T = await import('/jalan-desa/src/gunung/terrain.js'), Q = new URLSearchParams(location.search), st = g.SITES.find((q) => q.id === Q.get('d')), w = (ms) => new Promise((r) => setTimeout(r, ms)), P = g.P, L = st.n * T.DS, s0 = st.b * T.DS + 30;
g.opt.cars = 0; g.teleport(s0, 'x'); await w(7000); if (Q.get('balik')) { g.put(s0, true); await w(500); }
g.G.manual = true; g.G.auto = () => ({ x: 0, g: 0.75, b: 0 });
const out = { id: st.id, km: +(L / 1000).toFixed(2), air: [], down: [], still: [], step: 0, stepAt: 0, vmax: 0 }, at = () => Math.round(((P.s - st.b * T.DS) % L + L) % L); let run = 0, last = P.s, y = P.y, stuck = 0, n = 0;
for (; n < 60 * 60 * 14 && run < L + 60; n++) { g.traffic.v.length = 0; g.step(1 / 60); let d = P.s - last; if (d > L / 2) d -= L; if (d < -L / 2) d += L; run += Math.abs(d); last = P.s;
  const dy = Math.abs(P.y - y) - Math.abs(d) * 0.16; y = P.y; if (n > 60 && dy > out.step) { out.step = +dy.toFixed(2); out.stepAt = at(); } out.vmax = Math.max(out.vmax, Math.round(P.v * 3.6));
  if (P.air && (!out.air.length || Math.abs(out.air.at(-1) - at()) > 30)) out.air.push(at()); if (P.down > 0 && (!out.down.length || Math.abs(out.down.at(-1) - at()) > 30)) out.down.push(at());
  stuck = n > 240 && Math.abs(P.v) < 0.3 ? stuck + 1 : 0; if (stuck === 180) { out.still.push(at()); if (out.still.length > 4) break; g.put(P.s + (Q.get('balik') ? -25 : 25), !!Q.get('balik')); stuck = 0; }
  if (n % 240 === 0) { g.draw(0); await w(0); } }
g.G.manual = false; g.G.auto = null; out.rode = Math.round(run); out.minutes = +(n / 3600).toFixed(1); return out;
