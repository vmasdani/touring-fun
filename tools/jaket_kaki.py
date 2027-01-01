# Bakes the pictures of the jackets for the rider on foot (walk mode): jalan-desa/assets/models/kaki_<jacket>.jpg.
#   python -P tools/jaket_kaki.py [--res 1024] [--lembar .work/tmp/kaki.png] [--jaket pink adv ...]   (without --jaket: all)
# The jackets are models of their own with their own picture layout (jk_<name>.jpg on the shape jk_balap_<bike>.bin) and
# fit only a sitting rider. The walker is a figure of the people, which uses the picture layout of the rider. So the picture
# of each jacket is carried over to that layout: every pixel of the rider's coat lies at a point of the sitting rider
# (rl_<bike>.glb); a ray from there along the rider's surface normal meets the jacket around it, that point has a place in
# the jacket's picture, and its colour is taken. (The nearest point of the jacket instead of a ray jumps from fold to fold
# and tears the picture.) Where the ray meets nothing, at the neck and the hem, the nearest point of the jacket is used.
# The result is the body quarter of the rider's picture (top left) with the coat in the jacket's own picture; main.js
# (pakaian) draws it over the walker's picture. Needs numpy, scipy and Pillow.
import argparse, json, struct, numpy as np
from PIL import Image
from scipy.spatial import cKDTree
from scipy import ndimage

DIR = 'jalan-desa/assets/models/'
WALKER = 'h2.glb'  # the pedestrian the walker is made from
BIKE, BASE = 'vino', 'rl_cub.jpg'  # an upright rider and its jacket; the picture that gives trousers, boots and gloves
JAKET = ['pelindung', 'biasa', 'balap', 'kulit', 'coklat', 'pink', 'adv', 'jala', 'terang', 'denim', 'flanel', 'kanvas', 'balapm', 'balapb', 'balapp', 'garis']
STEP = 0.0015  # metres between the points taken on the jacket


def in_coat(x, y):  # inCoat() of main.js: the coat in the rider's picture of 2048 pixels
    return ((x < 296) & (y > 436) & (y < 846)) | ((x > 728) & (y > 436) & (y < 846) & ~((x < 768) & (y > 740))) | ((x >= 296) & (x <= 728) & (y < 834) & ~((x < 300) & (y > 745))) | ((y >= 834) & (y < 900) & (x > 345) & (x < 700))


def rider(f='rl_%s.glb' % BIKE):
    b = open(DIR + f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); bin0 = 20 + n + 8

    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = {5126: 'f4', 5123: 'u2', 5125: 'u4'}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        return np.frombuffer(b, t, a['count'] * c, bin0 + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, c)
    p = j['meshes'][0]['primitives'][0]; A = p['attributes']; return acc(A['POSITION']), acc(A['NORMAL']), acc(A['TEXCOORD_0']), acc(p['indices']).reshape(-1, 3)


def jacket():  # the file format is read in wearLoad() of main.js
    b = open(DIR + 'jk_balap_%s.bin' % BIKE, 'rb').read(); nv, ni = struct.unpack('<II', b[:8]); at = 8
    ix = np.frombuffer(b, 'u2', ni, at).reshape(-1, 3).astype(int); at += ni * 2; uv = np.frombuffer(b, 'u2', nv * 2, at).reshape(-1, 2) / 65535; at += nv * 4
    p = np.frombuffer(b, 'i2', nv * 3, at).reshape(-1, 3) / 20000 + np.array([0, 1, 0]); return p, uv, ix


def points(P, UV, I):  # points on the jacket about STEP apart, with their place in its picture and the number of their triangle
    a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; area = np.linalg.norm(np.cross(b - a, c - a), axis=1); out = []
    k = np.clip(np.ceil(np.sqrt(area) / STEP).astype(int), 1, 60)
    for q in np.unique(k):
        m = k == q; g = [(i, j2) for i in range(q + 1) for j2 in range(q + 1 - i)]; w = (np.array(g) + 1 / 3) / (q + 1); w = np.c_[w, 1 - w.sum(1)]
        pts = np.einsum('gk,tkd->tgd', w, np.stack([a[m], b[m], c[m]], 1)).reshape(-1, 3); uvs = np.einsum('gk,tkd->tgd', w, np.stack([UV[I[m, 0]], UV[I[m, 1]], UV[I[m, 2]]], 1)).reshape(-1, 2)
        out.append((pts, uvs, np.repeat(np.nonzero(m)[0], len(w))))
    return [np.concatenate(x) for x in zip(*out)]


def raster(P, N, UV, I, R):  # the point and normal of the rider under every pixel of the body quarter (u, v < 0.5) drawn R pixels wide
    pos = np.zeros((R, R, 3), 'f4'); nor = np.zeros((R, R, 3), 'f4'); hit = np.zeros((R, R), bool); T = UV * 2 * R
    for t in I[(UV[I] < 0.5).all((1, 2))]:
        a, b, c = T[t]; x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)).astype(int); x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        if x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5); d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9: continue
        w0 = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d; w1 = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d; w2 = 1 - w0 - w1; m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        if not m.any(): continue
        yy, xx = (Y[m] - 0.5).astype(int), (X[m] - 0.5).astype(int); W = np.stack([w0[m], w1[m], w2[m]], 1); pos[yy, xx] = W @ P[t]; nor[yy, xx] = W @ N[t]; hit[yy, xx] = True
    return pos, nor, hit


def rays(o, d, tree, tri, P, UV, I, t0=-0.015, t1=0.06, layer=0.012):
    # Where each ray o + t d (t0 to t1 metres) meets the jacket: the first surface, or one that lies up to `layer` outside it (a flap or
    # a fold over it is what is seen). Returns the place in the jacket's picture and whether anything was met.
    uv = np.zeros((len(o), 2)); hit = np.zeros(len(o), bool); ts = np.linspace(t0, t1, 16); A, B, C = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; e = 1e-4
    for s0 in range(0, len(o), 20000):
        O, D = o[s0:s0 + 20000], d[s0:s0 + 20000]; n = len(O); _, k = tree.query((O[:, None] + D[:, None] * ts[None, :, None]).reshape(-1, 3), k=3, distance_upper_bound=0.012); c = np.where(k < len(tri), tri[np.minimum(k, len(tri) - 1)], -1).reshape(n, -1); c = np.sort(c, 1); c[:, 1:][c[:, 1:] == c[:, :-1]] = -1
        keep = (c >= 0).any(0); c = c[:, keep]; ok = c >= 0; cc = np.maximum(c, 0); a = A[cc]; e1 = B[cc] - a; e2 = C[cc] - a; Dd = np.broadcast_to(D[:, None], a.shape); h = np.cross(Dd, e2); det = (e1 * h).sum(-1); f = 1 / np.where(np.abs(det) < 1e-14, 1, det); sv = O[:, None] - a
        u = f * (sv * h).sum(-1); q = np.cross(sv, e1); v = f * (Dd * q).sum(-1); t = f * (e2 * q).sum(-1); ok &= (np.abs(det) > 1e-14) & (u >= -e) & (v >= -e) & (u + v <= 1 + e) & (t >= t0) & (t <= t1)
        first = np.where(ok, t, 9).min(1); j = np.where(ok & (t <= first[:, None] + layer), t, -9).argmax(1); r = np.arange(n); got = ok.any(1); uu, vv, ti = u[r, j][:, None], v[r, j][:, None], cc[r, j]
        uv[s0:s0 + n] = (1 - uu - vv) * UV[I[ti, 0]] + uu * UV[I[ti, 1]] + vv * UV[I[ti, 2]]; hit[s0:s0 + n] = got
    return uv, hit


def sample(im, uv):  # colours of a picture at places 0 to 1, between the pixels
    H, W = im.shape[:2]; x = np.clip(uv[:, 0] * W - 0.5, 0, W - 1.001); y = np.clip(uv[:, 1] * H - 0.5, 0, H - 1.001); x0, y0 = x.astype(int), y.astype(int); fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    return im[y0, x0] * (1 - fx) * (1 - fy) + im[y0, x0 + 1] * fx * (1 - fy) + im[y0 + 1, x0] * (1 - fx) * fy + im[y0 + 1, x0 + 1] * fx * fy


def dada(wp, wn, wh, R, tree, tri, JP, JUV, JI):
    # The front of the chest. There the two figures do not match: the rider's picture shows an open coat over a shirt, on the walker (WALKER) it is one closed chest, and the same pixel lies up to
    # 11 cm higher than on the rider, so that a stripe broke beside the zip. Both stand equally tall in the body, so the walker's own place is used: a ray from the middle of his body through his chest, moved to the middle of the jacket.
    yy, xx = np.mgrid[0:R, 0:R]; y = wp[..., 1]; m = wh & (xx > 0.355 * R) & (xx < 0.645 * R) & (yy > 0.47 * R) & (yy < 0.82 * R) & (wp[..., 2] > 0) & (wn[..., 2] > 0) & (y < 1.40) & (y > 0.79)
    q = wp[m].astype('f8'); z = q[:, 2] - (0.005 - 0.055 * (q[:, 1] - 1.27)); d = np.c_[q[:, 0], 0 * z, np.maximum(z, 0.01)]; l = np.linalg.norm(d, axis=1)[:, None]; d /= l; o = np.c_[q[:, 0], q[:, 1], -0.185 - 0.10 * (q[:, 1] - 1.1) + z]
    uv, got = rays(o, d, tree, tri, JP, JUV, JI, -0.06, 0.09, 0.02); m[m] = got; print('chest: %d pixels, %.1f %% met the jacket' % (len(q), got.mean() * 100)); return m, uv[got]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--res', type=int, default=1024); ap.add_argument('--lembar'); ap.add_argument('--jaket', nargs='*', help='only these'); a = ap.parse_args(); R = a.res
    P, N, UV, I = rider(); JP, JUV, JI = jacket(); pts, uvs, tri = points(JP, JUV, JI); print('rider %d corners, jacket %d corners, %d points on the jacket' % (len(P), len(JP), len(pts)))
    pos, nor, hit = raster(P, N, UV, I, R); yy, xx = np.mgrid[0:R, 0:R]; coat = in_coat((xx + 0.5) * 1024 / R, (yy + 0.5) * 1024 / R); m = coat & hit; print('coat pixels %d, on the rider %d' % (coat.sum(), m.sum()))
    q = pos[m].astype('f8'); qn = nor[m].astype('f8'); qn /= np.linalg.norm(qn, axis=1)[:, None] + 1e-9; tree = cKDTree(pts); ruv, got = rays(q, qn, tree, tri, JP, JUV, JI); d, k = tree.query(q); ruv[~got] = uvs[k[~got]]; print('rays that met the jacket: %.1f %%; nearest point for the rest, median %.1f mm away' % (got.mean() * 100, np.median(d[~got]) * 1000 if (~got).any() else 0))
    juv = np.zeros((R, R, 2)); juv[m] = ruv; md, duv = dada(*raster(*rider(WALKER), R), R, tree, tri, JP, JUV, JI); juv[md] = duv; m = m | md; idx = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); juv = juv[idx[0], idx[1]]  # pixels of the coat that no triangle covers take the nearest one
    base = np.asarray(Image.open(DIR + BASE).convert('RGB')); h = base.shape[0] // 2; base = np.asarray(Image.fromarray(base[:h, :h]).resize((R, R), Image.LANCZOS)).astype('f4'); soft = ndimage.gaussian_filter(coat.astype('f4'), 0.7)[..., None]; out = []
    for name in a.jaket or JAKET:
        J = np.asarray(Image.open(DIR + 'jk_%s.jpg' % name).convert('RGB')).astype('f4'); c = sample(J, juv.reshape(-1, 2)).reshape(R, R, 3); im = Image.fromarray(np.clip(base * (1 - soft) + c * soft, 0, 255).astype('u1')); im.save(DIR + 'kaki_%s.jpg' % name, quality=88, optimize=True); out.append(im); print('kaki_%s.jpg' % name)
    if a.lembar: s = Image.new('RGB', (512 * len(out), 512)); [s.paste(im.resize((512, 512)), (512 * i, 0)) for i, im in enumerate(out)]; s.save(a.lembar); print(a.lembar)


if __name__ == '__main__':
    main()
