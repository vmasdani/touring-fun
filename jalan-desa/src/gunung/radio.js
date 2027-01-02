// Internet radio and the game's classical playlist: the sound, the default stations and the directory. The page and the bar are in musik.js.
// Nothing is fetched from a station, the directory or the bucket before the rider asks for music or opens the tuner (the same promise as for YouTube).
// The streams are the stations' own, played by a plain <audio> from their servers; no logo or picture of a station is fetched.
import { KLASIK, LAGU } from './klasik.js';
// The default list, the only place to change it. n: name as the station writes it; g: genre (GENRE); c: country; b: kbps; u: stream, always the station's own address, not a numbered server; j: an Icecast status page that a browser may read, for the song title, with the end of the stream's path.
// The first one is what plays when the rider asks for music and has chosen nothing. Who says what about other players: CREDITS.md. Left out because their terms forbid it or ask for permission: see LARANG.
export const STASIUN = [
  { n: 'Radio Paradise: Mellow Mix', g: 'kalem', c: 'US', b: 64, u: 'https://stream.radioparadise.com/mellow-64' },
  { n: 'RRI Pro 2 Jakarta', g: 'indonesia', c: 'ID', b: 64, u: 'https://stream-node1.rri.co.id/streaming/25/9025/rrijakartapro2.mp3' },
  { n: 'Sunda Radio', g: 'indonesia', c: 'ID', b: 64, u: 'https://sundaradio.com/live/sundaradio', j: ['https://sundaradio.com/live/status-json.xsl', '/sundaradio'] },
  { n: 'Prambors FM', g: 'indonesia', c: 'ID', b: 0, u: 'https://stream.rcs.revma.com/h77wwp48kxcwv' },
  { n: 'Radio Paradise: Rock Mix', g: 'rock', c: 'US', b: 64, u: 'https://stream.radioparadise.com/rock-64' },
  { n: 'Radio Swiss Jazz', g: 'jazz', c: 'CH', b: 96, u: 'https://stream.srg-ssr.ch/srgssr/rsj/aac/96' },
  { n: 'Yumi Co. Radio', g: 'elektronik', c: 'FR', b: 64, u: 'https://yumicoradio.net/stream_aac64', j: ['https://yumicoradio.net/status-json.xsl', '/stream_aac64'] },
  { n: 'Radio Paradise: Global Mix', g: 'dunia', c: 'US', b: 64, u: 'https://stream.radioparadise.com/global-64' },
  { n: 'Ambient Sleeping Pill', g: 'kalem', c: 'US', b: 128, u: 'https://radio.stereoscenic.com/asp-s' },
  { n: 'Radio Swiss Classic', g: 'klasik', c: 'CH', b: 96, u: 'https://stream.srg-ssr.ch/srgssr/rsc_de/aac/96' },
];
export const GENRE = { kalem: 'Kalem', indonesia: 'Indonesia', rock: 'Rock', jazz: 'Jazz', klasik: 'Musik klasik', elektronik: 'Elektronik', dunia: 'Musik dunia' };
// the tuner's chips: [tag of the directory, text], and countries
export const TAG = [['pop', 'Pop'], ['rock', 'Rock'], ['jazz', 'Jazz'], ['lofi', 'Lo-fi'], ['chillout', 'Chillout'], ['dangdut', 'Dangdut'], ['electronic', 'Elektronik'], ['synthwave', 'Synthwave'], ['ambient', 'Ambient'], ['reggae', 'Reggae'], ['classical', 'Musik klasik'], ['80s', '80-an'], ['90s', '90-an'], ['k-pop', 'K-pop'], ['country', 'Country'], ['blues', 'Blues'], ['metal', 'Metal'], ['world music', 'Musik dunia']];
export const NEGARA = ['ID', 'MY', 'SG', 'JP', 'KR', 'PH', 'TH', 'IN', 'AU', 'NL', 'GB', 'US', 'FR', 'DE', 'BR'];
// Stations whose terms forbid embedding or the use in games: kept out of the tuner too. SomaFM (not for games), laut.fm ("Einbindung ... auf Webseiten Dritter ist nicht gestattet"), atomicradio and FluxFM (only with permission)
const LARANG = /(^|\.)(somafm\.com|laut\.fm|atomic\.radio|fluxfm\.de|radiosphere\.io)$/, tuan = (u) => { try { return new URL(u).hostname; } catch { return ''; } };
const TUNGGU = 9000 /* ms until a stream that does not start has failed */, CAP = 30;

// ---------- the directory (radio-browser.info: free, no key; it asks to pick a server from its list and to report a station that is played) ----------
let servers = null; const ambil = async (u, ms = 8000) => { const c = new AbortController(), t = setTimeout(() => c.abort(), ms); try { const r = await fetch(u, { signal: c.signal, referrerPolicy: 'no-referrer', credentials: 'omit' }); if (!r.ok) throw new Error(r.status); return await r.json(); } finally { clearTimeout(t); } };
async function daftarServer() { if (servers) return servers; let L = []; try { L = [...new Set((await ambil('https://all.api.radio-browser.info/json/servers', 5000)).map((s) => s.name))].filter((n) => /^[\w-]+\.api\.radio-browser\.info$/.test(n)); } catch { /* the known ones */ } if (!L.length) L = ['de1', 'fi1', 'at1'].map((n) => n + '.api.radio-browser.info'); for (let i = L.length - 1; i > 0; i--) { const k = Math.floor(Math.random() * (i + 1)); [L[i], L[k]] = [L[k], L[i]]; } return (servers = L); }
// q: { name } or { tag, tagExact } or { countrycode }. Only what a plain <audio> plays from a page on https: https, MP3 or AAC, no HLS; last check of the directory good; the most played first
export async function cari(q) {
  const p = new URLSearchParams({ hidebroken: 'true', is_https: 'true', order: 'clickcount', reverse: 'true', limit: '100', ...q }); let gagal;
  for (const s of (await daftarServer()).slice(0, 3)) try { return saring(await ambil(`https://${s}/json/stations/search?${p}`)); } catch (e) { gagal = e; }
  servers = null; throw gagal;
}
export function saring(L) {
  const ada = new Set(), out = []; for (const s of L) { const u = s.url_resolved || s.url || '', n = String(s.name || '').trim(); if (!n || s.lastcheckok !== 1 || s.hls || !/^https:/.test(u) || !/^(MP3|AAC\+?)$/.test(s.codec) || LARANG.test(tuan(u)) || LARANG.test(tuan(s.url)) || LARANG.test(tuan(s.homepage)) || ada.has(u) || ada.has(n)) continue; ada.add(u); ada.add(n); out.push({ n: n.slice(0, 80), g: String(s.tags || '').split(',')[0].trim().slice(0, 24), c: s.countrycode || '', b: +s.bitrate || 0, u, id: s.stationuuid }); if (out.length >= CAP) break; } return out;
}

// ---------- the sound ----------
// keadaan: '' nothing chosen, 'sambung' connecting, 'main', 'jeda', 'gagal', 'luring' no internet, 'ketuk' the browser wants a tap or a key first
export class Radio {
  constructor(kabar) { this.kabar = kabar; /* called after every change */ this.st = null; this.keadaan = ''; this.judul = ''; this.n = 0; this.vol = 60; this.klasik = KLASIK; this.kocok = false; this.urut = []; this.i = 0; this.a = null; }
  get daftarPutar() { return this.klasik ? { n: 'Daftar putar klasik', g: 'klasik', klasik: true, u: 'klasik' } : null; } // the game's own playlist, as an entry of the list; none while the bucket has no address
  get lagu() { return this.st?.klasik ? LAGU[this.urut[this.i]] : null; }
  jadi(k) { this.keadaan = k; this.kabar(); }
  lepas() { this.n++; clearTimeout(this.tT); clearTimeout(this.tJ); const a = this.a; this.a = null; if (a) { a.pause(); a.removeAttribute('src'); a.load(); } } // lets the connection go; what an old element still reports no longer counts (n)
  putar(st) { if (st.klasik && !this.st?.klasik) this.susun(); this.st = st; this.ulang = this.rusak = 0; this.mulai(); }
  susun(i = -1) { const L = LAGU.map((_, k) => k); if (this.kocok) for (let k = L.length - 1; k > 0; k--) { const r = Math.floor(Math.random() * (k + 1)); [L[k], L[r]] = [L[r], L[k]]; } if (this.kocok && i >= 0) { L.splice(L.indexOf(i), 1); L.unshift(i); } this.urut = L; this.i = this.kocok || i < 0 ? 0 : i; }
  setKocok(on) { const i = this.urut[this.i] ?? -1; this.kocok = on; if (this.st?.klasik) this.susun(i); } // the piece that plays goes on; the order after it changes
  mulai() {
    this.lepas(); this.judul = ''; this.sejak = 0; this.dari = performance.now(); if (navigator.onLine === false) return this.jadi('luring');
    const st = this.st, n = this.n, a = this.a = new Audio(), ini = (f) => (e) => { if (n === this.n) f(e); }; a.preload = 'none'; a.volume = this.keras; this.jadi('sambung'); const jaga = () => { clearTimeout(this.tT); this.tT = setTimeout(ini(() => this.putus()), TUNGGU); };
    a.onplaying = ini(() => { clearTimeout(this.tT); if (!this.sejak) { this.sejak = performance.now(); this.hitung(st); this.baca(); } this.rusak = 0; this.jadi('main'); });
    a.onwaiting = ini(() => { if (this.keadaan === 'main') { this.jadi('sambung'); jaga(); } }); a.onerror = ini(() => this.putus()); a.onended = ini(() => { if (st.klasik) this.geserLagu(1); else this.putus(); });
    a.onpause = ini(() => { if (this.keadaan === 'main' && !a.ended) this.jeda(); }); // paused by the phone: a call, the buttons of a headset
    jaga(); a.src = st.klasik ? this.klasik + this.lagu.f : st.u; a.play().catch(ini((e) => { if (e.name === 'NotAllowedError') { clearTimeout(this.tT); this.jadi('ketuk'); const lagi = () => { for (const k of ['pointerdown', 'keydown']) removeEventListener(k, lagi, true); if (n === this.n && this.keadaan === 'ketuk') this.mulai(); }; for (const k of ['pointerdown', 'keydown']) addEventListener(k, lagi, true); } else if (e.name !== 'AbortError') this.putus(); }));
  }
  // the sound broke off or never came. A station that had played for a while is called once more, then it is red; a file of the playlist gives way to the next one, three at most in a row. Never an endless loop
  putus() { const lama = this.sejak && performance.now() - this.sejak > 60000; this.lepas(); if (navigator.onLine === false) return this.jadi('luring'); if (this.st.klasik) { if (++this.rusak < 3) { this.i = (this.i + 1) % this.urut.length; return this.mulai(); } return this.jadi('gagal'); } if (lama) this.ulang = 0; if ((this.sejak || performance.now() - this.dari < 4000) && this.ulang++ < 1) return this.mulai(); this.jadi('gagal'); } // one more try, for a stream that broke off or was refused at once (RRI does that now and then); never after a silent timeout
  jeda() { if (!this.st) return; if (this.st.klasik && this.a && this.keadaan === 'main') { this.keadaan = 'jeda'; this.a.pause(); return this.kabar(); } this.lepas(); this.judul = ''; this.jadi('jeda'); } // a file waits where it is, a live stream is let go and comes back live
  lanjut() { if (this.st?.klasik && this.a && this.keadaan === 'jeda') { const n = this.n; this.a.play().catch(() => { if (n === this.n) this.putus(); }); return; } if (this.st) this.putar(this.st); }
  geserLagu(d) { this.i = (this.i + d + this.urut.length) % this.urut.length; if (this.i === 0 && d > 0 && this.kocok) this.susun(); this.mulai(); }
  get keras() { return Math.min(1, (this.vol / 100) * (this.lagu?.v || 1)); } // pieces of the playlist are evened out
  setVol(v) { this.vol = v; if (this.a) this.a.volume = this.keras; }
  get jalan() { return this.keadaan === 'main' || this.keadaan === 'sambung' || this.keadaan === 'ketuk'; }
  hitung(st) { if (st.id) daftarServer().then((S) => fetch(`https://${S[0]}/json/url/${encodeURIComponent(st.id)}`, { referrerPolicy: 'no-referrer', credentials: 'omit' })).catch(() => {}); } // the directory asks for it; only for a station that came from it
  // the song title, every 45 seconds and only while the page is seen; a station without an open status page shows its name
  async baca() { const st = this.st, n = this.n; if (!st.j) return; if (!document.hidden) try { const s = [].concat((await ambil(st.j[0], 6000)).icestats.source).find((x) => String(x.listenurl).endsWith(st.j[1])), t = s ? [s.artist, s.title].filter(Boolean).join(' - ') : ''; if (n !== this.n) return; const d = new DOMParser().parseFromString(t, 'text/html').body.textContent.trim().slice(0, 140); if (d !== this.judul) { this.judul = d; this.kabar(); } } catch { /* no title */ } if (n === this.n) this.tJ = setTimeout(() => { if (n === this.n) this.baca(); }, 45000); }
}
