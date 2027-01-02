/* Turn signals (SEIN in main.js, tools/sein.py): up to nine bikes, each from behind and from the front with its left signal lit. The glow must sit on the lamp.
   python tools/shot.py --port 8101 --path "/?motor=r3,cub,pcx" --place kilometernol --w 1920 --h 1080 --js @tools/cek_sein.js --load 90 --out .work/tmp/sein.png
   motor: keys of BIKES, nine at most; setir=0.5 turns the handlebar (rad): a pair on the front end goes with it, one on the fairing stays; jam=20 the hour.
   Returns per bike the class of #sein ('l' when the signal was lit). */
const g = __g, c = g.camera, w = (ms) => new Promise((r) => setTimeout(r, ms)), Q = new URLSearchParams(location.search), L = (Q.get('motor') || 'r3').split(','), P = g.P, out = {};
const COLS = 3, TW = 640, TH = 360, VIEWS = [[180, 0.95, 2.0, 0, 0.78, -0.6, 34], [0, 0.95, 2.0, 0, 0.8, 0.45, 34]];
let k = null; const ob = g.renderer.render.bind(g.renderer); const taruh = () => { c.position.set(k[0], k[1], k[2]); c.up.set(0, 1, 0); c.lookAt(k[3], k[4], k[5]); c.fov = k[6]; c.updateProjectionMatrix(); c.updateMatrixWorld(); }; g.renderer.render = (s, cam) => { if (k && cam === c) taruh(); ob(s, cam); };
const mulai = g.fleet.begin; g.fleet.begin = function (...a) { if (k) taruh(); return mulai.apply(this, a); };
const o = document.createElement('canvas'); o.width = 1920; o.height = 1080; o.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:99999'; const x = o.getContext('2d'); x.font = '700 20px sans-serif'; x.fillStyle = '#222'; x.fillRect(0, 0, 1920, 1080); g.opt.cars = 0; g.traffic?.fill?.(0, P.s); g.waktu.speed = 0.0001; g.waktu.set(+(Q.get('jam') || 10)); document.body.classList.add('playing');
const S = document.getElementById('sein'), nyala = async (n) => { for (let t = 0; t < n; t++) { if (S.className) return true; await w(25); } return false; };
for (let i = 0; i < L.length && i < 9; i++) {
  g.G.manual = false; await g.setBike(L[i]); await w(1500); P.v = 0; if (!(await nyala(40))) { document.getElementById('seinL').click(); await nyala(60); } const kelas = S.className; g.G.manual = true; P.v = 0; P.lean = 0; P.foot = 0; if (Q.get('setir')) P.setir = +Q.get('setir');
  const fx = Math.sin(P.yaw), fz = Math.cos(P.yaw), at = (lx, y, lz) => [P.x + lx * Math.cos(P.yaw) + lz * fx, P.y + y, P.z - lx * Math.sin(P.yaw) + lz * fz];
  for (let j = 0; j < 2; j++) { const [a, h, d, tx, ty, tz, f] = VIEWS[j], r = (a * Math.PI) / 180; g.G.view = 0; k = [...at(tx + Math.sin(r) * d, h, tz + Math.cos(r) * d), ...at(tx, ty, tz), f]; g.draw(0.0001); g.draw(0.0001); const cv = g.renderer.domElement, sc = TH / cv.height, sw = TW / 2 / sc; x.drawImage(cv, (cv.width - sw) / 2, 0, sw, cv.height, (i % COLS) * TW + j * TW / 2, Math.floor(i / COLS) * TH, TW / 2, TH); }
  const X = (i % COLS) * TW, Y = Math.floor(i / COLS) * TH; x.fillStyle = '#000'; x.fillText(L[i], X + 9, Y + 23); x.fillStyle = '#fff'; x.fillText(L[i], X + 8, Y + 22); out[L[i]] = kelas;
}
k = null; g.G.view = 0; document.body.appendChild(o); await w(300); return out;
