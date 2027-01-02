// Visit statistics of Touring Fun. Two halves: Statistik lives in the Durable Object and keeps one row per visit in its SQLite storage, one row per finished day and one per player; statsRoute() runs in
// the Worker and serves the owner's page: it checks the session and the rate limits before anything reaches the object, so strangers cannot wake it.
// No client address and no raw User-Agent is stored. README.md in this folder has the messages, the routes and the limits.
import { loginPage, dashPage } from './stats_page.js';

const JAM = 3600000, HARI = 24 * JAM, KEEP = 90, LIST = 3000, TOP = 10, KUNCI = 300, ID = /^[a-z0-9]{12,40}$/, KEY = /^[\w.-]{1,24}$/, NAMA = /^[\p{L}\p{N} _.-]{1,16}$/u;
const num = (v, d) => (Number.isFinite(+v) && +v > 0 ? +v : d), bulat = (v, max) => (typeof v === 'number' && Number.isFinite(v) ? Math.round(Math.max(0, Math.min(max, v))) : 0);
const utuh = (v, max, min = 0) => (Number.isInteger(v) && v >= min && v <= max ? v : null); // a number of a message: a whole one inside its bounds, else null, which leaves it out
const hariWib = (t) => Math.floor((t + 7 * JAM) / HARI), jamWib = (t) => Math.floor(((t + 7 * JAM) % HARI) / JAM), tgl = (h) => new Date(h * HARI).toISOString().slice(0, 10), senin = (h) => h - ((h + 3) % 7); // days are counted in WIB (UTC+7); senin: the Monday of the week of day h (day 0 was a Thursday)
// the one form of a name: names that fold to the same text are the same name (README.md, "Names")
export const lipatNama = (s) => String(s).normalize('NFKC').replace(/[\s_]+/gu, ' ').trim().toUpperCase().toLowerCase().normalize('NFKC');
export { NAMA, batas, hex };
const isi = (s) => { try { return JSON.parse(s) || {}; } catch { return {}; } };
const put = (o, k, n) => o.set(k, (o.get(k) || 0) + n), BAGI = [['c', 'countries'], ['d', 'devices'], ['l', 'languages'], ['b', 'bikes'], ['a', 'areas']];
// what a day adds up to: visits, players, seconds, metres, online, visits active per hour (h), and visits per country, device and language, seconds per bike and area
const hariBaru = () => ({ v: 0, P: new Set(), s: 0, m: 0, o: 0, h: Array(24).fill(0), c: new Map(), d: new Map(), l: new Map(), b: new Map(), a: new Map(), k: { v: 0, s: 0, t: 0, P: new Set(), j: 0, L: 0, r: [0, 0, 0], b: new Map() } });
const catat = (A, r) => { A.v++; A.P.add(r.vid); A.s += r.s; A.m += r.m; A.o += r.o; for (let i = 0; i < 24; i++) if (r.jam >> i & 1) A.h[i]++; put(A.c, r.c || '', 1); put(A.d, r.d || '', 1); put(A.l, r.l || '', 1); for (const [k, n] of Object.entries(isi(r.wil))) put(A.a, k, n); for (const [k, n] of Object.entries(isi(r.mot))) put(A.b, k, n); catatK(A.k, r); };

// ---------- the career in the visits ---------- (README.md, "The career")
// kunjung.ks: seconds ridden in the career, NULL for a page that does not tell. kunjung.kar: '' or JSON { b: { reason: [bookings, rupiah] }, r: [tows, pushes, faints], p: [step of the balance, bikes, levels of six parts] }
const ALASAN = 24, UANG = 1e11, WAJAR = 5e6, WAJAR_JAM = 4e7, DAGANG = 1e8, LANGKAH = 7, BAGIAN = 6; // ALASAN: reasons in a message; UANG: the largest sum; WAJAR, WAJAR_JAM: the income that riding can make in a visit and in an hour of it; DAGANG: what may be spent, or taken for sold bikes, on top of that; LANGKAH: steps of the balance
const objek = (o) => o && typeof o === 'object' && !Array.isArray(o), baikB = (o) => { if (!objek(o)) return null; const L = Object.entries(o); return L.length > ALASAN ? null : L.filter(([k, v]) => /^[a-z0-9_]{1,12}$/.test(k) && Array.isArray(v) && v.length === 2 && utuh(v[0], 1e4, 1) !== null && utuh(v[1], UANG, -UANG) !== null); };
const baikR = (r) => (Array.isArray(r) && r.length === 3 && r.every((n) => utuh(n, 1e4) !== null) ? r : null), baikP = (p) => (Array.isArray(p) && p.length === 3 && utuh(p[0], LANGKAH - 1) !== null && utuh(p[1], 200, 1) !== null && typeof p[2] === 'string' && /^[0-3]{3}[0-2][0-3]{2}$/.test(p[2]) ? p : null);
// what an st says about the career, over what the visit had: a field that is missing or wrong leaves the old one
const karier = (m, lama) => { const q = isi(lama), b = baikB(m.kb), r = baikR(m.kt), p = baikP(m.kp), o = { b: b ? Object.fromEntries(b) : q.b, r: r || q.r, p: p || q.p }; return o.b || o.r || o.p ? JSON.stringify(o) : ''; };
// Does a visit claim more than riding can make? Selling a bike is no income of riding, and a dear bike may be bought with what was saved before, so those two have DAGANG on top; an edited balance that buys the whole shop is over it
const lebih = (L, s) => { const batas = WAJAR + WAJAR_JAM * s * 1000 / JAM; let masuk = 0, jual = 0, keluar = 0; for (const [k, v] of L) if (v[1] < 0) keluar -= v[1]; else if (k === 'jual') jual += v[1]; else masuk += v[1]; return masuk > batas || keluar > batas + DAGANG || jual > batas + DAGANG; };
// One visit into a day: v visits with a career, s seconds in it, t seconds of all visits that tell (the share is s of t), P its players; of the visits that are not over the bound (L counts those) j career seconds, b bookings and sums by reason, r rescues
const catatK = (K, r) => {
  if (r.ks === null || r.ks === undefined) return; K.t += r.s; const q = r.kar ? isi(r.kar) : {}, L = Object.entries(q.b || {}); if (!r.ks && !L.length) return; K.v++; if (r.ks > 0) { K.s += r.ks; K.P.add(r.vid); } if (lebih(L, r.s)) { K.L++; return; }
  K.j += r.ks; (q.r || []).forEach((n, i) => { K.r[i] += n; }); for (const [k, [n, u]] of L) { const o = K.b.get(k) || [0, 0]; o[0] += n; o[1] += u; K.b.set(k, o); }
};
// the newest look (p) of every player: M is visitor → { t, p }; then how many players stand where: the balance by step, bikes owned (1, 2, 3, 4 or 5, 6 to 10, more), level 0 to 3 of each part
const foto = (M, r) => { const p = r.p || (r.kar ? isi(r.kar).p : null); if (p && !(M.get(r.vid)?.t >= r.t1)) M.set(r.vid, { t: r.t1, p }); };
const sebaran = (M) => { const o = { players: M.size, balance: Array(LANGKAH).fill(0), bikes: Array(6).fill(0), parts: Array.from({ length: BAGIAN }, () => [0, 0, 0, 0]) }; for (const { p: [u, n, b] } of M.values()) { o.balance[u]++; o.bikes[n < 4 ? n - 1 : n < 6 ? 3 : n < 11 ? 4 : 5]++; for (let i = 0; i < BAGIAN; i++) o.parts[i][+b[i]]++; } return o; };
const ringkasK = (K) => ({ v: K.v, s: K.s, t: K.t, p: K.P.size, j: K.j, L: K.L, r: K.r, b: [...K.b].map(([k, v]) => [k, ...v]).sort((x, y) => Math.abs(y[2]) - Math.abs(x[2])).slice(0, 60) }); // as harian keeps it, under k in x
const tambah = (s, k, n) => { const o = isi(s); if (k && n > 0 && (Object.hasOwn(o, k) || Object.keys(o).length < 30)) o[k] = (Object.hasOwn(o, k) ? o[k] : 0) + n; return JSON.stringify(o); };

// ---------- in the Worker: what is known about a page when it connects ----------
export function kenali(request, env) {
  const ua = request.headers.get('User-Agent') || '', cf = request.cf || {}, q = new URL(request.url).searchParams, dev = env.DEV === '1';
  const d = /iPad|Tablet|Android(?!.*Mobile)/i.test(ua) ? 'tablet' : /Mobi|iPhone|Android/i.test(ua) ? 'phone' : /Windows|Macintosh|Linux|CrOS|X11/i.test(ua) ? 'computer' : 'other';
  const w = (/Instagram|FBA[NV]|TikTok|musical_ly|\bLine\/|; wv\)/i.test(ua) ? 'In-app' : [['Edge', /Edg/], ['Opera', /OPR\/|Opera/], ['Samsung Internet', /SamsungBrowser/], ['Firefox', /Firefox|FxiOS/], ['Chrome', /Chrome|CriOS/], ['Safari', /Safari/]].find((x) => x[1].test(ua))?.[0]) || 'Other';
  const c = String((dev && q.get('negara')) || cf.country || ''), k = [...String((dev && q.get('kota')) || cf.city || '').replace(/[\p{C}<>]/gu, '')].slice(0, 40).join('');
  const o = { c: /^[A-Z][A-Z0-9]$/.test(c) ? c : '', k, d, w }; if (/Macintosh/.test(ua)) o.mac = 1; // an iPad says it is a Mac; hi tells whether it has a touch screen
  if (dev) o.geser = Math.max(0, Math.min(400 * HARI, Math.round(+q.get('geser')) || 0)); // only for sample data on a local server: a visit this many ms ago
  return encodeURIComponent(JSON.stringify(o));
}

// ---------- in the Durable Object ----------
export class Statistik {
  constructor(ctx, env) {
    this.sql = ctx.storage.sql; this.dev = env.DEV === '1'; this.cap = { tulis: num(env.STATS_WRITES, 30000), baru: num(env.STATS_VISITS, 1000), baca: num(env.STATS_READS, 1500000), jeda: num(env.STATS_GAP_SEC, 20) * 1000 };
    // WITHOUT ROWID and no other index: a new visit is one row written. wil and mot: seconds ridden per area and per bike as JSON; jam: a bit for every hour of the day (WIB) in which the page was heard
    this.sql.exec(`CREATE TABLE IF NOT EXISTS kunjung (hari INTEGER NOT NULL, sid TEXT NOT NULL, vid TEXT NOT NULL, t0 INTEGER NOT NULL, t1 INTEGER NOT NULL, c TEXT, k TEXT, d TEXT, w TEXT, l TEXT, n TEXT DEFAULT '', a TEXT DEFAULT '', b TEXT DEFAULT '',
      s INTEGER DEFAULT 0, m INTEGER DEFAULT 0, f INTEGER DEFAULT 0, o INTEGER DEFAULT 0, jam INTEGER DEFAULT 0, wil TEXT DEFAULT '{}', mot TEXT DEFAULT '{}', PRIMARY KEY (hari, sid)) WITHOUT ROWID`);
    const ada = new Set(this.sql.exec('SELECT name FROM pragma_table_info(?)', 'kunjung').toArray().map((r) => r.name)); // the columns of the career came later (2027-01): added to a table that is there without rewriting its rows
    if (!ada.has('ks')) this.sql.exec('ALTER TABLE kunjung ADD COLUMN ks INTEGER'); if (!ada.has('kar')) this.sql.exec("ALTER TABLE kunjung ADD COLUMN kar TEXT DEFAULT ''");
    // one row per finished day: everything the owner's page shows of it, so the page never reads the visits of 90 days. x: h and the lists of BAGI as JSON, the largest KUNCI of each. (ringkas, the table before 2026-12-31, was never filled on the live server and is not used.)
    this.sql.exec('CREATE TABLE IF NOT EXISTS harian (hari INTEGER PRIMARY KEY, v INTEGER, p INTEGER, s INTEGER, m INTEGER, o INTEGER, x TEXT)');
    // first and last day of every player. The different players of the last n days are those whose last day lies in them, so no list of names has to be held to count them
    this.sql.exec('CREATE TABLE IF NOT EXISTS orang (vid TEXT PRIMARY KEY, h0 INTEGER NOT NULL, h1 INTEGER NOT NULL) WITHOUT ROWID');
    this.sql.exec('CREATE TABLE IF NOT EXISTS jatah (k INTEGER PRIMARY KEY, hari TEXT, tulis INTEGER, baru INTEGER, baca INTEGER)'); // what the statistics used of the plan today (UTC); in storage because the memory is lost when the object sleeps
  }

  // Who rode under which name: one row per name (folded) and player with the last day, for the sign-up of accounts. Without it that question would read every visit of 90 days.
  // The first time it is filled from the visits that are there
  daftarNama() {
    if (this.adaNama) return; this.sql.exec('CREATE TABLE IF NOT EXISTS nama (n TEXT NOT NULL, vid TEXT NOT NULL, hari INTEGER NOT NULL, PRIMARY KEY (n, vid)) WITHOUT ROWID'); this.adaNama = true; if (this.sql.exec('SELECT 1 FROM nama LIMIT 1').toArray().length) return;
    const q = this.sql.exec("SELECT n, vid, MAX(hari) h FROM kunjung WHERE n <> '' GROUP BY n, vid"), L = q.toArray(); this.j.baca += q.rowsRead; for (const r of L) this.catatNama(r.n, r.vid, r.h);
  }

  catatNama(n, vid, h) { this.j.tulis += this.sql.exec('INSERT INTO nama (n, vid, hari) VALUES (?, ?, ?) ON CONFLICT (n, vid) DO UPDATE SET hari = excluded.hari WHERE excluded.hari > hari', lipatNama(n), vid, h).rowsWritten; }

  // has somebody else ridden under this name in the last KEEP days, and this player not? false also when today's rows are used up
  orangLain(n, vid) {
    const j = this.pakai(); if (j.baca >= this.cap.baca || j.tulis >= this.cap.tulis) return false; this.daftarNama(); const k = lipatNama(n), h = hariWib(Date.now()) - KEEP; let baca = 0;
    const ada = (s, ...a) => { const q = this.sql.exec(s, ...a), x = q.toArray().length > 0; baca += q.rowsRead; return x; }, lain = !ada('SELECT 1 FROM nama WHERE n = ? AND vid = ? AND hari > ?', k, vid || '', h) && ada('SELECT 1 FROM nama WHERE n = ? AND hari > ? LIMIT 1', k, h);
    j.baca += baca; this.simpan(); return lain;
  }

  // today's use; the first message of a new UTC day also adds up the day that is finished and clears away old visits
  pakai() {
    const d = new Date().toISOString().slice(0, 10); this.j ||= this.sql.exec('SELECT hari, tulis, baru, baca FROM jatah WHERE k = 1').toArray()[0] || { hari: '', tulis: 0, baru: 0, baca: 0 };
    if (this.j.hari !== d) { this.j = { hari: d, tulis: 0, baru: 0, baca: 0 }; this.rapikan(hariWib(Date.now())); this.lipat(); this.simpan(); } return this.j;
  }

  simpan() { const j = this.j; j.tulis++; this.sql.exec('INSERT INTO jatah (k, hari, tulis, baru, baca) VALUES (1, ?, ?, ?, ?) ON CONFLICT (k) DO UPDATE SET hari = excluded.hari, tulis = excluded.tulis, baru = excluded.baru, baca = excluded.baca', j.hari, j.tulis, j.baru, j.baca); }

  // One day of visits becomes its row in harian
  tutup(h) {
    const q = this.sql.exec('SELECT vid, s, m, o, jam, c, d, l, wil, mot, ks, kar FROM kunjung WHERE hari = ?', h), A = hariBaru(); for (const r of q) catat(A, r); this.j.baca += q.rowsRead; if (!A.v) return;
    const x = { h: A.h, ...(A.k.t || A.k.v ? { k: ringkasK(A.k) } : {}) }; for (const [k] of BAGI) x[k] = [...A[k]].sort((p, q) => q[1] - p[1]).slice(0, KUNCI);
    this.j.tulis += this.sql.exec('INSERT OR REPLACE INTO harian (hari, v, p, s, m, o, x) VALUES (?, ?, ?, ?, ?, ?, ?)', h, A.v, A.P.size, A.s, A.m, A.o, JSON.stringify(x)).rowsWritten;
  }

  // Every finished day gets its row. A day is finished two days later: a page that stays open over midnight still writes into the visit of the day before.
  // What such a page writes after that is not counted. this.ulang: days that sample data of a local server was written into after they were finished
  rapikan(h0) {
    const lagi = this.ulang || []; this.ulang = null; let h = this.sql.exec('SELECT MAX(hari) h FROM harian').toArray()[0].h ?? -1;
    if (h + 1 <= h0 - 2) { const awal = this.sql.exec('SELECT hari FROM kunjung ORDER BY hari LIMIT 1').toArray()[0]?.hari; if (awal !== undefined) for (h = Math.max(h + 1, awal); h <= h0 - 2; h++) { this.tutup(h); const i = lagi.indexOf(h); if (i >= 0) lagi.splice(i, 1); } }
    for (const d of lagi) this.tutup(d);
  }

  // visits older than KEEP days are cleared away, their day stays in harian; at most three days at a time, so that a long pause does not cost everything at once
  lipat() {
    const batas = hariWib(Date.now()) - KEEP; this.daftarNama(); this.j.tulis += this.sql.exec('DELETE FROM nama WHERE hari <= ?', batas).rowsWritten;
    for (let i = 0; i < 3; i++) {
      const h = this.sql.exec('SELECT hari FROM kunjung ORDER BY hari LIMIT 1').toArray()[0]?.hari; if (h === undefined || h > batas || !this.sql.exec('SELECT 1 FROM harian WHERE hari = ?', h).toArray().length) return;
      this.j.tulis += this.sql.exec('DELETE FROM kunjung WHERE hari = ?', h).rowsWritten;
    }
  }

  // the player's first and last day; written only when one of them changes. The first time it fills the table from the visits that are there
  kenal(vid, h) {
    if (!this.ada) { this.ada = true; if (!this.sql.exec('SELECT 1 FROM orang LIMIT 1').toArray().length) this.j.tulis += this.sql.exec('INSERT INTO orang (vid, h0, h1) SELECT vid, MIN(hari), MAX(hari) FROM kunjung GROUP BY vid').rowsWritten; } if (!vid) return;
    const p = this.sql.exec('SELECT h0, h1 FROM orang WHERE vid = ?', vid).toArray()[0]; if (p && h >= p.h0 && h <= p.h1) return;
    this.j.tulis += this.sql.exec('INSERT INTO orang (vid, h0, h1) VALUES (?, ?, ?) ON CONFLICT (vid) DO UPDATE SET h0 = MIN(h0, excluded.h0), h1 = MAX(h1, excluded.h1)', vid, h, h).rowsWritten;
  }

  // the page introduces itself: a new visit, or the same page again after a lost connection. Once per socket. The socket's attachment keeps i (from kenali) and s: [day, session, start, last st, visitor]
  hi(ws, m) {
    const a = ws.deserializeAttachment(); if (!a?.i || a.s || !ID.test(m.v) || !ID.test(m.s)) return; const i = a.i, now = Date.now() - (this.dev && i.geser || 0), h = hariWib(now), j = this.pakai();
    const ada = this.sql.exec('SELECT hari, t0, vid FROM kunjung WHERE sid = ? AND hari IN (?, ?) ORDER BY hari DESC LIMIT 1', m.s, h, h - 1).toArray()[0];
    a.s = ada ? (ada.vid === m.v ? [ada.hari, m.s, ada.t0, 0, m.v] : []) : j.baru < this.cap.baru ? [h, m.s, now, 0, m.v] : []; ws.serializeAttachment(a); // []: this socket is not counted
    if (ada || !a.s.length) return; const l = typeof m.l === 'string' && /^[a-z]{2,3}(-[A-Za-z]{2,4})?$/.test(m.l) ? m.l : '';
    j.baru++; j.tulis += this.sql.exec('INSERT INTO kunjung (hari, sid, vid, t0, t1, c, k, d, w, l, jam) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', h, m.s, m.v, now, now, i.c, i.k, i.mac && m.m === 1 ? 'tablet' : i.d, i.w, l, 1 << jamWib(now)).rowsWritten; this.kenal(m.v, h); this.lama(h); this.simpan();
  }

  lama(h) { if (this.dev && h <= hariWib(Date.now()) - 2 && !(this.ulang ||= []).includes(h)) this.ulang.push(h); } // only sample data comes into a finished day

  // how the visit goes. Dropped silently: too soon after the last one, or the day's budget is used up. Times and distances only grow and cannot run faster than the clock
  st(ws, m) {
    const a = ws.deserializeAttachment(); if (!a?.s?.length) return; const [h, sid, t0, lalu] = a.s, now = Date.now() - (this.dev && a.i.geser || 0); if (lalu && now - lalu < this.cap.jeda) return;
    const j = this.pakai(); if (j.tulis >= this.cap.tulis) return; const r = this.sql.exec('SELECT s, m, n, a, b, wil, mot, ks, kar FROM kunjung WHERE hari = ? AND sid = ?', h, sid).toArray()[0]; if (!r) return;
    a.s = [h, sid, t0, now, a.s[4]]; ws.serializeAttachment(a);
    const s = Math.max(r.s, bulat(utuh(m.s, 2 * HARI / 1000), Math.min(2 * HARI, Math.max(0, now - t0)) / 1000 + 60)), jarak = Math.max(r.m, bulat(utuh(m.m, 2e7), s * 100 + 1000)), ds = s - r.s, kd = utuh(m.ks, 2 * HARI / 1000), ks = kd === null ? r.ks : Math.max(r.ks || 0, Math.min(kd, s)); // 100 m/s: faster than any bike of the game
    const A = typeof m.a === 'string' && KEY.test(m.a) ? m.a : r.a, B = typeof m.b === 'string' && KEY.test(m.b) ? m.b : r.b, n = typeof m.n === 'string' && NAMA.test(m.n.trim()) ? m.n.trim() : r.n;
    j.tulis += this.sql.exec('UPDATE kunjung SET t1 = MAX(t1, ?), n = ?, a = ?, b = ?, s = ?, m = ?, f = MAX(f, ?), o = MAX(o, ?), jam = jam | ?, wil = ?, mot = ?, ks = ?, kar = ? WHERE hari = ? AND sid = ?',
      now, n, A, B, s, jarak, utuh(m.f, 2000) ?? 0, m.o === 1 || a.ol ? 1 : 0, 1 << jamWib(now), tambah(r.wil, A, ds), tambah(r.mot, B, ds), ks, ks === null ? '' : karier(m, r.kar), h, sid).rowsWritten; if (n !== r.n) { this.daftarNama(); this.catatNama(n, a.s[4], h); } this.lama(h); this.simpan();
  }

  // Today's distance of every player who has a name (the day is counted in WIB), the longest first; a player's visits of the day add up and the newest name counts. Each entry is [name, metres, bike].
  // `w` is the same list for the week, from Monday up to today. Both come from one pass over the visits of the week.
  // Kept for a minute. Its reads come out of the budget of the owner's page; when that is used up the list stays as it is
  papan() {
    const now = Date.now(), h = hariWib(now), lama = this.pp?.h === h ? this.pp : null, j = this.pakai(); if (lama && (now - lama.t < (this.dev ? 1000 : 60000) || j.baca >= this.cap.baca)) return lama;
    const kosong = () => ({ top: [], n: 0, urut: new Map() }), p = { h, t: now, ...kosong(), w: kosong() }, per = new Map(), perW = new Map(); if (j.baca >= this.cap.baca) return p;
    const q = this.sql.exec('SELECT hari, vid, n, m, t1, b, mot FROM kunjung WHERE hari >= ? AND hari <= ?', senin(h), h); for (const r of q) { const mot = isi(r.mot); for (const P of r.hari === h ? [per, perW] : [perW]) { const o = P.get(r.vid) || { n: '', m: 0, t: 0, k: {}, b: '', tb: 0 }; o.m += r.m; if (r.n && r.t1 >= o.t) { o.n = r.n; o.t = r.t1; } for (const k of Object.keys(mot)) if (mot[k] > 0) o.k[k] = (Object.hasOwn(o.k, k) ? o.k[k] : 0) + mot[k]; if (r.b && r.t1 >= o.tb) { o.b = r.b; o.tb = r.t1; } P.set(r.vid, o); } } j.baca += q.rowsRead;
    // the bike shown with a player is the one ridden longest in that day or week; without any riding time recorded, the last one
    const motor = (o) => { let k = '', s = 0; for (const [a, n] of Object.entries(o.k)) if (n > s) { k = a; s = n; } k ||= o.b; return typeof k === 'string' && KEY.test(k) ? k : ''; };
    for (const [P, d] of [[per, p], [perW, p.w]]) { const list = [...P].filter((x) => x[1].n && x[1].m > 0).sort((x, y) => y[1].m - x[1].m); list.forEach(([vid, o], i) => d.urut.set(vid, [i + 1, o.m])); d.n = list.length; d.top = list.slice(0, TOP).map(([, o]) => [o.n, o.m, motor(o)]); }
    return this.pp = p;
  }

  // the answer to the message top of a game page: the first TOP players, how many there are, and the place of the player who asks
  top(ws) { const p = this.papan(), vid = ws.deserializeAttachment()?.s?.[4], aku = (d) => (vid && d.urut.get(vid)) || null; return JSON.stringify({ t: 'top', top: p.top, n: p.n, me: aku(p), w: { top: p.w.top, n: p.w.n, me: aku(p.w) } }); } // the week comes in the same answer, under w: pages from before it read only the day

  // Everything the owner's page shows; kept for a minute, and bounded by its own daily budget of rows read. Finished days come from harian, one row each;
  // only today and yesterday are read visit by visit (`live` names them), and so are the newest LIST visits of the table. Players per period come from orang
  baca() {
    const now = Date.now(), j = this.pakai(); if (this.cek && now - this.cek.t < (this.dev ? 1000 : 60000)) return this.cek; if (j.baca >= this.cap.baca) return this.cek || null;
    const h0 = hariWib(now); this.kenal(); this.rapikan(h0); if (this.dev) this.lipat(); let baca = 0;
    const jml = () => ({ visits: 0, players: 0, seconds: 0, metres: 0, online: 0 }), total = { 1: jml(), 7: jml(), 30: jml(), 90: jml() }, days = Array.from({ length: KEEP }, () => [0, 0]), rentang = {}, last = [];
    for (const d of [7, 30, 90]) rentang[d] = { hours: Array(24).fill(0), countries: new Map(), devices: new Map(), languages: new Map(), bikes: new Map(), areas: new Map() };
    const kHari = Array.from({ length: KEEP }, () => [0, 0, 0]), uang = {}, potret = new Map(); for (const d of [7, 30]) uang[d] = { visits: 0, seconds: 0, over: 0, rescues: [0, 0, 0], b: new Map() };
    const masukK = (lalu, k) => { if (!k || lalu < 0 || lalu >= KEEP) return; kHari[lalu] = [k.s, k.t, k.p]; for (const d of [7, 30]) { if (lalu >= d) continue; const U = uang[d]; U.visits += k.v; U.seconds += k.j; U.over += k.L; k.r.forEach((n, i) => { U.rescues[i] += n; }); for (const [a, n, u] of k.b) { const o = U.b.get(a) || [0, 0]; o[0] += n; o[1] += u; U.b.set(a, o); } } };
    const masuk = (lalu, A, p) => { // one day goes into every period that holds it
      if (lalu < 0 || lalu >= KEEP) return; days[lalu] = [A.v, p];
      for (const d of [1, 7, 30, 90]) { if (lalu >= d) continue; const T = total[d]; T.visits += A.v; T.seconds += A.s; T.metres += A.m; T.online += A.o; const R = rentang[d]; if (!R) continue; for (let i = 0; i < 24; i++) R.hours[i] += A.h?.[i] || 0; for (const [k, K] of BAGI) for (const [x, n] of A[k] || []) put(R[K], x, n); }
    };
    const urut = () => { last.sort((x, y) => y.t1 - x.t1); last.length = Math.min(LIST, last.length); }, hidup = [hariBaru(), hariBaru()];
    let q = this.sql.exec('SELECT * FROM kunjung WHERE hari >= ?', h0 - 1); for (const r of q) { catat(hidup[r.hari < h0 ? 1 : 0], r); foto(potret, r); last.push(r); if (last.length >= 2 * LIST) urut(); } baca += q.rowsRead; urut(); hidup.forEach((A, i) => { masuk(i, A, A.P.size); masukK(i, ringkasK(A.k)); }); for (const r of this.fotoLama(h0)) foto(potret, r);
    if (last.length < LIST) { q = this.sql.exec('SELECT * FROM kunjung WHERE hari < ? AND hari > ? ORDER BY hari DESC LIMIT ?', h0 - 1, h0 - KEEP, LIST - last.length); for (const r of q) last.push(r); baca += q.rowsRead; urut(); } // a quiet week: older visits fill the table
    q = this.sql.exec('SELECT hari, v, p, s, m, o, x FROM harian WHERE hari > ? AND hari < ?', h0 - KEEP, h0 - 1); for (const r of q) { const x = isi(r.x); masuk(h0 - r.hari, { ...x, v: r.v, s: r.s, m: r.m, o: r.o }, r.p); masukK(h0 - r.hari, x.k); } baca += q.rowsRead;
    q = this.sql.exec('SELECT COUNT(*) d, SUM(v) v, SUM(s) s, SUM(m) m, MAX(hari) h FROM harian'); const L = q.toArray()[0]; baca += q.rowsRead;
    q = this.sql.exec('SELECT COUNT(*) n, SUM(h1 >= ?) a, SUM(h1 >= ?) b, SUM(h1 >= ?) c, SUM(h1 >= ?) d FROM orang', h0, h0 - 6, h0 - 29, h0 - 89); const O = q.toArray()[0]; baca += q.rowsRead;
    total[1].players = O.a || 0; total[7].players = O.b || 0; total[30].players = O.c || 0; total[90].players = O.d || 0; j.baca += baca; this.simpan();
    for (const R of Object.values(rentang)) for (const k in R) if (R[k] instanceof Map) R[k] = [...R[k]].sort((x, y) => y[1] - x[1]).slice(0, 40);
    const P = this.papan(), dua = hidup[0].v + hidup[1].v, ds = hidup[0].s + hidup[1].s, dm = hidup[0].m + hidup[1].m;
    return this.cek = { t: now, totals: { today: total[1], d7: total[7], d30: total[30], d90: total[90], all: { visits: dua + (L.v || 0), players: O.n || 0, seconds: ds + (L.s || 0), metres: dm + (L.m || 0) } },
      days: days.map((x, i) => [tgl(h0 - i), x[0], x[1]]).reverse(), ranges: rentang, career: { days: kHari.reverse(), money: Object.fromEntries(Object.entries(uang).map(([d, U]) => [d, { ...U, b: [...U.b].map(([k, v]) => [k, ...v]) }])), dist: sebaran(potret) }, top: P.top, topw: P.w.top, live: [tgl(h0 - 1), tgl(h0)], summed: L.h == null ? null : tgl(L.h), // summed: the newest day that has its row in harian
      last: last.map((r) => [r.t0, r.t1, r.n, r.c, r.k, r.d, r.w, r.l, r.b, r.a, r.s, r.m, r.f, r.o ? 1 : 0]) }; // the newest LIST visits, for the table that the page sorts and filters itself. One list per visit keeps the answer small: first, last, name, country, city, device, browser, language, bike, area, seconds, metres, places, online
  }

  // the newest look at the career of every player in the finished days of the last 7 (today and yesterday are read anyway). Those days do not change any more, so they are read once a day for as long as the object stays awake
  fotoLama(h0) {
    if (this.fl?.h !== h0 || this.dev) { const q = this.sql.exec("SELECT vid, t1, kar FROM kunjung WHERE hari >= ? AND hari < ? AND kar <> ''", h0 - 6, h0 - 1), M = new Map(); for (const r of q) foto(M, r); this.j.baca += q.rowsRead; this.fl = { h: h0, L: [...M].map(([vid, x]) => ({ vid, t1: x.t, p: x.p })) }; } return this.fl.L;
  }

  jatah() { const j = this.pakai(); return { writes: [j.tulis, this.cap.tulis], visits: [j.baru, this.cap.baru], reads: [j.baca, this.cap.baca] }; }
}

// ---------- in the Worker: the owner's page ----------
export const STATS = '/touring-fun/stats';
const te = new TextEncoder(), COOKIE = 'tf_stats', AGE = 30 * 86400, hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
let darurat = ''; // the key of the counters on a server without STATS_KEY (accounts work without it): a random one for each isolate, so there they count in its memory only
const kunci = (env) => crypto.subtle.importKey('raw', te.encode(env.STATS_KEY || (darurat ||= crypto.randomUUID())), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), tanda = async (env, s) => crypto.subtle.sign('HMAC', await kunci(env), te.encode(s));
const sama = async (env, x, y) => crypto.subtle.timingSafeEqual(await tanda(env, 'banding:' + x), await tanda(env, 'banding:' + y)); // equal lengths and constant time whatever comes in
const HEAD = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'X-Frame-Options': 'DENY', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'" };
const jawab = (body, status = 200, more = {}) => new Response(body, { status, headers: { ...HEAD, 'Content-Type': 'text/plain; charset=utf-8', ...more } }), json = (o, status = 200, more) => jawab(JSON.stringify(o), status, { 'Content-Type': 'application/json; charset=utf-8', ...more });
function html(page, status = 200, more = {}) {
  const nonce = hex(crypto.getRandomValues(new Uint8Array(16)));
  return jawab(page(nonce), status, { 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': `default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'`, ...more });
}

// Fixed windows, counted in this isolate's memory (exact) and in the Cache API (shared inside one Cloudflare data centre). The key is an HMAC of the address, so the address itself is written nowhere. Returns 0, or the seconds to wait
const hitung = new Map();
async function batas(request, env, jenis, max, detik, siapa) { // siapa: count for this instead of the client's address
  let ip = siapa || request.headers.get('CF-Connecting-IP') || 'lokal'; if (ip.includes(':')) { const [x, y] = ip.toLowerCase().split('::'), kiri = x.split(':').filter(Boolean), kanan = (y || '').split(':').filter(Boolean); ip = [...kiri, ...(y === undefined ? [] : Array(Math.max(0, 8 - kiri.length - kanan.length)).fill('0')), ...kanan].slice(0, 4).map((s) => s.replace(/^0+(?=.)/, '')).join(':'); } // one household has a whole /64
  const now = Date.now() / 1000, w = Math.floor(now / detik), tunggu = Math.max(1, Math.ceil((w + 1) * detik - now)), k = hex(await tanda(env, `batas:${jenis}:${w}:${ip}`)), url = new URL(`${STATS}/_batas/${k}`, request.url).href;
  let cache = null, n = 0; try { cache = await caches.open('touring-fun-stats'); const r = await cache.match(url); if (r) n = +(await r.text()) || 0; } catch { /* no cache here: the memory still counts */ }
  n = Math.max(n, hitung.get(k) || 0) + 1; hitung.delete(k); hitung.set(k, n); if (hitung.size > 5000) hitung.delete(hitung.keys().next().value);
  if (n <= max + 1) try { await cache?.put(url, new Response(String(n), { headers: { 'Cache-Control': `max-age=${tunggu}` } })); } catch { /* as above */ }
  return n > max ? tunggu : 0;
}

async function masuk(request, env) { // a valid session: "<expiry>.<signature of the expiry>"
  const c = (request.headers.get('Cookie') || '').split(';').map((s) => s.trim()).find((s) => s.startsWith(COOKIE + '='))?.slice(COOKIE.length + 1), m = /^(\d{10})\.([0-9a-f]{64})$/.exec(c || '');
  return !!m && await sama(env, m[2], hex(await tanda(env, 'sesi:' + m[1]))) && +m[1] > Date.now() / 1000;
}

const kue = (v, age) => `${COOKIE}=${v}; Path=${STATS}; Max-Age=${age}; HttpOnly; Secure; SameSite=Strict`, pulang = (cookie) => jawab(null, 303, { Location: STATS, 'Set-Cookie': cookie });

// The accounts in numbers, for the career section: a few sums of the D1 database, kept for a minute. null without the binding, without the tables or when it does not answer: the page opens all the same
// An account counts as active by the last use of a session, which is written at most once a day. Saves without a career have a worth of 0 and are left out of the median
let akunS = null;
async function ringkasAkun(env) {
  const now = Date.now(); if (!env.DB) return null; if (akunS && now - akunS.t < (env.DEV === '1' ? 1000 : 60000)) return akunS.v; const D = env.DB, tgl0 = (i) => new Date(now - i * HARI).toISOString().slice(0, 10), T = 'simpan s JOIN akun a ON a.id = s.akun WHERE a.tanda = 0 AND s.harta <> 0'; let v = null;
  try {
    const [a, j, m] = (await D.batch([D.prepare('SELECT COUNT(*) n, SUM(dilihat >= ?) a, SUM(dilihat >= ?) b, SUM(tanda <> 0) t FROM akun').bind(now - 7 * HARI, now - 30 * HARI), D.prepare('SELECT hari, baru FROM jatah WHERE hari >= ?').bind(tgl0(29)),
      D.prepare(`WITH k AS (SELECT COUNT(*) n FROM ${T}) SELECT (SELECT n FROM k) n, AVG(harta) m FROM (SELECT s.harta FROM ${T} ORDER BY s.harta LIMIT 2 - (SELECT n FROM k) % 2 OFFSET (SELECT (n - 1) / 2 FROM k))`)])).map((r) => r.results), B = new Map(j.map((r) => [r.hari, r.baru]));
    v = { all: a[0].n, d7: a[0].a || 0, d30: a[0].b || 0, flagged: a[0].t || 0, median: m[0]?.m ?? null, saves: m[0]?.n || 0, days: Array.from({ length: 30 }, (_, i) => [tgl0(29 - i), B.get(tgl0(29 - i)) || 0]) };
  } catch (e) { console.error('stats akun', e?.message); } akunS = { t: now, v }; return v;
}

export async function statsRoute(request, env, path) {
  if (!env.STATS_KEY) return jawab('Not found\n', 404); const sub = path.slice(STATS.length), get = request.method === 'GET', post = request.method === 'POST';
  if (!['', '/', '/api', '/login', '/logout'].includes(sub)) return jawab('Not found\n', 404); const perlu = sub === '/login' || sub === '/logout' ? 'POST' : 'GET'; if (!(perlu === 'GET' ? get : post)) return jawab('Method not allowed\n', 405, { Allow: perlu });
  if (post && !['same-origin', 'none', null].includes(request.headers.get('Sec-Fetch-Site'))) return jawab('Forbidden\n', 403); // a form on another site
  const tunggu = sub === '/login' ? await batas(request, env, 'login', num(env.STATS_LOGINS, 5), 600) : await batas(request, env, 'page', num(env.STATS_PAGES, 60), 60);
  if (tunggu) { const h = { 'Retry-After': String(tunggu) }; return sub === '/api' ? json({ error: 'rate', wait: tunggu }, 429, h) : html((n) => loginPage(n, `Too many requests. Try again in ${tunggu > 90 ? Math.ceil(tunggu / 60) + ' minutes' : tunggu + ' seconds'}.`), 429, h); }
  if (sub === '/logout') return pulang(kue('', 0));
  if (sub === '/login') {
    if (+(request.headers.get('Content-Length') ?? 1e9) > 2000) return jawab('Too large\n', 413); let k = ''; try { k = String((await request.formData()).get('key') || ''); } catch { /* not a form */ }
    if (!k || !await sama(env, k, env.STATS_KEY)) return html((n) => loginPage(n, 'That key is not right.'), 401); const exp = String(Math.floor(Date.now() / 1000) + AGE); return pulang(kue(`${exp}.${hex(await tanda(env, 'sesi:' + exp))}`, AGE));
  }
  if (!await masuk(request, env)) return sub === '/api' ? json({ error: 'login' }, 401) : html((n) => loginPage(n, ''));
  if (sub !== '/api') return html(dashPage);
  try { const [d, akun] = await Promise.all([env.DUNIA.getByName('dunia').stats(), ringkasAkun(env)]); return json({ ...d, accounts: akun }); } catch { return json({ error: 'server' }, 503, { 'Retry-After': '60' }); }
}
