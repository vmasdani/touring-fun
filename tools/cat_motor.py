# Marks the painted panels of the player's motorcycles (jalan-desa/assets/models/p_<key>.glb), so that the game can give them another
# colour (the menu row "Warna": modif.js, catMaterial in main.js). The mark is the one fleet.js already knows: alpha 0 in the corner colours.
# A rule per bike says which triangles are paint: tools/cat/<key>.json
#   { "pilih": "<expression>", "komponen": [0.25, 0.75], "gambar": 1, "catatan": "why" }
# `gambar`: 1 keeps the light and dark of the picture under a chosen colour (marked with alpha 0.25 in place of 0): for a bike whose creases, slots and dirt are only painted.
# 2 multiplies the chosen colour by the picture alone, where a brightness of 0.25 (linear) means "no change" (marked with alpha 0.4): for a bike with wear in its picture (satria).
# `pilih` is a Python expression over numpy arrays with one value per triangle; true = paint. `komponen` is optional: a connected part
# of the mesh with at most the first share of its area marked loses the mark, with at least the second share it is marked whole.
#
#   python -P tools/cat_motor.py --info r3              what the model is made of; pictures .work/cat/r3_asli.png and r3_bahan.png
#   python -P tools/cat_motor.py --bagian 2,6 r3        the connected parts of materials 2 and 6 (no numbers: of all), without the wheels
#   python -P tools/cat_motor.py --lihat r3             tries the rule: .work/cat/r3.png with the marked triangles in pink, writes nothing
#   python -P tools/cat_motor.py --lihat r3 --pilih "B(2, 6) & (y > 0.5)"     the same with a rule given here
#   python -P tools/cat_motor.py --lihat r3 --pandang kiri,atas --skala 700      only these views, larger (views: kiri kanan serong serong2 depan belakang atas)
#   python -P tools/cat_motor.py --titik r3 kiri:0.35,0.82     the triangle seen at z = 0.35, y = 0.82 in the view `kiri` (the grid in the pictures is in metres)
#   python -P tools/cat_motor.py r3 cub                 writes the marks into the models; --semua does every bike that has a rule
#
# Values in `pilih` (one per triangle): x, y, z middle of the triangle in metres (+x left side of the bike, +z forward); nx, ny, nz its normal;
# luas its area; u, v its place in the picture (0..1, v from the top); r, g, b and h, s, t (hue 0..1, saturation, brightness) its colour as drawn;
# kasar, logam roughness and metalness; roda true for what turns with a wheel; bahan = number of its material (--info lists them);
# komp = number of its connected part. Helpers: B(1, 4) material is one of these; K(...) the same for parts; kotak(x0, y0, z0, x1, y1, z1)
# inside this box; uv(u0, v0, u1, v1) inside this part of the picture; rona(h0, h1, smin=.3, tmin=.12) hue between (may wrap past 1);
# dekat(r, g, b, tol=.12) colour near this one (0..1). What turns with a wheel is never marked, unless the rule has "roda": true.
#
# How to find a rule: where the paint has a material of its own, start with B(n) and take small parts away by K(); where one picture covers the bike, pick whole
# parts with K() or the colour of the picture. Decals are tiny parts lying on a panel: a small box in space over the emblem catches them (x*x > ... for both sides).
# Look at `depan` and `belakang` after K(): a lamp can be part of a painted part. A model whose scene says front: 1 has a second skin inside; the pictures leave back faces out then.
# The pictures are drawn back to front per triangle, so a stray triangle in a slanted view can be a drawing fault: confirm it with --titik.
# A corner shared by a marked and an unmarked triangle is written twice, at the end of the file; nothing else in the file moves. The file notes
# which corners were added (scene extras `cat`), and every run takes them out again first: a rule always works on the unmarked model, and the
# numbers of the parts stay the same however often the marks are written.
import os, sys, json, struct, argparse, shutil, colorsys
import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); MOD = os.path.join(ROOT, 'jalan-desa', 'assets', 'models'); ATUR = os.path.join(ROOT, 'tools', 'cat'); KERJA = os.path.join(ROOT, '.work', 'cat'); ASLI = os.path.join(KERJA, 'asli')
T = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
DONOR = {'naked': os.path.join(ROOT, 'tools', 'naked_asal.glb'), 'mxking': os.path.join(ROOT, 'tools', 'mxking_asal.glb')}  # a bike that has been rebuilt since others took parts from it: its model as it was then. Motor(k) of a builder reads this one, so the numbers of the parts stay; this tool itself reads the game's file
UJI = (1.0, 0.0, 0.86)  # the colour of the marked triangles in the pictures
SKALA = 400; PANDANG = None  # pixels per metre and the views to draw (--skala, --pandang)
VIEWS = [('kiri', 90, 0), ('kanan', -90, 0), ('serong', 38, 16), ('serong2', -142, 16), ('depan', 0, 0), ('belakang', 180, 0), ('atas', 90, 90)]  # name, where the camera stands (degrees round the bike, 0 = in front), how high


def baca(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); o = 20 + n + 8; A = []
    for a in j['accessors']:
        v = j['bufferViews'][a['bufferView']]; c = N[a['type']]; t = T[a['componentType']]; assert v.get('byteStride', 0) in (0, np.dtype(t).itemsize * c), 'interleaved data'
        d = np.frombuffer(b, t, a['count'] * c, o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).copy(); A.append(d.reshape(-1, c) if c > 1 else d)
    assert not any('bufferView' in i for i in j.get('images', [])), 'pictures inside the file'
    return j, A


def tulis(path, j, A):
    j = json.loads(json.dumps(j)); blob = bytearray(); views = []
    for i, (a, d) in enumerate(zip(j['accessors'], A)):
        old = j['bufferViews'][a['bufferView']]; d = np.ascontiguousarray(d, T[a['componentType']])
        while len(blob) % 4: blob.append(0)
        v = dict(buffer=0, byteOffset=len(blob), byteLength=d.nbytes)
        if 'target' in old: v['target'] = old['target']
        blob += d.tobytes(); views.append(v); a['bufferView'] = i; a.pop('byteOffset', None); a['count'] = len(d)
        if 'min' in a: q = d.reshape(len(d), -1); a['min'] = q.min(0).tolist(); a['max'] = q.max(0).tolist()
    while len(blob) % 4: blob.append(0)
    j['bufferViews'] = views; j['buffers'] = [dict(byteLength=len(blob))]; s = json.dumps(j, separators=(',', ':')).encode(); s += b' ' * (-len(s) % 4)
    with open(path, 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(s) + len(blob)) + struct.pack('<II', len(s), 0x4E4F534A) + s + struct.pack('<II', len(blob), 0x004E4942) + bytes(blob))


def buka(k, donor=False):  # the model as it was before any mark: simpan() notes in the file which corners it added (scene extras `cat`), and they are taken out again here
    j, A = baca(DONOR[k] if donor and k in DONOR else os.path.join(MOD, f'p_{k}.glb')); p = j['meshes'][0]['primitives'][0]; c = (j['scenes'][0].get('extras') or {}).pop('cat', None)
    if c:
        n, d = c['n'], np.array(c['d'], np.int64); F = A[p['indices']].astype(np.int64); baru = F >= n; F[baru] = d[F[baru] - n]; A[p['indices']] = F
        for i in p['attributes'].values(): A[i] = A[i][:n]
    elif (A[p['attributes']['COLOR_0']][:, 3] < .5).any():  # marked by the first version of this tool, which kept the unmarked file beside its pictures
        old = os.path.join(ASLI, f'p_{k}.glb'); assert os.path.exists(old), f'p_{k}.glb has marks but no note of them: take the unmarked file from git first'; return baca(old)
    return j, A


def lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(c, 0, 1); return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


class Motor:
    def __init__(self, k, donor=True):
        self.k = k; self.j, self.A = buka(k, donor); p = self.j['meshes'][0]['primitives'][0]; self.p = p; at = p['attributes']; A = self.A; assert len(self.j['meshes']) == 1 and len(self.j['meshes'][0]['primitives']) == 1
        V = A[at['POSITION']].astype(np.float64); UV = A[at['TEXCOORD_0']].astype(np.float64); C = A[at['COLOR_0']]; C[:, 3] = 1; RM = A[at['TEXCOORD_1']]; WH = A[at['_WHEEL']]; F = A[p['indices']].reshape(-1, 3).astype(np.int64); self.V, self.F, self.C = V, F, C
        P = V[F]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); L = np.linalg.norm(n, axis=1); self.ada = L > 1e-10; self.luas = L / 2; self.n = n / np.maximum(L, 1e-12)[:, None]; self.cen = P.mean(1)
        im = np.asarray(Image.open(os.path.join(MOD, f'p_{k}.jpg')).convert('RGB'), np.float64) / 255; H, W = im.shape[:2]; self.im = im; tex = np.zeros((len(F), 3)); uvt = UV[F]
        for w in ([1 / 3, 1 / 3, 1 / 3], [.6, .2, .2], [.2, .6, .2], [.2, .2, .6]): q = (uvt * np.array(w)[None, :, None]).sum(1) % 1; tex += lin(im[np.minimum((q[:, 1] * H).astype(int), H - 1), np.minimum((q[:, 0] * W).astype(int), W - 1)])
        self.rgb = srgb(tex / 4 * C[F][:, :, :3].mean(1)); self.uv = uvt.mean(1) % 1; self.rm = RM[F].mean(1); self.roda = (WH[F][:, :, 0] > 0).any(1)
        self.hst = np.array([colorsys.rgb_to_hsv(*c) for c in self.rgb])
        for d in (2, 1):  # materials: the roughness, metalness and corner colour that a part of the source file had
            key = np.round(np.concatenate([RM[F[:, 0]], C[F[:, 0], :3]], 1), d); u, inv, cnt = np.unique(key, axis=0, return_inverse=True, return_counts=True)
            if len(u) <= 80 or d == 1: break
        order = np.argsort(-cnt, kind='stable'); rank = np.empty(len(u), int); rank[order] = np.arange(len(u)); self.bahan = rank[inv.reshape(-1)]; self.bkey = u[order]; self.bdes = d
        _, w = np.unique(np.round(V * 2000).astype(np.int64), axis=0, return_inverse=True); w = w.reshape(-1); par = np.arange(w.max() + 1)  # connected parts, over corners that lie in one place
        def find(a):
            while par[a] != a: par[a] = par[par[a]]; a = par[a]
            return a
        for a, b, c in w[F[self.ada]]:
            ra, rb, rc = find(a), find(b), find(c); par[rb] = ra; par[find(rc)] = ra
        root = np.array([find(a) for a in w[F[:, 0]]]); _, ki, kc = np.unique(root, return_inverse=True, return_counts=True); area = np.bincount(ki, self.luas); order = np.argsort(-area, kind='stable'); rank = np.empty(len(area), int); rank[order] = np.arange(len(area)); self.komp = rank[ki]

    def env(self):
        x, y, z = self.cen.T; h, s, t = self.hst.T; r, g, b = self.rgb.T; u, v = self.uv.T; nx, ny, nz = self.n.T; bahan, komp = self.bahan, self.komp
        def rona(h0, h1, smin=.3, tmin=.12): q = ((h >= h0) & (h <= h1)) if h0 <= h1 else ((h >= h0) | (h <= h1)); return q & (s >= smin) & (t >= tmin)
        return dict(np=np, x=x, y=y, z=z, nx=nx, ny=ny, nz=nz, luas=self.luas, u=u, v=v, r=r, g=g, b=b, h=h, s=s, t=t, kasar=self.rm[:, 0], logam=self.rm[:, 1], roda=self.roda, bahan=bahan, komp=komp,
                    B=lambda *a: np.isin(bahan, a), K=lambda *a: np.isin(komp, a), kotak=lambda x0, y0, z0, x1, y1, z1: (x >= x0) & (x <= x1) & (y >= y0) & (y <= y1) & (z >= z0) & (z <= z1),
                    uv=lambda u0, v0, u1, v1: (u >= u0) & (u <= u1) & (v >= v0) & (v <= v1), rona=rona, dekat=lambda R, G, Bl, tol=.12: np.sqrt((r - R) ** 2 + (g - G) ** 2 + (b - Bl) ** 2) <= tol)

    def pilih(self, rule):
        f = np.asarray(eval(rule['pilih'], {'__builtins__': {}}, self.env()), bool) & self.ada
        if not rule.get('roda'): f &= ~self.roda  # wheels stay as they are unless the rule has "roda": true
        if rule.get('komponen'):
            lo, hi = rule['komponen']; n = self.komp.max() + 1; share = np.bincount(self.komp, self.luas * f, n) / np.maximum(np.bincount(self.komp, self.luas * self.ada, n), 1e-12); f = np.where(share[self.komp] >= hi, self.ada & (rule.get('roda') or ~self.roda), np.where(share[self.komp] <= lo, False, f))
        return f

    def simpan(self, f, tanda=0):
        j, A, p = self.j, self.A, self.p; F = self.F.copy(); nv = len(self.V); vf = np.zeros(nv, bool); vn = np.zeros(nv, bool); vf[F[f]] = True; vn[F[~f & self.ada]] = True; both = np.where(vf & vn)[0]; remap = np.arange(nv); remap[both] = nv + np.arange(len(both))
        F[f] = remap[F[f]]; C = A[p['attributes']['COLOR_0']]; C[:, 3] = 1; C[vf & ~vn, 3] = tanda
        for name, i in p['attributes'].items(): A[i] = np.concatenate([A[i], A[i][both]])
        A[p['attributes']['COLOR_0']][nv:, 3] = tanda; ia = j['accessors'][p['indices']]; j['scenes'][0].setdefault('extras', {})['cat'] = dict(n=int(nv), d=both.tolist())  # the corners from n on are copies of these: buka() undoes it
        if F.max() > 65535 and ia['componentType'] == 5123: ia['componentType'] = 5125
        A[p['indices']] = F.reshape(-1); tulis(os.path.join(MOD, f'p_{self.k}.glb'), j, A); return len(both)

    # ---- pictures: every view drawn back to front, with a grid in metres ----
    def proyeksi(self, a, e):
        a, e = np.radians(a), np.radians(e); d = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)]); r = np.array([np.cos(a), 0, -np.sin(a)]); return r, np.cross(d, r), d

    def gambar(self, col, out, S=None, grid=True):
        S = S or SKALA; lo, hi = self.V.min(0), self.V.max(0); tiles = []; ada = np.where(self.ada)[0]; depan = (self.j['scenes'][0].get('extras') or {}).get('front')  # front: the game draws only the front faces of this model (a second skin lies inside it)
        for name, a, e in [v for v in VIEWS if not PANDANG or v[0] in PANDANG]:
            r, up, d = self.proyeksi(a, e); ok = ada[self.n[ada] @ d > 0] if depan else ada; P = self.V[self.F[ok]]; sx, sy, dep = P @ r, P @ up, (P @ d).mean(1); c8 = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]); x0, x1 = (c8 @ r).min() - .06, (c8 @ r).max() + .06; y0, y1 = (c8 @ up).min() - .06, (c8 @ up).max() + .06
            Wp, Hp = int((x1 - x0) * S * 2), int((y1 - y0) * S * 2); im = Image.new('RGB', (Wp, Hp), (232, 234, 236)); dr = ImageDraw.Draw(im); light = d + 0.45 * up + 0.3 * r; light /= np.linalg.norm(light); k = 0.5 + 0.5 * np.abs(self.n[ok] @ light); cc = (np.clip(col[ok] * k[:, None], 0, 1) * 255).astype(np.uint8)
            X = (sx - x0) * S * 2; Y = (y1 - sy) * S * 2
            for i in np.argsort(dep, kind='stable'): dr.polygon([(X[i, 0], Y[i, 0]), (X[i, 1], Y[i, 1]), (X[i, 2], Y[i, 2])], fill=tuple(cc[i]))
            im = im.resize((Wp // 2, Hp // 2), Image.LANCZOS); dr = ImageDraw.Draw(im)
            if grid and e < 80:  # horizontal axis: z for the side views (x for front and back), vertical: y
                side = abs(np.sin(np.radians(a))) > 0.99; front = abs(np.cos(np.radians(a))) > 0.99
                for yy in np.arange(0, y1, 0.1): Yp = (y1 - yy) * S; dr.line([(0, Yp), (im.width, Yp)], fill=(150, 150, 160) if round(yy * 10) % 5 == 0 else (205, 207, 212)); dr.text((2, Yp - 10), f'y{yy:.1f}', fill=(40, 40, 60))
                if side or front:
                    ax = r[2] if side else r[0]
                    for q in np.arange(-1.2, 1.25, 0.1):
                        Xp = (q * ax - x0) * S
                        if 0 <= Xp < im.width: dr.line([(Xp, 0), (Xp, im.height)], fill=(150, 150, 160) if round(q * 10) % 5 == 0 else (205, 207, 212)); dr.text((Xp + 2, 2), f'{"z" if side else "x"}{q:.1f}', fill=(40, 40, 60))
                # the grid lies over the bike: thin enough to read through
            dr.text((4, im.height - 12), name, fill=(0, 0, 0)); tiles.append(im)
        rows = [tiles[0:2], tiles[2:4], tiles[4:7]] if len(tiles) > 3 else [[t] for t in tiles]; Wt = max(sum(t.width for t in row) for row in rows); Ht = sum(max(t.height for t in row) for row in rows); sheet = Image.new('RGB', (Wt, Ht), (255, 255, 255)); y = 0
        for row in rows:
            x = 0
            for t in row: sheet.paste(t, (x, y)); x += t.width
            y += max(t.height for t in row)
        os.makedirs(os.path.dirname(out), exist_ok=True); sheet.save(out); return out

    def warna_uji(self, f): c = self.rgb.copy(); c[f] = UJI; return c

    def titik(self, spec):  # 'kiri:0.35,0.82' = the triangle seen at these grid values in a view; 'x,y,z' = the triangles nearest to a point
        if ':' in spec:
            name, q = spec.split(':'); a, e = next((a, e) for n, a, e in VIEWS if n == name); r, up, d = self.proyeksi(a, e); h, vv = map(float, q.split(',')); side = abs(np.sin(np.radians(a))) > 0.99; px = h * (r[2] if side else r[0]); P = self.V[self.F]; sx, sy = P @ r, P @ up
            def s(i, j): return (sx[:, i] - px) * (sy[:, j] - vv) - (sx[:, j] - px) * (sy[:, i] - vv)
            a0, a1, a2 = s(0, 1), s(1, 2), s(2, 0); inside = self.ada & (((a0 >= 0) & (a1 >= 0) & (a2 >= 0)) | ((a0 <= 0) & (a1 <= 0) & (a2 <= 0))); ids = np.where(inside)[0]; ids = ids[np.argsort(-(self.cen[ids] @ d))][:4]
        else: p = np.array(list(map(float, spec.split(',')))); ids = np.argsort(np.linalg.norm(self.cen - p, axis=1) + (~self.ada) * 9)[:6]
        for i in ids: print(f'  tri {i}: bahan {self.bahan[i]}, komp {self.komp[i]} (area {np.sum(self.luas[self.komp == self.komp[i]]):.4f} m2), middle {np.round(self.cen[i], 3).tolist()}, rgb {np.round(self.rgb[i], 2).tolist()}, hst {np.round(self.hst[i], 2).tolist()}, uv {np.round(self.uv[i], 3).tolist()}, kasar {self.rm[i, 0]:.2f}, logam {self.rm[i, 1]:.2f}, roda {bool(self.roda[i])}' + ('  <- nearest to the camera' if ':' in spec and i == ids[0] else ''))

    def bagian(self, B=None, least=.002):  # the connected parts of each material: the useful unit of a rule is often B(n) & K(...)
        for b in (B or range(int(self.bahan.max()) + 1)):
            a = (self.bahan == b) & ~self.roda & self.ada
            for k in np.unique(self.komp[a]):
                q = a & (self.komp == k); A = self.luas[q].sum()
                if A < least: continue
                c = self.V[self.F[q]].reshape(-1, 3); lo, hi = c.min(0), c.max(0); r = (self.rgb[q] * self.luas[q][:, None]).sum(0) / A; print(f'  B{b} K{k}  tris {int(q.sum()):5d}  area {A:.3f}  rgb {r[0]:.2f} {r[1]:.2f} {r[2]:.2f}  x {lo[0]:.2f}..{hi[0]:.2f}  y {lo[1]:.2f}..{hi[1]:.2f}  z {lo[2]:.2f}..{hi[2]:.2f}')

    def info(self):
        print(f'{self.k}: {len(self.V)} corners, {int(self.ada.sum())} triangles, {self.komp.max() + 1} connected parts, picture {self.im.shape[1]} x {self.im.shape[0]}, size {np.round(self.V.min(0), 2).tolist()} to {np.round(self.V.max(0), 2).tolist()}')
        nb = self.bahan.max() + 1; pal = np.array([colorsys.hsv_to_rgb((i * 0.381966) % 1, 0.55 + 0.45 * ((i * 7) % 3) / 2, 1 - 0.3 * ((i // 3) % 3) / 2) for i in range(max(nb, self.komp.max() + 1))])
        print(f'materials (bahan), by roughness, metalness and corner colour rounded to {self.bdes} decimals; the colour in <key>_bahan.png is given as hex:')
        for i in range(min(nb, 80)):
            m = (self.bahan == i) & self.ada
            if not m.any(): continue
            c = self.cen[m]; col = (self.rgb[m] * self.luas[m][:, None]).sum(0) / max(self.luas[m].sum(), 1e-12); hx = '#%02x%02x%02x' % tuple((pal[i] * 255).astype(int)); print(f'  {i:2d} {hx}  tris {int(m.sum()):5d}  area {self.luas[m].sum():.3f}  kasar {self.bkey[i][0]:.2f} logam {self.bkey[i][1]:.2f} corner colour {np.round(self.bkey[i][2:], 2).tolist()}  drawn rgb {np.round(col, 2).tolist()}  wheel {int(self.roda[m].mean() * 100)}%  y {c[:, 1].min():.2f}..{c[:, 1].max():.2f} z {c[:, 2].min():.2f}..{c[:, 2].max():.2f} |x| up to {np.abs(c[:, 0]).max():.2f}')
        print('largest connected parts (komp): area, colour as drawn, place');
        for i in range(min(self.komp.max() + 1, 40)):
            m = (self.komp == i) & self.ada; c = self.cen[m]; col = (self.rgb[m] * self.luas[m][:, None]).sum(0) / max(self.luas[m].sum(), 1e-12); print(f'  {i:2d} area {self.luas[m].sum():.3f} tris {int(m.sum()):5d} rgb {np.round(col, 2).tolist()} bahan {sorted(set(self.bahan[m].tolist()))[:8]} wheel {int(self.roda[m].mean() * 100)}% y {c[:, 1].min():.2f}..{c[:, 1].max():.2f} z {c[:, 2].min():.2f}..{c[:, 2].max():.2f} x {c[:, 0].min():.2f}..{c[:, 0].max():.2f}')
        print(self.gambar(self.rgb, os.path.join(KERJA, f'{self.k}_asli.png'))); print(self.gambar(pal[self.bahan], os.path.join(KERJA, f'{self.k}_bahan.png'), grid=False))


def aturan(k, expr=None):
    if expr: return dict(pilih=expr)
    f = os.path.join(ATUR, f'{k}.json'); return json.load(open(f, encoding='utf-8')) if os.path.exists(f) else None


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--info', action='store_true'); ap.add_argument('--lihat', action='store_true'); ap.add_argument('--pilih'); ap.add_argument('--komponen'); ap.add_argument('--titik', nargs='*'); ap.add_argument('--semua', action='store_true'); ap.add_argument('--skala', type=int); ap.add_argument('--bagian', nargs='?', const='', help='list the connected parts per material, of these materials (1,4) or of all'); ap.add_argument('--pandang'); a = ap.parse_args(); SKALA = a.skala or SKALA; PANDANG = a.pandang.split(',') if a.pandang else None
    names = sorted(f[:-5] for f in os.listdir(ATUR) if f.endswith('.json')) if a.semua else a.names
    if a.titik: names, a.titik = [a.titik[0]], a.titik[1:]
    for k in names:
        m = Motor(k, donor=False)
        if a.info: m.info(); continue
        if a.bagian is not None: m.bagian([int(q) for q in a.bagian.split(',')] if a.bagian else None); continue
        if a.titik:
            for s in a.titik: print(s); m.titik(s)
            continue
        rule = aturan(k, a.pilih)
        if not rule: print(f'{k}: no rule in tools/cat/{k}.json'); continue
        if a.komponen: rule['komponen'] = [float(v) for v in a.komponen.split(',')]
        f = m.pilih(rule); share = m.luas[f].sum() / m.luas[m.ada].sum(); c = m.cen[f]
        print(f'{k}: {int(f.sum())} of {int(m.ada.sum())} triangles are paint, {share * 100:.1f} % of the surface' + (f', y {c[:, 1].min():.2f}..{c[:, 1].max():.2f}, z {c[:, 2].min():.2f}..{c[:, 2].max():.2f}' if f.any() else ''))
        if a.lihat: print(m.gambar(m.warna_uji(f), os.path.join(KERJA, f'{k}.png')))
        else: print(f'  written, {m.simpan(f, {1: .25, 2: .4}.get(rule.get('gambar'), 0))} corners doubled at the edge of the paint')
