// The jobs of the career mode: what people offer, the steps of each kind, the pay, the job card and the fourth item of the HUD strip. Nothing in here does anything in casual mode.
// Every half map (Puncak, Jakarta) and every region has three offers at a time. They are drawn from the day (WIB), the area, the slot and a counter of that slot, so a second start on the same day shows the same ones. A taken or refused offer makes room for the next one after a while.
// A kind is one entry of KERJA: its mark, how an offer is drawn (buat), its steps (names from LANGKAH) and how its pay is worked out. A new kind needs nothing else. Souvenirs (OLEH) are no offer but a trade between the shops of the areas.
// main.js calls jalan() in every step, hud() for every picture, aksi() for the prompt, petaBawah(), petaAtas() and petaBesar() in the two map painters, jepret() when a picture was taken and daftar(), balapan() for a race. What shows in the world goes through g.dunia (see KOSONG), so the rules work without any of it.
// Kept in the entry `karier` of the stored settings as `tugas`: { hari, no: counter by slot, tunda: until when a slot is empty, aktif: the job, oleh: the goods on the bike, jumlah: jobs done by kind }.
import { X, Y, Z, DS, SH, BAR, DK, SITES, SPURS, siteAt, spurAt, nearestAny, wrap, pos, head, halfW, terr, groundAt } from './terrain.js';
import { rng } from '../road.js';
import { kini, undi, bibit } from './serempak.js';
import { nearestStreet, onStreet, streetE } from './kota.js';
import { ruasDekat } from './pantai.js';
import { Arah, rute, tetangga, BIRU, WARNA } from './arah.js';
import { ikon, tambahIkon, NAMA, rupiah, capTanda, NYATA, TANDA } from './karier.js';
import { jarakNyata } from './pindah.js';
import { jenis } from './siluet.js';
import { tulis, atribut, saat } from './bahasa.js';
import { Ucap } from './ucap.js';
const $ = (id) => document.getElementById(id), clamp = (v, a, b) => Math.min(b, Math.max(a, v)), hyp = Math.hypot, buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; }, bulat = (n, k = 1000) => Math.round(n / k) * k;
const KOTA = 2200, LINGKAR = 150, LAMPAU = 0.5, RUGI = 0.6, SELESAI = 4 * 6e4, TOLAK = 2 * 6e4; // KOTA: north of it the main map is Jakarta; LINGKAR: radius of the search circle; LAMPAU: share of the pay when late; RUGI: the whole pay needs this share of the way to be ridden (a jump on the map does not count); SELESAI, TOLAK: ms until a slot has a new offer
// The parcel to another city (antarkota). TARIF: rupiah for a real kilometre between the two areas (pindah.js). LAYAK: a destination is offered only when it pays this much for each metre of the game's roads on the way, because the areas are all about the same size in the game while the real distances differ by a factor of eight; below it an ordinary job would earn more in the same time. LONCAT: what is left of the pay when a part of the way was jumped. LANGKAHI: how many links away the destination lies
const TOKO_T = 5.8; // metres above the forecourt: the mark of a shop that a job asks for
const TARIF = 1500, LAYAK = 75, LONCAT = 0.25, LANGKAHI = [2, 4], MULUT = 160; // MULUT: this close to the end of a tunnel or ferry a new area was entered by riding
TANDA.antarkota = { kata: 'Kiriman antarkota', isi: 'M1.500 3h13v4h-13zM2.500 8.500h11v10h-11zM6 10.500v2h4v-2zM16 9l6.500 5-6.500 5z', garis: 'M4 21.500h14' }; tambahIkon({ t_antarkota: `<path fill="currentColor" stroke="none" fill-rule="evenodd" d="${TANDA.antarkota.isi}"/><path d="${TANDA.antarkota.garis}"/>` }); // its mark on the maps and in the panels: a parcel on its way

tambahIkon({
  orang: '<circle cx="12" cy="6" r="3.500" fill="currentColor"/><path fill="currentColor" d="M5 21v-4.500A5 5 0 0 1 10 12h4a5 5 0 0 1 5 4.500V21z"/>', jam: '<circle cx="12" cy="12.500" r="8.500"/><path d="M12 7.500v5l3.500 2M9.500 2h5"/>', centang: '<path stroke-width="3.200" d="M4 12.500l5.500 5.500L20 6.500"/>', silang: '<path stroke-width="3.200" d="M5.500 5.500l13 13M18.500 5.500l-13 13"/>',
  pagi: '<path d="M2.500 18.500h19M12 3v4M4.500 8l2.500 2M19.500 8L17 10M9.500 5L12 2.700 14.500 5"/><path fill="currentColor" d="M6.500 18.500a5.500 5.500 0 0 1 11 0z"/>', senja: '<path d="M2.500 18.500h19M12 2.700v4.500M4.500 8l2.500 2M19.500 8L17 10M9.500 5L12 7.300 14.500 5"/><path fill="currentColor" d="M6.500 18.500a5.500 5.500 0 0 1 11 0z"/>', malam: '<path fill="currentColor" d="M20 14.500A8.500 8.500 0 1 1 10.500 3.500a7 7 0 0 0 9.500 11z"/>',
  lorong: '<path fill="currentColor" fill-rule="evenodd" stroke="none" d="M2.500 21V12a9.500 9.500 0 0 1 19 0v9zM6.500 21h11v-8.500a5.500 5.500 0 0 0-11 0z"/><path d="M12 14.500v1.500M12 19v2"/>', oleh: '<path fill="currentColor" stroke="none" d="M3.500 12.500h7.500V21H3.500zM13 12.500h7.500V21H13zM2.500 7.500H11v3.500H2.500zM13 7.500h8.500v3.500H13z"/><path d="M12 7C9 7 6.500 6 7 4s4-1.500 5 3c1-4.500 4.500-5 5-3s-2 3-5 3z"/>',
  piala: '<path fill="currentColor" d="M7 3.500h10v6a5 5 0 0 1-10 0z"/><path d="M7 5H3.500q0 5 4 5M17 5h3.500q0 5-4 5M12 14.500V19M8 20.500h8"/>', tiket: '<path d="M3 7h18v3.500a1.800 1.800 0 0 0 0 3.500V17H3v-3a1.800 1.800 0 0 0 0-3.500zM14.500 7.500v9"/>', naik: '<path fill="currentColor" stroke="none" d="M12 5l8 12H4z"/>',
  dompet2: '<path d="M4 6h14v3H20.500v10.500H4zM20.500 12H15.500a2 2 0 0 0 0 4h5"/>', tas: '<path fill="currentColor" d="M4 9h16v11.500H4z"/><path d="M8.500 9V7a3.500 3.500 0 0 1 7 0v2"/>', topi: '<path fill="currentColor" d="M4 15.500a7.500 7.500 0 0 1 15 0z"/><path d="M3.500 17.500H21.500"/>', helm: '<path fill="currentColor" fill-rule="evenodd" stroke="none" d="M3 14a9 9 0 0 1 18-1v3h-8l-1.500 4H6a3 3 0 0 1-3-3zM12.500 10v3.200h6.300q-.8-3-3.300-3.200z"/>', kunci: '<circle cx="7.500" cy="12" r="4"/><path d="M11.500 12h10v3.500M17.500 12v3"/>', ponsel: '<path d="M7 2.500h10v19H7zM10.500 18.500h3"/>',
});
const BARANG = { dompet: ['dompet2', 'Dompet'], tas: ['tas', 'Tas'], topi: ['topi', 'Topi'], helm: ['helm', 'Helm'], kunci: ['kunci', 'Kunci'], ponsel: ['ponsel', 'Ponsel'] };
const BELANJA = [['Obat', 18e3], ['Popok bayi', 45e3], ['Beras 5 kg', 75e3], ['Payung', 35e3], ['Susu', 22e3], ['Minyak goreng', 20e3], ['Bohlam', 25e3], ['Galon air', 21e3]], BOTOL = 13e3; // what an errand fetches, and the bottle of petrol
// Who speaks on a card (ucap.js): the giver of a job, and who thanks at its end
const PEMBERI = { paket: 'Pengirim paket', antarkota: 'Pengirim paket', makanan: 'Penjual makanan', ojek: 'Calon penumpang', beli: 'Yang menitip', tolong: 'Rider yang mogok', hilang: 'Yang kehilangan', foto: 'Pemesan foto' };
const PENERIMA = { paket: 'Penerima paket', antarkota: 'Penerima paket', makanan: 'Pemesan makanan', ojek: 'Penumpang', beli: 'Yang menitip', tolong: 'Rider yang mogok', hilang: 'Yang kehilangan', foto: 'Pemesan foto' };
// How the rider knows whose the lost thing is. {0}: where to bring it. The number is always masked like this: real digits could be somebody's
const TANDA_MILIK = {
  kunci: 'Di gantungan kunci tertulis: "Tolong kembalikan ke {0}. HP 0812-xxxx-xxxx."', dompet: 'Di dalam dompet ada kartu nama pemiliknya: {0}, HP 0812-xxxx-xxxx.', tas: 'Di label tas tertulis nama pemiliknya dan alamat: {0}, HP 0812-xxxx-xxxx.',
  topi: 'Di balik topi tertulis: "Kalau ketemu, kembalikan ke {0}. HP 0812-xxxx-xxxx."', helm: 'Di bagian dalam helm tertulis nama pemiliknya: {0}, HP 0812-xxxx-xxxx.', ponsel: 'Di layarnya tertulis: "Ponsel ini hilang. Tolong antar ke {0} atau hubungi 0812-xxxx-xxxx."',
};
// What is said at the end of a job, by kind and by how it went (terimaKasih). {0} and {1}: see there
const KASIH = {
  paket: ['Paketnya sudah sampai dengan aman. Terima kasih banyak, Kak!', 'Ini paket yang saya tunggu-tunggu. Terima kasih, ya!', 'Terima kasih sudah diantar sampai sini. Hati-hati di jalan, Kak.'],
  kilat: ['Tepat waktu! Terima kasih banyak, Kak.', 'Paketnya datang pas dibutuhkan. Terima kasih, ya!'], paketTelat: ['Agak telat, tapi paketnya utuh. Terima kasih sudah mengantar.', 'Saya sempat khawatir paketnya tidak sampai. Terima kasih, ya, Kak.'],
  jauh: ['Jauh-jauh dari {0}, paketnya sampai dengan utuh. Terima kasih banyak, Kak!', 'Kiriman dari {0} akhirnya datang. Terima kasih, istirahat dulu, Kak.', 'Dari {0} sampai ke sini, hebat! Terima kasih banyak, ya.'], lompat: ['Kiriman dari {0} sudah saya terima. Terima kasih, Kak.'],
  makanan: ['Masih hangat! Terima kasih banyak, Kak.', 'Pas sekali, lagi lapar. Terima kasih, ya!', 'Cepat sampainya! Terima kasih, Kak. Hati-hati di jalan.'], makananTelat: ['Makanannya sudah dingin, tapi terima kasih sudah diantar.', 'Lama juga, ya. Tidak apa-apa, terima kasih, Kak.'],
  ojek: ['Bawa motornya halus sekali. Ini ada tip. Terima kasih, Kak!', 'Nyaman sekali, saya hampir ketiduran. Tipnya diterima, ya!'], ojekBiasa: ['Sudah sampai. Terima kasih, Kak, ini ada sedikit tip.', 'Lumayan nyaman. Terima kasih, ya, ini sedikit tipnya.'], ojekKasar: ['Sampai juga. Lain kali pelan-pelan, ya, Kak. Terima kasih.', 'Aduh, dari tadi saya pegangan terus. Terima kasih sudah diantar.'],
  beli: ['Betul, ini titipan saya: {0}. Terima kasih banyak, Kak!', 'Terima kasih sudah dibelikan {0}. Saya sangat terbantu!'], obat: ['Obatnya sudah ditunggu di rumah. Terima kasih banyak, Kak!', 'Syukurlah obatnya dapat. Terima kasih banyak sudah membantu, Kak.'],
  tolong: ['Akhirnya bisa jalan lagi! Terima kasih banyak, Kak.', 'Untung ada yang menolong. Lain kali saya isi bensin dulu. Terima kasih, Kak!'], hilang: ['Ini dia {0} saya! Terima kasih banyak sudah dicarikan, Kak.', 'Syukurlah, {0} saya ketemu. Terima kasih sudah jujur, Kak.'],
  foto: ['Foto {0} sudah saya terima. Bagus sekali, terima kasih, Kak!', 'Persis yang saya bayangkan! Terima kasih fotonya, Kak.'], fotoJam: ['Foto {0} waktu {1} ini cantik sekali. Terima kasih, Kak!', 'Cahayanya pas sekali. Terima kasih sudah menunggu jamnya, Kak!'],
};
const JAM = { pagi: [5.2, 8], senja: [16.8, 18.7], malam: [19, 28.5] }, TETAP = { malam: 21, senja: 17.8 }; // hours of a photograph; the hour that a fixed sky of the menu stands for (any other: late morning)

// ---------- souvenirs ---------- one speciality for each area's shop, by its ordinary name, really from there: [name, what a box costs]
export const OLEH = {
  puncak: ['Mochi Sukabumi', 9e4], subang: ['Nanas Subang', 7e4], pangandaran: ['Jambal roti Pangandaran', 16e4], banten: ['Gula aren Lebak', 9e4], ciletuh: ['Dendeng layur', 13e4], dieng: ['Carica Dieng', 1e5], merbabu: ['Abon Boyolali', 15e4], jogja: ['Bakpia Jogja', 9e4], lawu: ['Sepatu kulit Magetan', 18e4], pacitan: ['Batu akik Pacitan', 15e4], tulungagung: ['Marmer Tulungagung', 17e4],
  malang: ['Keripik tempe Malang', 8e4], suramadu: ['Batik Madura', 18e4], bromo: ['Mangga Probolinggo', 8e4], banyuwangi: ['Kue bagiak Banyuwangi', 8e4], bali: ['Pie susu Bali', 9e4], balitimur: ['Salak Sibetan', 7e4], lombok: ['Tenun Lombok', 18e4], lampung: ['Keripik pisang Lampung', 8e4], sumbar: ['Keripik sanjai', 9e4], maninjau: ['Rinuak Maninjau', 12e4], toba: ['Ulos Batak', 18e4], medan: ['Bika ambon Medan', 1e5], aceh: ['Kopi Gayo', 15e4], sabang: ['Bakpia Sabang', 9e4],
};
const UNTUNG = 20; /* rupiah that a box gains for every metre of road from its home */ const MUAT = { bebek: 5, skuter: 5, maxi: 7, listrik: 5, harian: 6, klasik: 6, cruiser: 9, naked: 6, fairing: 4, trail: 6 }, MUATK = { kurir: 9, gs: 10, versys: 9, vstrom: 9, glide: 11, wing: 11, iron: 7, xadv: 8, bandit: 7, zx6r: 4 }; // boxes that fit, by kind of bike, and single bikes that differ
export const muat = (k) => MUATK[k] || MUAT[jenis(k)] || 5;

// ---------- the steps ---------- ke(a): the point that the guide leads to; cek(T, a, d, v): done? (d metres from that point, v the speed), asked four times a second. lihat: the mark at the point
const sampai = (ke, laju = 2.6) => (T, a, d, v) => d < ke(a).r && v < laju;
const LANGKAH = {
  antar: { ke: (a) => a.ke, tanda: 'tujuan', cek: (T, a, d, v) => d < a.ke.r && v < (a.jenis === 'ojek' ? 1.2 : 2.6) }, kembali: { ke: (a) => a.dari, tanda: 'tujuan', cek: sampai((a) => a.dari) },
  jemput: { ke: (a) => a.dari, tanda: 'tujuan', cek: (T, a, d, v) => d < a.dari.r && v < (a.jenis === 'ojek' ? 1.2 : 2.6) },
  toko: { ke: (a) => a.toko, tanda: 'beli', cek: (T, a) => !!a.dibeli }, foto: { ke: (a) => a.ke, tanda: 'foto', cek: (T, a) => !!a.jadi },
  cari: { ke: (a) => a.lingkar, tanda: 'hilang', lingkar: true, cek: (T, a, d, v) => v < 5.5 && hyp(T.P.x - a.barang.x, T.P.z - a.barang.z) < (T.g.kaki() ? 2.6 : 6.5) },
};
// ---------- the kinds ---------- slot: which of the three offers of an area it can be; bobot: how often; buat(T, r, b, w): the offer of the person at b in area w, drawn with the generator r, or null when it cannot be had there; muatan: what rides on the passenger seat; alur: the pictures on the card
const KERJA = {
  paket: { slot: 0, bobot: 3, kata: 'Paket', muatan: 'paket', langkah: ['antar'], alur: () => ['orang', 't_paket', 't_tujuan'],
    buat(T, r, b, w) { const jauh = r() < 0.35 && T.sebelah(r, b, w), ke = jauh || T.pilih(r, b, T.tempat(w), 900, 6500); if (!ke) return null; const m = ke.m, kilat = !jauh && r() < 0.4; return { ke, jarak: m, upah: jauh ? 8e4 + m * 140 : 45e3 + m * (kilat ? 46 : 38), batas: kilat ? 50 + m / 10.5 : 0 }; } },
  antarkota: { slot: 0, bobot: 1.5, kata: 'Kiriman antarkota', muatan: 'paket', langkah: ['antar'], alur: () => ['orang', 't_antarkota', 'lorong', 't_tujuan'], // km: real kilometres; lalu: the areas reached by riding, the first one is where it was given
    buat(T, r, b, w) { const id = T.idW(w), N = T.jauhan(id).slice(); while (N.length) { const n = N.splice(Math.floor(r() * N.length), 1)[0], S = T.tempat(n === 'puncak' && r() < 0.5 ? 'jakarta' : n).filter((q) => !q.toko), q = S[Math.floor(r() * S.length)], km = q && jarakNyata(id, n, T.k.g.buku.tautan)?.km; if (!km) continue; const m = T.jauh(b, q); if (km * TARIF >= LAYAK * m) return { ke: { ...q, m }, jarak: m, km, lalu: [id], upah: km * TARIF }; } return null; } },
  makanan: { slot: 0, bobot: 2, kata: 'Antar makanan', muatan: 'makanan', langkah: ['antar'], alur: () => ['orang', 't_makanan', 't_tujuan'], buat(T, r, b, w) { const ke = T.pilih(r, b, T.tempat(w), 500, 2600); return ke && { ke, jarak: ke.m, upah: 4e4 + ke.m * 42, batas: 70 + ke.m / 8 }; } },
  ojek: { slot: 1, bobot: 3, kata: 'Ojek', boleh: (T) => T.g.bisaOjek(), langkah: ['antar'], alur: () => ['orang', 't_ojek', 't_tujuan'], buat(T, r, b, w) { const ke = T.pilih(r, b, T.tempat(w), 900, 6000); return ke && { ke, jarak: ke.m, upah: 4e4 + ke.m * 40, nyaman: 1 }; }, bonus: (a) => (a.nyaman >= 0.75 ? 0.3 : a.nyaman >= 0.4 ? 0.12 : 0) },
  beli: { slot: 1, bobot: 2, kata: 'Titip beli', langkah: ['toko', 'kembali'], alur: () => ['orang', 't_toko', 't_beli', 'orang'], buat(T, r, b, w) { const toko = T.toko(b, w); if (!toko) return null; const [nama, harga] = BELANJA[Math.floor(r() * BELANJA.length)]; return { toko, jarak: toko.m * 2, belanja: nama, harga, upah: 55e3 + toko.m * 2 * 34 }; } },
  tolong: { slot: 1, bobot: 2, kata: 'Tolong', langkah: ['toko', 'kembali'], alur: () => ['t_tolong', 't_toko', 'botol', 't_tolong'], buat(T, r, b, w) { const dari = T.tepi(b, (r() < 0.5 ? -1 : 1) * (200 + r() * 350)), toko = dari && T.toko(dari, w); return toko && { dari, toko, jarak: toko.m * 2, belanja: 'Bensin eceran', harga: BOTOL, upah: 65e3 + toko.m * 2 * 35 }; } },
  hilang: { slot: 2, bobot: 3, kata: 'Barang hilang', langkah: ['cari', 'kembali'], alur: (a) => ['orang', 't_hilang', BARANG[a.barang.jenis][0], 'orang'],
    buat(T, r, b) { const q = T.tepi(b, (r() < 0.5 ? -1 : 1) * (450 + r() * 1000)); if (!q) return null; const s = r() * 6.283, d = 30 + r() * 75, J = Object.keys(BARANG), i = nearestAny(q.x + Math.sin(s) * d, q.z + Math.cos(s) * d).i; return { barang: { jenis: J[Math.floor(r() * J.length)], x: q.x, z: q.z }, lingkar: { x: q.x + Math.sin(s) * d, z: q.z + Math.cos(s) * d, r: LINGKAR, jx: X[i], jz: Z[i] }, jarak: T.jauh(b, q) * 2, upah: 95e3 + T.jauh(b, q) * 2 * 36 }; } },
  foto: { slot: 2, bobot: 2, kata: 'Foto', langkah: ['foto'], alur: (a) => ['orang', a.jam || 't_foto', ...(a.jam ? ['t_foto'] : [])], buat(T, r, b, w) { const ke = T.pilih(r, b, T.tempat(w).filter((q) => !q.toko), 700, 6000); if (!ke) return null; const J = Object.keys(JAM), jam = r() < 0.4 ? J[Math.floor(r() * J.length)] : null; return { ke, jam, jarak: ke.m, upah: 6e4 + ke.m * 38 + (jam ? 5e4 : 0) }; } },
};
export const JENIS_TUGAS = Object.keys(KERJA);
const namaL = (a) => (a.tahap < 0 ? 'jemput' : KERJA[a.jenis]?.langkah[a.tahap]); // the step of a job. -1: taken from the phone (hp.js), the rider is on the way to the person who gives it
// What the world shows, lent by main.js. Each does nothing here, so that the rules can be played without it
const pegang = () => ({ lepas() {}, pindah() {} }); export const KOSONG = { muatan() {}, ojek() { return true; }, orang: pegang, penanda: pegang, barang: pegang };

export class Tugas {
  // g: what main.js lends: karier, P (rider), places (PLACES), dunia (see KOSONG), kaki() on foot, motor() the bike in use, bisaOjek() it has a passenger seat, jam() the hour or null with a fixed sky, langit() that sky, peta() opens the map screen
  constructor(g) {
    this.g = g; this.k = g.karier; this.P = g.P; this.arah = new Arah(g.P); this.tolong = new Arah(g.P); this.cari = new Arah(g.P); this.cariT = null; /* the service point that the phone leads to */ this.tt = 0; this.tS = 0; this.spot = new Map(); this.cT = new Map(); this.cJ = new Map(); this.hidup = new Map(); this.badan = ''; this.ada = false; this.kilas = null; this.ajak = null; this.tanda = []; this.tx = 0; this.tampil = ''; this.v0 = this.ah = 0; this.hariUji = null; this.sj = Infinity; this.lagi = true; /* the way has to be worked out */ this.jatah = null; this.k.tugas = this; this.k.ucap ||= new Ucap(this.k);
  }
  hari() { return this.hariUji ?? Math.floor((kini() + 7 * 36e5) / 864e5); } // days since 1970 in WIB
  get s() { // the stored part, made or mended when it is missing
    const K = this.k.s; if (!K) return null; let q = K.tugas; const o = (v) => (v && typeof v === 'object' ? v : null); if (q !== this.sAda || !q) { q = K.tugas = { hari: this.hari(), ...o(q) }; for (const n of ['no', 'tunda', 'jumlah']) q[n] = o(q[n]) || {}; const a = o(q.aktif), L = a && KERJA[a.jenis] && namaL(a); q.aktif = L && Number.isFinite(LANGKAH[L].ke(a)?.x) && Number.isFinite(a.dari?.x) ? a : null; q.oleh = o(q.oleh) && OLEH[q.oleh.asal] && q.oleh.n > 0 ? q.oleh : null; this.sAda = q; }
    if (q.hari !== this.hari()) { q.hari = this.hari(); q.no = {}; q.tunda = {}; } return q;
  }
  get aktif() { return this.k.on ? this.s?.aktif || null : null; }
  langkah(a = this.aktif) { return a && LANGKAH[namaL(a)]; }
  simpan() { this.k.kotor = true; this.k.simpan(true); }

  // ---------- places ---------- a point for a person: { x, z, yaw (looks at the road), r (within this many metres one has arrived), nama }
  wil(x, z) { const st = siteAt(x, z); return st ? (st.kind === 'track' ? null : st.id) : z > KOTA ? 'jakarta' : 'puncak'; }
  situs(w) { return SITES.find((q) => q.id === w) || null; }
  berdiri(i, sisi, nama) { // beside the road at sample i: no rail, no bridge, level ground, clear of the side roads
    for (const b of [sisi, -sisi]) for (const o of [0, 7, -7, 14, -14, 21, -21, 30, -30]) { const k = wrap(i + o), s = k * DS, d = b * (halfW(s) + SH + 0.9), p = pos(s, d); if (BAR[b > 0 ? 1 : 0][k] || DK[k] || Math.abs(terr(p.x, p.z) - Y[k]) > 1.4) continue; const L = spurAt(siteAt(p.x, p.z), p.x, p.z); if (L && L.d < 2) continue; return this.titik(p, s, b, nama); }
    const k = wrap(i), s = k * DS; return this.titik(pos(s, sisi * (halfW(s) + 0.2)), s, sisi, nama);
  }
  titik(p, s, b, nama) { const h = head(s); return { x: +p.x.toFixed(2), z: +p.z.toFixed(2), yaw: +Math.atan2(Math.cos(h) * b, -Math.sin(h) * b).toFixed(3), r: clamp(2 * halfW(s) + 3.5, 10.5, 24), nama }; }
  kota([x, z, yaw], nama) { // beside a street of Jakarta or PIK near x, z, on the left of somebody who looks along yaw
    const R = ruasDekat(x, z); if (R && R.out < 6) { const h = R.R.h[R.i], b = Math.cos(yaw - h) >= 0 ? -1 : 1, w = R.R.w[R.i] + 0.9; return { x: +(R.R.x[R.i] - Math.cos(h) * b * w).toFixed(2), z: +(R.R.z[R.i] + Math.sin(h) * b * w).toFixed(2), yaw: Math.atan2(Math.cos(h) * b, -Math.sin(h) * b), r: 2 * w + 3, nama }; }
    const S = nearestStreet(x, z); if (!S || S.dist > 40) return { x, z, yaw, r: 12, nama }; const b = Math.cos(yaw - S.h) >= 0 ? 1 : -1; for (const o of [0, 8, -8, 16, -16, 26, -26]) for (const c of [b, -b]) { const u = S.t + o; if (u < 4 || u > S.e.L - 4) continue; const q = onStreet(S.e, u, -c * (S.e.hw + 1)), e = streetE(q.x, q.z); if (e < 0.3 || e > 4) continue; return { x: +q.x.toFixed(2), z: +q.z.toFixed(2), yaw: Math.atan2(onStreet(S.e, u).x - q.x, onStreet(S.e, u).z - q.z), r: clamp(2 * S.e.hw + 3.5, 10.5, 24), nama }; }
    return { x, z, yaw, r: 12, nama };
  }
  tempat(w) { // the points of area w where people wait or receive: its service points and places
    if (this.spot.has(w)) return this.spot.get(w); const st = this.situs(w), L = [], sisi = (i, x, z, d) => { const h = head(i * DS), q = -Math.cos(h) * (x - X[i]) + Math.sin(h) * (z - Z[i]); return Math.abs(q) > 3 ? Math.sign(q) : d || 1; };
    for (const q of this.k.titik(st)) { if (this.wil(q.x, q.z) !== w) continue; const i = nearestAny(q.x, q.z).i; L.push({ ...this.berdiri(i, sisi(i, q.x, q.z), NAMA[q.jenis]), toko: q.jenis }); }
    for (const p of this.g.places) { if ((p.site || null) !== st || p.shop || p.id.startsWith('spbu_') || p.id === 'warung') continue; const f = !p.site && p.free && nearestAny(p.free[0], p.free[1]).dist > 40, x = f ? p.free[0] : p.x ?? X[p.i], z = f ? p.free[1] : p.z ?? Z[p.i]; if (this.wil(x, z) === w) L.push(f ? this.kota(p.free, p.name) : this.berdiri(p.i, sisi(p.i, x, z, Number(p.side) || 1), p.name)); }
    this.spot.set(w, L); return L;
  }
  jauh(a, b) { const k = [a.x, a.z, b.x, b.z].map(Math.round).join(); if (!this.cJ.has(k)) this.cJ.set(k, rute(a, b).m); return this.cJ.get(k); } // metres by road
  pilih(r, b, S, min, maks) { const L = S.filter((q) => q !== b && hyp(q.x - b.x, q.z - b.z) > 60).map((q) => ({ ...q, m: this.jauh(b, q) })), c = L.filter((q) => q.m >= min && q.m <= maks); if (c.length) return c[Math.floor(r() * c.length)]; return L.filter((q) => q.m < 2e4).sort((p, q) => Math.abs(p.m - min) - Math.abs(q.m - min))[0] || null; } // one of S at such a distance from b, else the one that comes closest to it
  sebelah(r, b, w) { const st = this.situs(w), N = [...tetangga(st ? st.id : 'puncak'), ...(st ? [] : [w === 'puncak' ? 'jakarta' : 'puncak'])].flatMap((id) => (st && id === 'puncak' ? ['puncak', 'jakarta'] : [id])), L = []; for (const n of N) { const S = this.tempat(n); L.push(S[Math.floor(r() * S.length)]); } const c = L.map((q) => ({ ...q, m: this.jauh(b, q) })).filter((q) => q.m > 2500 && q.m < 14000); return c.length ? c[Math.floor(r() * c.length)] : null; } // a place of a neighbouring area
  idW(w) { return w === 'jakarta' ? 'puncak' : w; } // the area that a half of the main map belongs to
  jauhan(id) { // the areas two to four links away from area id, always in the same order
    this.cN ||= new Map(); if (!this.cN.has(id)) { const D = new Map([[id, 0]]); for (const [q, n] of D) if (n < LANGKAHI[1]) for (const t of tetangga(q)) if (!D.has(t)) D.set(t, n + 1); this.cN.set(id, [...D].filter(([, n]) => n >= LANGKAHI[0]).map(([q]) => q)); } return this.cN.get(id);
  }
  toko(b, w) { const st = this.situs(w), L = this.k.titik(st).filter((q) => q.layanan.includes('eceran')).map((q) => ({ x: q.x, z: q.z, r: q.pad, nama: NAMA[q.jenis], m: this.jauh(b, q) })).sort((p, q) => p.m - q.m); return L[0] && L[0].m > 350 && L[0].m < 6000 ? L[0] : null; }
  tepi(b, d) { const i = nearestAny(b.x, b.z).i, s = Math.sign(d), h = Math.round(Math.abs(d) / DS); for (let o = 0; o < 90; o += 10) { const q = this.berdiri(wrap(i + s * (h + o)), o % 20 ? 1 : -1, ''); if (groundAt(q.x, q.z) > 0.3) return q; } return null; } // a point beside the road d metres along it

  // ---------- offers ----------
  tawaran(w) { // the three offers of area w; null where a slot is empty for now
    const s = this.s, O = this.g.bisaOjek(), now = Date.now(); return [0, 1, 2].map((slot) => { const k = w + slot; if (s.tunda[k] > now) return null; const no = s.no[k] || 0, key = [k, s.hari, no, O].join('|'); if (!this.cT.has(key)) { if (this.jatah !== null && --this.jatah < 0) { this.tS = 0; return null; } /* while riding one offer in a quarter of a second: each takes some ms, the first on the main map far more */ if (this.cT.size > 60) this.cT.clear(); this.cT.set(key, this.gambar(w, slot, no)); } return this.cT.get(key); });
  }
  gambar(w, slot, no) {
    const r = rng(1 + Math.floor(undi(this.s.hari, bibit(w), slot, no) * 2147480000)); r(); const S = this.tempat(w), P = S.filter((_, i) => i % 3 === slot), b = P[Math.floor(r() * P.length)], siapa = Math.floor(r() * 12); if (!b) return null; let L = Object.keys(KERJA).filter((n) => KERJA[n].slot === slot && (!KERJA[n].boleh || KERJA[n].boleh(this)));
    while (L.length) { let u = r() * L.reduce((a, n) => a + KERJA[n].bobot, 0), n = L[0]; for (const q of L) { n = q; if ((u -= KERJA[q].bobot) < 0) break; } const o = KERJA[n].buat(this, r, b, w); if (o && o.jarak < 3e4) return { jenis: n, w, slot, siapa, dari: b, tahap: 0, m: 0, ...o, upah: bulat(o.upah), sisa: o.batas || 0 }; L = L.filter((q) => q !== n); } return null;
  }
  kosongkan(a, lama) { const s = this.s, k = a.w + a.slot; s.no[k] = (s.no[k] || 0) + 1; s.tunda[k] = Date.now() + lama; }
  penuh(o) { return !!((this.s.oleh || this.kejadian?.penumpang != null) && (KERJA[o.jenis].muatan || o.jenis === 'ojek')); } // the goods take the passenger seat
  ambil(o, jauh) { /* jauh: from the phone, so the person has to be reached first */ if (this.aktif || this.penuh(o) || (o.harga || 0) > this.k.uang) return false; const s = this.s; s.aktif = JSON.parse(JSON.stringify(o)); if (jauh && !(hyp(o.dari.x - this.P.x, o.dari.z - this.P.z) < o.dari.r)) s.aktif.tahap = -1; this.cariKe(null); this.sj = this.k.sejak; this.kilas = null; if (this.g.dunia.ojek && o.jenis === 'ojek' && !this.g.bisaOjek()) { s.aktif = null; return false; } this.kosongkan(o, SELESAI); this.segar(); this.simpan(); this.kabar(s.aktif); return true; }
  tolak(o) { this.kosongkan(o, TOLAK); this.segar(); this.simpan(); }
  batal() { if (!this.aktif) return; if (this.aktif.usai) return this.selesai(); /* done already, only the thanks were still to come */ this.tutupJob(false); } // given up: costs nothing but the pay
  tutupJob(ok, n = 0) { this.k.ucap.hapus('tugas'); const s = this.s, a = s.aktif; s.aktif = null; s.tunda[a.w + a.slot] = Date.now() + SELESAI; if (ok) s.jumlah[a.jenis] = (s.jumlah[a.jenis] || 0) + 1; this.k.meriah?.runtun(ok && !(a.batas && a.sisa <= 0)); this.kilas = { ok, n, t: performance.now() + 2600 }; this.segar(); this.simpan(); }
  upah(a) { let n = a.upah * (1 + (KERJA[a.jenis].bonus?.(a) || 0)); if (a.batas && a.sisa <= 0) n *= LAMPAU; return bulat(n * Math.min(clamp(a.m / (RUGI * a.jarak), 0, 1), this.sambung(a) ? 1 : LONCAT), 500); } // what it pays now: less for a way that was not ridden, half when late
  sambung(a, id) { return !a.km || !!a.lalu?.includes(id ?? this.idW(this.wil(a.ke.x, a.ke.z))); } // a parcel to another city: has area id (without one: that of the receiver) been reached by riding all the way?
  lintasan(a) { // four times a second, also on a circuit: into which area the rider came, and whether by a tunnel or a ferry. Only what hangs together from the giver on counts; whoever jumped can go back to the last of these areas and ride on from there, and neither a reload nor a jump backwards spoils anything
    const { P, k } = this, id = k.rumah(P.x, P.z), dulu = this.idK, baru = id !== dulu; this.idK = id; if (!baru || !a?.km || a.tahap < 0) return; a.lalu = Array.isArray(a.lalu) ? a.lalu : [this.idW(a.w)]; if (a.lalu.includes(id)) return;
    if (dulu && k.sejak > 60 /* metres ridden since a jump: a side road is longer */ && a.lalu.includes(dulu) && SPURS.some((L) => L.id === id && L.to === dulu && hyp(L.ax - P.x, L.az - P.z) < MULUT)) { a.lalu.push(id); this.simpan(); } else if (!k.adegan) { k.ucap.hapus(); k.antre.push([KERJA[a.jenis].kata, ['Lanjutkan dari {0}, atau upahnya tinggal seperempat', this.namaWil(a.lalu.at(-1))], 4.5]); }
  }
  jarakO(o) { return o.km ? (o.km * 1000) / NYATA : o.jarak; } // the way of an offer for karier.jauh(): between areas the real kilometres
  sisaA(a) { // the way still to go, for karier.jauh(). To another city the real kilometres shrink with the metres of the game; in the receiver's area it is the road there, as with every job
    const s = this.arah.sisa, m = Number.isFinite(s) && this.w ? s : null; if (!a.km || a.tahap < 0) return m ?? (this.d || 0); if (m === null) return this.jarakO(a); return this.idK === this.idW(this.wil(a.ke.x, a.ke.z)) ? m : Math.max(m, (m / a.jarak) * this.jarakO(a));
  }
  rinci(a) { // the same pay as a list of what it is made of, for the tally (meriah.js): [[icon, rupiah]]; the sum is upah(a) and the price of what was bought
    const B = 1 + (KERJA[a.jenis].bonus?.(a) || 0), telat = a.batas && a.sisa <= 0 ? LAMPAU : 1, n = [bulat(a.upah, 500), bulat(a.upah * B, 500), bulat(a.upah * B * telat, 500), this.upah(a)]; return [['t_' + a.jenis, n[0]], ['bintang', n[1] - n[0]], ['jam', n[2] - n[1]], ['jauh', n[3] - n[2]], ['t_toko', a.dibeli ? a.harga : 0]].filter(([, u], i) => !i || u);
  }
  selesai() { const a = this.aktif, n = this.upah(a), ganti = a.dibeli ? a.harga : 0; this.k.meriah?.kerja(this.rinci(a), n + ganti); if (n + ganti) this.k.terima(n + ganti, 'tugas'); this.tutupJob(true, n); }
  gagal(sebab) { if (this.aktif?.usai) return; this.tutupJob(false); this.k.antre.push(['Tugas gagal', sebab, 2.6]); }
  maju(diam) { const a = this.aktif; delete a.ketemu; if (++a.tahap === 0) { a.m = 0; a.loncat = false; this.v0 = this.P.v; } /* what counts begins at the person */ if (a.tahap >= KERJA[a.jenis].langkah.length) return this.selesai(); if (!diam) this.k.g.bunyi(); this.segar(); this.simpan(); this.k.ucap.catatan('t_' + a.jenis, KERJA[a.jenis].kata, this.petunjuk(a)); }
  // a step is done, seen by periksa(). Three of them speak first (ucap.js): reaching the giver of a job taken from the phone, a lost thing found, and the end. Where the card cannot open yet, periksa() comes back here. Kept with the job: ketemu (found) and usai (done, not paid yet), so that a reload shows the card again and the pay is booked once, by its button, together with the end of the job
  tiba() {
    const a = this.aktif, U = this.k.ucap, lanjut = () => { if (this.aktif === a) this.maju(true); }, tandai = (n) => { if (a[n]) return; a[n] = true; this.ajak = null; this.simpan(); };
    if (a.tahap < 0) { const [teks, lagi] = this.cerita(a); return U.buka({ ikon: 't_' + a.jenis, siapa: PEMBERI[a.jenis], teks, lagi, tombol: 'Siap', run: lanjut }); }
    if (this.langkah(a) === LANGKAH.cari) { const [ik, nama] = BARANG[a.barang.jenis]; tandai('ketemu'); return U.buka({ ikon: ik, siapa: ['{0} ketemu', nama], teks: [TANDA_MILIK[a.barang.jenis], this.alamat(a.dari, a.w)], lagi: 'Pemiliknya pasti sedang mencari.', tombol: 'Antar', run: lanjut }); }
    if (a.tahap + 1 < KERJA[a.jenis].langkah.length) return this.maju();
    tandai('usai'); const [teks, lagi] = this.terimaKasih(a); return U.buka({ ikon: a.jenis === 'hilang' ? BARANG[a.barang.jenis][0] : 't_' + a.jenis, siapa: PENERIMA[a.jenis], teks, lagi, upah: this.upah(a) + (a.dibeli ? a.harga : 0), tombol: 'Sama-sama', run: () => { if (this.aktif === a) this.selesai(); } });
  }
  alamat(q, w) { const n = q.nama || this.dekat(q, w), d = this.namaWil(w); return n.includes(d) ? n : ['{0}, {1}', n, d]; } // a place with its area
  terimaKasih(a) { // [what is said at the end, why it pays less or null]. Which of the variants: from the job's own data, the same after a reload
    const telat = a.batas && a.sisa <= 0, lompat = !this.sambung(a), jauh = a.ke && this.wil(a.ke.x, a.ke.z) !== a.w, j = a.jenis, n = a.nyaman ?? 1, L = KASIH[j === 'paket' ? (telat ? 'paketTelat' : a.batas ? 'kilat' : jauh ? 'jauh' : 'paket') : j === 'antarkota' ? (lompat ? 'lompat' : 'jauh') : j === 'makanan' ? (telat ? 'makananTelat' : j) : j === 'ojek' ? (n >= 0.75 ? j : n >= 0.4 ? 'ojekBiasa' : 'ojekKasar') : j === 'beli' && a.belanja === 'Obat' ? 'obat' : j === 'foto' && a.jam ? 'fotoJam' : j];
    const isi = j === 'foto' ? [a.ke.nama, a.jam] : j === 'hilang' ? [BARANG[a.barang.jenis][1].toLowerCase()] : j === 'beli' ? [a.belanja.toLowerCase()] : [this.namaWil(a.w)];
    return [[L[(a.siapa + Math.round(a.upah / 1000)) % L.length] || L[0], ...isi], lompat ? 'Ada jalan yang dilompati, jadi upahnya tinggal seperempat.' : telat ? 'Karena telat, upahnya tinggal separuh.' : a.m < RUGI * a.jarak ? 'Upah dihitung dari jarak yang ditempuh' : a.dibeli ? ['Uang {0} yang ditalangi sudah termasuk.', () => rupiah(a.harga)] : null];
  }
  petunjuk(a) { // what to do now, for the note when a step begins
    const L = this.langkah(a), j = a.jenis, ke = a.ke?.nama, lain = a.ke && this.wil(a.ke.x, a.ke.z) !== a.w;
    if (L === LANGKAH.toko) return j === 'tolong' ? ['Beli bensin eceran di {0}.', a.toko.nama] : ['Beli {0} di {1}.', a.belanja.toLowerCase(), a.toko.nama];
    if (L === LANGKAH.cari) return ['Cari {0} di sekitar {1}.', BARANG[a.barang.jenis][1].toLowerCase(), this.dekat(a.lingkar, a.w)];
    if (L === LANGKAH.foto) return a.jam ? ['Potret {0} waktu {1} ({2}).', ke, a.jam, this.rentang(a.jam)] : ['Potret {0} dengan mode foto.', ke];
    if (L === LANGKAH.kembali) return j === 'tolong' ? ['Antar bensinnya ke motor yang mogok di dekat {0}.', this.dekat(a.dari, a.w)] : [j === 'hilang' ? 'Kembalikan {0} ke pemiliknya di {1}.' : 'Antar {0} ke yang menitip di {1}.', j === 'hilang' ? BARANG[a.barang.jenis][1].toLowerCase() : a.belanja.toLowerCase(), a.dari.nama || this.dekat(a.dari, a.w)];
    return [j === 'ojek' ? 'Antar penumpang ke {0}.' : j === 'makanan' ? 'Antar makanan ke {0} selagi hangat.' : 'Antar paket ke {0}.', lain ? this.alamat(a.ke, this.wil(a.ke.x, a.ke.z)) : ke];
  }

  // ---------- the ride ----------
  jalan(dt) { // every step, on the bike and on foot; the work is done four times a second
    if (!this.k.on) { if (this.ada) this.bersih(); return; } const { P } = this, kaki = this.g.kaki(), a = this.s?.aktif?.tahap < 0 ? null : this.s?.aktif; this.ada = true;
    if (a?.jenis === 'ojek' && !kaki) { this.ah += ((P.v - this.v0) / dt - this.ah) * Math.min(1, dt * 6); const x = Math.min(6, Math.abs(this.ah) - (this.ah < 0 ? 4.2 : 3.2)); if (x > 0) a.nyaman = Math.max(0, a.nyaman - x * 0.045 * dt); if (!P.onRoad && P.v > 4) a.nyaman = Math.max(0, a.nyaman - 0.03 * dt); } this.v0 = P.v; // it only measures
    if (!kaki) this.mm = (this.mm || 0) + Math.abs(P.v) * dt; if ((this.tt += dt) >= 0.25) { this.detak(this.tt); this.tt = 0; }
  }
  detak(dt) { this.k.ucap.detak(); this.jatah = 1; try { this.periksa(dt); } finally { this.jatah = null; } }
  periksa(dt) {
    const { P, k } = this, s = this.s, m = this.mm || 0; this.mm = 0; if (!s) return; const w = this.wil(P.x, P.z), a = s.aktif; this.w = w; this.lintasan(a); this.cariJ(dt); if (!w) { this.ajak = null; this.arah.tuju(null); this.tolong.tuju(null); this.lagi = true; return; } // on a circuit everything waits
    if (a && (a.usai || (a.ketemu && this.langkah(a) === LANGKAH.cari))) { this.sj = k.sejak; this.ajak = null; this.sinkron(); return void this.tiba(); } // a card that could not open yet, or that a reload took away
    if (this.lagi) { this.lagi = false; this.arahkan(); } if (s.oleh) s.oleh.m += m; if (a && a.tahap >= 0) { a.m += m; if (k.sejak < this.sj && this.sj !== Infinity && !a.loncat) { a.loncat = true; if (!k.adegan && !a.km) k.antre.push(['Lompat di peta', 'Upah dihitung dari jarak yang ditempuh', 3.5]); } if (a.batas) a.sisa -= dt; } this.sj = k.sejak; if (m || (a?.batas && a.tahap >= 0)) k.kotor = true;
    if (a) { const L = this.langkah(a), q = L.ke(a), d = hyp(q.x - P.x, q.z - P.z); this.d = d; if (a.jenis === 'ojek' && a.tahap >= 0 && P.down > 0) return this.gagal('Jatuh. Penumpang turun'); if (a.jenis === 'ojek' && !this.g.bisaOjek()) return this.gagal('Motor ini tanpa jok penumpang'); if (L.cek(this, a, d, Math.abs(P.v)) && P.down <= 0) return void this.tiba(); if (L.lingkar && d < LINGKAR !== this.dalamL) this.arahkan(); }
    this.ajak = null; if (!a && Math.abs(P.v) < 2.6 && P.down <= 0) for (const o of this.tawaran(w)) if (o && hyp(o.dari.x - P.x, o.dari.z - P.z) < o.dari.r) { this.ajak = { tombol: 'pakai', text: ['{0}, {1}', KERJA[o.jenis].kata, rupiah(o.upah)], run: () => k.buka('tugas', { tawar: o }) }; break; }
    this.arah.detak(dt); this.bantu(); this.tolong.detak(dt); if ((this.tS -= dt) <= 0) { this.tS = 1; this.tandai(); this.sinkron(); }
  }
  aksi() { return this.ajak && Math.abs(this.P.v) < 2.6 && this.P.down <= 0 && this.k.on ? this.ajak : null; } // for the action prompt
  segar() { this.ajak = null; this.arahkan(); this.tandai(); this.sinkron(); this.tampil = ''; this.hud(); } // after a change of the job
  arahkan() { const a = this.aktif, L = this.langkah(a), q = L && L.ke(a), P = this.P; this.dalamL = !!L?.lingkar && hyp(q.x - P.x, q.z - P.z) < LINGKAR; this.arah.tuju(!q || this.dalamL ? null : L.lingkar ? { x: q.jx, z: q.jz } : q); } // inside the search circle there is no line any more
  bantu() { const a = this.aktif, st = siteAt(this.P.x, this.P.z), q = this.k.peta(st).filter((m) => m.l === 1 || m.l === 2).pop(), pakai = q && (q.l === 2 || !a); this.tolong.tuju(pakai ? q : null, pakai ? WARNA[q.l] : BIRU); } // petrol or food: amber without a job, red always
  get pandu() { if (this.cariT && this.cari.G && !this.kejadian?.arah.G) return this.cari; /* what the rider asked for himself */ const q = !this.aktif && this.kejadian?.arah; if (q && q.G && !(this.tolong.G && this.tolong.warna === WARNA[2])) return q; /* an event without a job (kejadian.js): before petrol in amber, after red */ return this.tolong.G ? this.tolong : this.arah; } // the guide that is drawn

  // ---------- for the phone ---------- (hp.js): the offers of this area with the metres to each, the nearest service points, and the way to one of them, which is no job and pays nothing
  kataJ(j) { return KERJA[j].kata; } sisaJ() { return this.sisaA(this.aktif); }
  daftarT() { const { P } = this, w = this.wil(P.x, P.z); if (!w || !this.s) return []; return this.tawaran(w).filter(Boolean).map((o) => ({ o, jenis: o.jenis, jarak: this.jarakO(o), upah: o.upah, harga: o.harga, batas: o.batas, jam: o.jam, d: rute(P, o.dari).m })).sort((a, b) => a.d - b.d); }
  terdekatS(J) { // one of each kind: by road in this area, else in the area with the shortest way there. Nothing on a circuit
    const { P, k } = this, sini = siteAt(P.x, P.z), semua = [null, ...SITES.filter((q) => q.kind !== 'track')]; if (sini?.kind === 'track') return [];
    return J.map((j) => { let b = null; for (const S of [[sini], semua]) { for (const st of S) for (const q of k.titik(st)) if (q.jenis === j) { const R = rute(P, q); if (R.m < 1e8 && (!b || R.m < b.m)) b = { jenis: j, x: q.x, z: q.z, pad: q.pad, m: R.m, lain: R.lewat.length ? this.namaWil(this.wil(q.x, q.z)) : '' }; } if (b || j === 'warung') break; /* there is one only on the main map */ } return b; }).filter(Boolean);
  }
  diCari(q) { const c = this.cariT; return !!c && c.x === q.x && c.z === q.z; }
  cariKe(q, diam) { if (!q && !this.cariT) return; this.cariT = q; this.cari.tuju(q); if (diam) return; this.tandai(); this.tampil = ''; this.tx = 0; this.hud(); }
  cariJ(dt) { const q = this.cariT; if (!q) return; this.cari.detak(dt); if (hyp(q.x - this.P.x, q.z - this.P.z) < q.pad + 6) { this.cariKe(null); this.k.g.bunyi(); } } // there

  // ---------- marks ----------
  tandai() { // what the two maps show of the jobs, which karier.js draws with its own
    const a = this.aktif, T = []; if (a) { const L = this.langkah(a), q = L.ke(a); T.push({ st: siteAt(q.x, q.z)?.id || 'puncak', L: [a.tahap < 0 ? a.jenis : L.tanda], x: q.x, z: q.z, l: 3 }); if (this.arah.lewat[0]) { const u = this.arah.ujung; T.push({ st: this.arah.di, L: ['tujuan'], x: u.x, z: u.z, l: 3 }); } } else if (this.w && this.s) { const id = this.situs(this.w)?.id || 'puncak'; for (const w of id === 'puncak' ? ['puncak', 'jakarta'] : [id]) for (const o of this.tawaran(w)) if (o) T.push({ st: id, L: [o.jenis], x: o.dari.x, z: o.dari.z, l: 0, tawar: true }); }
    if (this.cariT) { const q = this.cariT, n = { spbu: this.k.listrik ? 'colok' : 'pompa', mart: 'toko', dealer: 'dealer' }[q.jenis] || 'mangkuk'; T.push({ st: siteAt(q.x, q.z)?.id || 'puncak', L: [n], x: q.x, z: q.z, l: 3 }); if (this.cari.lewat[0]) { const u = this.cari.ujung; T.push({ st: this.cari.di, L: ['tujuan'], x: u.x, z: u.z, l: 3 }); } }
    if (this.kejadian) T.push(...this.kejadian.tanda()); this.tanda = T;
  }
  sinkron() { // people, marks above their heads, the lost thing and the load: only what is near, and only what changed
    const { P } = this, D = this.g.dunia, a = this.aktif, ingin = new Map(), orang = (n, q, siapa, tanda) => { if (hyp(q.x - P.x, q.z - P.z) < (this.hidup.has(n) ? 450 : 350)) ingin.set(n, () => { const y = groundAt(q.x, q.z); return [D.orang(q.x, q.z, q.yaw ?? 0, siapa), D.penanda(tanda, q.x, y + 2.35, q.z)]; }); };
    if (a && a.tahap < 0) orang('dari' + a.dari.x + a.jenis, a.dari, a.siapa, a.jenis); /* as the offer stood there */ else if (a) { const L = this.langkah(a), q = L.ke(a); if (L === LANGKAH.antar || L === LANGKAH.kembali) orang('ke' + q.x + L.tanda, q, L === LANGKAH.kembali ? a.siapa : (a.siapa + 5) % 12, L.tanda); else if (L === LANGKAH.foto && hyp(q.x - P.x, q.z - P.z) < 350) ingin.set('foto' + q.x, () => [D.penanda('foto', q.x, groundAt(q.x, q.z) + 2.6, q.z)]); else if (L === LANGKAH.cari && hyp(q.x - P.x, q.z - P.z) < 400) ingin.set('barang' + q.x, () => [D.barang(a.barang.jenis, a.barang.x, a.barang.z)]); if (a.jenis === 'tolong' && L === LANGKAH.toko) orang('ke' + a.dari.x + 'seru', a.dari, a.siapa, 'seru'); if (L === LANGKAH.toko && hyp(q.x - P.x, q.z - P.z) < (this.hidup.has('toko' + q.x) ? 450 : 350)) ingin.set('toko' + q.x, () => [D.penanda(L.tanda, q.x, groundAt(q.x, q.z) + TOKO_T, q.z)]); /* a shop has no person to carry the mark: it floats over the forecourt, above the sign */ }
    else if (this.k.on && this.w && this.s) for (const o of this.tawaran(this.w)) if (o) orang('dari' + o.dari.x + o.jenis, o.dari, o.siapa, o.jenis);
    for (const [n, H] of this.hidup) if (!ingin.has(n)) { for (const h of H) h?.lepas?.(); this.hidup.delete(n); } for (const [n, f] of ingin) if (!this.hidup.has(n)) this.hidup.set(n, f());
    const jalan = a?.tahap >= 0, beban = !this.k.on ? null : jalan && KERJA[a.jenis].muatan ? KERJA[a.jenis].muatan : this.s?.oleh ? 'oleh' : null, pen = jalan && a.jenis === 'ojek' ? a.siapa : this.k.on ? this.kejadian?.penumpang ?? null : null, b = beban + '|' + pen + '|' + this.g.motor(); if (b !== this.badan) { this.badan = b; D.muatan(beban); if (D.ojek(pen) === false && pen !== null) { if (a?.jenis === 'ojek') this.gagal('Motor ini tanpa jok penumpang'); else this.kejadian.habis('gagal'); } }
  }
  bersih() { this.k.ucap.hapus(); this.ada = false; this.ajak = null; for (const H of this.hidup.values()) for (const h of H) h?.lepas?.(); this.hidup.clear(); this.tanda = []; this.arah.tuju(null); this.tolong.tuju(null); this.cariKe(null, true); if (this.badan) { this.g.dunia.muatan(null); this.g.dunia.ojek(null); } this.badan = ''; this.w = this.idK = null; this.lagi = true; this.tampil = ''; } // casual mode: as if none of this were there

  // ---------- the maps ---------- k pixels per metre, a its turn, cx and cy the rider on it, S its size, R its radius, r half a mark
  lingkaran(g, x, y, k) { g.beginPath(); g.arc(x, y, LINGKAR * k, 0, 7); g.fillStyle = 'rgba(47,141,255,.25)'; g.fill(); g.lineWidth = 3; g.strokeStyle = BIRU; g.stroke(); }
  petaBawah(g, k, a, cx, cy, S, R) { // small map, below the dots: the way, and the search circle
    if (!this.k.on) return; const A = this.aktif, L = this.langkah(A); if (L?.lingkar && siteAt(A.lingkar.x, A.lingkar.z) === siteAt(this.P.x, this.P.z)) { const c = Math.cos(a), s = Math.sin(a), dx = (this.P.x - A.lingkar.x) * k, dy = (this.P.z - A.lingkar.z) * k; g.save(); g.beginPath(); g.arc(S / 2, S / 2, R, 0, 7); g.clip(); this.lingkaran(g, dx * c - dy * s + cx, dx * s + dy * c + cy, k); g.restore(); } this.pandu.petaKecil(g, k, a, cx, cy, S, R);
  }
  petaAtas(g, k, a, cx, cy, S, R, r) { // small map, above the marks: an arrow at the rim while the next point lies outside, and the sign to turn round
    if (!this.k.on) return; const D = this.pandu, q = D.ujung; if (!D.G || !q) return; const c = Math.cos(a), s = Math.sin(a), dx = (this.P.x - q.x) * k, dy = (this.P.z - q.z) * k, u = dx * c - dy * s + cx - S / 2, v = dx * s + dy * c + cy - S / 2, d = hyp(u, v);
    if (d > R - r * 2.25) { const w = Math.atan2(v, u), x = S / 2 + (u / d) * (R + 1), y = S / 2 + (v / d) * (R + 1), e = r * 0.8; g.save(); g.translate(x, y); g.rotate(w); g.beginPath(); g.moveTo(0, 0); g.lineTo(-e, -e * 1.1); g.lineTo(-e, e * 1.1); g.closePath(); g.fillStyle = D.warna; g.fill(); g.lineWidth = 2; g.strokeStyle = '#fff'; g.stroke(); g.restore(); } if (D.balik) capTanda(g, ['balik'], S / 2, S - r * 2.2, r * 1.15, 1);
  }
  petaBesar(g, st, sx, sy, k) { if (!this.k.on) return; const A = this.aktif, L = this.langkah(A); if (L?.lingkar && siteAt(A.lingkar.x, A.lingkar.z) === (st || null)) this.lingkaran(g, sx(A.lingkar.x), sy(A.lingkar.z), k); this.pandu.petaBesar(g, st, sx, sy, k); }

  // ---------- a photograph ---------- called by photo mode when a picture was saved; returns a line of text for its title, or nothing
  jepret() {
    const a = this.aktif; if (!a || this.langkah(a) !== LANGKAH.foto) return null; const d = hyp(a.ke.x - this.P.x, a.ke.z - this.P.z); if (d > 80) return ['{0}: {1} lagi', a.ke.nama, this.k.jauh(d)]; if (a.jam && !this.jamPas(a.jam)) return [{ pagi: 'Tunggu pagi ({0})', senja: 'Tunggu senja ({0})', malam: 'Tunggu malam ({0})' }[a.jam], this.rentang(a.jam)]; a.jadi = a.usai = true; /* the thanks and the pay come when the ride is back (periksa) */ const n = this.upah(a); this.simpan(); return ['Foto diterima: +{0}', rupiah(n)];
  }
  jamKini() { return this.g.jam() ?? TETAP[this.g.langit()] ?? 11; } jamPas(j) { const [a, b] = JAM[j], h = this.jamKini(); return (h >= a && h < b) || h + 24 < b; } rentang(j) { return JAM[j].map((h) => String(Math.floor(h % 24)).padStart(2, '0') + '.' + String(Math.round((h % 1) * 60)).padStart(2, '0')).join('-'); }

  // ---------- circuits ---------- the prize of a race by place, for its length, the number of opponents and their level; the fee is a tenth of the first prize
  hadiah(st, putaran, lawan, tingkat, r = 1) { const n = ((st.L * putaran) / 1000) * 6e4 * { mudah: 0.65, sedang: 1, sulit: 1.5 }[tingkat] * (0.5 + 0.1 * lawan); return bulat(n * ([1, 0.5, 0.25][r - 1] || 0), 5000); }
  biaya(...q) { return Math.max(1e4, bulat(this.hadiah(...q) / 10, 5000)); }
  daftar(...q) { if (!this.k.on) return; this.k.ubah(-Math.min(Math.max(0, this.k.uang), this.biaya(...q)), 'balapan'); this.simpan(); } // whoever has less pays what there is
  balapan(r, ...q) { const e = $('hHadiah'), n = this.k.on ? this.hadiah(...q, r) : 0; e.hidden = !this.k.on; if (!this.k.on) return; e.replaceChildren(ikon('piala'), buat('b', '', n ? '+' + rupiah(n) : rupiah(0))); e.classList.toggle('nol', !n); if (n) { this.k.terima(n, 'hadiah'); this.simpan(); } }
  taruhan(...q) { const e = $('kHadiah'); e.hidden = !this.k.on; if (this.k.on) e.replaceChildren(...[1, 2, 3].map((r) => buat('span', '', ikon('piala'), buat('i', '', String(r)), buat('b', '', rupiah(this.hadiah(...q, r))))), buat('span', 'bayar', ikon('tiket'), buat('b', '', rupiah(this.biaya(...q))))); }

  // ---------- souvenirs ----------
  get muatan() { return this.s?.oleh || null; }
  tokoDi(id) { return this.k.titik(this.situs(id)).find((q) => q.jenis === 'mart') || null; }
  hargaOleh(asal, di, m = Infinity) { const [, h] = OLEH[asal]; if (asal === di) return bulat(h * 0.8); const a = this.tokoDi(asal), b = this.tokoDi(di); return a && b ? bulat(h + Math.min(this.jauh(a, b), m / 0.8) * UNTUNG) : 0; } // what one box fetches in area di; m: metres ridden with it
  bisaMuat() { const a = this.aktif; return !(a && (KERJA[a.jenis].muatan || a.jenis === 'ojek')) && this.kejadian?.penumpang == null; } // the seat is free
  beliOleh(id) { const s = this.s, h = OLEH[id][1]; if (this.k.uang < h || !this.bisaMuat() || (s.oleh && (s.oleh.asal !== id || s.oleh.n >= muat(this.g.motor())))) return false; this.k.ubah(-h, 'oleh'); s.oleh ||= { asal: id, n: 0, m: 0 }; s.oleh.m = (s.oleh.m * s.oleh.n) / (s.oleh.n + 1); s.oleh.n++; this.sinkron(); this.simpan(); return true; }
  jualOleh(id) { const s = this.s, o = s.oleh; if (!o) return 0; const n = this.hargaOleh(o.asal, id, o.m) * o.n; s.oleh = null; this.k.ubah(n, 'oleh'); this.k.g.bunyi(); this.sinkron(); this.simpan(); return n; }

  // ---------- panels ---------- two more views of the screen #karier: tugas (the card) and oleh (the trade)
  ubin(d, G) { // more tiles in the panel of a shop: what the job asks for first, and the souvenirs
    const a = this.aktif, L = this.langkah(a), k = this.k; if (L === LANGKAH.toko && d.layanan.includes('eceran') && hyp(d.x - a.toko.x, d.z - a.toko.z) < 5) { const e = k.ubin('titip', a.jenis === 'tolong' ? 'botol' : 't_beli', a.belanja, { bisa: k.uang >= a.harga, harga: a.harga }, () => { if (k.uang < a.harga || a.dibeli) return; k.ubah(-a.harga, 'titip'); a.dibeli = true; this.maju(); k.lukis(); }); e.classList.add('kini'); G.prepend(e); }
    if (d.jenis === 'mart') { const o = this.muatan, e = k.ubin('oleh', 'oleh', 'Oleh-oleh', { bisa: true, info: (o?.n || 0) + '/' + muat(this.g.motor()) }, () => k.buka('oleh', d)); e.lastElementChild.replaceWith(ikon('naik', 'kN')); G.append(e); }
  }
  mundur(L, d) { if (L === 'ucap') { this.k.ucap.tutup(d); return true; } if (L === 'hp') return this.k.hp.mundur(d); if (L === 'tugas' && d.hp) { this.k.buka('hp', { dari: d.dari, hal: 'kerjaan' }); return true; } if (L === 'oleh') { this.k.buka('titik', d); return true; } if (L === 'tugas' && d.dari === 'map') { this.g.peta(); return true; } if (L === 'tugas' && d.dari === 'menu') { this.k.g.menu(); return true; } return false; } // where the panel goes back to
  lukis(L, d, A, G, J) { if (L === 'oleh') return this.lukisOleh(d, A, G, J); this.lukisKartu(d, A, G, J); }
  waktuE(a) { const e = buat('span', 'kU', ikon('jam'), buat('b', '', this.menit(a.batas && a.sisa)), buat('i', 'kB', buat('u', ''))); this.k.setel(e, clamp(a.sisa / a.batas, 0, 1)); e.dataset.l = this.tingkat(a); return e; } menit(d) { d = Math.max(0, Math.ceil(d)); return Math.floor(d / 60) + ':' + String(d % 60).padStart(2, '0'); }
  // what the giver says: [the request, what to know about it or null], as tulis() takes them. The request stands in the list of the phone, both on the job card and in the note that shows for some seconds when a job is taken (kabar)
  cerita(o) {
    const ke = o.ke?.nama, telat = 'Kalau telat, upahnya tinggal separuh.', ganti = () => rupiah(o.harga);
    switch (o.jenis) {
      case 'paket': { const w = this.wil(o.ke.x, o.ke.z); return w !== o.w ? [['Paket ini harus sampai ke {0} di {1}.', ke, this.namaWil(w)], 'Perjalanan jauh ke daerah lain, upahnya besar.'] : o.batas ? [['Paket kilat untuk {0}, jangan sampai telat.', ke], telat] : [['Tolong antarkan paket ini ke {0}.', ke], 'Tidak diburu waktu, yang penting sampai.']; }
      case 'antarkota': { const w = this.wil(o.ke.x, o.ke.z), lepas = o === this.aktif && o.tahap >= 0 && !this.sambung(o, this.idK); return [['Titip kiriman ini ke {0} di {1}, ya.', ke, this.namaWil(w)], lepas ? ['Ada jalan yang dilompati. Lanjutkan dari {0}, atau upahnya tinggal seperempat.', this.namaWil(o.lalu.at(-1))] : 'Antar lewat jalan dan feri. Kalau lompat di peta, upahnya tinggal seperempat.']; }
      case 'makanan': return [['Pesanan makanan untuk {0}, antar selagi hangat.', ke], telat];
      case 'ojek': return [['Saya mau ke {0}. Bisa antar?', ke], 'Bawa motornya halus: penumpang yang nyaman memberi tip.'];
      case 'beli': return [['Titip beli {0} di toko, ya.', o.belanja.toLowerCase()], ['Talangi dulu {0}, nanti diganti bersama upahnya.', ganti]];
      case 'tolong': return ['Motor saya mogok kehabisan bensin. Tolong belikan sebotol.', ['Bensin eceran {0} di toko terdekat, nanti diganti bersama upahnya.', ganti]];
      case 'hilang': return [['Saya kehilangan {0} di sekitar {1}. Bisa bantu carikan?', BARANG[o.barang.jenis][1].toLowerCase(), this.dekat(o.lingkar, o.w)], 'Cari di dalam lingkaran di peta, lalu bawa kembali ke saya.'];
      case 'foto': return o.jam ? [['Saya ingin foto {0} waktu {1}. Bisa ambilkan?', ke, o.jam], ['Datang pada jamnya ({0}), lalu potret dengan mode foto.', this.rentang(o.jam)]] : [['Tolong fotokan {0} untuk saya.', ke], 'Sampai di sana, potret dengan mode foto.'];
    }
    return [KERJA[o.jenis].kata, null];
  }
  dekat(q, w) { let b = null, d = 2500; for (const p of this.tempat(w)) { const m = hyp(p.x - q.x, p.z - q.z); if (p.nama && !p.toko && m < d) { d = m; b = p.nama; } } return b || this.namaWil(w); } // the place nearest to q (no shop: "around the dealer" says little), else the area
  ceritaE(o) { const [a, b] = this.cerita(o); return buat('p', 'kC', kata('b', '', a), ...(b ? [kata('span', '', b)] : [])); }
  kabar(o) { // the giver's words at the top of the ride for some seconds, when a job is taken. Later they are on the phone: Kerjaan, the running job
    const [a, b] = this.cerita(o); this.k.ucap.catatan('t_' + o.jenis, KERJA[o.jenis].kata, a, b, 8000);
  }
  tingkat(a) { const v = a.batas ? a.sisa / a.batas : a.nyaman ?? 1, [y, m] = a.batas ? [0.3, 0.12] : [0.4, 0.15]; return v < m ? 2 : v < y ? 1 : 0; }
  lukisKartu(d, A, G, J) {
    const o = d.tawar || this.aktif, k = this.k, K = o && KERJA[o.jenis]; if (!o) { G.replaceChildren(); return; } tulis(J, K.kata); A.append(k.uangE()); const tujuan = o.ke || o.toko || o.dari, w = this.wil(tujuan.x, tujuan.z), lain = w !== o.w, alur = K.alur(o), ini = d.tawar ? -1 : o.tahap < 0 ? 0 : K.langkah.length < 2 ? alur.length - 1 : o.tahap * 2 + 1;
    const jalur = buat('div', 'kL', ...alur.flatMap((n, i) => [...(i ? [buat('i', 'kG')] : []), ikon(n, i === ini ? 'ini' : '')])), nama = o.jenis === 'hilang' ? BARANG[o.barang.jenis][1] : o.belanja || o.ke?.nama || '', info = [buat('span', 'kU', ikon('t_tujuan'), buat('b', '', k.jauh(d.tawar ? this.jarakO(o) : this.sisaA(o))))], lepas = !d.tawar && o.tahap >= 0 && !this.sambung(o, this.idK);
    if (lain) info.push(buat('span', 'kU', ikon('lorong'), kata('b', '', this.namaWil(w)))); if (lepas) { const e = buat('span', 'kU', ikon('t_balik'), kata('b', '', this.namaWil(o.lalu.at(-1)))); e.dataset.l = 1; info.push(e); } if (o.jam) info.push(buat('span', 'kU', ikon(o.jam), buat('b', '', this.rentang(o.jam)))); if (o.batas) info.push(this.waktuE(o)); if (o.nyaman != null && !d.tawar) { const e = buat('span', 'kU', ikon('t_ojek'), buat('i', 'kB', buat('u', ''))); k.setel(e, o.nyaman); e.dataset.l = this.tingkat(o); info.push(e); } if (o.harga) { const e = buat('span', 'kU', ikon('t_toko'), buat('b', '', rupiah(o.harga))); e.dataset.l = !o.dibeli && k.uang < o.harga ? 3 : 0; info.push(e); }
    const kartu = buat('div', 'kJ', ikon('t_' + o.jenis, 'kD'), buat('div', 'kI', jalur, kata('b', 'kNm', nama), buat('div', 'kR', ...info)), buat('span', 'kH bebas', '+' + rupiah(lepas ? bulat(o.upah * LONCAT, 500) : o.upah))), tombol = (id, ik, x, f, mati) => { const b = buat('button', 'kV ' + id + (mati ? ' mati' : ''), ikon(ik), kata('b', '', x)); b.dataset.l = id; if (mati) b.setAttribute('aria-disabled', true); b.onclick = () => { if (performance.now() - k.bukaT < 300) return; if (mati) { b.classList.remove('goyang'); void b.offsetWidth; b.classList.add('goyang'); return; } f(); }; return b; };
    if (d.tawar) { const sibuk = this.penuh(o), T = tombol('ambil', 'centang', 'Ambil', () => { if (this.ambil(o)) k.mundur(); }, sibuk || (o.harga || 0) > k.uang); if (sibuk) T.append(ikon('oleh')); $('kTutup').hidden = true; G.replaceChildren(kartu, this.ceritaE(o), T, tombol('tolak', 'silang', 'Tidak', () => { this.tolak(o); k.mundur(); })); } else G.replaceChildren(kartu, this.ceritaE(o), tombol('batal', 'silang', 'Batalkan', () => { this.batal(); k.mundur(); }));
  }
  namaWil(w) { return w === 'jakarta' ? 'Jakarta' : w === 'puncak' ? 'Puncak' : this.situs(w)?.short || this.situs(w)?.name || w; }
  lukisOleh(d, A, G, J) {
    const k = this.k, id = siteAt(d.x, d.z)?.id || 'puncak', o = this.muatan, maks = muat(this.g.motor()), n = o?.n || 0, [nama, harga] = OLEH[id], U = []; tulis(J, 'Oleh-oleh'); const kotak = buat('span', 'kU kO', ikon('oleh'), ...Array.from({ length: Math.max(maks, n) }, (_, i) => buat('i', i < n ? 'isi' : ''))); atribut(kotak, 'aria-label', ['{0} dari {1} kotak', n, maks]); A.append(k.uangE(), kotak);
    if (o && o.asal !== id) { const h = this.hargaOleh(o.asal, id, o.m), b = k.ubin('jual', 'oleh', OLEH[o.asal][0], { bisa: true, harga: h * n, info: n + ' x ' + rupiah(h) }, () => { this.jualOleh(id); k.lukis(); }); b.lastElementChild.className = 'kH bebas'; b.lastElementChild.textContent = '+' + rupiah(h * n); U.push(b); }
    else { const boleh = k.uang >= harga && n < maks && this.bisaMuat(); U.push(k.ubin('beli', 'oleh', nama, { bisa: boleh, harga, info: '+1' }, () => { if (this.beliOleh(id)) { k.g.bunyi(); k.lukis(); k.g.select($('kPilih').querySelector('[data-l=beli]')); } })); if (o) { const h = this.hargaOleh(id, id), b = k.ubin('jual', 'silang', 'Kembalikan', { bisa: true, harga: h * n, info: n + ' x ' + rupiah(h) }, () => { this.jualOleh(id); k.lukis(); }); b.lastElementChild.className = 'kH bebas'; b.lastElementChild.textContent = '+' + rupiah(h * n); U.push(b); } }
    const asal = o?.asal || id, L = Object.keys(OLEH).filter((q) => q !== asal && q !== id && (q === 'puncak' || this.situs(q)) && this.tokoDi(q)).map((q) => [q, this.hargaOleh(asal, q)]).sort((a, b) => a[1] - b[1]), P = [...L.slice(0, 3), ...L.slice(3).filter((_, i, S) => i === S.length >> 1 || i >= S.length - 2)]; G.replaceChildren(...U, buat('div', 'kQ', ...P.map(([q, h]) => buat('span', 'kU', buat('b', '', this.namaWil(q)), ikon('naik'), buat('b', 'kY', rupiah(h)))))); // what the box fetches elsewhere: near areas first, then the farthest
  }

  // ---------- the HUD ---------- the fourth item of the strip: kind, metres to go, and a bar for the time or the comfort. Nothing is written unless it has changed
  hud() {
    if (!this.k.on || !this.e) return; const now = performance.now(); if (now < this.tx && this.tampil) return; this.tx = now + 200; const C = this.cariT, mC = C && Number.isFinite(this.cari.sisa) ? this.k.jauh(this.cari.sisa) : '', a = this.aktif, F = this.kilas && now < this.kilas.t ? this.kilas : null; if (!F) this.kilas = null; const L = this.langkah(a), l = a ? this.tingkat(a) : 0, m = !a ? '' : L.lingkar && this.dalamL ? '< ' + Math.round((LINGKAR * NYATA) / 10) * 10 + ' m' : this.k.jauh(this.sisaA(a)), v = !a ? -1 : a.batas ? Math.round(clamp(a.sisa / a.batas, 0, 1) * 50) : a.nyaman != null ? Math.round(a.nyaman * 50) : -1;
    const key = [F ? (F.ok ? 'ok' : 'x') : '', a?.jenis, a?.tahap, m, v, l, this.k.sirkuit, C?.jenis, mC].join(); if (key === this.tampil) return; this.tampil = key; const e = this.e; e.hidden = (!a && !F && !C) || this.k.sirkuit; if (!a && !F) { if (C) { e.dataset.l = 0; e.replaceChildren(ikon('cari'), buat('b', '', mC)); } return; }
    if (F && !a) { e.dataset.l = F.ok ? 4 : 2; e.replaceChildren(ikon(F.ok ? 'centang' : 'silang'), ...(F.ok ? [buat('b', '', '+' + rupiah(F.n))] : [])); return; } e.dataset.l = l; const ik = a.tahap < 0 ? 'orang' : L.tanda === 'tujuan' || L.lingkar || L.tanda === 'foto' ? 't_' + a.jenis : 't_toko'; e.replaceChildren(ikon(ik), buat('b', '', m), ...(v >= 0 ? [buat('i', 'kB', buat('u', ''))] : [])); if (v >= 0) { this.k.setel(e, v / 50); e.dataset.l = l; }
  }
  pasang() { // once, when the menus are built
    this.e = buat('button', 'kU kTg'); this.e.id = 'kTugas'; this.e.hidden = true; this.e.tabIndex = -1; $('kHud').append(this.e); this.e.onclick = () => { this.e.blur(); if (this.aktif) this.k.buka('tugas', { dari: 'hud' }); else if (this.cariT) this.k.hp?.buka('ride', 'cari'); }; if (this.aktif) { this.w = this.wil(this.P.x, this.P.z); this.arahkan(); } saat(() => { this.tampil = ''; this.hud(); });
  }
}
