// Dev-only probe: python tools/shot.py --port 8101 --load 120 --js @tools/cek_parkir.js > .work/cek/parkir.txt   (about two minutes)
// Per area: how many parked vehicles there are and which of them do not stand on what is drawn below them. d = height of the surface
// under the rear, the middle and the front, minus the height the vehicle is drawn at: above 0.04 it is sunk in, below -0.1 it floats.
// A slope along the vehicle gives values like [-0.1, 0, 0.1], which is fine. off = metres outside the edge of the road.
// every parked vehicle of every area: the height of what is really drawn below it (ray from above, only meshes that are shown) against the height it stands at.
// The rider is moved from group to group, so that the ground near each vehicle is drawn in full detail.
const THREE = await import('three'), T = await import('/jalan-desa/src/gunung/terrain.js'), W = __g.world, out = {}, ray = new THREE.Raycaster(), down = new THREE.Vector3(0, -1, 0), v = new THREE.Vector3(), wait = (ms) => new Promise((r) => setTimeout(r, ms));
const shown = (o) => { for (let q = o; q; q = q.parent) if (!q.visible) return false; return true; };
const scan = async (id, items) => { const cells = new Map(), rows = []; for (const it of items) if (it.parked) { const k = Math.floor(it.p.x / 120) + ',' + Math.floor(it.p.z / 120); (cells.get(k) || cells.set(k, []).get(k)).push(it); }
  for (const list of cells.values()) { const c = list[0].p; __g.put(T.nearestAny(c.x, c.z).i * T.DS); W.prewarm(__g.P, __g.camera.position); await wait(120); __g.scene.updateMatrixWorld(true); const L = []; __g.scene.traverse((o) => { if (o.isMesh && !o.isInstancedMesh && !o.isSkinnedMesh && o.geometry?.attributes?.position?.count > 3 && shown(o)) L.push(o); });
    for (const it of list) { const e = it.m.elements, fx = e[8], fz = e[10], len = it.type[0] === 'm' ? 0.62 : 1.3, d = [], py = e[13]; /* the height it is drawn at */
      for (const k of [-1, 0, 1]) { const x = it.p.x + fx * len * k, z = it.p.z + fz * len * k; ray.set(v.set(x, py + 1.0, z), down); ray.far = 4; const h = ray.intersectObjects(L, false)[0]; d.push(h ? +(h.point.y - py).toFixed(2) : null); }
      const l = T.locate(it.p.x, it.p.z); rows.push({ t: it.type, x: +it.p.x.toFixed(1), z: +it.p.z.toFixed(1), d, off: l ? +(Math.abs(l.d) - T.W[l.i] - T.SH).toFixed(2) : null, g: +(T.groundAt(it.p.x, it.p.z) - py).toFixed(2) }); } }
  const bad = rows.filter((q) => q.d.some((a) => a === null || a > 0.04 || a < -0.1)); out[id] = { parked: rows.length, moto: rows.filter((q) => q.t[0] === 'm').length, bad: bad.length, badMoto: bad.filter((q) => q.t[0] === 'm').length, list: bad }; };
await scan('puncak', W.items);
for (const st of T.SITES) { __g.put(st.s0 + 20); await wait(1200); await scan(st.id, W.site.items); }
return out;
