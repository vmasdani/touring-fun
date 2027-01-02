"""Moves the hands of a rider to the handlebar of another motorcycle, and optionally scales and lifts the rider.

    python -P tools/lengan.py vino ola --hand 0.05 0.09 0.04      rl_vino.glb and jk_*_vino.bin  ->  rl_ola.glb and jk_*_ola.bin
    python -P tools/lengan.py cub cub --hand 0 -0.045 0           changes the files of the cub in place (running it twice moves the hands twice)
    python -P tools/lengan.py --look cub ola r3                   prints where the hands are and where the grips are (p_<bike>.glb, rl_<bike>.glb)

--hand: metres outward, up and forward. The arm follows: a corner moves by a share that falls from 1 at the hand to 0 at the shoulder, measured along the surface of the
rider, so the body and the legs stay where they are. The jackets (jk_<shape>_<bike>.bin) and the rider of the first small game (r_<bike>.glb, if there is one) get the
same change; a jacket corner takes the share of the nearest corner of the rider. All poses move alike, because the poses are stored as differences from the first one.
--foot: metres outward, up and forward for the feet, in the same way: the leg follows up to the hip. In the poses where a foot stands on the ground (foot down, walking) it stays on the ground.
--toe: degrees by which the toes come down (the foot turns about its heel), for a flat floor board where the source bike lets them point up.
--scale, --up and --back (metres to the rear) are applied first, to everything. Needs numpy and scipy.
"""
import argparse, glob, json, os, struct
import numpy as np

D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'jalan-desa', 'assets', 'models'); ARM = 0.5  # metres of arm that follow the hand

class Glb:
    def __init__(self, f):
        raw = open(f, 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; self.j = json.loads(raw[20:20 + n]); self.B = bytearray(raw[20 + n + 8:]); p = self.j['meshes'][0]['primitives'][0]; self.base = p['attributes']['POSITION']; self.targets = [t['POSITION'] for t in p.get('targets', [])]
        a = self.j['accessors'][p['indices']]; v = self.j['bufferViews'][a['bufferView']]; self.F = np.frombuffer(self.B, {5123: np.uint16, 5125: np.uint32}[a['componentType']], a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3).astype(np.int64)
    def where(self, i):
        a = self.j['accessors'][i]; v = self.j['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and a['type'] == 'VEC3' and v.get('byteStride') in (None, 12); return a, v.get('byteOffset', 0) + a.get('byteOffset', 0)
    def get(self, i): a, o = self.where(i); return np.frombuffer(self.B, np.float32, a['count'] * 3, o).reshape(-1, 3).astype(np.float64)
    def put(self, i, X):
        a, o = self.where(i); self.B[o:o + X.size * 4] = X.astype(np.float32).tobytes()
        if 'min' in a: a['min'] = X.min(0).tolist(); a['max'] = X.max(0).tolist()
    def save(self, f):
        js = json.dumps(self.j, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(self.B)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(self.B), b'BIN\0') + bytes(self.B))

def hands(V):
    """The corners of the right and the left hand: the foremost 9 cm of what is at the side and above the knees."""
    out = []
    for s in (1, -1): m = (V[:, 0] * s > 0.15) & (V[:, 1] > 0.8); z = V[m][:, 2].max(); out.append(np.nonzero(m & (V[:, 2] > z - 0.09))[0])
    return out

def share(V, F, arm, ends=None):
    """Per corner and side (right, left): 1 at the hand, falling to 0 at `arm` metres from it along the surface."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra; from scipy.spatial import cKDTree
    _, inv = np.unique(np.round(V / 0.001).astype(np.int64), axis=0, return_inverse=True); inv = inv.ravel(); n = int(inv.max()) + 1; P = np.zeros((n, 3)); P[inv] = V; e = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); e = inv[e]
    near = cKDTree(P).query_pairs(0.012, output_type='ndarray'); e = np.vstack([e, near]) if len(near) else e  # the glove is a piece of its own: neighbours count as joined
    G = coo_matrix((np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1) + 1e-9, (e[:, 0], e[:, 1])), shape=(n, n)); W = []
    for h in ends or hands(V): t = dijkstra(G, directed=False, indices=np.unique(inv[h]), min_only=True)[inv] / arm; W.append(np.where(t < 0.16, 1.0, np.where(t < 1, 0.5 + 0.5 * np.cos(np.pi * np.clip((t - 0.16) / 0.84, 0, 1)), 0.0)))
    return W

def feet(V):
    """The corners of the right and the left foot: the lowest 9 cm of each side."""
    out = []
    for s in (1, -1): m = V[:, 0] * s > 0.03; out.append(np.nonzero(m & (V[:, 1] < V[m][:, 1].min() + 0.09))[0])
    return out

def move(W, hand): dx, dy, dz = hand; return W[0][:, None] * np.array([dx, dy, dz]) + W[1][:, None] * np.array([-dx, dy, dz])

def look(names):
    for b in names:
        r = b; b, r = (b.split('=') + [b])[:2]; V = Glb(os.path.join(D, f'p_{b}.glb')).get(Glb(os.path.join(D, f'p_{b}.glb')).base); R = Glb(os.path.join(D, f'rl_{r}.glb')); R = R.get(R.base); h = R[hands(R)[0]]; hx, hy, hz = h.mean(0)
        g = V[(V[:, 0] > 0.15) & (np.abs(V[:, 2] - hz) < 0.15) & (np.abs(V[:, 1] - hy) < 0.2)]; print(f'{b:>7} (rider {r}): hand x {h[:, 0].min():.3f}..{h[:, 0].max():.3f} y {h[:, 1].min():.3f}..{h[:, 1].max():.3f} z {h[:, 2].min():.3f}..{h[:, 2].max():.3f}, middle {hx:.3f} {hy:.3f} {hz:.3f}')
        for x0 in np.arange(0.15, g[:, 0].max() if len(g) else 0, 0.04): q = g[(g[:, 0] >= x0) & (g[:, 0] < x0 + 0.04)]; print(f'          bike at x {x0:.2f}..{x0 + 0.04:.2f}: {len(q):5d} corners, y {np.percentile(q[:, 1], 5):.3f}..{np.percentile(q[:, 1], 95):.3f} (median {np.median(q[:, 1]):.3f}), z {np.percentile(q[:, 2], 5):.3f}..{np.percentile(q[:, 2], 95):.3f} (median {np.median(q[:, 2]):.3f})') if len(q) else None

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('names', nargs='*'); ap.add_argument('--hand', nargs=3, type=float, default=[0, 0, 0]); ap.add_argument('--scale', type=float, default=1); ap.add_argument('--up', type=float, default=0); ap.add_argument('--back', type=float, default=0); ap.add_argument('--foot', nargs=3, type=float, default=[0, 0, 0]); ap.add_argument('--toe', type=float, default=0); ap.add_argument('--look', action='store_true'); a = ap.parse_args()
    if a.look: look(a.names); raise SystemExit
    src, dst = a.names; k, up, arm = a.scale, a.up, ARM * a.scale; fit = lambda X, base: X * k + (np.array([0, up, -a.back]) if base else 0)
    G = Glb(os.path.join(D, f'rl_{src}.glb')); V = fit(G.get(G.base), True); W = share(V, G.F, arm)
    if any(a.foot) or up or a.toe:
        K = feet(V); L = share(V, G.F, 0.8 * k, K); T = [fit(G.get(t), False) for t in G.targets]; putar = np.zeros_like(V); J = [np.zeros_like(V), np.zeros_like(V)]
        for n, (i, w) in enumerate(zip(K, share(V, G.F, 0.22 * k, K))): h = np.array([0, V[i][:, 1].min(), V[i][:, 2].min() + 0.03]); q = V - h; c, e = np.cos(np.radians(a.toe)), np.sin(np.radians(a.toe)); J[n][:, 1] = w * (q[:, 1] * (c - 1) - q[:, 2] * e); J[n][:, 2] = w * (q[:, 1] * e + q[:, 2] * (c - 1)); putar += J[n]  # the turn dies out above the ankle
        for t in T:
            for s, i, w, d in zip((1, -1), K, L, J):
                if np.abs(t[i][:, 1]).mean() + np.abs(t[i][:, 2]).mean() > 0.06: t -= w[:, None] * (np.array([s * a.foot[0], a.foot[1], a.foot[2]]) + [0, up, 0]) + d  # a foot that leaves its peg in this pose: on the ground it stands where it stood
        for t, X in zip(G.targets, T): G.put(t, X)
        G.put(G.base, V + move(W, a.hand) + move(L, a.foot) + putar)
    else: G.put(G.base, V + move(W, a.hand)); [G.put(t, fit(G.get(t), False)) for t in G.targets]
    G.save(os.path.join(D, f'rl_{dst}.glb')); print(f'rl_{dst}.glb: {int((W[0] > 0).sum() + (W[1] > 0).sum())} of {len(V)} corners moved, {len(G.targets)} poses kept')
    from scipy.spatial import cKDTree; tree = cKDTree(V)
    for f in sorted(glob.glob(os.path.join(D, f'jk_*_{src}.bin'))):  # header: corners, indices; then indices, uv, 10 poses of positions as (y - 1) * 20000, normals
        b = bytearray(open(f, 'rb').read()); nv, ni = struct.unpack('<II', b[:8]); at = 8 + ni * 2 + nv * 4; p = np.frombuffer(b, np.int16, nv * 30, at).reshape(10, nv, 3).astype(np.float64) / 20000; p[:, :, 1] += 1; p = p * k; p[:, :, 1] += up; p[:, :, 2] -= a.back
        i = tree.query(p[0])[1]; p += move([W[0][i], W[1][i]], a.hand)[None]; p[:, :, 1] -= 1; q = np.round(p * 20000); assert np.abs(q).max() < 32767, 'jacket does not fit its number range'; b[at:at + nv * 60] = q.astype(np.int16).tobytes(); out = os.path.basename(f)[:-len(src) - 4] + dst + '.bin'; open(os.path.join(D, out), 'wb').write(b); print(out + f': {nv} corners')
    if os.path.exists(os.path.join(D, f'r_{src}.glb')): G = Glb(os.path.join(D, f'r_{src}.glb')); V = fit(G.get(G.base), True); W = share(V, G.F, arm); G.put(G.base, V + move(W, a.hand)); G.save(os.path.join(D, f'r_{dst}.glb')); print(f'r_{dst}.glb: {int((W[0] > 0).sum() + (W[1] > 0).sum())} of {len(V)} corners moved')
