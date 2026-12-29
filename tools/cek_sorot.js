// Probe: the light that vehicle lamps throw on the road (fleet.sorot). Night, traffic moved to 13 to 48 m ahead of the rider, the rider's own lamp off so that it does not outshine them.
//   python tools/shot.py --port 8101 --place kelok --path "/?jam=21" --js @tools/cek_sorot.js --load 90 --out .work/shots/sorot.png
// Returns the number of vehicles and of patches drawn (ns).
const g = __g, w = (ms) => new Promise((r) => setTimeout(r, ms)), Q = new URLSearchParams(location.search); g.opt.mute = true; g.waktu.speed = 0.0001; g.waktu.set(+(Q.get('jam') || 21)); g.setGrafik('sedang'); g.G.view = 1; g.opt.cars = 90; g.traffic.fill(90, g.P.s); await w(1200);
const V = g.traffic.v.slice().sort((a, b) => Math.abs(a.s - g.P.s) - Math.abs(b.s - g.P.s)), keys = Object.keys(V[0] || {}); const same = V.filter((c) => c.dir > 0 || c.d > 0), opp = V.filter((c) => !same.includes(c));
if (same[0]) { same[0].s = g.P.s + 13; same[0].brake = 1; } if (same[1]) same[1].s = g.P.s + 30; if (opp[0]) opp[0].s = g.P.s + 22; if (opp[1]) opp[1].s = g.P.s + 48; await w(350); g.G.manual = true; g.G.padam = true; for (let i = 0; i < 6; i++) g.draw(0.004);
return { n: V.length, keys: keys.join(' '), same: same.length, opp: opp.length, ns: g.fleet && g.fleet.ns, lamp: g.world.weather.lamp };
