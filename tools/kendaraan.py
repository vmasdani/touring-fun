# Turns a downloaded glTF vehicle (a folder with scene.gltf, as Sketchfab packs it) into the two files the game loads:
#   jalan-desa/assets/models/<name>.glb   two detail levels (nodes L0 and L1), no textures inside
#   jalan-desa/assets/models/<name>.jpg   one picture for all parts
# The vertex data is what fleet.js expects: uv, colour (alpha 0 = paint that takes the traffic tint), uv1 = roughness and metalness,
# _WHEEL = height and z of the axle for every vertex that turns (0 for the rest). The model faces +z, stands on y = 0, x is centred.
#
#   python tools/kendaraan.py [name ...]          converts the named models, or all; they are listed in MODELS below
#   python tools/kendaraan.py --info <folder>     lists the parts and materials of downloads/kendaraan/<folder>
# To look at the result as the game draws it: tools/kendaraan.html?m=<name>,<name> on the development server.
#
# Before adding a model: read its page, not only the licence label. Models taken from other games are not ours to share.
import argparse, json, os, re, struct, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = os.path.join(ROOT, 'downloads', 'kendaraan'); OUT = os.path.join(ROOT, 'jalan-desa', 'assets', 'models'); RIDERS = os.path.join(ROOT, 'tools', 'pengendara')  # riders without a motorcycle, in the format of the game
CT = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8, 5120: np.int8, 5122: np.int16}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

# One entry per vehicle. Patterns are regular expressions on "path of the part/name of its material".
#   front   where the nose points in the file: '+x', '-x', '+z' or '-z'
#   length  metres, nose to tail; 0 keeps the size of the file
#   drop    parts to leave out (interior, maker's badges)
#   glass   window panes: drawn dark and shiny, because the game has no see-through vehicles
#   paint   parts that take the traffic tint; `paint_if` can narrow it down by place (x, y, z in metres, after turning)
#   wheel   parts that turn; 'auto' finds tyres by their shape. Pieces that sit round an axle (rims, hubs, discs) turn along
#   plate   number plates of the file: left out, a plate in the Indonesian style is put in their place
ZH = dict(front='+x', drop=r'(?i)interior|steering|badges|_inner|enginebay|trunk_cover', glass=r'(?i)windshield|glass_(driver|pass|rear|body)|(body|rear)_glass', paint=r'(?i)/[^/]*body(mat)?$', wheel=r'(?i)whe+l+stock', plate=r'(?i)numberplate|np_stock', lamp=r'(?i)lights|blinkers|reverse')  # the cars of Daniel Zhabotinsky share one layout
MODELS = {
    'truk_lct95': dict(ZH, dir='lct95', length=5.9, paint_if=lambda p: p[:, 2] > 1.3),  # only the cab takes the tint, the box stays pale
    'truk_lct07': dict(ZH, dir='lct07', length=5.8, paint_if=lambda p: p[:, 2] > 1.3),
    'kiri': dict(ZH, dir='kiri10', length=4.4), 'urban': dict(ZH, dir='urban10', length=4.3), 'ace': dict(ZH, dir='ace11', length=3.9), 'carter': dict(ZH, dir='carter98', length=4.8),
    'shvan': dict(ZH, dir='shvan92', length=4.6), 'conquer': dict(ZH, dir='conquer89', length=4.9),
    'truk_dump': dict(dir='dump', front='+z', length=7.4, wheel='auto', glass=r'/Glass$'),
    # motorcycles carry a rider (rider: a file in tools/pengendara, or a traffic motorcycle of the game), moved by rider_at and scaled by rider_k; its tiles of that picture go to the bottom row.
    # p_ is the same motorcycle for the player: more triangles, a larger picture, one level, no rider (the rider is rl_<bike>.glb).
    'm_cub': dict(CUB := dict(dir='cub', moto=1, front='+z', length=1.87, straight=1, cut=[(-1, 1, -1, 0.21, -0.26, -0.09)], level=1, respoke=1, wheel='auto', spokes=1), respoke='lite', rider_k=0.95, rider_at=(0, 0.03, 0), rider='bebek', keep={(0, 2): (0, 2), (1, 2): (1, 2), (2, 2): (2, 2)}, grid=3, size=1536, near=12000, far=2600),
    'm_ola': dict(OLA := dict(dir='ola', moto=1, front='+z', length=1.86, wheel=r'/wheels/'), paint=r'/main_color/', rider='m_vino', keep={(0, 2): (0, 2), (1, 2): (1, 2), (2, 1): (2, 2)}, grid=3, size=1536, near=12000, far=2600),
    'p_cub': dict(CUB, size=2048, tile=1024, near=30000, far=0), 'p_ola': dict(OLA, size=2048, tile=1024, near=30000, far=0),
    'p_cb125': dict(dir='cb125', moto=1, front='+x', length=1.9, upright=1, level=1, cut=[(0, 0.4, -0.05, 0.3, -0.25, -0.05)], wheel='auto', spokes=2, size=2048, tile=896, near=32000, far=0),  # modelled on its side stand, which is left out
    'p_pcx': dict(dir='pcx', moto=1, front='+x', length=1.94, drop=r'Placa-Mercosul|logo002|hondaChromeLogo|vidro_painel|Cube\.047_27', glass=r'/bolha$', wheel='auto', size=2048, tile=896, near=32000, far=0),  # its plate, the maker's badges and the clear covers of the dash and the tail lamp are left out
    'p_skywave': dict(dir='skywave', moto=1, front='-z', length=2.27, wheel='auto', spokes=3, size=2048, tile=1024, near=32000, far=0),
    'p_ybr': dict(dir='ybr', moto=1, front='+z', length=1.98, level=1, drop=r'/ground$|Cylinder\.028/|Cube\.021/|Plane\.056/|BezierCircle\.001/|Cylinder\.041/', cat=[('material_base', (2725, 2500, 2895, 2705), (31, 27, 28))], wheel='auto', spokes=3, size=2048, tile=1024, halus=1, near=32000, far=0),
    'p_siam': dict(dir='siam', moto=1, front='+z', length=1.8, susun='lurus_n4', tengah=1, polos=1, wheel=r'^roda', kisi=0.004, size=2048, tile=1024, halus=1, near=32000, far=0),
    'p_kurir': dict(dir='kurir', moto=1, front='-z', length=1.85, wheel='auto', kisi=0.004, size=512, halus=1, near=32000, far=0),  # no pictures in the file, only plain colours
    'p_bros': dict(dir='bros', moto=1, front='-z', length=2.05, wheel='auto', spokes=2, warna=[(r'^(Mirror|Chrome)$', (.52, .53, .55), .22, .6), (r'^FrontSuspension$', (.3, .3, .31), .45, .4), (r'^(Engine|ScratchedSteel)$', (.14, .14, .145), .55, .4), (r'^(BrakeDisk|Sprocket)$', (.4, .4, .41), .35, .6)], size=2048, tile=512, halus=1, near=32000, far=0),
    'p_revo': dict(dir='revo', moto=1, front='+z', length=1.91, susun='lurus_revo', tengah=1, wheel=r'^roda', size=2048, tile=1792, near=36000, far=0),  # one skin: lurus_revo cuts the wheels out and builds them anew
    'p_mxking': dict(dir='mxking', moto=1, front='-z', length=1.975, susun='exciter', level=1, wheel='auto', spokes=3, size=512, halus=1, near=32000, far=0, warna=[(r'_181818$|_000000$|_001800$', (.012, .0125, .014), .55, .1), (r'_f0', (.72, .006, .008), .3, .25), (r'^Plane\.001_181818', (.012, .0125, .014), .34, .2), (r'^Cube_', (.011, .011, .012), .85, 0), (r'^Torus\.0(01|21)_', (.012, .012, .0125), .95, 0), (r'^Torus\.0(02|05|06|20)_', (.72, .006, .008), .36, .25), (r'^Torus\.0(04|09|1[1-359])_|^Torus\.014__0$', (.05, .05, .053), .45, .5), (r'^Cylinder\.00[57]_', (.42, .42, .43), .32, .65), (r'^(Cylinder\.001_181818|Cube\.001_)', (.03, .03, .032), .5, .4), (r'^Cylinder\.0(13|01_48|02_)|^Cylinder_48|^(bolt|cilinder|material|cap|Braketube)', (.35, .35, .36), .35, .6), (r'^Plane\.007_', (.3, .3, .31), .45, .5), (r'^Cylinder\.011_', (.03, .03, .032), .5, .4), (r'^Caliper|^Cylinder_f0', (.6, .008, .008), .4, .3), (r'^Cube\.003_', (.012, .0125, .014), .5, .1), (r'^Plane\.017_f0', (.012, .016, .02), .08, 0), (r'^(lightglass|Material\.004)', (.8, .82, .84), .12, .1), (r'^(Material\.005|backlightglass|Plane\.0(15|22)_)', (.42, .004, .006), .15, .1), (r'^karet$', (.015, .015, .016), .9, 0)]),  # its picture is only a chart of colours: every part points at a few fields of it
    'p_ss180': dict(dir='ss180', moto=1, front='-z', susun='ss180', tengah=1, wheel=r'^roda', size=512, halus=1, near=32000, far=0),  # no pictures, only plain colours; its script badge is left out
    'p_sprint': dict(dir='sprint', moto=1, front='+z', susun='sprint', tengah=1, wheel=r'^roda', size=2048, tile=1792, halus=1, near=32000, far=0),  # without its outline shell; the maker's name on the spare wheel is painted over
    'p_xadv': dict(dir='xadv', moto=1, front='-z', susun='xadv', tengah=1, wheel=r'^roda_', spokes=2, size=1024, tile=512, halus=1, near=28000, far=0),  # nearly no colours in the file; its plate and the maker's names are left out
}

def quat(q):
    x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def read(d):
    """All triangles of the file (scene.gltf, or scene.glb with everything inside) in world space, one entry per primitive, and its materials."""
    if os.path.exists(os.path.join(d, 'scene.gltf')): j = json.load(open(os.path.join(d, 'scene.gltf'), encoding='utf-8')); B = [open(os.path.join(d, b['uri']), 'rb').read() for b in j['buffers']]
    else:
        raw = open(os.path.join(d, 'scene.glb'), 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + n]); B = [raw[20 + n + 8:]]; os.makedirs(os.path.join(d, 'gambar'), exist_ok=True)
        for i, im in enumerate(j.get('images', [])):  # pictures inside the file are written next to it once
            v = j['bufferViews'][im['bufferView']]; im['uri'] = f"gambar/{i}.{'png' if 'png' in im.get('mimeType', '') else 'jpg'}"; f = os.path.join(d, im['uri'])
            if not os.path.exists(f): open(f, 'wb').write(B[0][v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])
    def acc(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; n = NC[a['type']]; dt = np.dtype(CT[a['componentType']]); st = v.get('byteStride') or dt.itemsize * n; off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
        raw = np.frombuffer(B[v['buffer']], np.uint8, st * (a['count'] - 1) + dt.itemsize * n, off)
        out = np.lib.stride_tricks.as_strided(raw, (a['count'], dt.itemsize * n), (st, 1)).copy().view(dt).reshape(a['count'], n).astype(np.float64 if dt.kind == 'f' else np.int64)
        return out / np.iinfo(dt).max if a.get('normalized') else out
    def mat(n):
        if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
        M = np.eye(4); M[:3, :3] = quat(n.get('rotation', [0, 0, 0, 1])) * np.array(n.get('scale', [1, 1, 1])); M[:3, 3] = n.get('translation', [0, 0, 0]); return M
    out = []
    def walk(i, M, path):
        n = j['nodes'][i]; M = M @ mat(n); path = path + [n.get('name', '')]
        if 'mesh' in n:
            for p in j['meshes'][n['mesh']]['primitives']:
                if p.get('mode', 4) != 4: continue
                A = p['attributes']; V = acc(A['POSITION']) @ M[:3, :3].T + M[:3, 3]; F = acc(p['indices']).reshape(-1, 3) if 'indices' in p else np.arange(len(V)).reshape(-1, 3)
                N = acc(A['NORMAL']) @ np.linalg.inv(M[:3, :3]) if 'NORMAL' in A else np.zeros_like(V)
                if np.linalg.det(M[:3, :3]) < 0: F = F[:, ::-1]
                out.append(dict(V=V, N=N, UV=acc(A['TEXCOORD_0'])[:, :2] if 'TEXCOORD_0' in A else np.zeros((len(V), 2)), F=F, mat=p.get('material'), name='/'.join(x for x in path if x)))
        for c in n.get('children', []): walk(c, M, path)
    for r in j['scenes'][j.get('scene', 0)]['nodes']: walk(r, np.eye(4), [])
    mats = []
    for m in j.get('materials', []):
        p = m.get('pbrMetallicRoughness', {}); t = p.get('baseColorTexture'); im = None
        if t is not None and j['textures'][t['index']].get('source') is not None: im = os.path.join(d, j['images'][j['textures'][t['index']]['source']]['uri'])
        t = p.get('metallicRoughnessTexture'); mr = os.path.join(d, j['images'][j['textures'][t['index']]['source']]['uri']) if t is not None and j['textures'][t['index']].get('source') is not None else None
        mats.append(dict(name=m.get('name', ''), color=p.get('baseColorFactor', [1, 1, 1, 1]), image=im, rough=p.get('roughnessFactor', 1), metal=p.get('metallicFactor', 1), blend=m.get('alphaMode', 'OPAQUE') == 'BLEND', mr=mr))
    return out, mats

def turn(P, front):
    """Nose to +z, keeping y up."""
    R = {'+z': np.eye(3), '-z': np.diag([-1., 1, -1]), '+x': np.array([[0., 0, -1], [0, 1, 0], [1, 0, 0]]), '-x': np.array([[0., 0, 1], [0, 1, 0], [-1, 0, 0]])}[front]
    for p in P: p['V'] = p['V'] @ R.T; p['N'] = p['N'] @ R.T

def tanpa_huruf(im):
    """Paints pale letters and emblems on red panels over with the colour round them (a maker's name that is part of the picture)."""
    from scipy import ndimage as nd
    a = np.asarray(im).astype(int).copy(); lo, hi = a.min(2), a.max(2); red = (a[..., 0] > 150) & (a[..., 1] < 70) & (a[..., 2] < 70)
    for base, big, share in ((red, 900, 0.72),):
        lab, n = nd.label(~base, np.ones((3, 3)))
        for i, w in enumerate(nd.find_objects(lab), 1):
            m = lab[w] == i
            if m.sum() > big or lo[w][m].max() < 90: continue
            y, x = max(0, w[0].start - 5), max(0, w[1].start - 5); q = (slice(y, w[0].stop + 5), slice(x, w[1].stop + 5)); m = lab[q] == i; g = nd.binary_dilation(m, iterations=4); ring = g & ~m
            if base[q][ring].mean() > share: a[q][nd.binary_dilation(m, iterations=2)] = np.median(a[q][ring & base[q]], axis=0)
    return Image.fromarray(a.astype(np.uint8))

class Atlas:
    """One picture for the whole vehicle: a tile per picture of the file, small patches of plain colour for parts without a picture, and a number plate."""
    def __init__(self, files, size=1024, keep=None, grid=0, tile=512, cat=None, polos=0):  # cat: boxes of a picture painted over in one colour (letters of a plate): (part of the file name, (x0, y0, x1, y1), colour)
        # keep = (picture, {tile there: tile here}) with grid > 0: these tiles of another vehicle's picture are copied (the rider of a motorcycle); everything else goes into the free tiles
        self.cols = {}; self.box = {}
        if grid:
            t = size // grid; self.im = Image.new('RGB', (size, size), (255, 255, 255)); src, tiles = keep; src = src.resize((size, size), Image.LANCZOS); free = [(x, y) for y in range(grid) for x in range(grid) if (x, y) not in tiles.values()]
            for (x, y), (X, Y) in tiles.items(): self.im.paste(src.crop((x * t, y * t, x * t + t, y * t + t)), (X * t, Y * t))
            sw = free.pop(); place = [(f, free.pop(0), t) for f in files]; self.sw = (sw[0] * t, sw[1] * t); place = {f: [x * t, y * t, t] for f, (x, y), t in place}
        else:
            tiles = [(None, 256)] + [(f, tile // 2 if re.search(r'tire|tyre|plate|wheel', os.path.basename(f), re.I) else tile) for f in files]; tiles.sort(key=lambda t: -t[1]); x = y = row = 0; place = {}
            for f, s in tiles:
                if x + s > size: x = 0; y += row; row = 0
                place[f] = [x, y, s]; x += s; row = max(row, s)
            self.im = Image.new('RGB', (size, 1 << int(np.ceil(np.log2(y + row)))), (255, 255, 255)); self.sw = tuple(place.pop(None)[:2])
        for f, (x, y, s) in place.items():
            t = Image.open(f).convert('RGBA'); [t.paste(c, b) for q, b, c in cat or [] if q in os.path.basename(f)]; t = Image.alpha_composite(Image.new('RGBA', t.size, (255, 255, 255, 255)), t).convert('RGB').resize((s - 4, s - 4), Image.LANCZOS)
            if polos: t = tanpa_huruf(t)
            self.im.paste(t.resize((s, s), Image.NEAREST), (x, y)); self.im.paste(t, (x + 2, y + 2)); self.box[f] = (x + 2, y + 2, s - 4)  # two pixels of the edge repeated around the tile, so that neighbours do not bleed in
        self.W, self.H = self.im.size
    def uv(self, f, uv):
        x, y, s = self.box[f]; return np.column_stack([(x + np.clip(uv[:, 0], 0, 1) * s) / self.W, (y + np.clip(uv[:, 1], 0, 1) * s) / self.H])
    def colour(self, c):
        """Place of a patch of plain colour (linear r, g, b); the first 48 colours get a patch each."""
        k = tuple(int(round(255 * (v ** (1 / 2.2)))) for v in np.clip(c[:3], 0, 1)); i = self.cols.setdefault(k, len(self.cols)); x, y = self.sw[0] + (i % 8) * 32, self.sw[1] + (i // 8 % 6) * 32
        self.im.paste(k, (x, y, x + 32, y + 32)); return ((x + 16) / self.W, (y + 16) / self.H)
    def plate(self, text):
        """Draws a plate (white with black letters, as issued since 2022) and returns the picture places of its corners: left bottom, right bottom, right top, left top."""
        from PIL import ImageDraw, ImageFont
        w, h = 248, 60; x, y = self.sw[0] + 4, self.sw[1] + 194; d = ImageDraw.Draw(self.im); d.rectangle((x, y, x + w, y + h), fill=(238, 238, 234), outline=(20, 20, 20), width=3)
        try: f = ImageFont.truetype('arialbd.ttf', 38)
        except OSError: f = ImageFont.load_default()
        b = d.textbbox((0, 0), text, font=f); d.text((x + (w - b[2] + b[0]) / 2 - b[0], y + (h - b[3] + b[1]) / 2 - b[1]), text, fill=(15, 15, 15), font=f)
        return [((x + a) / self.W, (y + c) / self.H) for a, c in ((0, h), (w, h), (w, 0), (0, 0))]

def pieces(V, F, tol=0.0015):
    """Number of the connected piece for every corner; corners at the same place count as one."""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, pv = np.unique(np.round(V / tol).astype(np.int64), axis=0, return_inverse=True); pv = pv.ravel(); n = int(pv.max()) + 1; f = pv[F]
    return connected_components(coo_matrix((np.ones(len(f) * 3), (np.r_[f[:, 0], f[:, 1], f[:, 2]], np.r_[f[:, 1], f[:, 2], f[:, 0]])), shape=(n, n)), directed=False)[1][pv]

def wheels(V, F, G, seed, moto, spokes=False):
    """Axle (y, z) per corner, 0 where nothing turns. Wheels are the parts marked in `seed` (from the part names; a part that holds both wheels is cut in two), or else pieces
    that are as high as long, stand on the ground and sit at the side. Every other piece that lies inside a wheel and is centred on its axle (rim, hub, brake disc) turns with it.
    spokes: 1 for single spokes, 2 for wire spokes, 3 for a cast wheel made of many pieces (spokes, bolts and tread blocks of their own, a hub with one spoke on it)."""
    lab = pieces(V, F, 0.0001 if spokes == 2 else 0.0015); half = np.abs(V[:, 0]).max(); tyres = []; own = []; WH = np.zeros((len(V), 2))
    def boxes(): n = int(lab.max()) + 1; lo = np.full((n, 3), 1e9); hi = np.full((n, 3), -1e9); np.minimum.at(lo, lab, V); np.maximum.at(hi, lab, V); return n, lo, hi, hi - lo, (lo + hi) / 2
    n, lo, hi, d, c = boxes()
    if seed is not None and seed.any():
        for g in np.unique(G[seed]):
            m = seed & (G == g); a, b = V[m].min(0), V[m].max(0)
            for part in ([m & (V[:, 2] < (a[2] + b[2]) / 2), m & (V[:, 2] >= (a[2] + b[2]) / 2)] if b[2] - a[2] > 1.5 * (b[1] - a[1]) else [m]):
                if part.any(): a2, b2 = V[part].min(0), V[part].max(0); tyres.append(((a2[1] + b2[1]) / 2, (a2[2] + b2[2]) / 2, (b2[1] - a2[1]) / 2, a2[0], b2[0])); WH[part] = tyres[-1][:2]
    else:
        for k in range(n):
            if d[k, 1] > (0.3 if not moto else 0.25) and abs(d[k, 1] - d[k, 2]) < 0.08 * d[k, 1] and lo[k, 1] < 0.06 and d[k, 0] < 0.8 * d[k, 1] and (moto or abs(c[k, 0]) > 0.3 * half): own.append(k)
        for k in own:  # what touches the tyre and sticks out of it (a mud flap) is no part of it: it would turn with the wheel and move the axle. Told apart with a finer tolerance
            m = np.where(lab == k)[0]; inv = np.full(len(V), -1); inv[m] = np.arange(len(m)); sub = pieces(V[m], inv[F[lab[F[:, 0]] == k]], 0.0003)
            if sub.max():
                t = m[sub == np.argmax(np.bincount(sub))]; a, b = V[t].min(0), V[t].max(0); far = np.zeros(sub.max() + 1, bool); np.logical_or.at(far, sub, np.hypot(V[m, 1] - (a[1] + b[1]) / 2, V[m, 2] - (a[2] + b[2]) / 2) > 1.01 * (b[1] - a[1]) / 2)
                if far.any(): lab[m[far[sub]]] = int(lab.max()) + 1 + sub[far[sub]]
        if own: lab = np.unique(lab, return_inverse=True)[1].ravel(); n, lo, hi, d, c = boxes(); own = [k for k in range(n) if d[k, 1] > (0.3 if not moto else 0.25) and abs(d[k, 1] - d[k, 2]) < 0.08 * d[k, 1] and lo[k, 1] < 0.06 and d[k, 0] < 0.8 * d[k, 1] and (moto or abs(c[k, 0]) > 0.3 * half)]; tyres = [(c[k, 1], c[k, 2], d[k, 1] / 2, lo[k, 0], hi[k, 0]) for k in own]
    cnt = np.bincount(lab, minlength=n); cen = np.zeros((n, 3)); np.add.at(cen, lab, V); cen /= cnt[:, None]
    for i, (y, z, r, x0, x1) in enumerate(tyres):
        w = max(x1 - x0, 0.06); inside = (d[:, 1] < 2.02 * r) & (d[:, 2] < 2.02 * r) & (np.hypot(c[:, 1] - y, c[:, 2] - z) < 0.06 * r) & (np.hypot(cen[:, 1] - y, cen[:, 2] - z) < 0.12 * r) & (lo[:, 0] > x0 - 0.8 * w) & (hi[:, 0] < x1 + 0.8 * w) & (np.abs(d[:, 1] - d[:, 2]) < 0.15 * np.maximum(d[:, 1], 1e-6) + 0.01)
        if spokes == 2: rad = np.zeros(n); np.maximum.at(rad, lab, np.hypot(V[:, 1] - y, V[:, 2] - z)); inside |= (rad > 0.55 * r) & (rad < 0.93 * r) & (lo[:, 0] > x0 - 0.025) & (hi[:, 0] < x1 + 0.025)  # long thin spokes, measured at their corners, because their boxes stick out of the rim, and told apart with a finer tolerance, because some touch the hub. What ends near the hub (a brake lever) stands still
        elif spokes == 1: inside |= (np.maximum(np.hypot(lo[:, 1] - y, lo[:, 2] - z), np.hypot(hi[:, 1] - y, hi[:, 2] - z)) < 0.93 * r) & (np.maximum(np.hypot(lo[:, 1] - y, hi[:, 2] - z), np.hypot(hi[:, 1] - y, lo[:, 2] - z)) < 0.93 * r) & (lo[:, 0] > x0 - 0.025) & (hi[:, 0] < x1 + 0.025)  # single spokes: anything inside the rim and no wider than the tyre
        if spokes == 3:
            R = np.hypot(V[:, 1] - y, V[:, 2] - z); rad = np.zeros(n); np.maximum.at(rad, lab, R); rmin = np.full(n, 9.); np.minimum.at(rmin, lab, R); inside |= (rmin > 0.8 * r) & (rad < 1.01 * r) & (lo[:, 0] > x0 - 0.005) & (hi[:, 0] < x1 + 0.005)  # tread blocks: nothing else lies wholly in the tyre
            inside |= (np.hypot(cen[:, 1] - y, cen[:, 2] - z) < 0.06 * r) & (rad < 0.93 * r) & (lo[:, 0] > x0 - 0.012) & (hi[:, 0] < x1 + 0.012)  # a hub with one spoke on it: its box is off the axle, its corners are not
            q = np.where((rad < 0.93 * r) & (lo[:, 0] > x0 - 0.025) & (hi[:, 0] < x1 + 0.025) & ~inside)[0]; ang = np.exp(1j * np.arctan2(cen[q, 1] - y, cen[q, 2] - z))
            for k in q:  # spokes and bolts: at least three pieces alike, spread round the axle. A brake caliper inside the rim has no likes, and its bolts sit on one side
                same = (np.abs(cnt[q] - cnt[k]) <= 0.05 * cnt[k]) & (np.abs(rmin[q] - rmin[k]) < 0.01) & (np.abs(rad[q] - rad[k]) < 0.01) & (np.abs(lo[q, 0] - lo[k, 0]) < 0.004) & (np.abs(hi[q, 0] - hi[k, 0]) < 0.004)
                if same.sum() >= 3 and abs(ang[same].mean()) < 0.5: inside[k] = True
        if own: inside[own[i]] = True  # the tyre itself, also where its corners are not spread evenly
        WH[inside[lab]] = (y, z)
    return WH, tyres

SEAT = {'m_vino': lambda u, v: ((u > 0.667) & (v > 0.334) & (v < 0.667)) | ((u < 0.333) & (v > 0.667))}  # where the rider lies in the picture of a traffic motorcycle, as in fleet.js

def game(name):
    """Reads a vehicle file of the game (or a rider from tools/pengendara): its levels as arrays."""
    raw = open(next(f for f in (os.path.join(d, name + '.glb') for d in (RIDERS, OUT)) if os.path.exists(f)), 'rb').read(); n = struct.unpack('<I', raw[12:16])[0]; j = json.loads(raw[20:20 + n]); B = raw[20 + n + 8:]
    def acc(i): a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; k = NC[a['type']]; return np.frombuffer(B, CT[a['componentType']], a['count'] * k, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, k).astype(np.float64 if a['componentType'] == 5126 else np.int64)
    return [dict(V=acc(A['POSITION']), N=acc(A['NORMAL']), UV=acc(A['TEXCOORD_0']), C=acc(A['COLOR_0']), RM=acc(A['TEXCOORD_1']), WH=acc(A['_WHEEL']), F=acc(m['primitives'][0]['indices']).reshape(-1, 3)) for m in j['meshes'] for A in [m['primitives'][0]['attributes']]]

def rider(name, tiles, k=1, at=(0, 0, 0)):
    """The rider of a traffic motorcycle of the game, per level, moved to tiles of the new picture."""
    out = []
    for L in game(name):
        uv = L['UV'][L['F']].mean(1); r = np.ones(len(L['F']), bool) if os.path.exists(os.path.join(RIDERS, name + '.glb')) else SEAT.get(name.replace('_s', ''), lambda u, v: (u < 0.664) & (v > 0.668))(uv[:, 0], uv[:, 1]) | (L['V'][L['F']][:, :, 1].min(1) > 1.3); f = L['F'][r]; use, f = np.unique(f, return_inverse=True); f = f.reshape(-1, 3); UV = L['UV'][use].copy(); t = np.floor(L['UV'][L['F'][r]].mean(1) * 3).astype(int); vt = np.zeros((len(use), 2), int); vt[f.ravel()] = np.repeat(t, 3, axis=0)
        for a, b in tiles.items(): m = (vt[:, 0] == a[0]) & (vt[:, 1] == a[1]); UV[m] += (np.array(b) - np.array(a)) / 3
        out.append(dict(V=L['V'][use] * k + np.array(at), N=L['N'][use], UV=UV, C=L['C'][use], RM=L['RM'][use], WH=np.zeros((len(use), 2)), F=f))
    return out

def join(A, B): return {k: (np.vstack([A[k], B[k] + len(A['V'])]) if k == 'F' else np.vstack([A[k], B[k]])) for k in A}

def straighten(P):
    """For a motorcycle that was modelled with the handlebar turned: finds the steering axis from the front tyre and turns the front end back, so that the front wheel can roll.
    A piece belongs to the front end if it (or it and its twin on the other side) is only symmetric after turning back, or if it sits in front of the axis and is symmetric neither way (basket, cables)."""
    V = np.vstack([p['V'] for p in P]); F = np.vstack([p['F'] + o for p, o in zip(P, np.cumsum([0] + [len(p['V']) for p in P[:-1]]))]); y0 = V[:, 1].min(); lab = pieces(V, F); n = int(lab.max()) + 1; cnt = np.bincount(lab, minlength=n)
    k0 = max((cnt[k], k) for k in range(n) if V[lab == k][:, 1].min() < y0 + 0.05 and V[lab == k][:, 2].mean() > V[:, 2].mean())[1]; T = V[lab == k0]; C = T.mean(0); a = np.linalg.eigh(np.cov((T - C).T))[1][:, 0]; a *= np.sign(a[0])  # the axle is the thin direction of the tyre
    th = np.arctan2(np.hypot(a[1], a[2]), a[0]); rho = np.arctan2(-a[1], -a[2])
    if abs(rho) > np.pi / 2: rho -= np.sign(rho) * np.pi; th = -th
    if abs(th) < np.radians(1.5): return 0.0
    u = np.array([0, np.cos(rho), -np.sin(rho)]); f = np.array([0, np.sin(rho), np.cos(rho)]); beta = C[0] / np.sin(th); o = C - beta * np.cos(th) * f - beta * np.sin(th) * np.array([1, 0, 0]); c, sn = np.cos(-th), np.sin(-th)
    rot = lambda X, o=o: o + (X - o) * c + np.cross(u, X - o) * sn + np.outer((X - o) @ u, u) * (1 - c); V1 = rot(V); cen = lambda X: (lambda m: (np.add.at(m, lab, X), m / cnt[:, None])[1])(np.zeros((n, 3))); c0, c1 = cen(V), cen(V1)
    def sym(X, ce):
        lo = np.full(n, 1e9); hi = np.full(n, -1e9); np.minimum.at(lo, lab, X[:, 0]); np.maximum.at(hi, lab, X[:, 0]); ok = (np.abs(ce[:, 0]) < 0.006) & (np.abs(lo + hi) < 0.012)
        for k in np.nonzero(~ok)[0]: m = (cnt == cnt[k]) & (np.abs(ce[:, 0] + ce[k, 0]) < 0.008) & (np.abs(ce[:, 1] - ce[k, 1]) < 0.008) & (np.abs(ce[:, 2] - ce[k, 2]) < 0.008); m[k] = False; ok[k] = m.any()
        return ok
    s0, s1 = sym(V, c0), sym(V1, c1); front = (s1 & ~s0) | (~s1 & ~s0 & ((c0 - o) @ f > 0.03)) | (s1 & s0 & (np.linalg.norm(np.cross(c0 - o, u), axis=1) < 0.05) & ((c0 - o) @ u > -0.3)); i = 0
    for p in P: m = front[lab[i:i + len(p['V'])]]; p['V'][m] = rot(p['V'][m]); p['N'][m] = rot(p['N'][m], np.zeros(3)); i += len(p['V'])
    return float(np.degrees(th))

def upright(P):
    """For a motorcycle that was modelled leaning on its side stand: finds how far the rear tyre leans to the side, turns everything back about the line on the ground along the bike, and puts the middle of the tyre on x = 0."""
    V = np.vstack([p['V'] for p in P]); F = np.vstack([p['F'] + o for p, o in zip(P, np.cumsum([0] + [len(p['V']) for p in P[:-1]]))]); y0 = V[:, 1].min(); lab = pieces(V, F); n = int(lab.max()) + 1; cnt = np.bincount(lab, minlength=n)
    k0 = max((cnt[k], k) for k in range(n) if V[lab == k][:, 1].min() < y0 + 0.05 and V[lab == k][:, 2].mean() < V[:, 2].mean())[1]; T = V[lab == k0]; a = np.linalg.eigh(np.cov((T - T.mean(0)).T))[1][:, 0]; a *= np.sign(a[0]); g = -np.arctan2(a[1], a[0]); c, sn = np.cos(g), np.sin(g)  # the axle is the thin direction of the tyre
    for p in P:
        for q in 'VN': x, y = p[q][:, 0].copy(), p[q][:, 1].copy(); p[q][:, 0], p[q][:, 1] = x * c - y * sn, x * sn + y * c
    V = np.vstack([p['V'] for p in P]); T = V[lab == k0]; x0, y0 = (T[:, 0].min() + T[:, 0].max()) / 2, T[:, 1].min()
    for p in P: p['V'][:, 0] -= x0; p['V'][:, 1] -= y0
    return float(np.degrees(g))

def tidy(P, cut, level):
    """cut: boxes (x0, x1, y0, y1, z0, z1) in the units of the file, after turning; every piece that lies wholly inside one is left out (a stand that is down).
    level: tips the vehicle so that both tyres touch the ground (a motorcycle modelled on its centre stand has the rear wheel in the air)."""
    V = np.vstack([p['V'] for p in P]); off = np.cumsum([0] + [len(p['V']) for p in P]); F = np.vstack([p['F'] + o for p, o in zip(P, off)]); lab = pieces(V, F); n = int(lab.max()) + 1; lo = np.full((n, 3), 1e9); hi = np.full((n, 3), -1e9); np.minimum.at(lo, lab, V); np.maximum.at(hi, lab, V); gone = np.zeros(n, bool)
    for x0, x1, y0, y1, z0, z1 in cut or []: gone |= (lo[:, 0] >= x0) & (hi[:, 0] <= x1) & (lo[:, 1] >= y0) & (hi[:, 1] <= y1) & (lo[:, 2] >= z0) & (hi[:, 2] <= z1)
    for p, o in zip(P, off): p['F'] = p['F'][~gone[lab[o + p['F'][:, 0]]]]
    if not level: return 0.0
    d = hi - lo; t = sorted(((d[k, 1], k) for k in range(n) if not gone[k] and abs(d[k, 1] - d[k, 2]) < 0.08 * d[k, 1] and d[k, 0] < 0.5 * d[k, 1]), reverse=True)[:2]; (f, r) = sorted((k for _, k in t), key=lambda k: -lo[k, 2]); zf, zr = (lo[f, 2] + hi[f, 2]) / 2, (lo[r, 2] + hi[r, 2]) / 2; a = -np.arctan2(lo[r, 1] - lo[f, 1], zf - zr); c, sn = np.cos(a), np.sin(a); yf = lo[f, 1]
    for p in P: y, z = p['V'][:, 1] - yf, p['V'][:, 2] - zf; p['V'][:, 1], p['V'][:, 2] = yf + y * c - z * sn, zf + y * sn + z * c; y, z = p['N'][:, 1].copy(), p['N'][:, 2].copy(); p['N'][:, 1], p['N'][:, 2] = y * c - z * sn, y * sn + z * c
    for p in P: p['V'][:, 1] -= yf  # the ground is where the tyres stand, also if something still hangs lower
    return float(np.degrees(a))

def respoke(P, lite=False):
    """For a motorcycle that has real spokes in the rear wheel only, and in the front wheel two closed dishes that were meant to be seen through (that picture is lost):
    leaves the dishes out and puts the spokes of the rear wheel into the front one, scaled to its size. Called after straighten and tidy, so both axles run along x.
    lite: for a model with few triangles. Every spoke becomes a bar with three sides in both wheels, heads and nipples are left out, and the bars are marked (S) so that thin() leaves them alone."""
    V = np.vstack([p['V'] for p in P]); off = np.cumsum([0] + [len(p['V']) for p in P]); F = np.vstack([p['F'] + o for p, o in zip(P, off)]); lab = pieces(V, F); n = int(lab.max()) + 1; used = np.zeros(n, bool); used[lab[F.ravel()]] = True; lo = np.full((n, 3), 1e9); hi = np.full((n, 3), -1e9); np.minimum.at(lo, lab, V); np.maximum.at(hi, lab, V); d = hi - lo
    t = sorted(((d[k, 1], k) for k in range(n) if used[k] and abs(d[k, 1] - d[k, 2]) < 0.08 * d[k, 1] and d[k, 0] < 0.5 * d[k, 1]), reverse=True)[:2]; (f, r) = sorted((k for _, k in t), key=lambda k: -lo[k, 2]); cf, cr = (lo[f] + hi[f]) / 2, (lo[r] + hi[r]) / 2; Rf, Rr = d[f, 1] / 2, d[r, 1] / 2
    rad = lambda X, c: np.hypot(X[:, 1] - c[1], X[:, 2] - c[2]); T = V[F]; nx = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nx = np.abs(nx[:, 0]) / np.maximum(np.linalg.norm(nx, axis=1), 1e-12); rt = rad(V, cf)[F]
    dish = (lab[F[:, 0]] == f) & (nx > 0.9) & (rt.min(1) > 0.26 * Rf) & (rt.max(1) < 0.79 * Rf)  # the dishes run from the hub to the rim, a little conical
    rmax = np.zeros(n); np.maximum.at(rmax, lab, rad(V, cr)); cen = np.zeros((n, 3)); np.add.at(cen, lab, V); cen /= np.maximum(np.bincount(lab, minlength=n), 1)[:, None]
    spoke = used & (rmax < 0.86 * Rr) & (lo[:, 0] > lo[r, 0] - 0.025) & (hi[:, 0] < hi[r, 0] + 0.025) & (rad(cen, cr) > 0.1 * Rr); spoke[r] = False  # single spokes, their heads and nipples: inside the rim and not centred on the axle
    if dish.sum() < 50 or spoke.sum() < 12: raise SystemExit(f'respoke: found {dish.sum()} dish triangles and {spoke.sum()} spoke pieces, expected more')
    k = Rf / Rr; bars = 0
    for p, o in zip(P, off):
        p['F'] = p['F'][~dish[np.nonzero((F[:, 0] >= o) & (F[:, 0] < o + len(p['V'])))[0]]]; own = spoke[lab[o + p['F'][:, 0]]]; fs = p['F'][own]; p['S'] = np.zeros(len(p['V']), bool)
        if not len(fs): continue
        if not lite: use, inv = np.unique(fs, return_inverse=True); p['F'] = np.vstack([p['F'], inv.reshape(-1, 3) + len(p['V'])]); p['V'] = np.vstack([p['V'], (p['V'][use] - cr) * k + cf]); p['N'] = np.vstack([p['N'], p['N'][use]]); p['UV'] = np.vstack([p['UV'], p['UV'][use]]); p['S'] = np.zeros(len(p['V']), bool); continue
        p['F'] = p['F'][~own]; nv, nn, nuv, nf = [], [], [], []; at = len(p['V'])
        for q in np.unique(lab[o + fs[:, 0]]):
            i = np.unique(fs[lab[o + fs[:, 0]] == q]); X = p['V'][i]; m = X.mean(0); a = np.linalg.eigh(np.cov((X - m).T))[1][:, 2]; s_ = (X - m) @ a
            if np.ptp(s_) < 0.3 * Rr: continue  # a head or a nipple
            e = [m + s_.min() * a, m + s_.max() * a]; e.sort(key=lambda x: np.hypot(x[1] - cr[1], x[2] - cr[2])); e[1] = e[1] + (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]) * max(0.0, 0.8 * Rr - np.hypot(e[1][1] - cr[1], e[1][2] - cr[2]))  # out to the rim, where the nipple was
            rho = max(0.0028, 1.2 * float(np.sqrt(((X - m - np.outer(s_, a)) ** 2).sum(1).mean()))); ax = (e[1] - e[0]) / np.linalg.norm(e[1] - e[0]); u = np.cross(ax, [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(ax, u); ring = np.array([u * np.cos(g) + w * np.sin(g) for g in (0, 2.0944, 4.1888)])
            for c, sc in ((cr, 1.0), (cf, k)):
                a2, b2 = (e[0] - cr) * sc + c, (e[1] - cr) * sc + c; nv += [a2 + rho * ring, b2 + rho * ring]; nn += [ring, ring]; nuv.append(np.tile(p['UV'][i[0]], (6, 1))); nf.append(np.array([[g, h, 3 + h] for g, h in ((0, 1), (1, 2), (2, 0))] + [[g, 3 + h, 3 + g] for g, h in ((0, 1), (1, 2), (2, 0))]) + at); at += 6; bars += 1
        if nf: p['V'] = np.vstack([p['V']] + nv); p['N'] = np.vstack([p['N']] + nn); p['UV'] = np.vstack([p['UV']] + nuv); p['F'] = np.vstack([p['F']] + nf); p['S'] = np.r_[p['S'], np.ones(at - len(p['S']), bool)]
    return int(dish.sum()), int(spoke.sum()), bars

def sub(L, m):
    """The triangles of a level for which m is true, with only the corners they use."""
    use, inv = np.unique(L['F'][m], return_inverse=True); return {k: (inv.reshape(-1, 3) if k == 'F' else L[k][use]) for k in L}

def build(cfg, name):
    P, mats = read(os.path.join(SRC, cfg['dir'])); rx = lambda k: cfg.get(k) if cfg.get(k) and cfg.get(k) != 'auto' else r'^$'; full = lambda p: p['name'] + '/' + (mats[p['mat']]['name'] if p['mat'] is not None else '')
    P = [p for p in P if not re.search(rx('drop'), full(p))]; turn(P, cfg.get('front', '+z')); P = globals()[cfg['susun']](P, mats) if cfg.get('susun') else P; lean = upright(P) if cfg.get('upright') else 0; bent = straighten(P) if cfg.get('straight') else 0; tip = tidy(P, cfg.get('cut'), cfg.get('level')) if cfg.get('cut') or cfg.get('level') else 0; spk = respoke(P, cfg['respoke'] == 'lite') if cfg.get('respoke') else 0; allv = np.vstack([p['V'][np.unique(p['F'])] for p in P if len(p['F'])]); lo, hi = allv.min(0), allv.max(0); lo[1] = 0 if cfg.get('level') else lo[1]; k = cfg['length'] / (hi[2] - lo[2]) if cfg.get('length') else 1; off = np.array([0 if cfg.get('straight') or cfg.get('upright') or cfg.get('tengah') else (lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2])
    for p in P: p['V'] = (p['V'] - off) * k
    plates = [p for p in P if re.search(rx('plate'), full(p))]; P = [p for p in P if not re.search(rx('plate'), full(p))]; files = sorted({mats[p['mat']]['image'] for p in P if p['mat'] is not None and mats[p['mat']]['image'] and not re.search(rx('glass'), full(p))}); 
    if cfg.get('rider'): cfg = {**cfg, 'keep': (Image.open(next(f for f in (os.path.join(d, cfg['rider'] + '.jpg') for d in (RIDERS, OUT)) if os.path.exists(f))).convert('RGB'), cfg['keep'])}
    A = Atlas(files, cfg.get('size', 1024), cfg.get('keep'), cfg.get('grid', 0), cfg.get('tile', 512), cfg.get('cat'), cfg.get('polos'))
    V, N, UV, C, RM, G, F, seed, S = [], [], [], [], [], [], [], [], []; n = 0; none = dict(name='', color=[1, 1, 1, 1], image=None, rough=0.8, metal=0, blend=False, mr=None); mrpic = {}
    for gi, p in enumerate(P):
        v = p['V']; m = mats[p['mat']] if p['mat'] is not None else none; nm = full(p); glass = bool(re.search(rx('glass'), nm)); paint = bool(re.search(rx('paint'), nm)) and not glass; c = np.ones((len(v), 4)); rm = np.tile([float(np.clip(m['rough'], 0.08, 1)), float(m['metal'])], (len(v), 1))
        if m['mr']:  # roughness (green) and metalness (blue) from the picture of the file, read at every corner
            if m['mr'] not in mrpic: mrpic[m['mr']] = np.asarray(Image.open(m['mr']).convert('RGB').resize((256, 256)), float) / 255
            t = mrpic[m['mr']]; q = np.clip((p['UV'] % 1 * 256).astype(int), 0, 255); rm = np.column_stack([np.clip(t[q[:, 1], q[:, 0], 1] * m['rough'], 0.25, 1), t[q[:, 1], q[:, 0], 2] * m['metal'] * 0.6])
        if glass: uv = np.tile(A.colour((0.012, 0.016, 0.02)), (len(v), 1)); rm[:] = (0.06, 0.0)
        elif paint:
            uv = np.tile(A.colour((1, 1, 1)), (len(v), 1)); t = cfg['paint_if'](v) if cfg.get('paint_if') else np.ones(len(v), bool); c[t, 3] = 0; c[~t, :3] = cfg.get('pale', (0.82, 0.83, 0.84)); rm[:] = (0.28, 0.5); rm[~t] = (0.45, 0.2)
        elif not m['image']: uv = np.tile(A.colour(m['color']), (len(v), 1))
        else: uv = A.uv(m['image'], p['UV'] % 1 if (p['UV'].min() < -0.01 or p['UV'].max() > 1.01) else p['UV']); c[:, :3] = m['color'][:3]
        for pat, col, ro, me in cfg.get('warna', []):  # plain colour, roughness and metalness for a material of the file
            if re.search(pat, m['name']): uv = np.tile(A.colour(col), (len(v), 1)); c[:] = 1; rm[:] = (ro, me)
        if re.search(r'(?i)tire|tyre', m['name']): rm[:] = (0.95, 0.0)
        if re.search(rx('lamp'), nm): rm[:] = (0.15, 0.0)
        V.append(v); N.append(p['N']); UV.append(uv); C.append(c); RM.append(rm); G.append(np.full(len(v), gi)); F.append(p['F'] + n); seed.append(np.full(len(v), bool(re.search(rx('wheel'), nm)))); S.append(p.get('S', np.zeros(len(v), bool))); n += len(v)
    for i, p in enumerate(plates):  # one plate per place in the file, facing out
        a, b = p['V'].min(0), p['V'].max(0); cx, cy, cz = (a + b) / 2; s = 1 if cz > 0 else -1; w, h = 0.215 * cfg.get('plate_k', 1), 0.07 * cfg.get('plate_k', 1); z = (b[2] if s > 0 else a[2]) + 0.004 * s
        if i == 0: rnd = np.random.default_rng(sum(map(ord, name))); puv = A.plate(f"{rnd.choice(list('BDFAEHLN'))} {rnd.integers(1000, 9999)} {''.join(rnd.choice(list('ABCDEFGHJKLMNPRSTUVWYZ'), 3))}")
        V.append(np.array([[-w * s + cx, cy - h, z], [w * s + cx, cy - h, z], [w * s + cx, cy + h, z], [-w * s + cx, cy + h, z]])); N.append(np.tile([0, 0, s], (4, 1))); UV.append(np.array(puv)); C.append(np.ones((4, 4))); RM.append(np.tile([0.5, 0.0], (4, 1))); G.append(np.full(4, len(P) + i)); F.append(np.array([[0, 1, 2], [0, 2, 3]]) + n); seed.append(np.zeros(4, bool)); S.append(np.zeros(4, bool)); n += 4
    V, N, UV, C, RM, G, F, seed = (np.vstack(a) if a[0].ndim > 1 else np.concatenate(a) for a in (V, N, UV, C, RM, G, F, seed)); N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); V[:, 1] -= 0 if cfg.get('level') else V[np.unique(F)][:, 1].min()
    WH, tyres = wheels(V, F, G, None if cfg.get('wheel') == 'auto' else seed, bool(cfg.get('moto')), cfg.get('spokes')); size = dict(w=round(float(np.ptp(V[:, 0])), 2), h=round(float(V[:, 1].max()), 2), l=round(float(np.ptp(V[:, 2])), 2))
    lamps = {k: [round(float(np.abs(np.vstack([p['V'] for p in q])[:, 0]).mean()), 2), round(float(np.vstack([p['V'] for p in q])[:, 1].mean() - lo[1] * 0), 2)] for k, pat in (('tail', r'(?i)brakelight|taillight'), ('lamp', r'(?i)headlight')) for q in [[p for p in P if re.search(pat, full(p))]] if q}
    raw = dict(V=V, N=N, UV=UV, C=C, RM=RM, WH=WH, F=F); S = np.concatenate(S)[F[:, 0]]; fix = sub(raw, S) if S.any() else None; raw = sub(raw, ~S) if S.any() else raw; raw = rapat(raw, cfg['kisi']) if cfg.get('kisi') else raw; nfix = len(fix['F']) if fix else 0; add = lambda L: join(L, fix) if fix else L  # fix: triangles that are never reduced, and only shown in the near level
    if cfg.get('moto'): size['front'] = 0
    if not cfg.get('rider'): L0 = thin(raw, cfg.get('near', 12000) - nfix); L0 = halus(L0) if cfg.get('halus') else L0; return {name: [add(L0)] + ([thin(L0, cfg['far'])] if cfg.get('far', 3200) else [])}, A.im, size, tyres, lamps
    out = {}; bike = {}
    for suf in ('', '_s'):  # riding, and standing with a foot down
        R = rider(cfg['rider'] + suf, cfg['keep'][1], cfg.get('rider_k', 1), cfg.get('rider_at', (0, 0, 0))); n0, n1 = cfg.get('near', 12000) - len(R[0]['F']) - nfix, cfg.get('far', 2600) - len(R[1]['F'])
        if n0 not in bike: bike[n0] = thin(raw, n0)
        if (n0, n1) not in bike: bike[n0, n1] = thin(bike[n0], n1)
        out[name + suf] = [join(add(bike[n0]), R[0]), join(bike[n0, n1], R[1])]
    size['h'] = round(float(out[name][0]['V'][:, 1].max()), 2); size['w'] = round(float(np.ptp(out[name][0]['V'][:, 0])), 2); size['front'] = 0; return out, A.im, size, tyres, lamps


def lurus_n4(P, mats):
    """Only for the S.I.A.M. N4: its file is one closed skin of 1.5 million triangles, leaning on its stand with the handlebar turned, and the rear wheel leans more than the body. Cuts it into body, front end and
    two wheels by place, turns each of them straight on its own and leaves the stand out. The numbers were measured on the file (axles by fitting circles, the middle plane of the body by laying the mirrored body over itself), in metres for a length of 1.8."""
    V = np.vstack([p['V'] for p in P]); F = np.vstack([p['F'] + o for p, o in zip(P, np.cumsum([0] + [len(p['V']) for p in P[:-1]]))]); N = np.vstack([p['N'] for p in P]); UV = np.vstack([p['UV'] for p in P]); k = 1.8 / np.ptp(V[:, 2]); V = V * k; V -= [0, V[:, 1].min(), (V[:, 2].min() + V[:, 2].max()) / 2]
    unit = lambda a: np.array(a, float) / np.linalg.norm(a); X = np.array([1., 0, 0])
    def rot(a, th): c, s = np.cos(th), np.sin(th); x, y, z = a; K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]]); return np.eye(3) + s * K + (1 - c) * K @ K
    def onto(a, b): w = np.cross(a, b); return rot(unit(w), np.arcsin(np.linalg.norm(w)))
    ar, cr, af, cf = unit([.9795, .2009, .0148]), np.array([-.0035, .2482, -.6324]), unit([.9342, .2140, .2853]), np.array([.0553, .2546, .7035]); g = np.radians(-11.59); Z = np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]]); V = (V - cr) @ Z.T; N = N @ Z.T; af = Z @ af; cf = Z @ (cf - cr); ar = Z @ ar
    n = unit([1, -.10268, -.02287]); B = onto(n, X); shift = B @ (n * .01087); V = V @ B.T - shift; N = N @ B.T; af = B @ af; cf = B @ cf - shift; ar = B @ ar; cr = -shift  # the body stands straight on x = 0
    h, r = (V - cf) @ af, np.linalg.norm((V - cf) - np.outer((V - cf) @ af, af), axis=1); q = h[(r > .18) & (r < .21) & (np.abs(h) < .1) & (V[:, 1] < .05)]; e = np.percentile(q, [1, 99]); cf = cf + af * e.mean(); print('front tyre', e.round(3))  # the middle of the tyre along its axle
    T = V[F]; far = lambda a, c, x: (lambda h: (np.abs(h), np.linalg.norm(x - c - h[..., None] * a, axis=-1)))((x - c) @ a); hr, rr = far(ar, cr, T); hf, rf = far(af, cf, T)
    u = unit([0, np.cos(np.radians(19)), -np.sin(np.radians(19))]); o = np.array([0, .72, .993]); th = np.arctan2(af[2], af[0]); S = rot(u, th); S = onto(S @ af, X) @ S; hub = o + S @ (cf - o); print('front end turned by', round(float(np.degrees(th)), 1), 'hub', hub.round(3)); T2 = o + (T - o) @ S.T; fwd = (T2 - hub) @ np.array([0, .3256, .9455])  # T2: as it will stand
    a = np.asarray(Image.open(mats[P[0]['mat']]['image']).convert('RGB').resize((1024, 1024))).astype(int); q = UV[F]; q = np.concatenate([q, q.mean(1, keepdims=True)], 1) % 1; q = (q * 1023).astype(int); q = a[q[..., 1], q[..., 0]]; merah = (q.max(-1) - q.min(-1) > 60).any(1); terang = (q.mean(-1) > 50).any(1)  # the red mudguard lies on the tyre: it must not turn with it. Nor the tip of the silver cover, which reaches into the rear wheel (the wheel itself is black)
    back = ((hr < .056) & (rr < .214)).all(1) & ~merah & ~terang; front = ((hf < .06) & (rf < .222)).all(1) & ~merah; stand = ((T[:, :, 1] < -.045) & (T[:, :, 2] > .12) & (T[:, :, 2] < .34)).all(1); fork = ((((hf < .082) | ((hf < .135) & (fwd > -.075))) & (rf < .33)) | (((T2[:, :, 1] > .748) | ((np.abs(T2[:, :, 0]) > .05) & (T2[:, :, 1] > .735)) | ((np.abs(T2[:, :, 0]) > .135) & (T2[:, :, 1] > .7) & (T2[:, :, 2] < 1.12))) & (T2[:, :, 2] > .7))).all(1) & ~front; out = []
    for nm, m, f in (('badan', ~(back | front | fork | stand), lambda v, d: v), ('depan', fork, lambda v, d: v @ S.T if d else o + (v - o) @ S.T), ('roda_belakang', back, lambda v, d: v @ onto(ar, X).T if d else (v - cr) @ onto(ar, X).T + [0, cr[1], cr[2]]), ('roda_depan', front, lambda v, d: v @ S.T if d else (v - cf) @ S.T + [0, hub[1], hub[2]])):
        use, inv = np.unique(F[m], return_inverse=True); out.append(dict(V=f(V[use], 0), N=f(N[use], 1), UV=UV[use], F=inv.reshape(-1, 3), mat=P[0]['mat'], name=nm))
    q = out[3]; m = q['V'][q['F']].mean(1); use, inv = np.unique(q['F'][(np.degrees(np.arctan2(m[:, 1] - hub[1], m[:, 2] - hub[2])) - 232) % 360 < 180], return_inverse=True); inv = inv.reshape(-1, 3); flip = lambda v, d: v * [1, -1, -1] + (0 if d else [0, 2 * hub[1], 2 * hub[2]])
    q.update(V=np.vstack([q['V'][use], flip(q['V'][use], 0)]), N=np.vstack([q['N'][use], flip(q['N'][use], 1)]), UV=np.vstack([q['UV'][use]] * 2), F=np.vstack([inv, inv + len(use)]))  # the front tyre has no skin where the mudguard lay on it (top rear): the whole half is replaced by the lower front half, turned half round the axle
    a = out[2]['V'][:, 1].min(); b = out[3]['V'][:, 1].min(); t = np.arctan2(b - a, hub[2] - cr[2]); R = rot(X, t)  # both tyres on the ground
    for q in out: q['V'] = q['V'] @ R.T; q['N'] = q['N'] @ R.T
    return out

def exciter(P, mats):
    """Only for the Yamaha Exciter 150 (MX King): its picture is a chart of plain colours, every part points at a few fields of it. Cuts each part by the colour of its triangles and gives every piece a material of its own,
    called <part>_rrggbb (sRGB in steps of 24), so that no picture is needed and `warna` can name them. The file has no pegs for the rider: adds a pair, measured in metres for a length of 1.975."""
    out = []; V = np.vstack([p['V'] for p in P]); k = 1.975 / np.ptp(V[:, 2]); mid = [0, V[:, 1].min(), (V[:, 2].min() + V[:, 2].max()) / 2]; new = lambda **m: (mats.append(dict(dict(image=None, mr=None, rough=.8, metal=0, blend=False), **m)), len(mats) - 1)[1]
    for p in P:
        m = mats[p['mat']]
        if not m['image']: out.append(p); continue
        a = np.asarray(Image.open(m['image']).convert('RGB')).astype(int); uv = p['UV'][p['F']].mean(1) % 1; u, inv = np.unique(a[(uv[:, 1] * a.shape[0]).astype(int), (uv[:, 0] * a.shape[1]).astype(int)] // 24 * 24, axis=0, return_inverse=True)
        for i, c in enumerate(u): use, f = np.unique(p['F'][inv.ravel() == i], return_inverse=True); out.append(dict(p, V=p['V'][use], N=p['N'][use], UV=p['UV'][use], F=f.reshape(-1, 3), mat=new(name=p['name'].split('/')[-2] + '_%02x%02x%02x' % tuple(c), color=[float(v) for v in ((c + 6) / 255) ** 2.2] + [1])))
    karet, besi = new(name='karet', color=[.015, .015, .016, 1]), new(name='bolt', color=[.35, .35, .36, 1]); g = np.linspace(0, 2 * np.pi, 11)[:-1]; ring = np.column_stack([np.zeros(10), np.cos(g), np.sin(g)])
    for s in (1, -1):
        for x0, x1, r, m in ((.1, .162, .008, besi), (.16, .245, .0145, karet)):  # stem and rubber
            v = np.vstack([ring * r + [x, .281, -.03] for x in (x0, x1)]); n = np.vstack([ring, ring]); f = np.array([t for i in range(10) for j in [(i + 1) % 10] for t in ((i, 10 + i, j), (j, 10 + i, 10 + j))] + [(10, 10 + i + 1, 10 + i) for i in range(1, 9)]); f = f[:, ::-1]
            v[:, 0] *= s; f = f if s > 0 else f[:, ::-1]; out.append(dict(V=v / k + mid, N=n, UV=np.zeros((20, 2)), F=f, mat=m, name='pijakan'))
    return out

def lurus_revo(P, mats):
    """Only for the Revo (a Honda Wave made with an AI generator): its file is one closed skin, in which the wheels are grown together with the brake drums, the frame and the chain case, out of round by a centimetre and with broken spokes.
    Its exhaust is missing and is added. Takes tyres, rims and spokes out by place and builds them anew, round, on the same axles (parts roda_depan and roda_belakang, which turn); drums, brake plates, fork and mudguards stay in the body. The tail lamp and the glass of the mirrors,
    white in the picture, and the painted panels become parts of their own. The numbers were measured on the file (1.9 units long, y = 0 in the middle, nose at +z)."""
    p = P[0]; V, F, UV = p['V'], p['F'], p['UV']; T = V[F]; cen = T.mean(1); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    a = np.asarray(Image.open(mats[p['mat']]['image']).convert('RGB')).astype(int); q = np.clip((UV[F].mean(1) * [a.shape[1], a.shape[0]]).astype(int), 0, [a.shape[1] - 1, a.shape[0] - 1]); terang = a[q[:, 1], q[:, 0]].mean(1)
    def bahan(nama, warna, kasar, logam): mats.append(dict(name=nama, color=[*warna, 1], image=None, rough=kasar, metal=logam, blend=False, mr=None)); return len(mats) - 1
    AS = [('roda_depan', -.33, .6685, .0315), ('roda_belakang', -.33, -.5495, .032)]; R = .272; buang = np.zeros(len(F), bool)  # axle y and z, half width of the drum
    for _, y, z, _ in AS: r = np.hypot(T[:, :, 1] - y, T[:, :, 2] - z); X = np.abs(T[:, :, 0]); e = np.stack([np.linalg.norm(T[:, i] - T[:, (i + 1) % 3], axis=1) for i in range(3)], 1).max(1); buang |= ((X < np.where(r > .2, .0475 if z < 0 else .0375, .0345)) & (r > .0935) & (r < (.31 if z > 0 else .2875))).all(1) & ~((r.min(1) > .2755) & (cen[:, 1] > y) & (cen[:, 2] < z + .1)); buang |= (X < (.055 if z > 0 else .04)).all(1) & (r.max(1) > .0975) & (r.min(1) < .205) & (terang > (130 if z > 0 else 90)) & (np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) < .22 * e * e)  # the second: stumps of the spokes, long thin triangles
    lampu = (np.abs(T[:, :, 0]) < .078).all(1) & (cen[:, 1] > .1) & (cen[:, 1] < .183) & (cen[:, 2] < -.74) & (n[:, 2] < 0) & (terang > 80) & ~((np.abs(cen[:, 0]) > .048) & (cen[:, 1] > .158)); kaca = (cen[:, 1] > .47) & (n[:, 2] < -.5) & (terang > 170); out = []
    def bagian(nama, V, F, mat):  # a part with smooth normals of its own
        V = np.array(V, float); F = np.array(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; out.append(dict(V=V, N=N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12), UV=np.zeros((len(V), 2)), F=F, mat=mat, name=nama))
    # the painted panels and the instrument get materials of their own (Cat, Meter): told apart point by point, by the picture and by outlines in metres; triangles over an edge are cut into four until they are about 2 cm long, and those along the edge itself
    def dalam(P, u, v): P = np.array(P); q = np.roll(P, -1, 0); r = np.zeros(u.shape, bool); [np.logical_xor(r, ((a[1] > v) != (b[1] > v)) & (u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1] + 1e-12) + a[0]), out=r) for a, b in zip(P, q)]; return r
    def jenis(X, uv, n):  # 1 paint, 2 instrument, 0 the rest
        x, y, z = np.abs(X[..., 0]), (X[..., 1] + .602) * 1.0053, X[..., 2] * 1.0053; q = np.clip((uv * [a.shape[1], a.shape[0]]).astype(int), 0, [a.shape[1] - 1, a.shape[0] - 1]); c = a[q[..., 1], q[..., 0]].mean(-1); w = c > 115
        stang = (y > .9) & (z > .15) & (x < .245) & (y < 1.09) & ~((x > .15) & (y > 1.05)); lampu = (z > .3) & (n[..., 2] > .05) & ((x ** 2 / .0785 ** 2 + (y - .967) ** 2 / .052 ** 2 < 1) | dalam([(.119, 1.019), (.1, 1.031), (.06, 1.036), (-.01, 1.037), (-.01, .985), (.073, .985)], x, y) | dalam([(.192, .996), (.184, 1.002), (.12, .985), (.081, .957), (.083, .942), (.147, .939)], x, y))
        dada = (y < .9) & (z > np.interp(y, [.19, .36, .42, .47, .5, .6, .66, .72, .85, .9], [.25, .15, .18, .255, .28, .318, .325, .325, .25, .2])) & np.where(y > .47, (z < .42) | (y > .508), (z < .42) & (x > .095)); kisi = (z > .36) & (y > .74) & (y < .87) & (x > .05)
        zz = -z; ekor = (zz > .03) & (y > np.interp(zz, [.05, .2, .41, .45, .75, .78, .85], [.497, .497, .54, .54, .674, .694, .744])) & (y < np.interp(zz, [.05, .3, .56, .66, .73, .85], [.535, .695, .752, .768, .803, .835])) & ~((x < .062) & (y < .705)); gambar = dalam([(.16, .565), (.25, .612), (.42, .677), (.55, .708), (.63, .718), (.655, .68), (.45, .608), (.32, .567)], zz, y) & (x > .06); sein = dalam([(.718, .72), (.727, .741), (.758, .760), (.775, .760), (.803, .750), (.8, .742), (.776, .727), (.747, .690), (.728, .696)], zz, y) & (x > .04)
        meter = stang & (x ** 4 / .098 ** 4 + (z - .268) ** 4 / .038 ** 4 < 1) & (n[..., 1] > .3) & (y > 1.0); return np.where(meter, 2, (stang & ~lampu | dada & (w | kisi) | ekor & (w | gambar) & ~sein) & (w | kisi | gambar)).astype(int)
    m = ~(buang | lampu | kaca); q = [V[F[m]], p['N'][F[m]], UV[F[m]]]; hasil = []; B = np.array([(i / 6, j / 6, 1 - (i + j) / 6) for i in range(7) for j in range(7 - i)]); B = B * .94 + .02
    for tahap in range(6):
        nn = np.repeat(np.cross(q[0][:, 1] - q[0][:, 0], q[0][:, 2] - q[0][:, 0])[:, None], len(B), 1); nn /= np.maximum(np.linalg.norm(nn, axis=2, keepdims=True), 1e-12); J = jenis(np.einsum('kc,tcd->tkd', B, q[0]), np.einsum('kc,tcd->tkd', B, q[2]), nn); e = np.stack([np.linalg.norm(q[0][:, i] - q[0][:, (i + 1) % 3], axis=1) for i in range(3)], 1).max(1); bagi = (np.stack([(J == k).mean(1) for k in range(3)]).max(0) < .93) & (e > .022) & (tahap < 5)
        hasil.append([x[~bagi] for x in q] + [np.array([np.bincount(j, minlength=3).argmax() for j in J[~bagi]], int)]); T4 = []
        for x in q: x = x[bagi]; ab, bc, ca = (x[:, 0] + x[:, 1]) / 2, (x[:, 1] + x[:, 2]) / 2, (x[:, 2] + x[:, 0]) / 2; T4.append(np.concatenate([np.stack(t, 1) for t in ((x[:, 0], ab, ca), (ab, x[:, 1], bc), (ca, bc, x[:, 2]), (ab, bc, ca))]))
        q = T4
    bv, bn, bu, bj = (np.concatenate([h[i] for h in hasil if len(h[3])]) for i in range(4)); nn = np.cross(bv[:, 1] - bv[:, 0], bv[:, 2] - bv[:, 0]); nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-12); C = np.stack([jenis(bv[:, i] * .98 + bv.mean(1) * .02, bu[:, i] * .98 + bu.mean(1) * .02, nn) for i in range(3)], 1)
    beda = np.where((C[:, 1] == C[:, 2]) & (C[:, 0] != C[:, 1]), 0, np.where((C[:, 0] == C[:, 2]) & (C[:, 1] != C[:, 0]), 1, np.where((C[:, 0] == C[:, 1]) & (C[:, 2] != C[:, 0]), 2, -1))); beda[np.stack([np.linalg.norm(bv[:, i] - bv[:, (i + 1) % 3], axis=1) for i in range(3)], 1).max(1) < .003] = -1; r = np.where(beda >= 0)[0]; o = np.stack([(beda[r] + i) % 3 for i in range(3)], 1); X, Y, Z = (np.take_along_axis(x[r], o[:, :, None], 1) for x in (bv, bn, bu)); k0, k1 = C[r, o[:, 0]], C[r, o[:, 1]]; t = []
    for i in (1, 2):  # how far along the two edges from the odd corner its kind reaches
        lo_, hi_ = np.zeros(len(r)), np.ones(len(r))
        for _ in range(9): c = (lo_ + hi_) / 2; f = c[:, None]; sama = jenis(X[:, 0] * (1 - f) + X[:, i] * f, Z[:, 0] * (1 - f) + Z[:, i] * f, nn[r]) == k0; lo_ = np.where(sama, c, lo_); hi_ = np.where(sama, hi_, c)
        t.append(lo_[:, None])
    potong = lambda x: (lambda p, q: np.concatenate([np.stack([x[:, 0], p, q], 1), np.stack([p, x[:, 1], x[:, 2]], 1), np.stack([p, x[:, 2], q], 1)]))(x[:, 0] * (1 - t[0]) + x[:, 1] * t[0], x[:, 0] * (1 - t[1]) + x[:, 2] * t[1]); u = beda < 0; bv, bn, bu, bj = np.concatenate([bv[u], potong(X)]), np.concatenate([bn[u], potong(Y)]), np.concatenate([bu[u], potong(Z)]), np.concatenate([bj[u], k0, k1, k1]); print('revo: panels cut out,', len(bj), 'triangles of the body')
    mats.append({**mats[p['mat']], 'name': 'Cat', 'color': [.82, .82, .83, 1], 'mr': None, 'rough': .3, 'metal': .05}); i_cat = len(mats) - 1
    for nama, k, mat in (('badan', 0, p['mat']), ('cat', 1, i_cat), ('meter', 2, bahan('Meter', (.012, .013, .015), .15, 0))):
        h = bj == k; W = np.hstack([bv[h].reshape(-1, 3), bn[h].reshape(-1, 3), bu[h].reshape(-1, 2)]); W, inv = np.unique(W.round(6), axis=0, return_inverse=True); out.append(dict(V=W[:, :3], N=W[:, 3:6], UV=W[:, 6:], F=inv.reshape(-1, 3), mat=mat, name=nama))
    for nama, m, mat in ( ('lampu_belakang', lampu, bahan('Lampu', (.42, .012, .012), .18, 0)), ('kaca_spion', kaca, bahan('Kaca', (.55, .6, .64), .08, 1))):
        use, inv = np.unique(F[m], return_inverse=True); out.append(dict(V=V[use], N=p['N'][use], UV=UV[use], F=inv.reshape(-1, 3), mat=mat, name=nama))
    ban, alur, pelek, tromol, jari = bahan('Ban', (.014, .014, .015), .92, 0), bahan('Alur', (.004, .004, .004), .98, 0), bahan('Pelek', (.6, .61, .63), .3, .8), bahan('Tromol', (.42, .43, .45), .42, .6), bahan('Jari', (.62, .63, .65), .3, .7)
    SISI = [(-.0300, .2270), (-.0325, .2360), (-.0340, .2460), (-.0330, .2560), (-.0290, .2635)]; TAPAK = [(-.0290, .2635), (-.0215, .2685), (-.0120, .2712), (-.0040, .2720), (.0040, .2720), (.0120, .2712), (.0215, .2685), (.0290, .2635)]; balik = lambda L: [(-x, r) for x, r in reversed(L)]
    PELEK = [(-.0300, .2285), (-.0318, .2270), (-.0318, .2150), (-.0290, .2110), (-.0150, .2080), (-.0095, .2020), (.0095, .2020), (.0150, .2080), (.0290, .2110), (.0318, .2150), (.0318, .2270), (.0300, .2285)]  # the tyre stands on it; outline from -x to +x
    for nama, y, z, w in AS:
        def putar(L, seg, dalam=False, dr=None):  # a turned surface; dalam: seen from the axle
            t = np.arange(seg) * 2 * np.pi / seg; V = [[x, y + (r - (dr[j][i] if dr is not None else 0)) * np.sin(b), z + (r - (dr[j][i] if dr is not None else 0)) * np.cos(b)] for i, b in enumerate(t) for j, (x, r) in enumerate(L)]; k = len(L); F = []
            for i in range(seg):
                for j in range(k - 1): a0, a1, b0, b1 = i * k + j, i * k + j + 1, (i + 1) % seg * k + j, (i + 1) % seg * k + j + 1; F += [[a0, b0, a1], [a1, b0, b1]] if dalam else [[a0, a1, b0], [a1, b1, b0]]
            return V, F
        for L in (SISI, balik(SISI)): bagian(nama, *putar(L, 80), ban)
        seg = 80; geser = [2, 2, 1, 0, 0, 1, 2, 2]; dr = np.array([[.0032 if (i + g) % 4 == 0 and 0 < j < 7 else 0 for i in range(seg)] for j, g in enumerate(geser)]); V2, F2 = putar(TAPAK, seg, dr=dr); g = dr.T.ravel()[np.array(F2)] > 0; F2 = np.array(F2)
        for m, mat in ((g.sum(1) < 2, ban), (g.sum(1) >= 2, alur)): use, inv = np.unique(F2[m], return_inverse=True); bagian(nama, np.array(V2)[use], inv.reshape(-1, 3), mat)  # tread: arrow shaped grooves, 3 mm deep and darker
        bagian(nama, *putar(PELEK, 60, True), pelek); bagian(nama, *putar([(-w, .0880), (-w, .0955), (-w + .004, .0955), (-w + .006, .0915), (w - .006, .0915), (w - .004, .0955), (w, .0955), (w, .0880)], 36), tromol)  # rim, and a ring over the drum that carries the spokes
        SV, SF = [], []
        for i in range(36):  # wire spokes, crossed, as bars with three sides
            s = 1 if i % 2 else -1; b = i * np.pi / 18; c = b + (.62 if i // 2 % 2 else -.62); e0, e1 = np.array([s * (w - .002), y + .0935 * np.sin(c), z + .0935 * np.cos(c)]), np.array([s * .005, y + .2035 * np.sin(b), z + .2035 * np.cos(b)]); ax = (e1 - e0) / np.linalg.norm(e1 - e0); u = np.cross(ax, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); ring = np.array([u * np.cos(g) + v * np.sin(g) for g in (0, 2.0944, 4.1888)]) * .0019; o = len(SV); SV += [*(e0 + ring), *(e1 + ring)]; SF += [t for g, h in ((0, 1), (1, 2), (2, 0)) for t in ([o + g, o + h, o + 3 + h], [o + g, o + 3 + h, o + 3 + g])]
        bagian(nama, SV, SF, jari)
    t = np.linspace(np.pi / 2, 3 * np.pi / 2, 13); O = [(-.33 + .097 * np.sin(b), -.5495 + .097 * np.cos(b)) for b in t] + [(-.4, -.3), (-.24, -.3)]; bagian('tutup_rantai', [(.0375, *q) for q in O], [[0, i, i + 1] for i in range(1, len(O) - 1)], bahan('Tutup', (.2, .2, .21), .6, .4))  # the inner side of the chain case went with the spokes that were grown into it
    q = bv[bj == 2].reshape(-1, 3); q = q[np.abs(q[:, 0]) < .045]; c = np.linalg.lstsq(np.c_[q[:, 2], np.ones(len(q))], q[:, 1], rcond=None)[0]; z0 = .2665; naik = (q[:, 1] - c[0] * q[:, 2] - c[1]).max(); n0 = np.array([0, 1, -c[0]]) / np.hypot(1, c[0]); maju = np.array([0, -n0[2], n0[1]]); o = np.array([0, c[0] * z0 + c[1] + naik, z0])  # a dial with a needle on the panel, for the view of the rider
    titik = lambda u, v, h: o + np.array([-u, 0, 0]) + v * maju + h * n0; ling = lambda r, h: [titik(r * np.sin(g), r * np.cos(g), h) for g in np.arange(28) * 2 * np.pi / 28]; sabuk = [t for i in range(28) for t in ([i, (i + 1) % 28, 28 + i], [(i + 1) % 28, 28 + (i + 1) % 28, 28 + i])]
    bagian('muka_jam', ling(.0285, .0012) + [o + n0 * .0012], [[i, (i + 1) % 28, 28] for i in range(28)], bahan('Jam', (.03, .032, .036), .35, 0)); bagian('gelang_jam', ling(.0315, -.004) + ling(.0305, .002) + ling(.0282, .0012), sabuk + [[28 + i for i in t] for t in sabuk], bahan('Gelang', (.5, .51, .53), .25, .8)); garis_ = lambda g, r0, r1, w: [titik(r * np.sin(g) + s * w * np.cos(g), r * np.cos(g) - s * w * np.sin(g), .0018) for r, s in ((r0, -1), (r0, 1), (r1, 1), (r1, -1))]
    G = np.radians(np.linspace(-130, 130, 9)); bagian('angka_jam', [p_ for g in G for p_ in garis_(g, .0205, .0262, .0008)], [[4 * i + a_, 4 * i + b_, 4 * i + c_] for i in range(9) for a_, b_, c_ in ((0, 2, 1), (0, 3, 2))], bahan('Angka', (.8, .8, .8), .6, 0)); bagian('jarum_jam', garis_(np.radians(-130), -.005, .021, .0009), [[0, 2, 1], [0, 3, 2]], bahan('Jarum', (.75, .03, .02), .5, 0))
    def pipa(nama, L, mat, seg=12):  # a tube through points (x, y, z, radius); the file has no exhaust at all
        L = np.array(L, float); V, F = [], []; d = np.gradient(L[:, :3], axis=0); d = np.array([q if np.linalg.norm(q) > 1e-9 else L[-1, :3] - L[0, :3] for q in d]); d[d[:, 2] > 0] *= -1; d /= np.linalg.norm(d, axis=1, keepdims=True)
        for (x, y, z, r), t in zip(L, d): u = np.cross(t, [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(t, u); V += [np.array([x, y, z]) + r * (u * np.cos(b) + v * np.sin(b)) for b in np.arange(seg) * 2 * np.pi / seg]
        for i in range(len(L) - 1):
            for j in range(seg): a0, a1, b0, b1 = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; F += [[a0, a1, b0], [a1, b1, b0]]
        bagian(nama, V, F, mat)
    hitam, krom = bahan('Knalpot', (.018, .018, .02), .5, .4), bahan('Krom', (.55, .56, .58), .25, .8)
    pipa('pipa_knalpot', [(-.05, -.32, .15, .013), (-.088, -.375, .11, .013), (-.112, -.422, .03, .013), (-.12, -.437, -.08, .013), (-.124, -.435, -.2, .013), (-.134, -.41, -.3, .014), (-.146, -.382, -.375, .017)], krom)
    M = lambda t, r: (-.146 - .018 * t, -.382 + .072 * t, -.375 - .425 * t, r); pipa('knalpot', [M(-.02, .012), M(0, .017), M(.1, .035), M(.16, .040), M(.17, .041), M(.94, .044)], hitam, 18)
    pipa('tameng_knalpot', [M(.24, .0425), M(.25, .0465), M(.62, .0478), M(.63, .044)], krom, 18); pipa('ujung_knalpot', [M(.93, .0445), M(.935, .0462), M(.972, .0452), M(.99, .037), M(.99, .017), M(.96, .013)], krom, 18)
    return out

# ---------- the two Vespas. Both functions work in metres (nose at +z, y = 0 at the road, +x the left side) and give every group of triangles a finish of its own ----------
def _bagian(out, nama, V, F, mat):
    """A part with smooth normals of its own."""
    V = np.array(V, float); F = np.array(F); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; out.append(dict(V=V, N=N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12), UV=np.zeros((len(V), 2)), F=F, mat=mat, name=nama))

def _pipa(out, nama, L, mat, seg=8):
    """A tube through points (x, y, z, radius), closed at both ends."""
    L = np.array(L, float); d = np.gradient(L[:, :3], axis=0); d /= np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-9); V, F = [], []; u = np.cross(d[0], [0, 0, 1.] if abs(d[0][2]) < .9 else [0, 1., 0])
    for (x, y, z, r), t in zip(L, d): u = u - t * (u @ t); u /= np.linalg.norm(u); v = np.cross(t, u); V += [np.array([x, y, z]) + r * (u * np.cos(b) + v * np.sin(b)) for b in np.arange(seg) * 2 * np.pi / seg]
    for i in range(len(L) - 1):
        for j in range(seg): a0, a1, b0, b1 = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; F += [[a0, a1, b0], [a1, b1, b0]]
    n = len(V); V += [L[0, :3], L[-1, :3]]; F += [[n, (j + 1) % seg, j] for j in range(seg)] + [[n + 1, n - seg + j, n - seg + (j + 1) % seg] for j in range(seg)]; _bagian(out, nama, V, F, mat)

def _piring(out, nama, c, ax, P, mat, seg=20):
    """A turned part round the axis `ax` through c: P = outline as (height along the axis, radius), from the back to the front."""
    ax = np.array(ax, float) / np.linalg.norm(ax); u = np.cross(ax, [0, 0, 1.] if abs(ax[2]) < .9 else [0, 1., 0]); u /= np.linalg.norm(u); v = np.cross(ax, u); V = [np.array(c) + ax * h + r * (u * np.cos(b) + v * np.sin(b)) for h, r in P for b in np.arange(seg) * 2 * np.pi / seg]; F = []
    for i in range(len(P) - 1):
        for j in range(seg): a0, a1, b0, b1 = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + j, (i + 1) * seg + (j + 1) % seg; F += [[a0, a1, b0], [a1, b1, b0]]
    _bagian(out, nama, V, F, mat)

def _bahan(mats, nama, warna, kasar, logam): mats.append(dict(name=nama, color=[*warna, 1], image=None, rough=kasar, metal=logam, blend=False, mr=None)); return len(mats) - 1

def _kelengkapan(out, mats, kaca, jam, sein):
    """What both Vespas get in code, so that it costs no draw call: round chrome mirrors (kaca: x, y, z of the foot on the headset; middle of the glass), a dial with a needle (jam: middle, normal, radius) and small indicators (sein: x, y, z, direction)."""
    i0 = len(out); krom, cermin = _bahan(mats, 'Krom', (.55, .56, .58), .2, .8), _bahan(mats, 'Cermin', (.55, .6, .64), .06, 1); (x, y, z), c = kaca; mata = np.array([0, 1.5, -.22])
    for s in (1, -1):
        C = np.array([c[0] * s, c[1], c[2]]); n = (mata - C) / np.linalg.norm(mata - C) + np.array([0, 0, -1.]); n /= np.linalg.norm(n); b = C - n * .014  # turned so that the eyes see straight back in the glass
        _pipa(out, 'spion', [(s * x, y - .012, z, .0055), (s * (x + .008), y + .05, z + .004, .0048), (s * lerp_(x, c[0], .45), lerp_(y, c[1], .62), lerp_(z, b[2], .5), .0045), (s * lerp_(x, c[0], .85), lerp_(y, c[1], .93), lerp_(z, b[2], .9), .0045), (*(b - np.array([0, .004, 0])), .0045)], krom); _piring(out, 'spion', (s * x, y - .006, z), (0, 1, 0), [(-.012, .012), (.006, .0115), (.01, .007)], krom, 10)
        _piring(out, 'spion', C, n, [(-.024, .001), (-.022, .02), (-.014, .04), (-.004, .0505), (.001, .0515), (.002, .0485)], krom, 22); _piring(out, 'spion', C, n, [(.0008, .049), (.0014, .001)], cermin, 22)
    o, n, r = np.array(jam[0], float), np.array(jam[1], float) / np.linalg.norm(jam[1]), jam[2]; maju = np.array([0, -n[2], n[1]]); maju *= np.sign(maju[2]) or 1; t = lambda u, v, h: o + np.array([-u, 0, 0]) + v * maju + h * n  # u to the right of the rider, v forward
    _piring(out, 'jam', o, n, [(-.004, r * 1.1), (.0022, r * 1.1), (.0028, r * 1.03), (.0008, r * .98)], krom, 24); _piring(out, 'jam', o, n, [(.0008, r), (.0009, .0005)], _bahan(mats, 'Jam', (.62, .6, .52), .4, 0), 24)
    garis = lambda g, a, b, w: [t(q * np.sin(g) + s * w * np.cos(g), q * np.cos(g) - s * w * np.sin(g), .0016) for q, s in ((a, -1), (a, 1), (b, 1), (b, -1))]; G = np.radians(np.linspace(-125, 125, 9)); _bagian(out, 'angka', [p for g in G for p in garis(g, r * .7, r * .93, r * .035)], [[4 * i + a, 4 * i + b, 4 * i + c_] for i in range(9) for a, b, c_ in ((0, 2, 1), (0, 3, 2))], _bahan(mats, 'Angka', (.02, .02, .022), .6, 0)); _bagian(out, 'jarum', garis(G[0], -r * .2, r * .8, r * .04), [[0, 2, 1], [0, 3, 2]], _bahan(mats, 'Jarum', (.6, .02, .015), .5, 0))
    for p in out[i0:]: p['S'] = np.ones(len(p['V']), bool)  # thin() would take the small strokes of the dial away
    for x, y, z, d in sein:
        for s in (1, -1): _piring(out, 'sein', (s * x, y, z), (0, 0, d), [(-.012, .017), (.004, .017), (.006, .0155)], krom, 14); _piring(out, 'sein', (s * x, y, z), (0, 0, d), [(.004, .0155), (.013, .013), (.018, .007), (.019, .0005)], _bahan(mats, 'Sein', (.72, .2, .01), .2, 0), 14)

def lerp_(a, b, t): return a + (b - a) * t

def lengkung(p, panjang=.035, naik=.0004):
    """Rounds coarse panels: every edge longer than `panjang` metres that the normals of its ends bend by more than `naik` is cut in the middle, and the new corner moves out onto the curve. An edge is judged as one for all triangles on it, so nothing tears."""
    V, N, UV, F = p['V'], p['N'], p['UV'], p['F']; _, w = np.unique(np.round(V / 1e-5).astype(np.int64), axis=0, return_inverse=True); w = w.ravel(); E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); a, b = V[E[:, 0]], V[E[:, 1]]; na, nb = N[E[:, 0]], N[E[:, 1]]; g = -(((b - a) * na).sum(1)[:, None] * na + ((a - b) * nb).sum(1)[:, None] * nb) / 8
    _, e = np.unique(np.sort(w[E], axis=1), axis=0, return_inverse=True); e = e.ravel(); k = np.bincount(e); G = np.stack([np.bincount(e, g[:, i]) / k for i in range(3)], 1)[e]; belah = (np.linalg.norm(b - a, axis=1) > panjang) & (np.linalg.norm(G, axis=1) > naik)
    if not belah.any(): return p
    q = np.where(belah)[0]; n0 = na[q] + nb[q]; V2 = np.vstack([V, (a[q] + b[q]) / 2 + G[q]]); N2 = np.vstack([N, n0 / np.maximum(np.linalg.norm(n0, axis=1, keepdims=True), 1e-9)]); UV2 = np.vstack([UV, (UV[E[q, 0]] + UV[E[q, 1]]) / 2]); baru = np.full(len(E), -1); baru[q] = np.arange(len(q)) + len(V); T = len(F); m = np.stack([baru[:T], baru[T:2 * T], baru[2 * T:]], 1); out = []
    for t in range(T):
        A, M = F[t], m[t]; n = (M >= 0).sum()
        if n == 0: out.append(A)
        elif n == 3: out += [[A[0], M[0], M[2]], [M[0], A[1], M[1]], [M[2], M[1], A[2]], [M[0], M[1], M[2]]]
        else:
            i = next(i for i in range(3) if M[i] >= 0 and (n == 1 or M[(i + 1) % 3] >= 0)); x, y, z = A[i], A[(i + 1) % 3], A[(i + 2) % 3]
            out += [[x, M[i], z], [M[i], y, z]] if n == 1 else [[M[i], y, M[(i + 1) % 3]], [x, M[i], M[(i + 1) % 3]], [x, M[(i + 1) % 3], z]]
    return {**p, 'V': V2, 'N': N2, 'UV': UV2, 'F': np.array(out)}

def ss180(P, mats):
    """Only for the Vespa SS180: 9.44 units long, on its centre stand. Leaves the script badge, the centre stand out, gives paint, chrome, steel, rubber and seat a finish each, makes a lens in the headlamp, which is chrome all over in the file, and a dial in the empty speedometer, and rounds the coarse panels."""
    k = 1.8 / 9.44; out = []; t = np.arctan2(.0217, 1.2505); R = np.array([[1, 0, 0], [0, np.cos(t), -np.sin(t)], [0, np.sin(t), np.cos(t)]])  # the front wheel hangs 2 cm above the road: tipped forward about the foot of the rear tyre
    cat, krom, baja, hitam, jok, kaca, lampu = (_bahan(mats, *q) for q in (('Cat', (.66, .36, .006), .3, .05), ('KromTrim', (.55, .56, .58), .2, .8), ('Baja', (.3, .3, .31), .42, .5), ('Karet', (.013, .013, .014), .9, 0), ('Jok', (.016, .014, .014), .5, 0), ('Kaca', (.8, .82, .84), .1, .1), ('Lampu', (.42, .008, .008), .16, 0)))
    ban = _bahan(mats, 'Ban', (.013, .013, .014), .93, 0); pelek = _bahan(mats, 'Pelek', (.42, .43, .44), .34, .6)
    for p in P:
        nama = p['name'].split('/')[-1]
        if nama.startswith('Plane.002'): continue  # the maker's name on the leg shield
        p['V'] = p['V'] * k + [0, 2.88128 * k, 0]; V, F = p['V'], p['F']; lab = pieces(V, F); q = lab[F[:, 0]]; lo, hi = V.min(0), V.max(0); mat = mats[p['mat']]['name']; ambil = lambda m, nm, mt: m.any() and out.append(dict(V=V[(u := np.unique(F[m]))], N=p['N'][u], UV=p['UV'][u], F=np.searchsorted(u, F[m]), mat=mt, name=nm))
        kotak = lambda i: (V[lab == i].min(0), V[lab == i].max(0)); semua = range(int(lab.max()) + 1); B = {i: kotak(i) for i in semua}
        if nama.startswith('Cylinder'):  # a wheel: the tyre is what lies outside the rim
            r = np.hypot(V[:, 1] - (lo[1] + hi[1]) / 2, V[:, 2] - (lo[2] + hi[2]) / 2); m = r[F].min(1) > .144; n = 'roda_depan' if lo[2] > 0 else 'roda_belakang'
            if mat == 'BMD_Rubber_0004': ambil(np.ones(len(F), bool), n, ban)
            elif lo[1] < .01 or lo[2] > 0: ambil(m, n, ban); ambil(~m, n, pelek)
            else: ambil(np.ones(len(F), bool), n, pelek)
            continue
        stand = np.array([B[i][1][1] < .272 and abs(B[i][0][2] + B[i][1][2]) / 2 < .3 and max(abs(B[i][0][0]), abs(B[i][1][0])) > .1 and B[i][0][2] > -.12 for i in q]) if mat in ('BMD_PBRMetallic', 'BMD_Leather_0007') else np.zeros(len(F), bool)
        jam_ = np.array([B[i][0][1] > 1.04 and abs(B[i][0][0]) < .056 for i in q]) if mat == 'BMD_LegoPlastic' else np.zeros(len(F), bool); biasa = ~(stand | jam_)
        if mat == 'BMD_LegoPlastic': ambil(biasa, 'badan', cat); ambil(jam_, 'muka', hitam)
        elif mat == 'BMD_PBRMetallic':
            c = V[F].mean(1); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); w = np.interp(c[:, 1], [.985, .997, 1.07, 1.092], [.055, .0705, .0815, .064]); lens = (c[:, 2] > .39) & (c[:, 1] > .985) & (c[:, 1] < 1.092) & (np.abs(c[:, 0]) < w) & (n[:, 2] > .55); ambil(biasa & ~lens, 'trim', krom); ambil(lens, 'lensa', kaca)
        else: ambil(biasa, 'bagian', {'BMD_BrushedSteel_0011': baja, 'BMD_Leather_0007': jok, 'Material.003': lampu}.get(mat, hitam))
    for p in out:
        if p['name'] in ('badan', 'bagian', 'trim', 'lensa'):
            for _ in range(2 if p['name'] == 'badan' else 1): p.update(lengkung(p, .03 if p['name'] == 'badan' else .04))
    kaki = np.array([0, 0, -.567])
    for p in out: p['V'] = (p['V'] - kaki) @ R.T + kaki; p['N'] = p['N'] @ R.T
    M = next(p for p in out if p['name'] == 'muka')['V']; o = M.mean(0); n = np.linalg.svd(M - o)[2][2]; n *= np.sign(n[1]); n[0] = 0; o = o + n * (((M - o) @ n).max() + .0005); o[0] = 0
    _kelengkapan(out, mats, ((.185, .978, .285), (.275, 1.15, .262)), (o, n, .024), [(.17, .455, -.735, -1), (.19, .941, .345, 1)]); return out

def sprint(P, mats):
    """Only for the Vespa Sprint ("Vespa Cartoonish Lineart"): 1.17 units long, one mesh and an outline shell. Leaves the shell and the centre stand out, tells the painted panels apart by the colour of the picture, one piece of picture at a time, makes the tyres rounder and paints the maker's name over."""
    from scipy import ndimage as nd; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    p = next(q for q in P if 'Outline' not in q['name']); k = 1.82 / 1.17; V = p['V'] * k - [.01, .0009, 0]; F, UV, N = p['F'], p['UV'], p['N']; m0 = mats[p['mat']]; g = Image.open(m0['image']).convert('RGB').resize((2048, 2048), Image.LANCZOS); a = np.asarray(g).astype(int); out = []
    for x0, y0, x1, y1 in ((800, 170, 1070, 280), (1150, 1940, 1240, 2046)):  # the name on the cover of the spare wheel and on the edge of the front seat: pale letters on black, filled from around them
        b = a[y0:y1, x0:x1]; huruf = nd.binary_dilation(b.min(2) > 58, iterations=5); i = nd.distance_transform_edt(huruf, return_distances=False, return_indices=True); isi = b[i[0], i[1]]; isi = np.stack([nd.gaussian_filter(isi[..., j].astype(float), 5) for j in range(3)], 2); b[huruf] = isi[huruf]
    d = os.path.join(ROOT, '.work', 'gambar'); os.makedirs(d, exist_ok=True); f = os.path.join(d, 'sprint_bersih.png'); Image.fromarray(a.astype(np.uint8)).save(f); mats[p['mat']] = m0 = {**m0, 'image': f}; mats.append({**m0, 'name': 'Cat', 'mr': None, 'rough': .3, 'metal': .05}); i_cat = len(mats) - 1; ban = len(mats); mats.append({**m0, 'name': 'Ban', 'mr': None, 'rough': .93, 'metal': 0})
    lab = pieces(V, F, .0005); q = lab[F[:, 0]]; n = int(lab.max()) + 1; lo = np.full((n, 3), 9.); hi = -lo; np.minimum.at(lo, lab, V); np.maximum.at(hi, lab, V); stand = (hi[:, 1] < .28) & (hi[:, 0] > .2) & (lo[:, 0] < -.2) & (hi[:, 1] - lo[:, 1] > .08); roda = (lo[:, 1] < .01) & (hi[:, 1] > .4); assert stand.sum() == 1 and roda.sum() == 2
    _, isl = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(len(V), len(V))), directed=False); f = isl[F[:, 0]]; B = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); B /= B.sum(1, keepdims=True); c = np.clip((np.einsum('kc,tcd->tkd', B, UV[F]) * 2048).astype(int), 0, 2047); c = a[c[..., 1], c[..., 0]]
    luas = np.linalg.norm(np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]), axis=1); biru = ((c[..., 2] - c[..., 0]) > .13 * np.maximum(c.max(-1), 14)).mean(1); cat = (np.bincount(f, luas * biru) / np.maximum(np.bincount(f, luas), 1e-12))[f] > .5
    def ambil(m, nm, mt): u = np.unique(F[m]); out.append(dict(V=V[u], N=N[u], UV=UV[u], F=np.searchsorted(u, F[m]), mat=mt, name=nm))
    ambil(cat & ~stand[q] & ~roda[q], 'badan', i_cat); ambil(~cat & ~stand[q] & ~roda[q], 'bagian', p['mat'])
    for i in np.where(roda)[0]:
        y, z = (lo[i, 1] + hi[i, 1]) / 2, (lo[i, 2] + hi[i, 2]) / 2; nm = 'roda_depan' if z > 0 else 'roda_belakang'; r = np.hypot(V[:, 1] - y, V[:, 2] - z); luar = (r[F].min(1) > .146) & (q == i); ambil((q == i) & ~luar, nm, p['mat']); T = F[luar]
        pol = np.stack([V[:, 0], r, np.arctan2(V[:, 1] - y, V[:, 2] - z)], 1)[T]; pol[..., 2] += 2 * np.pi * ((pol[:, :1, 2] - pol[..., 2]) > np.pi) - 2 * np.pi * ((pol[..., 2] - pol[:, :1, 2]) > np.pi); uv = UV[T]
        for _ in range(1):  # every triangle of the tyre in four, cut in polar coordinates: the new corners lie on the circle
            bagi = lambda X: (lambda A, B, C, ab, bc, ca: np.concatenate([np.stack(t, 1) for t in ((A, ab, ca), (ab, B, bc), (ca, bc, C), (ab, bc, ca))]))(X[:, 0], X[:, 1], X[:, 2], (X[:, 0] + X[:, 1]) / 2, (X[:, 1] + X[:, 2]) / 2, (X[:, 2] + X[:, 0]) / 2); pol, uv = bagi(pol), bagi(uv)
        W = np.stack([pol[..., 0], y + pol[..., 1] * np.sin(pol[..., 2]), z + pol[..., 1] * np.cos(pol[..., 2])], -1).reshape(-1, 3); W, inv = np.unique(np.hstack([W, uv.reshape(-1, 2)]).round(6), axis=0, return_inverse=True); _bagian(out, nm, W[:, :3], inv.reshape(-1, 3), ban); out[-1]['UV'] = W[:, 3:]
        if z < 0: x = V[(lab == i) & (r < .03), 0].min(); _piring(out, nm, (x + .004, y, z), (-1, 0, 0), [(0, .016), (.004, .0155), (.009, .011), (.0105, .0005)], _bahan(mats, 'Tutup', (.2, .2, .205), .45, .4), 14)  # the axle on the right side is an open hole in the file
    M = V[np.linalg.norm(V - [0, 1.0425, .3445], axis=1) < .024]; o = M.mean(0); n = np.linalg.svd(M - o)[2][2]; n *= np.sign(n[1]); n[0] = 0; n /= np.linalg.norm(n); o = o + n * (((M - o) @ n).max() + .0005); o[0] = 0
    _kelengkapan(out, mats, ((.165, 1.018, .372), (.262, 1.19, .345)), (o, n, .021), [(.17, .46, -.765, -1), (.17, .988, .42, 1)]); return out

def xadv(P, mats):
    """Only for the Honda X-ADV: 7.8 units long, turned 1.2 degrees about its middle, and most parts have no colour in the file. Sets it straight, leaves out the Brazilian plate, the maker's names and emblem, the hidden lamp insides and the second copy of the stripes,
    gives every part a finish, and builds what is missing: a picture on the empty instrument and two mirrors."""
    from PIL import ImageDraw, ImageFont
    a = np.vstack([p['V'] for p in P]); lo, hi = a.min(0), a.max(0); k = 2.245 / (hi[2] - lo[2]); o = np.array([(lo[0] + hi[0]) / 2, lo[1], (lo[2] + hi[2]) / 2]); out = []; B = lambda *q: _bahan(mats, *q)
    merah, hitam, plastik, bodi, rangka, karet, jok = B('Cat', (.72, .006, .008), .31, .21), B('Hitam', (.011, .0115, .012), .42, .3), B('Plastik', (.014, .0145, .015), .6, 0), B('Bodi', (.021, .0215, .0225), .5, .05), B('Rangka', (.024, .0245, .026), .45, .4), B('Karet', (.013, .013, .014), .93, 0), B('Jok', (.013, .013, .0135), .78, 0)
    baja, gelap, garis, lensa, amber, belakang, krom, layar = B('Baja', (.42, .42, .43), .34, .65), B('Baja gelap', (.2, .2, .21), .4, .6), B('Garis', (.33, .34, .35), .35, .4), B('Lensa', (.62, .65, .68), .1, .1), B('Sein', (.72, .2, .01), .2, 0), B('Lampu', (.42, .006, .008), .15, .05), B('Krom', (.55, .56, .58), .2, .8), B('LCD', (.1, .115, .1), .5, 0)
    t = -np.arctan2(.034, 1.639); c, s = np.cos(t), np.sin(t); R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]); geser = None
    for p in P: p['V'] = (p['V'] - o) * k
    for gi, p in enumerate(P):
        V, F, nm = p['V'], p['F'], mats[p['mat']]['name']; lab = pieces(V, F, .0002); n = int(lab.max()) + 1; lo, hi = np.full((n, 3), 9.), np.full((n, 3), -9.); np.minimum.at(lo, lab, V); np.maximum.at(hi, lab, V); d = (hi - lo).max(1); m = (lo + hi) / 2; ada = np.ones(n, bool); mt = np.full(n, plastik); S = np.zeros(n, bool)
        di = lambda x0, y0, z0, x1, y1, z1: (np.abs(m[:, 0]) >= x0) & (np.abs(m[:, 0]) <= x1) & (lo[:, 1] >= y0) & (hi[:, 1] <= y1) & (lo[:, 2] >= z0) & (hi[:, 2] <= z1)  # pieces wholly inside a box, both sides
        if nm in ('Rabeta0121Mtl', 'Rabeta0071Mtl', 'Rabeta0111Mtl', 'Rabeta0101Mtl'): continue  # the plate of the file
        if nm == 'Uni00451Mtl': mt[:] = gelap; ada &= ~(di(0, .58, -.97, .2, .73, -.88) | di(0, .62, .76, .1, .66, .9))  # letters of the plate, emblem on the front mudguard
        elif nm == 'Lateral0011Mtl': mt[:] = merah
        elif nm == 'Mudguard1Mtl': mt[:] = amber
        elif nm == 'Part1Mtl': g = di(.14, .74, -.5, .3, .88, -.1); mt[:] = np.where(g, garis, baja); S = g
        elif nm == 'Piscas0011Mtl': mt[:] = np.where((lo[:, 1] > .84) & (hi[:, 1] < 1.01) & (lo[:, 2] > .55), krom, np.where((lo[:, 1] > 1.13) & (d > .15), gelap, np.where(di(0, 1.1, .2, .1, 1.25, .5) & (d > .03), layar, baja))); ada &= ~di(0, 1.155, .5, .1, 1.19, .53)  # letters under the instrument
        elif nm == 'Chassis0031Mtl': mt[:] = hitam
        elif nm == 'Forksfront0021Mtl':
            g = hi[:, 2] < -.6; h = di(0, .94, .55, .1, 1.1, .74); mt[:] = np.where(g, belakang, np.where(h, garis, hitam)); S = ~g; ada &= hi[:, 1] > .38  # letters on the floor boards
        elif nm == 'SuporteBa1Mtl': mt[:] = rangka
        elif nm == 'Farol1Mtl': mt[:] = lensa; ada &= ~di(.05, .85, .7, .11, .92, .75)  # projectors behind the closed lens
        elif nm in ('Piscas1Mtl', 'Redkoco1Mtl'): mt[:] = lensa
        elif nm in ('Chrme1Mtl', 'Clerglass1Mtl'): mt[:] = amber
        elif nm == 'Adesivos0012Mtl': mt[:] = garis; S[:] = True
        elif nm == 'Adesivos0013Mtl': g = di(0, .94, .55, .1, 1.11, .74); h = di(.14, .73, -.5, .3, .89, -.1); mt[:] = hitam; S[:] = True; ada &= g | h  # the rest lies exactly on the silver stripes
        elif nm == 'Chassis0041Mtl':
            ban = (hi[:, 1] - lo[:, 1] > .5) & (lo[:, 1] < .03) & (hi[:, 0] - lo[:, 0] < .25); y, z, r = ((.311, .812, .31), (.2955, -.827, .2955))[gi != 14]; jr = np.hypot(V[:, 1] - y, V[:, 2] - z); r0, r1 = np.full(n, 9.), np.zeros(n); np.minimum.at(r0, lab, jr); np.maximum.at(r1, lab, jr); ban |= (r0 > .8 * r) & (r1 < 1.02 * r) & (np.abs(m[:, 0]) < .1)  # with the loose blocks of the tread
            kursi = (lo[:, 2] < -.8) & (hi[:, 2] > 0) & (lo[:, 1] > .65); kursi |= (gi != 14) & di(0, .84, -.8, .12, 1, -.3)  # a pale patch and a strap on the seat
            mt[:] = np.where(ban, karet, np.where(kursi, jok, bodi if gi == 14 else rangka)); ada &= ~(di(.18, .46, -.25, .29, .612, .07) & ((d < .052) | ((gi == 15) & (hi[:, 2] < -.07))))  # the maker's name and the name of the model on the side covers
        if nm == 'Piscas0011Mtl':  # wire spokes: thin() would eat them, so each becomes a bar with three sides that it leaves alone
            for j in np.where(d > .08)[0]:
                X = V[lab == j]; M = X.mean(0); w, U = np.linalg.eigh(np.cov((X - M).T)); r = min(np.hypot(X[:, 1] - y, X[:, 2] - z).max() for y, z in ((.311, .812), (.2955, -.827)))
                if r < .3 and w[1] ** .5 < .004: ada[j] = False; e = (X - M) @ U[:, 2]; _pipa(out, 'jari', [(*(M + U[:, 2] * e.min()), .0024), (*(M + U[:, 2] * e.max()), .0024)], baja, 3); out[-1]['F'] = out[-1]['F'][:6]; out[-1]['S'] = np.ones(len(out[-1]['V']), bool)
        q = lab[F[:, 0]]
        for x in np.unique(mt):
            for u in (False, True):
                e = ada[q] & (mt[q] == x) & (S[q] == u)
                if e.any(): i = np.unique(F[e]); out.append(dict(V=V[i], N=p['N'][i], UV=np.zeros((len(i), 2)), F=np.searchsorted(i, F[e]), mat=int(x), name=f"{'roda_' if x == karet else ''}{nm}_{mats[x]['name']}", S=np.full(len(i), u)))
    # the instrument: a picture on its empty face
    f = os.path.join(ROOT, '.work', 'gambar'); os.makedirs(f, exist_ok=True); f = os.path.join(f, 'xadv_jam.png'); im = Image.new('RGB', (512, 448), (13, 17, 20)); D = ImageDraw.Draw(im); w, r = (226, 233, 236), (206, 44, 34)
    def tulis(x, y, t, h, warna=w):
        try: hf = ImageFont.truetype('arialbd.ttf', h)
        except OSError: hf = ImageFont.load_default()
        D.text((x, y), t, font=hf, fill=warna, anchor='mm')
    for i in range(24): x = 36 + i * 18.5; D.rectangle((x, 92 - i * 1.6, x + 13, 128), fill=w if i < 5 else r if i > 19 else (62, 72, 78))
    for i in range(9): tulis(40 + i * 54, 40, str(i), 24, r if i > 6 else w)
    tulis(250, 238, '0', 170); tulis(388, 290, 'km/h', 34); tulis(92, 236, 'N', 92, (74, 196, 108)); tulis(92, 308, 'D', 34); D.line((30, 350, 482, 350), fill=(80, 92, 98), width=4); tulis(120, 394, '10:24', 44); tulis(300, 394, 'TRIP 0.0', 36); [D.rectangle((410 + i * 15, 378, 420 + i * 15, 410), fill=w if i < 4 else (62, 72, 78)) for i in range(5)]
    im.save(f); mats.append(dict(name='Jam', color=[1, 1, 1, 1], image=f, rough=.55, metal=0, blend=False, mr=None)); Q = np.array([[.0615, 1.1885, .517], [.0645, 1.2885, .5515], [-.0575, 1.2885, .5535], [-.0555, 1.1885, .519]]) + [0, .0006, -.0016]  # seen from the saddle +x is on the left
    _bagian(out, 'jam', Q, [[0, 2, 1], [0, 3, 2]], len(mats) - 1); out[-1]['UV'] = np.array([[.0, 1], [0, 0], [1, 0], [1, 1]], float); out[-1]['S'] = np.ones(4, bool); i0 = len(out)
    for p in out: p['V'] = (p['V'] - [(.009 - .025) / 2, 0, (.812 - .827) / 2]) @ R.T; p['N'] = p['N'] @ R.T
    cermin = B('Cermin', (.55, .6, .64), .06, 1); mata = np.array([0, 1.55, -.2])
    for s in (1, -1):  # mirrors on stalks from the brackets of the brake reservoirs
        C = np.array([.335 * s, 1.355, .335]); n = (mata - C) / np.linalg.norm(mata - C) + np.array([0, 0, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); v = np.cross(n, u); u = u * np.sign(u[0]) * s  # u outward, v up
        L = np.array([(-.066, -.03), (-.058, .026), (-.02, .042), (.056, .036), (.074, .012), (.06, -.034), (-.03, -.043)]); ring = lambda q, h: C + (L * q)[:, :1] * u + (L * q)[:, 1:] * v + h * n; m = len(L)
        X = [ring(.45, -.03), ring(.86, -.02), ring(1, -.004), ring(1, .002), ring(.93, .002)]; Fk = [[i * m + j, i * m + (j + 1) % m, (i + 1) * m + j] for i in range(4) for j in range(m)] + [[i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j] for i in range(4) for j in range(m)] + [[0, j + 1, j] for j in range(1, m - 1)]
        _bagian(out, 'spion', np.vstack(X), Fk, hitam); _bagian(out, 'spion', ring(.935, .0012), [[0, j, j + 1] for j in range(1, m - 1)], cermin); _pipa(out, 'spion', [(s * .205, 1.185, .335, .0075), (s * .215, 1.24, .338, .0065), (s * .262, 1.31, .352, .006), (*(C - .022 * n - .02 * u), .006)], hitam, 7)
    for p in out[i0:]: p['S'] = np.ones(len(p['V']), bool)
    return out

def halus(L, crease=50):
    """Smooth normals over every edge that bends less than `crease` degrees, and one corner for all corners that are alike: a file cut into many small pieces of picture gets smaller and loses its facets."""
    V, F = L['V'], L['F']; _, pv = np.unique(np.round(V / 0.0005).astype(np.int64), axis=0, return_inverse=True); pv = pv.ravel(); fn = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); u = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); at = [[] for _ in range(int(pv.max()) + 1)]
    for t, f in enumerate(pv[F]):
        for x in f: at[x].append(t)
    c = np.cos(np.radians(crease)); C = F.ravel(); N = np.zeros((len(C), 3))
    for i, x in enumerate(pv[F].ravel()): t = at[x]; m = u[t] @ u[i // 3] > c; N[i] = fn[t][m].sum(0) + fn[i // 3] * 1e-3
    N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); d = dict(V=V[C], N=N, UV=L['UV'][C], C=L['C'][C], RM=L['RM'][C], WH=L['WH'][C]); key = np.column_stack([pv[C], np.round(N * 24), np.round(d['UV'] * 1024), np.round(d['C'] * 32), np.round(d['RM'] * 10), np.round(d['WH'] * 100)]).astype(np.int64); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return {**{k: a[first] for k, a in d.items()}, 'F': inv.reshape(-1, 3)}

def rapat(L, h):
    """For files with more than a million triangles, before thin(): all corners of one piece inside a cube of h metres move to their middle, and triangles that shrink to a line or lie double go.
    Every corner keeps its own picture place, so seams stay closed."""
    V, F = L['V'], L['F']; _, c = np.unique(np.column_stack([np.floor(V / h).astype(np.int64), pieces(V, F), np.round(L['WH'][:, 1] * 1000).astype(np.int64)]), axis=0, return_inverse=True); c = c.ravel(); n = int(c.max()) + 1; m = np.zeros((n, 3)); np.add.at(m, c, V); m /= np.bincount(c, minlength=n)[:, None]
    f = np.sort(c[F], axis=1); ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]); first = np.zeros(len(F), bool); first[np.unique(f, axis=0, return_index=True)[1]] = True
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    _, isl = connected_components(coo_matrix((np.ones(len(F) * 2), (np.r_[F[:, 0], F[:, 1]], np.r_[F[:, 1], F[:, 2]])), shape=(len(V), len(V))), directed=False); _, one, c2 = np.unique(np.column_stack([c, isl]), axis=0, return_index=True, return_inverse=True)  # corners of one cube on the same piece of picture become one
    return sub({**{k: a[one] for k, a in L.items()}, 'V': m[c][one], 'F': c2.ravel()[F]}, ok & first)

def thin(L, want):
    """Fewer triangles by joining the two ends of an edge, cheapest edge first (quadric error, the corner stays on one of the two ends).
    Corners at the same place count as one, so seams of the picture and hard edges do not tear open; every triangle corner keeps its own picture place, colour and wheel data."""
    import heapq
    V, F = L['V'], L['F']; _, pv = np.unique(np.round(V / 0.0015).astype(np.int64), axis=0, return_inverse=True); pv = pv.ravel(); n = int(pv.max()) + 1; pos = np.zeros((n, 3)); pos[pv] = V
    tp = pv[F]; ok = (tp[:, 0] != tp[:, 1]) & (tp[:, 1] != tp[:, 2]) & (tp[:, 0] != tp[:, 2]); tp = tp[ok]; ta = F[ok].copy(); T = len(tp)
    if T <= want: return L
    e1, e2 = pos[tp[:, 1]] - pos[tp[:, 0]], pos[tp[:, 2]] - pos[tp[:, 0]]; nr = np.cross(e1, e2); ar = np.linalg.norm(nr, axis=1); nr /= np.maximum(ar, 1e-12)[:, None]; pl = np.column_stack([nr, -(nr * pos[tp[:, 0]]).sum(1)]); K = pl[:, :, None] * pl[:, None, :] * (ar * 0.5 + 1e-7)[:, None, None]
    Q = np.zeros((n, 4, 4));
    for i in range(3): np.add.at(Q, tp[:, i], K)
    E = np.vstack([tp[:, [0, 1]], tp[:, [1, 2]], tp[:, [2, 0]]]); Et = np.tile(np.arange(T), 3); Es = np.sort(E, axis=1); u, inv, cnt = np.unique(Es, axis=0, return_inverse=True, return_counts=True); inv = inv.ravel()
    for k in np.nonzero(cnt[inv] == 1)[0]:  # open edges: a wall through the edge keeps the outline of panes and plates
        a, b = E[k]; d = pos[b] - pos[a]; w = np.cross(d, nr[Et[k]]); l = np.linalg.norm(w)
        if l < 1e-12: continue
        w /= l; q = np.append(w, -w @ pos[a]); q = np.outer(q, q) * (d @ d) * 8; Q[a] += q; Q[b] += q
    wheel = np.zeros(n, bool); wheel[pv[L['WH'][:, 0] > 0]] = True; tp = tp.tolist(); ta = ta.tolist(); vt = [set() for _ in range(n)]
    for t, tri in enumerate(tp):
        for x in tri: vt[x].add(t)
    alive = [True] * T; stamp = [0] * n; P = pos.tolist(); heap = []
    def push(a, b):
        if wheel[a] != wheel[b]: return
        q = Q[a] + Q[b]; best = None
        for keep, rem in ((a, b), (b, a)):
            x, y, z = P[keep]; c = q[0, 0] * x * x + q[1, 1] * y * y + q[2, 2] * z * z + q[3, 3] + 2 * (q[0, 1] * x * y + q[0, 2] * x * z + q[1, 2] * y * z + q[0, 3] * x + q[1, 3] * y + q[2, 3] * z)
            if best is None or c < best[0]: best = (c, keep, rem)
        heapq.heappush(heap, (best[0], best[1], best[2], stamp[best[1]], stamp[best[2]]))
    for a, b in u.tolist(): push(a, b)
    def nrm(a, b, c): ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]; vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]; return (uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    left = T
    while left > want and heap:
        c, keep, rem, sk, sr = heapq.heappop(heap)
        if stamp[keep] != sk or stamp[rem] != sr: continue
        bad = False
        for t in vt[rem]:
            tri = tp[t]
            if keep in tri: continue
            n0 = nrm(P[tri[0]], P[tri[1]], P[tri[2]]); m = [keep if x == rem else x for x in tri]; n1 = nrm(P[m[0]], P[m[1]], P[m[2]]); d = n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2]
            if d < 0.15 * ((n0[0] ** 2 + n0[1] ** 2 + n0[2] ** 2) * (n1[0] ** 2 + n1[1] ** 2 + n1[2] ** 2)) ** 0.5: bad = True; break  # the triangle would turn over or shrink to a line
        if bad: continue
        amap = {}
        for t in list(vt[rem]):
            tri = tp[t]
            if keep in tri: amap[ta[t][tri.index(rem)]] = ta[t][tri.index(keep)]; alive[t] = False; left -= 1; [vt[x].discard(t) for x in tri]
        for t in vt[rem]: i = tp[t].index(rem); tp[t][i] = keep; ta[t][i] = amap.get(ta[t][i], ta[t][i]); vt[keep].add(t)
        vt[rem] = set(); Q[keep] += Q[rem]; stamp[keep] += 1; stamp[rem] += 1; near = set()
        for t in vt[keep]: near.update(tp[t])
        near.discard(keep)
        for x in near: push(keep, x)
    tp = np.array([t for t, k in zip(tp, alive) if k]); ta = np.array([t for t, k in zip(ta, alive) if k]); pair, f = np.unique(np.column_stack([tp.ravel(), ta.ravel()]), axis=0, return_inverse=True); f = f.reshape(-1, 3); Vn = pos[pair[:, 0]]; at = pair[:, 1]
    fn = np.cross(Vn[f[:, 1]] - Vn[f[:, 0]], Vn[f[:, 2]] - Vn[f[:, 0]]); N = np.zeros_like(Vn)
    for i in range(3): np.add.at(N, f[:, i], fn)
    N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12) * 0.6 + L['N'][at] * 0.4; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    return dict(V=Vn, N=N, UV=L['UV'][at], C=L['C'][at], RM=L['RM'][at], WH=L['WH'][at], F=f)

def save(name, levels, im, size, out=None):
    out = out or OUT
    chunks, views, accs, nodes, meshes = [], [], [], [], []; pos = 0
    def add(a, kind, target=None, mm=False):
        nonlocal pos; b = a.tobytes(); pad = (-len(b)) % 4; chunks.append(b + b'\0' * pad); v = dict(buffer=0, byteOffset=pos, byteLength=len(b))
        if target: v['target'] = target
        views.append(v); pos += len(b) + pad; ac = dict(bufferView=len(views) - 1, componentType={'float32': 5126, 'uint32': 5125, 'uint16': 5123}[a.dtype.name], count=len(a) if a.ndim > 1 else a.size, type=kind)
        if mm: ac['min'] = a.min(0).tolist(); ac['max'] = a.max(0).tolist()
        accs.append(ac); return len(accs) - 1
    for i, L in enumerate(levels):
        f32 = lambda a: np.ascontiguousarray(a, np.float32); idx = L['F'].astype(np.uint16 if len(L['V']) < 65536 else np.uint32).ravel()
        A = dict(POSITION=add(f32(L['V']), 'VEC3', 34962, True), NORMAL=add(f32(L['N']), 'VEC3', 34962), TEXCOORD_0=add(f32(L['UV']), 'VEC2', 34962), COLOR_0=add(f32(L['C']), 'VEC4', 34962), TEXCOORD_1=add(f32(L['RM']), 'VEC2', 34962), _WHEEL=add(f32(L['WH']), 'VEC2', 34962))
        meshes.append(dict(primitives=[dict(attributes=A, indices=add(idx, 'SCALAR', 34963), material=0)])); nodes.append(dict(name=f'L{i}', mesh=i))
    j = dict(asset=dict(version='2.0', generator='touring-fun tools/kendaraan.py'), scene=0, scenes=[dict(nodes=list(range(len(nodes))), extras=size)], nodes=nodes, meshes=meshes, materials=[dict(pbrMetallicRoughness=dict(metallicFactor=1, roughnessFactor=1))], accessors=accs, bufferViews=views, buffers=[dict(byteLength=pos)])
    js = json.dumps(j, separators=(',', ':')).encode(); js += b' ' * ((-len(js)) % 4); bn = b''.join(chunks)
    with open(os.path.join(out, name + '.glb'), 'wb') as f: f.write(struct.pack('<4sII', b'glTF', 2, 12 + 8 + len(js) + 8 + len(bn)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bn), b'BIN\0') + bn)
    if im: im.save(os.path.join(out, name + '.jpg'), quality=86, optimize=True)

def info(d):
    P, M = read(d); allv = np.vstack([p['V'] for p in P]); print('box', allv.min(0).round(3), allv.max(0).round(3), 'triangles', sum(len(p['F']) for p in P))
    for i, m in enumerate(M): print(' material', i, m['name'], [round(c, 2) for c in m['color']], os.path.basename(m['image'] or '-'), 'rough', round(m['rough'], 2), 'metal', round(m['metal'], 2), 'blend' if m['blend'] else '')
    for p in P: a, b = p['V'].min(0), p['V'].max(0); print(f"  {p['name'][-64:]:64s} mat {p['mat']} tris {len(p['F']):6d} from {a.round(2)} to {b.round(2)}")

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('names', nargs='*'); ap.add_argument('--info', help='folder in downloads/kendaraan: list its parts and materials'); a = ap.parse_args()
    if a.info: info(os.path.join(SRC, a.info)); sys.exit()
    for name in a.names or MODELS:
        files, im, size, tyres, lamps = build(MODELS[name], name)
        for n, levels in files.items(): save(n, levels, im if n == name else None, {**size, 'w': round(float(np.ptp(levels[0]['V'][:, 0])), 2)} if n != name else size)
        levels = files[name]; w = levels[0]['WH']
        print(f"{name}: {size} {lamps}  near {len(levels[0]['F'])}, far {len(levels[-1]['F'])} triangles, picture {im.size}, tyres (axle y, z, radius) {[tuple(round(float(v), 2) for v in t[:3]) for t in tyres]}, turning corners {int((w[:, 0] > 0).sum())}, tinted corners {int((levels[0]['C'][:, 3] < 0.5).sum())}, {os.path.getsize(os.path.join(OUT, name + '.glb')) // 1024} + {os.path.getsize(os.path.join(OUT, name + '.jpg')) // 1024} kB")
