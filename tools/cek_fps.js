// The rows Resolusi and Batas FPS of the tab Grafik (setSkala, setBatas and the loop in main.js). Every line is "ok" or "FAIL" with what was compared.
//   python tools/cek.py --port 8101 fps                       the checks
//   python tools/cek.py --port 8101 fps --path "/?lihat=1" --w 740 --h 360     only the picture of the tab
const g = __g, { G, renderer } = g, $ = (id) => document.getElementById(id), L = [], ok = (c, x) => L.push((c ? 'ok   ' : 'FAIL ') + x), tunggu = (ms) => new Promise((r) => setTimeout(r, ms)), q = new URLSearchParams(location.search);
const tekan = (id, v) => [...$(id).children].find((b) => b.value === String(v)).click(), pilih = (id) => [...$(id).children].filter((b) => b.getAttribute('aria-pressed') === 'true').map((b) => b.value).join(), simpan = (k) => { for (let i = 0; i < localStorage.length; i++) { try { const o = JSON.parse(localStorage.getItem(localStorage.key(i))); if (o && typeof o === 'object' && 'grafik' in o && k in o) return o[k]; } catch { /* not ours */ } } return null; }; // the game keeps its settings as one object under one key
const menu = async () => { g.toMenu(); await tunggu(400); [...$('mTab').children].find((b) => b.value === 'grafik').click(); await tunggu(300); };
if (q.get('lihat')) { await menu(); return { L }; }
const fps = async (s) => { await tunggu(1800); const a = []; for (let i = 0; i < s; i++) { await tunggu(1600); a.push(G.fps); } return a; }, maks = renderer.getPixelRatio();
await menu(); ok($('skala').offsetParent && $('fps').offsetParent, 'both rows show on the tab Grafik'); ok(pilih('skala') === '0' && pilih('fps') === '0', `a fresh game has both on Otomatis: "${pilih('skala')}", "${pilih('fps')}"`);
const nav = [...document.querySelectorAll('.screen.on button')].filter((b) => b.offsetParent && !b.disabled && !b.closest('.tabp:not(.on)')); ok([...$('skala').children, ...$('fps').children].every((b) => nav.includes(b)), 'a gamepad reaches all eight buttons');
for (const v of [0.5, 0.8, 1]) { tekan('skala', v); await tunggu(120); const p = renderer.getPixelRatio(); ok(Math.abs(p - Math.max(0.35, maks * v)) < 0.01 && pilih('skala') === String(v), `Resolusi ${v * 100}%: the scale is ${p.toFixed(3)} of ${maks.toFixed(3)} at the start`); }
tekan('skala', 0.5); tekan('fps', 30); await tunggu(100); g.start?.(); await tunggu(800); if (G.state !== 'play') $('go')?.click(); await tunggu(600);
{ const a = await fps(4), p = renderer.getPixelRatio(); ok(a.every((f) => f > 25 && f < 34), `limit 30 while riding: ${a.map((f) => f.toFixed(1)).join(', ')} pictures a second (state ${G.state})`); ok(Math.abs(p - maks * 0.5) < 0.01, `a fixed scale stays through six seconds of riding: ${p.toFixed(3)}`); }
tekan('fps', 60); { const a = await fps(3); ok(a.every((f) => f > 50 && f < 64), `limit 60: ${a.map((f) => f.toFixed(1)).join(', ')}`); }
tekan('skala', 0); tekan('fps', 30); { const p0 = renderer.getPixelRatio(), a = await fps(5), p = renderer.getPixelRatio(); ok(p >= p0 - 0.01, `Otomatis with limit 30 does not take 30 pictures a second for a slow machine: scale ${p0.toFixed(3)} then ${p.toFixed(3)}, ${a.map((f) => f.toFixed(1)).join(', ')}`); }
ok(simpan('skala') === 0 && simpan('fps') === 30, `both are stored: ${JSON.stringify([simpan('skala'), simpan('fps')])}`);
tekan('fps', 0); { const a = await fps(2); ok(a.every((f) => f > 50), `Otomatis again follows the screen: ${a.map((f) => f.toFixed(1)).join(', ')}`); ok(pilih('fps') === '0', 'and the row shows it'); }
return { gagal: L.filter((l) => l.startsWith('FAIL')).length, dari: L.length, L };
