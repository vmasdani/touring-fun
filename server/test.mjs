// Checks the multiplayer server against a local run with small limits:
//   npx cf dev -- --port 8787 --var DEV:1 --var DAY_MESSAGES:600 --var IDLE_SEC:2 --var SWEEP_SEC:3 --var STALE_SEC:6
//   node test.mjs
// Needs Node 22 or newer (built-in WebSocket). Run it on a fresh server: it also uses up the day's messages.
const URL_ = process.argv[2] || 'ws://localhost:8787/touring-fun-mp/ws?v=1';
const wait = (ms) => new Promise((r) => setTimeout(r, ms));
let failed = 0; const ok = (c, what) => { console.log((c ? 'ok   ' : 'FAIL ') + what); if (!c) failed++; };

function open(url = URL_) {
  return new Promise((res, rej) => {
    const ws = new WebSocket(url), c = { ws, text: [], bin: [], closed: null }; ws.binaryType = 'arraybuffer';
    ws.onmessage = (e) => { if (typeof e.data === 'string') c.text.push(e.data === 'pong' ? { t: 'pong' } : JSON.parse(e.data)); else c.bin.push(new Uint8Array(e.data)); };
    ws.onclose = (e) => { c.closed = e.code; }; ws.onerror = () => rej(new Error('cannot connect to ' + url)); ws.onopen = () => res(c);
    c.last = (t) => c.text.filter((m) => m.t === t).pop(); c.on = (look) => ws.send(JSON.stringify({ t: 'on', look })); c.off = () => ws.send('{"t":"off"}');
    c.frame = (b = 7) => ws.send(new Uint8Array(20).fill(b)); c.ping = () => ws.send('ping');
  });
}

const a = await open(); await wait(150); ok(a.last('n')?.n === 1 && a.last('n').on === 0, 'one page open, nobody online');
const b = await open(); await wait(150); ok(a.last('n')?.n === 2 && b.last('n')?.n === 2, 'both pages see two players');
a.frame(); await wait(150); ok(b.bin.length === 0, 'a frame from an offline rider goes nowhere');
a.on({ b: 'r3', h: 'putih', bad: '<script>', toolongkeyname: 'x' }); await wait(150);
ok(a.last('ok')?.id === 1 && a.last('ok').all.length === 0 && a.last('ok').ms === 86400000, 'A goes online with id 1; ms is a day, for older game pages'); ok(Math.abs(a.last('ok').now - Date.now()) < 1500, 'the answer carries the time of the server'); ok(b.last('n').on === 1, 'the count shows one rider online');
b.on({ b: 'cub' }); await wait(150);
ok(b.last('ok')?.id === 2 && JSON.stringify(b.last('ok').all) === '[[1,{"b":"r3","h":"putih"}]]', 'B goes online, sees A with a cleaned look'); ok(a.last('in')?.id === 2 && a.last('in').look.b === 'cub', 'A is told that B came');
a.frame(9); await wait(150); ok(b.bin.length === 1 && b.bin[0].length === 21 && b.bin[0][0] === 1 && b.bin[0][1] === 9, 'B gets the frame of A with the id in front'); ok(a.bin.length === 0, 'A does not get its own frame');
const c = await open(); await wait(150); c.on({ b: 'ola' }); await wait(150); ok(c.last('ok')?.id === 3 && c.bin.length === 1 && c.bin[0][0] === 1, 'a third rider gets in too: there is no limit of riders; C gets the last position of A'); ok(c.last('n').n === 3 && c.last('n').on === 3 && c.last('n').max === 250, 'three pages, three riders; max is still sent, for older game pages');
b.off(); await wait(150); ok(a.last('out')?.id === 2 && a.last('n').on === 2, 'B goes offline, A is told');
b.on({ b: 'cub' }); await wait(150); ok(b.last('ok')?.id === 2 && b.text.filter((m) => m.t === 'ok').length === 2, 'B comes back and gets the free id');
a.on({ b: 'mt15' }); await wait(150); ok(c.text.filter((m) => m.t === 'in' && m.id === 1).pop()?.look.b === 'mt15', 'a change of bike is passed on');
a.on({ b: 'mt15', a: 'banten' }); await wait(150); ok(b.last('n').at?.banten === 1 && b.last('n').on === 3 && Object.keys(b.last('n').at).length === 1, 'every page is told in which area the riders are; a rider without an area is in none');
a.on({ b: 'mt15', a: 'puncak' }); c.on({ b: 'ola', a: 'puncak' }); await wait(150); ok(b.last('n').at?.puncak === 2 && !b.last('n').at.banten, 'a rider who moves to another area is counted there');
a.ws.send('ping'); await wait(150); ok(!!a.last('pong'), 'ping is answered');
const old = await open(URL_.replace('v=1', 'v=0')); await wait(150); old.on({}); await wait(150); ok(old.last('no')?.why === 'ver', 'an old game version is refused'); old.ws.close(); await wait(150);
// who is still there is found by the alarm alone: nobody connects, leaves or asks for a place in this time. A and C send frames, B sends only pings, E sends nothing at all
const e = await open(); await wait(150); const sibuk = setInterval(() => { a.frame(); c.frame(); for (const x of [a, b, c]) x.ping(); }, 400);
await wait(5500); ok(b.last('end')?.why === 'idle' && a.last('out')?.id === 2 && a.last('n').on === 2, 'a rider who sends no frames is put offline by the alarm'); ok(!a.last('end') && !c.last('end') && b.closed === null, 'riders who send stay online with no limit of time, and the silent one stays connected as an offline player');
await wait(5000); ok(e.ws.readyState >= 2 && a.last('n').n === 3, 'a page that stopped pinging is closed by the alarm'); // the local server leaves the line open after the closing handshake, so this client never gets its close event ok(a.closed === null && b.closed === null && c.closed === null, 'pages that ping stay'); clearInterval(sibuk);
c.ws.close(); await wait(200); ok(a.last('out')?.id === 3 && a.last('n').n === 2 && a.last('n').on === 1, 'C closes the page: A is told at once');
// use up the day (600 messages; a connection counts as 20): frames of an offline page are dropped but counted
for (let i = 0; i < 600; i++) b.frame(); await wait(1200); a.frame(); await wait(400);
ok(a.last('end')?.why === 'quota', 'online mode closes when the day\'s messages are used up');
b.on({}); await wait(150); ok(b.last('no')?.why === 'quota' && a.last('n').open === false, 'nobody can go online for the rest of the day, and every page is told');
a.ws.close(); b.ws.close(); await wait(200);
console.log(failed ? failed + ' failed' : 'all passed'); process.exit(failed ? 1 : 0);
