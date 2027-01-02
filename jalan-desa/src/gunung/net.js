// Online mode, the network side: one WebSocket to the server in server/ (its README has the message format), the rules of online mode and the other riders' positions.
// The socket is there for every player, also offline, for the player count; it then sends nothing but a ping every 100 s and a few numbers for the visit statistics (see kabari). Without a server the game simply stays offline.
// The time that the server sends with its answer to "on" sets the shared clock (serempak.js).
// Knows nothing about drawing: main.js calls ride() while riding and rest() otherwise, reads why(), count() and riders, and gets change() and end(reason) back.
import { setel } from './serempak.js';
const VERSION = '1', SEND = 195, STILL = 2000, AWAY = 60000, PING = 100000, WAITS = [5000, 20000, 60000, 300000], GIVEUP = 4, TICK = 8, STAT = 180000, STAT_MIN = 21000; // ms; STAT: between two statistics messages, STAT_MIN: the server drops them when they come faster; GIVEUP: attempts of a page that never reached a server (there may be none on this site)
const LOCAL = /^(localhost|.*\.localhost|.*\.local|127\..*|10\..*|192\.168\..*|169\.254\..*|172\.(1[6-9]|2\d|3[01])\..*|0\.0\.0\.0|\[.*\]|)$/, today = () => new Date().toISOString().slice(0, 10), wrapPi = (a) => Math.atan2(Math.sin(a), Math.cos(a));
// (texts with values are lists for t() in bahasa.js) why online mode cannot be chosen, and why it ended
const WHY = { lokal: 'Online tidak tersedia di versi lokal', tunggu: 'Menghubungkan…', putus: 'Server online tidak terjangkau', kuota: 'Kuota server hari ini habis', ver: 'Muat ulang halaman untuk versi terbaru' };
const END = { quota: WHY.kuota, idle: 'Terlalu lama tidak bergerak', rate: 'Server mengakhiri sesi online', lost: 'Koneksi ke server terputus', away: 'Lebih dari 1 menit tidak berkendara' };
// ?mp=<ws url> wins; a local copy of the game has no server; otherwise the server is on the host of the page
function address() {
  const own = new URLSearchParams(location.search).get('mp'); if (!own && (location.protocol === 'file:' || LOCAL.test(location.hostname))) return null;
  try { const u = new URL(own || `wss://${location.host}/touring-fun-mp/ws`); u.searchParams.set('v', VERSION); return u.href; } catch { return 'invalid:'; }
}

// the time of the picture being drawn: steadier than the time at which the code runs
export const frameTime = () => document.timeline?.currentTime ?? performance.now();

const acak = () => [...crypto.getRandomValues(new Uint8Array(10))].map((b) => b.toString(16).padStart(2, '0')).join(''); // a random id

// the message st as text. A server from before the career's numbers drops a text of more than 600 characters whole, so the smallest sums by reason (kb) go first
const suratSt = (o) => { let m = JSON.stringify(o); if (m.length > 600 && o.kb) { const L = Object.entries(o.kb).sort((a, b) => Math.abs(b[1][1]) - Math.abs(a[1][1])); while (m.length > 600 && L.length) { L.pop(); m = JSON.stringify({ ...o, kb: Object.fromEntries(L) }); } } return m; };

export class Net {
  // on: { change() when anything shown to the player may have changed, end(text) when online mode stopped by itself or could not start, stat() (optional) the numbers for kabari(), top() (optional) when board has a new leaderboard }
  constructor(store, on) {
    this.store = store; this.on = on; this.url = address(); this.ws = null; this.link = this.url ? 'tunggu' : 'lokal'; // lokal, tunggu (first attempt), buka, putus
    this.n = null; // last count from the server
    this.board = null; this.topAt = 0; // today's leaderboard as the server sent it last: { top: [[name, metres]...], n: players on it, me: [place, metres] or null, w: the same three for the week from Monday, or null }
    this.want = false; // the player chose online; the session itself starts with the next ride() and ends the wish again
    this.mode = 'off'; // off, ask (waiting for the server), on
    this.riders = new Map(); // id -> { id, look, S: snapshots, ... }, see frame(); teman.js keeps its own values here too
    this.old = false; this.shut = ''; this.tries = 0; this.due = 0; this.sent = 0; this.resting = this.still = true;
    this.buf = new DataView(new ArrayBuffer(20)); this.log = { frames: 0, opens: [] }; // log: for tests
    this.sid = acak(); this.statAt = 0; this.statQ = ''; // this visit: the same after a reconnect
    addEventListener('visibilitychange', () => { if (document.hidden) { this.rest(); this.kabari(true); } else this.bangun(); }); addEventListener('pagehide', () => this.kabari(true));
    addEventListener('pageshow', (e) => { if (e.persisted) this.bangun(); }); addEventListener('online', () => this.bangun()); this.seen = 0; // seen: counts the messages of the server
  }

  // ---------- connection ----------
  connect() {
    clearTimeout(this.timer); if (!this.url || this.ws || document.hidden || (!this.ever && this.tries >= GIVEUP)) return; // a hidden page connects when it is shown again
    const rest = this.due - Date.now(); if (rest > 0) { this.timer = setTimeout(() => this.connect(), rest); return; }
    let ws; this.log.opens.push(Date.now()); try { ws = this.ws = new WebSocket(this.url); } catch { return this.lost(null); } ws.binaryType = 'arraybuffer'; if (this.link === 'putus') { this.link = 'tunggu'; this.on.change(); } // a new attempt reads "Menghubungkan…" again
    this.slow = setTimeout(() => this.lost(ws), 15000);
    ws.onopen = () => { clearTimeout(this.slow); this.link = 'buka'; this.ever = true; this.since = Date.now(); this.alive = true; this.pinger = setInterval(() => { if (!this.alive) return this.lost(ws); this.alive = false; this.ping(); this.on.change(); }, PING); this.halo(); this.on.change(); };
    ws.onmessage = (e) => { if (ws !== this.ws) return; this.alive = true; this.seen++; if (typeof e.data !== 'string') return this.frame(new DataView(e.data)); if (e.data === 'pong') { if (this.pingAt) this.rtt = performance.now() - this.pingAt; this.pingAt = 0; return; } let m; try { m = JSON.parse(e.data); } catch { return; } if (m && typeof m === 'object') this.message(m); };
    ws.onclose = () => this.lost(ws);
  }

  // the connection is gone, or was never made: offline, and another try later. segera: at once and without counting it as a failed attempt; so it is for a socket that died while the page was hidden,
  // which says nothing about the server (a phone closes them, and every return to the page used to lengthen the wait, up to five minutes)
  lost(ws, segera = document.hidden) {
    if (ws !== this.ws && ws) return; this.ws = null; clearTimeout(this.slow); clearTimeout(this.cek); clearInterval(this.pinger); clearInterval(this.kabarer); if (ws) { ws.onclose = ws.onmessage = ws.onopen = null; try { ws.close(); } catch { /* already closed */ } }
    if (this.link === 'buka' && Date.now() - this.since > 60000) this.tries = 0; // only a connection that lasted starts the waits from the beginning
    this.link = 'putus'; this.n = null; this.topAt = 0; this.due = segera ? 0 : Date.now() + WAITS[Math.min(this.tries++, WAITS.length - 1)]; this.stop('lost'); this.on.change(); this.connect();
  }

  // the page is shown again, or the network is back: a wait that was running is over. A socket that still looks open is asked for a sign of life, because a browser can let it die while the page sleeps without saying so
  bangun() {
    if (document.hidden) return; this.due = 0; if (this.ever) this.tries = 0; if (!this.ws) return this.connect(); if (this.link !== 'buka') return;
    const ws = this.ws, seen = this.seen; this.ping(); clearTimeout(this.cek); this.cek = setTimeout(() => { if (ws === this.ws && this.seen === seen) this.lost(ws, true); }, 5000);
  }

  // the server cannot be reached and the player may ask for another try (main.js: the button "Hubungkan lagi")
  get putus() { return !!this.url && !this.old && !this.ws && this.link === 'putus'; }

  // the player's press on that button: try now, whatever the waits say, also on a page that had given up
  ulang() { if (!this.putus) return; this.tries = 0; this.due = 0; this.link = 'tunggu'; this.on.change(); this.connect(); }

  send(m) { if (this.ws?.readyState === 1) this.ws.send(m); }
  ping() { this.pingAt = performance.now(); this.send('ping'); } // rtt: ms from the last ping to its pong; the server answers it without waking up

  // ---------- visit statistics (server/README.md says what is kept) ----------
  halo() { // who this page is: a random visitor id kept in this browser and the id of this visit
    let vid = this.store.get('vid', null); if (!/^[a-z0-9]{12,40}$/.test(vid)) this.store.set('vid', vid = acak());
    this.send(JSON.stringify({ t: 'hi', v: vid, s: this.sid, l: document.documentElement.lang || '', m: matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 1 ? 1 : 0 }));
    clearInterval(this.kabarer); this.kabarer = setInterval(() => this.kabari(), STAT);
  }

  kabari(akhir) { // how the visit goes, only when something changed: every STAT while the page is visible, and when it is hidden or left (akhir)
    if (!this.on.stat || this.ws?.readyState !== 1 || (document.hidden && !akhir) || Date.now() - this.statAt < STAT_MIN) return;
    try { const q = this.on.stat(); if (!q) return; const m = suratSt({ t: 'st', a: q.a, b: q.b, m: Math.round(q.m) || 0, s: Math.round(q.s) || 0, f: q.f | 0, n: q.n || '', o: q.o ? 1 : 0, ...q.karier }); if (m === this.statQ) return; this.statQ = m; this.statAt = Date.now(); this.send(m); } catch { /* statistics never disturb the game */ }
  }

  message(m) {
    if (m.t === 'n') { this.n = { n: m.n | 0, on: m.on | 0, at: m.at && typeof m.at === 'object' ? m.at : {} }; this.shut = m.open === false ? today() : ''; }
    else if (m.t === 'ok') {
      if (this.mode !== 'ask') return; this.mode = 'on'; clearTimeout(this.slow); const now = performance.now(); setel(+m.now, Math.min(now - this.tanya, this.rtt ?? Infinity)); /* a server from before the field now: the device's clock stays in charge. The shorter of the two round trips: the answer may have waited until the server was awake */ this.rode = now; this.riders.clear(); if (Array.isArray(m.all)) for (const q of m.all) if (Array.isArray(q)) this.add(q[0], q[1]);
      this.sent = 0; this.q = null; this.rodeOut = now; this.resting = false; this.ticker = setInterval(() => this.tick(), 1000);
    }
    else if (m.t === 'no' || m.t === 'end') { if (m.why === 'quota') this.shut = today(); if (m.why === 'ver') this.old = true; this.stop(m.t === 'end' ? m.why : null, m.t === 'no' ? this.why() || WHY.putus : ''); }
    else if (m.t === 'top') { const baca = (m) => ({ top: (Array.isArray(m.top) ? m.top : []).filter((x) => Array.isArray(x) && typeof x[0] === 'string' && x[1] >= 0).slice(0, 10), n: m.n | 0, me: Array.isArray(m.me) && m.me[0] > 0 ? [m.me[0] | 0, +m.me[1] || 0] : null }); this.board = { ...baca(m), w: m.w && typeof m.w === 'object' ? baca(m.w) : null }; return void this.on.top?.(); }
    else if (this.mode !== 'on') return; else if (m.t === 'in') this.add(m.id, m.look); else if (m.t === 'out') this.riders.delete(m.id);
    this.on.change();
  }

  // asks for today's leaderboard, for a player who is online or not; the answer comes as board. Not more often than every 15 s
  top() { if (this.ws?.readyState !== 1 || Date.now() - this.topAt < 15000) return; this.topAt = Date.now(); this.send('{"t":"top"}'); }

  add(id, look) { if (!(id > 0 && id < 256)) return; const r = this.riders.get(id); look = look && typeof look === 'object' ? look : {}; if (r) r.look = look; else this.riders.set(id, { id, look, S: [] }); }

  // ---------- rules ----------
  // There is no limit of time or of riders: a session lasts until the player goes offline, stops riding for AWAY, or the connection is lost.
  // the reason why online cannot be chosen now, or ''
  why() {
    if (!this.url) return WHY.lokal; if (this.old) return WHY.ver; if (this.link !== 'buka') return WHY[this.link]; if (this.mode === 'on') return '';
    return this.shut === today() ? WHY.kuota : '';
  }

  count() { return this.n ? ['{0} pemain sedang main, {1} online', this.n.n, this.n.on] : ''; }

  // online riders in an area, as the server counts them (the rider's look says where: key a); known to offline players too
  di(id) { const k = this.n?.at[id]; return k > 0 ? Math.min(k | 0, 255) : 0; }

  // the player's choice in a menu; the session starts when the ride goes on, so time spent in menus does not count
  choose(online) { if (online) this.want = this.mode !== 'off' || !this.why(); else { this.want = false; if (this.mode !== 'off') { this.send('{"t":"off"}'); this.stop(null, ''); } } this.on.change(); }

  // once a second while online
  tick() {
    if (performance.now() - this.rode > AWAY) { this.send('{"t":"off"}'); this.stop('away'); } this.on.change();
  }

  // back to offline. why: a key of END, or text: the reason why going online failed
  stop(why, text) {
    clearInterval(this.ticker); const was = this.mode; this.mode = 'off'; if (was === 'off') return; if (was === 'ask') clearTimeout(this.slow);
    this.want = false; this.riders.clear(); text = why ? END[why] || END.rate : text; if (text) this.on.end(was === 'on', text);
  }

  // ---------- position frames ----------
  // called in every picture of a ride while online is wanted. q: { x, y, z, yaw, lean, v, flags }, look(): what the rider looks like now
  ride(q, look) {
    if (this.mode === 'off') { const w = this.why(); if (w) { this.want = false; this.on.end(false, w); return this.on.change(); } this.mode = 'ask'; this.look = JSON.stringify(look()); this.rtt = undefined; this.ping(); this.tanya = performance.now(); this.send(`{"t":"on","look":${this.look}}`); const ws = this.ws; this.slow = setTimeout(() => this.lost(ws), 10000); return this.on.change(); }
    if (this.mode !== 'on') return; const now = performance.now(), still = Math.abs(q.v) < 0.3; this.rode = now; if (now - this.sent < (still && this.still && !this.resting ? STILL : SEND)) return;
    const l = JSON.stringify(look()); if (l !== this.look) { this.look = l; this.send(`{"t":"on","look":${l}}`); }
    if (this.ws.bufferedAmount > 400) { if (now - this.rodeOut > 10000) this.lost(this.ws); return; } this.rodeOut = now; // a line that carries nothing any more counts as lost after 10 s
    this.still = still; this.resting = false; this.sent = now; this.q = q; this.pack(q, q.v);
  }

  // not riding: one last frame that says the bike stands still, then none
  rest() { if (this.mode !== 'on' || this.resting) return; this.resting = this.still = true; if (this.q) this.pack(this.q, 0); }

  pack(q, v) {
    const b = this.buf, i16 = (at, x) => b.setInt16(at, Math.max(-32767, Math.min(32767, Math.round(x))), true); b.setFloat32(0, q.x, true); b.setFloat32(4, q.y, true); b.setFloat32(8, q.z, true); i16(12, wrapPi(q.yaw) * 10000); i16(14, q.lean * 10000); i16(16, v * 100); b.setUint8(18, q.flags); b.setUint8(19, Math.round(frameTime() / TICK) & 255);
    this.log.frames++; this.send(b.buffer);
  }

  // a frame of another rider. Its last byte is the sender's clock in steps of 8 ms (TICK), so that uneven delivery does not make the bike jerk: snapshots carry the sender's time
  // (r.clock), and r.off is the smallest delay seen lately between that clock and ours.
  frame(b) {
    if (b.byteLength !== 21 || this.mode !== 'on') return; const r = this.riders.get(b.getUint8(0)); if (!r) return; const x = b.getFloat32(1, true), y = b.getFloat32(5, true), z = b.getFloat32(9, true); if (!(Math.abs(x) < 1e5 && Math.abs(y) < 1e4 && Math.abs(z) < 1e5)) return;
    const now = performance.now(), tick = b.getUint8(20), gap = now - (r.at ?? -1e9), t0 = ((tick - r.tick) & 255) * TICK, t1 = t0 + 256 * TICK * Math.round((gap - t0) / (256 * TICK)), dt = t1 < 0 ? t0 : t1; /* the byte comes round every 2 s: the time of arrival tells how often */ r.at = now; r.tick = tick;
    if (gap > 5000) { r.clock = now; r.off = 0; r.S.length = 0; } else { r.clock += dt; const d = now - r.clock; r.late = d - r.off > 600 ? (r.late || 0) + 1 : 0; r.off = d < r.off || r.late > 4 ? d : r.off + (d - r.off) * 0.02; } // five late ones in a row: the line has become slower, or a turn of the byte was missed
    const s = { t: r.clock, x, y, z, yaw: b.getInt16(13, true) / 10000, lean: b.getInt16(15, true) / 10000, v: b.getInt16(17, true) / 100, flags: b.getUint8(19) }, p = r.S[r.S.length - 1];
    if (p && Math.hypot(x - p.x, z - p.z) > 12 + Math.max(Math.abs(p.v), Math.abs(s.v)) * dt * 0.003) r.S.length = 0; // moved to another place: do not slide across the map
    r.S.push(s); if (r.S.length > 12) r.S.shift();
  }
}
