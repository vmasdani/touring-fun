# Bakes the helmet of the rider for the rider on foot (walk mode): jalan-desa/assets/models/w_helm.bin.
#   python -P tools/helm.py [--gambar .work/tmp/helm.png]
# The rider (rl_<bike>.glb) and the people (h1 to h4) are Rocketbox figures with the same head and the same picture layout.
# The helmet is every corner of the rider that lies on the one white pixel (0.25, 0.75) of the picture; its colours are
# in the corners (alpha 0: the shell, which takes the chosen helmet colour). The head of the rider is matched to the head
# of the pedestrian by the picture coordinates of their corners, which gives the place of the helmet on a standing figure.
# On the bike the helmet points about 20 degrees down; for a walker it is turned level (NOD).
# File: uint32 corners, uint32 indices, then indices (uint16), positions (float32 x 3), normals (int8 x 3),
# colours (uint8 x 4, the last 0 for the shell), roughness and metalness (uint8 x 2). Needs numpy and scipy.
import argparse, json, struct, numpy as np
from scipy.spatial import cKDTree

DIR = 'jalan-desa/assets/models/'
SRC, PED, HEAD = 'rl_vino.glb', 'h2.glb', 5  # an upright rider; the pedestrian the walker is made from (orang.js); the head bone
NOD, PIVOT, UP = -15.0, (0.0, 1.6, 0.02), 0.012  # degrees about x (minus: the chin comes up), about this point; metres up, so that the collar stays free


def prim(f):
    b = open(DIR + f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin0 = 20 + n + 8

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1', 5120: 'i1', 5122: 'i2'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        st = v.get('byteStride', 0); o = bin0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)
        if st and st != np.dtype(t).itemsize * c: return np.array([np.frombuffer(b, t, c, o + k * st) for k in range(a['count'])])
        return np.frombuffer(b, t, a['count'] * c, o).reshape(-1, c)
    p = j['meshes'][0]['primitives'][0]; return {q: acc(i) for q, i in p['attributes'].items()}, acc(p['indices']).reshape(-1, 3)


def kabsch(X, Y):
    cx, cy = X.mean(0), Y.mean(0); U, _, Vt = np.linalg.svd((X - cx).T @ (Y - cy)); d = np.sign(np.linalg.det(Vt.T @ U.T)); R = Vt.T @ np.diag([1, 1, d]) @ U.T; return R, cy - R @ cx


def rotx(deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def bake():
    A, I = prim(SRC); P, N, C, U, RM = A['POSITION'], A['NORMAL'], A['COLOR_0'], A['TEXCOORD_0'], A['TEXCOORD_1']
    hm = (np.abs(U[:, 0] - 0.25) < 1e-4) & (np.abs(U[:, 1] - 0.75) < 1e-4); face = ~hm & (U[:, 0] > 0.5) & (U[:, 1] < 0.5)
    B, IB = prim(PED); PB, UB, JB, WB = B['POSITION'], B['TEXCOORD_0'], B['JOINTS_0'], B['WEIGHTS_0']; hb = (JB[:, 0] == HEAD) & (WB[:, 0] > 0.95)
    d, k = cKDTree(UB[hb]).query(U[face]); ok = d < 0.01; X, Y = P[face][ok], PB[hb][k[ok]]; R, t = kabsch(X, Y)
    for _ in range(3): r = np.linalg.norm(X @ R.T + t - Y, axis=1); keep = r < np.percentile(r, 80); R, t = kabsch(X[keep], Y[keep])
    r = np.linalg.norm(X @ R.T + t - Y, axis=1); nod = np.degrees(np.arctan2(R[2, 1], R[1, 1])); print('head matched with %d corners, median %.1f mm off, nod %.1f degrees' % (ok.sum(), np.median(r) * 1000, nod))
    R = rotx(nod); t = Y.mean(0) - R @ X.mean(0); t[0] = 0  # no roll and no turn: the helmet stays symmetric
    R2 = rotx(NOD); piv = np.array(PIVOT); Q = ((P[hm] @ R.T + t) - piv) @ R2.T + piv + np.array([0, UP, 0]); Nn = N[hm] @ R.T @ R2.T
    m = np.full(len(P), -1); m[hm] = np.arange(hm.sum()); T = m[I[hm[I].all(1)]]; print('helmet: %d corners, %d triangles, box %s to %s' % (len(Q), len(T), np.round(Q.min(0), 3), np.round(Q.max(0), 3)))
    return Q.astype('f4'), Nn, C[hm], RM[hm], T.astype('u2'), (PB, IB, hb)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--gambar'); ap.add_argument('--tanpa', action='store_true', help='do not write the file'); a = ap.parse_args()
    Q, N, C, RM, T, (PB, IB, hb) = bake()
    if not a.tanpa:
        out = struct.pack('<II', len(Q), T.size) + T.tobytes() + b'\0' * (T.size * 2 % 4) + Q.tobytes() + np.clip(np.round(N * 127), -127, 127).astype('i1').tobytes() + np.clip(np.round(C * 255), 0, 255).astype('u1').tobytes() + np.clip(np.round(RM * 255), 0, 255).astype('u1').tobytes()
        open(DIR + 'w_helm.bin', 'wb').write(out); print('w_helm.bin', len(out), 'bytes')
    if a.gambar:  # the helmet on the pedestrian from the side, the front and the back, the hidden part of the head left out as orang.js does
        from PIL import Image, ImageDraw
        cut = hb & (PB[:, 1] > 1.5); IB = IB[~cut[IB].all(1)]; col = np.where(C[:, 3:4] < 0.5, np.array([[0.9, 0.9, 0.88]]), C[:, :3] ** 0.45); W, H, sc, y0 = 560, 520, 1100, 1.3
        im = Image.new('RGB', (W * 3, H), (120, 130, 140)); dr = ImageDraw.Draw(im); L = np.array([0.4, 0.8, 0.45]); L /= np.linalg.norm(L)
        for vi in range(3):
            tri = []
            for P, I, c in ((PB, IB, np.array([0.75, 0.6, 0.5])), (Q, T.astype(int), col)):
                h, dep = ((P[:, 2], P[:, 0]), (-P[:, 0], P[:, 2]), (P[:, 0], -P[:, 2]))[vi]; n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; lum = 0.35 + 0.65 * np.abs(n @ L)
                for k, i in enumerate(I): q = c if c.ndim == 1 else c[i].mean(0); tri.append((dep[i].mean(), [(vi * W + W / 2 + h[j] * sc, H - 20 - (P[j, 1] - y0) * sc) for j in i], tuple(int(255 * min(1, x * lum[k])) for x in q)))
            for _, pts, c in sorted(tri, key=lambda q: q[0]): dr.polygon(pts, fill=c)
        im.save(a.gambar); print(a.gambar)


if __name__ == '__main__':
    main()
