// The controls page (screen #kontrol): every action once, with its key, its gamepad button and, on a phone, its button or gesture on the screen. main.js opens it from the start menu and from the map screen.
// Which columns show is decided by the CSS in index.html: keyboard and gamepad on a computer; on a phone the screen, and the gamepad once one was used (body class pad-pernah, tombol.js).
import { tulis, simpul } from './bahasa.js';
// [action, keyboard, gamepad, phone]. [W] is a drawn key or button, the rest are words; both are looked up in bahasa.js. A gamepad entry of two holds type A and type B (main.js: opt.pad, body class pad-b)
// A phone entry that is a list holds the side of the screen and one text for each of its controls: analog, tombol, setir (main.js: opt.kiri, opt.kanan, body classes kiri-* and kanan-*)
const ISI = [
  [['Berkendara', [
    ['Gas', '[W] [\u2191]', ['[RT]', '[Stik kanan \u2191]'], ['kanan', 'jempol kanan ke atas', '[GAS]']],
    ['Rem, mundur', '[S] [\u2193]', ['[LT]', '[Stik kanan \u2193]'], ['kanan', 'jempol kanan ke bawah', '[REM]']],
    ['Rebah', '[A] [D] [\u2190] [\u2192]', '[Stik kiri]', ['kiri', 'jempol kiri, atau [GYRO] dan miringkan ponsel', 'tombol kiri dan kanan, atau [GYRO] dan miringkan ponsel', 'putar setir, atau [GYRO] dan miringkan ponsel']],
    ['Lihat sekitar', 'geser mouse', ['[Stik kanan]', '[LT] kiri, [RT] kanan'], ''],
    ['Lihat belakang', '[V]', ['[Stik kanan] ke bawah', '[LT] + [RT]'], ''],
    ['Kamera', '[C]', '[Y]', '[Kamera]'],
    ['Klakson', '[Spasi] [H]', '[RB]', 'tombol pengeras suara'],
    ['Sein kiri, kanan', '[Z] [X]', '[X] [B]', 'dua tombol panah'],
    ['Kembali ke jalan', '[R]', '[LB]', '[Jalan]'],
    ['Balapan, keluar sirkuit', '[E]', '[A]', 'ketuk tulisannya'],
    ['Auto steer', '[B]', '[R3]', 'ketuk [AUTO STEER]'],
    ['Turun, naik motor', '[T]', '[L3]', 'ketuk tulisannya'],
    ['Menu dan peta', '[M] [Esc]', '[Start]', '[Menu] atau peta kecil'],
    ['HP', '[I]', 'tahan [Select]', '[HP]', 'hpK'], // career mode only (index.html)
    ['Mode foto', '[F]', '[D-pad \u2191]', '[Foto]'],
    ['Suara', '[N]', '', '[Menu]'],
  ]], ['Musik', [
    ['Putar atau jeda', '[K]', '[D-pad \u2193]', 'bar musik'],
    ['Berikutnya, sebelumnya', '[.] [,]', '[D-pad \u2192] [D-pad \u2190]', 'bar musik'],
  ]]],
  [['Menu', [
    ['Pindah', '[\u2190] [\u2191] [\u2193] [\u2192]', '[D-pad] atau stik kiri', ''],
    ['Pilih', '[Enter]', '[A]', 'ketuk'],
    ['Kembali', '[Esc]', '[B]', '[Kembali]'],
  ]], ['Jalan kaki', [ // on foot (walk mode); photo mode then starts as a selfie
    ['Maju, mundur', '[W] [S]', '[Stik kiri]', 'jempol kanan'],
    ['Belok', '[A] [D]', '[Stik kiri]', 'jempol kiri'],
    ['Kembali ke motor', '[R]', '[LB]', '[Jalan]'],
  ]], ['Mode foto', [
    ['Terbang', '[W] [A] [S] [D]', '[Stik kiri]', '[Maju] [Mundur]'],
    ['Naik, turun', '[Spasi] [C]', '[A] [LT]', 'geser dua jari'],
    ['Lebih cepat', '[Shift]', '', ''],
    ['Lihat', 'geser mouse', '[Stik kanan]', 'geser satu jari'],
    ['Zum', '[Q] [E] atau roda', '[D-pad \u2191] [D-pad \u2193]', 'cubit dua jari'],
    ['Miring', '[Z] [X]', '[D-pad \u2190] [D-pad \u2192]', ''],
    ['Tegak', '[T]', '[R3]', ''],
    ['Atur jam', '[1] [2]', '[LB] [RB]', '[Jam \u2212] [Jam +]'],
    ['Sembunyikan tulisan', '[H]', '[Y]', '[Sembunyikan] lalu ketuk untuk kembali'],
    ['Simpan gambar', '[Enter]', '[X]', '[Simpan]'],
    ['Kembali', '[F] [Esc]', '[B] [Start]', '[Kembali]'],
  ]]],
];
const buat = (tag, c, ...isi) => { const e = document.createElement(tag); if (c) e.className = c; e.append(...isi); return e; }, kata = (tag, c, x) => { const e = buat(tag, c); tulis(e, x); return e; };
function tombol2(s, pad) { return s.split(/(\[[^\]]+\])/).filter((q) => q.trim()).flatMap((q) => { const w = q.trim(), k = w[0] === '[' ? w.slice(1, -1) : null; return [k ? kata('b', !pad ? '' : k === 'R3' ? 'r3' : k === 'L3' ? 'l3' : /^[ABXY]$/.test(k) ? k : '', k) : buat('span', '', simpul(w)), ' ']; }); }
export function kontrol(el) {
  el.replaceChildren(...ISI.map((kolom) => buat('div', 'kol', ...kolom.map(([judul, L]) => buat('section', '', buat('div', 'br jdl', kata('h3', '', judul), kata('span', 'kbk', 'Keyboard'), kata('span', 'jari', 'Layar'), kata('span', 'padk', 'Gamepad')),
    ...L.map(([aksi, k, p, j, c]) => buat('div', 'br' + (j ? '' : ' tj') + (c ? ' ' + c : ''), kata('span', '', aksi), buat('span', 'kbk', ...tombol2(k)), buat('span', 'jari', ...(Array.isArray(j) ? j.slice(1).map((q, i) => buat('span', 'jv v-' + j[0] + '-' + ['analog', 'tombol', 'setir'][i], ...tombol2(q))) : tombol2(j || '\u2013'))), buat('span', 'padk', ...(Array.isArray(p) ? p.map((q, i) => buat('span', i ? 'tb' : 'ta', ...tombol2(q, true))) : tombol2(p || '\u2013', true))))))))));
}
