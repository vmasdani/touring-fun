// The rider's phone: the one menu of the career mode. A phone held upright with six tiles, and behind each of them one list; nothing is deeper than that. Nothing in here shows or runs in casual mode.
// It is a view of the screen #karier (karier.js: lihat 'hp'), so the bike stands, B and Escape go back and the gamepad walks it like every other panel. data: { dari: 'ride', 'map' or 'menu' (where it was opened and where it closes to), hal: null for the tiles or a key of HAL, pilih: what is selected first }.
// It opens with the key I, a long press of Select, its button in the HUD, on the map screen and in the start menu. What the pages do is done by the others: jobs and the way to a service point by tugas.js, the tow by karier.js, the account by simpanan.js.
import { SITES, siteAt } from './terrain.js';
import { rute } from './arah.js';
import { ikon, tambahIkon, rupiah, spek, NAMA, kondisi, KONDISI } from './karier.js';
import { jenis, siluet } from './siluet.js';
import { tulis, atribut, saat } from './bahasa.js';
import { tanda } from './tombol.js';
const $ = (id) => document.getElementById(id), buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; }, hyp = Math.hypot;
const SARAN = { isi: ['Isi sekarang di tempat terdekat, sebelum mogok', 'Segera cari ESPEBEU atau bensin eceran terdekat', 'Isi di ESPEBEU berikutnya'], cas: ['Cas sekarang di tempat terdekat, sebelum mogok', 'Segera cari tempat cas atau tukar baterai terdekat', 'Cas di ESPEBEU berikutnya'], tenaga: ['Minggir, minum air, istirahat sejenak', 'Segera cari warung atau tempat istirahat terdekat', 'Mampir makan atau istirahat di warung berikutnya'] }; // what to do about a gauge in condition 0, 1 or 2 (kondisi() of karier.js); above that nothing
const YAKIN = 4000, CATATAN = 6, KUNING = 0.25, MERAH = 0.1; // ms: how long the red question waits for the second press; bookings in the wallet; the limits of karier.js

tambahIkon({
  hp: '<path d="M7 2h10a1.500 1.500 0 0 1 1.500 1.500v17A1.500 1.500 0 0 1 17 22H7a1.500 1.500 0 0 1-1.500-1.500v-17A1.500 1.500 0 0 1 7 2zM10.500 19h3"/><path fill="currentColor" stroke="none" d="M8 5h3.500v3.500H8zM12.500 5H16v3.500h-3.500zM8 9.500h3.500V13H8zM12.500 9.500H16V13h-3.500z"/>',
  kerjaan: '<path fill="currentColor" d="M3 8h18v12H3z"/><path d="M8.500 8V4.500h7V8"/>', motor2: '<circle cx="5.500" cy="16.500" r="3.500"/><circle cx="18.500" cy="16.500" r="3.500"/><path d="M5.500 16.500L9 11h6l3.500 5.500M15 11l-1.500-4H11M9 11L7 8.500H4.500"/>', cari: '<circle cx="10.500" cy="10.500" r="6.500"/><path d="M15.500 15.500L21 21"/>',
  bantuan: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="3.700"/><path d="M5.700 5.700l3.700 3.700M18.300 5.700l-3.700 3.700M5.700 18.300l3.700-3.700M18.300 18.300l-3.700-3.700"/>', akun: '<circle cx="12" cy="7.500" r="4"/><path d="M4 21c0-5 3.500-7.500 8-7.500s8 2.500 8 7.500"/>',
  karier: '<path d="M2.500 21H7.500v-4.500h5V12h5V7.500h4M4 11.500l8.500-8M8 3h5v5"/>', sampah: '<path d="M4 6.500h16M9 6.500V4h6v2.500M6 6.500l1 14h10l1-14M10 10.500v6M14 10.500v6"/>', pin: '<path d="M12 21.500S5 14.500 5 9.500a7 7 0 0 1 14 0c0 5-7 12-7 12z"/><circle cx="12" cy="9.500" r="2.500"/>',
});
const HAL = { kerjaan: ['kerjaan', 'Kerjaan'], dompet: ['dompet', 'Dompet'], motor: ['motor2', 'Motor'], cari: ['cari', 'Cari'], bantuan: ['bantuan', 'Bantuan'], akun: ['akun', 'Akun'] }; // tile: icon and word
const SEBAB = { bensin: 'pompa', cas: 'colok', baterai: 'tukar', makan: 'mangkuk', beli: 'dealer', jual: 'jual', modal: 'karier', tempat: 'pin', rute: 'lorong', sirkuit: 'piala', cap: 'pin', tugas: 'kerjaan', hadiah: 'piala', balapan: 'tiket', titip: 't_beli', oleh: 'oleh', kejadian: 'orang', derek: 'derek', pingsan: 'mangkuk', bengkel: 'bengkel' }; // the icon of a booking by its reason; any other: the wallet
Object.assign(SEBAB, { ajak: 'ajak' }); // inviting a friend (the icon is from simpanan.js)
export const LAYAN = [['spbu', 't_pompa'], ['mart', 't_toko'], ['warung', 't_mangkuk'], ['dealer', 'dealer']]; // what the page Cari looks for

// ---------- the button "Karier baru" ---------- the first press asks, in red and for a few seconds, the second one wipes. dasar(icon, word, press) makes the button in the style of its screen; the question outlives a redraw of that screen
let tanya = 0; export function tombolBaru(dasar, hapus) {
  let jam = 0; const b = dasar('karier', 'Karier baru', () => { const now = performance.now(); if (now < tanya) { if (now < tanya - YAKIN + 400) return; /* a double tap is no answer */ tanya = 0; gambar(); return hapus(); } tanya = now + YAKIN; gambar(); }), teks = b.querySelector('span, b'); b.classList.add('hN');
  const gambar = () => { clearTimeout(jam); const sisa = tanya - performance.now(), ya = sisa > 0; b.classList.toggle('yakin', ya); b.querySelector('.ik').replaceWith(ikon(ya ? 'sampah' : 'karier')); tulis(teks, ya ? 'Hapus karier?' : 'Karier baru'); if (ya) { b.style.setProperty('--d', sisa + 'ms'); jam = setTimeout(gambar, sisa + 20); } }; gambar(); return b;
}

export class Hp {
  // g: what main.js lends: karier, tugas, simpanan, P, BIKES, state() the state of the game, boleh() nothing runs that forbids a menu (a race, a fall, photo mode), peta() opens the map screen, tekanPeta() what Select does without the phone, namaku() the online name
  constructor(g) { this.g = g; this.k = g.karier; this.t = g.tugas; this.k.hp = this; this.tx = 0; this.tampil = ''; this.lihat = new Set(); this.balik = null; } // lihat: the offers already seen in the list; balik: where the account screen goes back to
  get buka_() { return this.g.state() === 'karier' && (this.k.lihat === 'hp' || (this.k.lihat === 'tugas' && !!this.k.data?.hp)); } // on the screen, also with the card of the running job
  get boleh() { const s = this.g.state(); return this.k.on && !this.k.g.sibuk() && !this.k.adegan && (s === 'menu' || ((s === 'play' || s === 'map') && this.g.boleh())); }
  buka(dari, hal = null, pilih = null) { if (this.boleh || (this.k.on && this.g.state() === 'karier')) this.k.buka('hp', { dari, hal, pilih }); }
  tutup() { const k = this.k, d = k.data?.dari; if (k.g.sibuk()) return; k.lihat = null; k.sibuk = 0; k.simpan(true); tanya = 0; if (d === 'map') return this.g.peta(); if (d === 'menu') { k.g.menu(); return k.g.select($('hpGo')); } k.g.tutup(); }
  tombol() { if (!this.k.on) return; if (this.buka_) return this.tutup(); const s = this.g.state(); if (s === 'play' || s === 'map') this.buka(s === 'map' ? 'map' : 'ride'); } // the key I
  select() { // the button Select of a gamepad, when it goes down, every picture: the phone in career mode, on the ride, on the map screen and in the start menu (Start is the map and the menu). In casual mode it is the map, as ever
    if (this.buka_) return this.tutup(); if (!this.k.on) return this.g.tekanPeta(); const s = this.g.state(); if (s === 'play' || s === 'map' || s === 'menu') this.buka(s === 'play' ? 'ride' : s);
  }
  mundur(d) { if (!d.hal) { this.k.data = d; this.tutup(); return true; } tanya = 0; this.k.buka('hp', { dari: d.dari, hal: null, pilih: d.hal }); return true; } // B, Escape, the button: from a page to the tiles, from the tiles out
  ke(hal) { const d = this.k.data; if (hal === 'akun' && this.g.simpanan.akun.ada) { this.balik = d; return this.g.simpanan.buka(); } this.k.buka('hp', { dari: d.dari, hal }); }

  // ---------- pages ---------- each fills G and returns what is selected first, or nothing
  lukis(d, A, G, J) {
    const k = this.k; $('karier').dataset.hal = d.hal || ''; A.append(kata('b', 'hJ', this.jam())); if (!d.hal) { J.replaceChildren(); A.append(buat('span', 'kU kW', ikon('dompet'), buat('b', '', rupiah(k.uang, true)))); A.lastChild.dataset.l = k.uang < 0 ? 3 : 0; const U = Object.keys(HAL).map((n) => this.ubin(n)); for (const e of U.slice(0, 3)) e.onpick = () => { G.scrollTop = 0; }; /* the first row of tiles keeps the gauges above it in view; select() has scrolled to the tile just before */ const K = this.keadaan(); G.classList.toggle('hDepan', K.length > 0); /* with the gauges the page starts at its top and scrolls (a centred grid that overflows cannot be scrolled to its top) */ G.replaceChildren(...K, ...U); return G.querySelector(`[data-l=${d.pilih || 'kerjaan'}]`); }
    const [ik, nama] = HAL[d.hal]; J.replaceChildren(ikon(ik), kata('span', '', nama)); return this[d.hal + 'H'](d, G, A) || G.querySelector('button:not(.mati)') || $('kTutup');
  }
  // What the gauges of the HUD mean, in words, at the top of the front page (the user wants it seen at once, not behind a tile): the condition of each in its colour, how far the tank or the battery still goes, what to do about a low one, and from two jobs in a row what the streak chip counts. Not on a circuit, where nothing is used
  keadaan() {
    const k = this.k; if (k.sirkuit) return []; const b = k.spek(k.s.motor), km = (k.isi * b.km).toFixed(k.isi * b.km < 10 ? 1 : 0), n = k.s.runtun > 0 ? Math.floor(k.s.runtun) : 0;
    const ukur = (u, v, sisa) => { const q = kondisi(v), a = k.alat(u), w = buat('p', 'hW', kata('em', '', KONDISI[u][q]), ...(sisa ? [buat('i', '', '~' + sisa)] : [])); a.dataset.k = w.dataset.k = q; const s = SARAN[u === 'isi' ? (k.listrik ? 'cas' : 'isi') : u][q]; if (s) w.append(kata('span', '', s)); return [buat('div', 'hU', a, buat('b', '', Math.round(v * 100) + '%')), w]; };
    return [...ukur('isi', k.isi, k.jauh(km * 1000, true)), ...ukur('tenaga', k.tenaga), ...(n > 1 ? [buat('p', 'hW hWa', ikon('api'), kata('em', '', ['{0} tugas beruntun', n]), kata('span', '', 'Putus kalau jatuh, telat, atau batal. Bayaran tidak berubah'))] : [])];
  }
  jam() { const h = this.t.jamKini(), m = Math.floor(h * 60 + 1e-6); return String(Math.floor(m / 60) % 24).padStart(2, '0') + ':' + String(m % 60).padStart(2, '0'); }
  tekan(e, f) { e.onclick = () => { if (performance.now() - this.k.bukaT < 300) return; if (e.classList.contains('mati')) { e.classList.remove('goyang'); void e.offsetWidth; e.classList.add('goyang'); return; } f(); }; return e; }
  ubin(n) { // a tile; its corner shows what waits there
    const k = this.k, [ik, nama] = HAL[n], e = buat('button', 'kT hT', ikon(ik), kata('b', '', nama)), baru = n === 'kerjaan' ? this.baru() : 0, l = k.sirkuit ? 0 : n === 'motor' ? this.tingkat() : n === 'bantuan' && k.isi < MERAH ? 2 : 0; e.dataset.l = n; if (l) e.dataset.w = l; if (n === 'kerjaan' && this.t.aktif) e.append(buat('i', 'hB biru', ikon('t_' + this.t.aktif.jenis))); else if (baru) e.append(buat('i', 'hB', String(baru))); else if (l) e.append(buat('i', 'hB l' + l, '!')); return this.tekan(e, () => this.ke(n));
  }
  baris(ik, nama, info, nilai, c = '') { const e = buat(c.includes('diam') ? 'div' : 'button', 'hR ' + c, ikon(ik, 'hI'), buat('span', 'hM', ...(nama ? [kata('b', '', nama)] : []), buat('span', 'hD', ...info)), ...(nilai ? [nilai] : [])); return e; } // a row: icon, name over small facts, a figure at the end
  fakta(ik, x, l) { const e = buat('span', 'hF', ikon(ik), typeof x === 'string' ? buat('b', '', x) : x); if (l) e.dataset.l = l; return e; }
  kosong(ik) { return buat('div', 'hK', ikon(ik), kata('b', '', 'Belum ada')); }

  kerjaanH(d, G) { // the running job first, then what people here offer
    const { k, t } = this, a = t.aktif, P = this.g.P, L = t.daftarT(), E = []; this.tandaiLihat(L);
    if (a) { const e = this.baris('t_' + a.jenis, t.kataJ(a.jenis), [this.fakta(a.tahap < 0 ? 'orang' : 't_tujuan', k.jauh(t.sisaJ())), ...(a.batas && a.tahap >= 0 ? [t.waktuE(a)] : [])], ikon('naik', 'hP'), 'kini'); e.dataset.l = 'aktif'; e.querySelector('.hM').append(kata('span', 'hC', t.cerita(a)[0])); E.push(this.tekan(e, () => k.buka('tugas', { dari: d.dari, hp: true }))); }
    L.forEach((o, i) => { const kurang = (o.harga || 0) > k.uang, mati = !!a || t.penuh(o) || kurang, e = this.baris('t_' + o.jenis, t.kataJ(o.jenis), [this.fakta('orang', k.jauh(o.d)), this.fakta('t_tujuan', k.jauh(o.jarak)), ...(o.harga ? [this.fakta('t_toko', rupiah(o.harga), kurang ? 2 : 0)] : [])], buat('span', 'kH bebas', '+' + rupiah(o.upah)), mati ? 'mati' : ''); e.dataset.l = 'job' + i; e.querySelector('.hM').append(kata('span', 'hC', t.cerita(o.o)[0])); if (o.batas || o.jam) e.querySelector('.hM b').append(ikon(o.jam || 'jam')); /* against the clock, or only at some hour */ if (mati) e.setAttribute('aria-disabled', true); E.push(this.tekan(e, () => { if (t.ambil(o.o, true)) { k.g.bunyi(); this.tutup(); } })); });
    G.replaceChildren(...(E.length ? E : [this.kosong('kerjaan')])); return G.querySelector('.hR:not(.kini):not(.mati)');
  }
  dompetH(d, G) { const k = this.k, s = buat('div', 'hS', ikon('dompet'), buat('b', '', rupiah(k.uang))); if (k.uang < 0) s.dataset.l = 3; G.replaceChildren(s, ...k.s.buku.slice(0, CATATAN).map(([w, n, sebab]) => { const t0 = new Date(w), e = this.baris(SEBAB[sebab] || 'dompet', '', [buat('span', '', [t0.getHours(), t0.getMinutes()].map((q) => String(q).padStart(2, '0')).join(':'))], buat('span', 'kH ' + (n < 0 ? 'utang' : 'bebas'), (n < 0 ? '' : '+') + rupiah(n)), 'diam'); return e; })); }
  motorH(d, G) { const k = this.k, m = k.s.motor, b = k.spek(m), km = (k.isi * b.km).toFixed(k.isi * b.km < 10 ? 1 : 0); const a = k.alat('isi'), e = k.alat('tenaga'); a.dataset.k = kondisi(k.isi); e.dataset.k = kondisi(k.tenaga); G.replaceChildren(buat('div', 'hG', siluet(jenis(m)), buat('b', '', this.g.BIKES[m].name)), buat('div', 'hU', a, buat('b', '', k.jauh(km * 1000, true))), buat('div', 'hU', e, buat('b', '', Math.round(k.tenaga * 100) + '%'))); }
  cariH(d, G) { // the nearest place of every kind; a press draws the way to it, a second one takes it away
    const { k, t } = this, L = t.terdekatS(LAYAN.map(([j]) => j)), E = L.map((q) => { const ini = t.diCari(q), ik = q.jenis === 'spbu' && k.listrik ? 't_colok' : LAYAN.find(([j]) => j === q.jenis)[1], e = this.baris(ik, NAMA[q.jenis], q.lain ? [this.fakta('lorong', kata('b', '', q.lain))] : [], buat('span', 'kH', k.jauh(q.m)), ini ? 'kini' : ''); e.dataset.l = q.jenis; e.setAttribute('aria-pressed', ini); return this.tekan(e, () => { t.cariKe(ini ? null : q); k.g.bunyi(); if (ini) return this.ke('cari'); this.tutup(); }); });
    G.replaceChildren(...(E.length ? E : [this.kosong('cari')]));
  }
  bantuanH(d, G, A) { // the tow and the push of karier.js, for a tank in the red. In the start menu there is no bike to fetch
    const k = this.k, perlu = k.isi < MERAH && !k.sirkuit && d.dari !== 'menu', L = k.ubinBantuan(perlu); if (d.dari === 'map') for (const e of L) e.addEventListener('click', () => perlu && k.g.buka('ride'), true); /* the bike still had its speed there */ G.replaceChildren(buat('div', 'hU', k.alat('isi')), ...L);
  }
  akunH(d, G) { const n = this.g.namaku(); G.replaceChildren(buat('div', 'hS', ikon('akun'), n ? buat('b', '', n) : kata('b', '', 'Tanpa akun')), tombolBaru((ik, x, f) => { const b = buat('button', 'hR', ikon(ik, 'hI'), kata('b', '', x)); b.dataset.l = 'baru'; b.onclick = () => { if (performance.now() - this.k.bukaT > 300) f(); }; return b; }, () => this.k.hapus())); } // only where there can be no account server: otherwise the tile opens the profile screen

  // ---------- its buttons ---------- amber: a gauge is low, or an offer that has not been seen yet; red: a gauge is in the red
  tingkat() { const v = Math.min(this.k.isi, this.k.tenaga); return v < MERAH ? 2 : v < KUNING ? 1 : 0; }
  kunci(q) { return q.L[0] + Math.round(q.x) + ',' + Math.round(q.z); }
  tandaiLihat(L) { if (this.lihat.size > 300) this.lihat.clear(); for (const o of L) this.lihat.add(this.kunci({ L: [o.jenis], x: o.o.dari.x, z: o.o.dari.z })); }
  baru() { const t = this.t; if (!this.k.on || t.aktif || !t.w) return 0; let n = 0; for (const q of t.tanda) if (q.tawar && t.wil(q.x, q.z) === t.w && !this.lihat.has(this.kunci(q))) n++; return n; }
  hud() { // for every picture; looked at four times a second, written only when something has changed
    if (!this.k.on || !this.E) return; const now = performance.now(); if (now < this.tx) return; this.tx = now + 250; const n = this.baru(), l = Math.max(this.k.sirkuit ? 0 : this.tingkat(), n ? 1 : 0), key = l + '|' + n; if (key === this.tampil) return; this.tampil = key; for (const b of this.E) { b.dataset.l = l; const i = b.querySelector('.hB'); i.textContent = n || ''; i.hidden = !n; }
  }
  pasang() { // once, when the menus are built: the button in the HUD, in the start menu and on the map screen
    const isi = (b, dari, ...lagi) => { b.replaceChildren(ikon('hp'), ...lagi, buat('i', 'hB')); b.querySelector('.hB').hidden = true; b.onclick = () => { b.blur(); this.buka(dari); }; atribut(b, 'aria-label', 'HP'); return b; }, e = buat('button', 'kU hpB'), m = buat('button', ''); e.id = 'hpBtn'; e.tabIndex = -1; m.id = 'hpGo';
    this.e = isi(e, 'ride', ...tanda('hp')); $('kHud').children[2].after(e); const s = $('kSaldo'), baris = buat('div', 'hpS'); s.before(baris); baris.append(isi(m, 'menu'), s); this.E = [e, m, isi($('hpPeta'), 'map', kata('b', '', 'HP'))];
    $('karier').addEventListener('click', (q) => { if (q.target === $('karier') && this.buka_ && performance.now() - this.k.bukaT > 300) this.tutup(); }); // a tap beside the phone
    saat(() => { if (this.k.lihat === 'hp' && this.g.state() === 'karier') this.k.lukis(); });
  }
}
