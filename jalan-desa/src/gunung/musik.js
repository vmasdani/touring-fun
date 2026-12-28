// Music from YouTube while riding. It is YouTube's own embedded player (IFrame Player API). Nothing is fetched from YouTube before the rider has entered a link and asked for music.
// The rider sees no picture (user's wish, on every screen: it took too much of the view): only a bar with the title and three buttons, previous, play or pause, next. The player is in the page unseen (index.html, #yt iframe).
// The bar is there on every ride, also before any music (user's wish): then it is a small button "Musik" that shows the key, and K, D-pad down or a tap start the link kept from before, or open the music page when there is none.
// A title that does not fit the bar runs through it (judul).
// The link, the volume and the shuffle switch are kept in the browser (store).
import { tulis } from './bahasa.js';
const $ = (id) => document.getElementById(id);
// a link to a playlist or a video, or a bare id of one
export const parse = (s) => { s = String(s || '').trim(); let list = /[?&]list=([\w-]+)/.exec(s)?.[1], vid = /(?:[?&]v=|youtu\.be\/|\/embed\/|\/shorts\/|\/live\/)([\w-]{11})/.exec(s)?.[1]; if (!list && !vid) { if (/^(PL|UU|OL|FL)[\w-]{10,}$/.test(s)) list = s; else if (/^[\w-]{11}$/.test(s)) vid = s; } return list || vid ? { list, vid } : null; };
export class Musik {
  constructor({ store, toast, ask }) { this.store = store; this.toast = toast; this.ask = ask; /* ask(): opens the music page while riding */ const o = store.get('musik', {}); this.url = o.url || ''; this.vol = o.vol ?? 60; this.acak = !!o.acak; this.p = null; this.ready = false; this.on = false; this.bad = 0; this.q = null; this.ui(); }
  save() { this.store.set('musik', { url: this.url, vol: this.vol, acak: this.acak }); }
  say(t) { tulis($('mkStat'), t); }
  api() { return (this.wait ||= new Promise((res, rej) => { if (window.YT?.Player) return res(window.YT); const prev = window.onYouTubeIframeAPIReady; window.onYouTubeIframeAPIReady = () => { prev?.(); res(window.YT); }; const s = document.createElement('script'); s.src = 'https://www.youtube.com/iframe_api'; s.onerror = () => { this.wait = null; s.remove(); rej(new Error('offline')); }; document.head.append(s); })); }
  async play(url = this.url) {
    const q = parse(url); if (!q) { this.say('Tautan tidak dikenali. Tempel tautan playlist atau video YouTube.'); return false; } this.url = String(url).trim(); this.save(); this.say('Memuat…'); let YT; try { YT = await this.api(); } catch { this.say('YouTube tidak bisa dihubungi. Periksa sambungan internet.'); return false; }
    this.q = q; this.bad = 0; this.mixed = false; this.on = true; this.label();
    if (this.ready) { if (q.list) this.p.loadPlaylist({ list: q.list, listType: 'playlist' }); else this.p.loadVideoById(q.vid); return true; } if (this.p) return true; // the player is still being made: it starts by itself
    this.p = new YT.Player('ytp', { width: 200, height: 200, host: 'https://www.youtube-nocookie.com', ...(q.vid ? { videoId: q.vid } : {}), playerVars: { playsinline: 1, rel: 0, loop: 1, origin: location.origin, ...(q.list ? { listType: 'playlist', list: q.list } : { playlist: q.vid }) }, events: {
      onReady: (e) => { this.ready = true; e.target.setVolume(this.vol); const now = this.q; if (now !== q) { if (now.list) e.target.loadPlaylist({ list: now.list, listType: 'playlist' }); else e.target.loadVideoById(now.vid); } else e.target.playVideo(); },
      onStateChange: (e) => { const S = YT.PlayerState; if (e.data === S.PLAYING) { this.bad = 0; if (this.q.list && this.acak && !this.mixed) { this.mixed = true; this.p.setShuffle(true); } const t = this.p.getVideoData?.().title || ''; this.judul(t); this.say(t ? ['Memutar: {0}', t] : 'Memutar'); } else if (e.data === S.PAUSED) this.say('Jeda'); else if (e.data === S.ENDED && !this.q.list) this.p.playVideo(); this.label(); },
      onError: (e) => { if (this.q.list && ++this.bad < 6) { this.say('Satu video tidak bisa diputar di sini, lanjut ke berikutnya'); this.p.nextVideo(); } else this.say(e.data === 2 ? 'Tautan salah.' : 'Tidak bisa diputar di luar YouTube: pemiliknya melarang, atau playlist ini pribadi.'); } } }); return true;
  }
  // the title in the bar. One that is wider than the bar is written twice and slides by half its width without end, so the loop has no seam; the speed is the same for every length
  judul(t = this.t || '') { this.t = t; const b = $('ytT'), s = b.firstChild; b.classList.remove('gulir'); s.textContent = t; if (!t || s.offsetWidth <= b.clientWidth) return; s.textContent = `${t}   \u2022   ${t}   \u2022   `; b.style.setProperty('--d', (s.offsetWidth / 2 / 34).toFixed(1) + 's'); b.classList.add('gulir'); }
  playing() { const s = this.ready ? this.p.getPlayerState() : -1; return s === 1 || s === 3; }
  toggle() { if (!this.on) { if (this.url) this.play(); else this.ask(); return; } /* K, D-pad down or the button of the bar: with a link kept from before the music starts, without one the music page opens */ if (!this.ready) return; if (this.playing()) this.p.pauseVideo(); else this.p.playVideo(); }
  next() { if (this.ready && this.on && this.q.list) this.p.nextVideo(); }
  prev() { if (this.ready && this.on && this.q.list) this.p.previousVideo(); }
  stop() { if (this.ready) this.p.stopVideo(); this.on = false; this.judul(''); this.say('Musik mati'); this.label(); }
  setVol(v) { this.vol = Math.round(v); if (this.ready) this.p.setVolume(this.vol); this.save(); }
  label() { const stop = this.on && this.ready && !this.playing(); tulis($('mkJeda'), stop ? 'Lanjut' : 'Jeda'); $('yt').classList.toggle('jeda', stop || !this.on); $('yt').classList.toggle('diam', !this.on); /* diam: no music yet, the bar is a small button "Musik" with the play sign */ $('yt').classList.toggle('satu', !this.q?.list); tulis($('mkAcak'), this.acak ? 'Acak: nyala' : 'Acak: mati'); }
  open(on = true) { $('musik').classList.toggle('on', on); if (on) { $('mkUrl').value = this.url; $('mkVol').value = this.vol; this.label(); $('mkUrl').focus(); } else $('mkUrl').blur(); }
  ui() {
    $('musikBtn').onclick = () => this.open(); $('mkTutup').onclick = () => this.open(false); $('mkPutar').onclick = () => this.play($('mkUrl').value); $('mkUrl').onkeydown = (e) => { if (e.key === 'Enter') this.play($('mkUrl').value); };
    $('mkJeda').onclick = $('ytJeda').onclick = () => this.toggle(); $('mkNext').onclick = $('ytNext').onclick = () => this.next(); $('mkPrev').onclick = $('ytPrev').onclick = () => this.prev(); $('mkStop').onclick = () => this.stop(); for (const k of ['ytPrev', 'ytJeda', 'ytNext']) $(k).onmousedown = (e) => e.preventDefault(); /* a click must not take the keyboard away from the ride */ $('mkVol').oninput = (e) => this.setVol(+e.target.value);
    $('mkAcak').onclick = () => { this.acak = !this.acak; this.save(); if (this.ready && this.q?.list) this.p.setShuffle(this.acak); this.mixed = this.acak; this.label(); };
    addEventListener('keydown', (e) => { if (e.code === 'Escape' && $('musik').classList.contains('on')) { e.stopPropagation(); this.open(false); } }, true); addEventListener('resize', () => this.judul()); this.label(); // Escape closes this panel first, not the map behind it
  }
}
