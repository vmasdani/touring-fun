/* Photo mode and its lamp switch: python tools/shot.py --port 8101 --path "/?x=1" --w 1920 --h 1080 --js @tools/cek_foto.js --load 90 --out .work/shots/foto.png
   Six pictures of the own bike on one sheet: from the front and from behind at night, from the front by day, each with the lamps on and off. Returns the strength of the headlamp light in both states
   (off must be 0: the light is never removed) and whether the lamps are on again after leaving the mode. */
const g = __g, w = (ms) => new Promise((r) => setTimeout(r, ms)), P = g.P, F = g.foto, spot = g.scene.children.find((o) => o.isSpotLight), out = { spot: [] };
const o = document.createElement('canvas'); o.width = 1920; o.height = 1080; o.style.cssText = 'position:fixed;left:0;top:0;width:100vw;height:100vh;z-index:99999'; const x = o.getContext('2d'); x.font = '700 26px sans-serif'; let n = 0;
const ambil = async (t) => { await w(500); g.draw(0); x.drawImage(g.renderer.domElement, (n % 3) * 640, Math.floor(n / 3) * 360, 640, 360); x.fillStyle = '#000'; x.fillText(t, (n % 3) * 640 + 13, Math.floor(n / 3) * 360 + 33); x.fillStyle = '#fff'; x.fillText(t, (n % 3) * 640 + 12, Math.floor(n / 3) * 360 + 32); n++; out.spot.push(+spot.intensity.toFixed(1)); };
const dari = (k, h) => { F.pos.set(P.x + Math.sin(P.yaw) * 4.6 * k, P.y + h, P.z + Math.cos(P.yaw) * 4.6 * k); F.e.set(-0.12, P.yaw + (k < 0 ? Math.PI : 0), 0); };
g.opt.cars = 0; g.waktu.speed = 0.0001; g.waktu.set(20.5); await w(1500); F.enter(); out.state = g.G.state; await w(600);
dari(1, 1.2); await ambil('night, front, on'); F.lamp(); out.said = document.getElementById('fJudul').textContent; await ambil('night, front, off'); F.lamp(); dari(-1, 1.5); await ambil('night, rear, on'); F.lamp(); await ambil('night, rear, off');
F.leave(); out.afterLeave = g.G.padam; g.waktu.set(10); await w(1500); F.enter(); await w(600); dari(1, 1.2); await ambil('day, front, on'); window.dispatchEvent(new KeyboardEvent('keydown', { code: 'KeyL' })); out.keyL = g.G.padam; await ambil('day, front, off'); F.leave(); await w(600); out.spotAfter = +spot.intensity.toFixed(1); out.padam = g.G.padam;
document.body.appendChild(o); await w(300); return out;
