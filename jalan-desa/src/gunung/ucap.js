// The speech card and the note of the career mode. Nothing in here does anything in casual mode, and nothing runs for a picture.
// buka(d): a card with who speaks, one or two sentences and one button, a view (`ucap`) of the screen #karier. The bike stands and every clock of the jobs waits, as with the phone, because the ride does not step. A, Enter and a tap press the button; B and Escape do the same as the button, so nobody is caught behind it.
//   d: { ikon, siapa, teks, lagi: a second sentence or none, upah: rupiah or none, tombol: the word on the button, run: what happens when the card has gone and the ride is back }. Texts are taken as tulis() takes them.
//   It returns false where no card can open now (a scene, a fall, another screen). So the caller keeps its own state and asks again a moment later; what must outlive a reload it has to save before it asks (tugas.js: usai, ketemu; kejadian.js: karier.s.titip).
// catatan(): a note at the top of the ride for some seconds: nothing to press, the ride goes on. Asked for while a panel is open it waits for the ride.
import { ikon, rupiah } from './karier.js';
import { tulis } from './bahasa.js';
const $ = (id) => document.getElementById(id), buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; };
const TAHAN = 400; // ms in which a press does not close a new card: the finger was still on the brake

export class Ucap {
  constructor(k) { this.k = k; this.cat = null; }
  boleh() { const { k } = this; return k.on && k.g.di() && !k.adegan && k.g.P.down <= 0; }
  buka(d) { if (!this.boleh()) return false; this.hapus(); this.k.g.bunyi(); this.k.buka('ucap', d); return true; }
  lukis(d, G) { // called by karier.lukis(); returns the button to select
    $('kTutup').hidden = true; const go = buat('button', 'go uGo', kata('span', '', d.tombol), buat('kbd', 'gp A', 'A')); go.dataset.l = 'ucap'; go.onclick = () => this.k.mundur();
    G.replaceChildren(buat('div', 'uC', ikon(d.ikon), buat('div', 'uT', kata('b', '', d.siapa), kata('p', '', d.teks), ...(d.lagi ? [kata('small', '', d.lagi)] : []))), buat('div', 'uB', ...(d.upah == null ? [] : [buat('span', 'kH bebas', '+' + rupiah(d.upah))]), go)); return go;
  }
  tutup(d) { const { k } = this; if (performance.now() - k.bukaT < TAHAN) { k.lihat = 'ucap'; return; } k.g.tutup(); d.run?.(); } // from karier.mundur(), by way of tugas.mundur()

  // ---------- the note ----------
  catatan(ik, judul, a, b = null, ms = 6000, milik = 'tugas') { /* milik: whose it is, so that the end of a job does not take the note of an event away */ this.hapus(); this.milik = milik; this.cat = [ik, judul, a, b, ms]; this.detak(); }
  detak() { // four times a second while riding: a note that waits comes when the ride is there and the message of a place has gone, which has the same spot on a phone
    if (!this.cat || !this.k.g.di() || $('toast').classList.contains('on')) return; const [ik, judul, a, b, ms] = this.cat; this.cat = null;
    let e = $('tgK'); if (!e) { e = buat('div', ''); e.id = 'tgK'; $('hud').append(e); } e.replaceChildren(ikon(ik), buat('div', '', kata('b', '', judul), kata('span', '', a), ...(b ? [kata('i', '', b)] : []))); e.style.animationDuration = ms + 'ms'; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); clearTimeout(this.catT); this.catT = setTimeout(() => e.classList.remove('on'), ms);
  }
  hapus(milik) { if (milik && milik !== this.milik) return; this.cat = null; $('tgK')?.classList.remove('on'); } // its job is over
}
