// The game installed as an app (PWA). The manifest is assets/manifest.json, the service worker sw.js beside index.html (it keeps what was loaded, for riding without a network).
// This module registers the service worker, keeps the browser's own install question for the button of the install screen (#pasang in index.html, wired in main.js) and knows the steps for each kind of device.
const ua = navigator.userAgent, ios = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1) /* an iPad says it is a Mac */;
export const perangkat = ios ? 'ios' : /Android/.test(ua) ? 'android' : 'pc';
// asked once, when the page starts: later the full screen button of the game gives the same answer in a browser tab
export const terpasang = navigator.standalone === true || matchMedia('(display-mode: standalone), (display-mode: fullscreen), (display-mode: minimal-ui)').matches || document.referrer.startsWith('android-app://id.my.vmasdani.touringfun'); // the last: opened by the Android app (tools/apk), also when Chrome shows it with an address bar
// The Android app is a small shell that opens this page full screen in Chrome (a Trusted Web Activity). Its file is a download of the repository's latest release; index.html has the address (#apkGo, #psgApk)
export const apk = perangkat === 'android' && !terpasang;
export const LANGKAH = { // steps by device; the last entry is a note below them. Names of menu entries differ a little between browser versions, so each step also says what to look for
  android: ['Buka menu browser (tiga titik) di kanan atas.', 'Pilih “Tambahkan ke layar utama” atau “Instal aplikasi”.', 'Ketuk “Instal”. Touring Fun muncul di layar utama.', 'Paling lancar di Chrome. Atau Download APK: aplikasi kecil yang membuka game ini layar penuh lewat Chrome.'],
  ios: ['Buka halaman ini di Safari.', 'Ketuk tombol Bagikan: kotak dengan panah ke atas.', 'Pilih “Tambah ke Layar Utama”, lalu ketuk “Tambah”.', 'Di iPhone, hanya cara ini yang membuat game tampil layar penuh.'],
  pc: ['Buka halaman ini di Chrome atau Edge.', 'Klik ikon pasang di ujung kanan kolom alamat: layar dengan panah ke bawah. Tidak ada? Buka menu browser dan cari “Instal”.', 'Klik “Instal”. Touring Fun terbuka di jendela sendiri dan masuk daftar aplikasi.', 'Safari di Mac: menu File, lalu “Tambahkan ke Dock”.'],
};
let minta = null, ubah = () => {}; // the browser's install question (Chrome, Edge, Android), kept until the player presses the button
addEventListener('beforeinstallprompt', (e) => { e.preventDefault(); minta = e; ubah(); });
addEventListener('appinstalled', () => { minta = null; ubah(true); });
export const bisa = () => !!minta;
export function saatUbah(f) { ubah = f; } // f(true) when the game has just been installed
export async function pasang() { const e = minta; if (!e) return false; minta = null; try { e.prompt(); return (await e.userChoice).outcome === 'accepted'; } catch { return false; } finally { ubah(); } }
// only over https, or with ?pwa=1 for a test on the development server: there a kept copy would only be in the way
// The worker rules the game's folder. A host that serves the page without the last slash of that folder (/touring-fun) has the page outside it: there the scope is the page's own address, which the host must allow with the header Service-Worker-Allowed. A worker of this game with another scope is an older one and goes.
if ('serviceWorker' in navigator && (location.protocol === 'https:' || new URLSearchParams(location.search).has('pwa'))) {
  const map = new URL('..', document.baseURI), url = new URL('sw.js', map), scope = location.pathname + '/' === map.pathname ? location.pathname : map.pathname;
  navigator.serviceWorker.register(url, { scope }).then(async (reg) => { for (const r of await navigator.serviceWorker.getRegistrations()) if (r.scope !== reg.scope && (r.active || r.waiting || r.installing)?.scriptURL === url.href) r.unregister(); }).catch(() => { /* the game works without it */ });
}
