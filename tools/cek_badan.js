/* The timing of the rider: head, body and bike into and out of a bend, the crouch against the throttle, and what the turned head costs.
   python tools/shot.py --port 8101 --place sentul --path "/?motor=r3&laju=18" --js @tools/cek_badan.js --load 120   (laju: the speed of the bend in m/s, held)
   Steps the game by hand (G.manual, __g.step) with a made-up input (G.auto), so the numbers do not depend on the frame rate.
   masuk: seconds until head (toleh), body and lean are half way, and their peak; keluar: seconds after letting go until each is half way back. The order must be body, bike going in and bike, body coming out; the head (toleh) follows the road ahead since 2027-01-02 (pandang() of bantu.js), not the stick, so its numbers here only show that.
   tuck: per phase [least, most, last crouch, speed]. ms: time per picture with the head straight and turned, in turns. */
const g = __g, P = g.P, G = g.G, w = (ms) => new Promise((r) => setTimeout(r, ms)), out = {}, dt = 1 / 60;
g.opt.steer = false; g.opt.cars = 0; await g.setBike(new URLSearchParams(location.search).get('motor') || 'r3'); await w(500); G.manual = true;
let I = { x: 0, g: 0, b: 0, y: 0 }; G.auto = () => ({ ...I });
const run = (s, f) => { for (let t = 0; t < s; t += dt) { g.step(dt); if (f) f(); } }, r2 = (v) => +v.toFixed(2);
// A: a bend to the right
const s0 = P.s, V = +(new URLSearchParams(location.search).get('laju') || 18); P.v = V; I = { x: 0, g: 0.5, b: 0, y: 0 }; run(1.5, () => { P.v = V; }); const A = []; let t = 0; const rec = () => { t += dt; P.v = V; A.push([t, P.steer, P.toleh, P.body, P.lean / g.maxLean(), P.onRoad ? 1 : 0]); };
I.x = 1; run(1.0, rec); I.x = 0; run(1.5, rec);
const naik = (k) => { const m = Math.max(...A.filter((a) => a[0] <= 1).map((a) => Math.abs(a[k]))); return [r2(A.find((a) => Math.abs(a[k]) >= m / 2)[0]), r2(m)]; }, turun = (k) => { const m = Math.abs(A.filter((a) => a[0] <= 1).pop()[k]); return r2(A.find((a) => a[0] > 1 && Math.abs(a[k]) <= m / 2)[0] - 1); };
out.masuk = { toleh: naik(2), body: naik(3), lean: naik(4) }; out.keluar = { toleh: turun(2), lean: turun(4), body: turun(3) }; out.diJalan = A.every((a) => a[5]); out.baris = A.filter((_, i) => i % 6 === 5).map((a) => a.slice(0, 5).map(r2).join(' '));
// B: the crouch
g.teleport(s0, 'x'); await w(300); G.manual = true; P.v = 14; I = { x: 0, g: 0, b: 0, y: 0 }; run(2); const B = {}; const fase = (n, s, i) => { I = { ...I, ...i }; let a = 9, b = -9; run(s, () => { a = Math.min(a, P.tuck); b = Math.max(b, P.tuck); }); B[n] = [r2(a), r2(b), r2(P.tuck), r2(P.v)]; };
fase('lepas', 0.5, {}); fase('sentak 0.2 s', 0.2, { g: 1 }); fase('lepas lagi', 0.6, { g: 0 }); fase('gas 0.5 s', 0.5, { g: 1 }); fase('gas 1 s', 0.5, {}); fase('gas 2 s', 1, {}); fase('gas 3 s', 1, {}); fase('rem 0.15 s', 0.15, { g: 0, b: 1 }); fase('rem 0.4 s', 0.25, {}); fase('rem 1 s', 0.6, {});
out.tuck = B; G.auto = null;
// C: what the turned head costs: the same picture with and without it, each drawn 150 times and finished
g.teleport(s0, 'x'); await w(300); G.manual = true; G.view = 0; Object.assign(P, { v: 12, foot: 0, lean: 0.5, steer: 1, body: 1 }); const gl = g.renderer.getContext(), ukur = (on) => { P.toleh = on; P.datar = on * 0.5; g.draw(0.0001); gl.finish(); const t = performance.now(); for (let i = 0; i < 150; i++) { g.draw(0.0001); gl.finish(); } return (performance.now() - t) / 150; }; const M = [[], []]; for (let n = 0; n < 4; n++) for (const on of [0, 1]) M[on].push(r2(ukur(on))); out.ms = { lurus: M[0], toleh: M[1] };
G.manual = false; return JSON.stringify(out);
