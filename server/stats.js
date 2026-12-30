// Visit statistics of Touring Fun. Two halves: Statistik lives in the Durable Object and keeps one row per visit in its SQLite storage; statsRoute() runs in
// the Worker and serves the owner's page: it checks the session and the rate limits before anything reaches the object, so strangers cannot wake it.
// No client address and no raw User-Agent is stored. README.md in this folder has the messages, the routes and the limits.
import { loginPage, dashPage } from './stats_page.js';

const JAM = 3600000, HARI = 24 * JAM, KEEP = 90, LIST = 3000, TOP = 10, ID = /^[a-z0-9]{12,40}$/, KEY = /^[\w.-]{1,24}$/, NAMA = /^[\p{L}\p{N} _.-]{1,16}$/u;
const num = (v, d) => (Number.isFinite(+v) && +v > 0 ? +v : d), bulat = (v, max) => (typeof v === 'number' && Number.isFinite(v) ? Math.round(Math.max(0, Math.min(max, v))) : 0);
const hariWib = (t) => Math.floor((t + 7 * JAM) / HARI), jamWib = (t) => Math.floor(((t + 7 * JAM) % HARI) / JAM), tgl = (h) => new Date(h * HARI).toISOString().slice(0, 10), senin = (h) => h - ((h + 3) % 7); // days are counted in WIB (UTC+7); senin: the Monday of the week of day h (day 0 was a Thursday)
const isi = (s) => { try { return JSON.parse(s) || {}; } catch { return {}; } };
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
    this.sql.exec('CREATE TABLE IF NOT EXISTS ringkas (hari INTEGER PRIMARY KEY, v INTEGER, p INTEGER, s INTEGER, m INTEGER, o INTEGER)'); // one row per day older than KEEP days
    this.sql.exec('CREATE TABLE IF NOT EXISTS jatah (k INTEGER PRIMARY KEY, hari TEXT, tulis INTEGER, baru INTEGER, baca INTEGER)'); // what the statistics used of the plan today (UTC); in storage because the memory is lost when the object sleeps
  }

  // today's use; the first message of a new UTC day also clears away old visits
  pakai() {
    const d = new Date().toISOString().slice(0, 10); this.j ||= this.sql.exec('SELECT hari, tulis, baru, baca FROM jatah WHERE k = 1').toArray()[0] || { hari: '', tulis: 0, baru: 0, baca: 0 };
    if (this.j.hari !== d) { this.j = { hari: d, tulis: 0, baru: 0, baca: 0 }; this.lipat(); this.simpan(); } return this.j;
  }

  simpan() { const j = this.j; j.tulis++; this.sql.exec('INSERT INTO jatah (k, hari, tulis, baru, baca) VALUES (1, ?, ?, ?, ?) ON CONFLICT (k) DO UPDATE SET hari = excluded.hari, tulis = excluded.tulis, baru = excluded.baru, baca = excluded.baca', j.hari, j.tulis, j.baru, j.baca); }

  // visits older than KEEP days become one row per day; at most three days at a time, so that a long pause does not cost everything at once
  lipat() {
    const batas = hariWib(Date.now()) - KEEP;
    for (let i = 0; i < 3; i++) {
      const h = this.sql.exec('SELECT hari FROM kunjung ORDER BY hari LIMIT 1').toArray()[0]?.hari; if (h === undefined || h > batas) return;
      const q = this.sql.exec('SELECT COUNT(*) v, COUNT(DISTINCT vid) p, SUM(s) s, SUM(m) m, SUM(o) o FROM kunjung WHERE hari = ?', h), r = q.toArray()[0];
      this.sql.exec('INSERT INTO ringkas (hari, v, p, s, m, o) VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT (hari) DO UPDATE SET v = v + excluded.v, p = p + excluded.p, s = s + excluded.s, m = m + excluded.m, o = o + excluded.o', h, r.v, r.p, r.s, r.m, r.o);
      this.j.tulis += 1 + this.sql.exec('DELETE FROM kunjung WHERE hari = ?', h).rowsWritten; this.j.baca += q.rowsRead * 2;
    }
  }

  // the page introduces itself: a new visit, or the same page again after a lost connection. Once per socket. The socket's attachment keeps i (from kenali) and s: [day, session, start, last st, visitor]
  hi(ws, m) {
    const a = ws.deserializeAttachment(); if (!a?.i || a.s || !ID.test(m.v) || !ID.test(m.s)) return; const i = a.i, now = Date.now() - (this.dev && i.geser || 0), h = hariWib(now), j = this.pakai();
    const ada = this.sql.exec('SELECT hari, t0, vid FROM kunjung WHERE sid = ? AND hari IN (?, ?) ORDER BY hari DESC LIMIT 1', m.s, h, h - 1).toArray()[0];
    a.s = ada ? (ada.vid === m.v ? [ada.hari, m.s, ada.t0, 0, m.v] : []) : j.baru < this.cap.baru ? [h, m.s, now, 0, m.v] : []; ws.serializeAttachment(a); // []: this socket is not counted
    if (ada || !a.s.length) return; const l = typeof m.l === 'string' && /^[a-z]{2,3}(-[A-Za-z]{2,4})?$/.test(m.l) ? m.l : '';
    j.baru++; j.tulis += this.sql.exec('INSERT INTO kunjung (hari, sid, vid, t0, t1, c, k, d, w, l, jam) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', h, m.s, m.v, now, now, i.c, i.k, i.mac && m.m === 1 ? 'tablet' : i.d, i.w, l, 1 << jamWib(now)).rowsWritten; this.simpan();
  }

  // how the visit goes. Dropped silently: too soon after the last one, or the day's budget is used up. Times and distances only grow and cannot run faster than the clock
  st(ws, m) {
    const a = ws.deserializeAttachment(); if (!a?.s?.length) return; const [h, sid, t0, lalu] = a.s, now = Date.now() - (this.dev && a.i.geser || 0); if (lalu && now - lalu < this.cap.jeda) return;
    const j = this.pakai(); if (j.tulis >= this.cap.tulis) return; const r = this.sql.exec('SELECT s, m, n, a, b, wil, mot FROM kunjung WHERE hari = ? AND sid = ?', h, sid).toArray()[0]; if (!r) return;
    a.s = [h, sid, t0, now, a.s[4]]; ws.serializeAttachment(a);
    const s = Math.max(r.s, bulat(m.s, Math.min(2 * HARI, Math.max(0, now - t0)) / 1000 + 60)), jarak = Math.max(r.m, bulat(m.m, s * 100 + 1000)), ds = s - r.s; // 100 m/s: faster than any bike of the game
    const A = typeof m.a === 'string' && KEY.test(m.a) ? m.a : r.a, B = typeof m.b === 'string' && KEY.test(m.b) ? m.b : r.b, n = typeof m.n === 'string' && NAMA.test(m.n.trim()) ? m.n.trim() : r.n;
    j.tulis += this.sql.exec('UPDATE kunjung SET t1 = MAX(t1, ?), n = ?, a = ?, b = ?, s = ?, m = ?, f = MAX(f, ?), o = MAX(o, ?), jam = jam | ?, wil = ?, mot = ? WHERE hari = ? AND sid = ?',
      now, n, A, B, s, jarak, bulat(m.f, 2000), m.o === 1 || a.ol ? 1 : 0, 1 << jamWib(now), tambah(r.wil, A, ds), tambah(r.mot, B, ds), h, sid).rowsWritten; this.simpan();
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

  // everything the owner's page shows, from one pass over the visits; kept for a minute, and bounded by its own daily budget of rows read
  baca() {
    const now = Date.now(), j = this.pakai(); if (this.cek && now - this.cek.t < (this.dev ? 1000 : 60000)) return this.cek; if (j.baca >= this.cap.baca) return this.cek || null; if (this.dev) this.lipat();
    const h0 = hariWib(now), jml = () => ({ visits: 0, players: new Set(), seconds: 0, metres: 0, online: 0 }), total = { 1: jml(), 7: jml(), 30: jml(), 90: jml() }, days = Array.from({ length: KEEP }, () => [0, new Set()]), last = [];
    const rentang = {}, put = (o, k, n) => o.set(k, (o.get(k) || 0) + n); for (const d of [7, 30, 90]) rentang[d] = { hours: Array(24).fill(0), countries: new Map(), devices: new Map(), languages: new Map(), bikes: new Map(), areas: new Map() };
    const q = this.sql.exec('SELECT * FROM kunjung'), urut = () => { last.sort((x, y) => y.t1 - x.t1); last.length = Math.min(LIST, last.length); };
    for (const r of q) {
      const lalu = Math.max(0, h0 - r.hari); if (lalu >= KEEP) continue; const wil = Object.entries(isi(r.wil)), mot = Object.entries(isi(r.mot)); days[lalu][0]++; days[lalu][1].add(r.vid); last.push(r); if (last.length >= 2 * LIST) urut();
      for (const d of [1, 7, 30, 90]) {
        if (lalu >= d) continue; const T = total[d]; T.visits++; T.players.add(r.vid); T.seconds += r.s; T.metres += r.m; T.online += r.o; const R = rentang[d]; if (!R) continue;
        for (let i = 0; i < 24; i++) if (r.jam >> i & 1) R.hours[i]++; put(R.countries, r.c, 1); put(R.devices, r.d, 1); put(R.languages, r.l, 1); for (const [k, n] of wil) put(R.areas, k, n); for (const [k, n] of mot) put(R.bikes, k, n);
      }
    }
    urut(); const lama = this.sql.exec('SELECT COUNT(*) d, SUM(v) v, SUM(s) s, SUM(m) m FROM ringkas'), L = lama.toArray()[0]; j.baca += q.rowsRead + lama.rowsRead; this.simpan();
    for (const T of Object.values(total)) T.players = T.players.size; for (const R of Object.values(rentang)) for (const k in R) if (R[k] instanceof Map) R[k] = [...R[k]].sort((x, y) => y[1] - x[1]).slice(0, 40);
    return this.cek = { t: now, totals: { today: total[1], d7: total[7], d30: total[30], d90: total[90], all: { visits: total[90].visits + (L.v || 0), seconds: total[90].seconds + (L.s || 0), metres: total[90].metres + (L.m || 0) } },
      days: days.map((x, i) => [tgl(h0 - i), x[0], x[1].size]).reverse(), ranges: rentang, top: this.papan().top,
      last: last.map((r) => [r.t0, r.t1, r.n, r.c, r.k, r.d, r.w, r.l, r.b, r.a, r.s, r.m, r.f, r.o ? 1 : 0]) }; // the newest LIST visits, for the table that the page sorts and filters itself. One list per visit keeps the answer small: first, last, name, country, city, device, browser, language, bike, area, seconds, metres, places, online
  }

  jatah() { const j = this.pakai(); return { writes: [j.tulis, this.cap.tulis], visits: [j.baru, this.cap.baru], reads: [j.baca, this.cap.baca] }; }
}

// ---------- in the Worker: the owner's page ----------
export const STATS = '/touring-fun/stats';
const te = new TextEncoder(), COOKIE = 'tf_stats', AGE = 30 * 86400, hex = (b) => [...new Uint8Array(b)].map((x) => x.toString(16).padStart(2, '0')).join('');
const kunci = (env) => crypto.subtle.importKey('raw', te.encode(env.STATS_KEY), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']), tanda = async (env, s) => crypto.subtle.sign('HMAC', await kunci(env), te.encode(s));
const sama = async (env, x, y) => crypto.subtle.timingSafeEqual(await tanda(env, 'banding:' + x), await tanda(env, 'banding:' + y)); // equal lengths and constant time whatever comes in
const HEAD = { 'Cache-Control': 'no-store', 'X-Robots-Tag': 'noindex, nofollow', 'X-Frame-Options': 'DENY', 'X-Content-Type-Options': 'nosniff', 'Referrer-Policy': 'no-referrer', 'Content-Security-Policy': "default-src 'none'; frame-ancestors 'none'" };
const jawab = (body, status = 200, more = {}) => new Response(body, { status, headers: { ...HEAD, 'Content-Type': 'text/plain; charset=utf-8', ...more } }), json = (o, status = 200, more) => jawab(JSON.stringify(o), status, { 'Content-Type': 'application/json; charset=utf-8', ...more });
function html(page, status = 200, more = {}) {
  const nonce = hex(crypto.getRandomValues(new Uint8Array(16)));
  return jawab(page(nonce), status, { 'Content-Type': 'text/html; charset=utf-8', 'Content-Security-Policy': `default-src 'none'; script-src 'nonce-${nonce}'; style-src 'nonce-${nonce}'; connect-src 'self'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'`, ...more });
}

// Fixed windows, counted in this isolate's memory (exact) and in the Cache API (shared inside one Cloudflare data centre). The key is an HMAC of the address, so the address itself is written nowhere. Returns 0, or the seconds to wait
const hitung = new Map();
async function batas(request, env, jenis, max, detik) {
  let ip = request.headers.get('CF-Connecting-IP') || 'lokal'; if (ip.includes(':')) { const [x, y] = ip.toLowerCase().split('::'), kiri = x.split(':').filter(Boolean), kanan = (y || '').split(':').filter(Boolean); ip = [...kiri, ...(y === undefined ? [] : Array(Math.max(0, 8 - kiri.length - kanan.length)).fill('0')), ...kanan].slice(0, 4).map((s) => s.replace(/^0+(?=.)/, '')).join(':'); } // one household has a whole /64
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
  try { return json(await env.DUNIA.getByName('dunia').stats()); } catch { return json({ error: 'server' }, 503, { 'Retry-After': '60' }); }
}
