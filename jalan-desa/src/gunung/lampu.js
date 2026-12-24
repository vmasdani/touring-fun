// City lights seen from the hills at night: Jakarta to the north, Bogor at the foot of the mountain, villages in the south.
// One cloud of points. They fade in with height and distance, so none float in the streets when the rider is down there.
import * as THREE from 'three';
import { rng } from '../road.js';
import { terr, shore, CITY0, WALL, FAR } from './terrain.js';
import { ST, onStreet } from './kota.js';
const WARM = [1, 0.66, 0.3], GOLD = [1, 0.8, 0.5], WHITE = [0.92, 0.95, 1], COOL = [0.65, 0.82, 1], RED = [1, 0.12, 0.08], GREEN = [0.4, 1, 0.6];
export class CityLights {
  constructor(scene) {
    const r = rng(8123), P = [], C = [], A = [], V = [], gauss = () => (r() + r() + r() - 1.5) / 1.5, pick = (L) => L[Math.floor(r() * L.length)];
    // c colour, s size, b blink speed, m = [dx, dz, metres per second]: cars run along their street and start again
    const put = (x, y, z, c, s, b = 0, m = [0, 0, 0]) => { P.push(x, y, z); C.push(...c); A.push(s, r(), b); V.push(...m); };
    for (const e of ST) if (!e.main && e.cls < 2) for (let t = 12; t < e.L; t += e.cls ? 34 : 22) { const p = onStreet(e, t, (r() < 0.5 ? 1 : -1) * (e.hw + 1)); put(p.x, 13, p.z, e.cls ? WARM : GOLD, e.cls ? 1 : 1.4); } // street lamps
    for (const z of [2340, 3240, 4275]) for (let x = -5200; x < 5200; x += 24) put(x, 14, z + Math.sin(x / 700) * 40 * (Math.abs(x) > 1340 ? 1 : 0), GOLD, 1.5); // the long arteries
    for (const x of [-900, 720]) for (let z = CITY0; z < WALL; z += 18) put(x, 14, z, GOLD, 1.6);
    for (let i = 0; i < 5200; i++) { const x = gauss() * 5600, z = CITY0 + 20 + r() * (WALL - CITY0 - 60), u = r(); put(x, 6 + r() * r() * 34, z, u < 0.45 ? GOLD : u < 0.7 ? WARM : u < 0.9 ? WHITE : u < 0.96 ? COOL : pick([RED, GREEN]), 0.6 + r() * 0.7); } // houses, shops, signs
    for (let k = 0; k < 74; k++) { const near = k < 30, x = near ? 640 + gauss() * 330 : gauss() * 4200, z = 2450 + r() * 1700, h = (near ? 90 : 50) + r() * 130, w = 16 + r() * 16, c = pick([GOLD, WHITE, GOLD, COOL]); for (let i = 0; i < 26; i++) put(x + (r() - 0.5) * w, 10 + r() * h, z + (r() - 0.5) * w, c, 0.75); if (h > 110) put(x, h + 14, z, RED, 1.7, 2.4); } // towers with a red beacon
    for (let i = 0; i < 3600; i++) { const c = [[-420, 1900, 420], [380, 1960, 420], [-1050, 1720, 260], [1020, 1660, 280], [40, 1560, 300]][Math.floor(r() * 5)], x = c[0] + gauss() * c[2], z = c[1] + gauss() * c[2] * 0.55; if (Math.abs(x) > 1350 || z > CITY0) continue; put(x, terr(x, z) + 5 + r() * 5, z, r() < 0.7 ? GOLD : pick([WHITE, WARM]), 0.6 + r() * 0.6); } // Bogor
    for (let i = 0; i < 1300; i++) { const s = r() < 0.5 ? -1 : 1, x = s * (1400 + r() * r() * 3800), z = 1500 + r() * 650; put(x, 12 + (2150 - z) * 0.05, z, r() < 0.7 ? GOLD : WARM, 0.7); }
    for (let i = 0; i < 420; i++) { const x = gauss() * 1000, z = -960 + gauss() * 130; put(x, terr(x, z) + 5, z, GOLD, 0.8); } for (let i = 0; i < 260; i++) { const x = gauss() * 1200, z = shore(x) + 60 + r() * 90; put(x, terr(x, z) + 5, z, r() < 0.7 ? GOLD : WHITE, 0.8); } // Cikidang and the south coast
    for (let i = 0; i < 26; i++) put(gauss() * 3800, 5, WALL + 200 + r() * 1500, pick([WHITE, GOLD, RED]), 1.2); for (let i = 0; i < 22; i++) put(gauss() * 1100, 6, shore(0) - 250 - r() * 900, WHITE, 1.3); // ships and fishing boats
    for (let i = 0; i < 520; i++) { const d = r() < 0.5 ? 1 : -1, c = d > 0 ? WHITE : RED, v = 13 + r() * 8; if (i % 3) put(0, 8, pick([2340, 3240, 4275]) + d * 6, c, 1, 0, [d * 2600, 0, v]); else put(pick([-900, 720]) + d * 6, 8, (CITY0 + WALL) / 2, c, 1, 0, [0, d * 1080, v]); }
    const g = new THREE.BufferGeometry(); for (const [k, a] of [['position', P], ['color', C], ['aS', A], ['aV', V]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, 3));
    this.u = { uT: { value: 0 }, uOn: { value: 0 }, uPx: { value: 1 } };
    const m = new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false, toneMapped: false,
      vertexShader: `attribute vec3 color, aS, aV; uniform float uT, uOn, uPx; varying vec3 vC;
        void main(){ vec3 p = position; float L = length(aV.xy); if (L > 0.) p.xz += aV.xy * (2. * fract(aS.y + uT * aV.z / (2. * L)) - 1.);
          float d = distance(p, cameraPosition), a = uOn * smoothstep(380., 900., d) * exp(-d / 5200.) * smoothstep(40., 105., cameraPosition.y);
          a *= aS.z > 0. ? step(.45, fract(uT / aS.z + aS.y)) : .8 + .2 * sin(uT * (1.5 + 4. * aS.y) + aS.y * 90.);
          vec4 q = viewMatrix * vec4(p, 1.); q.xyz *= min(1. - 45. / max(d, 90.), 2450. / max(1., -q.z)); /* in front of their own wall, and inside the far plane */
          gl_Position = projectionMatrix * q; float s = aS.x * 3400. / d; gl_PointSize = uPx * clamp(s, 2., 6.); vC = color * a * min(1.25, .55 + s * .3); if (a < .01) gl_Position = vec4(2., 2., 2., 1.); }`,
      fragmentShader: 'varying vec3 vC; void main(){ float r = length(gl_PointCoord - .5) * 2., k = smoothstep(1., .15, r); gl_FragColor = vec4(vC * k * 1.9, 1.); }' });
    this.points = new THREE.Points(g, m); this.points.frustumCulled = false; this.points.renderOrder = 3; scene.add(this.points);
    // the haze above the city
    const c = document.createElement('canvas'); c.width = 256; c.height = 64; const x = c.getContext('2d'); x.translate(128, 32); x.scale(4, 1); const f = x.createRadialGradient(0, 0, 0, 0, 0, 32); f.addColorStop(0, 'rgba(255,176,96,.75)'); f.addColorStop(0.45, 'rgba(230,130,70,.28)'); f.addColorStop(1, 'rgba(180,90,50,0)'); x.fillStyle = f; x.fillRect(-32, -32, 64, 64);
    this.glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, fog: false, toneMapped: false, transparent: true, opacity: 0 })); this.glow.renderOrder = 2; scene.add(this.glow); this.k = 0;
  }
  update(dt, cam, on) {
    this.k += (on - this.k) * Math.min(1, dt * 2 || 1); const show = this.k > 0.01 && cam.position.x < FAR; this.points.visible = show; this.glow.visible = show && cam.position.z < 2050; if (!show) return;
    this.u.uT.value = (this.u.uT.value + dt) % 3600; this.u.uOn.value = this.k; this.u.uPx.value = Math.max(0.8, this.px || 1); const p = cam.position, dx = 60 - p.x, dz = 3200 - p.z, d = Math.hypot(dx, dz), q = 2300 / d;
    this.glow.position.set(p.x + dx * q, p.y + (30 - p.y) * q + 60, p.z + dz * q); const w = 5200 * Math.max(0.7, Math.min(1.5, q)); this.glow.scale.set(w, w * 0.15, 1); this.glow.material.opacity = 0.6 * this.k * Math.min(1, Math.max(0, (2050 - p.z) / 700));
  }
}
// a clear night: dark blue sky, stars, a moon. Works on the half float data of a cloudy sky, whose clouds stay faintly visible
export function nightSky(d, W, H) {
  const F = THREE.DataUtils.fromHalfFloat, T = THREE.DataUtils.toHalfFloat, r = rng(77); let s = 0, n = 0; for (let y = 0; y < H / 2; y += 6) for (let x = 0; x < W; x += 6) { s += F(d[(y * W + x) * 4 + 1]); n++; } s /= n;
  for (let y = 0; y < H; y++) { const e = 1 - y / (H / 2), h = e > 0 ? Math.exp(-e * 5) : Math.max(0.25, 1 + e * 8), b = e > 0 ? [0.006 + 0.034 * h, 0.012 + 0.036 * h, 0.036 + 0.042 * h] : [0.03 * h, 0.036 * h, 0.05 * h]; for (let x = 0; x < W; x++) { const i = (y * W + x) * 4, c = e > 0 ? 0.62 + 0.38 * Math.min(2, F(d[i + 1]) / s) : 1; for (let k = 0; k < 3; k++) d[i + k] = T(b[k] * c); } }
  for (let i = 0; i < 1500; i++) { const y = Math.floor(Math.acos(r()) / Math.PI * H), x = Math.floor(r() * W), v = 0.03 + 0.34 * r() ** 6, w = r(), o = (y * W + x) * 4; if (y > H * 0.47) continue; d[o] = T(v * (0.8 + 0.3 * w)); d[o + 1] = T(v * 0.95); d[o + 2] = T(v * (1.2 - 0.3 * w)); }
  const mx = Math.floor(W * 0.3), my = Math.floor(H * 0.27), R = H * 0.0065; for (let y = -60; y <= 60; y++) for (let x = -60; x <= 60; x++) { const q = Math.hypot(x, y), o = ((my + y) * W + mx + x) * 4, v = q < R ? 2 : 0.05 * Math.exp(-(q - R) / 9); for (let k = 0; k < 3; k++) d[o + k] = T(F(d[o + k]) + v * [0.95, 0.97, 1][k]); }
}
