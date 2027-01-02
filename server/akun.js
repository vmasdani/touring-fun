// Player accounts and the cloud save, in the D1 database DB. Runs in the Worker and does not wake the Durable Object, except once for a sign-up (namaOrang: did somebody else ride under this name?).
// The game works without all of this: its local storage is the truth and the save here is a copy. Money is single-player, so nothing is checked but a quiet flag.
// No email address, no client address and no cookie: the session token travels in the Authorization header. Passwords, tokens, recovery codes and their hashes are never logged or sent back.
// README.md in this folder has the routes, the error codes, the limits and the cost.
import { NAMA, batas, hex, lipatNama } from './stats.js';

export const AKUN = '/touring-fun-mp/akun/';
const HARI = 86400000, UMUR = 180 * HARI, PUTARAN = 100000, MAKS = 32768, SESI = 20, ALAT = 20; // UMUR: a session ends this long after its last use; PUTARAN: PBKDF2 iterations, the most that the Workers runtime accepts; MAKS: bytes of a save; SESI, ALAT: sessions and devices kept per account
const AJAK = { bonus: 1e5, hadiah: 2.5e5, sehari: 3, kirim: 12 }; // inviting a friend: rupiah for the newcomer, rupiah for the inviter, rewards a day (WIB) for one inviter (more wait for the next days), rewards told to the game at once. The game books the money and has the two amounts too (AJAK in simpanan.js); here they only keep the quiet flag quiet
const HARTA = 1e11; // rupiah: the largest net worth kept with a save, either way
const ABJAD = '23456789ABCDEFGHJKLMNPQRSTUVWXYZ', ID = /^[a-z0-9]{12,40}$/, TOKEN = /^Bearer ([\w-]{43})$/, te = new TextEncoder(); // ABJAD: 32 characters without 0, O, 1 and I
const num = (v, d) => (Number.isFinite(+v) && +v > 0 ? +v : d), acak = (n) => crypto.getRandomValues(new Uint8Array(n)), panjang = (s) => [...s].length, tglUtc = (t) => new Date(t).toISOString().slice(0, 10), hariWib = (t) => Math.floor((t + 7 * 3600000) / HARI);
class Galat extends Error { constructor(e, status, more = {}) { super(e); Object.assign(this, { e, status, more }); } } // ends a request with an error code; more: other values of the answer

// ---------- passwords, recovery codes, tokens ----------
const turun = async (s, garam, n) => new Uint8Array(await crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: garam, iterations: n }, await crypto.subtle.importKey('raw', te.encode(s), 'PBKDF2', false, ['deriveBits']), 256)), bita = (h) => Uint8Array.from(h.match(/../g), (x) => parseInt(x, 16));
const KOSONG = `${PUTARAN}$${'0'.repeat(32)}$${'0'.repeat(64)}`; // stands in for the hash of a name that does not exist, so that the answer takes as long
async function acakan(s) { const g = acak(16); return `${PUTARAN}$${hex(g)}$${hex(await turun(s, g, PUTARAN))}`; } // what is stored: iterations$salt$hash
async function cocok(s, simpanan) { const [n, g, h] = (simpanan || KOSONG).split('$'); return crypto.subtle.timingSafeEqual(await turun(s, bita(g), +n), bita(h)) && !!simpanan; }
const rapiSandi = (s) => (typeof s === 'string' ? s.normalize('NFC') : ''), rapiKode = (s) => (typeof s === 'string' ? s.toUpperCase().replace(/[^0-9A-Z]/g, '') : '');
const sandiBaru = (s) => { s = rapiSandi(s); const n = panjang(s); if (n < 8 || n > 72) throw new Galat('sandi', 400); return s; };
const kodeBaru = () => [...acak(16)].map((b) => ABJAD[b & 31]).join(''), tampil = (k) => k.match(/.{4}/g).join('-');
const tokenBaru = () => btoa(String.fromCharCode(...acak(32))).replace(/\+/g, '-').replace(/\//g, '_').replace(/=/g, ''), sidik = async (t) => hex(await crypto.subtle.digest('SHA-256', te.encode(t)));

// a name for an account: the characters of the online names, 3 to 16 of them, also 3 when folded. Returns [name as shown, folded]
function namaBaik(s) { const n = typeof s === 'string' ? s.normalize('NFC').trim() : '', k = lipatNama(n); if (!NAMA.test(n) || panjang(n) < 3 || panjang(k) < 3 || !/[\p{L}\p{N}]/u.test(k)) throw new Galat('nama', 400); return [n, k]; }

// ---------- requests ----------
// The JSON of a body of at most max bytes; a larger one is refused before it is parsed, whatever its Content-Length says
async function isi(request, max) {
  if (+request.headers.get('Content-Length') > max) throw new Galat('besar', 413); const L = []; let n = 0;
  if (request.body) for await (const b of request.body) { n += b.byteLength; if (n > max) throw new Galat('besar', 413); L.push(b); }
  const B = new Uint8Array(n); let i = 0; for (const b of L) { B.set(b, i); i += b.byteLength; }
  let o = null; try { o = JSON.parse(new TextDecoder().decode(B)); } catch { /* not JSON */ } if (!o || typeof o !== 'object' || Array.isArray(o)) throw new Galat('isi', 400); return o;
}

async function jaga(request, env, jenis, max, detik, siapa) { const t = await batas(request, env, jenis, max, detik, siapa); if (t) throw new Galat('tunggu', 429, { detik: t }); }
const jagaMasuk = (request, env) => jaga(request, env, 'akun-masuk', num(env.AKUN_MASUK, 40), 600); // every route that checks a password or a code counts here

// the session of the request with its account, or an error. Its last use is written at most once a day
async function sesi(request, env) {
  const m = TOKEN.exec(request.headers.get('Authorization') || ''), now = Date.now(); if (!m) throw new Galat('sesi', 401); const token = await sidik(m[1]);
  const s = await env.DB.prepare('SELECT s.akun, s.dipakai, a.nama, a.sandi, a.dibuat FROM sesi s JOIN akun a ON a.id = s.akun WHERE s.token = ? AND s.habis > ?').bind(token, now).first(); if (!s) throw new Galat('sesi', 401);
  if (now - s.dipakai > HARI) await env.DB.batch([env.DB.prepare('UPDATE sesi SET dipakai = ?, habis = ? WHERE token = ?').bind(now, now + UMUR, token), env.DB.prepare('UPDATE akun SET dilihat = ? WHERE id = ?').bind(now, s.akun)]);
  return { ...s, token };
}

const sesiBaru = (env, lipat, token, now) => env.DB.prepare('INSERT INTO sesi (token, akun, dibuat, dipakai, habis) SELECT ?, id, ?, ?, ? FROM akun WHERE lipat = ?').bind(token, now, now, now + UMUR, lipat);
const alat = (env, lipat, vid) => (typeof vid === 'string' && ID.test(vid) ? [env.DB.prepare('INSERT OR IGNORE INTO perangkat (akun, vid) SELECT id, ? FROM akun WHERE lipat = ? AND (SELECT COUNT(*) FROM perangkat p WHERE p.akun = akun.id) < ?').bind(vid, lipat, ALAT)] : []);

// ---------- inviting friends ---------- (README.md, "Inviting friends")
// The rewards an account may book now: ids, the oldest first. They stay in this list until a save that holds them is stored (PUT simpan), so a crash in between neither loses nor doubles one
const hadiahQ = (env, akun) => env.DB.prepare('SELECT id FROM ajakan WHERE pengajak = ? AND hari <= ? AND diambil = 0 ORDER BY hari, id LIMIT ?').bind(akun, hariWib(Date.now()), AJAK.kirim);
// Is this device no newcomer, because it belongs to an account older than the moment ?2? That also covers every device of the inviter
const LAMA = 'EXISTS (SELECT 1 FROM perangkat p JOIN akun a ON a.id = p.akun WHERE p.vid = ?1 AND a.dibuat < ';

// ---------- routes: each returns the answer, or throws a Galat ----------
const RUTE = {
  async 'POST daftar'(request, env) {
    const b = await isi(request, 2000), [nama, lipat] = namaBaik(b.nama), sandi = sandiBaru(b.sandi), vid = typeof b.vid === 'string' && ID.test(b.vid) ? b.vid : '', now = Date.now(), hari = tglUtc(now);
    await jaga(request, env, 'akun-daftar', num(env.AKUN_DAFTAR, 20), 3600);
    const [ada, j] = await env.DB.batch([env.DB.prepare('SELECT 1 FROM akun WHERE lipat = ?').bind(lipat), env.DB.prepare('SELECT baru FROM jatah WHERE hari = ?').bind(hari)]);
    if (ada.results.length) throw new Galat('dipakai', 409); if ((j.results[0]?.baru || 0) >= num(env.AKUN_BARU, 2000)) throw new Galat('penuh', 503);
    let lain = false; try { lain = await env.DUNIA.getByName('dunia').namaOrang(nama, vid); } catch { /* the object cannot be asked: nobody is kept from signing up */ } if (lain) throw new Galat('dipakai', 409);
    const token = tokenBaru(), kode = kodeBaru(), P = env.DB;
    try {
      await P.batch([P.prepare('INSERT INTO akun (nama, lipat, sandi, kode, dibuat, dilihat) VALUES (?, ?, ?, ?, ?, ?)').bind(nama, lipat, await acakan(sandi), await acakan(kode), now, now), sesiBaru(env, lipat, await sidik(token), now), ...alat(env, lipat, vid),
        P.prepare('INSERT INTO jatah (hari, baru) VALUES (?, 1) ON CONFLICT (hari) DO UPDATE SET baru = baru + 1').bind(hari)]);
    } catch (e) { if (/UNIQUE constraint failed: akun\.lipat/.test(e?.message)) throw new Galat('dipakai', 409); throw e; } // two sign-ups at the same moment
    return { token, nama, kode: tampil(kode) };
  },

  async 'POST masuk'(request, env) {
    const b = await isi(request, 2000); await jagaMasuk(request, env); const lipat = lipatNama(typeof b.nama === 'string' ? b.nama : ''), now = Date.now();
    const a = await env.DB.prepare('SELECT id, nama, sandi FROM akun WHERE lipat = ?').bind(lipat).first(); if (!await cocok(rapiSandi(b.sandi), a?.sandi)) throw new Galat('salah', 401);
    const token = tokenBaru(); await env.DB.batch([sesiBaru(env, lipat, await sidik(token), now), ...alat(env, lipat, b.vid), env.DB.prepare('UPDATE akun SET dilihat = ? WHERE id = ? AND dilihat < ?').bind(now, a.id, now - HARI),
      env.DB.prepare('DELETE FROM sesi WHERE akun = ?1 AND (habis < ?2 OR token NOT IN (SELECT token FROM sesi WHERE akun = ?1 ORDER BY dibuat DESC LIMIT ?3))').bind(a.id, now, SESI)]); // ended sessions, and all but the newest ones
    return { token, nama: a.nama };
  },

  async 'POST keluar'(request, env) { const s = await sesi(request, env); await env.DB.prepare('DELETE FROM sesi WHERE token = ?').bind(s.token).run(); return {}; },

  async 'GET saya'(request, env) { const s = await sesi(request, env); return { nama: s.nama, dibuat: tglUtc(s.dibuat) }; },

  async 'GET nama'(request, env) {
    const [, lipat] = namaBaik(new URL(request.url).searchParams.get('n')); await jaga(request, env, 'akun-nama', num(env.AKUN_NAMA, 30), 60);
    return { bebas: !await env.DB.prepare('SELECT 1 FROM akun WHERE lipat = ?').bind(lipat).first() };
  },

  async 'GET simpan'(request, env) { const s = await sesi(request, env); const [a, h, n] = await env.DB.batch([env.DB.prepare('SELECT rev, data, t FROM simpan WHERE akun = ?').bind(s.akun), hadiahQ(env, s.akun), env.DB.prepare('SELECT COUNT(hari) jadi, COUNT(*) semua FROM ajakan WHERE pengajak = ?').bind(s.akun)]), q = n.results[0]; return { ...(a.results[0] || { rev: 0, data: null, t: 0 }), ajak: { h: h.results.map((x) => x.id), jadi: q.jadi, tunggu: q.semua - q.jadi } }; },

  async 'PUT simpan'(request, env) {
    const s = await sesi(request, env); await jaga(request, env, 'akun-simpan', num(env.AKUN_SIMPAN, 20), 60, 'akun ' + s.akun); const b = await isi(request, 3 * MAKS), now = Date.now(); // 3: quotes and line ends grow when text is put into JSON
    if (!Number.isSafeInteger(b.rev) || b.rev < 0 || typeof b.data !== 'string' || !Number.isFinite(b.harta) || !Number.isFinite(b.km) || b.km < 0 || b.km > 1e9 || (b.ajak !== undefined && !(Array.isArray(b.ajak) && b.ajak.length <= 50 && b.ajak.every(Number.isSafeInteger)))) throw new Galat('isi', 400); if (te.encode(b.data).length > MAKS) throw new Galat('besar', 413);
    const D = env.DB, lama = await D.prepare('SELECT rev, t, harta FROM simpan WHERE akun = ?').bind(s.akun).first(), harta = Math.max(-HARTA, Math.min(HARTA, Math.round(b.harta))); // an edited save is stored like any other, its worth only up to HARTA
    const r = b.rev === (lama?.rev || 0) ? await (lama ? D.prepare('UPDATE simpan SET rev = rev + 1, data = ?, t = ?, harta = ?, km = ? WHERE akun = ? AND rev = ?').bind(b.data, now, harta, b.km, s.akun, b.rev) : D.prepare('INSERT INTO simpan (akun, rev, data, t, harta, km) VALUES (?, 1, ?, ?, ?, ?) ON CONFLICT (akun) DO NOTHING').bind(s.akun, b.data, now, harta, b.km)).run() : null;
    if (!r?.meta.changes) throw new Galat('konflik', 409, await D.prepare('SELECT rev, data, t FROM simpan WHERE akun = ?').bind(s.akun).first() || { rev: 0, data: null, t: 0 }); // also when another device was faster between the two statements
    // the rewards this save holds are collected, but only if it is this very save that stands there now: another device may have been faster
    const [amb, h] = await D.batch([...(b.ajak?.length ? [D.prepare(`UPDATE ajakan SET diambil = ? WHERE pengajak = ? AND diambil = 0 AND hari <= ? AND id IN (${b.ajak.map(() => '?').join()}) AND EXISTS (SELECT 1 FROM simpan WHERE akun = ? AND rev = ? AND data = ?)`).bind(now, s.akun, hariWib(now), ...b.ajak, s.akun, b.rev + 1, b.data)] : [D.prepare('SELECT 1 WHERE 0')]), hadiahQ(env, s.akun)]), bonus = AJAK.bonus + (b.ajak?.length ? amb.meta.changes : 0) * AJAK.hadiah;
    if (lama && harta - lama.harta > 5e6 + bonus + num(env.HARTA_JAM, 4e7) * Math.max(0, now - lama.t) / 3600000) await D.prepare('UPDATE akun SET tanda = 1, tandaN = tandaN + 1 WHERE id = ?').bind(s.akun).run(); // richer than riding makes: a quiet flag, the save stands
    return { rev: b.rev + 1, ajak: { h: h.results.map((x) => x.id) } };
  },

  // A newcomer opened the link of an account: written down once per visitor id, and the first inviter stays. { baru: false }: no such account, or no newcomer. Asked again (a lost answer) it says the same
  async 'POST ajak'(request, env) {
    const b = await isi(request, 2000), vid = typeof b.vid === 'string' && ID.test(b.vid) ? b.vid : '', now = Date.now(), hari = tglUtc(now), D = env.DB; if (!vid) throw new Galat('isi', 400); await jaga(request, env, 'akun-ajak', num(env.AKUN_AJAK, 30), 600);
    const [a, l, k, j] = await D.batch([D.prepare('SELECT id, nama FROM akun WHERE lipat = ?').bind(lipatNama(typeof b.nama === 'string' ? b.nama.slice(0, 40) : '')), D.prepare('SELECT a.nama FROM ajakan j LEFT JOIN akun a ON a.id = j.pengajak WHERE j.vid = ?').bind(vid), D.prepare(`SELECT ${LAMA}?2) ya`).bind(vid, now), D.prepare('SELECT ajak FROM jatah WHERE hari = ?').bind(hari)]).then((R) => R.map((r) => r.results[0]));
    if (l) return l.nama ? { baru: true, nama: l.nama } : { baru: false }; if (!a || k.ya) return { baru: false }; if ((j?.ajak || 0) >= num(env.AJAK_BARU, 5000)) throw new Galat('penuh', 503);
    await D.batch([D.prepare('INSERT OR IGNORE INTO ajakan (vid, pengajak, t) VALUES (?, ?, ?)').bind(vid, a.id, now), D.prepare('INSERT INTO jatah (hari, baru, ajak) VALUES (?, 0, 1) ON CONFLICT (hari) DO UPDATE SET ajak = ajak + 1').bind(hari)]); return { baru: true, nama: a.nama };
  },

  // The newcomer has finished a first job: the inviter's reward gets its day, today or the first day with room. The days from today on are always filled without a gap, so the number of rewards in them tells the day; one statement, so two at the same moment cannot take one place
  async 'POST ajakjadi'(request, env) {
    const b = await isi(request, 2000), now = Date.now(); if (typeof b.vid !== 'string' || !ID.test(b.vid)) throw new Galat('isi', 400); await jaga(request, env, 'akun-ajak', num(env.AKUN_AJAK, 30), 600);
    await env.DB.prepare(`UPDATE ajakan SET hari = ?2 + (SELECT COUNT(*) FROM ajakan q WHERE q.pengajak = ajakan.pengajak AND q.hari >= ?2) / CAST(?3 AS INTEGER) /* D1 binds every number as a REAL */ WHERE vid = ?1 AND hari IS NULL AND pengajak IS NOT NULL AND NOT ${LAMA}ajakan.t)`).bind(b.vid, hariWib(now), AJAK.sehari).run(); return {};
  },

  async 'POST sandi'(request, env) {
    const s = await sesi(request, env), b = await isi(request, 2000), baru = sandiBaru(b.baru); await jagaMasuk(request, env); if (!await cocok(rapiSandi(b.lama), s.sandi)) throw new Galat('salah', 401);
    await env.DB.batch([env.DB.prepare('UPDATE akun SET sandi = ? WHERE id = ?').bind(await acakan(baru), s.akun), env.DB.prepare('DELETE FROM sesi WHERE akun = ? AND token <> ?').bind(s.akun, s.token)]); return {};
  },

  async 'POST pulih'(request, env) {
    const b = await isi(request, 2000), baru = sandiBaru(b.baru); await jagaMasuk(request, env);
    const a = await env.DB.prepare('SELECT id, kode FROM akun WHERE lipat = ?').bind(lipatNama(typeof b.nama === 'string' ? b.nama : '')).first(); if (!await cocok(rapiKode(b.kode), a?.kode)) throw new Galat('salah', 401);
    const kode = kodeBaru(), r = await env.DB.batch([env.DB.prepare('UPDATE akun SET sandi = ?, kode = ? WHERE id = ? AND kode = ?').bind(await acakan(baru), await acakan(kode), a.id, a.kode), env.DB.prepare('DELETE FROM sesi WHERE akun = ?').bind(a.id)]);
    if (!r[0].meta.changes) throw new Galat('salah', 401); return { kode: tampil(kode) }; // a code works once, also for two requests at the same moment
  },

  async 'POST hapus'(request, env) {
    const s = await sesi(request, env), b = await isi(request, 2000); await jagaMasuk(request, env); if (!await cocok(rapiSandi(b.sandi), s.sandi)) throw new Galat('salah', 401);
    await env.DB.prepare('DELETE FROM akun WHERE id = ?').bind(s.akun).run(); return {}; // saves, sessions and devices go with it (ON DELETE CASCADE)
  },
};

// A browser sends no Origin with a GET to the page's own host; then Sec-Fetch-Site tells where it comes from. Everything else must name a page of ORIGINS
const asalBaik = (request, env, asal, originOk) => originOk(asal, env) || (!asal && request.method === 'GET' && ['same-origin', null].includes(request.headers.get('Sec-Fetch-Site')));

export async function akunRoute(request, env, sub, originOk) {
  const asal = request.headers.get('Origin'), baik = asalBaik(request, env, asal, originOk), H = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff', Vary: 'Origin', ...(baik && asal ? { 'Access-Control-Allow-Origin': asal, 'Access-Control-Expose-Headers': 'Retry-After' } : {}) };
  const jawab = (o, status = 200) => new Response(JSON.stringify(o), { status, headers: { ...H, 'Content-Type': 'application/json; charset=utf-8', ...(status === 429 ? { 'Retry-After': String(o.detik) } : {}) } });
  if (!env.DB) return jawab({ e: 'tiada' }, 404); if (!baik) return jawab({ e: 'asal' }, 403);
  const cara = ['GET', 'POST', 'PUT'].filter((c) => Object.hasOwn(RUTE, `${c} ${sub}`)); if (!cara.length) return jawab({ e: 'rute' }, 404);
  if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: { ...H, 'Access-Control-Allow-Methods': cara.join(', '), 'Access-Control-Allow-Headers': 'Authorization, Content-Type', 'Access-Control-Max-Age': '86400' } });
  if (!cara.includes(request.method)) { H.Allow = cara.join(', '); return jawab({ e: 'cara' }, 405); }
  try { return jawab(await RUTE[`${request.method} ${sub}`](request, env)); } catch (e) {
    if (e instanceof Galat) return jawab({ e: e.e, ...e.more }, e.status); if (/no such table/.test(e?.message)) return jawab({ e: 'tiada' }, 404); // the database is there, its tables are not yet
    console.error('akun', request.method, sub, e?.message); return jawab({ e: 'server' }, 503);
  }
}
