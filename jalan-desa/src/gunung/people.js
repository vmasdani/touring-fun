// Animated people: instanced meshes skinned on the graphics card from a baked table of bone matrices (motion-captured clips).
import * as THREE from 'three';
import { H } from './hemat.js';
import { kecil } from './tekstur.js';
import { loadModel, material } from '../fleet.js';
import { TURUNAN, helm } from './orang.js';
import { helmUntuk, idHelm } from './helm.js';
import { SKALA, sosokBerdiri } from './wanita.js';
import { PLACES, M, DS, ZN, VIL, CITY, DK, SH, pos, head, halfW, groundAt, locate, wrap, mod, crossing } from './terrain.js';
const DIR = 'assets/models/', MAX = 40, SKIN = `
attribute vec4 skinIndex, skinWeight, aA; uniform highp sampler2D uPal;
mat4 pB(float b, float r) { ivec2 p = ivec2(int(b + .5) * 3, int(r + .5)); vec4 x = texelFetch(uPal, p, 0), y = texelFetch(uPal, p + ivec2(1, 0), 0), z = texelFetch(uPal, p + ivec2(2, 0), 0); return mat4(x.x, y.x, z.x, 0., x.y, y.y, z.y, 0., x.z, y.z, z.z, 0., x.w, y.w, z.w, 1.); }
mat4 pS() { float f = floor(aA.z), u = aA.z - f, a = aA.x + min(f, aA.y - 1.), b = f + 1.5 > aA.y ? aA.x : a + 1.; /* no mod(): on some cards mod(60., 60.) is 60. and the last clip then reads past the table */ mat4 m = mat4(0.); for (int i = 0; i < 4; i++) { float w = skinWeight[i]; if (w > 0.) m += w * ((1. - u) * pB(skinIndex[i], a) + u * pB(skinIndex[i], b)); } return m; }`;
// aA = first row, number of frames, current frame
function skinned(m, pal, key) {
  const base = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { base?.call(m, s, r); s.uniforms.uPal = { value: pal }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>' + SKIN).replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nobjectNormal = mat3(pS()) * objectNormal;').replace('#include <begin_vertex>', '#include <begin_vertex>\ntransformed = (pS() * vec4(position, 1.)).xyz;'); };
  m.customProgramCacheKey = () => key; return m;
}
// A clip of people who sit, made from the standing one: thighs forward, shins down, arms bent over the knees. Joint places as in the models; the feet stay on y = 0 for a seat 0.45 m high.
function seated(D, meta, n) {
  const F = meta.clips.idle, len = Math.min(60, F.n), J = meta.clips.walk2, rows = meta.rows + len + J.n + 1, B = meta.bones, n1 = B * 12 * rows, out = new Float32Array(n1 * 4), rx = (y, z, a) => new THREE.Matrix4().makeTranslation(0, y, z).multiply(new THREE.Matrix4().makeRotationX(a)).multiply(new THREE.Matrix4().makeTranslation(0, -y, -z)), hip = rx(0.88, 0, -1.45), knee = hip.clone().multiply(rx(0.48, 0, 1.4)), get = (k, r, b) => { const o = k * n + (r * B + b) * 12, m = new THREE.Matrix4(); m.set(D[o], D[o + 1], D[o + 2], D[o + 3], D[o + 4], D[o + 5], D[o + 6], D[o + 7], D[o + 8], D[o + 9], D[o + 10], D[o + 11], 0, 0, 0, 1); return m; }, v = new THREE.Vector3(), down = new THREE.Matrix4().makeTranslation(0, -0.4, 0);
  for (let k = 0; k < 4; k++) { out.set(D.subarray(k * n, (k + 1) * n), k * n1); for (let f = 0; f < len; f++) { const r = F.row + f, P0 = get(k, r, 0), S = []; for (let b = 0; b < B; b++) S.push(get(k, r, b)); for (const b of [10, 18]) { S[b] = P0.clone().multiply(hip); for (let q = 1; q < 4; q++) S[b + q] = P0.clone().multiply(knee); } for (const [b, x] of [[7, 0.2], [15, -0.2]]) { v.set(x, 1.38, 0).applyMatrix4(S[b]); const sh = rx(v.y, v.z, -0.42); S[b] = sh.clone().multiply(S[b]); v.set(x * 1.85, 1.2, 0).applyMatrix4(S[b]); const el = rx(v.y, v.z, -0.75).multiply(sh); for (let q = 1; q < 3; q++) S[b + q] = el.clone().multiply(S[b + q]); }
    for (let b = 0; b < B; b++) { const e = S[b].premultiply(down).elements, o = k * n1 + ((meta.rows + f) * B + b) * 12; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) out[o + i * 4 + j] = e[j * 4 + i]; } } }
  // `gendong`: walking with the arms held as by somebody who carries another on the back; `digendong`: one row for the one who is carried, empty until adegan.js writes its pose
  const r1 = meta.rows + len; for (let k = 0; k < 4; k++) { const A = [6, 7, 8, 9, 14, 15, 16, 17], I3 = get(k, F.row, 3).invert(), L = A.map((b) => I3.clone().multiply(get(k, F.row, b))); for (let f = 0; f < J.n; f++) { const S = []; for (let b = 0; b < B; b++) S.push(get(k, J.row + f, b)); A.forEach((b, i) => (S[b] = S[3].clone().multiply(L[i]))); for (const [b, x] of [[7, 0.2], [15, -0.2]]) { v.set(x, 1.38, 0).applyMatrix4(S[b]); const sh = rx(v.y, v.z, 0.12); S[b] = sh.clone().multiply(S[b]); v.set(x * 1.85, 1.2, 0).applyMatrix4(S[b]); const el = rx(v.y, v.z, -1.15).multiply(sh); for (let q = 1; q < 3; q++) S[b + q] = el.clone().multiply(S[b + q]); }
    for (let b = 0; b < B; b++) { const e = S[b].elements, o = k * n1 + ((r1 + f) * B + b) * 12; for (let i = 0; i < 3; i++) for (let j = 0; j < 4; j++) out[o + i * 4 + j] = e[j * 4 + i]; } } }
  meta.clips.gendong = { ...J, row: r1 }; meta.clips.digendong = { row: r1 + J.n, n: 1, fps: 0, speed: 0 };
  meta.clips.sit = { row: meta.rows, n: len, fps: F.fps * 0.8, speed: 0 }; return { data: out, rows };
}
const turn = (a) => Math.atan2(Math.sin(a), Math.cos(a)), _m = new THREE.Matrix4(), _q = new THREE.Vector3();
export class People {
  constructor(scene) { this.scene = scene; this.list = []; this.t = 0; }
  siap = new Promise((r) => (this.sudah = r)); // done when the models of the people are there: wanita.js measures the rider with model 2
  jenisHelm = 'penuh'; // the kind of the helmet on foot (a key of HELM, helm.js), set by main.js like the next one
  sosok = 'pria'; // the kind of the player on foot (a key of SOSOK, set by main.js before pakaian())
  async load() {
    const [meta, bin, hb] = await Promise.all([fetch(DIR + 'people.json').then((r) => r.json()), fetch(DIR + 'people.bin').then((r) => r.arrayBuffer()), fetch(DIR + 'w_helm.bin').then((r) => (r.ok ? r.arrayBuffer() : null)).catch(() => null)]); this.clips = meta.clips; this.helm = hb && helm(hb); const n = meta.bones * 12 * meta.rows, { data, rows } = seated(new Float32Array(bin), meta, n), n1 = meta.bones * 12 * rows;
    const asal = (this.asal = []), rakit = (L, mat, pal) => L.map((geo) => { geo.setAttribute('aTint', new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3).fill(1), 3)); geo.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(MAX * 4), 4).setUsage(THREE.DynamicDrawUsage)); const q = new THREE.InstancedMesh(geo, mat, MAX); q.customDepthMaterial = skinned(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), pal, 'people-depth'); q.castShadow = true; q.frustumCulled = false; q.count = 0; this.scene.add(q); return q; });
    this.kinds = await Promise.all([0, 1, 2, 3].map(async (i) => {
      const pal = new THREE.DataTexture(data.subarray(i * n1, (i + 1) * n1), meta.bones * 3, rows, THREE.RGBAFormat, THREE.FloatType); pal.needsUpdate = true; const g = await loadModel('h' + (i + 1)); asal[i] = { L: g.L.slice(0, 2), map: g.mat.map, side: g.size.front, pal }; skinned(g.mat, pal, 'people'); return rakit(asal[i].L, g.mat, pal);
    }));
    for (const { dari, geo, peta } of TURUNAN) { const a = asal[dari]; this.kinds.push(rakit(a.L.map(geo), skinned(material(peta(a.map), a.side), a.pal, 'people'), a.pal)); } // kinds 4 (ibu) and 5 (bapak), never picked by chance
    this.sudah();
  }
  // takes over the standing figures of the world and adds walkers on the shoulders
  populate(world) {
    let h = 7; const r = () => (h = (h * 16807) % 2147483647) / 2147483647, still = world.items.filter((i) => /^o\d$/.test(i.type)); world.items = world.items.filter((i) => !/^o\d$/.test(i.type));
    const add = (o) => this.list.push({ f: r() * 200, rate: 0.92 + r() * 0.16, kind: Math.floor(r() * 4), ...o });
    while (still.length) {
      const a = still.shift(), l = locate(a.p.x, a.p.z), road = l ? head(l.s) + (l.d > 0 ? 1 : -1) * (Math.PI / 2) : r() * 6.28; let j = -1, best = 4; still.forEach((b, i) => { const d = Math.hypot(b.p.x - a.p.x, b.p.z - a.p.z); if (d < best) { best = d; j = i; } });
      if (j >= 0) { still.splice(j, 1); const w = r() * 6.28, x = a.p.x + Math.sin(w) * 1.05, z = a.p.z + Math.cos(w) * 1.05, k = Math.floor(r() * 4); add({ x: a.p.x, z: a.p.z, yaw: w, clip: 'talk', kind: k }); add({ x, z, yaw: w + Math.PI, clip: 'listen', kind: (k + 1 + Math.floor(r() * 3)) % 4 }); }
      else add({ x: a.p.x, z: a.p.z, yaw: road + (r() - 0.5) * 1.2, clip: ['idle', 'text', 'idle', 'breathe'][Math.floor(r() * 4)] });
    }
    const walker = (s0, s1, side) => { const clip = r() < 0.5 ? 'walk1' : 'walk2', dir = r() < 0.5 ? 1 : -1, s = s0 + r() * (s1 - s0); add({ walk: clip, clip, s0, s1, side, dir, s, off: 0, yaw: head(s) + (dir < 0 ? Math.PI : 0), x: 0, z: 0 }); };
    const town = []; for (let i = 0; i < M; i++) if (ZN[i] === VIL && ZN[wrap(i + 14)] === VIL) town.push(i * DS); for (let k = 0; k < 16 && town.length; k++) { const s = town[Math.floor(((k + r()) / 16) * town.length)]; walker(s, s + 26, k % 2 ? 1 : -1); }
    for (const p of PLACES) if (!p.site && p.r > 12) for (let k = 0; k < 3; k++) walker(p.s - 16, p.s + 16, p.side);
    const city = []; for (let i = 0; i < M; i += 3) if (ZN[i] >= CITY && ZN[wrap(i + 14)] >= CITY && !DK[i] && !DK[wrap(i + 14)] && ![0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14].some((k) => crossing(wrap(i + k), 1) || crossing(wrap(i + k), -1))) city.push(i * DS); for (let k = 0; k < 90; k++) { const s = city[Math.floor(((k + r()) / 90) * city.length)]; walker(s, s + 26, r() < 0.5 ? 1 : -1); this.list.at(-1).wide = SH + 0.9; }
    for (const [x0, z0, x1, z1] of world.kota?.walks || []) { const L = Math.hypot(x1 - x0, z1 - z0), dir = r() < 0.5 ? 1 : -1, s = r() * L, clip = r() < 0.5 ? 'walk1' : 'walk2', h = Math.atan2(x1 - x0, z1 - z0); add({ walk: clip, clip, s0: 0, s1: L, dir, s, off: 0, line: [x0, z0, h], yaw: h + (dir < 0 ? Math.PI : 0), x: x0 + Math.sin(h) * s, z: z0 + Math.cos(h) * s }); } // pavements of the side streets
    for (const [x, z, yaw, clip] of world.kota?.stand || []) add({ x, z, yaw, clip, far: 80 }); // guests of PIK, only drawn when near
    for (const o of this.list) o.y = groundAt(o.x, o.z);
  }
  // people of a region: stand = [[x, z, yaw, clip, height above the ground, model (0 to 3, 4 a middle-aged woman, 5 a middle-aged man)]], the last four may be left out; walks = [[s0, s1, side]]
  visit(st, stand, walks) {
    this.list = this.list.filter((o) => !o.site); if (!st) return; let h = 11; const r = () => (h = (h * 16807) % 2147483647) / 2147483647, add = (o) => this.list.push({ site: st, f: r() * 200, rate: 0.92 + r() * 0.16, kind: Math.floor(r() * 4), ...o });
    for (const [x, z, yaw, clip, up, kind] of stand) { if (clip) { add({ x, z, y: groundAt(x, z) + (up || 0), yaw, clip, ...(kind === undefined ? {} : { kind }) }); continue; } const l = locate(x, z); add({ x, z, y: groundAt(x, z), yaw: (l ? head(l.s) - (l.d > 0 ? -1 : 1) * (Math.PI / 2) : 0) + (r() - 0.5) * 1.6, clip: ['idle', 'text', 'talk', 'breathe', 'listen'][Math.floor(r() * 5)] }); }
    for (const [s0, s1, side] of walks) { const clip = r() < 0.5 ? 'walk1' : 'walk2', dir = r() < 0.5 ? 1 : -1, s = s0 + r() * (s1 - s0); add({ walk: clip, clip, s0, s1, side, dir, s, off: 0, yaw: head(s) + (dir < 0 ? Math.PI : 0), x: 0, z: 0, y: 0 }); }
  }
  // the figure of the player on foot, made once per kind (wanita.js)
  tubuh(kind) { const H = helmUntuk(this.jenisHelm, kind, this.helm, this.asal[1].L[0]); return ((this.tubuhnya ||= {})[kind + idHelm(H)] ||= (() => { const geo = sosokBerdiri(this.asal[1].L[0], H, kind); geo.setAttribute('aTint', new THREE.InstancedBufferAttribute(new Float32Array(3).fill(1), 3)); geo.setAttribute('aA', new THREE.InstancedBufferAttribute(new Float32Array(4), 4).setUsage(THREE.DynamicDrawUsage)); return geo; })()); }
  // The player on foot (walk mode of main.js): one more figure, model 2 with the rider's helmet (orang.js) and the rider's own picture. gambar: a canvas in the picture layout of the rider (drawn again by main.js when the clothes change), warna: the helmet colour.
  // It is drawn while this.aku = { x, y, z, yaw, clip, f } is set.
  pakaian(gambar, warna) {
    if (!this.diri) { const a = this.asal[1], t = new THREE.CanvasTexture(kecil(gambar, H.tekstur)); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
      const q = (this.diri = new THREE.InstancedMesh(this.tubuh(this.sosok), skinned(material(t, a.side), a.pal, 'people'), 1)); q.customDepthMaterial = skinned(new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }), a.pal, 'people-depth'); q.castShadow = true; q.frustumCulled = false; q.count = 0; this.scene.add(q); }
    else { { const t = this.diri.material.map; t.image = kecil(gambar, H.tekstur); t.needsUpdate = true; } this.diri.geometry = this.tubuh(this.sosok); } const c = this.diri.geometry.attributes.aTint; c.setXYZ(0, warna.r, warna.g, warna.b); c.needsUpdate = true;
  }
  update(dt, P) {
    for (const o of this.list) {
      if (Math.abs(o.x - P.x) + Math.abs(o.z - P.z) > 420 && o.y !== undefined && !(o.walk && !o.x)) continue;
      if (o.walk) {
        const c = this.clips[o.walk], near = Math.hypot(o.x - P.x, o.z - P.z), want = (o.line ? o.line[2] : head(o.s)) + (o.dir < 0 ? Math.PI : 0), e = turn(want - o.yaw); o.yaw += Math.max(-2.6 * dt, Math.min(2.6 * dt, e));
        const stop = near < 1.5; o.clip = stop ? 'breathe' : o.walk; if (!stop) o.s += o.dir * c.speed * o.rate * dt * Math.max(0, Math.cos(e)); if (o.s > o.s1) { o.s = o.s1; o.dir = -1; } else if (o.s < o.s0) { o.s = o.s0; o.dir = 1; }
        o.off += ((near < 6 ? 0.75 : 0) - o.off) * (1 - Math.exp(-2.5 * dt)); if (o.line) { o.x = o.line[0] + Math.sin(o.line[2]) * o.s; o.z = o.line[1] + Math.cos(o.line[2]) * o.s; } else { const s = mod(o.s); pos(s, o.side * (halfW(s) + SH * 0.5 + (o.wide || 0) + o.off), 0, _q); o.x = _q.x; o.z = _q.z; } o.y = groundAt(o.x, o.z);
      }
      o.f += dt * this.clips[o.clip].fps * o.rate;
    }
  }
  draw(cam, fwd, fleet) {
    for (const k of this.kinds) for (const m of k) m.count = 0;
    for (const o of this.list) {
      const dx = o.x - cam.x, dz = o.z - cam.z, D = Math.hypot(dx, dz); if (D > (o.far || H.orang) || dx * fwd.x + dz * fwd.z < -12) continue; const q = this.kinds[o.kind][D < (o.far ? 8 : 26) ? 0 : 1]; if (q.count >= MAX) continue; const c = this.clips[o.clip], i = q.count++;
      _m.makeRotationY(o.yaw).setPosition(o.x, o.y, o.z); q.setMatrixAt(i, _m); const a = q.geometry.attributes.aA; a.setXYZW(i, c.row, c.n, o.f % c.n, 0); a.needsUpdate = true; q.instanceMatrix.needsUpdate = true; if (D < 90) fleet.shadow(_m, 0.62, 0.62);
    }
    if (this.diri) { const q = this.diri, o = this.aku; q.count = o ? 1 : 0; if (o) { const c = this.clips[o.clip], a = q.geometry.attributes.aA, z = SKALA[this.sosok]; _m.makeRotationY(o.yaw).scale(_q.set(z, z, z)).setPosition(o.x, o.y, o.z); q.setMatrixAt(0, _m); a.setXYZW(0, c.row, c.n, ((o.f % c.n) + c.n) % c.n, 0); a.needsUpdate = true; q.instanceMatrix.needsUpdate = true; fleet.shadow(_m, 0.62, 0.62); } }
  }
}
export { skinned }; // also draws the passenger (bonceng.js)
