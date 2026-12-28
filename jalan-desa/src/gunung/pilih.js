// Bike selection (screen #pilih), opened from the start menu: one bike stands large in the world, left and right step through all bikes, up and down (or the shoulder buttons) jump to the next kind.
// The page never waits for a model: a bike is loaded only after the choice has rested for a moment, its silhouette stands there until then, and afterwards the files of the next one are fetched. Only "Pilih" stores the choice.
import { tulis, atribut, koma } from './bahasa.js';
import { JENIS, URUT, jenis, siluet, namai } from './siluet.js';
const $ = (id) => document.getElementById(id), JK = Object.keys(JENIS), DIAM = 220; // ms of rest before a model is loaded
const garis = (v) => { const e = document.createElement('i'); e.style.setProperty('--v', v); return e; };
export class Pilih {
  // g: { BIKES, G, opt, ada(k) model ready, muat(k) fetches the files, pasang(k, simpan) puts the bike in the world, show, select, tetangga (false: do not fetch the next one) }
  constructor(g) {
    this.g = g; this.on = false; this.k = null; this.siap = false; this.jam = 0;
    const V = Object.values(g.BIKES), maks = (f) => Math.max(...V.map(f)); this.skala = { top: maks((b) => b.top), acc: maks((b) => b.acc), flick: maks((b) => b.flick) };
    $('pJenis').replaceChildren(...JK.map((j) => { const e = document.createElement('button'), s = document.createElement('span'); e.dataset.j = j; e.tabIndex = -1; tulis(s, JENIS[j][0]); atribut(e, 'title', JENIS[j][0]); e.append(siluet(j), s); e.onclick = () => { if (jenis(this.k) !== j) this.ke(JENIS[j][1][0]); g.select($('pOk')); }; return e; }));
    $('pKiri').onclick = () => { this.langkah(-1, 0); g.select($('pOk')); }; $('pKanan').onclick = () => { this.langkah(1, 0); g.select($('pOk')); }; $('pOk').onclick = () => this.pilih(); $('pBatal').onclick = () => this.batal(); this.tombol();
  }
  // the button in the start menu: kind, name and what it does
  tombol() { const k = this.g.opt.bike, b = this.g.BIKES[k], e = $('motorGo'); namai($('motorN'), k, b.name); tulis($('motorJ'), JENIS[jenis(k)][0]); atribut(e, 'title', b.note); if (e.dataset.j !== jenis(k)) { e.dataset.j = jenis(k); e.querySelector('.slt')?.remove(); e.prepend(siluet(jenis(k))); } e.onclick = () => this.buka(); }
  buka() { const { G, opt, show } = this.g; this.lama = this.k = opt.bike; this.on = true; G.state = 'pilih'; show('pilih'); this.lukis(); this.tunggu(!this.g.ada(this.k)); }
  tutup() { const { G, show, select } = this.g; clearTimeout(this.jam); this.on = false; this.tombol(); G.state = 'menu'; show('menu'); select($('motorGo')); }
  pilih() { if (!this.on) return; const k = this.k; Promise.resolve(this.g.pasang(k, true)).catch(() => this.g.pasang(this.lama, true)).then(() => this.tombol()); this.tutup(); }
  batal() { if (!this.on) return; if (this.g.opt.bike !== this.lama) this.g.pasang(this.lama, false); this.tutup(); }
  langkah(dx, dy) { if (dx) this.ke(URUT[(URUT.indexOf(this.k) + dx + URUT.length) % URUT.length]); else if (dy) this.ke(JENIS[JK[(JK.indexOf(jenis(this.k)) + dy + JK.length) % JK.length]][1][0]); }
  ke(k) { this.k = k; this.lukis(); clearTimeout(this.jam); if (this.g.ada(k)) this.muat(k); else { this.tunggu(true); this.jam = setTimeout(() => this.muat(k), DIAM); } }
  async muat(k) {
    try { await this.g.muat(k); if (!this.on || this.k !== k) return; await this.g.pasang(k, false); if (!this.on || this.k !== k) return; this.tunggu(false); }
    catch { if (this.on && this.k === k) tulis($('pTeks'), 'Motor ini belum bisa dimuat'); return; }
    this.jam = setTimeout(() => { const n = URUT[(URUT.indexOf(k) + 1) % URUT.length]; if (this.on && this.k === k && !this.g.ada(n)) Promise.resolve(this.g.muat(n)).catch(() => {}); }, 700);
  }
  tunggu(ya) { this.siap = !ya; $('pTunggu').hidden = !ya; if (!ya) return; tulis($('pTeks'), 'Memuat…'); const e = $('pTunggu'), j = jenis(this.k); if (e.dataset.j !== j) { e.dataset.j = j; e.querySelector('.slt')?.remove(); e.prepend(siluet(j)); } }
  lukis() {
    const k = this.k, b = this.g.BIKES[k], j = jenis(k), L = JENIS[j][1], S = this.skala; namai($('pNama'), k, b.name); tulis($('pNote'), b.note); tulis($('pKel'), JENIS[j][0]); $('pUrut').textContent = `${L.indexOf(k) + 1}/${L.length}`; const o = $('pLogo'); if (o.dataset.j !== j) { o.dataset.j = j; o.replaceChildren(siluet(j)); }
    for (const e of $('pJenis').children) { const ini = e.dataset.j === j; e.setAttribute('aria-pressed', ini); if (ini) e.scrollIntoView({ block: 'nearest', inline: 'center' }); }
    const angka = [['pTop', b.top / S.top, () => Math.round(b.top * 3.6) + ' km/h'], ['pAcc', b.acc / S.acc, () => koma(b.acc.toFixed(1)) + ' m/s\u00b2'], ['pLin', b.flick / S.flick, '']]; for (const [id, v, t] of angka) { const e = $(id); if (!e.firstChild) e.append(garis(v), document.createElement('b')); e.firstChild.style.setProperty('--v', v.toFixed(3)); tulis(e.lastChild, t); }
    tulis($('pGigi'), b.cvt ? 'Otomatis' : ['{0} gigi', b.gears]);
  }
  // called for every picture while the screen is open: the bike alone, larger than in the start menu, above the text
  kamera(camera, P, putar, tanah) {
    const a = P.yaw + 0.95 + putar, r = 4, l = innerWidth / innerHeight; camera.fov = 2 * Math.atan(0.31 * Math.max(1, 1.45 / l)) * 180 / Math.PI;
    camera.position.set(P.x + Math.sin(a) * r, Math.max(P.y + 1.2, tanah(P.x + Math.sin(a) * r, P.z + Math.cos(a) * r) + 0.7), P.z + Math.cos(a) * r); camera.lookAt(P.x, P.y + 0.3, P.z);
  }
}
