import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { loadTextures, shared as matShared } from './materials.js';
import { buildRoadNetwork, RoadRenderer, roadById, roadQuery, nightMats, nearestOnRoads } from './world/roads.js';
import { TerrainManager } from './world/terrain.js';
import { placeStops, nearestStop } from './world/stops.js';
import { placeLandmarks, updateLandmarks } from './world/landmarks.js';
import { placeFerries, nearestPier } from './world/ferry.js';
import { Water } from './world/water.js';
import { nightWindowMat } from './world/scatter.js';
import { regionAt, PLACES, TOWNS } from './world/map.js';
import { buildBike, disposeBike, SPECS, BIKE_ORDER, headlightMat, tailMat } from './bike/bikes.js';
import { loadModels, GLBRider, T as MODELS, vehicle as vehicleOf } from './models.js';
import { Rider } from './bike/rider.js';
import { Controller } from './bike/controller.js';
import { Traffic } from './traffic.js';
import { ChaseCam, PhotoCam } from './camera.js';
import { Environment, WEATHER_LABEL } from './weather.js';
import { AudioSys } from './audio.js';
import { Radio } from './radio.js';
import { UI } from './ui.js';
import * as input from './input.js';
import { nextFrame, clamp, lerp } from './util.js';

const $ = (id) => document.getElementById(id);

// ---------------- settings ----------------
const SKEY = 'touringfun.settings.v1';
const settings = Object.assign({ weather: 'auto', day: 24, traffic: 1, shadows: 1, draw: 1750, sfx: 60, radioVol: 70, fps: 0, bike: 'bebek', gfx: 'high' },
  (() => { try { return JSON.parse(localStorage.getItem(SKEY)) || {}; } catch { return {}; } })());
const saveSettings = () => localStorage.setItem(SKEY, JSON.stringify(settings));

// ---------------- renderer / scene ----------------
const canvas = $('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 1.5));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(62, window.innerWidth / window.innerHeight, 0.3, 4500);
scene.add(camera);

const ui = new UI();
const env = new Environment(scene, renderer);
const audio = new AudioSys();
const radio = new Radio(ui);
const chase = new ChaseCam(camera);
const photoCam = new PhotoCam(camera);
const ctrl = new Controller();
let bike = null, rider = null, spec = null, headSpot = null;
let terrain, roadsR, water, traffic;
let state = 'loading'; // loading | start | ride | menu | rest | photo | busy
let restStop = null;

// post-processing: bloom + photo filters, ACES tone mapping in OutputPass
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.0;
const composerRT = new THREE.WebGLRenderTarget(1, 1, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, composerRT);
composer.addPass(new RenderPass(scene, camera));
const bloom = new UnrealBloomPass(new THREE.Vector2(256, 256), 0.22, 0.5, 0.92);
composer.addPass(bloom);
const filterPass = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uMode: { value: 0 }, uTime: { value: 0 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse; uniform int uMode; uniform float uTime; varying vec2 vUv;
    float rnd(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + uTime) * 43758.5453); }
    void main(){
      vec3 c = texture2D(tDiffuse, vUv).rgb;
      float vig = smoothstep(0.95, 0.3, length(vUv - 0.5));
      if (uMode == 1) { c *= vec3(1.12, 1.0, 0.8); c *= mix(0.7, 1.0, vig); }
      else if (uMode == 2) { float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = mix(vec3(l), c, 0.72); c = c * 0.88 + 0.01; c *= 1.0 + (rnd(vUv * 900.0) - 0.5) * 0.18; c *= mix(0.6, 1.0, vig); }
      else if (uMode == 3) { float l = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = vec3(pow(l, 1.1) * 1.1); c *= 1.0 + (rnd(vUv * 700.0) - 0.5) * 0.08; c *= mix(0.55, 1.0, vig); }
      gl_FragColor = vec4(c, 1.0);
    }`,
});
filterPass.enabled = false;
composer.addPass(filterPass);
composer.addPass(new OutputPass());
let photoFilter = 0;
let useComposer = true;
function renderFrame() {
  filterPass.enabled = state === 'photo' && photoFilter > 0;
  filterPass.uniforms.uMode.value = photoFilter;
  filterPass.uniforms.uTime.value = (performance.now() % 1000) / 1000;
  if (useComposer || filterPass.enabled) composer.render();
  else renderer.render(scene, camera);
}

function resize() {
  renderer.setSize(window.innerWidth, window.innerHeight);
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(window.innerWidth, window.innerHeight);
  bloom.setSize(Math.floor(window.innerWidth / 2), Math.floor(window.innerHeight / 2));
}window.addEventListener('resize', resize);
resize();
input.bindMouse(canvas);

// ---------------- bike ----------------
function setBike(id) {
  if (bike) { rider.group.removeFromParent(); scene.remove(bike.root); disposeBike(bike); }
  bike = buildBike(id);
  spec = bike.spec;
  scene.add(bike.root);
  if (!rider) rider = MODELS.man ? new GLBRider() : new Rider();
  bike.lean.add(rider.group);
  posePrep('ride');
  headSpot = new THREE.SpotLight(0xfff1d6, 0, 90, 0.5, 0.55, 1);
  headSpot.position.set(0, 1.0, 0.7);
  headSpot.target.position.set(0, -1.5, 18);
  bike.pitch.add(headSpot, headSpot.target);
  settings.bike = id; saveSettings();
}

let footT = 0, frameDt = 0.016;
function updateBikeVisual() {
  const r = bike.root;
  r.position.set(ctrl.x, ctrl.y, ctrl.z);
  r.rotation.y = ctrl.yaw;
  bike.pitch.rotation.x = -ctrl.pitch;
  // at a standstill the rider puts the left foot down and the bike tips onto it
  const stopF = state === 'photo' ? 0 : Math.max(0, Math.min(1, (2.0 - Math.abs(ctrl.speed)) / 1.6));
  footT += (stopF - footT) * Math.min(1, frameDt * 5);
  bike.lean.rotation.z = ctrl.lean - 0.12 * footT;
  if (rider && rider.footDown) rider.footDown(footT);
  bike.fw.rotation.x = ctrl.wheelRot;
  bike.rw.rotation.x = ctrl.wheelRot;
  const st = -ctrl.steerS * 0.4 / (1 + Math.abs(ctrl.speed) * 0.25);
  bike.steer.rotation.y = st;
  bike.fwPivot.rotation.y = st;
}

// ---------------- world build ----------------
async function build() {
  ui.loading(0.02, 'Loading bikes, rider and cars...');
  ui.loading(0.02, 'Loading textures...');
  await loadTextures((p) => ui.loading(0.02 + p * 0.06), renderer.capabilities.getMaxAnisotropy() >= 8 ? 8 : 4);
  await loadModels((p) => ui.loading(0.08 + p * 0.04));
  ui.loading(0.1, 'Laying out roads...');
  await nextFrame();
  buildRoadNetwork();
  ui.loading(0.2, 'Placing warungs, temples and ferries...');
  await nextFrame();
  placeStops(scene);
  placeLandmarks(scene);
  placeFerries(scene);
  water = new Water(scene);
  traffic = new Traffic(scene);
  terrain = new TerrainManager(scene);
  roadsR = new RoadRenderer(scene);
  applySettings();
  setBike(settings.bike in SPECS ? settings.bike : 'bebek');
  // spawn: Dieng plateau, heading down toward Wonosobo
  const r = roadById('dieng');
  let bi = 0, bd = Infinity;
  for (let i = 0; i < r.n; i++) { const d = (r.x[i] - 520) ** 2 + (r.z[i] + 830) ** 2; if (d < bd) { bd = d; bi = i; } }
  const lat = 1.6; // keep left
  ctrl.place(r.x[bi] + r.tz[bi] * lat, r.z[bi] - r.tx[bi] * lat, Math.atan2(r.tx[bi], r.tz[bi]));
  env.time = 6.6;
  ui.loading(0.3, 'Growing tea and rice terraces...');
  await streamAround(ctrl.x, ctrl.z, (p) => ui.loading(0.3 + p * 0.65));
  updateBikeVisual();
  chase.update(0.016, ctrl, input.actions);
  ui.buildPlaces((x, z) => travelTo(x, z));
  ui.buildStations(radio);
  ui.loading(1);
  ui.ready();
  state = 'start';
}

async function streamAround(x, z, onProgress) {
  let n = 0;
  for (let k = 0; k < 400; k++) {
    const c = terrain.update(x, z, 40);
    const rr = roadsR.update(x, z, 50);
    n += c;
    if (onProgress) onProgress(Math.min(1, n / 90));
    if (c === 0 && rr === 0) break;
    await nextFrame();
  }
}

// ---------------- travel ----------------
async function teleport(x, z, yaw, msg) {
  state = 'busy';
  await ui.fade(true);
  if (msg) ui.toast(msg);
  ctrl.place(x, z, yaw);
  traffic.clear();
  chase.reset();
  await streamAround(x, z);
  updateBikeVisual();
  chase.update(0.016, ctrl, input.actions);
  await ui.fade(false);
  state = 'ride';
  lastPlace = null;
}
function travelTo(x, z) {
  const q = nearestOnRoads(x, z);
  if (!q) return;
  const r = q.road, i = q.i;
  closeMenu();
  const lat = 1.6;
  teleport(r.x[i] + r.tz[i] * lat, r.z[i] - r.tx[i] * lat, Math.atan2(r.tx[i], r.tz[i]), 'Fast travel: ' + r.name);
}
async function takeFerry(p) {
  const t = p.to;
  env.time = (env.time + 0.75) % 24;
  const r = t.road, i = t.i;
  await teleport(r.x[i] + r.tz[i] * 1.6, r.z[i] - r.tx[i] * 1.6, Math.atan2(r.tx[i], r.tz[i]), 'Tiba di ' + t.name);
}

// ---------------- menu ----------------
function openMenu() {
  state = 'menu';
  $('menu').classList.add('show');
  ui.drawBigMap(ctrl.x, ctrl.z, ctrl.yaw);
  ui.buildStations(radio);
}
function closeMenu() {
  $('menu').classList.remove('show');
  if (state === 'menu') state = 'ride';
}
document.querySelectorAll('.tabs button').forEach((b) => {
  b.onclick = () => {
    if (b.dataset.tab === 'resume') { closeMenu(); return; }
    document.querySelectorAll('.tabs button').forEach((x) => x.classList.toggle('on', x === b));
    document.querySelectorAll('.tab').forEach((t) => t.classList.toggle('on', t.dataset.tab === b.dataset.tab));
    if (b.dataset.tab === 'map') ui.drawBigMap(ctrl.x, ctrl.z, ctrl.yaw);
  };
});
$('bigmap').addEventListener('click', (e) => { const [x, z] = ui.bigMapToWorld(e); travelTo(x, z); });
$('saveStations').onclick = () => {
  radio.stations = ui.readStations(); radio.save();
  $('saveMsg').textContent = 'Saved. Press ] to tune in.';
  ui.buildStations(radio);
};
$('radioVol').oninput = (e) => { settings.radioVol = +e.target.value; radio.setVolume(settings.radioVol); saveSettings(); };

function applySettings() {
  $('setWeather').value = settings.weather;
  $('setDay').value = String(settings.day);
  $('setTraffic').value = String(settings.traffic);
  $('setGfx').value = settings.gfx;
  useComposer = settings.gfx !== 'fast';
  renderer.setPixelRatio(settings.gfx === 'fast' ? 1 : Math.min(window.devicePixelRatio, 1.5));
  env.sun.shadow.mapSize.set(settings.gfx === 'fast' ? 1024 : 2048, settings.gfx === 'fast' ? 1024 : 2048);
  if (env.sun.shadow.map) { env.sun.shadow.map.dispose(); env.sun.shadow.map = null; }
  resize();
  $('setShadows').value = String(settings.shadows);
  $('setDraw').value = String(settings.draw);
  $('setSfx').value = String(settings.sfx);
  $('setFps').value = String(settings.fps);
  $('radioVol').value = String(settings.radioVol);
  env.autoWeather = settings.weather === 'auto';
  if (!env.autoWeather) env.setWeather(settings.weather);
  env.timeScale = settings.day > 0 ? 24 / (settings.day * 60) : 0;
  traffic.density = settings.traffic;
  const tv = settings.traffic;
  $('setTrafficLbl').textContent = tv === 0 ? 'Off' : tv < 0.5 ? 'Light' : tv < 1.3 ? 'Medium' : tv < 1.7 ? 'Busy' : 'Very busy';
  renderer.shadowMap.enabled = !!settings.shadows;
  env.shadowsEnabled = !!settings.shadows;
  terrain.range = settings.draw;
  roadsR.range = settings.draw - 50;
  audio.setVolume(settings.sfx / 100);
  radio.setVolume(settings.radioVol);
}
for (const [id, key, num] of [['setGfx', 'gfx', false], ['setWeather', 'weather', false], ['setDay', 'day', true], ['setTraffic', 'traffic', true], ['setShadows', 'shadows', true], ['setDraw', 'draw', true], ['setSfx', 'sfx', true], ['setFps', 'fps', true]]) {
  $(id).addEventListener(id === 'setSfx' || id === 'setTraffic' ? 'input' : 'change', (e) => {
    settings[key] = num ? +e.target.value : e.target.value;
    saveSettings(); applySettings();
    if (key === 'shadows') scene.traverse((o) => { if (o.material) o.material.needsUpdate = true; });
  });
}
$('setTime').addEventListener('input', (e) => { env.time = +e.target.value; });

// ---------------- photo mode ----------------
function enterPhoto() {
  state = 'photo';
  ui.showHud(false);
  $('photo').classList.add('show');
  photoCam.begin(new THREE.Vector3(ctrl.x, ctrl.y + 1, ctrl.z));
  $('phFov').value = String(Math.round(camera.fov));
  $('phTime').value = String(env.time);
  ctrl.speed = 0;
}
function exitPhoto() {
  $('photo').classList.remove('show');
  ui.showHud(hudOn);
  setPose('ride');
  $('phPose').value = 'ride';
  photoFilter = 0; $('phFilter').value = '0';
  camera.fov = chase.baseFov; camera.updateProjectionMatrix();
  state = 'ride';
}
function setPose(p) {
  rider.group.parent && rider.group.parent.remove(rider.group);
  if (p === 'ride') bike.lean.add(rider.group); else { ctrl.lean = 0; bike.root.add(rider.group); }
  posePrep(p);
}
function posePrep(p) { rider.pose(p, rider instanceof GLBRider ? (bike.pose || spec.pose) : spec); }
$('phFov').oninput = (e) => { photoCam.fov = +e.target.value; };
$('phFilter').onchange = (e) => { photoFilter = +e.target.value; };
$('phPose').onchange = (e) => setPose(e.target.value);
$('phTime').oninput = (e) => { env.time = +e.target.value; };
$('phShot').onclick = () => (shotRequested = true);
$('phExit').onclick = () => exitPhoto();
let shotRequested = false;

// ---------------- banners ----------------
let lastPlace = null, lastRegion = null, bannerQueue = [], bannerT = 0, placeT = 0;
function checkPlace() {
  const reg = regionAt(ctrl.x);
  if (reg !== lastRegion) { if (lastRegion) bannerQueue.push([reg.name, 'Selamat datang di']); lastRegion = reg; }
  let best = null;
  for (const p of PLACES) { const d = Math.hypot(p.x - ctrl.x, p.z - ctrl.z); if (d < p.r && (!best || p.r < best.r)) best = p; }
  if (best && best !== lastPlace) { bannerQueue.push([best.name, best.town ? 'Kota' : 'Selamat datang di']); }
  if (best) lastPlace = best;
  else if (lastPlace && Math.hypot(lastPlace.x - ctrl.x, lastPlace.z - ctrl.z) > lastPlace.r * 1.3) lastPlace = null;
}

// ---------------- main loop ----------------
let last = performance.now(), hudOn = true, frameN = 0, fpsAcc = 0, fpsN = 0, fpsShow = 0;
const camFwd = new THREE.Vector3();

function frame(now) {
  requestAnimationFrame(frame);
  const rawDt = (now - last) / 1000;
  last = now;
  const dt = Math.min(0.05, Math.max(0.0001, rawDt));
  frameDt = dt;
  fpsAcc += rawDt; fpsN++;
  if (fpsAcc > 0.5) { fpsShow = Math.round(fpsN / fpsAcc); fpsAcc = 0; fpsN = 0; }
  frameN++;
  if (state === 'loading') return;
  const act = input.pollInput();
  if (TEST) testDrive(act, dt);

  if (state === 'start') {
    if (input.anyInput || TEST) {
      audio.start();
      ui.hideStart(); ui.showHud(true);
      state = 'ride';
      ui.banner('Dataran Tinggi Dieng');
      lastPlace = PLACES.find((p) => p.name === 'Dataran Tinggi Dieng');
      lastRegion = regionAt(ctrl.x);
      if (radio.playable().length) radio.step(1);
      else ui.stationPopup('Radio Off', 'Esc > Radio to add your playlists');
    }
  } else if (state === 'menu') {
    if (act.pressed.has('pause') || act.pressed.has('map')) closeMenu();
    else if (frameN % 2 === 0 && document.querySelector('.tab.on')?.dataset.tab === 'map') ui.drawBigMap(ctrl.x, ctrl.z, ctrl.yaw);
  } else if (state === 'rest') {
    if (act.pressed.has('interact') || act.pressed.has('pause')) { $('rest').classList.remove('show'); state = 'ride'; }
  } else if (state === 'photo') {
    photoCam.update(dt, act);
    if (act.pressed.has('photo') || act.pressed.has('pause')) exitPhoto();
    if (act.pressed.has('shot')) shotRequested = true;
    $('phTime').value = String(env.time);
  } else if (state === 'ride') {
    const p = act.pressed;
    if (p.has('pause')) openMenu();
    else if (p.has('map')) { openMenu(); document.querySelector('.tabs button[data-tab="map"]').click(); }
    if (p.has('photo')) enterPhoto();
    if (p.has('switchBike')) {
      if (Math.abs(ctrl.speed) < 3) { setBike(BIKE_ORDER[(BIKE_ORDER.indexOf(spec.id) + 1) % BIKE_ORDER.length]); ui.toast(spec.name); }
      else ui.toast('Slow down to switch bikes');
    }
    if (p.has('radioNext')) radio.step(1);
    if (p.has('radioPrev')) radio.step(-1);
    if (p.has('radioOff')) radio.tune(-1);
    if (p.has('weather')) { const w = env.cycleWeather(); env.autoWeather = false; settings.weather = w; saveSettings(); $('setWeather').value = w; ui.toast('Cuaca: ' + WEATHER_LABEL[w]); }
    if (p.has('time')) { env.time = (env.time + 1) % 24; ui.toast('Jam ' + env.clock); }
    if (p.has('horn')) audio.horn();
    if (p.has('hud')) { hudOn = !hudOn; ui.showHud(hudOn); }
    if (p.has('camReset')) chase.reset();
    if (p.has('shot')) shotRequested = true;

    if (state === 'ride') {
      ctrl.update(dt, act, spec);
      camera.getWorldDirection(camFwd);
      traffic.update(dt, ctrl, camFwd);
      // interactions
      let promptHtml = null;
      const slow = Math.abs(ctrl.speed) < 2.8;
      const pier = nearestPier(ctrl.x, ctrl.z, 24);
      const stop = !pier && nearestStop(ctrl.x, ctrl.z, 16);
      const btn = input.lastDevice === 'gamepad' ? 'Ⓐ' : 'E';
      if (pier) {
        promptHtml = slow ? `Press <b>${btn}</b>: ${pier.label} 🚢` : `${pier.label}: slow down`;
        if (slow && p.has('interact')) takeFerry(pier);
      } else if (stop) {
        promptHtml = slow ? `Press <b>${btn}</b> to stop at <b>${stop.label}</b>` : null;
        if (slow && p.has('interact')) {
          state = 'rest'; restStop = stop; ctrl.speed = 0;
          audio.chime();
          $('restTitle').textContent = stop.rest;
          $('restItems').textContent = [...stop.items].sort(() => Math.random() - 0.5).slice(0, 3).join(' · ');
          $('rest').classList.add('show');
          env.time = (env.time + 0.33) % 24;
          promptHtml = null;
        }
      }
      if (ctrl.blocked > 0) promptHtml = 'Too deep: the bike can\'t go into the water';
      ui.prompt(promptHtml);
    }
  }

  // world update
  const focus = { x: ctrl.x, y: ctrl.y, z: ctrl.z };
  env.update(dt, focus, camera);
  const n = env.night;
  const fogBoost = Math.max(env.cur.fog, env.cur.rain) * 0.6;
  headlightMat().color.setScalar(0.9 + n * 1.2);
  tailMat().color.setRGB(0.45 + n * 0.9, 0.05, 0.05);
  if (headSpot) headSpot.intensity = 45 * Math.max(n, fogBoost * 0.4);
  nightWindowMat.color.setRGB(lerp(0.03, 1.25, n), lerp(0.035, 0.95, n), lerp(0.04, 0.55, n));
  nightMats.lamp.color.setRGB(lerp(0.45, 1.6, n), lerp(0.45, 1.45, n), lerp(0.45, 1.1, n));
  nightMats.pool.opacity = n * 0.32;
  traffic.setNight(n);
  updateLandmarks(dt, env.time);
  if (state !== 'busy') {
    terrain.update(ctrl.x, ctrl.z, 4);
    roadsR.update(ctrl.x, ctrl.z, 1);
  }
  updateBikeVisual();
  if (state !== 'photo') chase.update(dt, ctrl, act);
  if (TEST && testCam) {
    const a = testT * 0.1;
    camera.position.set(testCam.x + Math.cos(a) * testCam.d, testCam.y + testCam.d * 0.35, testCam.z + Math.sin(a) * testCam.d);
    camera.lookAt(testCam.x, testCam.y + 10, testCam.z);
  }
  water.update(camera, dt);
  // HUD
  ui.tick(dt);
  if (state === 'ride' || state === 'rest') {
    ui.speed(ctrl.kmh, spec.cvt ? 0 : ctrl.gear, spec.short);
    ui.clock(env.clock, WEATHER_LABEL[env.weather] + (env.autoWeather ? '' : ' · manual'));
    if (frameN % 2 === 0) ui.minimap(ctrl.x, ctrl.z, ctrl.yaw, traffic);
    if (frameN % 10 === 0) {
      const q = roadQuery(ctrl.x, ctrl.z, 20);
      ui.roadName(q ? q.road.name + (q.town ? ' · ' + TOWNS[q.town - 1].name : '') : 'Off-road');
    }
    placeT -= dt;
    if (placeT <= 0) { placeT = 0.5; checkPlace(); }
    bannerT -= dt;
    if (bannerT <= 0 && bannerQueue.length) { const [b, s] = bannerQueue.shift(); ui.banner(b, s); bannerT = 4.5; }
  }
  ui.fps(fpsShow, !!settings.fps);
  audio.update(dt, ctrl, spec, env, state === 'menu' || state === 'photo' || state === 'busy' || state === 'start');

  // render
  matShared.time.value += dt;
  renderFrame();
  if (shotRequested) {
    shotRequested = false;
    const url = renderer.domElement.toDataURL('image/png');
    const a = document.createElement('a');
    a.href = url; a.download = 'touring-fun-' + new Date().toISOString().replace(/[:.]/g, '-') + '.png';
    a.click();
    ui.toast('Screenshot saved');
  }
}

// ---------------- dev test mode (?test) ----------------
const TEST = location.search.includes('test');
let testT = 0, testRep = 0;
function gallery() {
  const gs = new THREE.Scene();
  gs.background = new THREE.Color(0x9fb8c8);
  gs.add(new THREE.HemisphereLight(0xffffff, 0x666655, 1.4));
  const dl = new THREE.DirectionalLight(0xffffff, 2); dl.position.set(5, 10, 7); gs.add(dl);
  const ground = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.MeshLambertMaterial({ color: 0x777777 }));
  ground.rotation.x = -Math.PI / 2; gs.add(ground);
  const shots = [];
  const cam = new THREE.PerspectiveCamera(40, camera.aspect, 0.1, 500);
  // bikes with riders
  gs.environment = scene.environment;
  const riders = [];
  BIKE_ORDER.forEach((id, k) => {
    const b = buildBike(id);
    b.root.position.set(0, 0, k * 4);
    const r = new GLBRider();
    b.lean.add(r.group);
    r.pose('ride', b.pose || SPECS[id].pose);
    riders.push([r, b]);
    { const B = r.bones; const w = (n) => { const v = B[n].getWorldPosition(new THREE.Vector3()).sub(b.root.position); return [v.x, v.y, v.z].map((x) => x.toFixed(2)).join(','); }; window.__log && window.__log('pose', id + ' P=' + JSON.stringify(b.pose) + ' hips=' + w('Hips') + ' knee=' + w('LowerLegL') + ' foot=' + w('FootL') + ' upLeg=' + w('UpperLegL') + ' bones=' + Object.keys(B).join('|')); }
    gs.add(b.root);
  });
  const W0 = renderer.domElement.width, H0 = renderer.domElement.height, pr = renderer.getPixelRatio();
  renderer.setScissorTest(true);
  for (const stop of [0, 1]) {
    for (const [r, b] of riders) { r.footDown(stop); b.lean.rotation.z = -0.12 * stop; }
    BIKE_ORDER.forEach((id, k) => {
      const vx = k * W0 / 3;
      renderer.setViewport(vx / pr, 0, W0 / 3 / pr, H0 / pr); renderer.setScissor(vx / pr, 0, W0 / 3 / pr, H0 / pr);
      cam.aspect = (W0 / 3) / H0; cam.fov = 40; cam.updateProjectionMatrix();
      if (stop) cam.position.set(2.2, 1.3, k * 4 + 2.6); else cam.position.set(3.4, 1.1, k * 4);
      cam.lookAt(0, 0.85, k * 4);
      renderer.render(gs, cam);
    });
    shots.push(renderer.domElement.toDataURL('image/jpeg', 0.85));
  }
  renderer.setScissorTest(false);
  resize();
  // vehicles
  const keys = ['car1', 'car2', 'suv', 'hatchback', 'pickup', 'truck', 'minibus', 'van', 'boxtruck', 'bus'];
  keys.forEach((key, k) => {
    const o = vehicleOf(key);
    if (!o) return;
    o.position.set(-54 + k * 12, 0, -20);
    gs.add(o);
    const m = new THREE.Mesh(new THREE.SphereGeometry(0.3), new THREE.MeshBasicMaterial({ color: 0xff0000 }));
    m.position.set(-54 + k * 12, 0.3, -20 + o.userData.size.z / 2 + 0.6); gs.add(m);
  });
  const W = renderer.domElement.width, H = renderer.domElement.height;
  renderer.setScissorTest(true);
  renderer.setClearColor(0x9fb8c8);
  keys.forEach((key, k) => {
    const x = -54 + k * 12;
    const vx = (k % 5) * (W / 5), vy = (k < 5 ? H / 2 : 0);
    renderer.setViewport(vx / renderer.getPixelRatio(), vy / renderer.getPixelRatio(), W / 5 / renderer.getPixelRatio(), H / 2 / renderer.getPixelRatio());
    renderer.setScissor(vx / renderer.getPixelRatio(), vy / renderer.getPixelRatio(), W / 5 / renderer.getPixelRatio(), H / 2 / renderer.getPixelRatio());
    cam.aspect = (W / 5) / (H / 2); cam.fov = 50; cam.updateProjectionMatrix();
    cam.position.set(x + 6, 3, -20 + 9); cam.lookAt(x, 1, -20);
    renderer.render(gs, cam);
  });
  shots.push(renderer.domElement.toDataURL('image/jpeg', 0.8));
  renderer.setScissorTest(false);
  resize();
  return shots;
}
function testDrive(act, dt) {
  testT += dt;
  if (location.search.includes('traffic')) {
    const q = roadQuery(ctrl.x, ctrl.z, 30);
    if (q && state === 'ride') {
      const i = Math.min(q.road.n - 1, q.i + 6);
      const want = Math.atan2(q.road.x[i] + q.road.tz[i] * 1.6 - ctrl.x, q.road.z[i] - q.road.tx[i] * 1.6 - ctrl.z);
      let d = want - ctrl.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
      act.steer = clamp(-d * 2.5, -1, 1); act.throttle = ctrl.kmh < 40 ? 1 : 0;
    }
    if (!testDrive.a && testT > 1) { testDrive.a = 1; travelTo(2620, 1000); }
    if (!testDrive.b && testT > 12) { testDrive.b = 1; chase.dist = 13; chase.orbitPitch = 0.45; }
    for (const [k, tt] of [['c', 14], ['d', 20], ['e', 26]]) if (!testDrive[k] && testT > tt) { testDrive[k] = 1; renderFrame(); window.__log('shot', renderer.domElement.toDataURL('image/jpeg', 0.75)); window.__log('n', String(traffic.list.length) + ' ' + JSON.stringify(traffic.list.map((v) => [v.kind, Math.round(Math.hypot(v.x - ctrl.x, v.z - ctrl.z)), v.road.id, Math.round(v.speed), v.mesh.parent ? 1 : 0, Math.round(v.mesh.position.y - ctrl.y)]).sort((a, b) => a[1] - b[1]).slice(0, 8))); }
    return;
  }
  if (location.search.includes('gallery')) {
    if (!testDrive.g && testT > 1) { testDrive.g = 1; try { for (const s of gallery()) window.__log('shot', s); } catch (e) { console.error('gallery', e); } }
    return;
  }
  // follow the road we are on
  const q = roadQuery(ctrl.x, ctrl.z, 30);
  if (q && state === 'ride') {
    const ahead = { x: 0, z: 0 };
    const i = Math.min(q.road.n - 1, q.i + 6);
    const tx = q.road.x[i] + q.road.tz[i] * 1.6 - ctrl.x, tz = q.road.z[i] - q.road.tx[i] * 1.6 - ctrl.z;
    const want = Math.atan2(tx, tz);
    let d = want - ctrl.yaw; while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI;
    act.steer = clamp(-d * 2.5, -1, 1);
    act.throttle = testDrive.toStop ? 0 : ctrl.kmh < 55 ? 1 : 0.3;
    if (testDrive.toStop) act.steer = 0;
    void ahead;
  }
  if (testT - testRep > 2) {
    testRep = testT;
    const info = renderer.info.render;
    window.__log && window.__log('status', JSON.stringify({ t: testT.toFixed(1), state, x: ctrl.x.toFixed(1), y: ctrl.y.toFixed(1), z: ctrl.z.toFixed(1), kmh: ctrl.kmh.toFixed(0), onRoad: ctrl.onRoad, fps: fpsShow, calls: info.calls, tris: info.triangles, chunks: terrain.chunks.size, traffic: traffic.list.length, time: env.clock, road: q && q.road.id }));
  }
  if (testT > 10 && !testDrive.shot0) {
    testDrive.shot0 = 1;
    renderFrame();
    window.__log && window.__log('shot', renderer.domElement.toDataURL('image/jpeg', 0.7));
  }
  if (testT > 14 && !testDrive.ph) { testDrive.ph = 1; env.time = 20; }
  if (testT > 18 && !testDrive.shot) {
    testDrive.shot = 1;
    renderFrame();
    window.__log && window.__log('shot', renderer.domElement.toDataURL('image/jpeg', 0.7));
    env.time = 10.5;
  }
  // landmark tour
  const TOUR = TEST_TOUR;
  const k = Math.floor((testT - 22) / 7);
  if (testT > 22 && k < TOUR.length && testDrive.k !== k) {
    testDrive.k = k;
    const L = TOUR[k];
    travelTo(L.x, L.z);
    testCam = null;
    setTimeout(() => {
      const lm = L.lm ? window.__lm.find((l) => l.name === L.lm) : null;
      if (lm) testCam = { x: lm.x, y: lm.y, z: lm.z, d: L.d || 80 };
    }, 2500);
  }
  const t2 = testT - 22 - TOUR.length * 7;
  const once = (key, f) => { if (!testDrive[key]) { testDrive[key] = 1; try { f(); } catch (e) { console.error('test step ' + key, e); } window.__log && window.__log('step', key); } };
  if (t2 > 0) once('menu', () => { openMenu(); ui.drawBigMap(ctrl.x, ctrl.z, ctrl.yaw); closeMenu(); });
  if (t2 > 1) once('pcx', () => { ctrl.speed = 0; setBike('matic'); });
  if (t2 > 2) once('photo', () => { ctrl.speed = 0; enterPhoto(); photoFilter = 2; setPose('peace'); });
  if (t2 > 3.5) once('photoShot', () => { renderFrame(); window.__log('shot', renderer.domElement.toDataURL('image/jpeg', 0.7)); });
  if (t2 > 4) once('photoExit', () => exitPhoto());
  if (t2 > 4.5) once('toStop', () => { const s = window.__stops[5]; ctrl.place(s.road.x[s.i], s.road.z[s.i], 0); });
  if (t2 > 6) once('interact', () => { ctrl.speed = 0; act.pressed.add('interact'); });
  if (t2 > 6.5) once('restState', () => window.__log('restState', state));
  if (t2 > 7) once('restEnd', () => act.pressed.add('interact'));
  if (t2 > 8) once('ferry', () => { const p = window.__piers[0]; ctrl.place(p.x, p.z, 0); });
  if (t2 > 9) once('ferryGo', () => { ctrl.speed = 0; act.pressed.add('interact'); });
  if (t2 > 14) once('ferryDone', () => window.__log('afterFerry', JSON.stringify({ x: ctrl.x, z: ctrl.z, state })));
  if (testT > 22 && k < TOUR.length && testT - 22 - k * 7 > 5.5 && testDrive.sk !== k) {
    testDrive.sk = k;
    renderFrame();
    window.__log && window.__log('shot', renderer.domElement.toDataURL('image/jpeg', 0.7));
    window.__log && window.__log('tour', TOUR[k].name);
  }
}
let testCam = null;
const TEST_TOUR = [
  { name: 'Wonosobo', x: 450, z: 420 },
  { name: 'Borobudur', x: 2080, z: 760, lm: 'Borobudur', d: 90 },
  { name: 'Prambanan', x: 3100, z: 1100, lm: 'Prambanan', d: 80 },
  { name: 'Pansela cliffs', x: 3300, z: 1900 },
  { name: 'Monas', x: -4450, z: -1830, lm: 'Monas', d: 120 },
  { name: 'Bromo', x: 6240, z: 130 },
  { name: 'Tanah Lot', x: 9020, z: 760, lm: 'Tanah Lot', d: 70 },
  { name: 'Gilimanuk', x: 8620, z: -420 },
];
window.__tf = { ctrl, env, scene, get state() { return state; } };
import('./world/landmarks.js').then((m) => (window.__lm = m.landmarks));
import('./world/stops.js').then((m) => (window.__stops = m.stops));
import('./world/ferry.js').then((m) => (window.__piers = m.piers));

build().catch((e) => {
  console.error(e);
  ui.loading(0, 'Error: ' + e.message);
});
requestAnimationFrame(frame);
void clamp;
