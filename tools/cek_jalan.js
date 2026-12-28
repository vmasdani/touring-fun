// Road check for tools/shot.py: one row per area with a hash of its road samples, its length, steepest grade, lowest point and side roads.
//   python tools/shot.py --port 8101 --js @tools/cek_jalan.js
// Save the output before a change to terrain.js or sites.js and compare it after: an area whose hash moved has a different road.
// The hash does not depend on where an area sits in the sample arrays, so a region that only moved there keeps its hash.
const T = await import('/jalan-desa/src/gunung/terrain.js'), out = {};
const row = (b, n) => { let h = 0, g = 0, lo = 1e9; for (let i = b; i < b + n; i++) { h = (Math.imul(h, 31) + Math.round(T.X[i] * 50) * 7 + Math.round(T.Z[i] * 50) * 3 + Math.round(T.Y[i] * 50)) | 0; const j = i + 1 < b + n ? i + 1 : b; g = Math.max(g, Math.abs(T.Y[j] - T.Y[i]) / T.DS); lo = Math.min(lo, T.Y[i]); } return { hash: h, n, km: +((n * T.DS) / 1000).toFixed(2), grade: +g.toFixed(3), low: +lo.toFixed(1) }; };
out.puncak = row(0, T.M); for (const s of T.SITES) out[s.id] = row(s.b, s.n);
for (const L of T.SPURS) (out[L.id].links ||= []).push(L.to + (L.port || L.via ? ' (' + (L.port || L.via) + ')' : ''));
return out;
