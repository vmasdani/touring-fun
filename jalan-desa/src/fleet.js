// Loads the baked vehicle and character models and draws them instanced, with two detail levels, contact shadows and lamps.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { platGeo, platMat, platMatrix } from './plat.js';
// tail = [x, y] of a rear lamp, lamp = [x, y] of a headlamp
export const TYPES = {
  avanza: { tail: [0.5, 0.92], lamp: [0.65, 0.78], tint: 1 }, mikrolet: { tail: [0.76, 1.08], lamp: [0.6, 0.78] }, pajero: { tail: [0.8, 1.0], lamp: [0.68, 0.9] }, bus: { tail: [1.08, 1.35], lamp: [0.95, 0.75] },
  // the next row was made by tools/kendaraan.py
  kiri: { tail: [0.59, 0.87], lamp: [0.57, 0.67], tint: 1 }, urban: { tail: [0.59, 0.98], lamp: [0.52, 0.78], tint: 1 }, ace: { tail: [0.58, 0.84], lamp: [0.52, 0.7], tint: 1 }, carter: { tail: [0.54, 0.77], lamp: [0.67, 0.62], tint: 1 }, shvan: { tail: [0.7, 0.8], lamp: [0.62, 0.84], tint: 1 }, conquer: { tail: [0.71, 0.77], lamp: [0.59, 0.79], tint: 1 },
  truk_lct95: { tail: [0.75, 0.59], lamp: [0.88, 0.82] }, truk_lct07: { tail: [0.76, 0.61], lamp: [0.77, 0.91] }, truk_dump: { tail: [0.95, 1.0], lamp: [0.95, 0.8] },
  m_cub: { moto: 1, tail: [0, 0.62], lamp: [0, 0.93] }, m_ola: { moto: 1, tail: [0, 0.72], lamp: [0, 0.98] }, m_nmax: { moto: 1, tail: [0, 0.75], lamp: [0, 0.8] }, m_vino: { moto: 1, tail: [0, 0.54], lamp: [0, 0.83] }, m_pulsar: { moto: 1, tail: [0, 0.95], lamp: [0, 0.95] },
  o1: { still: 1 }, o2: { still: 1 }, o3: { still: 1 }, o4: { still: 1 }, bensin: { still: 1 },
  w_kursi: { still: 1 }, // plastic garden chair, faces +z, seat 0.45 m high
  w_kucing: { still: 1 }, // sitting tuxedo cat, 0.42 m to the ears, faces +z
  w_warung: { still: 1, big: 1 }, w_kayu: { still: 1, big: 1 }, w_toko: { still: 1, big: 1 }, w_padang: { still: 1, big: 1 }, w_bakso: { still: 1, big: 1 }, w_lele: { still: 1, big: 1 },
};
const gl = new GLTFLoader(), tl = new THREE.TextureLoader(), DIR = 'assets/models/', MAX = 40, SOROT = 96; // SOROT: most patches of lamp light on the road at once
// Wheels: _wheel holds the axle (y, z) of every vertex that turns, 0 for the rest. The way rolled comes per instance (aSpin) or per material (m.spin), in metres; y is also the radius.
// At speed the shown rotation is held back, otherwise the spokes seem to stand still or turn backwards at 60 pictures a second.
export const rolled = (v, dt) => 5.5 * Math.tanh(v / 5.5) * dt;
export function material(map, front) {
  const m = new THREE.MeshStandardMaterial({ map, vertexColors: true, side: front ? THREE.FrontSide : THREE.DoubleSide, envMapIntensity: 1.1 });
  const spin = (m.spin = { value: 0 }), setir = (m.setir = { value: new THREE.Vector4() }); // setir: the front wheel steers (a player's bike; roda() in main.js fills it): x the angle in rad (above 0: to the left), y the radius of the front wheel, which is the height of its axle, z where the axle is, w the wheelbase
  // What turns is what lies round the front axle in the view from the side, whatever it is: wheel, brake, the bottom of the fork and a mudguard close to the tyre, all of it up to 4.5 cm outside the tyre and nothing beyond 9 cm. The axis goes through the axle, 25.8 degrees back from upright. Handlebar and upper fork stay: they would need marks in every model and a rider whose arms follow.
  m.onBeforeCompile = (s) => {
    s.uniforms.uSpin = spin; s.uniforms.uSetir = setir; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 _wheel; uniform float uSpin; uniform vec4 uSetir;\nfloat setirW(vec3 p){ return 1.-smoothstep(uSetir.y+.045,uSetir.y+.09,length(p.yz-uSetir.yz)); } vec3 setirR(vec3 p,float a){ const vec3 d=vec3(0.,.9004,-.435); float c=cos(a), s=sin(a); return p*c+cross(d,p)*s+d*dot(d,p)*(1.-c); }\n#ifdef USE_INSTANCING\nattribute float aSpin;\n#endif\nvec2 roll(vec2 p){ float a=uSpin;\n#ifdef USE_INSTANCING\na=aSpin;\n#endif\na/=_wheel.x; float c=cos(a), s=sin(a); return vec2(p.x*c-p.y*s,p.x*s+p.y*c); }').replace('#include <beginnormal_vertex>', '#include <beginnormal_vertex>\nif(_wheel.x>0.) objectNormal.yz=roll(objectNormal.yz); if(uSetir.x!=0.){ float sw=setirW(position); if(sw>0.) objectNormal=setirR(objectNormal,uSetir.x*sw); }').replace('#include <begin_vertex>', '#include <begin_vertex>\nif(_wheel.x>0.) transformed.yz=roll(transformed.yz-_wheel)+_wheel; if(uSetir.x!=0.){ float sw=setirW(position); if(sw>0.){ vec3 so=vec3(0.,uSetir.yz); transformed=setirR(transformed-so,uSetir.x*sw)+so; } }');
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 uv1; varying vec2 vRM; varying vec3 vTint;\n#ifdef USE_INSTANCING\nattribute vec3 aTint;\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRM=uv1; vTint=vec3(1.);\n#ifdef USE_INSTANCING\nvTint=aTint;\n#endif');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRM; varying vec3 vTint;').replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb*=mix(vTint,vec3(1.),step(.5,vColor.a));').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRM.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vRM.y;');
  }; return m;
}
export async function loadModel(name, texName = name) {
  const [g, t] = await Promise.all([gl.loadAsync(DIR + name + '.glb'), tl.loadAsync(DIR + texName + '.jpg')]); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const L = []; g.scene.traverse((o) => { if (o.isMesh) L.push(o.geometry); }); const u = g.scene.userData; return { L, size: u, mat: material(t, u.front) };
}
export class Fleet {
  constructor(scene) { this.scene = scene; this.T = {}; this.lod = 42; }
  async load(tick) {
    await Promise.all(Object.keys(TYPES).map(async (n) => {
      const m = await loadModel(n, TYPES[n].tex), t = (this.T[n] = { ...TYPES[n], ...m.size, name: n, meshes: [] }); if (t.moto) { t.plat = platMatrix(n.replace(/^m_|_s$/g, '')); t.plat2 = platMatrix(n.replace(/^m_|_s$/g, ''), 1); }
      m.L.slice(0, 2).forEach((g) => { g.setAttribute('aTint', new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3).fill(1), 3)); g.setAttribute('aSpin', new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1)); const q = new THREE.InstancedMesh(g, m.mat, MAX); q.castShadow = true; q.receiveShadow = false; q.frustumCulled = false; q.count = 0; this.scene.add(q); t.meshes.push(q); }); if (!t.still) t.tiny = this.small(m, t); if (t.moto && !n.endsWith('_s')) this.bare(m, t); tick();
    }));
    this.pl = new THREE.InstancedMesh(platGeo(), platMat(), 160); this.pl.frustumCulled = false; this.pl.count = 0; this.scene.add(this.pl); // number plates of the motorcycles near the camera, all in one draw
    const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), im = g.createImageData(128, 128);
    for (let y = 0; y < 128; y++) for (let x = 0; x < 128; x++) { const f = (v) => { const u = Math.abs(v / 63.5 - 1); return 1 - Math.min(1, Math.max(0, (u - 0.55) / 0.45)); }, a = f(x) * f(y); im.data[(y * 128 + x) * 4 + 3] = 255 * a * a * (3 - 2 * a); } g.putImageData(im, 0, 0);
    this.blob = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: 0, transparent: true, opacity: 0.72, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), 400); this.blob.frustumCulled = false; this.blob.renderOrder = 1; this.scene.add(this.blob);
    // Light that the lamps throw on the road at night: a soft red patch behind a vehicle (stronger while it brakes) and a pale one ahead of it, all in one draw. Added to the picture like the glows: nothing here is a light.
    { const g = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2); this.sc = new THREE.InstancedBufferAttribute(new Float32Array(SOROT * 4), 4); this.sc.setUsage(THREE.DynamicDrawUsage); g.setAttribute('c', this.sc);
      this.sr = new THREE.InstancedMesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, // adds the colour and leaves the alpha of the picture (its brightness, pasca.js) alone
        vertexShader: 'attribute vec4 c; varying vec4 v; varying vec2 u; void main(){ v=c; u=position.xz*2.; gl_Position=projectionMatrix*viewMatrix*modelMatrix*instanceMatrix*vec4(position,1.); }',
        fragmentShader: 'varying vec4 v; varying vec2 u; void main(){ float r=dot(u,u); if(r>=1.) discard; float a=1.-r; gl_FragColor=vec4(v.rgb*(a*a*v.a),1.); }' }), SOROT); this.sr.instanceMatrix.setUsage(THREE.DynamicDrawUsage); this.sr.frustumCulled = false; this.sr.renderOrder = 2; this.sr.count = 0; this.scene.add(this.sr); }
    const q = new THREE.InstancedBufferGeometry(); q.index = new THREE.BufferAttribute(new Uint16Array([0, 1, 2, 0, 2, 3]), 1); q.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
    this.gp = new THREE.InstancedBufferAttribute(new Float32Array(1600), 4); this.gc = new THREE.InstancedBufferAttribute(new Float32Array(1600), 4); q.setAttribute('p', this.gp); q.setAttribute('c', this.gc);
    this.glow = new THREE.Mesh(q, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: `attribute vec4 p,c; varying vec4 v; varying vec2 u; void main(){ v=c; u=position.xy; vec4 m=viewMatrix*vec4(p.xyz,1.); float D=length(m.xyz); m.xyz*=1.-.25/D; float z=p.w*(1.+D*.012); v.a*=exp(-D*D*.0000022); m.xy+=position.xy*z; gl_Position=projectionMatrix*m; }`,
      fragmentShader: `varying vec4 v; varying vec2 u; void main(){ float r=length(u); if(r>1.) discard; float a=exp(-r*r*9.)*.85+exp(-r*r*70.)*1.6; a*=1.-r*r; vec3 k=mix(v.rgb,vec3(1.),smoothstep(.9,2.2,a)*.55); gl_FragColor=vec4(k*a*v.a,1.);
      #include <colorspace_fragment>
      }` })); this.glow.frustumCulled = false; this.glow.renderOrder = 5; this.scene.add(this.glow);
  }
  // a parked motorcycle has nobody on it: the same model without the rider, whose parts lie in their own tiles of the picture (and the helmet above everything)
  bare(m, t) {
    const row = (u, v) => v > 0.668, seat = { m_vino: (u, v) => (u > 0.667 && v > 0.334 && v < 0.667) || (u < 0.333 && v > 0.667), m_nmax: (u, v) => u < 0.5 && v > 0.5, m_cub: row, m_ola: row }[t.name] || ((u, v) => u < 0.664 && v > 0.668), b = (this.T['parkir_' + t.name] = { ...t, meshes: [] }), L = m.L.slice(0, 2).map((g) => {
      const h = new THREE.BufferGeometry(), I = g.index.array, u = g.attributes.uv, p = g.attributes.position, O = []; for (const k in g.attributes) if (k[0] !== 'a') h.setAttribute(k, g.attributes[k]);
      for (let i = 0; i < I.length; i += 3) { const a = I[i], c = I[i + 1], d = I[i + 2]; if (seat((u.getX(a) + u.getX(c) + u.getX(d)) / 3, (u.getY(a) + u.getY(c) + u.getY(d)) / 3) || Math.min(p.getY(a), p.getY(c), p.getY(d)) > 1.3) continue; O.push(a, c, d); } h.setIndex(O);
      h.setAttribute('aTint', new THREE.InstancedBufferAttribute(new Float32Array(MAX * 3).fill(1), 3)); h.setAttribute('aSpin', new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1)); const q = new THREE.InstancedMesh(h, m.mat, MAX); q.castShadow = true; q.frustumCulled = false; q.count = 0; this.scene.add(q); b.meshes.push(q); return h; }); b.tiny = this.small({ L, mat: m.mat }, b);
  }
  // third level for vehicles far away: corners closer together than `c` metres become one, coloured from the picture; without shadow
  small(m, t) {
    const g = m.L[m.L.length - 1], p = g.attributes.position, u = g.attributes.uv, I = g.index.array, im = m.mat.map.image, S = 128, cv = document.createElement('canvas'); cv.width = cv.height = S; const x = cv.getContext('2d', { willReadFrequently: true }); x.drawImage(im, 0, 0, S, S); const D = x.getImageData(0, 0, S, S).data, c = t.moto ? 0.17 : t.l > 5.5 ? 0.6 : 0.4, C = new Map(), id = new Uint32Array(p.count), col = new THREE.Color(), O = [];
    for (let i = 0; i < p.count; i++) { const k = [p.getX(i), p.getY(i) + 0.02, p.getZ(i)].map((v) => Math.round(v / c)).join(), a = C.get(k) || C.set(k, { n: 0, i: C.size, p: [0, 0, 0], c: [0, 0, 0] }).get(k), q = ((Math.min(S - 1, Math.max(0, u.getY(i) * S)) | 0) * S + (Math.min(S - 1, Math.max(0, u.getX(i) * S)) | 0)) * 4; col.setRGB(D[q] / 255, D[q + 1] / 255, D[q + 2] / 255, THREE.SRGBColorSpace); a.n++; a.p[0] += p.getX(i); a.p[1] += p.getY(i); a.p[2] += p.getZ(i); a.c[0] += col.r; a.c[1] += col.g; a.c[2] += col.b; id[i] = a.i; }
    const seen = new Set(); for (let i = 0; i < I.length; i += 3) { const a = id[I[i]], b = id[I[i + 1]], d = id[I[i + 2]], k = [a, b, d].sort((q, w) => q - w).join(); if (a === b || b === d || a === d || seen.has(k)) continue; seen.add(k); O.push(a, b, d); }
    const V = [...C.values()], h = new THREE.BufferGeometry(); h.setAttribute('position', new THREE.Float32BufferAttribute(V.flatMap((v) => v.p.map((q) => q / v.n)), 3)); h.setAttribute('color', new THREE.Float32BufferAttribute(V.flatMap((v) => v.c.map((q) => q / v.n)), 3)); h.setIndex(O); h.computeVertexNormals();
    const q = new THREE.InstancedMesh(h, (this.plain ||= new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.5, side: THREE.DoubleSide })), MAX); if (t.tint) q.setColorAt(0, col.set(0xffffff)); q.frustumCulled = false; q.count = 0; this.scene.add(q); t.meshes.push(q); return q;
  }
  begin(cam, fwd) { for (const k in this.T) for (const m of this.T[k].meshes) m.count = 0; this.nb = this.ng = this.np = this.ns = 0; this.cam = cam; this.fwd = fwd; }
  lampAt(m, x, y, z, size, r, g, b, a) { if (this.ng >= 400 || a <= 0.01) return; _v.set(x, y, z).applyMatrix4(m); const i = this.ng++ * 4, P = this.gp.array, C = this.gc.array; P[i] = _v.x; P[i + 1] = _v.y; P[i + 2] = _v.z; P[i + 3] = size; C[i] = r; C[i + 1] = g; C[i + 2] = b; C[i + 3] = a; }
  // m: the vehicle on the ground, z: metres ahead of its middle, w and l: size of the patch, then colour and strength on the screen (0.1 is clearly seen at night)
  sorot(m, z, w, l, r, g, b, a) { if (this.ns >= SOROT || a <= 0.004) return; _m.makeScale(w, 1, l).setPosition(0, 0.045, z); _m.premultiply(m); this.sr.setMatrixAt(this.ns, _m); this.sc.setXYZW(this.ns++, r, g, b, a); }
  shadow(m, w, l) { if (this.nb >= 400) return; _m.makeScale(w, 1, l).setPosition(0, 0.035, 0); _m.premultiply(m); this.blob.setMatrixAt(this.nb++, _m); }
  // o: { brake, lamp, tint, sein, day }
  draw(type, m, o = {}) {
    if (o.parked && type[0] === 'm' && this.T['parkir_' + type.replace(/_s$/, '')]) { type = 'parkir_' + type.replace(/_s$/, ''); m = _p.multiplyMatrices(m, LEAN); } // on its side stand
    const t = this.T[type], e = m.elements, dx = e[12] - this.cam.x, dz = e[14] - this.cam.z, D = Math.hypot(dx, dz), front = dx * this.fwd.x + dz * this.fwd.z; if (front < -22 || D > 900) return; if (t.still && D > (t.big ? 420 : 260)) return;
    const lod = D < (o.parked && !t.still ? (t.moto ? 11 : 17) : t.moto ? this.lod * 0.7 : t.big ? 38 : t.still ? 18 : this.lod) ? 0 : t.tiny ? (D < (t.moto ? 62 : 95) ? t.meshes.length - 2 : t.meshes.length - 1) : t.meshes.length - 1, q = t.meshes[lod]; if (o.parked && t.moto && D > 210) return; if (q.count < MAX && q === t.tiny) { q.setMatrixAt(q.count, m); if (t.tint) { q.setColorAt(q.count, _c.set(o.tint ?? 0xffffff)); q.instanceColor.needsUpdate = true; } q.count++; } else if (q.count < MAX) { q.setMatrixAt(q.count, m); { const a = q.geometry.attributes.aSpin, r = o.roll || 0; if (a.array[q.count] !== r) { a.array[q.count] = r; a.needsUpdate = true; } } if (t.tint) { _c.set(o.tint ?? 0xffffff); const a = q.geometry.attributes.aTint; a.setXYZ(q.count, _c.r, _c.g, _c.b); a.needsUpdate = true; } q.count++; }
    if (t.plat && D < 36 && this.np < 159) { this.pl.setMatrixAt(this.np++, _m.multiplyMatrices(m, t.plat)); if (t.plat2) this.pl.setMatrixAt(this.np++, _m.multiplyMatrices(m, t.plat2)); }
    if (D < 170 && !t.big) this.shadow(m, t.still ? t.w * 1.3 : t.moto ? 0.75 : t.w * 1.12, t.still ? t.l * 1.4 : t.l * (t.moto ? 1.08 : 1.1)); if (!t.tail || o.parked) return;
    const towards = e[8] * dx + e[10] * dz, b = o.brake || 0 /* 0 to 1; the callers give a switch with a short fade (traffic.js, arus.js), never the strength of the braking */, L = o.lamp || 0; // away from the camera: rear lamps are visible
    if (D < 80) { const n = Math.min(1, Math.max(0, (L - 0.35) / 0.55)) * Math.min(1, (80 - D) / 25); if (n > 0.02) { this.sorot(m, -t.l / 2 - 1.1, t.moto ? 1.5 : t.w + 1.3, 3.4, 1, 0.07, 0.03, n * (0.1 + b * 0.2)); this.sorot(m, t.l / 2 + 5, t.moto ? 2.6 : t.w + 2.4, 10, 1, 0.9, 0.72, n * 0.1); } } // only with the lamps on: by day the sun outshines them
    const xs = t.moto ? [0] : [-1, 1]; for (const k of xs) { if (towards > 0) { this.lampAt(m, k * t.tail[0], t.tail[1], -t.l / 2 - 0.02, 0.24 + b * 0.36, 1, 0.045, 0.02, L * 0.55 + b * 1.1); } else this.lampAt(m, k * t.lamp[0], t.lamp[1], t.l / 2 + 0.02, 0.3 + L * 0.5, 1, 0.9, 0.72, (t.moto ? 0.55 : 0) + L * 0.95); }
    if (o.sein) for (const k of [-1, 1]) if (o.sein === 2 || o.sein === k) { if (towards > 0) this.lampAt(m, k * (t.moto ? 0.17 : t.tail[0] * 1.08), t.tail[1] - 0.05, -t.l / 2 - 0.02, t.moto ? 0.3 : 0.4, 1, 0.42, 0.02, 0.9); else this.lampAt(m, k * (t.moto ? 0.2 : t.lamp[0] * 1.1), t.lamp[1] - 0.06, t.l / 2 + 0.02, t.moto ? 0.28 : 0.36, 1, 0.42, 0.02, 0.9); } // turn signal: 1 left (+x), -1 right, 2 both; at the back or at the front, whichever faces the camera
    if (o.kilat && towards <= 0) for (const k of xs) this.lampAt(m, k * t.lamp[0], t.lamp[1], t.l / 2 + 0.02, t.moto ? 0.9 : 1.1, 1, 0.95, 0.84, 1.5); // high beam flashed at somebody (traffic.js): a brighter glow, no light
  }
  end() { for (const k in this.T) for (const m of this.T[k].meshes) if (m.count) m.instanceMatrix.needsUpdate = true; this.blob.count = this.nb; this.blob.instanceMatrix.needsUpdate = true; this.sr.count = this.ns; if (this.ns) this.sr.instanceMatrix.needsUpdate = this.sc.needsUpdate = true; this.pl.count = this.np; if (this.np) this.pl.instanceMatrix.needsUpdate = true; this.glow.geometry.instanceCount = this.ng; this.gp.needsUpdate = this.gc.needsUpdate = true; }
}
const _v = new THREE.Vector3(), _m = new THREE.Matrix4(), _c = new THREE.Color(), _p = new THREE.Matrix4(), LEAN = new THREE.Matrix4().makeRotationZ(-0.13);
