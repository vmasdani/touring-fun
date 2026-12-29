// Checks the multiplayer server against a local run with small limits:
//   npx cf dev -- --port 8787 --var DEV:1 --var MAX_ONLINE:2 --var SESSION_MIN:0.05 --var DAY_MESSAGES:400 --var IDLE_SEC:2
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
    c.frame = (b = 7) => ws.send(new Uint8Array(20).fill(b));
  });
}

const a = await open(); await wait(150); ok(a.last('n')?.n === 1 && a.last('n').on === 0, 'one page open, nobody online');
const b = await open(); await wait(150); ok(a.last('n')?.n === 2 && b.last('n')?.n === 2, 'both pages see two players');
a.frame(); await wait(150); ok(b.bin.length === 0, 'a frame from an offline rider goes nowhere');
a.on({ b: 'r3', h: 'putih', bad: '<script>', toolongkeyname: 'x' }); await wait(150);
ok(a.last('ok')?.id === 1 && a.last('ok').all.length === 0 && a.last('ok').ms === 3000, 'A goes online with id 1'); ok(b.last('n').on === 1, 'the count shows one rider online');
b.on({ b: 'cub' }); await wait(150);
ok(b.last('ok')?.id === 2 && JSON.stringify(b.last('ok').all) === '[[1,{"b":"r3","h":"putih"}]]', 'B goes online, sees A with a cleaned look'); ok(a.last('in')?.id === 2 && a.last('in').look.b === 'cub', 'A is told that B came');
a.frame(9); await wait(150); ok(b.bin.length === 1 && b.bin[0].length === 21 && b.bin[0][0] === 1 && b.bin[0][1] === 9, 'B gets the frame of A with the id in front'); ok(a.bin.length === 0, 'A does not get its own frame');
const c = await open(); await wait(150); c.on({ b: 'ola' }); await wait(150); ok(c.last('no')?.why === 'full', 'a third rider is refused: full'); ok(c.last('n').n === 3 && c.last('n').max === 2, 'three pages open, limit of two shown');
b.off(); await wait(150); ok(a.last('out')?.id === 2 && a.last('n').on === 1, 'B goes offline, A is told');
c.on({ b: 'ola' }); await wait(150); ok(c.last('ok')?.id === 2 && c.bin.length === 1 && c.bin[0][0] === 1, 'C takes the free place and gets the last position of A');
a.on({ b: 'mt15' }); await wait(150); ok(c.text.filter((m) => m.t === 'in' && m.id === 1).pop()?.look.b === 'mt15', 'a change of bike is passed on');
a.on({ b: 'mt15', a: 'banten' }); await wait(150); ok(b.last('n').at?.banten === 1 && b.last('n').on === 2 && Object.keys(b.last('n').at).length === 1, 'every page is told in which area the riders are; a rider without an area is in none');
a.on({ b: 'mt15', a: 'puncak' }); c.on({ b: 'ola', a: 'puncak' }); await wait(150); ok(b.last('n').at?.puncak === 2 && !b.last('n').at.banten, 'a rider who moves to another area is counted there');
a.ws.send('ping'); await wait(150); ok(!!a.last('pong'), 'ping is answered');
const old = await open(URL_.replace('v=1', 'v=0')); await wait(150); old.on({}); await wait(150); ok(old.last('no')?.why === 'ver', 'an old game version is refused'); old.ws.close(); await wait(150);
await wait(3000); a.frame(); await wait(150); ok(a.last('end')?.why === 'time' && c.last('out')?.id === 1, 'the session of A ends after its time'); ok(a.closed === null && a.last('n').on === 1, 'A stays connected as an offline player');
c.ws.close(); await wait(200); ok(a.last('n').n === 2 && a.last('n').on === 0, 'C closes the page: two players, nobody online');
// a rider who went silent loses the place when another page connects
a.on({}); await wait(2500); const d = await open(); await wait(150); ok(a.last('end')?.why === 'idle' && d.last('n').on === 0 && d.last('n').n === 3, 'a silent rider is put offline when a page connects'); d.ws.close(); await wait(150);
// use up the day (400 messages; a connection counts as 20): frames of an offline page are dropped but counted
a.on({}); await wait(150); ok(!!a.last('ok') && a.text.filter((m) => m.t === 'ok').length === 3, 'A goes online again');
for (let i = 0; i < 400; i++) b.frame(); await wait(1200); a.frame(); await wait(400);
ok(a.last('end')?.why === 'quota', 'online mode closes when the day\'s messages are used up');
b.on({}); await wait(150); ok(b.last('no')?.why === 'quota' && a.last('n').open === false, 'nobody can go online for the rest of the day, and every page is told');
a.ws.close(); b.ws.close(); await wait(200);
console.log(failed ? failed + ' failed' : 'all passed'); process.exit(failed ? 1 : 0);
