// Sky, light, road surface, terrain and roadside scenery. The route is streamed in chunks.
import * as THREE from 'three';
import { RGBELoader } from 'three/addons/loaders/RGBELoader.js';
import { SECTIONS, FINISH, RIVER, SHOULDER, section, halfWidth, four, ground, pos, head, elev, curv, grade, rng, noise, smooth } from './road.js';
import { VegList, loadVeg, vegU } from './veg.js';
import { CLOUDS, aces, uCl, clouds, drift, hazeSun } from './awan.js';
import { initProps, Props } from './props.js';
import { H } from './gunung/hemat.js';
import { atlas } from './gunung/tekstur.js';

const CH = 120, TEX = '../assets/textures/';
export const ZEBRA = [330, 3040, 4520, 6860];
export const shared = { uWet: { value: 0 }, uRain: { value: 0 }, uZeb: { value: ZEBRA }, uTime: vegU.uTime }; // uRain: how hard it rains right now (uWet stays after the rain)
const loader = new THREE.TextureLoader();
export async function tex(n, srgb = true) {
  const t = await loader.loadAsync(TEX + n + '.jpg'); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t;
}

export const WEATHER = {
  kabut: { hdr: 'mendung', sun: 0.4, fog: 0.0036, exp: 1.3, wet: 0.25, lamp: 0.7, night: 0, mist: 0.45 },
  mendung: { hdr: 'mendung', sun: 0.55, fog: 0.0021, exp: 1.22, wet: 0.0, lamp: 0.35, night: 0 },
  cerah: { hdr: 'cerah', sun: 2.6, fog: 0.0012, exp: 1.08, wet: 0, lamp: 0.2, night: 0 },
  senja: { hdr: 'senja', sun: 0.5, fog: 0.0023, exp: 0.62, wet: 0.75, lamp: 1, night: 0.8 },
};

export class World {
  constructor(scene, renderer) {
    this.scene = scene; this.r = renderer; this.chunks = new Map(); this.queue = []; this.ahead = 7; this.statics = [];
    this.sun = new THREE.DirectionalLight(0xffffff, 1); this.sun.castShadow = true; this.sun.shadow.mapSize.set(H.bayangan || 2048, H.bayangan || 2048);
    const c = this.sun.shadow.camera; c.left = -32; c.right = 32; c.top = 46; c.bottom = -32; c.near = 1; c.far = 220; this.sun.shadow.bias = -0.0006; this.sun.shadow.normalBias = 0.05; this.sun.shadow.radius = 5;
    scene.add(this.sun, this.sun.target); this.sunDir = new THREE.Vector3(0.4, 0.8, 0.3); scene.fog = new THREE.FogExp2(0xffffff, 0.002);
  }
  async load(tick) {
    const names = ['asphalt_02_diff', 'leafy_grass_diff', 'forest_ground_04_diff', 'farm_soil_diff', 'concrete_floor_worn_001_diff', 'dry_ground_rocks_diff'];
    const [as, gr, fo, so, co, dr, an, wn] = await Promise.all([...names.map((n) => tex(n)), tex('asphalt_02_nor', false), tex('waternormals', false)]);
    tick(); await Promise.all([loadVeg('assets/'), initProps(TEX)]); tick();
    this.roadMat = roadMaterial(as, an, co, dr); this.groundMat = groundMaterial(gr, fo, so, dr);
    this.water = new THREE.MeshStandardMaterial({ color: 0x5d6a48, roughness: 0.12, metalness: 0, normalMap: wn, normalScale: new THREE.Vector2(0.35, 0.35) });
    wn.repeat.set(14, 5); this.addMountains();
  }
  async setWeather(key) {
    const w = (this.weather = WEATHER[key]); const t = await new RGBELoader().loadAsync('assets/sky/' + w.hdr + '.hdr');
    const d = t.image.data, W = t.image.width, H = t.image.height, F = THREE.DataUtils.fromHalfFloat;
    if (key === 'senja') { // warm afterglow above the horizon, centred on the brightest part of the sky
      let m = 0, mx = 0; const y = Math.floor(H * 0.47); for (let x = 0; x < W; x += 4) { const v = F(d[(y * W + x) * 4]); if (v > m) { m = v; mx = x; } } const T = THREE.DataUtils.toHalfFloat;
      for (let y = Math.floor(H * 0.2); y < H * 0.56; y++) { const el = Math.max(0, 0.5 - y / H) * 180, q = Math.exp(-el / 17); for (let x = 0; x < W; x++) { const az = 0.5 + 0.5 * Math.cos(((x - mx) / W) * 2 * Math.PI), k = q * (0.35 + 0.65 * az * az), i = (y * W + x) * 4; d[i] = T(F(d[i]) * (1 + 1.1 * k)); d[i + 1] = T(F(d[i + 1]) * (1 - 0.08 * k)); d[i + 2] = T(F(d[i + 2]) * (1 - 0.62 * k)); } }
    }
    w.paint?.(d, W, H);
    let sum = [0, 0, 0], ws = 0, best = 0, bx = 0, by = 0; const hz = [0, 0, 0]; let hn = 0;
    for (let y = 0; y < H / 2; y += 4) { const th = ((y + 0.5) / H) * Math.PI, wt = Math.sin(th) * Math.cos(th); for (let x = 0; x < W; x += 4) { const i = (y * W + x) * 4, r = F(d[i]), g = F(d[i + 1]), b = F(d[i + 2]), l = r + g + b; if (l > best) { best = l; bx = x; by = y; } const k = Math.min(1, 24 / Math.max(l, 0.001)); sum[0] += r * wt * k; sum[1] += g * wt * k; sum[2] += b * wt * k; ws += wt; } }
    for (let y = Math.floor(H * 0.462); y < H * 0.492; y += 3) for (let x = 0; x < W; x += 8) { const i = (y * W + x) * 4; hz[0] += F(d[i]); hz[1] += F(d[i + 1]); hz[2] += F(d[i + 2]); hn++; }
    const avg = sum.map((v) => v / ws), L = (avg[0] + avg[1] + avg[2]) / 3, cap = THREE.DataUtils.toHalfFloat(L * 9);
    for (let i = 0; i < d.length; i++) if (d[i] > cap && (i & 3) !== 3) d[i] = cap; // the directional light supplies the sun
    t.mapping = THREE.EquirectangularReflectionMapping; t.needsUpdate = true;
    const pm = new THREE.PMREMGenerator(this.r), env = pm.fromEquirectangular(t).texture; pm.dispose(); this.scene.environment?.dispose?.(); this.scene.background?.dispose?.();
    this.scene.environment = env; this.scene.background = t; this.r.toneMappingExposure = (0.62 * w.exp) / L;
    // Turn the sky so that the sun stays ahead and to the side of the general driving direction.
    const u = (bx / W) * 2 * Math.PI - Math.PI, want = key === 'senja' ? 0.35 : 2.2, el = Math.max(0.28, Math.PI / 2 - (by / H) * Math.PI);
    const cur = Math.atan2(Math.cos(u), Math.sin(u)), rot = want - cur; this.scene.backgroundRotation.set(0, rot, 0); this.scene.environmentRotation.set(0, rot, 0);
    this.sunDir.set(Math.sin(want) * Math.cos(el), Math.sin(el), Math.cos(want) * Math.cos(el)).normalize();
    const sc = w.sc || key === 'senja' ? w.sc || [1, 0.55, 0.3] : key === 'cerah' ? [1, 0.93, 0.8] : [1, 1, 1]; this.sun.color.setRGB(...sc); this.sun.intensity = w.sun * L * 1.6;
    const fog = w.haze ? w.haze.map((v) => v * L) : hz.map((v) => (v / hn) * 0.92); /* haze: fixed fog colour, relative to the mean light of the sky */ this.skyInfo = { L, avg, hz: hz.map((v) => v / hn) }; this.scene.fog.color.setRGB(...fog); (this.fogS ||= new THREE.Color()).setRGB(...aces(fog, this.r.toneMappingExposure)); this.scene.fog.color.getRGB = (o, k) => this.fogS.getRGB(o, k); /* materials take the fog colour with getRGB and mix it in after tone mapping, so they must get it tone mapped; otherwise far land is brighter than the sky behind it. The colour itself stays as it is for others, such as smoke */ this.scene.fog.density = w.fog; vegU.uFogC.value.setRGB(...fog); { const c = this.fogS.getRGB({}, THREE.SRGBColorSpace); vegU.uFogS.value.set(c.r, c.g, c.b); } vegU.uFogD.value = w.fog;
    vegU.uLight.value.setRGB(...avg.map((v, i) => v * 1.25 + this.sun.intensity * sc[i] * 0.22)); vegU.uSunC.value.setRGB(...sc.map((v) => v * this.sun.intensity * 0.22 * (key === 'senja' ? 1.9 : 1))); vegU.uAmb.value.setRGB(...avg.map((v) => v * 1.25)); vegU.uSun.value.copy(this.sunDir); hazeSun(vegU.uHz.value, sc, this.sun.intensity, this.r.toneMappingExposure); uCl.value.z = CLOUDS[key] || 0; shared.uWet.value = w.wet; this.mt.uniforms.uK.value = w.mist ?? 1; this.mt.uniforms.uL.value.setRGB(...avg);
  }
  addMountains() {
    const W = 4096, H = 512, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
    const ridge = (depth, base, amp, f, seed, cone) => {
      g.fillStyle = `rgb(${depth},0,0)`; g.beginPath(); g.moveTo(0, H); for (let x = 0; x <= W; x += 4) { const a = (x / W) * f, n = (k, o) => { const p = a * k, q = noise(p + o, seed), e = noise(p - f * k + o, seed), t = x / W; return q * (1 - t) + e * t; }; let y = base + amp * (n(1, 0) * 0.62 + n(3, 9) * 0.26 + n(11, 4) * 0.12); for (const [cx, ch, cw] of cone) { const u = Math.abs(x - cx) / cw; y = Math.max(y, ch * Math.pow(Math.max(0, 1 - u), 1.55) + (n(9, 2) - 0.5) * 46 + (n(37, 5) - 0.5) * 14); } g.lineTo(x, H - y); } g.lineTo(W, H); g.fill();
    };
    ridge(70, 60, 50, 7, 3, [[W * 0.5 + 150, 330, 900], [W * 0.5 + 420, 300, 700], [W * 0.5 - 520, 260, 620], [W * 0.5 - 760, 215, 500]]); ridge(125, 40, 95, 11, 8, []); ridge(190, 20, 70, 17, 15, []);
    const t = new THREE.CanvasTexture(atlas(c)); t.wrapS = THREE.RepeatWrapping;
    this.mt = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, fog: false, uniforms: { t: { value: t }, uF: vegU.uFogC, uL: { value: new THREE.Color() }, uK: { value: 1 } },
      vertexShader: 'varying vec2 u; void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
      fragmentShader: `uniform sampler2D t; uniform vec3 uF,uL; uniform float uK; varying vec2 u; void main(){ vec4 q=texture2D(t,vec2(u.x,u.y)); vec3 m=mix(vec3(.13,.24,.33),vec3(.10,.2,.15),smoothstep(.25,.75,q.r))*uL; float k=mix(.62,.8,q.r)*smoothstep(-.05,.42,u.y+.02)*uK; gl_FragColor=vec4(mix(uF,m,k),q.a);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` });
    // u = 0.5 of a cylinder opens toward -z, so rotate it to face the driving direction
    const m = new THREE.Mesh(new THREE.CylinderGeometry(1500, 1500, 420, 64, 1, true).translate(0, 150, 0), this.mt); m.rotation.y = Math.PI; m.scale.x = -1; this.mt.side = THREE.DoubleSide; m.renderOrder = -1; m.frustumCulled = false; this.mount = m; this.scene.add(m);
  }
  update(s, cam, dt) {
    this.tickTime(dt); this.water.normalMap.offset.x += dt * 0.012; this.mount.position.set(cam.x, cam.y - 22, cam.z);
    const c0 = Math.floor(s / CH) - 1; for (const [k, c] of this.chunks) if (k < c0 || k > c0 + this.ahead + 3) { this.dispose(c); this.chunks.delete(k); this.dirty = true; }
    for (let k = c0; k <= c0 + this.ahead + 1; k++) if (!this.chunks.has(k)) { this.chunks.set(k, this.build(k)); this.dirty = true; if (!this.sync) break; }
    if (this.dirty) { this.statics = [...this.chunks.values()].flatMap((c) => c.items); this.dirty = false; }
  }
  tickTime(dt) { vegU.uTime.value += dt; drift(dt); }
  prewarm(s, cam) { this.sync = true; this.update(s, cam, 0); this.sync = false; }
  aimSun(p) { const q = 64 / 1024; const x = Math.round(p.x / q) * q, z = Math.round(p.z / q) * q; this.sun.target.position.set(x, p.y, z); this.sun.position.copy(this.sunDir).multiplyScalar(100).add(this.sun.target.position); }
  dispose(c) { for (const o of c.objs) { this.scene.remove(o); o.geometry.dispose(); } }

  build(k) {
    const s0 = k * CH, r = rng(k + 77), objs = [], items = [];
    const rm = new THREE.Mesh(roadGeo(s0), this.roadMat); rm.receiveShadow = true; objs.push(rm); const gm = new THREE.Mesh(groundGeo(s0), this.groundMat); gm.receiveShadow = true; objs.push(gm);
    const veg = new VegList(), P = new Props();
    const put = (kind, s, d, h, t) => veg.add(kind, pos(s, d, ground(s, d)), h, r, t);
    const river = (s, d = 0, m = 34) => Math.abs(s - RIVER - d * 0.12) < m;
    const pick = (a) => a[Math.floor(r() * a.length)];
    const type = (s) => section(s).type;
    const face = (s, d, off = 0) => P.at(pos(s, d, ground(s, d) + off), head(s) + (d > 0 ? 1 : -1) * Math.PI / 2);
    const occupied = [[], []]; const free = (s, d, m) => !occupied[d > 0 ? 1 : 0].some(([a, b, e]) => s > a - m && s < b + m && Math.abs(d) < e);
    // buildings
    for (const side of [-1, 1]) for (let s = s0 + 4 + r() * 6; s < s0 + CH - 6;) {
      const ty = type(s), e = halfWidth(s) + SHOULDER, occ = occupied[side > 0 ? 1 : 0]; if (river(s, 0, 50) || s > FINISH + 160) { s += 14; continue; }
      if (ty === 'desa') {
        if (r() < 0.3) { const w = 3.6 + r() * 1.6; face(s, side * (e + 3.0)).stall(Math.floor(r() * 60), w); items.push(stat('lampu', s, side * (e + 3), side)); occ.push([s - w / 2, s + w / 2, e + 6]); const n = Math.floor(r() * 3); for (let i = 0; i < n; i++) items.push(person(r, s + (r() - 0.5) * w, side * (e + 0.6 + r() * 0.8))); if (r() < 0.45) items.push(stat('bensin', s + w / 2 + 1.4, side * (e + 1.2), side)); if (r() < 0.55) items.push(parked(r, pick(['m_cub', 'm_vino', 'm_nmax']), s - w / 2 - 0.6, side * (e + 0.25), side)); s += w + 3 + r() * 5; }
        else { const w = 8 + r() * 3.5, l = 6.5 + r() * 2.5, d = side * (e + 5.4 + l / 2 + r() * 3), cs = [[1, 0.97, 0.9], [0.8, 0.93, 0.86], [0.98, 0.86, 0.68], [0.82, 0.9, 0.98], [1, 0.9, 0.86], [0.92, 0.94, 0.78]];
          face(s + w / 2, d).house(0, w, l, { col: pick(cs), f: Math.floor(r() * 4), hip: r() < 0.55, terrace: r() < 0.7, zinc: r() < 0.14 }); occ.push([s - 0.5, s + w + 0.5, Math.abs(d) + l]); if (r() < 0.35) items.push(parked(r, pick(['avanza', 'ace', 'shvan', 'carter']), s + w * 0.5, side * (e + 2.4), side)); if (r() < 0.3) items.push(person(r, s + r() * w, side * (e + 1.2))); s += w + 3.5 + r() * 8; }
      } else if (ty === 'pasar') {
        const w = 3.8 + r() * 1.2; face(s + w / 2, side * (e + 3)).stall(Math.floor(r() * 60), w); items.push(stat('lampu', s + w / 2, side * (e + 3), side)); occ.push([s, s + w, e + 6]); for (let i = 0; i < 3; i++) if (r() < 0.75) items.push(person(r, s + r() * w, side * (e + 0.1 + r() * 1.3))); if (r() < 0.25) items.push(parked(r, pick(['m_cub', 'm_vino', 'm_pulsar', 'm_ola']), s + r() * w, side * (e - 0.4), side)); if (r() < 0.12) items.push(stat('bensin', s + w + 0.5, side * (e + 0.6), side)); s += w + 0.7 + (r() < 0.15 ? 6 : 0);
      } else if (r() < (ty === 'bukit' ? 0.035 : 0.07) && ground(s, side * (e + 4)) > -1.2 && ground(s, side * (e + 4)) < 1.2) { face(s, side * (e + 2.9)).stall(Math.floor(r() * 60)); occ.push([s - 3, s + 3, e + 6]); items.push(person(r, s + 1, side * (e + 0.7))); if (r() < 0.6) items.push(parked(r, pick(['truk_dump', 'truk_lct95', 'shvan', 'truk_lct07']), s + 12, side * (e - 0.2), side)); s += 22; }
      else s += 16;
    }
    // trees and undergrowth
    const scat = (n, f) => { for (let i = 0; i < n; i++) { const s = s0 + r() * CH, side = r() < 0.5 ? -1 : 1, e = halfWidth(s) + SHOULDER; f(s, side, e, type(s)); } };
    const T = ['wide1', 'wide2', 'wide3', 'wide1', 'wide2'];
    scat(430, (s, side, e, ty) => { // canopy
      const u = r(); let a = 4 + 126 * Math.pow(u, 1.5); if (ty === 'sawah') { if (r() < 0.62) a = 92 + r() * 42; else return; } if (ty === 'kebun' && r() < 0.55) return; if ((ty === 'desa' || ty === 'pasar') && a < 17) a += 15;
      const d = side * (e + a); if (river(s, d, 30) || !free(s, d, 1.5)) return; const x = r();
      if (x < 0.56) put(pick(T), s, d, 7 + r() * 6 + a * 0.03); else if (x < 0.575) put('jungle', s, side * (e + Math.max(a, 42)), 15 + r() * 6, 0.85); else if (x < 0.78) put(pick(['palm1', 'palm2']), s, d, 11 + r() * 6); else if (x < 0.93) put('slim', s, d, 4 + r() * 4); else put('banana', s, d, 3.2 + r() * 1.6);
    });
    scat(360, (s, side, e, ty) => { // bushes that close the gaps below the canopy
      let a = ty === 'bukit' ? 2.6 + 60 * Math.pow(r(), 1.7) : ty === 'sawah' ? 90 + r() * 40 : 7 + 70 * r(); if (ty === 'desa' || ty === 'pasar') a += 6; const d = side * (e + a); if (river(s, d, 28) || !free(s, d, 1)) return;
      put('bush', s, d, 1.6 + r() * 2.6 + a * 0.02, 1.05);
    });
    scat(ty2(s0) === 'sawah' ? 900 : 640, (s, side, e, ty) => { // verge
      const a = 0.25 + 7 * Math.pow(r(), 1.5), d = side * (e + a); if (river(s, d, 26) || ((ty === 'desa' || ty === 'pasar') && (a < 4.5 || r() < 0.4)) || !free(s, d, 0.4)) return; const x = r();
      if (x < (ty === 'sawah' ? 0.95 : 0.68)) put('grass', s, d, 0.35 + r() * 0.5, 1.15); else if (x < 0.86) put('shrub', s, d, 0.6 + r() * 0.7, 1.1); else if (a > 2) put('fern', s, d, 0.7 + r() * 0.8);
    });
    for (let s = s0 + 4; s < s0 + CH; s += 8.5) for (const side of [-1, 1]) if (type(s) === 'kebun') { const e = halfWidth(s) + SHOULDER; for (let a = 5; a < 75; a += 8.5) { const d = side * (e + a + r() * 1.6), q = s + r() * 1.6; if (free(q, d, 2) && !river(q, d)) put(pick(['palm1', 'palm2', 'palm1', 'palm3']), q, d, 10 + r() * 5); } }
    if (section(s0 + 60).type === 'sawah') { for (let i = 0; i < 9; i++) { const s = s0 + r() * CH, side = r() < 0.5 ? -1 : 1, e = halfWidth(s) + SHOULDER; const kd = pick(['palm1', 'palm2', 'banana', 'palm3']); put(kd, s, side * (e + pick([24, 50, 24, 3.2]) + 0.4), (kd === 'banana' ? 3 : 9) + r() * (kd === 'banana' ? 1.4 : 4)); } for (const side of [-1, 1]) for (let s = s0; s < s0 + CH; s += 0.95) for (let a = 3.6; a < 15; a += 0.95) { const e = halfWidth(s) + SHOULDER; if (type(s) === 'sawah' && plot(s, side, a) < 0.72 && free(s, side * (e + a), 0.5)) put('rice', s + r() * 0.3, side * (e + a), 0.66 + r() * 0.14, 0.62); } }
    // poles and wires on the left side
    const px = (s) => -(halfWidth(s) + SHOULDER + 1.1), step = 40, wire = (a, b, h, o) => { let q = null; for (let i = 0; i <= 8; i++) { const t = i / 8, s = a + (b - a) * t, v = pos(s, px(s) + o, h - 0.9 * 4 * t * (1 - t) + ground(a, px(a)) * (1 - t) + ground(b, px(b)) * t); if (q) P.wires.push(q.x, q.y, q.z, v.x, v.y, v.z); q = v; } };
    for (let s = s0; s < s0 + CH; s += step) { const big = river(s, 0, 40); if (big) continue; P.at(pos(s, px(s), ground(s, px(s))), head(s)); P.pole(0, 0, 0.13, -0.8, 8.4, 'conc', [0.82, 0.8, 0.76]); P.box(0, 7.5, 0, 1.8, 0.1, 0.1, 'wood', [0.5, 0.42, 0.36]); if (!river(s + step, 0, 40)) for (const o of [-0.8, 0, 0.8]) wire(s, s + step, 7.65, o); wire(s, s + step, 6.4, 0.15); }
    // curve signs, chevrons, rails and km stones
    for (let s = s0; s < s0 + CH; s += 6) { const c = curv(s), e = halfWidth(s) + SHOULDER; if (Math.abs(c) > 0.0048 && section(s).type !== 'pasar' && !river(s, 0, 60)) { const o = c > 0 ? 1 : -1; if (section(s).type === 'bukit' || section(s).type === 'kebun') { P.at(pos(s + 3, o * (e + 0.25), -0.05), head(s + 3), Math.atan(grade(s + 3))); for (let y = 0; y < 2; y++) P.box(0, 0.42 + y * 0.17, 0, 0.05, 0.13, 6.1, 'white', y ? [0.72, 0.74, 0.75] : [0.62, 0.64, 0.65]); P.box(0.05 * o, -0.4, 0, 0.1, 1.05, 0.12, 'conc', [0.6, 0.6, 0.6]); } if (((s / 6) | 0) % 3 === 0 && free(s, o * e, 1)) { P.at(pos(s, o * (e + 0.7), ground(s, o * (e + 0.7))), head(s) + Math.PI); P.sign('chev', 0.65, 0.65, 0.9); } }
      if (Math.abs(curv(s + 75)) > 0.0046 && Math.abs(curv(s + 60)) <= 0.0046 && !river(s, 0, 60) && Math.abs(curv(s)) < 0.0046) { P.at(pos(s, -(e + 0.5), ground(s, -(e + 0.5))), head(s) + Math.PI); P.diamond(curv(s + 75) > 0 ? 'curveL' : 'curveR', 0.48, 2.3); } }
    for (let s = s0; s < s0 + CH; s += 120) if (s > 0) { const e = halfWidth(s) + 0.9; P.at(pos(s, -e, -0.05), head(s) + Math.PI); P.box(0, 0, 0, 0.3, 0.55, 0.2, 'white', [0.95, 0.95, 0.92]); P.box(0, 0.55, 0, 0.3, 0.16, 0.2, 'white', [0.95, 0.72, 0.08]); }
    // village signs, start and finish gates
    const inC = (s) => s >= s0 && s < s0 + CH;
    for (const q of SECTIONS) if (['desa', 'pasar', 'jembatan'].includes(q.type) && inC(q.at + 24)) { const s = q.at + 24, d = -(halfWidth(s) + SHOULDER + 1.7); P.at(pos(s, d, ground(s, d)), head(s) + Math.PI - 0.15); P.sign('name' + q.at, 3, 0.95, 1.9, 2); }
    if (inC(1580)) { const s = 1580, d = -(halfWidth(s) + SHOULDER + 1.8); P.at(pos(s, d, ground(s, d)), head(s) + Math.PI - 0.1); P.sign('dir', 3.2, 1.6, 2.3, 2); }
    for (const [s, n] of [[26, 'start'], [FINISH, 'finish']]) if (inC(s)) { const e = halfWidth(s) + 1; P.at(pos(s, 0, 0), head(s) + Math.PI); for (const x of [-e, e]) P.box(x, -0.3, 0, 0.35, 6.4, 0.35, 'white', [0.92, 0.9, 0.86]); P.quad([-e, 4.9, 0.2], [e, 4.9, 0.2], [e, 6.6, 0.2], [-e, 6.6, 0.2], n); P.quad([e, 4.9, -0.2], [-e, 4.9, -0.2], [-e, 6.6, -0.2], [e, 6.6, -0.2], n); }
    // colourful roadside flags near the start and finish
    for (const c of [26, FINISH]) for (let s = Math.max(s0, c - 60); s < Math.min(s0 + CH, c + 60); s += 7) for (const side of [-1, 1]) { const d = side * (halfWidth(s) + SHOULDER + 0.35); if (side < 0 && Math.abs(s % 40) < 2) continue; P.at(pos(s, d, ground(s, d)), head(s) + Math.PI + 0.5); P.pole(0, 0, 0.03, -0.2, 4.3, 'wood', [0.8, 0.7, 0.45]); const col = [[0.8, 0.08, 0.08], [0.95, 0.75, 0.08], [0.1, 0.4, 0.75], [0.1, 0.55, 0.25]][Math.abs(Math.round(s / 7) + side) % 4]; P.quad([0.03, 1.5, 0], [0.62, 1.7, 0.12], [0.45, 3.8, 0.08], [0.03, 4.2, 0], 'white', col); }
    // bridge
    if (s0 < RIVER + 60 && s0 + CH > RIVER - 60) {
      for (let s = Math.max(s0, RIVER - 44); s < Math.min(s0 + CH, RIVER + 44); s += 4) { const e = halfWidth(s + 2) + SHOULDER; P.at(pos(s + 2, 0, 0), head(s + 2), Math.atan(grade(s + 2))); for (const x of [-1, 1]) { P.box(x * e, -1.3, 0, 0.35, 1.45, 4.05, 'conc', [0.9, 0.88, 0.84]); P.box(x * e, 0.95, 0, 0.12, 0.1, 4.05, 'white', [0.9, 0.75, 0.15]); P.box(x * e, 0.55, 0, 0.07, 0.07, 4.05, 'white', [0.85, 0.85, 0.85]); P.box(x * e, 0.1, 0, 0.14, 0.9, 0.14, 'white', [0.9, 0.75, 0.15]); } P.box(0, -1.3, 0, 2 * e, 0.2, 4.05, 'conc', [0.6, 0.6, 0.58]); if (Math.abs(s - RIVER) % 16 < 4) P.box(0, -10, 0, 2 * e - 1.6, 8.8, 1.1, 'conc', [0.75, 0.73, 0.7]); }
      if (inC(RIVER)) { const g = new THREE.PlaneGeometry(330, 92).rotateX(-Math.PI / 2), m = new THREE.Mesh(g, this.water); m.position.copy(pos(RIVER, 0, -7.6)); m.rotation.y = head(RIVER) + 0.12; m.receiveShadow = true; objs.push(m); }
    }
    objs.push(veg.build(), ...P.build()); for (const o of objs) { o.matrixAutoUpdate = false; o.updateMatrix(); this.scene.add(o); } return { objs, items };
  }
}
const ty2 = (s0) => section(s0 + 60).type;
function item(type, s, d, yaw, extra) { const p = pos(s, d, Math.abs(d) < halfWidth(s) + SHOULDER ? 0 : ground(s, d)); return { type, p, m: new THREE.Matrix4().makeRotationY(head(s) + yaw).setPosition(p), s, d, ...extra }; }
const stat = (t, s, d, side) => item(t, s, d, side > 0 ? Math.PI / 2 : -Math.PI / 2);
const person = (r, s, d) => item('o' + (1 + Math.floor(r() * 4)), s, d, (d > 0 ? Math.PI / 2 : -Math.PI / 2) + (r() - 0.5) * 2.6);
const COL = [0xffffff, 0xb9bec4, 0x23262b, 0x7d1a1c, 0x5a6470, 0x8a7a62];
const parked = (r, t, s, d, side) => item(t, s, d, side > 0 ? Math.PI : 0, { parked: true, tint: COL[Math.floor(r() * COL.length)] });
export function plot(s, side, a) { const i = Math.floor(s / 27), j = a < 24 ? 0 : a < 50 ? 1 : 2; const x = Math.sin(i * 12.9898 + (j * 3 + (side > 0 ? 7 : 1)) * 78.233) * 43758.5453; return x - Math.floor(x); }

function roadGeo(s0) {
  const rows = CH / 4 + 1, C = 7, P = [], N = [], U = [], A = [], I = []; const v = new THREE.Vector3();
  for (let i = 0; i < rows; i++) { const s = s0 + i * 4, hw = halfWidth(s), e = hw + SHOULDER, h = head(s), g = (elev(s + 2) - elev(s - 2)) / 4, solid = Math.abs(curv(s)) > 0.0035 || four(s) ? 1 : 0, br = Math.abs(s - RIVER) < 46 ? 1 : 0;
    [-e, -hw, -hw / 2, 0, hw / 2, hw, e].forEach((d) => { pos(s, d, -0.012 * Math.abs(d) - (Math.abs(d) > hw + 0.1 && !br ? 0.03 : 0), v); P.push(v.x, v.y, v.z); N.push(-Math.sin(h) * g, 1, -Math.cos(h) * g); U.push(d / 3.4, s / 3.4); A.push(d, s, hw, solid); });
    if (i) for (let j = 0; j < C - 1; j++) { const a = (i - 1) * C + j, b = a + C; I.push(a, a + 1, b, b, a + 1, b + 1); } }
  return geo(P, N, U, A, I, 'aR');
}
const COLS = [-0.4, 0, 0.6, 1.2, 2, 3, 4.5, 6.5, 9, 12, 16, 21, 24, 24.7, 30, 38, 50, 50.7, 60, 75, 95, 115, 135];
function groundGeo(s0) {
  const st = 4, rows = CH / st + 1, C = COLS.length, P = [], N = [], U = [], A = [], K = [], I = [], v = new THREE.Vector3(), a1 = new THREE.Vector3(), a2 = new THREE.Vector3(), b1 = new THREE.Vector3(), b2 = new THREE.Vector3();
  const at = (s, d, o) => pos(s, d, ground(s, d), o);
  for (const side of [-1, 1]) { const base = P.length / 3; for (let i = 0; i < rows; i++) { const s = s0 + i * st, e = halfWidth(s) + SHOULDER, ty = section(s).type;
    for (let j = 0; j < C; j++) { const a = COLS[j], d = side * (e + a); at(s, d, v); const w = Math.max(0.3, a * 0.05); at(s - 2, d, a1); at(s + 2, d, a2); at(s, d - w, b1); at(s, d + w, b2); a2.sub(a1); b2.sub(b1); b2.cross(a2).normalize(); if (b2.y < 0) b2.negate(); P.push(v.x, v.y, v.z); N.push(b2.x, b2.y, b2.z); U.push(v.x / 4, v.z / 4);
      const riv = 1 - smooth(20, 50, Math.abs(s - RIVER - d * 0.12)), slope = 1 - b2.y; // weights: gravel, forest litter, paddy, bare soil
      const gravel = ty === 'pasar' ? 1 - smooth(5, 9, a) : ty === 'desa' ? 0.75 * (1 - smooth(3, 8, a)) : (1 - smooth(0.1, 0.7, a)) * 0.8;
      A.push(d, s, side * a, 0); K.push(gravel, ty === 'bukit' || ty === 'kebun' ? smooth(5, 16, a) * 0.8 : smooth(20, 40, a) * 0.5, ty === 'sawah' && a > 2.9 && a < 97 ? 1 : 0, Math.min(1, riv * 0.9 + smooth(0.32, 0.6, slope) * 0.6)); }
    if (i) for (let j = 0; j < C - 1; j++) { const a = base + (i - 1) * C + j, b = a + C; side > 0 ? I.push(a, a + 1, b, b, a + 1, b + 1) : I.push(a, b, a + 1, b, b + 1, a + 1); } } }
  const g = geo(P, N, U, A, I, 'aR'); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 4)); return g;
}
function geo(P, N, U, A, I, n) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute(n, new THREE.Float32BufferAttribute(A, 4)); g.setIndex(I); return g; }

export const NOISE = !H.derau ? 'float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);} float vn(vec2 p){return textureLod(tN,p/16.,0.).r;}' /* hemat.js; tN is declared by clouds() */ : `float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}`;
export function hook(m, uniforms, attr, decl, color, rough) {
  m.onBeforeCompile = (q) => {
    Object.assign(q.uniforms, shared, uniforms);
    q.vertexShader = q.vertexShader.replace('#include <common>', `#include <common>\nattribute vec4 aR; varying vec4 vR; ${attr ? 'attribute vec4 aK; varying vec4 vK;' : ''}`).replace('#include <begin_vertex>', `#include <begin_vertex>\nvR=aR; ${attr ? 'vK=aK;' : ''}`);
    q.fragmentShader = q.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec4 vR; ${attr ? 'varying vec4 vK;' : ''} uniform float uWet; ${decl} ${NOISE} float gR=.9;`).replace('#include <map_fragment>', color).replace('#include <roughnessmap_fragment>', `float roughnessFactor=gR; ${rough || ''}`); clouds(q);
  }; return m;
}
function roadMaterial(map, nor, conc, dry) {
  return hook(new THREE.MeshStandardMaterial({ map, normalMap: nor, normalScale: new THREE.Vector2(0.55, 0.55), roughness: 0.9 }), { tC: { value: conc }, tD: { value: dry } }, false,
    `uniform sampler2D tC,tD; uniform float uZeb[4]; float ln(float x,float w,float f){return clamp((w-abs(x))/f+.5,0.,1.)*min(1.,2.*w/f);}`,
    `float d=vR.x,s=vR.y,hw=vR.z,ad=abs(d); float fd=max(fwidth(d),.004),fs=max(fwidth(s),.004);
     vec3 as=texture2D(map,vMapUv).rgb; float lum=dot(as,vec3(.333)); float n=vn(vec2(d*.7,s*.09)),n2=vn(vec2(d*3.,s*3.));
     vec3 c=vec3(.128,.125,.12)*(.74+lum*1.5)*(.9+.22*n);
     float trk=exp(-pow((abs(ad-(hw>5.8?(ad>hw*.5?hw*.74:hw*.26):hw*.5))-.78)*2.6,2.)); c*=1.+.1*trk;
     float patchy=step(.8,vn(vec2(floor(s/7.)*3.1,floor(d/1.9)*7.7)))*step(hw,6.); c*=1.-.22*patchy;
     float dash=clamp((abs(fract(s/9.)-.5)-.28)*9./fs+.5,0.,1.); float wear=.72+.28*smoothstep(.12,.5,n2*.6+lum);
     float wide=smoothstep(6.95,7.15,hw), two=step(hw,4.6);
     float yel=mix(ln(d,.075,fd)*max(vR.w,dash),ln(ad-.17,.07,fd),step(4.6,hw));
     float wh=ln(ad-(hw-.2),.07,fd)+ln(ad-hw*.5,.065,fd)*dash*wide;
     float tap=(1.-two)*(1.-wide); wh+=tap*ln(ad-3.72,.07,fd); float reg=tap*smoothstep(3.95,4.,ad)*(1.-smoothstep(hw-.45,hw-.4,ad)); float st=fract((s*sign(d)+ad*1.4)/3.2); wh+=reg*clamp((.17-abs(st-.5))*3.2/(fs+fd)+.5,0.,1.);
     for(int i=0;i<4;i++){float z=abs(s-uZeb[i]); wh+=clamp((1.7-z)/fs+.5,0.,1.)*clamp((.24-abs(fract(d/.95)-.5))*.95/fd+.5,0.,1.)*step(ad,hw-.4); yel*=smoothstep(2.,2.2,z);}
     c=mix(c,vec3(.72,.42,.045),clamp(yel,0.,1.)*wear); c=mix(c,vec3(.66,.67,.66),clamp(wh,0.,1.)*wear);
     vec3 tc=texture2D(tC,vec2(d,s)/1.7).rgb; float slab=smoothstep(.0,.05,abs(fract(s/.9+.35*sign(d)*vn(vec2(floor(s/.9),3.)))-.5)-.02)*clamp(1.-fs*.9,0.,1.)+1.-clamp(1.-fs*.9,0.,1.); vec3 sh=vec3(.42,.4,.35)*(.72+.5*vn(vec2(d*4.,s*3.3)))*(.7+dot(tc,vec3(.6)))*(.72+.28*slab); sh=mix(sh,texture2D(tD,vec2(d,s)/2.3).rgb*.95,smoothstep(.62,.85,vn(vec2(s*.21,d*1.3+4.))*.8+.1));
     float se=clamp((ad-hw+.1*(n2-.5))/fd+.5,0.,1.); c=mix(c,sh*(.85+.3*n),se);
     float pud=uWet*smoothstep(.42,.75,vn(vec2(s*.13,d*.55))+.18*n2); gR=mix(.86-.12*trk,.95,se); gR=mix(gR,.38,uWet*(1.-se)*.8); gR=mix(gR,.06,pud*(1.-se)); c*=1.-.35*uWet;
     diffuseColor.rgb=c;`);
}
function groundMaterial(grass, forest, soil, dry) {
  return hook(new THREE.MeshStandardMaterial({ map: grass, roughness: 0.95 }), { tF: { value: forest }, tS: { value: soil }, tD: { value: dry } }, true, 'uniform sampler2D tF,tS,tD;',
    `vec2 w=vMapUv; float n=vn(w*.35),n2=vn(w*2.3); vec3 g=texture2D(map,w).rgb; g=mix(g,texture2D(map,w*.23+.4).rgb,.45); g*=mix(vec3(.5,1.0,.3),vec3(.74,1.16,.36),n)*1.05;
     vec3 c=mix(g,texture2D(tF,w*.9).rgb*vec3(.6,.72,.45),clamp(vK.y*(.6+.7*n2),0.,1.)); c=mix(c,texture2D(tS,w).rgb*vec3(.95,.8,.62),smoothstep(.3,.8,vK.w+.3*(n2-.5))); c=mix(c,texture2D(tD,w*1.6).rgb*vec3(.95,.88,.76),smoothstep(.35,.65,vK.x+.35*(n2-.5))); gR=.95;
     if(vK.z>.5){ float a=abs(vR.z); float j=a<24.35?0.:a<50.35?1.:2.; float pi=floor(vR.y/27.); float id=fract(sin(pi*12.9898+(j*3.+(vR.z>0.?7.:1.))*78.233)*43758.5453);
       float es=abs(fract(vR.y/27.)-.5)*27.; float dk=max(smoothstep(12.7,12.9,es),max(1.-smoothstep(3.1,3.4,a),max(1.-smoothstep(.35,.6,abs(a-24.35)),1.-smoothstep(.35,.6,abs(a-50.35)))));
       float rowf=clamp(1.-fwidth(vR.y)*2.6,0.,1.); float row=mix(.5,(.5+.5*sin(vR.y*20.9))*(.6+.4*sin(vR.z*20.9)),rowf); vec3 q; float hz=clamp(length(vViewPosition)/60.,0.,1.);
       if(id<.44) q=mix(vec3(.055,.13,.018),vec3(.16,.33,.045),row)*(.85+.4*n); else if(id<.72) q=mix(vec3(.17,.17,.03),vec3(.42,.38,.09),row)*(.85+.3*n); else { q=mix(vec3(.05,.045,.032),vec3(.12,.24,.04),smoothstep(.55,.95,row)*.8+hz*.25); gR=mix(.08,.6,smoothstep(.5,.9,row)*rowf); }
       if(id<.72) gR=.8; q=mix(q,g*.95,dk); gR=mix(gR,.95,dk); c=q; }
     diffuseColor.rgb=c;`);
}
