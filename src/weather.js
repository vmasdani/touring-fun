import * as THREE from 'three';
import { clamp, smoothstep, damp, lerp } from './util.js';
import { PLACES } from './world/map.js';

const skyVert = /* glsl */`
varying vec3 vDir;
void main() {
  vDir = normalize(position);
  vec4 p = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
  gl_Position = p.xyww;
}`;
const skyFrag = /* glsl */`
uniform vec3 uZenith; uniform vec3 uHorizon; uniform vec3 uSunDir; uniform vec3 uSunColor; uniform vec3 uFogColor; uniform vec3 uCloudColor;
uniform float uNight; uniform float uFog; uniform float uTime; uniform float uCloud;
varying vec3 vDir;
float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float s = 0.0, a = 0.5; for (int i = 0; i < 5; i++) { s += a * vnoise(p); p *= 2.03; a *= 0.5; } return s; }
void main() {
  vec3 d = normalize(vDir);
  float h = d.y;
  vec3 col = mix(uHorizon, uZenith, pow(clamp(h, 0.0, 1.0), 0.5));
  if (h < 0.0) col = mix(uHorizon, uHorizon * 0.75, clamp(-h * 4.0, 0.0, 1.0));
  float sd = max(dot(d, uSunDir), 0.0);
  float day = 1.0 - uNight;
  col += uSunColor * (pow(sd, 1400.0) * 6.0 + pow(sd, 14.0) * 0.22) * day * (1.0 - uCloud * 0.6);
  float md = max(dot(d, -uSunDir), 0.0);
  col += vec3(0.85, 0.9, 1.0) * (pow(md, 3000.0) * 3.0 + pow(md, 40.0) * 0.04) * uNight;
  if (h > 0.0) {
    vec3 c = floor(d * 380.0);
    float s = fract(sin(dot(c, vec3(12.9898, 78.233, 37.719))) * 43758.5453);
    col += vec3(step(0.9972, s)) * uNight * min(1.0, h * 4.0) * (1.0 - uCloud);
    vec2 uv = d.xz / (h + 0.12) * 1.6 + vec2(uTime * 0.004, uTime * 0.0015);
    float n = fbm(uv);
    float cov = smoothstep(0.62 - uCloud * 0.35, 0.95 - uCloud * 0.3, n) * smoothstep(0.0, 0.25, h);
    col = mix(col, uCloudColor * (0.85 + 0.25 * n), cov * 0.9);
  }
  col = mix(col, uFogColor, uFog);
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

const C = (h) => new THREE.Color(h);
// keyed by sin(sun elevation)
const KEYS = [
  { e: -0.35, zen: C('#04070f'), hor: C('#0f1626'), sun: C('#9fb4e0'), sunI: 0.28, sky: C('#3a4a70'), gnd: C('#12151c'), hemiI: 0.55 },
  { e: -0.1, zen: C('#141c38'), hor: C('#4a3a52'), sun: C('#ff8a5a'), sunI: 0.12, sky: C('#4a4f7a'), gnd: C('#2a2420'), hemiI: 0.6 },
  { e: 0.02, zen: C('#3a5a94'), hor: C('#ec8048'), sun: C('#ff9050'), sunI: 0.8, sky: C('#9aa8c8'), gnd: C('#5a4a3a'), hemiI: 0.8 },
  { e: 0.16, zen: C('#4a7cc0'), hor: C('#f2c590'), sun: C('#ffd09a'), sunI: 1.9, sky: C('#b8cce6'), gnd: C('#6a5a40'), hemiI: 1.0 },
  { e: 0.42, zen: C('#3e7ed0'), hor: C('#b6d4ea'), sun: C('#fff3e0'), sunI: 2.5, sky: C('#cfe2f5'), gnd: C('#6f6448'), hemiI: 1.15 },
];
function palette(e, out) {
  let a = KEYS[0], b = KEYS[KEYS.length - 1], t = 0;
  if (e <= KEYS[0].e) { a = b = KEYS[0]; }
  else if (e >= b.e) { a = b; }
  else for (let i = 0; i < KEYS.length - 1; i++) if (e >= KEYS[i].e && e < KEYS[i + 1].e) { a = KEYS[i]; b = KEYS[i + 1]; t = (e - a.e) / (b.e - a.e); break; }
  out.zen.copy(a.zen).lerp(b.zen, t); out.hor.copy(a.hor).lerp(b.hor, t); out.sun.copy(a.sun).lerp(b.sun, t);
  out.sky.copy(a.sky).lerp(b.sky, t); out.gnd.copy(a.gnd).lerp(b.gnd, t);
  out.sunI = lerp(a.sunI, b.sunI, t); out.hemiI = lerp(a.hemiI, b.hemiI, t);
  return out;
}

export const WEATHERS = ['sunny', 'foggy', 'rain'];
export const WEATHER_LABEL = { sunny: 'Cerah', foggy: 'Berkabut', rain: 'Hujan' };
const TARGETS = {
  sunny: { fog: 0.0, rain: 0, cloud: 0.25 },
  foggy: { fog: 1.0, rain: 0, cloud: 0.85 },
  rain: { fog: 0.45, rain: 1, cloud: 1.0 },
};

export class Environment {
  constructor(scene, renderer) {
    this.scene = scene; this.renderer = renderer;
    this.time = 7.0; // hours
    this.timeScale = 1 / 60; // game hours per real second (24 min day)
    this.weather = 'sunny';
    this.autoWeather = true;
    this.weatherTimer = 240;
    this.cur = { fog: 0, rain: 0, cloud: 0.25 };
    this.night = 0;
    this.mist = 0;
    this.pal = { zen: new THREE.Color(), hor: new THREE.Color(), sun: new THREE.Color(), sky: new THREE.Color(), gnd: new THREE.Color(), sunI: 1, hemiI: 1 };

    this.sun = new THREE.DirectionalLight(0xffffff, 2.5);
    this.sun.castShadow = true;
    this.sun.shadow.mapSize.set(2048, 2048);
    const sc = this.sun.shadow.camera;
    sc.left = -75; sc.right = 75; sc.top = 75; sc.bottom = -75; sc.near = 1; sc.far = 700;
    this.sun.shadow.bias = -0.0004;
    this.sun.shadow.normalBias = 0.04;
    scene.add(this.sun, this.sun.target);
    this.hemi = new THREE.HemisphereLight(0xcfe2f5, 0x6f6448, 1.1);
    scene.add(this.hemi);

    this.skyMat = new THREE.ShaderMaterial({
      vertexShader: skyVert, fragmentShader: skyFrag, side: THREE.BackSide, depthWrite: false, fog: false,
      uniforms: {
        uZenith: { value: new THREE.Color() }, uHorizon: { value: new THREE.Color() }, uSunDir: { value: new THREE.Vector3(0, 1, 0) },
        uSunColor: { value: new THREE.Color() }, uFogColor: { value: new THREE.Color() }, uCloudColor: { value: new THREE.Color() },
        uNight: { value: 0 }, uFog: { value: 0 }, uTime: { value: 0 }, uCloud: { value: 0.3 },
      },
    });
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 16), this.skyMat);
    this.sky.renderOrder = -10;
    this.sky.frustumCulled = false;
    scene.add(this.sky);
    // image-based lighting from the same sky shader
    this.pmrem = new THREE.PMREMGenerator(renderer);
    this.envScene = new THREE.Scene();
    this.envScene.add(new THREE.Mesh(this.sky.geometry, this.skyMat));
    this.envTimer = 0; this.envRT = null;
    this.ibl = true;
    scene.fog = new THREE.Fog(0xb6d4ea, 200, 1600);

    // rain streaks
    const N = 1600;
    const pos = new Float32Array(N * 6);
    this.rainSeed = new Float32Array(N * 3);
    for (let i = 0; i < N; i++) { this.rainSeed[i * 3] = Math.random(); this.rainSeed[i * 3 + 1] = Math.random(); this.rainSeed[i * 3 + 2] = Math.random(); }
    const rg = new THREE.BufferGeometry();
    rg.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    this.rain = new THREE.LineSegments(rg, new THREE.LineBasicMaterial({ color: 0xaab6c4, transparent: true, opacity: 0, depthWrite: false }));
    this.rain.frustumCulled = false;
    scene.add(this.rain);
    this.rainT = 0;
    this.sunDir = new THREE.Vector3();
  }
  setWeather(w) { this.weather = w; this.weatherTimer = 200 + Math.random() * 300; }
  cycleWeather() { const i = WEATHERS.indexOf(this.weather); this.setWeather(WEATHERS[(i + 1) % WEATHERS.length]); return this.weather; }
  localMist(x, z, y) {
    let m = smoothstep(140, 230, y) * 0.55;
    for (const p of PLACES) {
      if (!p.mist) continue;
      const d = Math.hypot(p.x - x, p.z - z);
      if (d < p.r * 1.6) m = Math.max(m, p.mist * (1 - smoothstep(p.r * 0.7, p.r * 1.6, d)));
    }
    // mist is thicker in the morning and evening
    const hr = this.time;
    const tod = hr < 9 ? 1 : hr < 15 ? 0.55 : hr < 19 ? 0.85 : 0.7;
    return m * tod;
  }
  update(dt, focus, cam) {
    this.time = (this.time + dt * this.timeScale) % 24;
    if (this.autoWeather) {
      this.weatherTimer -= dt;
      if (this.weatherTimer <= 0) {
        const u = Math.random();
        this.setWeather(u < 0.55 ? 'sunny' : u < 0.8 ? 'foggy' : 'rain');
      }
    }
    const T = TARGETS[this.weather];
    const k = 0.15; // ~20 s blend
    this.cur.fog = damp(this.cur.fog, T.fog, k, dt);
    this.cur.rain = damp(this.cur.rain, T.rain, k, dt);
    this.cur.cloud = damp(this.cur.cloud, T.cloud, k, dt);
    this.mist = damp(this.mist, this.localMist(focus.x, focus.z, focus.y), 0.4, dt);

    const th = ((this.time - 6) / 12) * Math.PI;
    this.sunDir.set(Math.cos(th), Math.sin(th), 0.3).normalize();
    const e = this.sunDir.y;
    const P = palette(e, this.pal);
    this.night = smoothstep(0.04, -0.14, e);
    const fogA = Math.max(this.cur.fog, this.mist * 0.75);
    const rain = this.cur.rain;
    const dim = 1 - 0.35 * Math.max(fogA, rain) - 0.15 * this.cur.cloud;
    const grey = new THREE.Color(0xc9d0d3).multiplyScalar(lerp(1, 0.13, this.night) * (1 - rain * 0.3));
    const fogColor = P.hor.clone().lerp(grey, clamp(Math.max(fogA, rain * 0.8), 0, 1));

    // sky
    const u = this.skyMat.uniforms;
    u.uZenith.value.copy(P.zen).lerp(grey, rain * 0.8);
    u.uHorizon.value.copy(P.hor).lerp(grey, rain * 0.7);
    u.uSunDir.value.copy(this.sunDir);
    u.uSunColor.value.copy(P.sun);
    u.uFogColor.value.copy(fogColor);
    u.uFog.value = clamp(fogA * 0.95, 0, 1);
    u.uNight.value = this.night;
    u.uTime.value += dt;
    u.uCloud.value = this.cur.cloud;
    u.uCloudColor.value.copy(P.sky).lerp(P.hor, 0.3).multiplyScalar(lerp(1.05, 0.12, this.night) * (1 - rain * 0.45));
    this.sky.position.copy(cam.position);
    this.envTimer -= dt;
    if (this.ibl && this.envTimer <= 0) {
      this.envTimer = 2.5;
      const old = this.envRT;
      this.envRT = this.pmrem.fromScene(this.envScene, 0, 1, 4000);
      this.scene.environment = this.envRT.texture;
      if (old) old.dispose();
    }
    if (!this.ibl && this.scene.environment) this.scene.environment = null;

    // fog
    const far = lerp(1600, 135, fogA) * lerp(1, 0.3, rain * (1 - fogA));
    const near = lerp(160, 10, Math.max(fogA, rain * 0.6));
    this.scene.fog.color.copy(fogColor);
    this.scene.fog.near = near; this.scene.fog.far = Math.max(far, near + 40);
    this.renderer.setClearColor(fogColor);
    this.fogFar = this.scene.fog.far;

    // lights
    const lightDir = e > -0.06 ? this.sunDir : this.sunDir.clone().negate();
    this.sun.color.copy(P.sun);
    this.sun.intensity = P.sunI * (this.ibl ? 1.25 : 1) * dim * (e > -0.06 ? smoothstep(-0.06, 0.03, e) : smoothstep(-0.06, -0.2, e));
    this.hemi.color.copy(P.sky); this.hemi.groundColor.copy(P.gnd);
    this.hemi.intensity = P.hemiI * lerp(1, 1.1, fogA) * (1 - rain * 0.2) * (this.ibl ? lerp(0.35, 1.0, this.night) : 1);
    this.scene.environmentIntensity = (this.ibl ? 0.85 : 0) * (1 - rain * 0.25);
    this.sun.position.set(focus.x + lightDir.x * 300, focus.y + lightDir.y * 300, focus.z + lightDir.z * 300);
    this.sun.target.position.set(focus.x, focus.y, focus.z);
    this.sun.castShadow = this.sun.intensity > 0.15 && this.shadowsEnabled !== false;

    // rain
    this.rain.material.opacity = rain * 0.5;
    this.rain.visible = rain > 0.02;
    if (this.rain.visible) {
      this.rainT += dt;
      const pos = this.rain.geometry.attributes.position.array;
      const s = this.rainSeed;
      const cx = cam.position.x, cy = cam.position.y, cz = cam.position.z;
      for (let i = 0; i < s.length / 3; i++) {
        const fall = (s[i * 3 + 1] + this.rainT * (0.9 + s[i * 3 + 2] * 0.3)) % 1;
        const x = cx + (s[i * 3] - 0.5) * 60, z = cz + (s[i * 3 + 2] - 0.5) * 60;
        const y = cy + 18 - fall * 32;
        pos[i * 6] = x; pos[i * 6 + 1] = y; pos[i * 6 + 2] = z;
        pos[i * 6 + 3] = x + 0.08; pos[i * 6 + 4] = y - 0.9; pos[i * 6 + 5] = z + 0.05;
      }
      this.rain.geometry.attributes.position.needsUpdate = true;
    }
  }
  get clock() {
    const h = Math.floor(this.time), m = Math.floor((this.time - h) * 60);
    return String(h).padStart(2, '0') + ':' + String(m).padStart(2, '0');
  }
}
