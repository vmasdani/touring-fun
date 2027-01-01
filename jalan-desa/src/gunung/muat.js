// What the player sees while something is loaded or built: the bar and the line of the first loading screen (#load), and the steps on the dark screen of a jump and in the tunnel (#fade, #lorong).
// Building holds the page, so everything that must keep moving meanwhile is moved by the compositor: the bar is a transition of transform, the road marks and the lamps are CSS animations (index.html).
// index.html starts this file, and this file starts main.js: it is there early and also reports the files of the program.
import { tulis, koma } from './bahasa.js';
const $ = (id) => document.getElementById(id);
// one picture of the browser, so that a text just written is seen before a long step. Not in a page nobody looks at: there are no pictures there
export const bingkai = () => document.hidden ? Promise.resolve() : new Promise((r) => { const a = setTimeout(r, 500); requestAnimationFrame(() => { clearTimeout(a); setTimeout(r); }); });

// ---------- first loading screen ----------
// Kinds of files: text, number of files, share of the bar for all of them, which addresses. The line names the first kind that is not complete. A number that has gone out of date only makes the bar a little uneven.
const BERKAS = {
  tekstur: ['Memuat tekstur, {0} dari {1}', 12, 600, /assets\/textures\//],
  tanaman: ['Memuat gambar pohon dan tanaman, {0} dari {1}', 2, 300, /assets\/veg\./],
  motor: ['Memuat motor dan pengendara, {0} dari {1}', 8, 500, /models\/(p|rl|jk)_/],
  orang: ['Memuat model orang, {0} dari {1}', 11, 500, /models\/(h\d|people|w_helm)/],
  kendaraan: ['Memuat model kendaraan, {0} dari {1}', 36, 1600, null], // counted by satu(): a vehicle is two files
  gedung: ['Memuat gedung Jakarta, {0} dari {1}', 7, 500, /models\/jkt_/],
  langit: ['Memuat gambar langit, {0} dari {1}', 3, 300, /assets\/sky\//],
};
// Steps of building: text, working time in ms (only the proportions matter, the speed of the device is measured while loading)
const LANGKAH = {
  gunung: ['Membentuk pegunungan', 140], pandang: ['Mencari pemandangan', 15], jalan: ['Membangun jalan', 60], tepi: ['Memasang pagar dan rambu jalan', 230], hutan: ['Menanam hutan', 2000], kota: ['Membangun kota Jakarta', 1840], laut: ['Mengisi laut', 30], pantai: ['Merapikan pantai', 15], tanah: ['Membentuk tanah dan bukit', 1330],
  langit: ['Menyiapkan langit dan cahaya', 660], orang: ['Menempatkan orang di jalan', 300], peta: ['Menggambar peta', 170], sekitar: ['Menanam rumput dan mengisi lalu lintas', 390], warna: ['Menyiapkan warna dan cahaya, {0} dari {1}', 3400], lampu: ['Memanaskan mesin dan lampu', 4100],
};
const TUNGGU = { gedung: 'laut', langit: 'tanah' }, lewat = new Set(); // these files are asked for only after that step
// The files of the program, and with them the roads of all regions, which are worked out as soon as the last of these files is there: no moment between the two, so one text for both and a bar that already runs on for the time of the second
const PROGRAM = 500, HITUNG = 4200, jumlah = {}, total = PROGRAM + HITUNG + [...Object.values(BERKAS).map((b) => b[2]), ...Object.values(LANGKAH).map((l) => l[1])].reduce((a, b) => a + b, 0);
const ACUAN = 3; // rounds a millisecond of that sum on the laptop of the table, in a page that has just started
let awal = -1e9, program = 0, pr = 0 /* part of PROGRAM and HITUNG that is done */, mulai = false, usai = false, siap = 0 /* work done, in the unit of the tables */, kini = null /* the step at work */, laju = (() => { const a = performance.now(); let n = 0, x = 0, b; do { for (let i = 0; i < 2000; i++) x += Math.sin(i * 0.37 + x) * Math.sqrt(i); n++; } while ((b = performance.now()) - a < 4); return Math.min(8, Math.max(0.7, ACUAN / (n / (b - a)))); })() /* time a step takes against the table: first guessed from a short sum, then measured on the steps */, tampil = 0;
const kabar = (x) => { if (!usai && !window.__err) for (const e of ['lMsg', 'pMsg']) tulis($(e), x); }; // __err: the message of a failed load stays. pMsg and pBar: the same line and bar on the portrait screen of a phone (#putar), which lies over this one
// moves the bar to v and lets it creep on by at most `lebih`, which is less than what the present work is worth: so it never stands still, never runs ahead of the work and never goes back
function geser(v, lebih, detik) { const x = Math.min(1, (v + pr + lebih) / total); if (x <= tampil) return; tampil = x; for (const e of ['bar', 'pBar']) { const s = $(e).style; s.transition = `transform ${detik.toFixed(2)}s cubic-bezier(.2,.65,.45,1)`; s.transform = `translateX(${(x * 100 - 100).toFixed(2)}%)`; } }
function berkas() { // the line and the bar while files come in
  if (kini || usai) return; if (!mulai) { if (program) kabar(['Memuat program dan menghitung jalan, {0} berkas', program]); if (performance.now() - awal > 1500) { awal = performance.now(); geser(siap, HITUNG * 0.95, 6 * laju); } return; } /* not at every file: a movement started just before the page is held is never drawn */ const k = Object.keys(BERKAS).find((k) => (jumlah[k] || 0) < BERKAS[k][1] && (!TUNGGU[k] || lewat.has(TUNGGU[k]))); if (!k) return geser(siap, 0, 0.3);
  const [teks, n, w] = BERKAS[k]; kabar([teks, jumlah[k] || 0, n]); geser(siap, (w / n) * 0.9, 5);
}
export function satu(k) { const [, n, w] = BERKAS[k], j = (jumlah[k] = (jumlah[k] || 0) + 1); if (j <= n) { siap += w / n; berkas(); } }
function tutup() { if (!kini) return; const t = performance.now() - kini.t; if (kini.w > 40) laju = laju * 0.5 + (t / kini.w) * 0.5; siap += kini.w; kini = null; berkas(); }
// Call and await it before a step that holds the page: writes its name and lets the bar run on for as long as the step will probably take. bagian: number of calls that make up the whole step.
export async function garap(k, bagian = 1) {
  if (usai) return; const [teks, w0] = LANGKAH[k], w = w0 / bagian; if (kini) tutup(); lewat.add(k); kini = { w, t: performance.now() }; kabar(teks); geser(siap, w * 0.95, Math.min(30, Math.max(0.25, (w * laju * 1.15) / 1000)));
  const ini = kini; await bingkai(); ini.t = performance.now(); setTimeout(() => { if (kini === ini) tutup(); }); // that timer waits until the step has let go of the page
}
// a step that runs beside the page, on the graphics card: berapa() gives [ready, all] and is asked until everything is ready, a minute at most
export async function tunggu(k, berapa) {
  const [teks, w] = LANGKAH[k], a = performance.now(); if (kini) tutup(); kini = { w: 0, t: a };
  for (;;) { const [j, n] = berapa(); kabar([teks, j, n]); geser(siap + (w * j) / n, (w / n) * 0.9, 1.5); if (j >= n || performance.now() - a > 60000) break; await new Promise((r) => setTimeout(r, 50)); } siap += w; kini = null;
}
// Megabytes that came over the network, on a line of their own below the step (lUnduh, pUnduh): a first visit fetches about KIRA MB and the player should see that it moves. transferSize is 0 for a file out of the browser's store, so a later visit shows no such line.
// KIRA: what a first visit fetched until the menu, measured on the live site (tools/cek_unduh.py). Out of date it only makes "sekitar" less true; past it the line names no total.
const KIRA = 56; let unduh = 0, unduhT = -1e9;
function terunduh(b) { unduh += b; const mb = unduh / 1048576, saat = performance.now(); if (usai || window.__err || mb < 0.5 || saat - unduhT < 200) return; unduhT = saat; const a = () => koma(mb.toFixed(1)); for (const e of ['lUnduh', 'pUnduh']) tulis($(e), mb < KIRA * 0.98 ? ['Mengunduh {0} dari sekitar {1} MB', a, KIRA] : ['Mengunduh {0} MB', a]); }
export function selesai() { if (kini) siap += kini.w; kini = null; geser(total, 0, 0.2); usai = true; pantau?.disconnect(); document.body.classList.remove('memuat'); }
let pantau = null; try {
  pantau = new PerformanceObserver((q) => { for (const { name, transferSize } of q.getEntries()) {
    if (transferSize) terunduh(transferSize);
    if (/\.js($|\?)/.test(name) && !mulai) { program++; pr = PROGRAM * (1 - Math.exp(-program / 35)); berkas(); continue; }
    const k = Object.keys(BERKAS).find((k) => BERKAS[k][3]?.test(name)); if (!k) continue; if (!mulai) { mulai = true; pr = PROGRAM + HITUNG; } satu(k);
  } }); pantau.observe({ type: 'resource', buffered: true });
} catch { /* an old browser: the bar then moves by vehicles and steps only */ }
// ---------- the portrait screen of a phone (#putar) ----------
// It lies over everything, also over the first loading screen. So the phone is recognised here already (main.js does it again for its controls) and the button works from the first moment: main.js builds its menus late, just before steps that hold the page for seconds, and a press then seemed to do nothing.
// A press is answered at once (.sibuk, a turning ring that the compositor keeps moving); full screen and the turn to landscape follow, and the screen goes by its media rule. Where the browser refuses either, the screen asks to turn the phone (.tolak).
const root = document.documentElement, fsReq = root.requestFullscreen || root.webkitRequestFullscreen, fsOn = () => !!(document.fullscreenElement || document.webkitFullscreenElement), tegak = () => matchMedia('(orientation:portrait)').matches, putar = $('putar'), tombol = putar.querySelector('.go');
document.body.classList.add('memuat'); if (matchMedia('(pointer:coarse)').matches || (navigator.maxTouchPoints > 0 && /Android|iPhone|iPad|iPod|Mobile/i.test(navigator.userAgent))) document.body.classList.add('touch'); if (!fsReq) document.body.classList.add('nofs');
tombol.addEventListener('click', async () => {
  if (putar.classList.contains('sibuk')) return; putar.classList.add('sibuk'); const lepas = (gagal) => { putar.classList.remove('sibuk'); if (gagal && tegak()) putar.classList.add('tolak'); };
  try { if (!fsOn()) await fsReq.call(root, { navigationUI: 'hide' }); await screen.orientation?.lock?.('landscape'); setTimeout(() => lepas(true), 1500); /* still upright after that: no turn on this phone */ } catch { lepas(true); }
});
// The choice of an Android browser tab (#gerbang; index.html decides before the first picture and says why). The game starts with "Mainkan di browser", which is remembered for good; the download leaves the screen as it is. Upright, the same press also asks for the full landscape screen, which #putar would ask for next.
// A gamepad: left and right (or up and down) choose, A presses. main.js and its menus are not there yet.
function gerbang() {
  const h = document.documentElement; if (!h.classList.contains('gerbang')) return; const K = 'jalan-gunung', tb = [$('gbWeb'), $('gbApk')]; let pilih = 0, lama = -1, id = 0;
  return new Promise((lanjut) => {
    const pad = () => { id = requestAnimationFrame(pad); const p = [...(navigator.getGamepads?.() || [])].find(Boolean); if (!p) return; const b = (i) => p.buttons[i]?.pressed, x = p.axes[0] || 0, y = p.axes[1] || 0, kini = (b(0) ? 1 : 0) | (b(12) || b(14) || x < -0.6 || y < -0.6 ? 2 : 0) | (b(13) || b(15) || x > 0.6 || y > 0.6 ? 4 : 0), baru = lama < 0 ? 0 : kini & ~lama; if (lama < 0 || baru & 6) { if (baru & 6) pilih = baru & 2 ? 0 : 1; tb.forEach((e, i) => e.classList.toggle('sel', i === pilih)); } lama = kini; if (baru & 1) tb[pilih].click(); };
    tb[0].addEventListener('click', () => { cancelAnimationFrame(id); try { localStorage.setItem(K, JSON.stringify({ ...JSON.parse(localStorage.getItem(K) || '{}'), gerbang: 'web' })); } catch { /* private mode */ } try { sessionStorage.setItem(K + '-gerbang', '1'); } catch { /* the same */ } h.classList.remove('gerbang'); if (fsReq && tegak() && document.body.classList.contains('touch')) tombol.click(); lanjut(); }, { once: true }); pad();
  });
}
berkas(); (async () => { await bingkai(); await bingkai(); await gerbang(); await import('./main.js'); })(); // the game itself, once this screen has been drawn: with its files already in the browser's store it holds the page (roads of all regions) before the first picture, and the bar would stand still until it is done

// ---------- dark screen and tunnel ----------
const TIRAI = {
  tanah: 'Membentuk tanah dan bukit', permukaan: 'Menutup tanah dengan rumput dan batu', jalan: 'Membangun jalan', kampung: 'Membangun kampung', kota: 'Membangun kota', singgah: 'Membangun tempat singgah', hutan: 'Menanam hutan', laut: 'Mengisi laut dan danau', sekitar: 'Menyiapkan jalan di sekitarmu', lawan: 'Memuat motor lawan',
};
export function tirai(judul) { for (const k of ['fade', 'lorong']) { tulis($(k + 'T'), judul); tulis($(k + 'S'), ''); } }
export async function tahap(k) { for (const e of ['fadeS', 'lorongS']) tulis($(e), TIRAI[k]); await bingkai(); }
