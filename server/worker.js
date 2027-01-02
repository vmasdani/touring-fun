// Touring Fun multiplayer: one Cloudflare Worker and one Durable Object ("Dunia") for the whole world.
//
// Every open game page holds one WebSocket to the object. That alone only counts the page as a player
// (the game shows the total, also to offline riders) and costs one request: the object sleeps while
// nobody is online. A rider who switches to online sends position frames; the object passes each frame
// to the other online riders with the rider's id in front. Riders never collide: they are ghosts.
//
// It runs on the Workers Paid plan (1 million Durable Object requests and 400,000 GB-s a month included) and is built to cost little:
// - one object for everybody: awake all day it uses 0.128 GB x 86,400 s = 11,059 GB-s, so a whole month stays inside what the plan includes;
// - no timers; one alarm every SWEEP_SEC, only while somebody is online, so the object sleeps when the last online rider has left;
// - incoming messages are billed 20 to 1; the object counts them and closes online mode for the day
//   when DAY_MESSAGES is used up (the count starts again at 00:00 UTC), so a day has a highest price.
// The defaults in the code are the smaller limits that fit the Workers Free plan (100,000 requests and 13,000 GB-s a day); cloudflare.config.ts sets the real ones.
// A rider stays online as long as the page sends: there is no limit of riders or of time. A rider leaves by going offline, by closing the
// connection, or by sending nothing for IDLE_SEC, which the alarm finds. RIDERS is not a rule: the id in front of a frame is one byte.
// Visit statistics (messages hi and st, the owner's page at /touring-fun/stats) are in stats.js; they have a daily budget of their own.
// See README.md in this folder for the message format.
import { DurableObject } from 'cloudflare:workers';
import { STATS, Statistik, kenali, statsRoute } from './stats.js';
import { AKUN, akunRoute } from './akun.js';

const PATH = '/touring-fun-mp/ws', VERSION = '1', RIDERS = 250, KEEP = 30000; // KEEP: ms between two notes of a rider's last frame in the socket's attachment
const num = (v, d) => (Number.isFinite(+v) && +v > 0 ? +v : d);
const today = () => new Date().toISOString().slice(0, 10);
const send = (ws, m) => { try { ws.send(m); } catch { /* the socket is closing */ } };

function originOk(origin, env) {
  if (env.DEV === '1' && (!origin || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin))) return true;
  return !!origin && String(env.ORIGINS || '').split(',').map((s) => s.trim()).includes(origin);
}

export default {
  async fetch(request, env) {
    const path = new URL(request.url).pathname; if (path === STATS || path.startsWith(STATS + '/')) return statsRoute(request, env, path);
    if (path.startsWith(AKUN)) return akunRoute(request, env, path.slice(AKUN.length), originOk); // player accounts and the cloud save (akun.js); does not wake the object, except once for a sign-up
    if (path !== PATH) return new Response('Touring Fun multiplayer\n', { status: 404 });
    if ((request.headers.get('Upgrade') || '').toLowerCase() !== 'websocket') return new Response('WebSocket only\n', { status: 426 });
    if (!originOk(request.headers.get('Origin'), env)) return new Response('Origin not allowed\n', { status: 403 }); // other sites cannot spend the quota
    const h = new Headers(request.headers); h.set('X-Tf-Info', kenali(request, env)); // country, city, device class and browser family; replaces whatever the page sent under this name
    return env.DUNIA.getByName('dunia').fetch(new Request(request, { headers: h }));
  },
};

// what a rider looks like (bike, helmet, jacket...): a few short words, passed on to the other riders as they are
function clean(look) {
  const out = {}; if (!look || typeof look !== 'object') return out;
  for (const k of Object.keys(look).slice(0, 8)) { const v = look[k]; if (/^[a-z]{1,8}$/.test(k) && (typeof v === 'string' || typeof v === 'number') && /^[\w.-]{1,24}$/.test(String(v))) out[k] = v; }
  return out;
}

export class Dunia extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    this.cap = { sockets: num(env.MAX_SOCKETS, 300), budget: num(env.DAY_MESSAGES, 1500000), idle: num(env.IDLE_SEC, 90) * 1000, sweep: num(env.SWEEP_SEC, 120) * 1000, stale: num(env.STALE_SEC, 300) * 1000 };
    // messages used today; kept in storage because the memory is lost whenever the object sleeps
    ctx.storage.sql.exec('CREATE TABLE IF NOT EXISTS hari (k TEXT PRIMARY KEY, n INTEGER NOT NULL)');
    this.day = today(); const row = ctx.storage.sql.exec('SELECT n FROM hari WHERE k = ?', this.day).toArray()[0]; this.used = this.saved = row ? row.n : 0;
    try { this.stat = new Statistik(ctx, env); } catch (e) { console.error('stats', e); } // online mode does not depend on it
    // online riders: socket -> { id, seen (last frame), kept (seen as the attachment has it), tokens, drop, look, frame (last position, for riders who join later) }
    this.live = new Map(); this.armed = false; const now = Date.now();
    for (const ws of ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a?.id) this.live.set(ws, { id: a.id, seen: a.seen ? a.seen + KEEP : now, kept: a.seen || 0, tokens: 20, drop: 0, look: a.look || {}, frame: null }); } // after a sleep: the attachment may be KEEP behind the rider's last frame
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); // keep-alive that does not wake the object
  }

  spend(n) {
    const d = today(); if (d !== this.day) { this.day = d; this.used = this.saved = 0; this.ctx.storage.sql.exec('DELETE FROM hari'); }
    this.used += n; if (this.used - this.saved >= 2000) this.save();
  }

  save() { if (this.used === this.saved) return; this.saved = this.used; this.ctx.storage.sql.exec('INSERT INTO hari (k, n) VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET n = excluded.n', this.day, this.used); }

  // riders who went silent (a rider who stands still sends every 2 s) are put offline, and pages that stopped pinging (the game pings every 100 s) are closed.
  // Checked by the alarm while somebody is online, and whenever a page comes or goes
  prune() {
    const now = Date.now(); for (const [w, q] of [...this.live]) if (now - q.seen > this.cap.idle) this.leave(w, 'idle');
    let n = 0; for (const w of this.ctx.getWebSockets()) {
      if (w.readyState !== 1 || this.live.has(w)) continue; const a = w.deserializeAttachment() || {}, ping = this.ctx.getWebSocketAutoResponseTimestamp(w)?.getTime() || 0;
      if (now - Math.max(a.t || 0, a.seen || 0, ping) > this.cap.stale) { n++; try { w.close(1001, 'stale'); } catch { /* already closed */ } }
    }
    if (n) this.count();
  }

  // the alarm runs only while somebody is online; it is never set again when the last rider has left
  arm() { if (this.armed || !this.live.size) return; this.armed = true; this.ctx.storage.setAlarm(Date.now() + this.cap.sweep); }

  alarm() { this.armed = false; this.prune(); this.arm(); }

  async fetch(request) {
    this.spend(20); this.prune(); // a connection is one request, as much as 20 messages
    if (this.ctx.getWebSockets().filter((w) => w.readyState === 1).length >= this.cap.sockets) return new Response('Full\n', { status: 503 });
    const [client, server] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(server); let i = null; try { i = JSON.parse(decodeURIComponent(request.headers.get('X-Tf-Info') || 'null')); } catch { /* no statistics for this page */ }
    server.serializeAttachment({ v: (new URL(request.url).searchParams.get('v') || '').slice(0, 8), i, t: Date.now() }); // t: connected at
    this.count();
    return new Response(null, { status: 101, webSocket: client });
  }

  // tell every page how many players there are: n pages open, on of them online, and at: how many of those ride in each area (the game puts its area into the look as `a`).
  // max is for game pages from before the limit of riders was removed: they do not offer online mode without it
  count(skip) {
    this.spend(0); // a new day opens online mode again
    const all = this.ctx.getWebSockets().filter((w) => w !== skip && w.readyState === 1);
    const at = {}; for (const q of this.live.values()) if (typeof q.look.a === 'string') at[q.look.a] = (at[q.look.a] || 0) + 1;
    const m = JSON.stringify({ t: 'n', n: all.length, on: this.live.size, max: RIDERS, open: this.used < this.cap.budget, at });
    for (const w of all) send(w, m);
  }

  cast(m, skip) { m = JSON.stringify(m); for (const w of this.live.keys()) if (w !== skip) send(w, m); }

  webSocketMessage(ws, msg) {
    this.spend(1); const now = Date.now(), r = this.live.get(ws);
    if (typeof msg !== 'string') { // a position frame; the object does not read it
      if (!r || msg.byteLength < 4 || msg.byteLength > 48) return;
      r.tokens = Math.min(20, r.tokens + (now - r.seen) * 0.012); r.seen = now; // 12 frames a second at most
      if (r.tokens < 1) { if (++r.drop > 200) { this.leave(ws, 'rate'); ws.close(1008, 'rate'); } return; }
      r.tokens -= 1; if (now - r.kept > KEEP) { r.kept = now; ws.serializeAttachment({ ...ws.deserializeAttachment(), seen: now }); }
      if (this.used >= this.cap.budget) return void this.leave(ws, 'quota');
      const out = new Uint8Array(msg.byteLength + 1); out[0] = r.id; out.set(new Uint8Array(msg), 1); r.frame = out;
      for (const w of this.live.keys()) if (w !== ws) send(w, out);
      return;
    }
    if (msg.length > 1200) return; // the longest is an st with the career's sums by reason
    let m; try { m = JSON.parse(msg); } catch { return; }
    if (m?.t === 'on') this.join(ws, m.look); else if (m?.t === 'off') this.leave(ws, '');
    else if ((m?.t === 'hi' || m?.t === 'st') && this.used < this.cap.budget) try { this.stat[m.t](ws, m); } catch (e) { console.error('stats', e); } // must never disturb online mode
    else if (m?.t === 'top' && this.used < this.cap.budget) try { send(ws, this.stat.top(ws)); } catch (e) { console.error('stats', e); } // today's leaderboard, for every page, online or not
  }

  // for the owner's page; the Worker has checked the session
  stats() {
    this.spend(20); const d = this.stat.baca(), all = this.ctx.getWebSockets().filter((w) => w.readyState === 1);
    return { ...(d || { error: 'budget' }), now: { t: Date.now(), open: all.length, online: this.live.size }, usage: { ...this.stat.jatah(), messages: [this.used, this.cap.budget] } };
  }

  // for a sign-up: did another player ride under this name lately? false when today's messages are used up: nobody is then kept from signing up
  namaOrang(nama, vid) { if (this.used >= this.cap.budget) return false; this.spend(20); return this.stat.orangLain(nama, vid); }

  join(ws, look) {
    const now = Date.now(), a = ws.deserializeAttachment() || {}; look = clean(look);
    let r = this.live.get(ws);
    if (r) { const pindah = r.look.a !== look.a; r.look = look; r.seen = r.kept = now; ws.serializeAttachment({ ...a, look, seen: now }); this.cast({ t: 'in', id: r.id, look }, ws); if (pindah) this.count(); return; } // already online: a new bike or jacket, or another area
    if (a.v !== VERSION) return send(ws, '{"t":"no","why":"ver"}');
    if (this.used >= this.cap.budget) { send(ws, '{"t":"no","why":"quota"}'); return this.count(); }
    this.prune();
    if (this.live.size >= RIDERS) return send(ws, '{"t":"no","why":"full"}');
    const ids = new Set([...this.live.values()].map((q) => q.id)); let id = 1; while (ids.has(id)) id++;
    r = { id, seen: now, kept: now, tokens: 20, drop: 0, look, frame: null }; ws.serializeAttachment({ ...a, id, seen: now, look, ol: 1 }); // ol: was online in this visit (statistics)
    send(ws, JSON.stringify({ t: 'ok', id, now: Date.now(), ms: 86400000, all: [...this.live.values()].map((q) => [q.id, q.look]) })); // now: sets the clock that all riders share (time of day, rain, traffic); ms: older game pages end their session after this time
    for (const q of this.live.values()) if (q.frame) send(ws, q.frame);
    this.live.set(ws, r); this.cast({ t: 'in', id, look }, ws); this.count(); this.arm();
  }

  // back to offline; why is told to the rider ('quota', 'idle', 'rate'), gone means the socket has closed
  leave(ws, why, gone) {
    const r = this.live.get(ws); if (!r) return false;
    this.live.delete(ws);
    if (!gone) { const { id, look, ...a } = ws.deserializeAttachment() || {}; ws.serializeAttachment({ ...a, seen: Math.min(Date.now(), r.seen) }); if (why) send(ws, JSON.stringify({ t: 'end', why })); }
    this.cast({ t: 'out', id: r.id }); if (!this.live.size) this.save();
    this.count(gone ? ws : undefined);
    return true;
  }

  webSocketClose(ws, code, reason) {
    if (!this.leave(ws, '', true)) this.count(ws);
    this.prune();
    try { if (code >= 1000 && code < 5000 && ![1004, 1005, 1006, 1015].includes(code)) ws.close(code, reason); else ws.close(); } catch { /* already closed */ }
  }

  webSocketError(ws) { if (!this.leave(ws, '', true)) this.count(ws); }
}
