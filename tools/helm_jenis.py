# Three more kinds of helmet in the file format and the head space of w_helm.bin (tools/helm.py): a smooth classic full face, a half face and a bogo.
#   python -I tools/helm_jenis.py [klasik half bogo] [--sumber downloads/helm] [--gambar .work/tmp/helm2] [--tanpa] [--menu]
# Writes jalan-desa/assets/models/w_helm_<kind>.bin. The sources are three Sketchfab models (CC BY 4.0, jalan-desa/CREDITS.md), each unpacked in <sumber>/<kind>/ (scene.gltf, scene.bin).
# They are strangers' files: only numbers are read from them. -I keeps Python away from their folders (the line below brings numpy back).
# Each kind is a list of parts with one colour each. A part is put on the head of pedestrian model 2, simplified (fast_simplification), and what nobody can see from outside is dropped (a look from 46 sides;
# the head does not count, so that the helmet is whole without one). The smooth normals come from the fine model. Made in code: peak, studs and chin strap of the bogo. Left out: the tail of the classic (a fin), the floor planes of the half face, the loose straps of the bogo.
# Needs numpy, scipy, Pillow and fast_simplification. The same input gives the same files.
import site, sys; sys.path.append(site.getusersitepackages())
import argparse, heapq, json, os, struct, numpy as np
from scipy.sparse import coo_matrix, diags
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import eigsh
from scipy.spatial import ConvexHull, cKDTree

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DIR = AKAR + '/jalan-desa/assets/models/'
# colour (linear), alpha (0: the shell, takes the chosen colour), roughness, metalness; the values of today's helmet where it has the part
CAT, KACA, KARET, LAPIS, GELAP, KROM, TALI = ((1, 1, 1, 0), (.22, .05)), ((.012, .016, .016, 1), (.05, 0)), ((.02, .02, .024, 1), (.9, 0)), ((.03, .029, .03, 1), (.95, 0)), ((.03, .03, .033, 1), (.28, .2)), ((.55, .55, .57, 1), (.2, .85)), ((.016, .016, .018, 1), (.85, 0))
LIDAH = ((.014, .014, .016, 1), (.2, .05))  # the peak


# ---------- reading ----------
def gltf(folder):
    j = json.load(open(folder + '/scene.gltf')); b = open(folder + '/scene.bin', 'rb').read(); out = {}

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); w = np.dtype(t).itemsize; return np.ndarray((a['count'], c), t, b, o, (v.get('byteStride', 0) or w * c, w)).copy()

    def jalan(n, M):
        q = j['nodes'][n]
        if 'matrix' in q: M = M @ np.array(q['matrix']).reshape(4, 4).T
        if 'mesh' in q:
            for p in j['meshes'][q['mesh']]['primitives']: out[q['name']] = (acc(p['attributes']['POSITION']).astype(float) @ M[:3, :3].T + M[:3, 3], acc(p['indices']).reshape(-1, 3).astype(int))
        for c in q.get('children', []): jalan(c, M)
    for r in j['scenes'][0]['nodes']: jalan(r, np.eye(4))
    return out


def satu(*ms):  # several meshes as one
    P, I, n = [], [], 0
    for p, i in ms: P.append(p); I.append(i + n); n += len(p)
    return np.concatenate(P), np.concatenate(I)


def las(P, I, tol):  # corners at one place become one; empty faces go
    q, k = np.unique(np.round(P / tol).astype(np.int64), axis=0, return_inverse=True); k = k.ravel(); n = len(q); R = np.stack([np.bincount(k, P[:, a], n) for a in range(3)], 1) / np.bincount(k, minlength=n)[:, None]; J = k[I]
    J = J[(J[:, 0] != J[:, 1]) & (J[:, 1] != J[:, 2]) & (J[:, 0] != J[:, 2])]; J = J[np.unique(np.sort(J, 1), axis=0, return_index=True)[1]]; return rapi(R, J)


def rapi(P, I): u, k = np.unique(I, return_inverse=True); return P[u], k.reshape(-1, 3)


def potongan(P, I):  # the loose pieces of a mesh, in a fixed order (by their lowest x)
    l = connected_components(coo_matrix((np.ones(len(I) * 2), (I[:, [0, 1]].ravel(), I[:, [1, 2]].ravel())), (len(P), len(P))), False)[1][I[:, 0]]; r = [rapi(P, I[l == c]) for c in np.unique(l)]; return sorted(r, key=lambda m: (round(m[0][:, 0].min(), 4), len(m[1])))


def nmuka(P, I): n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); l = np.linalg.norm(n, axis=1); return n / (l[:, None] + 1e-15), l / 2


def prim(f):  # a figure of the game: all attributes and the faces
    b = open(DIR + f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o0 = 28 + n

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1', 5120: 'i1', 5122: 'i2'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; w = np.dtype(t).itemsize
        return np.ndarray((a['count'], c), t, b, o0 + v.get('byteOffset', 0) + a.get('byteOffset', 0), (v.get('byteStride', 0) or w * c, w)).copy()
    p = j['meshes'][0]['primitives'][0]; return {q: acc(i) for q, i in p['attributes'].items()}, acc(p['indices']).reshape(-1, 3).astype(int)


# ---------- shaping ----------
def loop(P, I, kali=1):  # Loop subdivision: a coarse round shell becomes a smooth one; open edges stay curves
    for _ in range(kali):
        n = len(P); E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); L = np.concatenate([I[:, 2], I[:, 0], I[:, 1]]); e, k, c = np.unique(E, axis=0, return_inverse=True, return_counts=True); k = k.ravel(); m = len(e); S = np.zeros((m, 3)); np.add.at(S, k, P[L]); tepi = c == 1
        M = np.where(tepi[:, None], (P[e[:, 0]] + P[e[:, 1]]) / 2, (P[e[:, 0]] + P[e[:, 1]]) * .375 + S * .125 * (2 / c)[:, None]); N = np.zeros((n, 3)); v = np.bincount(e.ravel(), minlength=n).astype(float); np.add.at(N, e[:, 0], P[e[:, 1]]); np.add.at(N, e[:, 1], P[e[:, 0]])
        b = (.625 - (.375 + .25 * np.cos(2 * np.pi / np.maximum(v, 3))) ** 2) / np.maximum(v, 1); Q = P * (1 - v * b)[:, None] + N * b[:, None]; B = np.zeros((n, 3)); d = np.zeros(n); t = e[tepi]; np.add.at(B, t[:, 0], P[t[:, 1]]); np.add.at(B, t[:, 1], P[t[:, 0]]); np.add.at(d, t.ravel(), 1); s = d == 2; Q[s] = P[s] * .75 + B[s] * .125; Q[(d > 0) & ~s] = P[(d > 0) & ~s]
        a, b_, c_ = (k.reshape(3, -1) + n); I = np.concatenate([np.stack(q, 1) for q in ((I[:, 0], a, c_), (I[:, 1], b_, a), (I[:, 2], c_, b_), (a, b_, c_))]); P = np.concatenate([Q, M])
    return P, I


def licin(P, I, kali=12, sudut=28):  # irons out the flat spots of a coarse model that was only cut finer; edges sharper than `sudut` degrees stay
    f = nmuka(P, I)[0]; E = np.sort(np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]), 1); e, k, c = np.unique(E, axis=0, return_inverse=True, return_counts=True); o = np.argsort(k.ravel(), kind='stable'); w = np.tile(np.arange(len(I)), 3)[o]; st = np.r_[0, np.cumsum(c)[:-1]]; tajam = c != 2; d = c == 2
    tajam[d] = np.einsum('ij,ij->i', f[w[st[d]]], f[w[st[d] + 1]]) < np.cos(np.radians(sudut)); diam = np.zeros(len(P), bool); diam[e[tajam].ravel()] = True; W = coo_matrix((np.ones(len(e) * 2), (e.T.ravel(), e[:, ::-1].T.ravel())), (len(P), len(P))).tocsr(); v = np.asarray(W.sum(1)).ravel()[:, None].clip(1)
    for i in range(kali * 2): P = P + np.where(diam[:, None], 0, (W @ P / v - P) * (.55 if i % 2 == 0 else -.57))
    return P, I


def sederhana(P, I, n):
    if len(I) <= n: return P, I
    import fast_simplification as fs; c = P.mean(0); s = np.abs(P - c).max(); q, t = ((P - c) / s).astype('f4'), I.astype('i4')
    for agg in (5, 7, 8, 9):  # thin sheets need a harder push
        if len(t) > n * 1.05: q, t = fs.simplify(q, t, target_count=n, agg=agg); q, t = rapi(q, t); q, t = q.astype('f4'), t.astype('i4')
    return q.astype(float) * s + c, t.astype(int)


def bulat(P, I, maks, c0, kali=2):  # cuts the edges of the outer skin that are longer than `maks` and lifts the new corners onto the curve between the normals of both ends: no corners in the outline of a dome
    for _ in range(kali):
        f, A = nmuka(P, I); luar = np.einsum('ij,ij->i', f, P[I].mean(1) - c0) > .03; E = np.sort(np.stack([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]], 1).reshape(-1, 2), 1); e, k = np.unique(E, axis=0, return_inverse=True); k = k.ravel(); mau = (np.bincount(k, np.repeat(luar, 3)) >= 2) & (np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1) > maks)
        if not mau.any(): break
        N = np.zeros((len(e), 3)); np.add.at(N, k, np.repeat(f, 3, 0)); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; m = np.full(len(e), -1); m[mau] = len(P) + np.arange(mau.sum()); M = m[k].reshape(-1, 3); Q = P[e[mau]].mean(1); n = N[mau]; G = np.zeros_like(Q); di = [[] for _ in P]
        for t, q in enumerate(I):
            for v in q: di[v].append(t)
        for a in (0, 1):
            for i, v in enumerate(e[mau][:, a]): t = di[v]; u = (f[t] * (A[t] * (f[t] @ n[i] > .8))[:, None]).sum(0); u /= np.linalg.norm(u) + 1e-15; G[i] += u * ((P[v] - Q[i]) @ u) * .5
        P = np.r_[P, Q + G * .8]; J = []
        for (a, b, c), (x, y, z) in zip(I, M):
            n = int(x >= 0) + int(y >= 0) + int(z >= 0)
            if n == 3: J += [(a, x, z), (x, b, y), (z, y, c), (x, y, z)]
            elif n == 2: a, b, c, x, y = (a, b, c, x, y) if z < 0 else (c, a, b, z, x) if y < 0 else (b, c, a, y, z); J += [(x, b, y), (a, x, y), (a, y, c)]
            elif n == 1: a, b, c, x = (a, b, c, x) if x >= 0 else (b, c, a, y) if y >= 0 else (c, a, b, z); J += [(a, x, c), (x, b, c)]
            else: J.append((a, b, c))
        I = np.array(J)
    return P, I


def ringkas(P, I, n, maks, c0):  # a careful and slow simplification for a shell: shortest and flattest edges first, no edge longer than `maks` (the inner skin: three times that), no thin and no turned faces
    f, A = nmuka(P, I); m = len(P); h = np.c_[f, -np.einsum('ij,ij->i', f, P[I[:, 0]])]; K = h[:, :, None] * h[:, None, :] * A[:, None, None]; Q = np.zeros((m, 4, 4))
    for a in range(3): np.add.at(Q, I[:, a], K)
    P = [tuple(map(float, p)) for p in P]; T = [list(map(int, t)) for t in I]; di = [set() for _ in range(m)]; ver = [0] * m; sisa = len(T)
    for t, q in enumerate(T):
        for v in q: di[v].add(t)
    dl = np.zeros(m); np.add.at(dl, I.ravel(), np.repeat(np.einsum('ij,ij->i', f, np.array(P)[I].mean(1) - c0) * A, 3)); mk = [maks * maks * (9 if d < 0 else 1) for d in dl]; tt = {v: {w for t in di[v] for w in T[t]} - {v} for v in range(m)}
    def harga(a, b):
        L = sum((x - y) ** 2 for x, y in zip(P[a], P[b])); q = Q[a] + Q[b]; r = None
        if L > min(mk[a], mk[b]): return None
        for p in (tuple((x + y) / 2 for x, y in zip(P[a], P[b])), P[a], P[b]): v = np.array([*p, 1.]); c = float(v @ q @ v); r = (c, p) if r is None or c < r[0] else r
        return r[0] + 3e-7 * L, r[1]
    H = []
    def dorong(a, b):
        z = harga(a, b)
        if z: heapq.heappush(H, (z[0], a, b, ver[a], ver[b], z[1]))
    for a in range(m):
        for b in sorted(tt[a]):
            if a < b: dorong(a, b)
    def arah(p, q, r): u = [y - x for x, y in zip(p, q)]; v = [y - x for x, y in zip(p, r)]; w = [y - x for x, y in zip(q, r)]; return (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]), max(sum(x * x for x in e) for e in (u, v, w))
    while sisa > n and H:
        c, a, b, va, vb, p = heapq.heappop(H)
        if ver[a] != va or ver[b] != vb: continue
        sama = di[a] & di[b]
        if len(sama) != 2 or len(tt[a] & tt[b]) != 2: continue
        ok = True
        for v, t in [(a, t) for t in di[a] - sama] + [(b, t) for t in di[b] - sama]:
            o, _ = arah(*[P[w] for w in T[t]]); k, e = arah(*[p if w == v else P[w] for w in T[t]]); lo, lk = sum(x * x for x in o) ** .5, sum(x * x for x in k) ** .5
            if e > mk[v] * 1.3 or lk < .12 * e and lk < lo or sum(x * y for x, y in zip(o, k)) < .8 * lo * lk: ok = False; break
        if not ok: continue
        P[a] = p; Q[a] += Q[b]; ver[a] += 1; ver[b] = -1; sisa -= 2
        for t in sama:
            for w in T[t]: di[w].discard(t)
            T[t] = None
        for t in di[b]: T[t] = [a if w == b else w for w in T[t]]; di[a].add(t)
        for w in tt[b]:
            tt[w].discard(b)
            if w != a: tt[w].add(a); tt[a].add(w)
        di[b] = tt[b] = set()
        for w in sorted(tt[a]): dorong(min(a, w), max(a, w))
    return rapi(np.array(P), np.array([t for t in T if t]))


def normal(P, I, halus, F=None):  # corners with normals: faces that meet at less than `halus` degrees shade as one skin. F: the fine mesh the normals are taken from, whichever way round its faces lie
    f, a = nmuka(P, I); c = np.cos(np.radians(halus)); V = I.ravel(); fo = np.repeat(np.arange(len(I)), 3); o = np.argsort(V, kind='stable'); st = np.searchsorted(V[o], np.arange(len(P) + 1)); J = np.zeros(len(V), int); Q, M = [], []; t = None
    if F is not None: ff, fa = nmuka(*F); t = cKDTree(F[0][F[1]].mean(1)); dekat = t.query(P, 24)[1]
    for v in range(len(P)):
        q = o[st[v]:st[v + 1]]; g = fo[q]
        if not len(q): continue
        if t is None: N = (f[g] @ f[g].T > c) @ (f[g] * a[g][:, None])
        else: k = dekat[v]; W = f[g] @ ff[k].T; N = (np.where(np.abs(W) > c, np.sign(W), 0) * fa[k]) @ ff[k]; z = np.linalg.norm(N, axis=1) < 1e-14; N[z] = f[g][z]
        N /= np.linalg.norm(N, axis=1)[:, None] + 1e-15; sisa = np.arange(len(q))
        while len(sisa): m = N[sisa] @ N[sisa[0]] > .97; n = N[sisa[m]].sum(0); J[q[sisa[m]]] = len(Q); Q.append(P[v]); M.append(n / np.linalg.norm(n)); sisa = sisa[~m]  # nearly the same: one corner
    return np.array(Q), np.array(M), J.reshape(-1, 3)


# ---------- drawing ---------- a small depth-buffer painter, for the picture sheet and for what can be seen
def lihat(az, el): a, e = np.radians(az), np.radians(el); f = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); return np.stack([r, np.cross(f, r), f])  # right, up, towards the eye


def tutup(T, R, cen, span, W):  # T (n, 3, 3): which face is in front at each dot of the picture, and where on it
    k = W / span; Q = (T - cen) @ R.T; X, Y, Z = W / 2 + Q[..., 0] * k, W / 2 - Q[..., 1] * k, Q[..., 2]; g = lambda v: v.astype(int).clip(0, W - 1); x0, x1, y0, y1 = g(np.floor(X.min(1))), g(np.ceil(X.max(1))), g(np.floor(Y.min(1))), g(np.ceil(Y.max(1)))
    A = (X[:, 1] - X[:, 0]) * (Y[:, 2] - Y[:, 0]) - (X[:, 2] - X[:, 0]) * (Y[:, 1] - Y[:, 0]); ok = np.abs(A) > 1e-9; sz = np.maximum(x1 - x0, y1 - y0) + 1; zb, ib, bb, lo = np.full(W * W, -1e9), np.full(W * W, -1), np.zeros((W * W, 3)), 0
    for s in (3, 6, 12, 24, 48, 96, 200, 400, 2000):
        sel = np.where(ok & (sz > lo) & (sz <= s))[0]; lo = s; n = max(1, 120000 // (s * s)); gx, gy = np.meshgrid(np.arange(s), np.arange(s)) if len(sel) else (None, None)
        for c in range(0, len(sel), n):
            t = sel[c:c + n]; px, py = x0[t][:, None] + gx.ravel(), y0[t][:, None] + gy.ravel(); dx, dy = px + .5 - X[t, 0:1], py + .5 - Y[t, 0:1]; a = A[t][:, None]; w1 = (dx * (Y[t, 2:3] - Y[t, 0:1]) - (X[t, 2:3] - X[t, 0:1]) * dy) / a; w2 = ((X[t, 1:2] - X[t, 0:1]) * dy - dx * (Y[t, 1:2] - Y[t, 0:1])) / a; w0 = 1 - w1 - w2
            m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6) & (px < W) & (py < W); ti = np.nonzero(m)[0]; z = (w0 * Z[t, 0:1] + w1 * Z[t, 1:2] + w2 * Z[t, 2:3])[m]; p = (py * W + px)[m]; o = np.argsort(z, kind='stable')[::-1]; uq, i = np.unique(p[o], return_index=True); i = o[i]; h = z[i] > zb[uq]; i, uq = i[h], uq[h]; zb[uq], ib[uq], bb[uq] = z[i], t[ti[i]], np.stack([w0[m], w1[m], w2[m]], 1)[i]
    return ib, bb


def lukis(T, N, C, M, arah, cen, span, S=420, ss=2):  # a picture of faces with corner normals, colours (linear) and roughness, metalness; like the game, a face seen from behind is not drawn
    R = lihat(*arah); f = R[2]; d = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ f > 0; T, N, C, M = T[d], N[d], C[d], M[d]; W = S * ss; ib, bb = tutup(T, R, cen, span, W); im = np.tile((np.array([118, 130, 142]) / 255) ** 2.2, (W * W, 1)); h = ib >= 0; t, B = ib[h], bb[h][:, :, None]
    n = (N[t] * B).sum(1); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; c = (C[t] * B).sum(1); ro, me = (M[t] * B).sum(1)[:, :1].clip(.06, 1), (M[t] * B).sum(1)[:, 1:]; L = f * .55 - R[0] * .5 + [0, .8, 0]; L /= np.linalg.norm(L); H = L + f; H /= np.linalg.norm(H)
    dl, nh, nf = np.maximum(n @ L, 0)[:, None], np.maximum(n @ H, 0)[:, None], np.maximum(n @ f, 0)[:, None]; a = ro ** 4; D = a / (np.pi * (nh * nh * (a - 1) + 1) ** 2); sky = .22 + .5 / (1 + np.exp(-12 * (2 * nf * n - f)[:, 1:2])); F = .04 * (1 - me) + c * me + (1 - ro) * .5 * (1 - nf) ** 5
    im[h] = c * (1 - me) * (dl * .62 + .22 + .16 * n[:, 1:2]) + F * (D.clip(0, 12) * .5 * dl + sky); return ((im.reshape(S, ss, S, ss, 3).clip(0, 1).mean((1, 3)) ** (1 / 2.2)) * 255).astype('u1')


# ---------- the three helmets ---------- each returns parts [P, I, material, faces to keep, smooth below this angle], in metres on the standing head (+z ahead)
def letak(s, geser, balik=False):  # scale and place; balik: the model looks the other way
    s = np.array(s, float); return lambda P: (P * ([-1, 1, -1] if balik else [1, 1, 1])) * s + geser


def naik(P, t=.045, y=1.63, z0=.06, z1=-.12):  # the lower edge comes up towards the nape, for the collar
    Q = P.copy(); u = ((z0 - P[:, 2]) / (z0 - z1)).clip(0, 1); w = ((y - P[:, 1]) / (y - 1.47)).clip(0, 1); Q[:, 1] += t * u * u * (3 - 2 * u) * w; return Q


def tali(K, a=(1.565, .035), b=(1.488, .086), lebar=.017, lega=.0025):  # the chin strap: a band round cheeks and chin in the plane from a (y, z beside the ear) to b (below the chin), on the convex outline of the head
    d = np.array([0, b[0] - a[0], b[1] - a[1]]); L = np.linalg.norm(d); d /= L; n = np.cross([1, 0, 0], d); q = K - [0, a[0], a[1]]; s = np.abs(q @ n) < .005; X = np.c_[q[s, 0], q[s] @ d]; h = X[ConvexHull(X).vertices]; t = np.linspace(-.02, np.pi + .02, 23); r = np.array([max(h @ [np.cos(w), np.sin(w)]) for w in t]) + lega
    # the band stands on the support lines of the outline: point = h(w) e + h'(w) e'
    g = np.gradient(r, t); C = np.c_[r * np.cos(t) - g * np.sin(t), r * np.sin(t) + g * np.cos(t)]; 
    for _ in range(3): C = np.r_[C[:1], (C[:-2] + 2 * C[1:-1] + C[2:]) / 4, C[-1:]]
    P = [np.array([0, a[0], a[1]]) + np.array([x, 0, 0]) + d * y + n * o * lebar / 2 + (np.array([np.cos(w), 0, 0]) + d * np.sin(w)) * k for (x, y), w in zip(C, t) for o, k in ((-1, 0), (1, 0), (1, .0022), (-1, .0022))]
    I = [(4 * i + k, 4 * i + 4 + k, 4 * i + 4 + (k + 1) % 4) for i in range(len(t) - 1) for k in range(4)] + [(4 * i + k, 4 * i + 4 + (k + 1) % 4, 4 * i + (k + 1) % 4) for i in range(len(t) - 1) for k in range(4)]; return keluar(np.array(P), np.array(I))


def tepi_luar(X, n):  # the outline of a slice of a shell seen from above, as n points
    h = X[ConvexHull(X[:, [0, 2]]).vertices]; h = np.r_[h, h[:1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(h[:, [0, 2]], axis=0), axis=1))]; k = np.argmax(h[:-1, 2]); t = (d[k] + np.linspace(0, d[-1], n + 1)[:-1]) % d[-1]; return np.stack([np.interp(t, d, h[:, a]) for a in range(3)], 1)


def anyaman(B):  # faces between closed lines of the same number of points
    n = len(B[0]); return np.concatenate(B), np.array([q for r in range(len(B) - 1) for i in range(n) for j in [(i + 1) % n] for q in ((r * n + i, r * n + j, r * n + n + j), (r * n + i, r * n + n + j, r * n + n + i))])


def pipa(L, r, S=6):  # a closed tube along the points L
    d = np.roll(L, -1, 0) - np.roll(L, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; a = np.cross(d, [0, 1, 0]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, d); w = np.arange(S) / S * 2 * np.pi; P = (L[:, None] + (a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]) * r).reshape(-1, 3); n = len(L)
    return keluar(P, np.array([q for i in range(n) for j in [(i + 1) % n] for k in range(S) for m in [(k + 1) % S] for q in ((i * S + k, j * S + k, j * S + m), (i * S + k, j * S + m, i * S + m))]))


def sumbu(P, I, n):  # the middle line of a closed ring of any section: the two slowest waves on its mesh give the place along the ring
    P, I = las(*sederhana(P, I, 3000), 1e-6); E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); m = len(P); l = connected_components(coo_matrix((np.ones(len(E)), E.T), (m, m)), False)[1]; b = l == np.bincount(l).argmax(); P, I = rapi(P, I[b[I].all(1)]); m = len(P); E = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]])
    W = coo_matrix((1 / (np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1) + 1e-5), E.T), (m, m)).tocsr(); W = W + W.T; L = diags(np.asarray(W.sum(1)).ravel()) - W; v = eigsh(L.tocsc(), 3, sigma=-1e-3, v0=np.linspace(1, 2, m))[1]; t = np.arctan2(v[:, 2], v[:, 1]); k = ((t + np.pi) / 2 / np.pi * 90).astype(int) % 90; c = np.bincount(k, minlength=90); ok = c > 0
    Q = np.stack([np.bincount(k, P[:, a], 90)[ok] / c[ok] for a in range(3)], 1); Q = np.r_[Q, Q[:1]]; d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; Q = np.stack([np.interp(np.linspace(0, d[-1], n + 1)[:-1], d, Q[:, a]) for a in range(3)], 1)
    for _ in range(2): Q = Q * .5 + (np.roll(Q, 1, 0) + np.roll(Q, -1, 0)) * .25
    return Q


def karet(P, I, n, S=8):  # a ring of any section drawn anew with n stations: at each the convex outline of the section
    Q = sumbu(P, I, n); d = np.roll(Q, -1, 0) - np.roll(Q, 1, 0); d /= np.linalg.norm(d, axis=1)[:, None]; c = Q - Q.mean(0); a = np.cross(d, c); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, d); _, k = cKDTree(Q).query(P, 3); w = np.arange(S) / S * 2 * np.pi; h = np.zeros((n, S)); D = a[:, None] * np.cos(w)[:, None] + b[:, None] * np.sin(w)[:, None]
    for j in range(3): np.maximum.at(h, k[:, j], np.einsum('ij,isj->is', P - Q[k[:, j]], D[k[:, j]]) * (np.abs(np.einsum('ij,ij->i', P - Q[k[:, j]], d[k[:, j]])) < .006)[:, None])
    h = h * .5 + (np.roll(h, 1, 0) + np.roll(h, -1, 0)) * .25; t = 2 * np.pi / S; g = (np.roll(h, -1, 1) - h * np.cos(t)) / np.sin(t); E = -a[:, None] * np.sin(w)[:, None] + b[:, None] * np.cos(w)[:, None]; V = (Q[:, None] + D * h[:, :, None] + E * g[:, :, None]).reshape(-1, 3)  # the corner between two neighbouring support lines
    return keluar(V, np.array([q for i in range(n) for j in [(i + 1) % n] for k in range(S) for m in [(k + 1) % S] for q in ((i * S + k, j * S + k, j * S + m), (i * S + k, j * S + m, i * S + m))]))


def keluar(P, I):  # a closed body with its faces outward
    v = np.einsum('ij,ij->i', P[I[:, 0]], np.cross(P[I[:, 1]], P[I[:, 2]])).sum(); return P, I if v > 0 else I[:, ::-1]


def sinar(P, I, O, D):  # the farthest hit of each ray from O along D
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; out = []
    for d in D: e, g = b - a, c - a; h = np.cross(d, g); k = np.einsum('ij,ij->i', e, h); k = np.where(np.abs(k) < 1e-12, 1e-12, k); s = O - a; u = np.einsum('ij,ij->i', s, h) / k; q = np.cross(s, e); v = q @ d / k; t = np.einsum('ij,ij->i', g, q) / k; m = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6) & (t > 0); out.append(t[m].max() if m.any() else np.nan)
    return np.array(out)


def kancing(p, n, r=.0052, t=.0026, S=8):  # a stud: a low dome at p, looking along n
    a = np.cross(n, [0, 1, 0]); a /= np.linalg.norm(a); b = np.cross(n, a); P = [p + (a * np.cos(w) + b * np.sin(w)) * r * k + n * h for k, h in ((1, -.001), (.82, t * .7)) for w in np.arange(S) / S * 2 * np.pi] + [p + n * t]; I = [q for i in range(S) for j in [(i + 1) % S] for q in ((i, j, S + j), (i, S + j, S + i), (S + i, S + j, 2 * S))]
    P, I = np.array(P), np.array(I); return (P, I if nmuka(P, I)[0][-1] @ n > 0 else I[:, ::-1])


# The shell of the classic is 24 cm wide, 26.2 high and 31.6 long. At 25 x 27.8 x 33.4 it was as wide as today's full face but a ball beside it: higher at the back and deeper at the chin (the user, 2027-01-02: too big).
def klasik(src, K):
    P, I = las(*gltf(src)['Plane.003_Baked_Plane.003_Baked_0'], 1e-4); B = potongan(P, I); w = lambda m: m[0].max(0) - m[0].min(0); B.sort(key=lambda m: -np.prod(w(m))); cang, *sisa = B; ekor = max(sisa, key=lambda m: m[0][:, 2].max()); kaca = max((m for m in sisa if m is not ekor), key=lambda m: w(m)[1]); lubang = max((m for m in sisa if m[0][:, 2].max() < -.6), key=lambda m: w(m)[0])  # the vent in the chin; the other pieces are padding below and a latch
    lo, hi = cang[0].min(0), cang[0].max(0); s = np.array([.24, .262, .316]) / (hi - lo); c = (lo + hi) / 2 * [-1, 1, -1]; f = letak(s, np.array([0, 1.612, .024]) - c * s, True); g = lambda m: (naik(f(m[0])), m[1])
    X = f(cang[0]); y0 = X[:, 1].min(); garis = lambda a, b: tepi_luar(X[(X[:, 1] > y0 + a) & (X[:, 1] < y0 + b)], 60); atas, bawah = garis(.012, .019), garis(0, .008); tarik = lambda h, e, y: np.c_[h[:, 0] * (1 + e / .12), h[:, 1] * 0 + y0 + y, .024 + (h[:, 2] - .024) * (1 + e / .15)]
    q = cang[0][cang[1]]; cang = rapi(cang[0], cang[1][~((f(q.reshape(-1, 3))[:, 1].reshape(-1, 3) < y0 + .0125).all(1))])  # the lowest finger of the shell has lips and grooves no one sees: a plain band and a rubber edge stand for it
    pita = anyaman([tarik(atas, .0002, .0185), tarik(atas, .0008, .0165), tarik(atas, .0008, .013), tarik(bawah, .0006, .003)]); dalam = anyaman([tarik(bawah, -.004, .001), tarik(bawah, -.012, .004), tarik(bawah, -.014, .030)]); pipa_ = pipa(tarik(bawah, -.001, .0025), .0042); nk = lambda m: (naik(m[0]), m[1])
    cang = licin(*bulat(*licin(*g(cang)), .0165, np.array([0, 1.62, .03]))); skrup = []
    for sx in (-1, 1): y, z = 1.5415, .027; x = max(sinar(*cang, np.array([0, y + a, z + b]), [np.array([sx, 0, 0.])])[0] for a, b in ((.008, 0), (-.008, 0), (0, .008), (0, -.008))); skrup.append(kancing(np.array([sx * (x - .0005), y, z]), np.array([sx, -.1, 0]) / 1.005, .0072, .002, 10))  # over the two screw holes
    return [[*cang, CAT, 2800, 40, .019], [*g(lubang), GELAP, 320, 40, .05], [*g(kaca), KACA, 1500, 40, .024], [*satu(*skrup), GELAP, 9999, 75], [*nk(pipa_), KARET, 9999, 80], [*nk(pita), CAT, 9999, 40], [*nk(dalam), LAPIS, 9999, 60]]


def half(src, K):
    G = gltf(src); g = lambda *n: las(*satu(*[G['Object_%d' % i] for i in n]), 2e-4); c = g(6, 7); lo, hi = c[0].min(0), c[0].max(0); s = .0425; f = letak([s * 1.02, s, s], np.array([-(lo[0] + hi[0]) / 2 * s * 1.02, 1.756 - hi[1] * s, -.13 - lo[2] * s])); h = lambda *n: (lambda m: (naik(f(m[0]), .012), m[1]))(g(*n))
    luar = lambda m, e: (m[0] + np.c_[np.sign(m[0][:, 0]) * e, m[0][:, 1:] * 0], m[1]); kecil = lambda m: ((m[0] - [0, 1.62, .03]) * [.982, .98, .982] + [0, 1.62, .03], m[1])  # a little farther out, and the padding a little smaller: both clear of the simplified shell
    return [[*h(6, 7), CAT, 3800, 40, .022], [*luar(h(23, 24), .0006), CAT, 1500, 50, .03], [*luar(h(25), .0006), GELAP, 420, 40, .05], [*karet(*h(27), 76), KARET, 9999, 60], [*h(37), KACA, 900, 40], [*luar(h(18), .0016), GELAP, 800, 40, .05], [*h(20), GELAP, 420, 35], [*h(21), KROM, 90, 35], [*kecil(h(9, 10, 12, 13)), LAPIS, 1800, 60], [*kecil(h(15, 16)), LAPIS, 900, 60]]


def bogo(src, K):
    P, I = las(*gltf(src)['defaultMaterial'], 1e-4); cang, lapis, tepi = sorted(sorted(potongan(P, I), key=lambda m: -len(m[1]))[:3], key=lambda m: -m[0][:, 1].max()); lo, hi = cang[0].min(0), cang[0].max(0); s = np.array([.25, .238, .284]) / (hi - lo); c = (lo + hi) / 2; f = letak(s, np.array([0, 1.637, .02]) - c * s); g = lambda m, k: (lambda q: (naik(f(q[0]), .012), q[1]))(loop(*m, k))
    C, T, L = g(cang, 1), g(tepi, 1), g(lapis, 0); H = [[*C, CAT, 2600, 50], [*T, KARET, 1300, 70], [*L, LAPIS, 1072, 60]]
    # the peak: a band on the shell above the brow and a short brim ahead of it, both held by three studs
    O = np.array([0, 1.66, .02]); az = np.radians(np.linspace(-62, 62, 25)); Y = lambda a, h: np.array([np.sin(a) * np.cos(h), np.sin(h), np.cos(a) * np.cos(h)]); brow = []
    for a in az: q = T[0][np.abs(np.arctan2(T[0][:, 0], T[0][:, 2] - .02) - a) < .09]; q = q[q[:, 1] > 1.6]; brow.append(q[:, 1].max())
    brow = np.convolve(np.pad(brow, 2, 'edge'), np.ones(5) / 5, 'valid'); u = np.abs(az) / az[-1]; h0 = brow + .003; h1 = h0 + .024 * (1 - .45 * u ** 2); R = []
    for a, y0, y1 in zip(az, h0, h1):
        r = [sinar(*C, np.array([0, y, .02]), [Y(a, 0)])[0] for y in (y0, (y0 + y1) / 2, y1)]; R.append([np.array([0, y, .02]) + Y(a, 0) * (k + e) for y, k, e in zip((y0, (y0 + y1) / 2, y1), r, (.004, .0042, .0036))] + [np.array([0, y1, .02]) + Y(a, 0) * (r[2] - .001)])
    R = np.array(R); maju = .052 * (1 - u ** 2.6); ujung = R[:, 0] + np.c_[np.sin(az) * maju * .45, -.006 - .010 * u ** 2 * (u < 1) - .1 * maju, maju]; tengah = R[:, 0] * .5 + ujung * .5 + np.c_[az * 0, .0045 * (1 - u ** 2), az * 0]
    ring = np.stack([R[:, 3], R[:, 2], R[:, 1], R[:, 0], tengah, ujung, ujung - [0, .003, 0], tengah - [0, .0032, 0], R[:, 0] - [0, .004, 0]], 1); n, m = ring.shape[:2]; P = ring.reshape(-1, 3); I = [q for i in range(n - 1) for k in range(m - 1) for q in ((i * m + k, i * m + k + 1, i * m + m + k + 1), (i * m + k, i * m + m + k + 1, i * m + m + k))]
    I += [(0, 1, 8), (1, 2, 8), (2, 3, 8)] + [(j, i, k) for i, j, k in np.array([(0, 1, 8), (1, 2, 8), (2, 3, 8)]) + (n - 1) * m]; P, I = np.array(P), np.array(I); mid = nmuka(P, I)[0][(n // 2) * (m - 1) * 2 + 2]; I = I if mid[2] > 0 else I[:, ::-1]; H.append([P, I, LIDAH, 9999, 50])
    k = [2 + i for i in (1, 10, 19)]; H.append([*satu(*[kancing(R[i, 1], Y(az[i], .12)) for i in k]), KROM, 9999, 75])
    Q, W = [], []
    for sx in (-1, 1):
        for y, z in ((1.575, .055), (1.553, .066), (1.55, .036)): x = sinar(*C, np.array([0, y, z]), [np.array([sx, 0, 0.])])[0]; Q.append(kancing(np.array([sx * x, y, z]), np.array([sx * .98, -.15, .1]), .0042, .0022))
    H.append([*satu(*Q), KROM, 9999, 75]); H.append([*tali(K), TALI, 9999, 40]); return H


JENIS = {'klasik': klasik, 'half': half, 'bogo': bogo}


def kepala():  # pedestrian model 2: all of it, and the corners of its head and neck
    A, I = prim('h2.glb'); P = A['POSITION'].astype(float); return A, I, P, (A['JOINTS_0'][:, 0] == 5) & (A['WEIGHTS_0'][:, 0] > .95)


def buat(nama, sumber):
    A, IA, PA, hb = kepala(); K = PA[IA]; K = K[((K[:, :, 1] > 1.47) & (K[:, :, 2] > 0) & (np.abs(K[:, :, 0]) < .1)).all(1)]; K = np.concatenate([np.einsum('j,njk->nk', w, K) for w in [np.array([i, j, 6 - i - j]) / 6 for i in range(7) for j in range(7 - i)]]); B = JENIS[nama](sumber + '/' + nama, K); S = []; c0 = np.array([0, 1.62, .03])
    for P, I, mt, n, sudut, *maks in B:
        F = (P, I); q, t = ringkas(*sederhana(P, I, max(3 * n, 9300)), n, maks[0], c0) if maks else sederhana(P, I, n)
        S.append((*normal(q, t, sudut, F if len(t) < len(I) else None), mt))
    T = np.concatenate([P[I] for P, N, I, mt in S]); X = T; depan, blk = np.zeros(len(X), int), np.zeros(len(X), int); nf = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0])
    for el, na in ((-50, 8), (-25, 12), (2, 12), (28, 8), (60, 5), (88, 1)):  # seen from here, and from which side?
        for k in range(na): R = lihat(360 * k / na + el, el); i = tutup(X, R, c0, .40, 640)[0]; q = np.bincount(i[i >= 0], minlength=len(X)); d = nf @ R[2] > 0; depan += q * d; blk += q * ~d
    karet_ = cKDTree(np.concatenate([np.einsum('j,njk->nk', w, P[I]) for P, N, I, mt in S if mt is KARET for w in [np.array([i, j, 4 - i - j]) / 4 for i in range(5) for j in range(5 - i)]])); out = [[] for _ in range(5)]; at = n = 0; lap = []
    for P, N, I, (c, rm) in S:
        k0, k1 = depan[at:at + len(I)], blk[at:at + len(I)]; k = k0 + k1 >= 2; at += len(I); W = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()[I]; E = np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), 1); e = np.unique(E, axis=0, return_inverse=True)[1].ravel()
        l = connected_components(coo_matrix((np.ones(len(W) * 2), (W[:, [0, 1]].ravel(), W[:, [1, 2]].ravel())), (W.max() + 1, W.max() + 1)), False)[1][W[:, 0]]; x = (np.bincount(l, k1) > np.bincount(l, k0))[l]; I = np.where(x[:, None], I[:, ::-1], I); N = N.copy(); N[np.unique(I[x])] *= -1  # a piece that lies inside out
        luas = nmuka(P, I)[1]
        for _ in range(2): j = np.bincount(e, np.tile(k, 3), e.max() + 1)[e].reshape(3, -1) - k; k = k | ((j > 0).sum(0) >= 2) | ((luas < 4e-6) & (j > 0).any(0))  # no pinholes: a face between two seen ones stays, and a tiny one beside a seen one
        I = I[k]; lap.append('%d of %d' % (len(I), len(k)))
        if not len(I): continue
        C = np.tile(np.array(c, float), (len(P), 1)); M = np.tile(np.array(rm, float), (len(P), 1))
        if c[3] == 0:  # the inner skin of the shell is not painted
            f = nmuka(P, I)[0]; dl = np.einsum('ij,ij->i', f, P[I].mean(1) - c0) < -.012; dl |= (f[:, 1] < -.9) & (P[I].mean(1)[:, 1] < 1.56) | ((karet_.query(P[I].mean(1))[0] < .0045) & (np.abs(np.einsum('ij,ij->i', f, (P[I].mean(1) - c0) / np.linalg.norm(P[I].mean(1) - c0, axis=1)[:, None])) < .55)); m = len(P); W = np.unique(np.round(P, 6), axis=0, return_inverse=True)[1].ravel()[I]; e = np.unique(np.sort(np.concatenate([W[:, [0, 1]], W[:, [1, 2]], W[:, [2, 0]]]), 1), axis=0, return_inverse=True)[1].ravel(); dl &= (np.bincount(e, np.tile(dl, 3))[e].reshape(3, -1) > 1).any(0)  # not a lone one
            I = I + np.where(dl, m, 0)[:, None]; P, N = np.r_[P, P], np.r_[N, N]; C = np.r_[C, np.tile(np.array(LAPIS[0], float), (m, 1))]; M = np.r_[M, np.tile(np.array(LAPIS[1]), (m, 1))]
        u, i = np.unique(I, return_inverse=True)
        for o, x in zip(out, (P[u], N[u], C[u], M[u], i.reshape(-1, 3) + n)): o.append(x)
        n += len(u)
    P, N, C, M, I = map(np.concatenate, out); q = np.concatenate([P.astype('f4'), np.round(N * 127), C, M], 1); u, k = np.unique(q, axis=0, return_inverse=True); I = k.ravel()[I]; P, N, C, M = u[:, :3], u[:, 3:6] / 127, u[:, 6:10], u[:, 10:]; print('%s: faces seen per part: %s' % (nama, ', '.join(lap)))
    o = np.argsort(I.min(1), kind='stable'); I = I[o]; print('%s: %d corners, %d triangles, box %s to %s' % (nama, len(P), len(I), np.round(P.min(0), 3), np.round(P.max(0), 3))); return P, N, C, M, I


def tulis(f, P, N, C, M, I):
    b = lambda X, k: np.clip(np.round(X * k), -k, k); d = struct.pack('<II', len(P), I.size) + I.astype('<u2').tobytes() + b'\0' * (I.size * 2 % 4) + P.astype('<f4').tobytes() + b(N, 127).astype('i1').tobytes() + b(C, 255).astype('u1').tobytes() + b(M, 255).astype('u1').tobytes(); open(f, 'wb').write(d); print(os.path.basename(f), len(d), 'bytes')


def baca(f):
    b = open(f, 'rb').read(); n, k = struct.unpack('<II', b[:8]); I = np.frombuffer(b, '<u2', k, 8).reshape(-1, 3).astype(int); o = 8 + k * 2 + k * 2 % 4; P = np.frombuffer(b, '<f4', n * 3, o).reshape(-1, 3).astype(float); o += n * 12; N = np.frombuffer(b, 'i1', n * 3, o).reshape(-1, 3) / 127; o += n * 3; C = np.frombuffer(b, 'u1', n * 4, o).reshape(-1, 4) / 255; return P, N, C, np.frombuffer(b, 'u1', n * 2, o + n * 4).reshape(-1, 2) / 255, I


# ---------- the picture sheet ----------
def sosok(tutupi, foto='rl_cub.jpg'):  # the figure in the rider's picture, cut fine so that the picture shows; tutupi(P): corners of the head that are left out
    from PIL import Image; A, I, P, hb = kepala(); cut = hb & tutupi(P); I = I[~cut[I].all(1)]; I = I[(P[I][:, :, 1] > 1.25).all(1)]; t = (np.asarray(Image.open(DIR + foto).convert('RGB').resize((2048, 2048))) / 255) ** 2.2; T, N, U = P[I], A['NORMAL'].astype(float)[I], A['TEXCOORD_0'].astype(float)[I]
    for _ in range(3): T, N, U = (np.concatenate([np.stack(q, 1) for a, b, c in [(x[:, 0], x[:, 1], x[:, 2])] for ab, bc, ca in [((a + b) / 2, (b + c) / 2, (c + a) / 2)] for q in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))]) for x in (T, N, U))
    C = t[(U[..., 1] % 1 * 2047).astype(int), (U[..., 0] % 1 * 2047).astype(int)]; return T, N, C, np.tile([.75, 0.], (*C.shape[:2], 1))


TUTUP = {'penuh': lambda P: P[:, 1] > 1.5, 'klasik': lambda P: P[:, 1] > 1.5, 'half': lambda P: P[:, 1] > 9, 'bogo': lambda P: P[:, 1] > 9}


def gambar(nama, f):
    from PIL import Image; h = baca(DIR + ('w_helm.bin' if nama == 'penuh' else 'w_helm_%s.bin' % nama)); S = sosok(TUTUP[nama]); baris = []
    for cat in ((.89, .9, .88), (.462, .006, .005)):  # white and red of HELMETS in main.js
        P, N, C, M, I = h; c = np.where(C[:, 3:] < .5, np.array([cat]) * C[:, :3], C[:, :3]); X = [np.concatenate(q) for q in zip((P[I], N[I], c[I], M[I]), S)]; baris.append(np.concatenate([lukis(*X, a, np.array([0, 1.58, .02]), .44, 400) for a in ((0, 0), (90, 0), (40, 12), (140, 14), (0, 88))] + [lukis(*X, (28, -6), np.array([.01, 1.585, .08]), .24, 400)], 1))
    Image.fromarray(np.concatenate(baris)).save(f); print(f)


def menu(f, S=192):  # the sheet for the menu: every kind in white, four tiles in a row in the order of HELM in helm.js, on a clear ground
    from PIL import Image; U = []; arah, cen, span = (35, 8), np.array([0, 1.606, .03]), .41
    for nama in ('penuh', 'klasik', 'half', 'bogo'):
        P, N, C, M, I = baca(DIR + ('w_helm.bin' if nama == 'penuh' else 'w_helm_%s.bin' % nama)); c = np.where(C[:, 3:] < .5, np.array([[.89, .9, .88]]) * C[:, :3], C[:, :3]); T = P[I]; R = lihat(*arah); d = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ R[2] > 0
        ib, _ = tutup(T[d], R, cen, span, S * 3); a = (ib >= 0).reshape(S, 3, S, 3).mean((1, 3)); g = lukis(T, N[I], c[I], M[I], arah, cen, span, S, 3).astype(float); dasar = np.array([118., 130, 142]); g = np.where(a[..., None] > .02, ((g / 255) ** 2.2 - (1 - a[..., None]) * (dasar / 255) ** 2.2) / np.maximum(a[..., None], .02), 0).clip(0, 1) ** (1 / 2.2) * 255; U.append(np.concatenate([g, a[..., None] * 255], 2))
    Image.fromarray(np.concatenate(U, 1).astype('u1')).save(f, quality=88, method=6); print(f, os.path.getsize(f) // 1000, 'kB')


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('jenis', nargs='*'); ap.add_argument('--sumber', default=AKAR + '/downloads/helm'); ap.add_argument('--gambar', help='folder for the picture sheets'); ap.add_argument('--tanpa', action='store_true', help='only the pictures, from the files that are there'); ap.add_argument('--menu', action='store_true', help='only the sheet of the menu, jalan-desa/assets/ui/helm.webp'); a = ap.parse_args()
    if a.menu: return menu(AKAR + '/jalan-desa/assets/ui/helm.webp')
    for k in a.jenis or JENIS:
        if not a.tanpa and k != 'penuh': tulis(DIR + 'w_helm_%s.bin' % k, *buat(k, a.sumber))
        if a.gambar: gambar(k, '%s/helm_%s.png' % (a.gambar, k))


if __name__ == '__main__':
    main()
