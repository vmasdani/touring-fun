// Real bikes in the showroom of the nearest dealer, in career mode only: three of the game's own models on the platform that toko.js builds, in place of the cut-out silhouettes there, and the first two of them once more outside for a test ride (the same mesh and picture, so only drawn twice).
// The silhouettes stay for everything else: from far away, while the models load, when one cannot be fetched (offline), in casual mode, on "Ultra ringan" and on a phone at Rendah.
// Loaded from 150 m and released beyond 220 m. A model that the player's own bikes have in memory (bikeFiles in main.js) is shared; else this file fetches the mesh and a picture of at most 1,024 pixels for itself, and changes over as soon as the player's copy is there.
// The materials are their own, so wheels and handlebar of the player's bike never move these. No lamp, no shadow cast: the shader gives them the glow of the showroom (NYALA in toko.js).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { material } from '../fleet.js';
import { PAMERAN } from './toko.js';
import { night } from './city.js';
import { JENIS, URUT } from './siluet.js';
import { ringan, ponsel } from './hemat.js';
const MUAT = 150, LEPAS = 220, DIR = 'assets/models/', SISI = ponsel ? 512 : 1024, gl = new GLTFLoader(), jeda = () => new Promise((r) => requestAnimationFrame(r));
const KELAS = [['bebek', 'skuter', 'listrik'], ['maxi', 'harian', 'naked', 'klasik'], ['fairing', 'trail', 'cruiser']], TEMPAT = [[-4.9, 0.47, -2.9, -0.5], [-1.7, 0.47, -2.9, -0.5], [1.5, 0.47, -2.9, -0.5]], LUAR = [[-5.6, 0, 3, -1.3], [-4.2, 0, 3, -1.3]]; // one bike out of each row; where they stand in the building's own metres (x, height, z, turn), inside and outside
// the three bikes of the dealer of area id: always the same there, others elsewhere. boleh(k): may bike k be shown (it has a price)
export function pameran(id, boleh) {
  let q = 7; for (const c of id) q = (q * 31 + c.charCodeAt(0)) % 2147483647; const r = (n) => Math.floor((((q = (q * 16807) % 2147483647) - 1) / 2147483646) * n); r(9); r(9); const S = []; for (const J of KELAS) { const j = J[r(J.length)], A = (L) => L.filter((k) => boleh(k) && !S.includes(k)), D = A(JENIS[j][1]), L = D.length ? D : A(URUT); if (L.length) S.push(L[r(L.length)]); } return S;
}
function bahan(nyala) { // the material of a parked player's bike with the glow of the showroom
  const m = material(null, true), dasar = m.onBeforeCompile; m.onBeforeCompile = (s, r) => { dasar(s, r); s.uniforms.uMalam = night; s.uniforms.uNyala = { value: nyala }; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uMalam, uNyala;').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*vec3(1.,.93,.8)*(.16+.5*uMalam)*uNyala;'); }; m.customProgramCacheKey = () => 'pamer'; return m;
}
export class Pamer {
  // g: { renderer, scene, camera, P (rider), target() the target the scene is drawn into, aktif() career mode, rendah() lowest ordinary graphics, boleh(k), punya(k) the promise of the player's own files of bike k or nothing }
  constructor(g) { this.g = g; this.kini = null; this.t = 0; this.M = [1, 1, 1, 0, 0].map(bahan); }
  detak() { // for every picture; it looks round four times a second
    const now = performance.now(); if (now < this.t) return; this.t = now + 250; const { P } = this.g, on = !ringan && this.g.aktif() && !(ponsel && this.g.rendah()), jauh = (q) => Math.hypot(q.x - P.x, q.z - P.z), S = this.kini; if (S && (!on || PAMERAN.get(S.id) !== S.q || jauh(S.q) > LEPAS)) this.lepas();
    if (!on) return; if (this.kini) { if (this.kini.siap) this.tukar(); return; } for (const [id, q] of PAMERAN) if (jauh(q) < MUAT && !(q.gagal > now)) { this.muat(id, q); break; }
  }
  async model(k) { // { geo, map, front, milik: to be released here }
    const p = this.g.punya(k); if (p) try { const [b] = await p; return { geo: b.L[0], map: b.mat.map, front: b.mat.side === THREE.FrontSide, milik: false }; } catch { /* then a copy of our own */ }
    const [s, im] = await Promise.all([gl.loadAsync(DIR + 'p_' + k + '.glb'), this.gambar(DIR + 'p_' + k + '.jpg')]), map = new THREE.Texture(im); Object.assign(map, { flipY: false, colorSpace: THREE.SRGBColorSpace, anisotropy: 4, needsUpdate: true }); let geo = null; s.scene.traverse((o) => { if (o.isMesh) geo ||= o.geometry; }); return { geo, map, front: !!s.scene.userData.front, milik: true };
  }
  async gambar(url) { // decoded and made smaller away from the main thread
    const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status); const o = { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }, b = await createImageBitmap(await r.blob(), o), k = SISI / Math.max(b.width, b.height); if (k >= 1) return b; const c = await createImageBitmap(b, { ...o, resizeWidth: Math.round(b.width * k), resizeHeight: Math.round(b.height * k), resizeQuality: 'high' }); b.close(); return c;
  }
  async muat(id, q) {
    const S = (this.kini = { id, q, L: [], siap: false }), { renderer, scene, camera } = this.g, masih = () => this.kini === S;
    try {
      const K = pameran(id, this.g.boleh); for (let i = 0; i < K.length; i++) {
        const d = await this.model(K[i]); if (!masih()) return this.buang(d); d.k = K[i]; d.O = [this.taruh(d, this.M[i], q, TEMPAT[i])]; if (LUAR[i]) { const o = this.taruh(d, this.M[3 + i], q, LUAR[i]); o.castShadow = true; d.O.push(o); } S.L.push(d); const [o] = d.O;
        const lama = renderer.getRenderTarget(); renderer.setRenderTarget(this.g.target()); const p = renderer.compileAsync(o, camera, scene); renderer.setRenderTarget(lama); await p; if (!masih()) return; await jeda(); if (!masih()) return; renderer.initTexture(d.map); await jeda(); if (!masih()) return; // one costly step for each picture
      }
      q.siluet.layers.mask = 0; q.rak.layers.mask = 1; for (const d of S.L) { scene.add(...d.O); await jeda(); if (!masih()) return; } S.siap = true;
    } catch (e) { console.warn('pamer', e); q.gagal = performance.now() + 2e4; q.sebab = String(e); if (masih()) this.lepas(); }
  }
  taruh(d, m, q, [a, h, b, ry]) { // one parked bike: nose toward ry from the building's +x, a little over on its stand
    const side = d.front ? THREE.FrontSide : THREE.DoubleSide; m.map = d.map; if (m.side !== side) { m.side = side; m.needsUpdate = true; } const o = new THREE.Mesh(d.geo, m), s = Math.sin(q.yaw), c = Math.cos(q.yaw); o.receiveShadow = true; o.matrixAutoUpdate = false; o.rotation.order = 'YXZ'; o.position.set(q.x + c * a + s * b, q.y - 0.13 + h, q.z - s * a + c * b); o.rotation.set(0, q.yaw + Math.PI / 2 + ry, -0.05); o.updateMatrix(); o.updateMatrixWorld(true); return o;
  }
  tukar() { for (const d of this.kini.L) { const p = d.milik && !d.tunggu && this.g.punya(d.k); if (!p) continue; d.tunggu = true; p.then(([b]) => { if (!this.kini?.L.includes(d)) return; const { geo, map } = d; d.geo = b.L[0]; d.map = b.mat.map; for (const o of d.O) { o.geometry = d.geo; o.material.map = d.map; } d.milik = false; this.buang({ geo, map, milik: true }); }).catch(() => { d.tunggu = false; }); } } // the player's own copy is there: one is enough
  buang({ geo, map, milik }) { if (!milik) return; geo.dispose(); map.dispose(); map.image?.close?.(); }
  lepas() { const S = this.kini; if (!S) return; this.kini = null; S.q.siluet.layers.mask = 1; S.q.rak.layers.mask = 0; for (const d of S.L) { for (const o of d.O) { this.g.scene.remove(o); o.material.map = null; } this.buang(d); } } // the three materials stay: their shaders need not be made again
}
