// The player's account and the cloud save, the network side: the calls to the server's account routes (server/README.md, "Accounts and saves"). Draws nothing and knows nothing about what is in a save.
// The game never needs it: local storage is the truth and the server keeps a copy. Every call returns a promise of { ok: true, ...answer } or { ok: false, e, ... } and never throws; e is the server's error code, or 'luring' when there is no server, no network or no answer.
// Kept in the same local storage as the options, under the key akun: { token, nama }. Without a token nobody is logged in; the name stays there after the session has ended, for the log-in screen. The visitor id vid is the one of net.js.
const LOCAL = /^(localhost|.*\.localhost|.*\.local|127\..*|10\..*|192\.168\..*|169\.254\..*|172\.(1[6-9]|2\d|3[01])\..*|0\.0\.0\.0|\[.*\]|)$/; // as in net.js
const SABAR = 12000, JEDA = 60000, LAMA = 600000; // ms: the longest wait for an answer; no new attempt for JEDA after the network failed, for LAMA where there is no such server
// the same server as the online mode: ?mp=<ws url> wins, a local copy of the game has none, otherwise it is on the host of the page
function alamat() {
  const own = new URLSearchParams(location.search).get('mp'); if (!own && (location.protocol === 'file:' || LOCAL.test(location.hostname))) return null;
  try { const u = new URL(own || `https://${location.host}/touring-fun-mp/ws`); return `${u.protocol.replace('ws', 'http')}//${u.host}${u.pathname.replace(/[^/]*$/, '')}akun/`; } catch { return null; }
}
const acak = () => [...crypto.getRandomValues(new Uint8Array(10))].map((b) => b.toString(16).padStart(2, '0')).join('');

export class Akun {
  constructor({ store }) { this.store = store; this.url = alamat(); this.sampai = 0; const a = store.get('akun', null); this.a = a && typeof a === 'object' ? a : {}; } // sampai: no attempt before this time
  get ada() { return !!this.url; } // can there be a server at all?
  get nama() { return typeof this.a.nama === 'string' ? this.a.nama : ''; }
  get masukkah() { return !!this.a.token; } // logged in, as far as this device knows
  simpan(a) { this.a = a; this.store.set('akun', a); }
  lupa() { this.simpan(this.nama ? { nama: this.nama } : {}); }
  lagi() { this.sampai = 0; } // the player asks for another try now
  vid() { let v = this.store.get('vid', null); if (!/^[a-z0-9]{12,40}$/.test(v)) this.store.set('vid', v = acak()); return v; }

  // one request. perlu: it needs a session; tahan: it goes on when the page is closed meanwhile (browsers allow that up to 64 kB)
  async minta(cara, rute, isi, perlu, tahan) {
    const token = this.a.token; if (perlu && !token) return { ok: false, e: 'sesi' }; if (!this.url || Date.now() < this.sampai || globalThis.navigator?.onLine === false) return { ok: false, e: 'luring' };
    const c = new AbortController(), jam = setTimeout(() => c.abort(), SABAR), mati = (ms) => { this.sampai = Date.now() + ms; return { ok: false, e: 'luring' }; };
    try {
      const body = isi ? JSON.stringify(isi) : ''; const r = await fetch(this.url + rute, { method: cara, signal: c.signal, credentials: 'omit', cache: 'no-store', headers: { ...(perlu ? { Authorization: 'Bearer ' + token } : {}), ...(isi ? { 'Content-Type': 'application/json' } : {}) }, ...(isi ? { body } : {}), ...(tahan && body.length < 50000 ? { keepalive: true } : {}) });
      let o = null; try { o = await r.json(); } catch { if (c.signal.aborted) return mati(JEDA); } if (!o || typeof o !== 'object' || (!r.ok && typeof o.e !== 'string') || o.e === 'tiada') return mati(r.status >= 500 ? JEDA : LAMA); // the page of a site without this server, or a server without the database
      if (r.ok) return { ...o, ok: true }; if (o.e === 'sesi' && this.a.token === token) this.lupa(); return { ...o, ok: false };
    } catch { return mati(JEDA); } finally { clearTimeout(jam); }
  }

  async daftar(nama, sandi) { const r = await this.minta('POST', 'daftar', { nama, sandi, vid: this.vid() }); if (r.ok) this.simpan({ token: r.token, nama: r.nama }); return r; } // r.kode: the recovery code, shown once
  async masuk(nama, sandi) { const r = await this.minta('POST', 'masuk', { nama, sandi, vid: this.vid() }); if (r.ok) this.simpan({ token: r.token, nama: r.nama }); return r; }
  async keluar() { const r = await this.minta('POST', 'keluar', null, true); this.lupa(); return r; } // this device forgets the session also when the server cannot be told; it then ends by itself
  saya() { return this.minta('GET', 'saya', null, true); } // { nama, dibuat }
  namaBebas(nama) { return this.minta('GET', 'nama?n=' + encodeURIComponent(nama)); } // { bebas }
  ambil() { return this.minta('GET', 'simpan', null, true); } // { rev, data, t }; rev 0 and data null: there is no save yet
  // rev: the revision this save was made from (0 for the first). { rev } is the new one; e 'konflik' comes with the { rev, data, t } of the server. A save whose answer got lost is met again as that conflict: the same text is no conflict
  // ajak: ids of the invitation rewards that are in this save
  async kirim({ rev, data, harta, km, ajak }) { const r = await this.minta('PUT', 'simpan', { rev, data, harta, km, ajak }, true, true); return r.e === 'konflik' && r.data === data ? { ok: true, rev: r.rev } : r; }
  diajak(nama) { return this.minta('POST', 'ajak', { nama, vid: this.vid() }); } // this device opened the link of an account: { baru, nama }
  ajakJadi() { return this.minta('POST', 'ajakjadi', { vid: this.vid() }); } // and has finished its first job
  gantiSandi(lama, baru) { return this.minta('POST', 'sandi', { lama, baru }, true); }
  async pulih(nama, kode, baru) { const r = await this.minta('POST', 'pulih', { nama, kode, baru }); if (r.ok) this.lupa(); return r; } // r.kode: the new recovery code; then log in with the new password
  async hapus(sandi) { const r = await this.minta('POST', 'hapus', { sandi }, true); if (r.ok) this.simpan({}); return r; }
}
