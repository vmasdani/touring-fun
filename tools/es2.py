# Builds the Norton ES2 of 1953 (jalan-desa/assets/models/p_es2.glb and .jpg) after photographs. Every part is built here; only the building blocks come from tools/xsr.py.
#
#   python -P tools/es2.py  and then  python -P tools/cat_motor.py es2
#
# In metres, nose at +z, y = 0 at the road, +x the left side. The outlines in z and y were read off two studio photographs, square-on from the right and from the left, with a grid over them
# (427 pixels a metre from the wheelbase, axles at z = +-0.705). The camera stood about 5 m away at a height of 1.2 m, so what lies x beside the middle looks larger and lower than it is: f() takes that out.
# Widths come from slanted photographs of a 1955 bike with the same frame. No maker's name is on the bike.
# A finish is (r, g, b in linear light, roughness, metalness).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr
from xsr import _isi, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, cincin, garis, halus, out, PUTIH

BUSUR = np.zeros((34, 3))  # the middle line of the exhaust pipe, set by knalpot()
AD, AB = np.array([.322, .705]), np.array([.330, -.705])  # axles: y, z
CAT = (.50, .505, .49, .3, .35)  # the paint: the silver of the tank. Nothing else has this pair of roughness and metalness, tools/cat/es2.json asks for it
HITAM, BESI, GELAP, KARET, JOK, BAN = (.0085, .0085, .0095, .16, 0), (.014, .014, .015, .42, .1), (.004, .004, .004, .9, 0), (.017, .017, .017, .85, 0), (.017, .017, .018, .55, 0), (.026, .026, .026, .9, 0)
KROM, ALU, ALU2, BAJA, SIRIP, SIRIP2, MERAH, GARIS, KUNING = (.72, .72, .73, .10, 1), (.60, .60, .585, .24, .9), (.42, .42, .41, .42, .75), (.42, .42, .41, .3, .85), (.013, .013, .013, .55, .1), (.13, .13, .127, .42, .7), (.38, .010, .012, .16, 0), (.26, .018, .016, .4, 0), (.45, .36, .14, .4, .5)
CERMIN = (.42, .47, .52, .07, 1)
PANAS, SENYAP = (.72, .72, .73, .1001, 1), (.72, .72, .73, .1002, 1)  # chrome too, but of the exhaust: lapuk() finds it by its roughness
CHAIN, DIAL, AMP, KACA = (.02, .30, .68, .43), (0, .5, .3, .8), (.32, .5, .45, .63), (.5, .5, .8, .8)  # places in the picture: u0, v0, u1, v1

def f(P, x):  # points (z, y, ...) as read off the side photograph, for a part that lies x from the middle
    k = 1 - (abs(x) - .03) / 5; return [(p[0] * k, 1.2 - (1.2 - p[1]) * k, *p[2:]) for p in P]
def garis3(P, x): return [(x_, y, z) for (z, y), x_ in zip(f([p[:2] for p in P], x), [p[2] if len(p) > 2 else x for p in P])]
def baut(L, r, mat, h=.004):  # heads of bolts on the sides: (x, y, z), facing away from the middle
    for x, y, z in L: putar((x, y, z), (np.sign(x), 0, 0), [(-.002, r), (h, r * .88), (h, 1e-9)], mat, 5 if r < .007 else 6, 'baut')
def hadap(p, n):  # an open skin: its faces look along n
    T = p['V'][p['F']]; c = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); p['F'] = p['F'] if (c @ np.array(n, float)).sum() > 0 else p['F'][:, ::-1]; return p
def keluar(p, ax, s):  # an open ring round an axle: faces away from it (s > 0), toward it (s < 0) or to the side it lies on (s = 0)
    T = p['V'][p['F']]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); c = T.mean(1) - [0, *ax]; c[:, 0] = 0
    if ((n * c).sum() * s if s else (n[:, 0] * T[:, 0, 0]).sum()) < 0: p['F'] = p['F'][:, ::-1]
    return p
def jala(nama, R, mat, uv=None, tutup=False):  # an open skin over rows of points
    m, n = len(R), len(R[0]); w = n if tutup else n - 1; return _isi(nama, [p for r in R for p in r], [t for j in range(m - 1) for i in range(w) for a, c in [(j * n + i, j * n + (i + 1) % n)] for t in ([a, c, a + n], [c, c + n, a + n])], mat, uv)

# ---------- wear: smooth noise in space, the same for every corner at the same place ----------
def _acak(n): return np.random.default_rng(1953 + n)
def derau(P, s, k=0):  # 0..1, patches of about s metres
    g = _acak(k).random((24, 24, 24)); q = np.asarray(P, float) / s + 11.3; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t); S = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): S = S + g[(i[:, 0] + a) % 24, (i[:, 1] + b) % 24, (i[:, 2] + c) % 24] * np.abs(1 - a - t[:, 0]) * np.abs(1 - b - t[:, 1]) * np.abs(1 - c - t[:, 2])
    return S
def lembut(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# Worn areas of the picture, in pixels: x0, y0, x1, y1. On black paint the corner colour is TERANG times the paint and the picture holds the paint as a dark grey, so that dust and bare metal can be lighter than the paint.
TERANG, P_MESIN, P_HITAM, P_JOK, P_SAYAP, P_PIPA = 20, (764, 292, 1020, 508), (828, 520, 1020, 808), (334, 654, 498, 808), (4, 824, 1020, 914), (4, 934, 1020, 1018)
D_MESIN, D_HITAM = (-.34, .18, .70, .20), (.13, -.57, .66, .20)  # metres: z0, z1, y0, y1; the black one lies on its side, z runs down the picture
def di(K, u, v): return np.column_stack([K[0] + np.clip(u, 0, 1) * (K[2] - K[0]), K[1] + np.clip(v, 0, 1) * (K[3] - K[1])]) / 1024
hitam = lambda: (*(q * TERANG for q in HITAM[:3]), *HITAM[3:])
def pakai(p, uv, mat=None): p['UV'] = uv; p['mat'] = mat or p['mat']; return p
def tempat():  # which part looks at which worn area; no corner moves
    for p in out:
        V, n, m = p['V'], p['name'], p['mat']
        if p['roda'] is not None: continue
        if m in (ALU, ALU2) and n in ('karter', 'tutup_mesin', 'tutup_magnet', 'girboks', 'magnet', 'dinamo', 'kepala_silinder', 'karburator', 'engkol', 'tuas_gigi', 'pedal_rem'): z0, z1, y0, y1 = D_MESIN; pakai(p, di(P_MESIN, (V[:, 2] - z0) / (z1 - z0), (V[:, 1] - y0) / (y1 - y0)))
        elif m == HITAM and n in ('rantai_primer', 'tangki_oli', 'kotak_alat', 'pelat_mesin') and V[:, 2].min() > -.60: z0, z1, y0, y1 = D_HITAM; pakai(p, di(P_HITAM, (V[:, 1] - y1) / (y0 - y1), (V[:, 2] - z0) / (z1 - z0)), hitam())
        elif n == 'standar': pakai(p, di(P_SAYAP, (V[:, 2] + .65) / .32, .82 + .17 * (V[:, 1] - .15) / .09), hitam())
def karat(n=1024):  # the worn areas as one picture in linear light: grey = left as it is
    q = _acak(1); A = np.ones((n, n, 3))
    def awan(w, h, *S):  # clouds, one grid size after the other
        T = 0
        for i, (a, b) in enumerate(S): g = np.pad(q.random((max(2, h // b + 2), max(2, w // a + 2))), 1, 'edge'); T = T + np.asarray(Image.fromarray(g.astype(np.float32)).resize((w, h), Image.BICUBIC)) * .6 ** i
        return (T - T.min()) / (T.max() - T.min())
    def bintik(w, h, k, r0, r1, f):  # spots; f(x, y) = how likely, 0..1
        im = Image.new('L', (w * 3, h * 3)); d = ImageDraw.Draw(im)
        for _ in range(k):
            x, y, r, a, e = q.random() * w, q.random() * h, r0 + (r1 - r0) * q.random() ** 3, q.random() * 6.28, 1 + q.random()
            if q.random() < f(x / w, y / h): d.polygon([((x + r * (.6 + .4 * u) * e * np.cos(a + t)) * 3, (y + r * (.6 + .4 * u) * np.sin(a + t)) * 3) for t, u in zip(np.arange(6) * 1.047, q.random(6))], fill=int(130 + 125 * q.random()))
        return np.asarray(im.resize((w, h), Image.LANCZOS)) / 255.
    def isi(K, B, pad): x0, y0, x1, y1 = K; a, b, c, d = pad; A[max(0, y0 - b):y1 + d, x0 - a:x1 + c] = np.pad(B, ((min(b, y0), d), (a, c), (0, 0)), 'edge')
    def cat(w, h, debu, serpih, lumpur):  # black paint: a film of dust, chips down to the metal, spots of mud
        t = 1 / TERANG; c = np.full((h, w, 3), t) * (.85 + .4 * awan(w, h, (3, 3), (2, 2))[..., None]); c += debu[..., None] * np.array([.21, .165, .108]); c += (np.array([.62, .50, .36]) * .55 - c) * lumpur[..., None] * .55; pinggir = np.asarray(Image.fromarray((serpih * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) / 255.; c += (np.array([.30, .17, .10]) - c) * pinggir[..., None] * .5; return c + (np.array([1, .97, .90]) - c) * serpih[..., None] * .9
    # aluminium: uneven, grime round the covers and in the low parts, oil that ran down from the joints
    x0, y0, x1, y1 = P_MESIN; w, h = x1 - x0, y1 - y0; Y = np.linspace(0, 1, h)[:, None]; a = .97 - .30 * awan(w, h, (60, 40), (20, 14), (5, 5)) - .22 * lembut(.45, 1, Y); im = Image.new('L', (w, h)); d = ImageDraw.Draw(im); z0, z1, u0, u1 = D_MESIN; T = lambda z, y: ((z - z0) / (z1 - z0) * w, (y - u0) / (u1 - u0) * h)
    for p in out:
        if p['mat'] == ALU and p['name'] in ('tutup_mesin', 'tutup_magnet', 'girboks') and len(p['V']) % 3 == 0 and np.ptp(p['V'][:, 1]) > .09: m = len(p['V']) // 3; L = [T(z, y) for _, y, z in p['V'][:m]]; d.line(L + L[:2], fill=255, width=7)
        if p['name'] == 'baut' and p['V'][0, 0] < 0: x, y = T(*p['V'].mean(0)[[2, 1]]); d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=190)
    d.line([T(-.03, .431), T(.13, .431)], fill=255, width=4); g = np.asarray(im.filter(ImageFilter.GaussianBlur(2.2))) / 255.; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for _ in range(16): z, y, l = -.03 + .16 * q.random(), .43 - .02 * q.random(), .03 + .10 * q.random() ** 2; d.line([T(z, y), T(z + .004 * q.random(), y - l)], fill=int(90 + 110 * q.random()), width=int(2 + 2 * q.random()))
    o = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3))) / 255.; a = np.repeat((a * (1 - .62 * g))[..., None], 3, 2); a *= 1 - o[..., None] * np.array([.50, .58, .70]); a *= 1 - .3 * bintik(w, h, 420, .5, 1.6, lambda x, y: .3 + .7 * y)[..., None]; isi(P_MESIN, np.clip(a, .06, 1), (6, 6, 4, 2))
    # black covers and tanks beside the engine (v = down the bike's length, u = from top to bottom)
    x0, y0, x1, y1 = P_HITAM; w, h = x1 - x0, y1 - y0; U = np.linspace(0, 1, w)[None]; D = awan(w, h, (24, 40), (9, 9), (4, 4)); isi(P_HITAM, cat(w, h, (.25 + 1.0 * lembut(.45, 1, U)) * D ** 1.6, bintik(w, h, 130, .4, 1.4, lambda x, y: .15 + .4 * x), bintik(w, h, 700, .4, 1.5, lambda x, y: x ** 2)), (8, 8, 4, 16))
    # mudguards: v from the crown to the edge, u from the front end to the lower end behind; the stand uses the last rows
    x0, y0, x1, y1 = P_SAYAP; w, h = x1 - x0, y1 - y0; U, W = np.linspace(0, 1, w)[None], np.linspace(0, 1, h)[:, None]; D = awan(w, h, (90, 30), (24, 12), (6, 6)); tepi = lambda x, y: .006 + .5 * lembut(.86, .97, y) + .25 * lembut(.05, 0, x)
    isi(P_SAYAP, cat(w, h, D ** 1.4 * (.35 + .9 * lembut(.55, 1, U) + .35 * lembut(.5, 0, W)), bintik(w, h, 1500, .5, 2.4, tepi), bintik(w, h, 3800, .4, 1.7, lambda x, y: .03 + .75 * lembut(.6, 1, x) ** 2 * (.4 + .6 * y))), (4, 4, 4, 8))
    # leather cloth: grain, pale rubbing, a few creases across
    x0, y0, x1, y1 = P_JOK; w, h = x1 - x0, y1 - y0; a = .42 + .20 * (awan(w, h, (3, 3), (2, 2)) - .5) + .30 * awan(w, h, (30, 24), (10, 10)) ** 2; im = Image.new('L', (w, h)); d = ImageDraw.Draw(im)
    for _ in range(15): x, y, l = w * (.25 + .65 * q.random()), h * q.random(), h * (.10 + .2 * q.random()); d.line([(x + 3 * np.sin(t * 2 + x), y + l * (t - .5)) for t in np.linspace(0, 1, 7)], fill=int(90 + 120 * q.random()), width=1)
    c = np.asarray(im.filter(ImageFilter.GaussianBlur(.6))) / 255.; a = a * (1 - .55 * c) + .22 * np.roll(c, 1, 1); isi(P_JOK, np.repeat(np.clip(a, .1, 1)[..., None], 3, 2), (6, 8, 6, 6))
    # exhaust: v from below to the top, u along it; dull streaks, baked road dirt below
    x0, y0, x1, y1 = P_PIPA; w, h = x1 - x0, y1 - y0; W = np.linspace(1, 0, h)[:, None]; a = 1 - .30 * awan(w, h, (70, 14), (22, 8), (6, 4)) ** 1.5 - .30 * lembut(.45, 1, W) * awan(w, h, (30, 20), (8, 8)); s = bintik(w, h, 1500, .4, 1.8, lambda x, y: .06 + .8 * lembut(.45, 0, y)); a = a[..., None] * (1 - s[..., None] * np.array([.45, .55, .66])); isi(P_PIPA, a, (4, 8, 4, 6)); return A
def lapuk(L):  # the finish of every corner: colour, roughness, metalness. The paint of the tank stays as it is: the colour menu knows it by its finish
    V, N, C, RM = L['V'], L['N'], L['C'], L['RM']; y = V[:, 1]; putaran = L['WH'][:, 0] > 0; asal = np.column_stack([C[:, :3], RM]).copy(); ya = lambda *M: np.any([np.abs(asal - np.array(m)).max(1) < 1e-6 for m in M], 0); a, b, c = derau(V, .09, 2), derau(V, .025, 3), derau(V, .22, 4); DEBU = np.array([.115, .092, .062]); bawah = lembut(.50, .16, y) * ~putaran; atas = np.clip(N[:, 1], 0, 1) ** 2 * ~putaran
    def campur(m, t, w): t = (t[:, None] if np.ndim(t) else t); C[:, :3] = np.where(m[:, None], C[:, :3] * (1 - t) + np.array(w) * t, C[:, :3])
    def kasar(m, r, lo=0): RM[:, 0] = np.where(m, np.clip(RM[:, 0] + r, lo, .95), RM[:, 0])
    m = ya(hitam()); C[m, :3] *= (1 + 1.1 * bawah * a + .7 * atas * c)[m, None]; kasar(m, .10 + .34 * bawah * (.5 + a) + .13 * atas + .08 * b)
    m = ya(HITAM); campur(m, .50 * bawah * a + .16 * atas * c + .03, DEBU); kasar(m, .10 + .30 * bawah * (.5 + a) + .13 * atas + .08 * b); m = ya(BESI, KARET, (.028, .028, .029, .7, 0)); campur(m, .5 * bawah * a + .12 * atas, DEBU)
    lutut = ya((.028, .028, .029, .7, 0)); t = np.exp(-(((V[:, 2] + .03) / .055) ** 2 + ((y - .755) / .035) ** 2)); campur(lutut, .5 * t, (.075, .073, .070)); kasar(lutut, -.25 * t)
    m = ya((JOK[0] * 2.3, JOK[1] * 2.3, JOK[2] * 2.3, *JOK[3:])); t = np.exp(-((V[:, 2] + .36) / .13) ** 2) * lembut(.72, .80, y); C[m, :3] *= (1 + .75 * t + .25 * a)[m, None]; kasar(m, -.16 * t + .08 * (b - .5))
    # tyres: grey where they roll, brown dust on the walls; rims with a dirty edge, dull spokes and hubs
    r = np.hypot(V[:, 1] - np.where(V[:, 2] > 0, AD[0], AB[0]), V[:, 2] - np.where(V[:, 2] > 0, AD[1], AB[1])); R = np.where(V[:, 2] > 0, .322, .330); m = ya(BAN); t = lembut(.965, .985, r / R); campur(m, .85 * t, (.062, .058, .052)); campur(m, (1 - t) * (.15 + .40 * a), (.085, .068, .046))
    m = ya(KROM) & putaran; t = lembut(.244, .2505, r); campur(m, t * (.35 + .35 * a), (.20, .15, .10)); campur(m, .10 + .12 * b, (.40, .37, .32)); kasar(m, .06 + .28 * t); m = ya(HITAM, BESI, BAJA) & putaran; campur(m, .10 + .12 * a, DEBU); kasar(m, .15)
    # aluminium and steel: dull, bolts here and there with rust
    m = ya(ALU, ALU2); kasar(m, .05 + .16 * a + .14 * bawah); campur(m, .16 * bawah * b, (.16, .12, .08)); m = ya(BAJA) & ~putaran; t = lembut(.52, .72, derau(V, .05, 5)) * (.4 + .6 * bawah); campur(m, .65 * t, (.20, .095, .045)); kasar(m, .08 + .35 * t); RM[m, 1] *= (1 - .5 * t)[m]; m = ya(SIRIP); campur(m, .10 * a, (.16, .11, .07)); m = ya(SIRIP2); campur(m, .35 * a, (.05, .042, .034))
    m = ya(KROM) & ~putaran; kasar(m, .03 + .05 * b + .12 * bawah); campur(m, .05 + .08 * a + .14 * bawah * b, (.34, .29, .22))
    # exhaust: the heat colours of the pipe from the cylinder on, soot and dull chrome at the end of the silencer
    g = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(BUSUR, axis=0), axis=1))]); s = g[np.array([np.argmin(((BUSUR - v) ** 2).sum(1)) for v in V])] + (derau(V, .03, 6) - .5) * .05; w = np.array([[.0, .28, .22, .15], [.05, .44, .31, .13], [.11, .60, .41, .13], [.17, .46, .24, .18], [.23, .27, .19, .33], [.31, .20, .29, .52], [.41, .36, .46, .58], [.52, .64, .56, .38], [.64, .67, .58, .37], [.80, .69, .66, .58]])
    m = ya(PANAS); C[m, :3] = np.column_stack([np.interp(s, w[:, 0], w[:, i]) for i in (1, 2, 3)])[m]; kasar(m, .05 + .06 * b + .10 * bawah); m = ya(SENYAP); t = lembut(-.42, -.79, V[:, 2]); campur(m, .60 * t, (.30, .27, .23)); campur(m, .75 * lembut(-.755, -.787, V[:, 2]), (.05, .043, .036)); kasar(m, .08 + .26 * t + .08 * a); return L

# ---------- picture: white, with the treads, the chain, the two dials and the glass of the headlamp ----------
def gambar(n=1024):
    k = 2; N = n * k; im = Image.new('RGB', (N, N), (255, 255, 255)); d = ImageDraw.Draw(im); H = .12 * N; g = (52, 52, 52); d.rectangle((0, 0, N, .27 * N), fill=(232, 232, 232))
    for v in (.13, .29, .43, .57, .71, .87): d.line([(0, v * H), (N, v * H)], fill=g, width=int(.035 * H))  # front: ribs along the tyre, short cuts at the edge
    for i in range(24): x = i * N / 24; d.line([(x, 0), (x + N * .012, .13 * H)], fill=g, width=int(N * .006)); d.line([(x, H), (x + N * .012, .87 * H)], fill=g, width=int(N * .006))
    o = .14 * N; [d.line([(0, o + v * H), (N, o + v * H)], fill=g, width=int(.05 * H)) for v in (.2, .4, .6, .8)]
    for i in range(12):  # rear: blocks in five rows
        x = i * N / 12
        for a, b, q in ((0, .2, 0), (.2, .4, .5), (.4, .6, 0), (.6, .8, .5), (.8, 1, 0)): X = x + q * N / 12; d.line([(X, o + a * H), (X + N * .010 * (1 if q else -1), o + b * H)], fill=g, width=int(N * .016))
    u0, v0, u1, v1 = CHAIN; X = lambda i: (u0 + (u1 - u0) * i / 16) * N
    for a, b, atas in ((.30, .36, 0), (.37, .43, 1)):
        a, b = a * N, b * N; d.rectangle((X(0) - 20, a, X(16) + 20, b), fill=(20, 20, 20)); m, h = (a + b) / 2, (b - a) / 2
        for i in range(-1, 17):
            if atas: [d.rectangle((X(i) + 6, m + h * (e - .1), X(i + 1) - 6, m + h * (e + .1)), fill=(215, 215, 215)) for e in ((-.75, .75) if i % 2 else (-.45, .45))]; d.rectangle((X(i) - 14, m - h * .4, X(i) + 14, m + h * .4), fill=(150, 150, 150)); continue
            d.rectangle((X(i), m - h * .55, X(i + 1), m + h * .55), fill=(235, 235, 235) if i % 2 else (140, 140, 140))
        for i in range(0, 17): e = 0 if atas else h * .8; atas or (d.ellipse((X(i) - e, m - e, X(i) + e, m + e), fill=(225, 225, 225)), d.ellipse((X(i) - e * .4, m - e * .4, X(i) + e * .4, m + e * .4), fill=(90, 90, 90)))
    def muka(B, sk, teks, r0, jarum, besar):  # a black dial with white marks: sk = angles of the marks (0 = up, clockwise), teks = {angle: word}
        c, r = np.array([(B[0] + B[2]) / 2, (B[1] + B[3]) / 2]) * N, (B[2] - B[0]) / 2 * N; T = lambda a, q: tuple(c + r * q * np.array([np.sin(np.radians(a)), -np.cos(np.radians(a))])); d.rectangle((*(c - r), *(c + r)), fill=(14, 14, 15))
        for i, a in enumerate(sk): d.line([T(a, .94), T(a, .84 if i % 2 else .78)], fill=(235, 235, 228), width=int(r * (.012 if i % 2 else .022)))
        for a, w in teks.items(): x, y = T(a, r0); ft = ImageFont.load_default(int(r * besar)); b = d.textbbox((0, 0), w, font=ft); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), w, font=ft, fill=(240, 240, 232), stroke_width=1, stroke_fill=(240, 240, 232))
        d.line([T(jarum + 180, .18), T(jarum, .74)], fill=(226, 190, 96), width=int(r * .035)); d.ellipse((*(c - r * .06), *(c + r * .06)), fill=(200, 168, 90)); return c, r
    a = lambda v: 215 + v * 1.61; c, r = muka(DIAL, [a(v) for v in range(0, 181, 10)], {a(v): str(v) for v in range(20, 181, 20)}, .62, a(0), .17); d.rectangle((*(c + [-.27 * r, -.42 * r]), *(c + [.27 * r, -.26 * r])), fill=(225, 225, 218)); ft = ImageFont.load_default(int(r * .15)); [d.text((c[0] + (-.245 + i * .105) * r, c[1] - .425 * r), q, font=ft, fill=(15, 15, 15)) for i, q in enumerate('01953')]
    muka(AMP, [-60, -40, -20, 0, 20, 40, 60], {-60: '8', 0: '0', 60: '8'}, .56, 0, .26)
    x0, y0, x1, y1 = (int(q * N) for q in KACA); d.rectangle((x0, y0, x1, y1), fill=(205, 208, 205))
    for i in range(34): x = x0 + (x1 - x0) * (i + .5) / 34; d.line([(x, y0), (x, y1)], fill=(236, 238, 234) if i % 2 else (168, 172, 170), width=6)
    m, r = np.array([(x0 + x1) / 2, (y0 + y1) / 2]), (x1 - x0) / 2; d.rectangle((*(m - [.42 * r, .12 * r]), *(m + [.42 * r, .30 * r])), fill=(222, 224, 218)); [d.line([(m[0] + e * r, m[1] - .12 * r), (m[0] + e * r, m[1] + .30 * r)], fill=(180, 184, 180), width=5) for e in np.linspace(-.42, .42, 8)]
    d.ellipse((*(m - .13 * r), *(m + .13 * r)), fill=(250, 248, 235), outline=(120, 122, 120), width=6); im = im.resize((n, n), Image.LANCZOS); A = karat(n); s = np.where(A <= .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055); return Image.fromarray(np.round(np.asarray(im) * np.clip(s, 0, 1)).astype(np.uint8))

# ---------- wheels: chrome rims, forty spokes, drum brakes ----------
def ban(ax, R, w, v0, nama, n):  # n: how often the tread goes round
    y, z = ax; k = 40; r0 = .2465; H = R - r0; ling = lambda L, m, s: keluar(jala(nama, [[[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in L] for t in np.arange(k + 1) * 2 * np.pi / k], m), ax, s)
    for s in (1, -1): ling([(x * s, r) for x, r in [(.0325, r0), (.0345, r0 + .004), (w * .93, r0 + H * .28), (w, r0 + H * .52), (w * .95, r0 + H * .74)]], BAN, 0)
    tap = [(a * w, r0 + H * b) for a, b in ((-.95, .74), (-.62, .93), (0, 1), (.62, .93), (.95, .74))]; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]; per = k // n
    for i in range(n): keluar(jala(nama, [[[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap] for t in (i * per + np.arange(per + 1)) * 2 * np.pi / k], BAN, [[.002 + .996 * q / per, v0 + .004 + .112 * c] for q in range(per + 1) for c in s_]), ax, 1)
    ling([(-.0325, r0), (-.0325, .2515), (-.0275, .2480), (-.0260, .2380), (-.014, .2325), (0, .2300), (.014, .2325), (.0260, .2380), (.0275, .2480), (.0325, .2515), (.0325, r0)], KROM, -1)
def jari(ax, kiri, kanan, nama='jari', sudut=0):  # kiri, kanan: (x of the flange, its radius, how many degrees a spoke runs on from hub to rim)
    q = lambda x, r, a: np.array([x, ax[0] + r * np.sin(a), ax[1] + r * np.cos(a)])
    for j, (x, r, e) in enumerate((kiri, kanan)):
        for i in range(20):
            a = np.radians(sudut + i * 18 + j * 9); s = 1 if i % 2 else -1; A, B = q(x + s * .002, r, a - np.radians(e) * s * .8), q(np.sign(x) * .006, .2335, a + np.radians(4.5) * s * .5); d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); c = lambda P, r_: [P + r_ * (u * np.cos(b) + v * np.sin(b)) for b in (0, 2.0944, 4.1888)]
            _isi(nama, c(A, .0017) + c(B, .0017), [[0, 1, 3], [1, 4, 3], [1, 2, 4], [2, 5, 4], [2, 0, 5], [0, 3, 5]], KROM); _isi(nama, c(B - d * .013, .0031) + c(B, .0031), [[0, 1, 3], [1, 4, 3], [1, 2, 4], [2, 5, 4], [2, 0, 5], [0, 3, 5]], BAJA)
def roda():
    i0 = len(out); ban(AD, .322, .0425, 0, 'roda_depan', 8); jari(AD, (.030, .103, 26), (-.030, .103, 26), sudut=3); c = (0, *AD); P = lambda *a, **k: putar(c, *a, **k)
    P((1, 0, 0), [(-.034, .1055), (-.030, .1085), (-.022, .1085), (-.020, .1015), (.022, .1015), (.024, .1085), (.032, .1085), (.035, .1055), (.0365, .075), (.041, .072), (.041, .058), (.046, .034), (.060, .030), (.062, 1e-9)], HITAM, 28, 'tromol')
    for s, m in ((1, BAJA), (-1, HITAM)): baut([(s * .034, AD[0] + .1 * np.sin(a), AD[1] + .1 * np.cos(a)) for a in np.arange(8) * np.pi / 4 + .3], .0045, m, .003)
    for p in out[i0:]: p['roda'] = AD
    i0 = len(out); ban(AB, .330, .046, .14, 'roda_belakang', 8); jari(AB, (.036, .088, 26), (-.036, .046, 52), sudut=6); c = (0, *AB)
    P((1, 0, 0), [(-.054, 1e-9), (-.054, .026), (-.040, .030), (-.039, .052), (-.034, .052), (-.030, .034), (.010, .032), (.024, .060), (.030, .092), (.040, .094), (.044, .090), (.058, .090), (.0585, .080)], BESI, 24, 'tromol'); gir()
    for p in out[i0:]: p['roda'] = AB
    # what stands still on the axles: brake plate at the front right, black plate at the rear left
    putar((0, *AD), (-1, 0, 0), [(.0325, .1035), (.041, .1035), (.044, .101), (.0465, .078), (.052, .074), (.054, .045), (.062, .038), (.066, .020), (.066, 1e-9)], ALU, 28, 'piring_rem'); kulit([[(-.054 - .004 * j, AD[0] + r * np.sin(np.radians(a)), AD[1] + r * np.cos(np.radians(a))) for a, r in ((-68, .094 - .004 * j), (-52, .094 - .004 * j), (-30, .064), (-40, .026), (-80, .026), (-90, .064))] for j in (0, 1)], ALU, 'piring_rem')
    putar((0, *AB), (1, 0, 0), [(.056, .0885), (.064, .0885), (.066, .086), (.068, .05), (.074, .046), (.078, .02), (.078, 1e-9)], HITAM, 24, 'piring_rem')
def gir():  # rear sprocket with its teeth
    n = 43; x = .0835; q = lambda i, r, e: [x + e, AB[0] + r * np.sin(i * np.pi / n), AB[1] + r * np.cos(i * np.pi / n)]; V = [v for i in range(2 * n) for v in (q(i, (.1015, .108)[i % 2], .003), q(i, (.1015, .108)[i % 2], -.003), q(i, .085, .003), q(i, .085, -.003))]
    _isi('gir', V, [t for i in range(2 * n) for a, b in [(i * 4, (i + 1) % (2 * n) * 4)] for t in ([a, b, a + 1], [b, b + 1, a + 1], [a, a + 2, b], [b, a + 2, b + 2], [a + 1, b + 1, a + 3], [b + 1, b + 3, a + 3])], (.09, .085, .08, .5, .6))
def rantai():
    g0, g1, c1 = .104, .038, (.325, -.235); t = np.linspace(-np.pi / 2, np.pi / 2, 17); P = [(AB[0] + g0 * np.sin(q), AB[1] - g0 * np.cos(q)) for q in t] + [(c1[0] + g1 * np.sin(q), c1[1] + g1 * np.cos(q)) for q in t[::-2]]; P = np.array(P); P = np.vstack([np.linspace(P[k], P[(k + 1) % len(P)], 2 + int(np.hypot(*(P[(k + 1) % len(P)] - P[k])) / .06))[:-1] for k in range(len(P))] + [P[:1]]); d = np.gradient(P, axis=0); d[0] = d[-1] = d[0] + d[-1]; d /= np.linalg.norm(d, axis=1)[:, None]  # a band along the two sprockets, its links are in the picture
    V, F, U = [], [], []; q = np.column_stack([-d[:, 1], d[:, 0]]) * .0075; j = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / .03175; pot = lambda w: CHAIN[0] + (CHAIN[2] - CHAIN[0]) * w; a, b = .0905, .0765
    for i in range(len(P) - 1):
        l = (j[i + 1] - j[i]) / 8; u0 = (j[i] / 8) % 1; u0 = u0 if u0 + l <= 1 else 1 - l
        for (xa, sa), (xb, sb), v0, v1 in (((a, 1), (a, -1), .305, .355), ((b, 1), (b, -1), .305, .355), ((a, 1), (b, 1), .375, .425), ((a, -1), (b, -1), .375, .425)): o = len(V); V += [[xx, *(P[k] + q[k] * ss)] for k, xx, ss in ((i, xa, sa), (i, xb, sb), (i + 1, xb, sb), (i + 1, xa, sa))]; U += [[pot(u0), v0], [pot(u0), v1], [pot(u0 + l), v1], [pot(u0 + l), v0]]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V = np.array(V); F = np.array(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.repeat(np.arange(len(P) - 1), 8); c = T.mean(1) - np.column_stack([np.full(len(k), (a + b) / 2), (P[k] + P[k + 1]) / 2]); F[(n * c).sum(1) < 0] = F[(n * c).sum(1) < 0][:, ::-1]; out.append(dict(name='rantai', V=V, F=F, mat=(.26, .235, .19, .45, .6), UV=np.array(U), roda=None))

# ---------- mudguards ----------
def spatbor(ax, S, nama):  # S: degrees round the axle from the front over the top, radius of the crown, depth of the sides, half width
    R = []
    for a, r, d, w in S:
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); L = [(-w, r - d), (-w, r - max(.036, .6 * d) if d > .04 else r - d * .8), (-.93 * w, r - min(.022, .55 * d)), (-.72 * w, r - .009), (-.4 * w, r - .002), (0, r)]; L += [(-x, q) for x, q in L[-2::-1]]; R.append([(x, ax[0] + q * s, ax[1] + q * c) for x, q in L + [(x * (1 - .0035 / w), q - .0035) for x, q in L[::-1] if abs(abs(x) - .93 * w) > 1e-6 and abs(abs(x) - .4 * w) > 1e-6 and x]])
    v = [1, .8, .6, .42, .25, 0, .25, .42, .6, .8, 1]; v += [1] * (len(R[0]) - len(v)); u = [(q[0] - S[0][0]) / (S[-1][0] - S[0][0]) for q in S]; return kulit(R, hitam(), nama, di(P_SAYAP, np.append(np.repeat(u, len(v)), [0, 1]), np.append(np.tile(v, len(u)), [0, 0])))
def tabel(T, A): T = np.array(T, float); return [(a, *(np.interp(a, T[:, 0], T[:, i]) for i in range(1, T.shape[1]))) for a in A]
def sayap():
    spatbor(AD, tabel([(46.5, .398, .010, .050), (50, .396, .030, .060), (57, .392, .056, .066), (70, .383, .066, .067), (83, .378, .068, .067), (98, .371, .064, .067), (114, .3665, .058, .066), (134, .3655, .058, .065), (152, .363, .056, .065), (175, .361, .054, .065), (192, .363, .054, .062), (207, .372, .048, .050), (214, .3745, .030, .036), (217, .3745, .014, .026)], [46.5, 49, 53, 60, 69, 79, 90, 102, 114, 126, 138, 150, 162, 174, 185, 195, 203, 209, 214, 217]), 'spatbor')
    spatbor(AB, tabel([(8, .355, .095, .072), (25, .362, .098, .075), (45, .385, .085, .076), (70, .405, .078, .077), (90, .415, .075, .077), (110, .425, .076, .077), (135, .432, .078, .076), (152, .428, .076, .074), (163, .420, .066, .070), (170, .412, .045, .058), (174, .407, .02, .045)], [8, 16, 25, 35, 45, 55, 65, 75, 85, 95, 105, 115, 125, 135, 144, 152, 159, 165, 170, 174]), 'spatbor_belakang')
    for s in (1, -1):  # stays of the front mudguard: one up to the front, one back round behind it
        pipa([(s * x, y, z, r) for x, y, z, r in ((.108, .335, .727, .0055), (.106, .345, .735, .0065), (.076, .570, .868, .0060), (.069, .592, .880, .0055))], HITAM, 6, 'penyangga'); pipa([(s * x, y, z, .0060) for x, y, z in ((.108, .312, .690), (.106, .310, .680), (.080, .200, .385), (.076, .188, .350), (.060, .180, .332), (0, .180, .330))], HITAM, 6, 'penyangga'); baut([(s * .066, .609, .888)], .0085, BAJA); baut([(s * .112, .335, .728), (s * .112, .312, .688)], .008, BAJA, .006)
        pipa(np.column_stack([kurva([(s * .098, y, z) for z, y in ((-.630, .672), (-.700, .669), (-.790, .660), (-.858, .641), (-.905, .614))], 3), np.full(13, .0085)]), KROM, 8, 'pegangan'); pipa([(s * .098, .622, -.892, .010), (s * .097, .590, -.945, .010)], BAJA, 8, 'pegangan'); baut([(s * .106, .672, -.620), (s * .106, .600, -.930)], .0095, BAJA, .006)
    # tail: housing of the lamp, red glass, plate
    kulit([[(x, y, z) for x, y in bulat([(-w, b), (w, b), (w * .9, a), (-w * .9, a)], .012, 3)] for z, a, b, w in ((-.985, .632, .575, .030), (-1.04, .645, .585, .036), (-1.098, .655, .592, .040))], HITAM, 'lampu_belakang'); kulit([[(x, y, z) for x, y in bulat([(-w, b), (w, b), (w, a), (-w, a)], .014, 3)] for z, a, b, w in ((-1.096, .657, .600, .041), (-1.120, .655, .602, .040), (-1.130, .648, .609, .034))], MERAH, 'lampu_belakang')
    k = .08; V = lambda x, y: (x, y, -1.094 - k * (.6 - y)); L = bulat([(-.088, .590), (.088, .590), (.088, .430), (.060, .405), (-.060, .405), (-.088, .430)], .018, 3); kulit([[np.add(V(*p), (0, 0, e)) for p in L] for e in (0, .005)], HITAM, 'pelat')
    lempeng([(-1.00, .60), (-1.095, .60), (-1.098, .50), (-1.06, .50)], -.03, .03, HITAM, .002, 'pelat')

# ---------- fork, handlebar, lamp, instruments ----------
GZ = lambda y: .4815 - .565 * (y - .7)
def depan():
    for s in (1, -1):
        L = lambda y, r: (s * .093, y, GZ(y), r)
        pipa([L(.977, .027), L(.972, .031), L(.645, .031), L(.640, .029)], HITAM, 16, 'garpu'); pipa([L(.65, .0225), L(.525, .0225), L(.520, .0235), L(.512, .0235), L(.500, .0195), L(.37, .0180), L(.335, .0175), L(.306, .0165)], ALU, 12, 'garpu')
        putar((s * .093, *AD), (s, 0, 0), [(-.020, .0215), (.016, .0215), (.019, .0185), (.019, .0135), (.030, .0125), (.031, 1e-9)], ALU, 14, 'as'); putar((s * .102, .985, GZ(.985)), (0, .908, -.419), [(-.012, .018), (.010, .018), (.013, .016), (.013, 1e-9)], KROM, 6, 'baut')
        # bracket of the headlamp
        lempeng(bulat(f([(.375, .925), (.400, .919), (.430, .927), (.470, .929), (.510, .925), (.535, .913), (.540, .898), (.528, .886), (.500, .882), (.470, .868), (.452, .842), (.440, .800), (.410, .800)], .1), .008), s * .101, s * .108, HITAM, .002, 'braket'); baut([(s * .108, .906, .526)], .011, BAJA, .007)
    pipa([(-.09, *AD, .009), (.09, *AD, .009)], BAJA, 8, 'as')
    for y, d in ((.952, .055), (.752, .058)): kulit([[(x, y + e, GZ(y) + z - .565 * e) for x, z in bulat([(-.125, .02, .022), (-.125, -.03, .022), (-.045, -d - .035, .02), (.045, -d - .035, .02), (.125, -.03, .022), (.125, .02, .022), (.05, .03, .02), (-.05, .03, .02)])] for e in (-.014, .014)], HITAM, 'segitiga')
    pipa([(0, .955, GZ(.955) - .062, .027), (0, .74, GZ(.74) - .062, .029)], HITAM, 14, 'kepala')
    # headlamp: black shell, small pilot lamp below, chrome rim, fluted glass
    o = np.array([0, .915, 0]); ax = np.array([0, -.03, 1.]); lamp = lambda P, m, sg=26: putar(o, ax, P, m, sg, 'lampu')
    lamp([(.440, 1e-9), (.443, .022), (.452, .044), (.470, .063), (.495, .079), (.525, .089), (.556, .0915)], HITAM); lamp([(.553, .0905), (.558, .0955), (.578, .0955), (.590, .0925), (.596, .0875), (.594, .0845)], KROM); n = 26; R = []; U = []; m = np.array([(KACA[0] + KACA[2]) / 2, (KACA[1] + KACA[3]) / 2])
    for h, r in ((.5935, .0855), (.599, .066), (.6035, .040), (.6055, 1e-4)): R.append([(r * np.cos(a), .915 - .03 * h + r * np.sin(a), h) for a in np.arange(n) * 2 * np.pi / n]); U += [(m[0] + .149 * r / .0855 * np.cos(a), m[1] - .149 * r / .0855 * np.sin(a)) for a in np.arange(n) * 2 * np.pi / n]
    hadap(jala('lampu', R, (.60, .62, .60, .12, .25), U, True), (0, 0, 1)); kulit([[(w * np.cos(a), c + h * np.sin(a), z) for a in np.arange(14) * 2 * np.pi / 14] for z, w, h, c in ((.470, .020, .012, .842), (.490, .038, .026, .832), (.530, .042, .031, .826), (.548, .038, .026, .828), (.552, .024, .016, .830))], HITAM, 'lampu')
    q = np.array([0, .984, .488]); a = np.array([0, .86, -.51]); putar(q, a, [(-.03, .03), (-.004, .0295), (0, .0265)], HITAM, 20, 'jam'); jam(q, a, .0245, AMP)
    # panel on the fork with the speedometer; the knob of the steering damper behind it
    nn = np.array([0, .908, -.419]); T = lambda x, t, h=0: np.array([x, .985 + .419 * t, .325 + .908 * t]) + nn * h; K = bulat([(-.122, .012, .022), (-.122, -.020, .022), (-.050, -.088, .02), (.050, -.088, .02), (.122, -.020, .022), (.122, .012, .022), (.052, .072, .03), (0, .115, .05), (-.052, .072, .03)], .02, 4); kulit([[T(x, t, h) for x, t in K] for h in (-.006, 0)], HITAM, 'panel')
    putar(T(0, .062, -.045), nn, [(0, 1e-9), (0, .036), (.040, .0405)], HITAM, 24, 'jam'); jam(T(0, .062, .010), nn, .0405, DIAL, .014); putar(T(0, -.052), nn, [(-.03, .022), (0, .034), (.014, .035), (.018, .031), (.019, 1e-9)], KARET, 22, 'peredam')
    # handlebar: from below the panel forward and up, back to the grips
    P = [(-.365, 1.013, .184), (-.30, 1.004, .212), (-.235, .996, .238), (-.185, .982, .262), (-.140, .952, .294), (-.100, .926, .322), (-.055, .914, .334), (0, .912, .336)]; P += [(-x, y, z) for x, y, z in P[-2::-1]]; pipa([(*p, .0112) for p in kurva(P, 3)], KROM, 8, 'stang')
    for s in (1, -1):
        g = lambda t, r, e=0: (s * (.235 + .128 * t), .996 + .0165 * t + e, .238 - .052 * t, r); pipa([g(-.02, .0125), g(0, .0200), g(.03, .0205), g(.05, .0165), g(.90, .0165), g(.93, .0195), g(1.0, .0195), g(1.02, .015)], KARET, 11, 'gagang')
        putar((s * .205, .989, .252), (s, .13, -.4), [(-.012, .0165), (.014, .0165), (.016, .013)], KROM, 12, 'dudukan'); kotak((s * .205, .987, .274), (.022, .016, .030), 0, KROM, .004, 'dudukan')
        kulit([[(s * x + u * .2, y + v, z + u) for u, v in ((-w, 0), (0, .0042), (w, 0), (0, -.0042))] for x, y, z, w in ((.195, .985, .285, .010), (.222, .985, .283, .012), (.262, .978, .274, .009), (.310, .966, .262, .009), (.355, .951, .240, .010), (.380, .944, .226, .009), (.390, .943, .219, .004))], KROM, 'tuas')
        putar((s * .165, .976, .276), (0, 1, -.15), [(-.004, .012), (.008, .0185), (.013, .0185), (.017, .009), (.018, 1e-9)], KROM, 16, 'tuas'); pipa([(s * .165, .990, .274, .003), (s * .198, 1.008, .266, .0026), (s * .212, 1.040, .262, .0024), (s * .213, 1.046, .262, .0052), (s * .213, 1.055, .262, .0045)], KROM, 6, 'tuas')
        selang([(s * .200, .986, .288), (s * .165, .975, .312), (s * .130, .945, .330), (s * .060, .860, .345), (s * .040, .790, .345)], .0038, KARET); selang([(s * .165, .974, .270), (s * .115, .945, .315), (s * .050, .905, .296), (s * .040, .880, .27)], .003, KARET)
    selang([(-.055, .80, .40), (-.050, .68, .468), (-.060, .58, .52), (-.078, .47, .600), (-.082, .39, .640)], .0036, KARET); selang([(.055, .79, .39), (.052, .70, .45), (.030, .55, .365), (.020, .40, .295), (.03, .30, .235)], .0042, KARET)
    putar((0, .748, .405), (0, -.25, 1), [(-.045, .001), (-.044, .026), (-.02, .034), (.006, .036), (.012, .030), (.013, 1e-9)], BESI, 14, 'klakson')
def spion():  # round chrome mirrors on thin stalks, clamped to the handlebar inside the levers; turned so that the rider's eyes see straight back in the glass
    mata = np.array([0, 1.55, -.20])
    for s in (1, -1):
        c = np.array([s * .335, 1.165, .262]); n = (mata - c) / np.linalg.norm(mata - c) + np.array([0, 0, -1.]); n /= np.linalg.norm(n); m = lambda P, mat, k=18: putar(c, n, P, mat, k, 'spion')
        m([(-.024, 1e-9), (-.022, .020), (-.014, .038), (-.003, .049), (.003, .051), (.004, .0475)], KROM); m([(.0032, .0478), (.0034, 1e-9)], CERMIN)
        pipa([(*p, .0040) for p in kurva([(s * .148, .958, .289), (s * .160, 1.020, .306), (s * .205, 1.088, .310), (s * .272, 1.135, .296), c - n * .021], 2)], KROM, 6, 'spion'); putar((s * .148, .956, .289), (s * .75, .5, -.42), [(-.011, .011), (-.010, .0165), (.010, .0165), (.011, .011)], KROM, 10, 'spion')
def jam(o, n, r, B, naik=0):  # a dial: chrome ring and the face from the picture
    n = np.array(n, float) / np.linalg.norm(n); putar(o, n, [(naik - .010, r + .0015), (naik, r + .0030), (naik + .003, r + .0015), (naik + .0015, r - .0025)], KROM, 24, 'jam'); u = np.array([-1., 0, 0]); v = np.cross(n, u); v = v if v[2] > 0 else -v; q = r - .002; a = np.arange(24) * 2 * np.pi / 24; V = [o + n * (naik + .0014) + q * (u * np.sin(b) + v * np.cos(b)) for b in a] + [o + n * (naik + .0014)]; c = ((B[0] + B[2]) / 2, (B[1] + B[3]) / 2); h = (B[2] - B[0]) / 2 * .985
    hadap(_isi('jam', V, [[i, (i + 1) % 24, 24] for i in range(24)], (.9, .9, .9, .6, 0), [(c[0] + h * np.sin(b), c[1] - h * np.cos(b)) for b in a] + [c]), n)

# ---------- tank and seat ----------
ATAS = garis([(-.188, .735), (-.184, .757), (-.176, .776), (-.15, .797), (-.1, .823), (-.05, .846), (0, .868), (.05, .886), (.1, .899), (.15, .906), (.2, .907), (.25, .902), (.28, .892), (.30, .877), (.314, .855), (.324, .82), (.328, .785)])
BAWAH = garis([(-.188, .722), (-.180, .702), (-.165, .694), (-.1, .691), (0, .687), (.1, .685), (.2, .688), (.25, .694), (.28, .703), (.30, .716), (.314, .735), (.324, .757), (.328, .775)])
LEBAR = garis([(-.188, .045), (-.182, .066), (-.17, .084), (-.15, .099), (-.1, .121), (-.05, .136), (0, .145), (.05, .150), (.1, .152), (.15, .151), (.2, .145), (.25, .131), (.28, .114), (.30, .096), (.314, .076), (.324, .048), (.328, .02)]); PA, PB = 2.25, 2.9
def lumat(g, z): d = min(.02, z + .188, .328 - z); return np.mean([g(z + q) for q in np.linspace(-d, d, 9)], 0)
def E(z): t, b = lumat(ATAS, z), lumat(BAWAH, z); return t, b, b + .40 * (t - b), lumat(LEBAR, z)
def muka(z, y, s=1, o=0):  # the point of the skin of the tank at z and y, o in front of it
    def X(z, y): t, b, c, w = E(z); q, p = ((y - c) / (t - c), PA) if y > c else ((c - y) / (c - b), PB); return w * max(1 - min(q, .9999) ** p, 0) ** (1 / p)
    x = X(z, y); n = np.array([1, -(X(z, y + .002) - X(z, y - .002)) / .004, -(X(z + .002, y) - X(z - .002, y)) / .004]); n /= np.linalg.norm(n); return np.array([s * (x + n[0] * o), y + n[1] * o, z + n[2] * o])
def tempel(P, s, L, mat, nama='tangki'):  # a panel on the side of the tank: rings (scale, height above the skin) of the outline
    c = np.mean(P, 0); R = [[muka(*(c + (np.array(p) - c) * k), s, o) for p in P] for k, o in L]; return hadap(jala(nama, R, mat, None, True), (s, 0, 0))
def tangki():
    n = 32; zz = np.concatenate([[-.1875, -.185, -.180, -.172, -.160], np.linspace(-.142, .265, 16), [.278, .290, .301, .310, .318, .324, .3275]]); R = []; a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a)
    for z in zz: t, b, c, w = E(z); R.append(np.column_stack([w * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / PA), np.abs(cs) ** (2 / PB)), np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / PA), c - (c - b) * np.abs(sn) ** (2 / PB)), np.full(n, z)]))
    kulit(R, KROM, 'tangki'); K = lambda o, *k: [(q, o) for q in k or (1, .8, .58, .35, .001)]
    pan = bulat(f([(.112, .822, .006), (.165, .8235, .03), (.225, .824, .05), (.272, .808, .05), (.292, .770, .05), (.283, .728, .05), (.250, .708, .05), (.190, .704, .03), (.098, .701, .006), (.120, .738, .04), (.130, .768, .04), (.126, .797, .04)], .148), .03, 3)
    lutut = bulat(f([(-.127, .742, .02), (-.105, .771, .04), (-.055, .797, .05), (.005, .811, .05), (.055, .808, .04), (.088, .782, .035), (.088, .745, .04), (.066, .702, .04), (.025, .680, .04), (-.045, .683, .05), (-.100, .700, .04), (-.124, .720, .02)], .148), .03, 3)
    for s in (1, -1):
        tempel(ciut(pan, -.0115), s, K(.0011, 1, .84), HITAM); tempel(pan, s, K(.0019), CAT); A, B = ciut(pan, .0035), ciut(pan, .0062); hadap(jala('tangki', [[muka(*p, s, .0025) for p in Q] for Q in (A, B)], GARIS, None, True), (s, 0, 0))
        tempel(lutut, s, [(1.03, .0005), (1.025, .0065), (.985, .0085), (.955, .007)], KARET, 'lutut'); tempel(lutut, s, [(.957, .0068), (.945, .0115), (.92, .0135), (.68, .0146), (.34, .015), (.001, .015)], (.028, .028, .029, .7, 0), 'lutut')
        for z, y in f([(-.083, .734), (.035, .764)], .148): p = muka(z, y, s, .0145); putar(p, (s, 0, 0), [(-.002, .0062), (.003, .0055), (.004, 1e-9)], KROM, 10, 'baut')
    # the silver top between two lines
    tepi = garis([(-.175, .770), (-.15, .789), (-.12, .803), (-.087, .8145), (-.04, .831), (.005, .845), (.05, .8555), (.1, .8655), (.15, .8735), (.2, .8805), (.25, .888), (.285, .8915)]); zs = np.concatenate([[-.158, -.15, -.14], np.linspace(-.12, .245, 16), [.259, .273]])
    def titik(z, x, o): t, b, c, w = E(z); q = min(abs(x) / w, .9999); y = c + (t - c) * (1 - q ** PA) ** (1 / PA); return muka(z, y, 1 if x >= 0 else -1, o) if abs(x) > .02 else np.array([x, y + o, z])
    xb = lambda z, d: abs(muka(z, min(max(tepi(z), E(z)[2] + .004), E(z)[0] - .0015) - d)[0])
    hadap(jala('tangki', [[titik(z, q * xb(z, 0), .0019) for q in np.linspace(-1, 1, 11)] for z in zs], CAT), (0, 1, 0))
    for s in (1, -1): hadap(jala('tangki', [[titik(z, s * (xb(z, -.001) + (xb(z, .0075) - xb(z, -.001)) * q), .0012) for q in (0, 1)] for z in zs], HITAM), (s * .3, 1, 0)); hadap(jala('tangki', [[titik(z, s * max(xb(z, 0) - d, .001), .0026) for d in (.0032, .0062)] for z in zs], GARIS), (0, 1, 0))
    n = np.array([0, 1, -.12]); putar((-.028, ATAS(.14) - .002, .140), n, [(-.004, .036), (.004, .036), (.008, .033), (.009, .029), (.014, .029), (.017, .026), (.0175, 1e-9)], KROM, 20, 'tutup_tangki'); pipa([(-.028, .917, .14, .006), (-.028, .932, .138, .006)], KROM, 8, 'tutup_tangki'); pipa([(-.048, .927, .139, .004), (-.008, .930, .137, .004)], KROM, 6, 'tutup_tangki')
def jok():
    top = garis([(-.828, .795), (-.822, .822), (-.80, .838), (-.75, .8455), (-.70, .847), (-.65, .849), (-.60, .854), (-.55, .857), (-.50, .851), (-.45, .836), (-.40, .821), (-.35, .812), (-.30, .808), (-.25, .807), (-.21, .802), (-.192, .792), (-.183, .776)]); bot = garis([(z, y) for z, y in f([(-.828, .762), (-.82, .752), (-.80, .746), (-.70, .743), (-.645, .745), (-.60, .731), (-.55, .710), (-.50, .686), (-.46, .673), (-.42, .671), (-.38, .680), (-.30, .705), (-.22, .727), (-.195, .744), (-.183, .755)], .12)])
    wid = garis([(-.828, .066), (-.82, .088), (-.80, .106), (-.75, .121), (-.65, .129), (-.55, .131), (-.45, .131), (-.35, .124), (-.27, .111), (-.22, .096), (-.195, .080), (-.183, .062)]); zz = np.concatenate([[-.826, -.822, -.814, -.804], np.linspace(-.79, -.215, 20), [-.203, -.193, -.187, -.184]]); a = np.radians([-168, -90, -12, 3, 14, 26, 40, 58, 78, 102, 122, 140, 154, 166, 177]); R = []; h = lambda g, z: np.mean([g(z + q) for q in np.linspace(-1, 1, 7) * min(.018, z + .828, -.183 - z)], 0)
    def titik(z, sn, cs): t, b, w = h(top, z), h(bot, z), h(wid, z); c = b + .35 * (t - b); return np.column_stack([w * np.sign(cs) * np.abs(cs) ** (2 / 3.1) * np.where(sn < 0, 1 + sn * .02, 1), np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** .35), np.full(len(sn), z)])
    for z in zz: R.append(titik(z, np.sin(a), np.cos(a)))
    kulit(R, (*(q * 2.3 for q in JOK[:3]), *JOK[3:]), 'jok', di(P_JOK, np.append(np.repeat((zz + .828) / .645, len(a)), [0, 1]), np.append(np.tile((np.arange(len(a)) - 1.) / (len(a) - 2), len(zz)), [.5, .5]))); C = lambda z, d: np.array([h(wid, z) + d, h(bot, z), z])
    P = [C(z, -.001) for z in np.concatenate([[-.824, -.816, -.80], np.linspace(-.77, -.21, 13), [-.195, -.186]])]; M = np.array([-1, 1, 1]); [pipa([(*(p * m), .0036) for p in P], (.16, .16, .16, .45, .3), 4, 'pelipit') for m in (np.ones(3), M)]
    def kulitnya(z, y): t, b, w = h(top, z), h(bot, z), h(wid, z); c = b + .35 * (t - b); q = min((y - c) / (t - c), .985) if y > c else 0; return w * (1 - q ** 2.7) ** (1 / 3.1)
    L = [(kulitnya(z, y) + .0012, y, z) for z, y in kurva([(-.640, .752), (-.648, .775), (-.664, .797), (-.690, .8115), (-.73, .8175), (-.77, .8195), (-.804, .8200)], 3)]; L += [(kulitnya(-.814, .8195) + .0005, .8195, -.8140), (kulitnya(-.819, .8185) - .004, .8190, -.8195), (.055, .8195, -.8235), (0, .8200, -.8240)]; L += [(-x, y, z) for x, y, z in L[-2::-1]]; pipa([(*p, .0036) for p in L], (.40, .022, .024, .5, 0), 5, 'pelipit_merah')
    lempeng(bulat([(-.80, .752), (-.60, .748), (-.58, .722), (-.80, .720)], .01), -.09, .09, GELAP, .003, 'dasar_jok')

# ---------- frame, swinging arm, shock absorbers, tool box, oil tank, battery ----------
def rangka():
    pipa([(0, .90, .305, .018), (0, .80, .345, .021), (0, .69, .322, .0175), (0, .55, .275, .0175), (0, .40, .232, .0175), (0, .27, .200, .0175), (0, .232, .178, .0175)], HITAM, 10, 'rangka'); pipa([(0, .86, .32, .019), (0, .80, .15, .019), (0, .735, -.17, .016), (0, .70, -.30, .016)], HITAM, 8, 'rangka'); kotak((0, .232, .165), (.10, .034, .045), 0, HITAM, .006, 'rangka')
    pipa([(0, .70, -.29, .016), (0, .52, -.325, .016), (0, .32, -.352, .016)], HITAM, 8, 'rangka')
    for s in (1, -1):
        pipa([(s * .042, .235, .17, .013), (s * .055, .214, .13, .013), (s * .065, .210, .05, .013), (s * .065, .212, -.28, .013), (s * .072, .235, -.345, .013), (s * .080, .335, -.365, .014)], HITAM, 8, 'rangka'); pipa([(s * .015, .735, -.165, .0125), (s * .070, .705, -.27, .0125), (s * .098, .682, -.38, .0125), (s * .100, .678, -.62, .0125)], HITAM, 8, 'rangka'); pipa([(s * .100, .675, -.608, .0135), (s * .098, .59, -.575, .0135), (s * .092, .345, -.400, .0135), (s * .088, .24, -.345, .0135)], HITAM, 8, 'rangka')
        lempeng(bulat(f([(-.41, .345), (-.37, .365), (-.31, .355), (-.30, .32), (-.33, .28), (-.36, .235), (-.40, .24)], .1), .012), s * .086, s * .098, HITAM, .003, 'rangka'); baut([(s * .098, .338, -.338), (s * .098, .328, -.435)], .012, BAJA, .007)
        # swinging arm: tube, plate for the axle; shock absorber
        pipa([(s * .070, .332, -.365, .021), (s * .082, .334, -.43, .0175), (s * .108, .332, -.55, .0165), (s * .112, .331, -.665, .0165)], HITAM, 8, 'lengan'); lempeng(bulat([(-.63, .312), (-.63, .352), (-.665, .372), (-.70, .372), (-.70, .350), (-.755, .347), (-.762, .33), (-.755, .312)], .008), s * .104, s * .112, HITAM, .002, 'lengan'); pipa([(s * .112, .352, -.685, .0065), (s * .112, .334, -.752, .0045)], BAJA, 6, 'lengan')
        putar((s * .112, *AB), (s, 0, 0), [(0, .020), (.010, .020), (.012, .0175), (.024, .0175), (.027, .014), (.027, 1e-9)], ALU if s < 0 else BAJA, 16, 'mur')
        q = lambda y, r: (s * .124, y, -.618 - (.665 - y) * .185, r); pipa([q(.672, .016), q(.660, .027), q(.655, .0275), q(.535, .0275), q(.530, .025)], HITAM, 12, 'peredam_kejut'); pipa([q(.533, .0215), q(.448, .0215), q(.445, .019)], KROM, 12, 'peredam_kejut'); pipa([q(.448, .014), q(.385, .014), q(.352, .012)], HITAM, 8, 'peredam_kejut'); baut([(s * .13, .356, -.676)], .010, BAJA, .010); kotak((s * .112, .672, -.62), (.030, .022, .03), 0, HITAM, .003)
    pipa([(-.12, *AB, .009), (.12, *AB, .009)], BAJA, 8, 'as'); pipa([(-.085, .332, -.365, .022), (.085, .332, -.365, .022)], HITAM, 8, 'lengan')
    # left: battery with its two clips, tool box; right: oil tank
    lempeng(bulat(f([(-.187, .598), (-.302, .594), (-.300, .452), (-.185, .456)], .11), .006), .025, .115, BESI, .004, 'aki'); [lempeng(f([(a, .601), (a - .027, .600), (a - .027, .452), (a, .453)], .11), .11, .1185, BESI, .002, 'aki') for a in (-.205, -.262)]; [kotak((.119, y, z), (.004, .003, .026), 0, KROM, .0008) for z in (-.200, -.283) for y in (.556, .546)]; kotak((.07, .604, -.24), (.05, .016, .09), 0, BESI); selang([(.07, .61, -.21), (.06, .64, -.19), (.03, .66, -.17), (.02, .70, -.17)], .004, KARET); selang([(.07, .61, -.27), (.08, .632, -.29), (.05, .65, -.31), (.03, .67, -.33)], .004, KARET); kotak((.08, .605, -.262), (.014, .012, .014), 0, BAJA, .002)
    P = bulat(f([(-.342, .628, .02), (-.360, .646, .02), (-.500, .645, .02), (-.538, .628, .03), (-.556, .592, .04), (-.551, .553, .03), (-.500, .470, .03), (-.375, .432, .02), (-.348, .448, .02)], .12), .02, 3); lempeng(P, .030, .120, HITAM, .010, 'kotak_alat'); putar((.119, .614, -.520), (1, 0, 0), [(0, .010), (.006, .010), (.009, .008), (.009, 1e-9)], KROM, 12, 'kotak_alat'); pipa([(.128, .614, -.520, .0032), (.130, .600, -.492, .0032)], KROM, 6, 'kotak_alat'); lempeng(f([(-.350, .652), (-.352, .647), (-.500, .646), (-.498, .651)], .12), .04, .118, HITAM, .001, 'kotak_alat')
    O = [(-.346, .560, .03), (-.340, .590, .03), (-.312, .606, .02), (-.252, .604, .02), (-.224, .588, .03), (-.206, .550, .03), (-.199, .500, .03), (-.206, .452, .03), (-.232, .428, .02), (-.285, .428, .02), (-.325, .438, .03), (-.343, .470, .03)]; O = bulat(f(O, .11), .03, 2); kulit([[(-x, y, z) for z, y in ciut(O, d)] for x, d in ((.020, .010), (.026, 0), (.098, 0), (.110, .004), (.118, .012), (.122, .026))], HITAM, 'tangki_oli')
    putar((-.075, .614, -.292), (0, 1, -.1), [(-.012, .022), (.004, .022), (.006, .0275), (.012, .0275), (.018, .024), (.020, .012), (.020, 1e-9)], KROM, 16, 'tangki_oli'); [baut([(-.092, y, z)], .008, m, .008) for z, y, m in ((-.282, .422, KUNING), (-.258, .421, BAJA), (-.232, .420, BAJA), (-.21, .395, BAJA))]
    lempeng(bulat([(-.33, .43), (-.19, .43), (-.16, .40), (-.16, .36), (-.35, .34)], .01), -.085, -.06, HITAM, .003, 'dudukan')
    for a in (0, .016): L = kurva([(-.094, .438 + a * .5, -.198 + a), (-.096, .418, -.165 + a), (-.090, .39, -.128 + a), (-.070, .365, -.100 + a)], 3); pipa([(*p, .0065) for p in L], KARET, 6, 'selang_oli'); [putar(L[i], L[i + 1] - L[i], [(-.006, .009), (.008, .009)], BAJA, 8, 'selang_oli') for i in (1, 5, 7)]
    # chain guard; centre stand, folded back
    lempeng(bulat(f([(-.36, .445), (-.50, .449), (-.65, .456), (-.735, .455, .03), (-.785, .437, .03), (-.835, .398, .03), (-.878, .350, .004), (-.845, .362, .02), (-.800, .392, .03), (-.755, .420, .03), (-.700, .425, .03), (-.640, .395, .03), (-.600, .352, .02), (-.40, .345), (-.355, .38)], .1), .012, 3), .064, .102, HITAM, .004, 'tutup_rantai'); baut([(.102, .386, -.375), (.102, .390, -.60)], .007, BAJA)
    pipa([(-.085, .222, -.355, .013), (.085, .222, -.355, .013)], HITAM, 8, 'standar')
    for s in (1, -1): pipa([(s * .070, .222, -.355, .0125), (s * .066, .200, -.41, .010), (s * .058, .168, -.60, .009), (s * .078, .162, -.625, .009)], HITAM, 7, 'standar')

# ---------- engine: a tall single with open pushrod tubes ----------
def mesin():
    c = (.300, .055); Z = lambda r, a, b, n: [(c[1] + r * np.sin(q), c[0] + r * np.cos(q)) for q in np.radians(np.linspace(a, b, n))]
    # crankcase: the round of the flywheels with a neck for the cylinder; engine plates, magneto and dynamo behind
    lempeng(np.array(Z(.107, 32, 328, 24) + [(-.020, .432), (.120, .432)]), -.052, .052, ALU2, .008, 'karter'); lempeng(np.array(Z(.090, 0, 342, 20)), -.066, .066, ALU2, .010, 'karter'); lempeng(bulat([(-.026, .420), (.128, .420), (.122, .440), (-.018, .440)], .004), -.060, .060, ALU, .003, 'karter'); lempeng(bulat([(-.06, .37), (.02, .37), (.02, .215), (-.05, .215)], .02), -.045, .045, ALU2, .006, 'karter')
    for s in (1, -1): lempeng(bulat([(.105, .428), (.222, .428), (.232, .405), (.205, .262), (.150, .232), (.120, .26), (.155, .33)], .008), s * .026, s * .032, HITAM, .001, 'pelat_mesin'); baut([(s * .032, .410, .150), (s * .032, .410, .212), (s * .032, .342, .180), (s * .032, .262, .165)], .0105, BAJA, .010); baut([(s * .060, .43, .118), (s * .060, .43, -.012)], .008, BAJA)
    lempeng(bulat([(-.32, .43), (-.10, .40), (-.045, .37), (-.05, .24), (-.33, .24)], .012), -.040, .044, HITAM, .004, 'pelat_mesin')
    # timing cover on the right, the long cover of the magneto chain over it
    T = bulat(f([(.020, .380), (.100, .378), (.122, .356), (.123, .334), (.097, .296), (.085, .258), (.070, .240), (.030, .240), (.014, .258), (.010, .300)], .09), .012, 4); lempeng(T, -.060, -.094, ALU, .004, 'tutup_mesin', False); baut([(-.0935, y, z) for z, y in f([(.046, .371), (.094, .370), (.116, .338), (.088, .297), (.079, .249), (.019, .250), (.006, .299)], .09)], .0052, BAJA, .003)
    M = bulat(f([(-.128, .475, .03), (-.085, .490, .04), (-.050, .468, .03), (.044, .364, .025), (.052, .328, .025), (.030, .300, .02), (.004, .278, .02), (-.030, .318, .03), (-.126, .415, .035)], .1), .03, 4); lempeng(M, -.055, -.113, ALU, .010, 'tutup_magnet', False); baut([(-.112, y, z) for z, y in f([(-.115, .453), (.004, .290), (-.032, .372)], .11)], .0055, BAJA, .003); kulit([[(-.112 - .003 * j, y, z) for z, y in bulat(f([(-.098 + d, .456 - d), (-.080 + d, .456 - d), (.028 - d, .345 + d), (.024 - d, .330 + d)], .11), .006, 2)] for j, d in ((0, 0), (1, .004))], ALU, 'tutup_magnet')
    putar((0, .521, -.083), (-1, 0, 0), [(-.066, 1e-9), (-.066, .038), (-.058, .046), (-.005, .047), (.030, .047), (.040, .044), (.058, .044), (.062, .038), (.063, 1e-9)], BESI, 18, 'magnet'); putar((-.061, .521, -.083), (-1, 0, 0), [(0, .043), (.004, .042), (.008, .034), (.012, .014), (.016, .012), (.016, 1e-9)], ALU2, 16, 'magnet'); baut([(-.063, .507, -.115), (-.063, .507, -.052), (-.063, .557, -.083)], .006, BAJA); lempeng(bulat(f([(-.105, .505), (-.082, .530), (-.060, .505), (-.045, .455), (-.125, .455)], .08), .012), -.055, -.079, ALU2, .004, 'magnet', False)
    putar((.0, .452, -.098), (1, 0, 0), [(-.05, .034), (.050, .034), (.054, .028)], BESI, 16, 'dinamo'); putar((.054, .452, -.098), (1, 0, 0), [(0, .027), (.006, .026), (.007, 1e-9)], ALU2, 18, 'dinamo')
    # cylinder and head: fins, black iron below, bright above
    fin = lambda y, w, l, h, m, q=.055: kulit([[(x, y + e, q + z) for x, z in cincin(w - d, l - d, 18, 3.0)] for e, d in ((-h, .0012), (h, .0012))], m, 'sirip'); pipa([(0, .435, .055, .050), (0, .685, .055, .050)], SIRIP, 20, 'silinder'); kotak((0, .461, .055), (.104, .055, .108), 0, SIRIP, .008, 'silinder')
    for i in range(10): t = i / 9; fin(.492 + .0088 * i, .060 + .022 * t ** .8, .063 + .031 * t ** .8, .0016, SIRIP)
    for i in range(8): fin(.583 + .0092 * i, .086, .097, .0018, SIRIP2)
    lempeng(bulat([(-.038, .650), (.148, .650), (.142, .688), (-.030, .690)], .008), -.062, .062, ALU2, .006, 'kepala_silinder'); [kotak((0, .674, .055 + e), (.10, .035, .040), 0, ALU2, .006, 'kepala_silinder') for e in (-.055, .055)]; kotak((-.072, .680, .050), (.034, .016, .070), 0, ALU, .006, 'kepala_silinder')
    for z0, z1 in ((.031, .023), (.069, .081)): pipa([(-.090, .672, z0, .0080), (-.076, .442, z1, .0080)], KROM, 10, 'batang_dorong'); [putar((x, y, z), (.06, 1, 0), [(-.005, .0115), (.007, .0115), (.009, .0085)], ALU, 9, 'batang_dorong') for x, y, z in ((-.0762, .444, z1), (-.0895, .664, z0))]; pipa([(-.062, .436, z1, .010), (-.076, .438, z1, .010)], ALU, 8)
    for s in (1, -1): pipa([(s * .048, .43, .105, .0035), (s * .048, .50, .105, .0035)], BAJA, 5, 'baut'); pipa([(s * .048, .43, .005, .0035), (s * .048, .50, .005, .0035)], BAJA, 5, 'baut')
    # spark plug on the left with its lead, carburettor behind
    putar((.070, .632, .052), (1, .15, 0), [(0, .010), (.012, .010), (.014, .013), (.022, .013), (.024, .008), (.040, .008), (.042, .005), (.043, 1e-9)], KARET, 10, 'busi'); selang([(.112, .638, .052), (.118, .610, .042), (.100, .560, .0), (.075, .538, -.045), (.062, .535, -.07)], .0038, KARET, 4, 3)
    pipa([(-.012, .628, -.030, .020), (-.010, .626, -.050, .0175), (-.010, .625, -.118, .0165)], ALU2, 10, 'karburator'); putar((-.010, .626, -.052), (0, 0, -1), [(0, .027), (.007, .027), (.007, .017)], ALU2, 10, 'karburator'); pipa([(-.010, .680, -.137, .0125), (-.010, .672, -.137, .0165), (-.010, .600, -.140, .0165), (-.010, .592, -.140, .012), (-.010, .570, -.140, .010)], ALU2, 10, 'karburator'); putar((-.010, .626, -.140), (0, 0, -1), [(0, .018), (.018, .019), (.030, .0255), (.034, .0265), (.032, .023), (.018, .017), (.016, 1e-9)], ALU, 18, 'karburator'); pipa([(-.045, .618, -.128, .010), (-.045, .612, -.128, .0165), (-.045, .562, -.130, .0165), (-.045, .555, -.130, .010)], ALU2, 10, 'karburator'); selang([(-.045, .690, -.085), (-.048, .650, -.086), (-.055, .600, -.098), (-.050, .570, -.115)], .0048, (.02, .02, .02, .5, 0), 6, 3); pipa([(-.045, .700, -.082, .006), (-.045, .660, -.082, .006)], KUNING, 7, 'keran'); pipa([(-.045, .690, -.09, .004), (-.045, .690, -.065, .004)], KUNING, 6, 'keran')
    # gearbox: black shell, polished end cover with the kick starter and the gear lever
    lempeng(bulat([(-.295, .365), (-.20, .385), (-.10, .360), (-.085, .29), (-.13, .245), (-.29, .25)], .025, 4), -.082, .040, BESI, .008, 'girboks'); G = bulat(f([(-.300, .318), (-.288, .346, .03), (-.255, .366, .04), (-.200, .374, .05), (-.140, .362, .04), (-.105, .340, .03), (-.092, .312, .03), (-.112, .283, .03), (-.155, .264, .04), (-.215, .259, .04), (-.270, .272, .04), (-.296, .295, .03)], .1), .03, 3); lempeng(G, -.075, -.112, ALU, .010, 'girboks', False); z, y = f([(-.243, .312)], .11)[0]; putar((-.111, y, z), (-1, 0, 0), [(0, .037), (.005, .034), (.007, .028), (.007, 1e-9)], ALU, 20, 'girboks'); z, y = f([(-.158, .322)], .11)[0]; putar((-.111, y, z), (-1, 0, 0), [(0, .024), (.008, .021), (.018, .016), (.018, 1e-9)], ALU, 16, 'girboks'); baut([(-.111, y, z) for z, y in f([(-.262, .354), (-.196, .363), (-.127, .349), (-.112, .300), (-.262, .285), (-.17, .272)], .11)], .0055, BAJA, .004)
    e = lambda P, x: garis3([p[:2] + (x_,) for p, x_ in zip(P, x)], .12); L = e([(-.158, .322), (-.130, .315), (-.080, .292), (-.030, .270)], (-.126, -.130, -.134, -.136)); pipa([(*p, r) for p, r in zip(L, (.0085, .0075, .0065, .0065))], ALU, 8, 'tuas_gigi'); pipa([(-.126, *L[-1][1:], .0085), (-.130, *L[-1][1:], .011), (-.170, *L[-1][1:], .011), (-.174, *L[-1][1:], .007)], KARET, 8, 'tuas_gigi')
    L = e([(-.240, .243), (-.258, .283), (-.285, .335), (-.300, .372), (-.303, .385)], (-.120, -.124, -.128, -.132, -.134)); pipa([(*p, r) for p, r in zip(L, (.010, .0085, .008, .008, .009))], ALU, 8, 'engkol'); putar((-.105, *L[0][1:]), (-1, 0, 0), [(0, .016), (.024, .016), (.028, .011), (.028, 1e-9)], ALU, 12, 'engkol'); pipa([(-.128, *L[-1][1:], .010), (-.134, *L[-1][1:], .0155), (-.205, L[-1][1], L[-1][2], .0155), (-.210, *L[-1][1:], .011)], KARET, 10, 'engkol')
    # primary chain case on the left: two rounds, flat rim, a dome over each
    a, b, ra, rb = np.array([.044, .312]), np.array([-.225, .328]), .074, .110; d = b - a; l = np.hypot(*d); d = d / l; q = np.arccos((ra - rb) / l); u = np.array([d[1], -d[0]]); u = u if u[1] > 0 else -u; w = lambda c, r, t: c + r * (d * np.cos(t) + u * np.sin(t)); H = lambda e: np.array([w(a, ra - e, t) for t in np.linspace(q, 2 * np.pi - q, 14)] + [w(b, rb - e, t) for t in np.linspace(-q, q, 18)])
    kulit([[(x, y, z) for z, y in H(e)] for x, e in ((.050, .004), (.055, 0), (.074, 0), (.0745, -.004), (.079, -.004), (.0795, 0), (.094, .001), (.102, .006), (.106, .016))], HITAM, 'rantai_primer'); putar((.100, a[1], a[0] - .002), (1, 0, 0), [(0, .056), (.006, .054), (.013, .044), (.017, .026), (.018, 1e-9)], HITAM, 22, 'rantai_primer'); putar((.100, b[1], b[0]), (1, 0, 0), [(0, .090), (.005, .088), (.010, .080), (.013, .060), (.014, 1e-9)], HITAM, 28, 'rantai_primer')
    putar((.105, .362, -.077), (1, 0, 0), [(0, .022), (.005, .021), (.006, 1e-9)], KROM, 18, 'rantai_primer'); kotak((.111, .362, -.077), (.0012, .006, .040), 0, GELAP, .0003); putar((.105, .290, -.083), (1, 0, 0), [(0, .024), (.006, .022), (.012, .013), (.022, .012), (.022, 1e-9)], ALU, 16, 'rantai_primer')
    # brake pedal on the left with its rod; foot rests; pillion pegs folded up
    P = kurva([(.128, .312, -.032), (.128, .292, -.036), (.128, .258, -.052), (.126, .246, -.085), (.124, .247, -.130), (.122, .258, -.200), (.118, .280, -.300), (.115, .287, -.360)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 6, 21], [.0070, .0085, .0095])]), ALU, 8, 'pedal_rem'); kotak((.140, .316, -.026), (.045, .010, .034), 0, ALU, .003, 'pedal_rem'); pipa([(.112, .286, -.360, .013), (.112, .315, -.385, .010), (.110, .345, -.405, .010)], ALU, 8, 'pedal_rem'); pipa([(.110, .343, -.408, .0042), (.118, .238, -.775, .0042)], BAJA, 6, 'batang_rem'); pipa([(.110, .327, -.782, .012), (.114, .327, -.782, .013), (.116, .29, -.784, .0085), (.118, .240, -.786, .0085)], ALU, 8, 'batang_rem'); pipa([(.112, .335, -.72, .006), (.104, .328, -.782, .006)], BAJA, 6, 'batang_rem')
    for s in (1, -1): pipa([(s * .06, .262, -.150, .012), (s * .135, .262, -.152, .012)], BESI, 8, 'pijakan'); pipa([(s * .132, .262, -.152, .013), (s * .136, .262, -.152, .0205), (s * .240, .264, -.156, .0195), (s * .248, .264, -.156, .021), (s * .254, .264, -.156, .015)], KARET, 12, 'pijakan'); kotak((s * .108, .335, -.405), (.022, .026, .026), 0, BAJA, .004, 'pijakan_belakang'); pipa([(s * .114, .345, -.405, .009), (s * .114, .352, -.405, .0135), (s * .114, .430, -.402, .0135), (s * .114, .436, -.402, .009)], KARET, 10, 'pijakan_belakang')

# ---------- exhaust on the right: one sweep, long silencer with a fishtail end ----------
def knalpot():
    P = kurva([(-.030, .620, .150), (-.034, .621, .195), (-.046, .603, .240), (-.060, .556, .276), (-.072, .490, .289), (-.084, .410, .277), (-.096, .325, .240), (-.104, .250, .178), (-.108, .212, .100), (-.110, .200, .020), (-.112, .196, -.100), (-.114, .194, -.230)], 3); p = pipa([(*p, .0195) for p in P], PANAS, 12, 'pipa_knalpot'); BUSUR[:] = P; pakai(p, di(P_PIPA, np.append(np.repeat(np.arange(len(P)) / (len(P) - 1), 12), [0, 1]), np.append(np.tile(np.abs(np.arange(12) / 6 - 1), len(P)), [0, 0]))); putar((-.030, .620, .148), (0, 0, 1), [(-.004, .025), (0, .033), (.006, .0345), (.020, .0345), (.024, .029), (.024, .019)], ALU2, 18, 'pipa_knalpot'); putar((-.114, .194, -.205), (0, 0, -1), [(0, .0215), (.004, .0235), (.036, .0235), (.040, .022)], KROM, 14, 'klem'); kotak((-.114, .218, -.225), (.014, .014, .016), 0, BAJA, .002)
    S = [(-.232, .1935, .0215, .0215), (-.255, .1945, .025, .025), (-.300, .1985, .0325, .0315), (-.350, .2035, .040, .0375), (-.400, .2085, .0475, .042), (-.450, .2135, .0545, .0455), (-.500, .2180, .0605, .048), (-.540, .2215, .0650, .049), (-.575, .2235, .0670, .0485), (-.605, .2240, .0645, .0455), (-.635, .2235, .0560, .0395), (-.660, .2225, .0450, .0330), (-.685, .2215, .0340, .0275), (-.710, .2210, .0280, .0245), (-.735, .2210, .0265, .0235), (-.785, .2210, .0265, .0235)]; X = lambda z: -.114 - .034 * np.clip((-z - .23) / .35, 0, 1); n = 20
    G = lambda z, y, h, w, p=2.25: [(X(z) + a, y + b, z) for a, b in cincin(w, h, n, p)]; hadapi = [G(*q) for q in S] + [G(-.786, .221, .0245, .0215), G(-.700, .221, .0235, .0205)]; p = kulit(hadapi, SENYAP, 'knalpot'); pakai(p, di(P_PIPA, np.append(np.repeat(np.arange(len(hadapi)) / (len(hadapi) - 1), n), [1, 1]), np.append(np.tile(.5 - .5 * np.sin(np.arange(n) * 2 * np.pi / n), len(hadapi)), [0, 0]))); putar((X(-.7), .221, -.7005), (0, 0, -1), [(0, .0245), (.0005, .0235), (.0006, 1e-9)], GELAP, 14, 'knalpot')
    kotak((-.128, .285, -.37), (.008, .075, .028), 12, HITAM, .002, 'gantungan_knalpot')

def bangun(): roda(); rantai(); sayap(); depan(); tangki(); jok(); rangka(); mesin(); knalpot(); spion(); tempat()
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)); V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); L = lapuk(L); lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_es2', [L], gambar(), size); print('p_es2:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
