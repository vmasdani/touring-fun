import { roads } from './world/roads.js';
import { ISLANDS, TOWNS, PLACES, MAP_BOUNDS } from './world/map.js';
import { stops } from './world/stops.js';
import { landmarks } from './world/landmarks.js';
import { piers } from './world/ferry.js';
import { parseUrl } from './radio.js';

const $ = (id) => document.getElementById(id);

export class UI {
  constructor() {
    this.el = { kmh: $('kmh'), gear: $('gear'), bike: $('bikeName'), clock: $('clock'), weather: $('weather'), road: $('roadName'), prompt: $('prompt'), station: $('station'), banner: $('banner'), toastEl: $('toast'), fps: $('fps') };
    this.mm = $('minimap').getContext('2d');
    this.stTimer = 0; this.bnTimer = 0; this.toastTimer = 0;
    this.lastPrompt = null;
  }
  showHud(v) { $('hud').classList.toggle('hidden', !v); }
  loading(p, msg) { $('loadbar').firstElementChild.style.width = Math.round(p * 100) + '%'; if (msg) $('loadmsg').textContent = msg; }
  ready() { $('loadmsg').style.display = 'none'; $('loadbar').style.display = 'none'; $('pressKey').style.display = 'block'; }
  hideStart() { $('start').classList.remove('show'); }
  speed(kmh, gear, bike) {
    const s = String(Math.round(kmh));
    if (this.el.kmh.textContent !== s) this.el.kmh.textContent = s;
    const g = gear === 0 ? 'CVT' : gear ? 'G' + gear : '';
    if (this.el.gear.textContent !== g) this.el.gear.textContent = g;
    if (this.el.bike.textContent !== bike) this.el.bike.textContent = bike;
  }
  clock(t, w) {
    if (this.el.clock.textContent !== t) this.el.clock.textContent = t;
    if (this.el.weather.textContent !== w) this.el.weather.textContent = w;
  }
  roadName(n) { if (this.el.road.textContent !== n) this.el.road.textContent = n; }
  prompt(html) {
    if (html === this.lastPrompt) return;
    this.lastPrompt = html;
    if (!html) { this.el.prompt.style.display = 'none'; return; }
    this.el.prompt.innerHTML = html; this.el.prompt.style.display = 'block';
  }
  stationPopup(name, sub) {
    this.el.station.querySelector('.name').textContent = name;
    this.el.station.querySelector('.sub').textContent = sub || '';
    this.el.station.classList.add('show');
    this.stTimer = 2.6;
  }
  banner(name, small = 'Selamat datang di') {
    this.el.banner.querySelector('.small').textContent = small;
    this.el.banner.querySelector('.big').textContent = name;
    this.el.banner.classList.add('show');
    this.bnTimer = 4;
  }
  toast(t) { this.el.toastEl.textContent = t; this.el.toastEl.classList.add('show'); this.toastTimer = 2.2; }
  tick(dt) {
    if (this.stTimer > 0 && (this.stTimer -= dt) <= 0) this.el.station.classList.remove('show');
    if (this.bnTimer > 0 && (this.bnTimer -= dt) <= 0) this.el.banner.classList.remove('show');
    if (this.toastTimer > 0 && (this.toastTimer -= dt) <= 0) this.el.toastEl.classList.remove('show');
  }
  fps(v, show) { this.el.fps.style.display = show ? 'block' : 'none'; if (show) this.el.fps.textContent = v + ' fps'; }

  // ---------- minimap ----------
  minimap(px, pz, yaw, traffic) {
    const g = this.mm, W = 200, R = 100, S = 0.28; // px per m
    g.save();
    g.clearRect(0, 0, W, W);
    g.beginPath(); g.arc(R, R, R, 0, Math.PI * 2); g.clip();
    g.fillStyle = '#1d5d78'; g.fillRect(0, 0, W, W);
    g.translate(R, R + 25);
    g.rotate(yaw + Math.PI);
    g.scale(S, S);
    g.translate(-px, -pz);
    // land
    g.fillStyle = '#4f7a3a';
    for (const isl of ISLANDS) {
      g.beginPath();
      isl.pts.forEach(([x, z], i) => (i ? g.lineTo(x, z) : g.moveTo(x, z)));
      g.closePath(); g.fill();
    }
    // towns
    g.fillStyle = 'rgba(200,190,160,.35)';
    for (const t of TOWNS) { if (Math.abs(t.x - px) < 1200 && Math.abs(t.z - pz) < 1200) { g.beginPath(); g.arc(t.x, t.z, t.r, 0, Math.PI * 2); g.fill(); } }
    // roads
    const lim = 700;
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (const pass of [0, 1]) {
      g.strokeStyle = pass ? (this.mmRoadCol || '#e8e2d0') : '#222';
      g.lineWidth = pass ? 9 : 15;
      for (const r of roads) {
        let drawing = false;
        g.beginPath();
        for (let i = 0; i < r.n; i += 4) {
          const x = r.x[i], z = r.z[i];
          const inside = Math.abs(x - px) < lim && Math.abs(z - pz) < lim;
          if (inside) { if (drawing) g.lineTo(x, z); else { g.moveTo(x, z); drawing = true; } }
          else if (drawing) { g.lineTo(x, z); drawing = false; }
          if (!inside) i += 12;
        }
        if (r.closed && drawing) g.lineTo(r.x[0], r.z[0]);
        g.stroke();
      }
    }
    // stops / landmarks / piers
    const dot = (x, z, c, rad = 14) => { if (Math.abs(x - px) > lim || Math.abs(z - pz) > lim) return; g.fillStyle = c; g.beginPath(); g.arc(x, z, rad, 0, Math.PI * 2); g.fill(); };
    for (const s of stops) dot(s.x, s.z, s.kind === 'warung' ? '#f39c12' : s.kind === 'spbu' ? '#e74c3c' : '#3498db');
    for (const l of landmarks) dot(l.x, l.z, '#ffd23a', 22);
    for (const p of piers) dot(p.x, p.z, '#9b59b6', 20);
    if (traffic) for (const v of traffic.list) dot(v.x, v.z, 'rgba(255,255,255,.7)', 7);
    g.restore();
    // player arrow (pulsing)
    const ph = (performance.now() / 1000 % 1.2) / 1.2;
    g.strokeStyle = `rgba(255,204,51,${1 - ph})`; g.lineWidth = 3;
    g.beginPath(); g.arc(R, R + 25, 8 + ph * 16, 0, Math.PI * 2); g.stroke();
    g.fillStyle = '#ffcc33'; g.strokeStyle = '#000'; g.lineWidth = 2.5;
    g.beginPath(); g.moveTo(R, R + 25 - 15); g.lineTo(R + 11, R + 25 + 11); g.lineTo(R, R + 25 + 5); g.lineTo(R - 11, R + 25 + 11); g.closePath(); g.fill(); g.stroke();
    g.strokeStyle = 'rgba(255,255,255,.4)'; g.lineWidth = 3; g.beginPath(); g.arc(R, R, R - 2, 0, Math.PI * 2); g.stroke();
    // north marker
    g.fillStyle = '#fff'; g.font = 'bold 13px sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('N', R - Math.sin(yaw) * 86, R + Math.cos(yaw) * 86);
  }

  // ---------- big map ----------
  drawBigMap(px, pz, yaw = 0) {
    const c = $('bigmap'), g = c.getContext('2d');
    const B = MAP_BOUNDS;
    const sx = c.width / (B.x1 - B.x0), sz = c.height / (B.z1 - B.z0);
    const s = Math.min(sx, sz);
    const ox = (c.width - (B.x1 - B.x0) * s) / 2, oz = (c.height - (B.z1 - B.z0) * s) / 2;
    this.bigMapTf = { s, ox, oz, B };
    const T = (x, z) => [ox + (x - B.x0) * s, oz + (z - B.z0) * s];
    g.fillStyle = '#0f3a4f'; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = '#4c7638';
    for (const isl of ISLANDS) { g.beginPath(); isl.pts.forEach(([x, z], i) => { const [a, b] = T(x, z); i ? g.lineTo(a, b) : g.moveTo(a, b); }); g.closePath(); g.fill(); }
    g.strokeStyle = '#efe6cc'; g.lineWidth = 3;
    for (const r of roads) { g.beginPath(); for (let i = 0; i < r.n; i += 8) { const [a, b] = T(r.x[i], r.z[i]); i ? g.lineTo(a, b) : g.moveTo(a, b); } if (r.closed) { const [a, b] = T(r.x[0], r.z[0]); g.lineTo(a, b); } g.stroke(); }
    g.font = '15px sans-serif'; g.textAlign = 'center';
    for (const t of TOWNS) { const [a, b] = T(t.x, t.z); g.fillStyle = '#fff'; g.beginPath(); g.arc(a, b, 4, 0, 7); g.fill(); g.fillText(t.name, a, b - 8); }
    g.fillStyle = '#ffd23a';
    for (const l of landmarks) { const [a, b] = T(l.x, l.z); g.beginPath(); g.arc(a, b, 5, 0, 7); g.fill(); }
    g.fillStyle = '#d6b3ff';
    for (const p of piers) { const [a, b] = T(p.x, p.z); g.fillRect(a - 4, b - 4, 8, 8); }
    // player: pulsing ring + heading arrow (blinks)
    const [a, b] = T(px, pz);
    const t = performance.now() / 1000;
    const ph = (t % 1.2) / 1.2;
    g.strokeStyle = `rgba(255,60,60,${1 - ph})`; g.lineWidth = 4;
    g.beginPath(); g.arc(a, b, 10 + ph * 40, 0, 7); g.stroke();
    const on = Math.sin(t * 7) > -0.3;
    g.save();
    g.translate(a, b);
    g.rotate(Math.atan2(Math.cos(yaw), Math.sin(yaw)) ); // heading in canvas space
    g.fillStyle = on ? '#ff3b3b' : '#ffffff'; g.strokeStyle = on ? '#ffffff' : '#ff3b3b'; g.lineWidth = 3;
    g.beginPath(); g.moveTo(22, 0); g.lineTo(-12, 13); g.lineTo(-5, 0); g.lineTo(-12, -13); g.closePath(); g.fill(); g.stroke();
    g.restore();
    g.font = 'bold 18px sans-serif'; g.fillStyle = '#fff'; g.strokeStyle = '#000'; g.lineWidth = 4; g.textAlign = 'center';
    g.strokeText('YOU', a, b - 30); g.fillText('YOU', a, b - 30);
  }
  bigMapToWorld(e) {
    const c = $('bigmap'); const rect = c.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * c.width, y = ((e.clientY - rect.top) / rect.height) * c.height;
    const { s, ox, oz, B } = this.bigMapTf;
    return [B.x0 + (x - ox) / s, B.z0 + (y - oz) / s];
  }
  buildPlaces(onPick) {
    const el = $('places'); el.innerHTML = '';
    const list = [
      ...landmarks.map((l) => ({ name: l.name, x: l.x, z: l.z })),
      ...PLACES.filter((p) => !p.town).map((p) => ({ name: p.name, x: p.x, z: p.z })),
      ...TOWNS.map((t) => ({ name: t.name, x: t.x, z: t.z })),
    ];
    const seen = new Set();
    for (const p of list) {
      if (seen.has(p.name)) continue; seen.add(p.name);
      const b = document.createElement('button'); b.className = 'btn'; b.textContent = p.name;
      b.onclick = () => onPick(p.x, p.z);
      el.appendChild(b);
    }
  }
  buildStations(radio) {
    const el = $('stations'); el.innerHTML = '';
    radio.stations.forEach((s, i) => {
      const row = document.createElement('div'); row.className = 'st';
      row.innerHTML = `<span>${i + 1}</span><input type="text" data-k="name" value=""><input type="text" data-k="url" placeholder="https://www.youtube.com/playlist?list=...  or  https://open.spotify.com/playlist/..."><span class="tag"></span>`;
      const [n, u] = row.querySelectorAll('input');
      n.value = s.name; u.value = s.url;
      const tag = row.querySelector('.tag');
      const upd = () => { const p = parseUrl(u.value); tag.textContent = !u.value ? '' : p ? (p.type === 'spotify' ? 'Spotify' : 'YouTube') : '❌ invalid'; };
      u.oninput = upd; upd();
      el.appendChild(row);
    });
  }
  readStations() {
    return [...$('stations').querySelectorAll('.st')].map((row) => {
      const [n, u] = row.querySelectorAll('input');
      return { name: n.value.trim() || 'Station', url: u.value.trim() };
    });
  }
  async rest(stop, wait) {
    $('restTitle').textContent = stop.rest;
    const items = [...stop.items].sort(() => Math.random() - 0.5).slice(0, 3);
    $('restItems').textContent = items.join(' · ');
    $('rest').classList.add('show');
    await wait();
    $('rest').classList.remove('show');
  }
  fade(on) { $('fade').classList.toggle('on', on); return new Promise((r) => setTimeout(r, 650)); }
}
