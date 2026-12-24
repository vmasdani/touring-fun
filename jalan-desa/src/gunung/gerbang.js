// Parking gates: a ticket booth and a barrier that lifts for the rider and comes down behind. The barrier never stops or touches the bike.
//   gerbang(world, { x, z, yaw, w, y, solid })      x, z: middle of the lane; yaw: heading of someone driving in; w: width of the lane; y: ground (default: terrain)
// solid(x, z, w, l, yaw) receives the footprint of the booth (addObb of city.js in the city). The booth stands on the right-hand side, where the driver sits.
// Every gate is moved by gerak(dt, P); in the city buildPik does that. Sound: world.bip() is called once when a barrier starts to lift, if it exists.
import * as THREE from 'three';
import { Rakit, bahan, dua } from './rakit.js';
import { terr } from './terrain.js';
export const GERBANG = []; let arm = null;
export function gerbang(world, { x, z, yaw = 0, w = 5.8, y = terr(x, z), solid = null }) {
  const e = w / 2 + 1.35, near = (P) => { P.at(x, y, z, yaw); const k = -e; // heading 0 has the right side at -x
    P.box(k, 0, 0.6, 1.5, 0.16, 4.4, 0xb9b6ae); P.box(k, 0.16, 2.72, 1.3, 0.28, 0.12, 0xffffff, { reg: 'hazard' }); P.box(k, 0.16, -1.52, 1.3, 0.28, 0.12, 0xffffff, { reg: 'hazard' });
    P.box(k, 0.16, 1.2, 1.25, 1, 1.9, 0xe6e3da); P.box(k, 1.16, 1.2, 1.25, 1, 1.9, 0xffffff, { reg: 'loket', top: false }); P.box(k, 2.16, 1.2, 1.7, 0.2, 2.5, 0x0f3f78, { under: [1.1, 0.95, 0.7] }); for (const f of [0, Math.PI]) { P.at(x, y, z, yaw + f); const u = f ? -k : k; P.quad([u - 0.85, 2.36, 1.2 * (f ? -1 : 1) + 1.2], [u + 0.85, 2.36, 1.2 * (f ? -1 : 1) + 1.2], [u + 0.85, 3.1, 1.2 * (f ? -1 : 1) + 1.2], [u - 0.85, 3.1, 1.2 * (f ? -1 : 1) + 1.2], 'parkir'); } P.at(x, y, z, yaw);
    P.box(k + 0.35, 0.16, -0.35, 0.3, 1.15, 0.3, 0xefb81a, { front: 'putih' }); P.box(k + 0.35, 0.85, -0.35, 0.32, 0.22, 0.32, 0x1d2a38, { g: [0.2, 0.6, 1] }); P.box(k + 0.3, 0.16, -1, 0.42, 0.98, 0.42, 0xefb81a); };
  dua(world, near, null, 260, 170); solid?.(x - Math.cos(yaw) * e + Math.sin(yaw) * 0.6, z + Math.sin(yaw) * e + Math.cos(yaw) * 0.6, 1.5, 4.2, yaw);
  if (!arm) { const P = new Rakit(); P.box(0.5, -0.05, 0, 1, 0.1, 0.05, 0xffffff, { reg: 'loreng' }); arm = P.geo(); }
  const m = new THREE.Mesh(arm, bahan()); m.castShadow = true; m.matrixAutoUpdate = false; m.visible = false; world.scene.add(m); GERBANG.push({ world, m, x, z, c: Math.cos(yaw), s: Math.sin(yaw), yaw, w, y: y + 1.02, k: -(w / 2 + 0.85), a: -1, b: 0, want: 0, l: null }); return GERBANG.at(-1);
}
const M = new THREE.Matrix4(), S = new THREE.Vector3();
export function gerak(dt, P) {
  for (const g of GERBANG) { const dx = P.x - g.x, dz = P.z - g.z; g.m.visible = Math.abs(dx) + Math.abs(dz) < 220; if (!g.m.visible) { g.want = 0; continue; }
    const u = dx * g.c - dz * g.s, w = dx * g.s + dz * g.c, d = Math.abs(w), side = Math.abs(u) < g.w / 2 + 2.5, v = Math.abs(P.v || 0), near = g.l !== null && d < g.l - 0.002 ? 1 : d > (g.l ?? d) + 0.002 ? -1 : 0; g.l = d; if (near) g.dir = near; const want = side && (d < 3.5 || (d < Math.max(15, v * 1.7) && g.dir === 1)) ? 1 : 0; if (want && !g.want && g.b < 0.2) g.world.bip?.(); g.want = want; // closes 3.5 m behind the rider
    g.b = Math.max(0, Math.min(1, g.b + (want ? dt / 0.9 : -dt / 1.5))); const t = g.b * g.b * (3 - 2 * g.b); if (t === g.a) continue; g.a = t; g.m.matrix.makeRotationY(g.yaw).setPosition(g.x + g.k * g.c - g.s, g.y, g.z - g.k * g.s - g.c).multiply(M.makeRotationZ(t * 1.45)).scale(S.set(g.w + 0.5, 1, 1)); g.m.matrixWorldNeedsUpdate = true; }
}
