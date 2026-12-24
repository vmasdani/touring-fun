// Landmarks and towers of Jakarta loaded from files (see CREDITS.md). Where they stand is listed in LOTS of simpang.js.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { LOTS, G0 } from './simpang.js';
import { part, flood } from './monumen.js';
const FAR = { gbk: 1900, peak: 2200, thamrin: 2400, sky: 2000, monas: 1100, hi: 1000, halte: 700 };
let night = { value: 0 };
export async function buildLandmarks(world, add, addBox, lit) {
  night = lit;
  const gl = new GLTFLoader(), kinds = [...new Set(LOTS.map((q) => q[0]))]; world.glow = [];
  await Promise.all(kinds.map(async (k) => {
    let G; try { G = (await gl.loadAsync(`assets/models/jkt_${k}.glb`)).scene; } catch (e) { console.warn('landmark ' + k, e); return; } G.updateMatrixWorld(true); const M = []; G.traverse((o) => { if (o.isMesh) M.push(o); });
    for (const o of M) { const m = o.material; if (m.map) m.map.anisotropy = 8; if (m.emissiveMap) world.glow.push(m); if (k === 'monas') m.color.set(0xb9bfae); if (k === 'thamrin') facade(m); if (k === 'gbk') flood(m, 26, 0.75, 'gbk'); if (k === 'hi') flood(m, 30, 1.9, 'hi'); }
    for (const [kind, x, z, w, l, yaw = 0, y = 0] of LOTS) { if (kind !== k) continue; const A = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, G0 + y, z);
      for (const o of M) { const g = o.geometry.clone().applyMatrix4(new THREE.Matrix4().multiplyMatrices(A, o.matrixWorld)); g.computeBoundingSphere(); const q = add(new THREE.Mesh(g, o.material)); q.castShadow = !o.material.transparent; q.receiveShadow = true; q.userData.far = FAR[k]; world.far.push(q); }
      if (k === 'gbk') for (let i = -4; i <= 4; i++) { const a = (i / 4.5) * 77, b = 65 * Math.sqrt(Math.max(0, 1 - ((Math.abs(i) - 0.5 * Math.sign(Math.abs(i))) / 4.5) ** 2)); addBox(x + a - 8.6, x + a + 8.6, z - b, z + b); } // an oval in slices
      else if (k !== 'hi') addBox(x - w / 2, x + w / 2, z - l / 2, z + l / 2);
      if (k === 'halte') name(world, add, x, z, yaw); if (k === 'monas') monas(world, add, x, z); if (k === 'hi') { const o = add(part({ k: 'w_selamat', p: [x, G0 + 14.85, z], ry: Math.PI, s: 1.12, H: 60, F: 4.2, d: 130, rough: 0.5 })); seen(world, o, x, z, 6, 900); } }
  }));
  world.lit = () => { for (const m of world.glow) m.emissiveIntensity = 0.12 + night.value * 1.1; }; world.lit();
}
// a model with detail levels joins the list of things that are hidden far away
const seen = (world, o, x, z, r, far) => { o.boundingSphere = new THREE.Sphere(new THREE.Vector3(x, G0, z), r); o.userData.far = far; world.far.push(o); };
// The obelisk: 132 m, a cup of 45 m square and the gilded flame. It takes the place of the plain one that city.js still puts there.
function monas(world, add, x, z) {
  for (const o of world.scene.children) if (o.isGroup && o.position.x === x && o.position.z === z && o.children.length > 4) o.visible = false;
  const o = add(part({ k: 'w_monas', p: [x, G0 + 0.05, z], H: 190, F: 1.25, d: 420, rough: 0.55 })); seen(world, o, x, z, 40, 2600);
  for (const [a, b] of [[-6, -44], [-5, -44.6], [7, -46], [14, -40], [-20, -42], [40, -8], [40.8, -7], [44, 9], [-42, 4], [-43, 5], [3, 45], [-9, 43]]) world.items.push({ type: 'o' + (1 + (Math.abs(a) & 3)), p: new THREE.Vector3(x + a, G0, z + b), m: new THREE.Matrix4().makeTranslation(x + a, G0, z + b) }); // visitors on the square
}
// The twin towers come without a picture: floors and window bays are drawn by the material, some windows are lit at night.
function facade(m) {
  m.roughness = 0.3; m.metalness = 0.15; m.onBeforeCompile = (s) => { s.uniforms.uNite = night; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp, vWn;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvWp = position; vWn = normal;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vWp, vWn; uniform float uNite;').replace('#include <color_fragment>', '#include <color_fragment>\nvec2 q = vec2(abs(vWn.x) > abs(vWn.z) ? vWp.z : vWp.x, vWp.y) / vec2(2.4, 3.9); vec2 fw = fwidth(q), c = fract(q), e = smoothstep(vec2(.05), vec2(.05) + fw * 1.5 + .02, c) * smoothstep(vec2(.02), vec2(.02) + fw * 1.5 + .02, 1. - c); float far = clamp(max(fw.x, fw.y) * 1.6 - .25, 0., 1.), side = step(abs(vWn.y), .5), h = fract(sin(dot(floor(q), vec2(12.99, 78.23))) * 43758.5), pane = mix(e.x * smoothstep(.2, .24 + fw.y, c.y), .72, far) * side; diffuseColor.rgb = mix(diffuseColor.rgb * 1.2 + .07, diffuseColor.rgb * (.55 + .5 * mix(h, .5, far)), pane * step(.001, side)); float litW = pane * mix(step(.62, h), .38, far);').replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance += vec3(1., .78, .48) * litW * uNite * .55;'); }; m.customProgramCacheKey = () => 'jkt-facade';
}
let sign = null; // invented name on the white wall of the bus stop
function name(world, add, x, z, yaw) {
  if (!sign) { const c = document.createElement('canvas'); c.width = 1024; c.height = 220; const g = c.getContext('2d'); g.fillStyle = '#12457a'; g.fillRect(0, 0, 1024, 220); g.fillStyle = '#e8b021'; g.fillRect(0, 190, 1024, 30); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = '800 128px "Barlow Condensed","Arial Narrow",sans-serif'; g.fillText('HALTE BUSWAY', 512, 100, 960); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; sign = new THREE.MeshStandardMaterial({ map: t, roughness: 0.5 }); }
  const A = new THREE.Matrix4().makeRotationY(yaw).setPosition(x, G0, z); for (const s of [-1, 1]) { const g = new THREE.PlaneGeometry(7, 1.5); if (s < 0) g.rotateY(Math.PI); g.translate(15.1, 3.6, s * 4.12).applyMatrix4(A); g.computeBoundingSphere(); const m = add(new THREE.Mesh(g, sign)); m.userData.far = 500; world.far.push(m); }
}
