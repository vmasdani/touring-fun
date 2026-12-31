# Paints over makers' names, badges and logos in the pictures of the models (jalan-desa/assets/models/*.jpg).
# The patches are kept in tools/merek/<picture name>.json, so that they can be put back after a builder or converter has written the picture anew.
#
#   python -P tools/hapus_merek.py                                  applies every table again (after a rebuild); a picture without a change is not rewritten
#   python -P tools/hapus_merek.py kisi p_cb125.jpg out.png [x0 y0 x1 y1]   the picture, or a part of it enlarged, with a grid and pixel numbers, to read the place of a patch
#   python -P tools/hapus_merek.py tambah p_cb125.jpg x0 y0 x1 y1 "maker's name on the tank"   adds a patch (x1, y1 not included), applies it, saves before and after to .work/tmp/merek/
#       --rata          the middle colour of the frame with its grain, in place of the smooth fill: when an edge cannot keep clear of a letter or a line
#       --warna r,g,b   one flat colour      --coba   only writes the before and after picture, changes nothing
#
# The fill continues the colours of the frame of pixels just outside the rectangle smoothly across it: right on plain paint, a blur on a pattern.
# So draw the rectangle tightly round the lettering, with its four edges on plain ground, and use several small ones in place of one that crosses a line.
# Each patch keeps a small copy of what was there (`cap`). When the place no longer looks like that copy nor like the fill (the picture was packed anew),
# the patch is skipped with a warning: look at the picture again and make the patch anew.
#
# Lettering that is modelled (faces with a colour of their own lying on a panel; the two sport bikes whose picture is plain white) cannot be painted over:
# a table tools/merek/<model>.glb.json gives such corners the colour of the panel instead, written by hand:
#   { "model": "p_r15.glb", "warna": [ { "kotak": [|x|0, y0, z0, |x|1, y1, z1], "dari": [r, g, b], "rmdari": [roughness, metalness] (optional), "jadi": [r, g, b], "rm": [roughness, metalness], "geser": [towards the middle, up, forward], "apa": "what was there" } ] }
# Every corner inside the box (metres, the mesh's own axes, both sides of the bike) whose colour is `dari` gets `jadi`, and `rm` in TEXCOORD_1 when given; the paint mark
# (alpha) stays. Faces that lie on a panel are lit differently from it and stay readable in the panel's colour: `geser` (metres) sinks them under the panel as well (on a bike coloured by its picture `jadi` is then only the mark that the corners are done: a grey). Find the place with `python -P tools/cat_motor.py --lihat <key> --pilih "dekat(r, g, b, .03) & kotak(...)"`. The plain run applies these tables too.
import io, json, os, sys
import numpy as np
from PIL import Image, ImageDraw

DIR = 'jalan-desa/assets/models/'; TAB = 'tools/merek/'; KERJA = '.work/tmp/merek/'


def isi(a, x0, y0, x1, y1, warna=None, rata=False):
    """the rectangle filled from its frame: a Coons patch of the four edges, then smoothed towards a harmonic fill"""
    H, W = a.shape[:2]; h, w = y1 - y0, x1 - x0
    if warna is not None: return np.broadcast_to(np.array(warna, float), (h, w, 3)).copy()
    if rata:  # the middle colour of the frame (two pixels wide), with the frame's own fine grain: for lettering whose rectangle cannot keep clear of every line
        ys, xs = np.mgrid[max(0, y0 - 2):min(H, y1 + 2), max(0, x0 - 2):min(W, x1 + 2)]; luar = (ys < y0) | (ys >= y1) | (xs < x0) | (xs >= x1); r = a[ys[luar], xs[luar]].astype(float); m = np.median(r, 0)
        d = r[np.abs(r - m).max(1) < 14] - m; g = np.random.default_rng(x0 * 7919 + y0); return m + (d[g.integers(0, len(d), (h, w))] if len(d) > 8 else 0)
    ring = lambda ys, xs: a[np.clip(ys, 0, H - 1), np.clip(xs, 0, W - 1)].astype(float)
    xs, ys = np.arange(x0, x1), np.arange(y0, y1)
    halus = lambda e: np.stack([np.convolve(np.pad(e[:, c], 3, mode='edge'), np.ones(7) / 7, mode='valid') for c in range(3)], 1)  # the edge, smoothed along itself against JPEG grain
    T, B = halus(ring(np.full(w, y0 - 1), xs)), halus(ring(np.full(w, y1), xs)); L, R = halus(ring(ys, np.full(h, x0 - 1))), halus(ring(ys, np.full(h, x1)))
    u = ((np.arange(w) + 1) / (w + 1))[None, :, None]; v = ((np.arange(h) + 1) / (h + 1))[:, None, None]
    c00, c10, c01, c11 = (T[0] + L[0]) / 2, (T[-1] + R[0]) / 2, (B[0] + L[-1]) / 2, (B[-1] + R[-1]) / 2
    f = (1 - v) * T[None] + v * B[None] + (1 - u) * L[:, None] + u * R[:, None] - ((1 - u) * (1 - v) * c00 + u * (1 - v) * c10 + (1 - u) * v * c01 + u * v * c11)
    g = np.zeros((h + 2, w + 2, 3)); g[1:-1, 1:-1] = f; g[0, 1:-1] = T; g[-1, 1:-1] = B; g[1:-1, 0] = L; g[1:-1, -1] = R; g[0, 0], g[0, -1], g[-1, 0], g[-1, -1] = c00, c10, c01, c11
    for _ in range(60): g[1:-1, 1:-1] = (g[:-2, 1:-1] + g[2:, 1:-1] + g[1:-1, :-2] + g[1:-1, 2:]) / 4
    return g[1:-1, 1:-1]


def tulis(a, nama, asal):
    """saves with the tables and the colour sampling the picture had, so that a patched picture does not grow"""
    from PIL import JpegImagePlugin
    try: Image.fromarray(a).save(DIR + nama, qtables=asal.quantization, subsampling=JpegImagePlugin.get_sampling(asal))
    except Exception: Image.fromarray(a).save(DIR + nama, quality=90)


def model(tp):
    """recolours the corners a table names in a model file, in place: nothing in the file moves"""
    import struct
    t = json.load(io.open(tp, encoding='utf-8')); p = DIR + t['model']; b = bytearray(open(p, 'rb').read()); L = struct.unpack_from('<I', b, 12)[0]; j = json.loads(bytes(b[20:20 + L]).decode('utf-8')); o = 20 + L + 8; n = 0
    T = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}; N = {'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
    def larik(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; assert not v.get('byteStride'), 'interleaved: not handled'
        return np.frombuffer(b, T[a['componentType']], a['count'] * N[a['type']], o + v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(a['count'], -1)
    for m in j['meshes']:
        for pr in m['primitives']:
            A = pr['attributes']
            if 'COLOR_0' not in A: continue
            P = larik(A['POSITION']); C = larik(A['COLOR_0']); R = larik(A['TEXCOORD_1']) if 'TEXCOORD_1' in A else None; s = 1 if C.dtype == np.float32 else np.iinfo(C.dtype).max; ax = np.abs(P[:, 0])
            for k in t['warna']:
                assert np.abs(np.array(k['jadi'], float) - np.array(k['dari'], float)).max() > 0.06, 'jadi must differ from dari: that is how a second run knows the corners are done'
                q = k['kotak']; pilih = (ax >= q[0]) & (ax <= q[3]) & (P[:, 1] >= q[1]) & (P[:, 1] <= q[4]) & (P[:, 2] >= q[2]) & (P[:, 2] <= q[5]) & (np.abs(C[:, :3] / s - np.array(k['dari'])).max(1) < 0.03)
                if 'rmdari' in k and R is not None: pilih &= np.abs(R - np.array(k['rmdari'])).max(1) < 0.03  # only corners with these surface values (chrome letters on a panel of the same colour)
                if not pilih.any(): continue
                C[pilih, :3] = np.round(np.array(k['jadi']) * s) if s > 1 else k['jadi']; n += int(pilih.sum())
                if R is not None and 'rm' in k: R[pilih] = k['rm']
                if 'geser' in k: g = k['geser']; P[pilih, 0] -= np.sign(P[pilih, 0]) * g[0]; P[pilih, 1] += g[1]; P[pilih, 2] += g[2]
    if n: open(p, 'wb').write(b); print(t['model'], n, 'corners recoloured')
    return n


def cap(a, x0, y0, x1, y1):
    """4 x 4 colours of the rectangle, as a list of 48 numbers"""
    k = np.asarray(Image.fromarray(a[y0:y1, x0:x1]).resize((4, 4), Image.BOX), float); return [int(round(v)) for v in k.ravel()]


def beda(p, q): return float(np.mean(np.abs(np.array(p, float) - np.array(q, float))))


def pasang(nama, simpan_juga=True):
    """applies the table of one picture; returns how many patches changed it"""
    tp = TAB + os.path.splitext(nama)[0] + '.json'
    if not os.path.exists(tp): return 0
    t = json.load(io.open(tp, encoding='utf-8')); asal = Image.open(DIR + nama); im = asal.convert('RGB'); a = np.array(im); n = 0
    if list(im.size) != t['ukuran']: print('SKIPPED', nama, 'has another size than when its patches were made:', im.size, t['ukuran']); return 0
    for k in t['tambal']:
        x0, y0, x1, y1 = k['kotak']; f = np.clip(isi(a, x0, y0, x1, y1, k.get('warna'), k.get('rata')), 0, 255).astype(np.uint8); kini = cap(a, x0, y0, x1, y1); b = a.copy(); b[y0:y1, x0:x1] = f; jadi = cap(b, x0, y0, x1, y1)
        dj, dl = beda(kini, jadi), beda(kini, k['cap'])  # how far the place is from the fill, and from what was there when the patch was made
        if dj < max(2.5, 0.5 * dl): continue  # already painted over (or as plain as the fill: nothing to do)
        if dl > 14: print('SKIPPED', nama, k['kotak'], 'the place has changed, look at the picture again:', k['apa']); continue
        a = b; n += 1
    if n and simpan_juga: tulis(a, nama, asal); print(nama, n, 'patches applied')
    return n


def simpan(tp, t):
    """the table, one patch a line"""
    J = lambda v: json.dumps(v, ensure_ascii=False); io.open(tp, 'w', encoding='utf-8', newline='\n').write('{ "gambar": %s, "ukuran": %s, "tambal": [\n%s\n] }\n' % (J(t['gambar']), J(t['ukuran']), ',\n'.join('  ' + J(k) for k in t['tambal'])))


def kisi(nama, out, kotak=None):
    im = Image.open(DIR + nama).convert('RGB'); W, H = im.size; x0, y0, x1, y1 = kotak or (0, 0, W, H); c = im.crop((x0, y0, x1, y1)); s = max(1, min(8, 1600 // max(x1 - x0, y1 - y0)))
    c = c.resize((c.width * s, c.height * s), Image.NEAREST if s > 2 else Image.LANCZOS); d = ImageDraw.Draw(c); langkah = next(g for g in (8, 16, 32, 64, 128, 256) if g * s >= 56)
    for x in range((x0 // langkah + 1) * langkah, x1, langkah): d.line([((x - x0) * s, 0), ((x - x0) * s, c.height)], fill=(0, 255, 255), width=1); d.text(((x - x0) * s + 2, 2), str(x), fill=(255, 255, 0))
    for y in range((y0 // langkah + 1) * langkah, y1, langkah): d.line([(0, (y - y0) * s), (c.width, (y - y0) * s)], fill=(0, 255, 255), width=1); d.text((2, (y - y0) * s + 2), str(y), fill=(255, 255, 0))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True); c.save(out); print(out, c.size, 'scale', s, 'grid', langkah)


def tambah(nama, x0, y0, x1, y1, apa, warna=None, coba=False, rata=False):
    asal = Image.open(DIR + nama); im = asal.convert('RGB'); a = np.array(im); W, H = im.size; assert 0 < x0 < x1 < W and 0 < y0 < y1 < H, 'the rectangle must lie inside the picture, one pixel from its edge at least'
    tp = TAB + os.path.splitext(nama)[0] + '.json'; t = json.load(io.open(tp, encoding='utf-8')) if os.path.exists(tp) else {'gambar': nama, 'ukuran': [W, H], 'tambal': []}
    k = {'kotak': [x0, y0, x1, y1], 'apa': apa, 'cap': cap(a, x0, y0, x1, y1)}
    if warna: k['warna'] = warna
    if rata: k['rata'] = True
    b = a.copy(); b[y0:y1, x0:x1] = np.clip(isi(a, x0, y0, x1, y1, warna, rata), 0, 255).astype(np.uint8)
    m = 40; X0, Y0, X1, Y1 = max(0, x0 - m), max(0, y0 - m), min(W, x1 + m), min(H, y1 + m); s = max(1, min(6, 700 // max(X1 - X0, Y1 - Y0)))
    dua = Image.new('RGB', ((X1 - X0) * s * 2 + 8, (Y1 - Y0) * s), (255, 0, 255))
    for i, g in enumerate((a, b)): dua.paste(Image.fromarray(g[Y0:Y1, X0:X1]).resize(((X1 - X0) * s, (Y1 - Y0) * s), Image.NEAREST), (i * ((X1 - X0) * s + 8), 0))
    os.makedirs(KERJA, exist_ok=True); out = KERJA + '%s_%d_%d%s.png' % (os.path.splitext(nama)[0], x0, y0, '_coba' if coba else ''); dua.save(out); print('before | after:', out)
    if coba: return
    t['tambal'].append(k); os.makedirs(TAB, exist_ok=True); simpan(tp, t)
    tulis(b, nama, asal); print(nama, 'patched', k['kotak'], apa)


if __name__ == '__main__':
    A = sys.argv[1:]
    if not A:
        for f in sorted(os.listdir(TAB)) if os.path.isdir(TAB) else []:
            if f.endswith('.glb.json'): model(TAB + f)
            elif f.endswith('.json'): pasang(json.load(io.open(TAB + f, encoding='utf-8'))['gambar'])
    elif A[0] == 'kisi': kisi(A[1], A[2], [int(v) for v in A[3:7]] if len(A) >= 7 else None)
    elif A[0] == 'tambah':
        w = None
        if '--warna' in A: i = A.index('--warna'); w = [int(v) for v in A[i + 1].split(',')]; del A[i:i + 2]
        coba = '--coba' in A; rata = '--rata' in A; A = [v for v in A if v not in ('--coba', '--rata')]; tambah(A[1], *[int(v) for v in A[2:6]], A[6], w, coba, rata)
    else: print(__doc__ or 'see the comment at the top of this file')
