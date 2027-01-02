"""Finds the turn signals of every bike model, for the glow that blinks there (SEIN in jalan-desa/src/gunung/main.js).

    python -P tools/sein.py [keys]            prints a row per bike: x, y, z of the rear pair and of the front pair (x of the left one, +x), and how each was found
    python -P tools/sein.py --lihat [keys]    also draws .work/tmp/sein_<n>.png: each bike from behind and from the front, as the game colours it, with a
                                              grid of 10 cm and a ring round each place (green: found by colour, blue: from PAKSA)
    python -P tools/sein.py --tabel           prints the table for main.js

A signal is found by colour: a small amber piece that the bike has on both sides alike (picture times corner colour). Where the lenses are clear, or the
colour finds a reflector or amber paint, PAKSA holds x and y as read from the sheet; z is then the surface that the view sees there.
Needs numpy, scipy and Pillow.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lengan import Glb, D

AKAR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAKSA = {  # key: {'b': [x, y], 'd': [x, y]} (belakang, depan), or [x, y, z]
    'aerok': {'d': [0.17, 0.77]}, 'alva': {'d': [0.125, 0.79]}, 'bros': {'d': [0.155, 1.03]}, 'cb125': {'b': [0.10, 0.645], 'd': [0.15, 0.84]}, 'cub': {'b': [0.11, 0.57], 'd': [0.14, 0.935]}, 'es2': {'b': [0.09, 0.62], 'd': [0.125, 0.89]},
    'forza': {'b': [0.14, 0.80]}, 'fox350': {'b': [0.14, 0.74], 'd': [0.11, 0.80]}, 'fox500': {'d': [0.13, 0.84]}, 'foxr': {'d': [0.15, 0.74]}, 'gesits': {'b': [0.135, 0.74], 'd': [0.13, 0.86]}, 'glide': {'b': [0.155, 0.565]}, 'iron': {'b': [0.18, 0.60]},
    'jupiterz': {'d': [0.14, 0.965]}, 'kirana': {'d': [0.125, 0.97]}, 'kurir': {'b': [0.17, 0.60], 'd': [0.19, 0.985]}, 'mio': {'b': [0.075, 0.73]}, 'naked': {'b': [0.13, 0.80, -0.70], 'd': [0.168, 0.962]}, 'nmax': {'b': [0.10, 0.75], 'd': [0.13, 0.80]},
    'ola': {'b': [0.16, 0.575]}, 'omo': {'b': [0.11, 0.74], 'd': [0.22, 0.655]}, 'pcx': {'b': [0.115, 0.775], 'd': [0.16, 0.90]}, 'pulsar': {'d': [0.222, 0.892]}, 'r15': {'b': [0.17, 0.76], 'd': [0.29, 0.567]}, 'r15v2': {'d': [0.272, 0.545]},
    'r3': {'b': [0.14, 0.785], 'd': [0.282, 0.675]}, 'raya': {'b': [0.12, 0.75], 'd': [0.14, 0.72]}, 'revo': {'b': [0.075, 0.71], 'd': [0.145, 0.975]}, 'rxk': {'b': [0.11, 0.78], 'd': [0.16, 0.905]}, 'satria': {'d': [0.10, 0.84]}, 'siam': {'d': [0.13, 0.69]},
    'srgt': {'b': [0.14, 0.765]}, 'ss180': {'b': [0.175, 0.45], 'd': [0.193, 0.935]}, 'suprax': {'d': [0.158, 0.735]}, 'tx3000': {'b': [0.14, 0.82], 'd': [0.15, 0.72]}, 'volta': {'b': [0.12, 0.765], 'd': [0.13, 1.04]}, 'wing': {'b': [0.22, 0.685]},
    'xmax': {'d': [0.16, 0.77]}, 'zx6r': {'b': [0.14, 0.835]},
}
PX, LEBAR, Y0, Y1 = 400, 1.0, 0.15, 1.3  # the views: pixels a metre, width in metres, lowest and highest y

def baca(k):
    G = Glb(os.path.join(D, f'p_{k}.glb')); p = G.j['meshes'][0]['primitives'][0]; A = p['attributes']
    def ambil(n):
        a = G.j['accessors'][A[n]]; v = G.j['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5121: np.uint8, 5123: np.uint16}[a['componentType']]; c = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; st = v.get('byteStride'); o = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        if st and st != np.dtype(t).itemsize * c: X = np.stack([np.frombuffer(G.B, t, c, o + i * st) for i in range(a['count'])])
        else: X = np.frombuffer(G.B, t, a['count'] * c, o).reshape(-1, c)
        X = X.astype(np.float64); return X / {np.uint8: 255, np.uint16: 65535}.get(t, 1) if a.get('normalized') or t != np.float32 else X
    from PIL import Image
    V = G.get(G.base); uv = ambil('TEXCOORD_0'); col = ambil('COLOR_0')[:, :3] if 'COLOR_0' in A else np.ones((len(V), 3)); w = ambil('_WHEEL')[:, 0] if '_WHEEL' in A else np.zeros(len(V)); im = np.asarray(Image.open(os.path.join(D, f'p_{k}.jpg')).convert('RGB')).astype(np.float64) / 255; return V, G.F, uv, col, w, im

def tekstur(im, uv): H, W = im.shape[:2]; return im[np.clip((uv[:, 1] % 1) * H, 0, H - 1).astype(int), np.clip((uv[:, 0] % 1) * W, 0, W - 1).astype(int)]

def titik(T, rng, rapat=0.006, batas=2000):
    """Random points on the triangles T: their triangle and the three weights."""
    A = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) / 2; n = np.minimum(np.ceil(A / rapat ** 2).astype(int) + 1, batas); i = np.repeat(np.arange(len(T)), n); u = rng.random(len(i)); v = rng.random(len(i)); s = u + v > 1; u[s] = 1 - u[s]; v[s] = 1 - v[s]; return i, np.stack([1 - u - v, u, v], 1)

def cari(k):
    from scipy import ndimage
    V, F, uv, col, w, im = baca(k); C = tekstur(im, uv[F].mean(1)) * col[F].mean(1); r, g, b = C[:, 0], C[:, 1], C[:, 2]; ok = (w[F].max(1) == 0)
    amber = ok & (r > 0.42) & (g > 0.22 * r) & (g < 0.78 * r) & (b < 0.38 * r); T = V[F]; rng = np.random.default_rng(1); out = dict(k=k, V=V, F=F, uv=uv, col=col, im=im, pasang=[])
    if amber.any():
        i, W3 = titik(T[amber], rng); P = (T[amber][i] * W3[:, :, None]).sum(1); c = 0.02; lo = P.min(0) - c; n = np.ceil((P.max(0) - lo) / c).astype(int) + 2; g3 = np.zeros(n, bool); ix = ((P - lo) / c).astype(int); g3[ix[:, 0], ix[:, 1], ix[:, 2]] = True; lab, m = ndimage.label(g3, np.ones((3, 3, 3))); L = lab[ix[:, 0], ix[:, 1], ix[:, 2]]; K = []
        for j in range(1, m + 1):
            q = P[L == j]; e = q.max(0) - q.min(0)
            if len(q) >= 6 and e.max() <= 0.16: K.append(dict(c=q.mean(0), n=len(q)))
        for a in K:
            if a['c'][0] < 0.05: continue
            for b2 in K:
                if b2['c'][0] < -0.05 and np.linalg.norm(a['c'] * [-1, 1, 1] - b2['c']) < 0.04: out['pasang'].append(dict(x=(a['c'][0] - b2['c'][0]) / 2, y=(a['c'][1] + b2['c'][1]) / 2, z=(a['c'][2] + b2['c'][2]) / 2, n=a['n'] + b2['n'])); break
    z0, z1 = V[:, 2].min(), V[:, 2].max(); mid = (z0 + z1) / 2; R = [p for p in out['pasang'] if p['z'] < mid - 0.15 and p['y'] > 0.35]; Fd = [p for p in out['pasang'] if p['z'] > mid + 0.15 and p['y'] > 0.35]
    pilih = lambda L: (lambda p: [round(float(p['x']), 3), round(float(p['y']), 3), round(float(p['z']), 3)])(max(L, key=lambda p: p['x'] + 0.3 * p['y'])) if L else None  # the pair furthest out and up: side reflectors sit low on the fork
    out['b'], out['d'] = pilih(R), pilih(Fd); out['cara'] = ['warna' if R else '-', 'warna' if Fd else '-']; out['z'] = (z0, z1); return out

def pandang(o, sisi, rng):
    """The bike from behind (sisi -1) or from the front (1): picture and the z of what is seen, per pixel."""
    V, F = o['V'], o['F']; z0, z1 = o['z']; T = V[F]; m = (T[:, :, 2].min(1) < z0 + 1.1) if sisi < 0 else (T[:, :, 2].max(1) > z1 - 1.1); Fm = F[m]; T = T[m]; i, W3 = titik(T, rng, 0.0016, 400000); P = (T[i] * W3[:, :, None]).sum(1); ok = (P[:, 2] < z0 + 1.1) if sisi < 0 else (P[:, 2] > z1 - 1.1); i, W3, P = i[ok], W3[ok], P[ok]
    C = tekstur(o['im'], (o['uv'][Fm][i] * W3[:, :, None]).sum(1)) * np.clip((o['col'][Fm][i] * W3[:, :, None]).sum(1), 0, 1) ** 0.45; N = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N /= np.linalg.norm(N, axis=1)[:, None] + 1e-12; C = C * (0.5 + 0.5 * np.abs(N[i] @ np.array([0.25, 0.45, 0.86 * sisi])))[:, None]
    W, H = int(LEBAR * PX), int((Y1 - Y0) * PX); x = (W / 2 + sisi * P[:, 0] * PX).astype(int); y = (H - (P[:, 1] - Y0) * PX).astype(int); ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); x, y, P, C = x[ok], y[ok], P[ok], C[ok]; u = np.argsort(-sisi * P[:, 2]); _, f = np.unique((y * W + x)[u], return_index=True); j = u[f]; im = np.full((H, W, 3), 1.0); Z = np.full((H, W), np.nan); im[y[j], x[j]] = C[j]; Z[y[j], x[j]] = P[j, 2]; return im, Z

def letak(o, rng):
    """Fills in PAKSA; returns the two pictures."""
    pk = PAKSA.get(o['k'], {}); G = []
    for s, sisi in (('b', -1), ('d', 1)):
        im, Z = pandang(o, sisi, rng); G.append(im); q = pk.get(s)
        if q is None: continue
        if len(q) == 2:
            W, H = Z.shape[1], Z.shape[0]; cx, cy = int(W / 2 + sisi * q[0] * PX), int(H - (q[1] - Y0) * PX); a = Z[max(cy - 5, 0):cy + 6, max(cx - 5, 0):cx + 6]; a = a[~np.isnan(a)]
            if not len(a): print(f"  {o['k']} {s}: nothing of the bike at {q}", file=sys.stderr); q = [q[0], q[1], (o['z'][0] if sisi < 0 else o['z'][1])]
            else: q = [q[0], q[1], round(float(np.median(a)), 3)]
        o[s] = list(q); o['cara'][0 if s == 'b' else 1] = 'paksa'
    return G

def gambar(L, f, rng):
    from PIL import Image, ImageDraw
    W, H = int(LEBAR * PX), int((Y1 - Y0) * PX); kolom = 2; im = Image.new('RGB', (W * 2 * kolom, H * ((len(L) + kolom - 1) // kolom)), 'white'); d = ImageDraw.Draw(im)
    for n, o in enumerate(L):
        for c, sisi in enumerate((-1, 1)):
            ox, oy = (n % kolom) * 2 * W + c * W, (n // kolom) * H; im.paste(Image.fromarray((np.clip(o['G'][c], 0, 1) * 255).astype(np.uint8)), (ox, oy)); S = o['b' if c == 0 else 'd']; cara = o['cara'][c]
            for i in range(-4, 5): x = ox + W / 2 + i * 0.1 * PX; d.line((x, oy, x, oy + H), fill=(150, 170, 200) if i else (90, 110, 160)); d.text((x + 2, oy + H - 12), f'{abs(i) / 10:.1f}', (40, 60, 110))
            for i in range(2, 13): y = oy + H - (i * 0.1 - Y0) * PX; d.line((ox, y, ox + W, y), fill=(150, 170, 200)); d.text((ox + 2, y - 11), f'{i / 10:.1f}', (40, 60, 110))
            if S:
                for sx in (1, -1): x, y = ox + W / 2 + sisi * sx * S[0] * PX, oy + H - (S[1] - Y0) * PX; d.ellipse((x - 13, y - 13, x + 13, y + 13), outline=(0, 170, 60) if cara == 'warna' else (0, 90, 255), width=1)
            d.rectangle((ox, oy, ox + 190, oy + 13), fill='white'); d.text((ox + 3, oy + 1), f"{o['k']} {'belakang' if c == 0 else 'depan'} " + (f'{S[0]:.3f} {S[1]:.3f} {S[2]:.3f}' if S else 'NOT FOUND'), (0, 0, 0)); d.rectangle((ox, oy, ox + W - 1, oy + H - 1), outline=(60, 60, 60))
    im.save(f); print('saved', f)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('keys', nargs='*'); ap.add_argument('--lihat', action='store_true'); ap.add_argument('--tabel', action='store_true'); ap.add_argument('--out', default=os.path.join(AKAR, '.work', 'tmp', 'sein')); ap.add_argument('--isi', type=int, default=6, help='bikes a sheet'); a = ap.parse_args()
    keys = a.keys or sorted(f[3:-4] for f in os.listdir(D) if f.startswith('rl_') and f.endswith('.glb') and os.path.exists(os.path.join(D, f'p_{f[3:-4]}.glb'))); L = []; rng = np.random.default_rng(2)
    for k in keys:
        o = cari(k); o['G'] = letak(o, rng) if a.lihat or k in PAKSA else None; L.append(o)
        if not a.tabel: print(f"{k:>10}: b {o['b']} ({o['cara'][0]})  d {o['d']} ({o['cara'][1]})")
        for s in ('V', 'F', 'uv', 'col', 'im'): o.pop(s)
        if a.lihat and (len(L) % a.isi == 0 or k == keys[-1]): n = (len(L) - 1) // a.isi; gambar(L[n * a.isi:], f'{a.out}_{n}.png', rng); [x.pop('G') for x in L[n * a.isi:]]
    if a.tabel: print('const SEIN = { ' + ', '.join(f"{o['k']}: [{', '.join(str(v) for v in (o['b'] or [0, 0, 0]) + (o['d'] or [0, 0, 0]))}]" for o in L if o['b'] or o['d']) + ' };')
