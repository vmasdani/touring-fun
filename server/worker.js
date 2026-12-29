// Touring Fun multiplayer: one Cloudflare Worker and one Durable Object ("Dunia") for the whole world.
//
// Every open game page holds one WebSocket to the object. That alone only counts the page as a player
// (the game shows the total, also to offline riders) and costs one request: the object sleeps while
// nobody is online. A rider who switches to online sends position frames; the object passes each frame
// to the other online riders with the rider's id in front. Riders never collide: they are ghosts.
//
// It is built to stay inside the Workers Free plan (100,000 Durable Object requests and 13,000 GB-s a day):
// - one object for everybody: awake all day it uses 0.128 GB x 86,400 s = 11,059 GB-s, under the limit;
// - no timers and no alarms, so the object sleeps as soon as the last online rider stops sending;
// - incoming messages are billed 20 to 1; the object counts them and closes online mode for the day
//   when DAY_MESSAGES is used up (the count starts again at 00:00 UTC, with the plan's own limits);
// - at most MAX_ONLINE riders online at once, SESSION_MIN minutes per online session.
// Visit statistics (messages hi and st, the owner's page at /touring-fun/stats) are in stats.js; they have a daily budget of their own.
// See README.md in this folder for the message format.
import { DurableObject } from 'cloudflare:workers';
import { STATS, Statistik, kenali, statsRoute } from './stats.js';

const PATH = '/touring-fun-mp/ws', VERSION = '1';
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
    this.cap = { online: Math.min(250, num(env.MAX_ONLINE, 12)), sockets: num(env.MAX_SOCKETS, 300), session: num(env.SESSION_MIN, 30) * 60000, budget: num(env.DAY_MESSAGES, 1500000), idle: num(env.IDLE_SEC, 90) * 1000 };
    // messages used today; kept in storage because the memory is lost whenever the object sleeps
    ctx.storage.sql.exec('CREATE TABLE IF NOT EXISTS hari (k TEXT PRIMARY KEY, n INTEGER NOT NULL)');
    this.day = today(); const row = ctx.storage.sql.exec('SELECT n FROM hari WHERE k = ?', this.day).toArray()[0]; this.used = this.saved = row ? row.n : 0;
    try { this.stat = new Statistik(ctx, env); } catch (e) { console.error('stats', e); } // online mode does not depend on it
    // online riders: socket -> { id, t0 (online since), seen, tokens, drop, look, frame (last position, for riders who join later) }
    this.live = new Map(); const now = Date.now();
    for (const ws of ctx.getWebSockets()) { const a = ws.deserializeAttachment(); if (a?.id) this.live.set(ws, { id: a.id, t0: a.t0, seen: now - this.cap.idle + 10000, tokens: 20, drop: 0, look: a.look || {}, frame: null }); } // the object only sleeps when nobody sends: these riders were silent already and get 10 s to send again
    ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair('ping', 'pong')); // keep-alive that does not wake the object
  }

  spend(n) {
    const d = today(); if (d !== this.day) { this.day = d; this.used = this.saved = 0; this.ctx.storage.sql.exec('DELETE FROM hari'); }
    this.used += n; if (this.used - this.saved >= 2000) this.save();
  }

  save() { if (this.used === this.saved) return; this.saved = this.used; this.ctx.storage.sql.exec('INSERT INTO hari (k, n) VALUES (?, ?) ON CONFLICT (k) DO UPDATE SET n = excluded.n', this.day, this.used); }

  // riders who went silent (a rider who stands still sends every 2 s) give up their place; checked whenever a page comes, goes or asks for a place
  prune() { const now = Date.now(); for (const [w, q] of [...this.live]) if (now - q.seen > this.cap.idle) this.leave(w, 'idle'); }

  async fetch(request) {
    this.spend(20); this.prune(); // a connection is one request, as much as 20 messages
    if (this.ctx.getWebSockets().length >= this.cap.sockets) return new Response('Full\n', { status: 503 });
    const [client, server] = Object.values(new WebSocketPair());
    this.ctx.acceptWebSocket(server); let i = null; try { i = JSON.parse(decodeURIComponent(request.headers.get('X-Tf-Info') || 'null')); } catch { /* no statistics for this page */ }
    server.serializeAttachment({ v: (new URL(request.url).searchParams.get('v') || '').slice(0, 8), i });
    this.count();
    return new Response(null, { status: 101, webSocket: client });
  }

  // tell every page how many players there are: n pages open, on of them online, and at: how many of those ride in each area (the game puts its area into the look as `a`)
  count(skip) {
    this.spend(0); // a new day opens online mode again
    const all = this.ctx.getWebSockets().filter((w) => w !== skip && w.readyState === 1);
    const at = {}; for (const q of this.live.values()) if (typeof q.look.a === 'string') at[q.look.a] = (at[q.look.a] || 0) + 1;
    const m = JSON.stringify({ t: 'n', n: all.length, on: this.live.size, max: this.cap.online, open: this.used < this.cap.budget, at });
    for (const w of all) send(w, m);
  }

  cast(m, skip) { m = JSON.stringify(m); for (const w of this.live.keys()) if (w !== skip) send(w, m); }

  webSocketMessage(ws, msg) {
    this.spend(1); const now = Date.now(), r = this.live.get(ws);
    if (typeof msg !== 'string') { // a position frame; the object does not read it
      if (!r || msg.byteLength < 4 || msg.byteLength > 48) return;
      r.tokens = Math.min(20, r.tokens + (now - r.seen) * 0.012); r.seen = now; // 12 frames a second at most
      if (r.tokens < 1) { if (++r.drop > 200) { this.leave(ws, 'rate'); ws.close(1008, 'rate'); } return; }
      r.tokens -= 1;
      if (now - r.t0 > this.cap.session) return void this.leave(ws, 'time');
      if (this.used >= this.cap.budget) return void this.leave(ws, 'quota');
      const out = new Uint8Array(msg.byteLength + 1); out[0] = r.id; out.set(new Uint8Array(msg), 1); r.frame = out;
      for (const w of this.live.keys()) if (w !== ws) send(w, out);
      return;
    }
    if (msg.length > 600) return;
    let m; try { m = JSON.parse(msg); } catch { return; }
    if (m?.t === 'on') this.join(ws, m.look); else if (m?.t === 'off') this.leave(ws, '');
    else if ((m?.t === 'hi' || m?.t === 'st') && this.used < this.cap.budget) try { this.stat[m.t](ws, m); } catch (e) { console.error('stats', e); } // must never disturb online mode
  }

  // for the owner's page; the Worker has checked the session
  stats() {
    this.spend(20); const d = this.stat.baca(), all = this.ctx.getWebSockets().filter((w) => w.readyState === 1);
    return { ...(d || { error: 'budget' }), now: { t: Date.now(), open: all.length, online: this.live.size, max: this.cap.online }, usage: { ...this.stat.jatah(), messages: [this.used, this.cap.budget] } };
  }

  join(ws, look) {
    const now = Date.now(), a = ws.deserializeAttachment() || {}; look = clean(look);
    let r = this.live.get(ws);
    if (r) { const pindah = r.look.a !== look.a; r.look = look; r.seen = now; ws.serializeAttachment({ ...a, look }); this.cast({ t: 'in', id: r.id, look }, ws); if (pindah) this.count(); return; } // already online: a new bike or jacket, or another area
    if (a.v !== VERSION) return send(ws, '{"t":"no","why":"ver"}');
    if (this.used >= this.cap.budget) { send(ws, '{"t":"no","why":"quota"}'); return this.count(); }
    this.prune();
    if (this.live.size >= this.cap.online) return send(ws, '{"t":"no","why":"full"}');
    const ids = new Set([...this.live.values()].map((q) => q.id)); let id = 1; while (ids.has(id)) id++;
    r = { id, t0: now, seen: now, tokens: 20, drop: 0, look, frame: null }; ws.serializeAttachment({ ...a, id, t0: now, look, ol: 1 }); // ol: was online in this visit (statistics)
    send(ws, JSON.stringify({ t: 'ok', id, ms: this.cap.session, all: [...this.live.values()].map((q) => [q.id, q.look]) }));
    for (const q of this.live.values()) if (q.frame) send(ws, q.frame);
    this.live.set(ws, r); this.cast({ t: 'in', id, look }, ws); this.count();
  }

  // back to offline; why is told to the rider ('time', 'quota', 'idle', 'rate'), gone means the socket has closed
  leave(ws, why, gone) {
    const r = this.live.get(ws); if (!r) return false;
    this.live.delete(ws);
    if (!gone) { const { id, t0, look, ...a } = ws.deserializeAttachment() || {}; ws.serializeAttachment(a); if (why) send(ws, JSON.stringify({ t: 'end', why })); }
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
