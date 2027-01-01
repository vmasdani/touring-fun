/* The riding help at full throttle: does the bike stay on the road, and how much does it weave. Run it before and after a change to the lean or to bantu.js and compare.
   python tools/shot.py --port 8101 --place sentul --path "/?motor=zx6r&detik=60" --js @tools/cek_bantu.js --load 120
   Steps the game by hand with the throttle held open (G.auto) and the help on, so two runs of one version give the same numbers (no traffic).
   Returns per place: km/h on average and at most, the share of steps off the road, falls, and the lean travelled per second in rad (weaving makes it larger). tempat: more places, comma separated, after the one of --place. */
const g = __g, P = g.P, G = g.G, w = (ms) => new Promise((r) => setTimeout(r, ms)), Q = new URLSearchParams(location.search), dt = 1 / 60, out = {}, r2 = (v) => +v.toFixed(2);
g.opt.steer = true; g.opt.cars = 0; g.traffic?.fill?.(0, P.s); await g.setBike(Q.get('motor') || 'zx6r'); await w(500);
const lari = async (nama) => { G.manual = true; G.auto = () => ({ x: 0, g: 1, b: 0, y: 0 }); let n = 0, luar = 0, jatuh = 0, vs = 0, vm = 0, jl = 0, l0 = P.lean, d0 = P.down > 0; const N = Math.round(+(Q.get('detik') || 60) / dt);
  for (let i = 0; i < N; i++) { g.step(dt); n++; if (!P.onRoad) luar++; const d = P.down > 0; if (d && !d0) jatuh++; d0 = d; const v = Math.abs(P.v); vs += v; vm = Math.max(vm, v); jl += Math.abs(P.lean - l0); l0 = P.lean; if (i % 600 === 599) await w(0); }
  out[nama] = { kmj: r2((vs / n) * 3.6), maks: r2(vm * 3.6), luar: r2(luar / n), jatuh, goyang: r2(jl / (n * dt)) }; G.auto = null; G.manual = false; };
await lari('awal'); for (const t of (Q.get('tempat') || '').split(',').filter(Boolean)) { const p = g.PLACES.find((q) => q.id === t); if (!p) { out[t] = 'no place'; continue; } g.teleport(p.s, p.name, p.free); await w(2500); await lari(t); }
return JSON.stringify(out);
