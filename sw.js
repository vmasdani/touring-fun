// Service worker of Touring Fun (the game installed as an app, see jalan-desa/src/gunung/pasang.js). It lets the game open and ride without a network on the roads it has loaded before.
// The network always comes first, so a new release is never held back by an old copy: a kept copy is the answer only when the network fails.
// It must stay beside index.html: a service worker rules only the pages in and below its own folder.
const C = 'touring-fun-1', S = new URL(self.registration.scope).pathname, DASAR = S.endsWith('/') ? S : S + '/' /* the scope is the game's folder; a host may serve the page without the last slash of it (/touring-fun) */, LUAR = ['cdn.jsdelivr.net', 'fonts.googleapis.com', 'fonts.gstatic.com']; // three.js and the font come from these hosts
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((K) => Promise.all(K.filter((k) => k.startsWith('touring-fun-') && k !== C).map((k) => caches.delete(k)))).then(() => self.clients.claim()))); // only its own older stores: other pages of the same site keep theirs
self.addEventListener('fetch', (e) => {
  const r = e.request, u = new URL(r.url), sini = u.origin === location.origin;
  if (r.method !== 'GET' || r.headers.has('range')) return; // a part of a file cannot be kept
  if (sini ? !(u.pathname === S || u.pathname.startsWith(DASAR)) || u.pathname.startsWith(DASAR + 'stats') : !LUAR.includes(u.hostname)) return; // the statistics page and everything else go straight to the network
  e.respondWith(fetch(r).then((a) => {
    if (a.status === 200 && a.type !== 'opaque') { const b = a.clone(); e.waitUntil(caches.open(C).then((c) => c.put(r, b)).catch(() => {})); } // a full store is no reason to fail
    return a;
  }, async () => { const buka = r.mode === 'navigate', o = { ignoreSearch: true }; return (await caches.match(r, { ignoreSearch: buka })) || (buka && ((await caches.match(S, o)) || (await caches.match(DASAR, o)))) /* the page, asked for with or without the last slash */ || Response.error(); }));
});
