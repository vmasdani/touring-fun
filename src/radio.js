// GTA-style radio: YouTube playlists/videos (IFrame API) or Spotify embeds.
const LS_KEY = 'touringfun.stations.v1';
const DEFAULT_NAMES = ['Pantura FM', 'Dangdut Pesisir', 'Kopi Senja FM', 'Rock Tanjakan', 'Lo-Fi Kabut', 'Koplo Malam', 'Jazz Pantai', 'Retro 90an'];

export function parseUrl(url) {
  url = (url || '').trim();
  if (!url) return null;
  let u;
  try { u = new URL(url); } catch { return null; }
  const host = u.hostname.replace(/^www\.|^m\.|^music\./, '');
  if (host === 'youtube.com' || host === 'youtu.be' || host === 'youtube-nocookie.com') {
    const list = u.searchParams.get('list');
    let v = u.searchParams.get('v');
    if (host === 'youtu.be') v = u.pathname.slice(1);
    if (!v && u.pathname.startsWith('/embed/')) v = u.pathname.split('/')[2];
    if (!v && u.pathname.startsWith('/live/')) v = u.pathname.split('/')[2];
    if (list) return { type: 'yt-list', list, v };
    if (v) return { type: 'yt-video', v };
    return null;
  }
  if (host === 'open.spotify.com') {
    const parts = u.pathname.split('/').filter(Boolean).filter((p) => !p.startsWith('intl-'));
    const kinds = ['playlist', 'album', 'track', 'artist', 'show', 'episode'];
    if (parts.length >= 2 && kinds.includes(parts[0])) return { type: 'spotify', kind: parts[0], id: parts[1] };
    return null;
  }
  return null;
}

export class Radio {
  constructor(ui) {
    this.ui = ui;
    this.stations = this.load();
    this.index = -1; // -1 = off
    this.player = null;
    this.ytReady = false;
    this.volume = 70;
    this.pendingFirstPlay = false;
    this.spotifyBox = document.getElementById('spotify');
  }
  load() {
    try {
      const s = JSON.parse(localStorage.getItem(LS_KEY));
      if (Array.isArray(s) && s.length) return s.slice(0, 8).map((x) => ({ name: String(x.name || ''), url: String(x.url || '') }));
    } catch { /* ignore */ }
    return DEFAULT_NAMES.map((name) => ({ name, url: '' }));
  }
  save() { localStorage.setItem(LS_KEY, JSON.stringify(this.stations)); }
  playable() { return this.stations.map((s, i) => ({ s, i, p: parseUrl(s.url) })).filter((x) => x.p); }
  loadYT() {
    if (this.ytLoading) return this.ytLoading;
    this.ytLoading = new Promise((resolve) => {
      window.onYouTubeIframeAPIReady = () => {
        this.player = new YT.Player('yt-player', {
          width: 200, height: 200,
          playerVars: { autoplay: 1, controls: 0, disablekb: 1, playsinline: 1, origin: location.origin },
          events: {
            onReady: () => { this.ytReady = true; this.player.setVolume(this.volume); resolve(); },
            onStateChange: (e) => this.onState(e),
            onError: () => { try { this.player.nextVideo(); } catch { /* ignore */ } },
          },
        });
      };
      const s = document.createElement('script');
      s.src = 'https://www.youtube.com/iframe_api';
      document.head.appendChild(s);
    });
    return this.ytLoading;
  }
  onState(e) {
    if (e.data === 1 && this.pendingFirstPlay) { // PLAYING
      try {
        if (this.curType === 'yt-list' && !this.shuffled) {
          this.shuffled = true;
          this.player.setShuffle(true); this.player.setLoop(true);
          this.player.nextVideo(); // jump to a random track
          return;
        }
        this.pendingFirstPlay = false;
        const d = this.player.getDuration();
        if (d > 120) this.player.seekTo(Math.random() * d * 0.6, true); // tune in mid-song, GTA style
      } catch { /* ignore */ }
    }
    if (e.data === 0 && this.curType === 'yt-video') { try { this.player.seekTo(0); this.player.playVideo(); } catch { /* ignore */ } }
  }
  stopAll() {
    if (this.player && this.ytReady) { try { this.player.stopVideo(); } catch { /* ignore */ } }
    this.spotifyBox.innerHTML = '';
    this.spotifyBox.style.display = 'none';
  }
  async tune(i) {
    this.index = i;
    this.stopAll();
    if (i < 0) { this.ui.stationPopup('Radio Off', ''); return; }
    const st = this.stations[i];
    const p = parseUrl(st.url);
    if (!p) { this.ui.stationPopup(st.name, 'empty: add a link in Menu > Radio'); return; }
    this.curType = p.type;
    if (p.type === 'spotify') {
      this.ui.stationPopup(st.name, 'Spotify: press ▶ in the small player');
      const f = document.createElement('iframe');
      f.src = `https://open.spotify.com/embed/${p.kind}/${p.id}?utm_source=generator&theme=0`;
      f.width = '300'; f.height = '80'; f.allow = 'autoplay; clipboard-write; encrypted-media; fullscreen; picture-in-picture';
      f.style.border = '0'; f.style.borderRadius = '12px';
      this.spotifyBox.appendChild(f);
      this.spotifyBox.style.display = 'block';
      return;
    }
    this.ui.stationPopup(st.name, 'YouTube');
    await this.loadYT();
    if (this.index !== i) return;
    this.pendingFirstPlay = true;
    this.shuffled = false;
    if (p.type === 'yt-list') this.player.loadPlaylist({ list: p.list, listType: 'playlist', index: 0 });
    else this.player.loadVideoById(p.v);
    this.player.setVolume(this.volume);
  }
  step(dir) {
    const list = this.playable();
    if (!list.length) {
      this.ui.stationPopup('No stations yet', 'Esc > Radio: paste a YouTube or Spotify link');
      return;
    }
    const order = [-1, ...list.map((x) => x.i)];
    let k = order.indexOf(this.index);
    if (k < 0) k = 0;
    k = (k + dir + order.length) % order.length;
    this.tune(order[k]);
  }
  setVolume(v) { this.volume = v; if (this.player && this.ytReady) this.player.setVolume(v); }
  pause(p) {
    if (!this.player || !this.ytReady || this.index < 0) return;
    try { if (p) this.player.pauseVideo(); else this.player.playVideo(); } catch { /* ignore */ }
  }
  get name() { return this.index < 0 ? 'Radio Off' : this.stations[this.index].name; }
}
