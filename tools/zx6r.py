# Builds the Kawasaki Ninja ZX-6R of 2024 (jalan-desa/assets/models/p_zx6r.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/zx6r.py  and then  python -P tools/cat_motor.py zx6r
#
# The building blocks come from tools/xsr.py and tools/cbr.py. From the game's own "Neo Retro 900" (p_naked.glb, "Three Cylinder Naked Street Bike" by Jamie
# Hamel-Smith, CC BY 4.0) it takes levers, switches, grips, rear sprocket, rear caliper and tank cap. All else is built here in metres (nose at +z, y = 0 at the
# road, +x the left side). The cameras of seven photographs (both sides, front, rear, above, two slanted) were solved together from 24 points, errors 1 to 3 pixels.
# Outlines are typed as they were read: f(X, Y, x) is a pixel of the photograph of the right side at the distance x from the middle, l() the same on the left side.
# No maker's name or number is on the bike. A panel (bid) is an outline of points in space; its edges are straight, so two panels with a common edge meet exactly.
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, cbr as C
from xsr import pipa, putar, kurva, selang, bulat, ciut, lempeng, kulit, pita, kotak, baut, cincin, garis, halus_, cakram, donor, out, PLASTIK, RANGKA, MESIN, MESIN2, KARET, JOK, PELEK, ALU, BAJA, HITAM, KILAP, AMBER, MERAH
from cbr import TAMBALAN, SKALA, bising, awan, tambal, isi_rapat, cari, X_K
from cat_motor import Motor

AD, AB = np.array([.300, .700]), np.array([.315, -.700]); C.AD, C.AB = AD, AB  # axles: y, z
CAT = (1., 1., 1., .27, .06)  # the paint; its colours are in the picture. Nothing else has this pair of roughness and metalness, tools/cat/zx6r.json asks for it
Z0, Z1, Y0, Y1 = -.93, .89, .15, 1.05  # the part of the side view that the lower half of the picture shows
uvsisi = lambda V: np.column_stack([np.clip((V[:, 2] - Z0) / (Z1 - Z0), .002, .998), .5 + .5 * np.clip((Y1 - V[:, 1]) / (Y1 - Y0), .004, .996)])
M_ = (.47, .46)  # the nose has its own drawing, seen from the front, in the free corner of the side view under it: height along u, distance from the middle along v
uvmuka = lambda V: uvsisi(np.column_stack([V[:, 0] * 0, M_[1] - np.clip(np.abs(V[:, 0]), .001, .268) * 1.13, M_[0] + (np.clip(V[:, 1], .70, 1.055) - .70) * 1.15 + .004]))
f = lambda x_, y_, x: (x, 1.4046 - .0011297 * y_ + 6.5e-6 * x_ + .0405 * x, -1.1671 + .0011298 * x_ + 4.2e-6 * y_ + .0283 * x)
l = lambda x_, y_, x: (x, 1.4120 - .001126 * y_ - 5.4e-6 * x_ + .0492 * x, 1.1161 - .0011263 * x_ + 1.8e-6 * y_ + .0383 * x)
sis = lambda P, x=.14, g=f: [(*g(p[0], p[1], x)[:0:-1], *p[2:]) for p in P]  # an outline of pixels as (z, y), the way lempeng() wants it
HIJAU, HITAM_, PUTIH_ = (84, 190, 24), (20, 20, 22), (238, 239, 241)
LAMPU, EKOR, LAYAR = (.505, .005, .245, .245), (.76, .005, .235, .12), (.162, .352, .172, .105)  # places in the picture: u, v, width, height
BERGAMBAR = {'fairing', 'muka', 'sayap', 'perut', 'tutup', 'tangki', 'ekor', 'spatbor', 'lampu', 'lampu_belakang', 'layar'}  # parts that show a drawing
BUTA = {'kaca', 'cermin', 'jam', 'celah', 'garis_pelek'}  # plain colour, no wear

# ---------- picture ----------
def gambar(n=1024):
    k = 3; im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0))
    W, H = n * k, n * k // 2; L = Image.new('RGB', (W, H), HIJAU); d = ImageDraw.Draw(L); q = lambda p: ((f(*p, .2)[2] - Z0) / (Z1 - Z0) * W, (Y1 - f(*p, .2)[1]) / (Y1 - Y0) * H); A = lambda P, c: d.polygon([q(p) for p in P], fill=c)
    # our own livery, not the maker's: green, with a set of parallel slashes in black and white that leans forward over side panel, belly pan and tail; dark covers, a black nose
    S = lambda c0, c1, y0, y1, c, m=.62: A([(c0 - m * (y0 - 600), y0), (c1 - m * (y0 - 600), y0), (c1 - m * (y1 - 600), y1), (c0 - m * (y1 - 600), y1)], c)
    A([(700, 500), (1420, 490), (1592, 552), (1592, 580), (1500, 577), (1440, 588), (1410, 594), (1382, 612), (1366, 624), (1335, 690), (1300, 765), (1284, 818), (1292, 853), (1000, 880), (700, 720)], HITAM_)  # covers beside the tank
    A([(700, 560), (960, 500), (905, 680), (700, 680)], HIJAU); [S(c, c + w, 500, 640, PUTIH_, .52) for c, w in ((938, 34), (992, 20), (1032, 10))]  # they start green at the seat
    A([(600, 975), (850, 990), (960, 981), (1103, 947), (1250, 913), (1352, 891), (1420, 891), (1420, 1160), (600, 1160)], HIJAU)
    S(1462, 1530, 560, 892, HITAM_); S(1540, 1586, 560, 892, PUTIH_); S(1595, 1606, 560, 892, HITAM_)  # side panel
    A([(1296, 850), (1284, 818), (1300, 765), (1335, 690), (1366, 624), (1382, 612), (1410, 594), (1100, 594), (1100, 850)], HITAM_); [S(c, c + w, 899, 1130, col) for c, w, col in ((1462, 68, HITAM_), (1540, 46, PUTIH_), (1595, 11, HITAM_))]; A([(600, 1040), (860, 1045), (1000, 1052), (1150, 1064), (1212, 1070), (1175, 1130), (600, 1130)], HITAM_)  # belly pan
    A([(1130, 972), (1206, 966), (1232, 996), (1240, 1036), (1218, 1016), (1196, 994)], (12, 12, 13))  # the vent in the belly pan, drawn only
    [S(c, c + w, 345, 625, col) for c, w, col in ((345, 56, HITAM_), (411, 34, PUTIH_), (455, 9, HITAM_))]  # tail
    d.line([q(p) for p in ((955, 676), (1010, 650), (1110, 635), (1150, 631), (1200, 609), (1260, 570), (1330, 555), (1440, 543), (1500, 538))], fill=HIJAU, width=14)  # the seam between the two covers
    L = L.resize((n, n // 2), Image.LANCZOS); im.paste(L, (0, n // 2))
    # headlamp: x 0 to .20, y .70 to .83. A dark bowl, a projector near the nose, two reflectors outside, a bright brow above
    u, v, w, h = (int(a * n * k) for a in LAMPU); L = Image.new('RGB', (w, h), (26, 27, 30)); d = ImageDraw.Draw(L); q = lambda x, y: (x / .20 * w, (.83 - y) / .13 * h); A = lambda P, c: d.polygon([q(*p) for p in P], fill=c); E = lambda c, r, col: d.ellipse((*q(c[0] - r, c[1] + r), *q(c[0] + r, c[1] - r)), fill=col)
    A([(.03, .770), (.075, .792), (.143, .8125), (.18, .8125), (.176, .800), (.14, .800), (.075, .780)], (118, 122, 130)); [A([(.05 + .008 * i, .775 + .0032 * i), (.053 + .008 * i, .776 + .0032 * i), (.049 + .008 * i, .768 + .0030 * i), (.046 + .008 * i, .767 + .0030 * i)], (190, 194, 202)) for i in range(12)]
    A([(.066, .776), (.088, .786), (.110, .778), (.112, .757), (.095, .742), (.072, .745), (.062, .758)], (150, 154, 162)); E((.088, .764), .0165, (60, 62, 68)); E((.088, .764), .0145, (222, 226, 232)); E((.088, .766), .0095, (254, 254, 255)); E((.088, .764), .004, (188, 196, 210))
    A([(.118, .788), (.128, .802), (.156, .803), (.150, .783), (.130, .778)], (214, 218, 226)); [A([(.121 + .007 * i, .780), (.1225 + .007 * i, .780), (.1285 + .007 * i, .802), (.127 + .007 * i, .802)], (120, 124, 132)) for i in range(4)]
    A([(.118, .744), (.146, .764), (.156, .752), (.150, .740), (.126, .735)], (176, 180, 190)); A([(.130, .744), (.146, .757), (.150, .748), (.138, .740)], (236, 238, 244)); A([(.035, .762), (.060, .752), (.062, .740), (.036, .745)], (34, 58, 30))
    im.paste(L.resize((w // k, h // k), Image.LANCZOS), (u // k, v // k))
    # tail lamp: x -.1 to .1 across, y .915 to 1.02; dark red glass, facets, eleven small lights
    u, v, w, h = (int(a * n) for a in EKOR); L = Image.new('RGB', (w * k, h * k), (150, 150, 150)); d = ImageDraw.Draw(L); q = lambda x, y: ((x + .1) / .2 * w * k, (1.02 - y) / .105 * h * k)
    for s in (1, -1): d.polygon([q(0, .935), q(s * .03, .985), q(s * .045, .966), q(s * .02, .93)], fill=(196, 196, 196)); d.polygon([q(s * .02, .93), q(s * .05, .962), q(s * .095, .942), q(s * .058, .922)], fill=(120, 120, 120)); d.line([q(0, .935), q(s * .028, .988)], fill=(80, 80, 80), width=5); d.line([q(s * .045, .966), q(s * .018, .930)], fill=(80, 80, 80), width=5)
    for x, y in ((0, .963), (.013, .985), (-.013, .985), (.026, .962), (-.026, .962), (.015, .944), (-.015, .944), (.041, .944), (-.041, .944), (.060, .938), (-.060, .938)): a, b = q(x, y); d.ellipse((a - 26, b - 24, a + 26, b + 24), fill=(205, 205, 205)); d.ellipse((a - 14, b - 12, a + 14, b + 12), fill=(255, 255, 255))
    im.paste(L.resize((w, h), Image.LANCZOS), (u, v))
    # the display: gear, a rev band that rises to the right, speed, fuel, clock
    u, v, w, h = (int(a * n) for a in LAYAR); W, H = w * 4, h * 4; L = Image.new('RGB', (W, H), (10, 11, 13)); d = ImageDraw.Draw(L); P = lambda x, y: (x * W, y * H); R = lambda a, b, c, e, col: d.rectangle((*P(a, b), *P(c, e)), fill=col); T = (232, 236, 240); G = (70, 214, 60)
    pita_ = lambda t: (.04 + .92 * t, .60 - .50 * t ** .55)
    for i in range(36): t = i / 36; x, y = pita_(t); x1, y1 = pita_((i + .8) / 36); d.polygon([P(x, y), P(x1, y1), P(x1, y1 + .115), P(x, y + .115)], fill=(206, 34, 30) if t > .84 else T if t < .22 else (62, 78, 112))
    seg = dict(a=(0, 0, 1, .16), g=(0, .42, 1, .58), d=(0, .84, 1, 1), b=(.76, 0, 1, .55), c=(.76, .45, 1, 1), f=(0, 0, .24, .55), e=(0, .45, .24, 1))
    def angka(s, x, y, w_, h_, col):
        for i, D in enumerate(s): [R(x + i * w_ * 1.3 + w_ * seg[c][0], y + h_ * seg[c][1], x + i * w_ * 1.3 + w_ * seg[c][2], y + h_ * seg[c][3], col) for c in D]
    angka(['abcdef'], .74, .42, .10, .30, T); angka(['bc', 'abged', 'abgcd', 'abcdef'], .70, .85, .035, .10, T); angka(['abcdef', 'abcdef'], .30, .85, .035, .10, T); d.line([P(.07, .10), P(.07, .30)], fill=G, width=16); d.line([P(.07, .10), P(.15, .30)], fill=G, width=16); d.line([P(.15, .10), P(.15, .30)], fill=G, width=16)
    R(.04, .775, .96, .79, G); R(.22, .80, .235, .97, (90, 96, 104)); R(.63, .80, .645, .97, (90, 96, 104)); [R(.05 + .03 * i, .84, .07 + .03 * i, .94, T if i < 4 else (70, 74, 82)) for i in range(5)]
    im.paste(L.resize((w, h), Image.LANCZOS), (u, v)); im = aus_gambar(im)
    # the nose from the front: black in the middle, from the screen down over the intake, with a white line beside it; stone marks
    u, v = (int(a * n) for a in uvmuka(np.array([[0, .70, 0.]]))[0]); W, H = n - u - 2, int(.268 * 1.13 / (Y1 - Y0) * n / 2) + 2; L = Image.new('RGB', (W * 4, H * 4), HIJAU); d = ImageDraw.Draw(L); q = lambda x, y: (((y - .70) * 1.15 + .004) / (Z1 - Z0) * n * 4, x * 1.13 / (Y1 - Y0) * n * 2)
    T = [(.175, 1.055), (.160, 1.010), (.124, .945), (.086, .880), (.060, .820), (.046, .775), (.020, .70)]; d.polygon([q(0, 1.06)] + [q(*p) for p in T] + [q(0, .70)], fill=HITAM_); [d.polygon([q(a + i, b) for a, b in T] + [q(a + j, b) for a, b in T[::-1]], fill=PUTIH_) for i, j in ((.007, .018),)]
    g = np.random.default_rng(71)
    for _ in range(46): x, y = np.abs(g.normal(0, .07)), g.uniform(.74, .96); r = g.uniform(1.6, 4.6); a, b = q(x, y); d.polygon([(a + r * k_ * np.cos(t), b + r * k_ * np.sin(t)) for t, k_ in zip(np.arange(6) * 1.047, g.uniform(.5, 1.2, 6))], fill=tuple(int(c) for c in g.choice([96, 120, 60]) * np.array([1, 1, .96])))
    im.paste(L.resize((W, H), Image.LANCZOS), (u, v)); return im

# ---------- wear ----------
def aus_gambar(im):  # tread, radiator, discs and chain as on the CBR; road dust low on the belly pan, stone marks on nose and belly pan
    A = np.asarray(im, float) / 255; kali = lambda x0, y0, x1, y1, m: A.__setitem__((slice(y0, y1), slice(x0, x1)), np.clip(A[y0:y1, x0:x1] * (m if m.ndim == 3 else m[..., None]), 0, 1))
    v = np.abs(np.linspace(-1, 1, 262))[:, None]; tengah = np.clip(1.15 - v * 1.5, 0, 1); kali(0, 0, 512, 262, (.72 + .28 * tengah + .045 * bising(262, 512, (3, 9), 60, True) + .04 * bising(262, 512, .9, 61, True))[..., None] * np.array([1, .985, .955]))
    kali(0, 272, 159, 430, .82 + .16 * bising(158, 159, 9, 62)); kali(159, 272, 512, 352, (.62 + .10 * bising(80, 353, (4, 9), 63))[..., None] * np.array([1, .93, .82]))
    kali(343, 357, 507, 472, .86 + .07 * bising(115, 1, (1.1, 0), 64) + .05 * bising(115, 164, (.7, 18), 65, True) - .16 * np.exp(-((np.linspace(0, 1, 115)[:, None] - .97) / .06) ** 2))
    Y, Z = np.mgrid[0:512, 0:1024]; y = Y1 - Y / 512 * (Y1 - Y0); z = Z0 + Z / 1024 * (Z1 - Z0); hal = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = A[512:]; aw = bising(512, 1024, 30, 66) * .5 + bising(512, 1024, (14, 5), 67) * .5
    a = hal(.46, .17, y) * (.20 + .16 * hal(.05, .35, z)) * np.clip(.85 + .30 * aw, .2, 1.4); bintik = np.clip(bising(512, 1024, .75, 68) - 1.9, 0, 1) * hal(.60, .20, y) * .6; a = np.clip(a + bintik, 0, .6)[..., None]; L[:] = L * (1 - a) + np.array([.50, .44, .36]) * a
    L *= 1 - (.035 * np.clip(aw + .4, 0, 2) * hal(.98, .55, y))[..., None]  # a thin film of dirt
    g = np.random.default_rng(69); d = ImageDraw.Draw(B := Image.new('L', (3072, 1536), 0)); q = lambda zz, yy: ((zz - Z0) / (Z1 - Z0) * 3072, (Y1 - yy) / (Y1 - Y0) * 1536)
    def batu(zz, yy, e): x_, y_ = q(zz, yy); d.polygon([(x_ + e * r * np.cos(t), y_ + e * r * np.sin(t)) for t, r in zip(np.arange(6) * 1.047, g.uniform(.5, 1.2, 6))], fill=int(g.uniform(150, 255)))
    for t in g.uniform(0, 1, 34): batu(.86 - .24 * t + g.normal(0, .012), .775 + .13 * t + g.normal(0, .016), g.uniform(1.6, 3.8))  # nose
    for zz, yy in zip(.385 - np.abs(g.normal(0, .045, 46)), g.uniform(.17, .52, 46)): batu(zz, yy, g.uniform(1.6, 4.2))  # front edge of the lower panels
    for _ in range(26): x_, y_ = q(g.uniform(-.75, .7), g.uniform(.40, .95)); t = g.normal(0, .5); w = g.exponential(38) + 8; d.line([(x_, y_), (x_ + w * np.cos(t), y_ + w * np.sin(t))], fill=int(g.uniform(40, 95)), width=2)  # hair scratches
    b = np.asarray(B.resize((1024, 512), Image.LANCZOS), float)[..., None] / 255; gelap = L.mean(2, keepdims=True) < .25; L[:] = L * (1 - b) + np.where(gelap, .46, .20) * b
    for k, q_ in tambal().items(): x0, y0, x1, y1 = TAMBALAN[k]; A[y0:y1, x0:x1] = q_
    return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
PANAS = {'pipa_knalpot'}
def ausi(L, p, i, rata):  # as in tools/cbr.py: a place in a patch of the picture for a part without a drawing, then dust, rubbed edges, heat and gloss at its corners; rata: middle of each patch in light
    nama, ax = p['name'], p['roda']; V, F = L['V'], L['F']; T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); luas = np.linalg.norm(n, axis=1); n /= np.maximum(luas, 1e-12)[:, None]; c = T.mean(1); ban = nama.startswith('roda') and L['RM'][0, 0] > .8
    k = 'jok' if nama == 'jok' else 'karet' if ban else 'terang' if L['C'][0, 0] > .2 and L['RM'][0, 1] > .5 else 'umum'; x0, y0, x1, y1 = TAMBALAN[k]; W, H = x1 - x0 - 4, y1 - y0 - 4
    if k == 'karet': d = c[:, 1:] - ax; g = np.floor((np.arctan2(d[:, 0], d[:, 1]) + 1e-6) / (np.pi / 2)).astype(int)
    else: g = np.argmax(np.abs(n) * [1.15, 1, 1], 1)
    key = np.column_stack([F.ravel(), np.repeat(g, 3)]); u, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1, 3); L = {a: (F if a == 'F' else b[u[:, 0]].copy()) for a, b in L.items()}; V, N, g = L['V'], L['N'], u[:, 1]; Q = np.zeros((len(V), 2)); rng = np.random.default_rng(300 + i)
    if k == 'karet': d = V[:, 1:] - ax; t = np.arctan2(d[:, 0], d[:, 1]) - g * np.pi / 2; t = np.where(t < -.5, t + 2 * np.pi, t); t = np.where(t > 4, t - 2 * np.pi, t); r = np.hypot(*d.T); Q = np.column_stack([t / (np.pi / 2) * W, np.clip((ax[0] - r) / (ax[0] - .214), 0, 1) * H])
    else:
        for a in np.unique(g):
            m = g == a; q = V[m][:, {0: (2, 1), 1: (2, 0), 2: (0, 1)}[a]] * SKALA; q[:, 1] *= -1; q -= q.min(0); b = q.max(0); e = min(1, W / max(b[0], 1), H / max(b[1], 1)); q *= e; Q[m] = q + rng.uniform(0, 1, 2) * np.maximum(0, [W - b[0] * e, H - b[1] * e])
    L['UV'] = (Q + [x0 + 2, y0 + 2]) / 1024; C_ = L['C'][:, :3] / rata[k]; R, M = L['RM'].T.copy(); aw = awan(V, 40); hal = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1); DEBU = np.array([.23, .19, .145]); hitam = M < .55
    if ax is None:
        bersih = nama in ('jok', 'stang', 'kokpit', 'spion', 'kepala', 'segitiga')
        a = (.035 + .14 * hal(.50, .15, V[:, 1]) + .09 * np.clip(N[:, 1], 0, 1) * hal(.95, .5, V[:, 1])) * np.clip(1 + .55 * aw, .15, 2) * (.35 if bersih else 1) * .7
        t = V[F]; e = np.stack([np.linalg.norm(t[:, x] - t[:, (x + 1) % 3], axis=1) for x in range(3)], 1); tipis = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / np.maximum(e.max(1), 1e-9) < .0062
        if nama not in ('baut', 'bubut', 'selang', 'per', 'gir', 'jok') and not nama.endswith('_dalam'): w = np.ones(len(V), bool); w[F[~tipis].ravel()] = False; C_[w] = C_[w] * (2.1 if hitam[0] else 1.25) + (.012 if hitam[0] else 0); R[w] -= .06  # rubbed edges: the narrow bevels
        if nama == 'jok': d = np.exp(-((V[:, 2] + .36) / .11) ** 2 - (V[:, 0] / .11) ** 2); R -= .10 * d; C_ *= 1 + .16 * d[:, None]
        if nama == 'rangka': d = np.exp(-((V[:, 2] + .16) / .06) ** 2 - ((V[:, 1] - .56) / .09) ** 2); R -= .12 * d; C_ *= 1 + 1.1 * d[:, None]  # boots and knees
        if nama == 'lengan': d = hal(.10, .0, np.abs(V[:, 1] - .36)) * hal(-.2, -.5, V[:, 2]); C_ *= 1 - .35 * d[:, None]; R += .1 * d
        if nama in PANAS:  # headers: straw and blue near the engine, brown grey lower down
            t = hal(.55, .20, V[:, 1]) if nama == 'pipa_knalpot' else hal(-.12, .12, V[:, 2]); s = np.exp(-((t - .22) / .12) ** 2)[:, None]; r = np.exp(-((t - .48) / .16) ** 2)[:, None]; C_ = C_ * (1 - .55 * s - .45 * r) + C_ * (s * np.array([.30, .42, .95]) + r * np.array([1.05, .62, .30]))
    elif ban: a = .07 * np.clip(1 + .4 * aw, .3, 2)
    else:  # brake dust on the front wheel, grease of the chain on the left side of the rear one
        r = np.hypot(V[:, 1] - ax[0], V[:, 2] - ax[1]); a = (.05 + .11 * hal(.12, .20, r)) * (1.25 if ax[1] > 0 else .65); DEBU = np.array([.16, .115, .08])
        if ax[1] < 0: d = hal(.03, .08, V[:, 0])[:, None]; C_ = C_ * (1 - .5 * d) + np.array([.018, .012, .007]) * d
    a = np.clip(a, 0, .4); C_ = C_ * (1 - a)[:, None] + DEBU / rata[k] * a[:, None]; M = M * (1 - .8 * a); R = np.clip(R + .55 * a + .055 * aw, .12, .95); L['C'][:, :3] = C_; L['RM'] = np.column_stack([R, M]); return L

# ---------- panels ----------
def bid(P, mat, arah, isi=(), nama='panel', h=.035, tepi=.03, bibir=.007, balik=PLASTIK, uv=uvsisi, cermin=True, r=0, maju=0.):
    """A panel from an outline of points (x, y, z[, radius]) in space, seen along `arah`; isi: further points of its surface. With a rolled edge and a dark skin behind (balik).
    cermin: a second one on the other side; an outline that touches the middle line becomes one part of two halves."""
    a = np.array(arah, float); a /= np.linalg.norm(a); e1 = np.cross([0, 1., 0], a); e1 /= np.linalg.norm(e1); e2 = np.cross(a, e1); B = np.array([p[:3] for p in P], float); rr = [p[3] if len(p) > 3 else r for p in P]
    S = np.vstack([p + (q - p) * t for p, q in zip(B, np.roll(B, -1, 0)) for n in [max(1, int(np.linalg.norm(q - p) / .025))] for t in [np.arange(n)[:, None] / n]] + ([np.array(isi, float)] if len(isi) else []))
    if cermin and np.abs(a[0]) < 1e-9: S = np.vstack([S, S[S[:, 0] > 1e-6] * [-1, 1, 1]])
    w = RBFInterpolator(S @ np.column_stack([e1, e2]), S @ a, smoothing=2e-6, kernel='thin_plate_spline'); naik = lambda Q, d=0.: Q[:, :1] * e1 + Q[:, 1:2] * e2 + (w(Q[:, :2]) + d)[:, None] * a
    O = bulat([(p @ e1, p @ e2, q) for p, q in zip(B, rr)], 0); V2, T, nb = isi_rapat(O, h, tepi); V = naik(V2, maju); V[np.abs(V[:, 0]) < 2e-4, 0] = 0
    n = np.zeros_like(V); t = V[T]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); s = 1 if (c @ a).sum() > 0 else -1; T = T if s > 0 else T[:, ::-1]; [np.add.at(n, T[:, i], c * s) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    E = [(i, (i + 1) % nb) for i in range(nb) if not (V[i, 0] == 0 and V[(i + 1) % nb, 0] == 0)]; pem = {frozenset(e): t_[j] for t_ in T for j, e in ((2, t_[:2]), (0, t_[1:]), (1, t_[::2]))}
    I = V[:nb] - n[:nb] * bibir; I[:, 0] = np.where(V[:nb, 0] == 0, 0, I[:, 0]); RV = np.vstack([V[:nb], I]); RF = np.array([t_ for i, j in E for t_ in ([i, i + nb, j], [j, i + nb, j + nb])]); t = RV[RF]; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); o = np.array([V[i] + V[j] - 2 * V[pem.get(frozenset((i, j)), i)] for i, j in E for _ in (0, 1)]); b = (k * o).sum(1) < 0; RF[b] = RF[b][:, ::-1]
    for m in ((1, -1) if cermin else (1,)):
        Sg = np.array([m, 1, 1]); g = (lambda F: F if m > 0 else F[:, ::-1]); out.append(dict(name=nama, V=np.vstack([V, RV]) * Sg, F=np.vstack([g(T), g(RF) + len(V)]), mat=mat, UV=uv(np.vstack([V, RV])) if nama in BERGAMBAR else np.tile(X.PUTIH, (len(V) + len(RV), 1)), roda=None))
        if balik: v2, t2, _ = isi_rapat(O, h * 2, h * 1.7); J = naik(v2, maju); d = cari(J, V, n); J = J - d * (bibir + .001); J[np.abs(naik(v2)[:, 0]) < 2e-4, 0] = 0; e = J[t2]; e = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]); t2 = t2.copy(); x = (e * d[t2[:, 0]]).sum(1) > 0; t2[x] = t2[x][:, ::-1]; out.append(dict(name=nama + '_dalam', V=J * Sg, F=g(t2), mat=balik, UV=np.tile(X.PUTIH, (len(J), 1)), roda=None))
    return naik
def jala(R, mat, nama, arah, uv=None, cermin=True):  # an open skin over rows of points; it faces `arah`
    R = np.array(R, float); m, n = R.shape[:2]; V = R.reshape(-1, 3); F = np.array([t for j in range(m - 1) for i in range(n - 1) for a in [j * n + i] for t in ([a, a + 1, a + n], [a + 1, a + 1 + n, a + n])]); t = V[F]; F = F if (np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array(arah, float)).sum() > 0 else F[:, ::-1]
    for s in ((1, -1) if cermin else (1,)): out.append(dict(name=nama, V=V * [s, 1, 1], F=F if s > 0 else F[:, ::-1], mat=mat, UV=uv(V) if uv else np.tile(X.PUTIH, (len(V), 1)), roda=None))
def dua(P, x0, x1, mat, b=.004, nama='lempeng', dalam=True): [lempeng(P, s * x0, s * x1, mat, b, nama, dalam) for s in (1, -1)]  # a plate on both sides

SUDUT, LUAR, SISI, UJUNG, BLOK, LIPAT = (.232, .858, .642), (.183, .815, .731), (.166, .776, .750), (.178, .737, .782), (.258, .834, .611), (.212, .782, .700)  # corners that several panels share
DALAM, HIDUNG, DAGU = (.025, .772, .854), (0, .780, .863), (0, .716, .838); ALIS = [(.182, .815, .731), (.145, .815, .774), (.076, .794, .818), DALAM]
KACA = [(0, .900, .772), (.026, .908, .750), (.065, .934, .712), (.092, .958, .669), (.116, .986, .621), (.150, 1.022, .547), (.166, 1.040, .474)]  # lower edge of the screen, from the middle out
BUSUR = [(0, 1.118, .578), (.045, 1.113, .570), (.090, 1.097, .550), (.130, 1.072, .518), (.166, 1.040, .474)]  # its upper edge
def fairing():
    # upper cowl: from the screen to the headlamps, cut out for the intake
    LIDAH, BIBIR, PG = (0, .884, .800), (.057, .898, .760), [(.072, .879, .757), (.045, .820, .802), (.027, .795, .840)]
    belakang = [SUDUT, (.212, .874, .653), (.208, .893, .651), (.197, .937, .622), (.188, .976, .590), (.183, .990, .557), (.185, 1.001, .528), (.193, .999, .482), (.197, .996, .449, .006), (.196, 1.008, .449), KACA[6]]
    bid([HIDUNG, DALAM, ALIS[2], ALIS[1], LUAR] + belakang + KACA[5::-1] + [LIDAH, BIBIR, (*PG[0], .012), PG[1], PG[2]], CAT, (.55, .42, .72), [(.108, .956, .668), (.150, .920, .672), (.128, .875, .728), (.085, .850, .775), (.178, .950, .600), (.170, 1.005, .530)], 'muka', h=.030, tepi=.026, uv=uvmuka)
    lp = [(0, .868, .748), (.030, .869, .749), (.052, .872, .750), (.030, .840, .757), (.012, .812, .762), (0, .808, .764)]; lu = [LIDAH, (.030, .890, .785), BIBIR, PG[0], PG[1], PG[2]]; lm = [tuple((np.array(a) * .45 + np.array(b) * .55) + np.array([0, 0, -.006])) for a, b in zip(lu, lp)]
    jala([lu[:3], lm[:3], lp[:3]], CAT, 'muka', (0, -1, .6), uvmuka); jala([lu[2:4] + [(.058, .850, .782)] + lu[4:], [lm[2], lm[3], (.045, .845, .768), lm[4], lm[5]], [lp[2], lp[2], (.041, .856, .754), lp[3], lp[4]]], CAT, 'muka', (-1, 0, .8), uvmuka); jala([[PG[2], lm[5], lp[4]], [HIDUNG, (0, .797, .815), lp[5]]], CAT, 'muka', (0, 1, .8), uvmuka)
    k = 3; X._isi('kisi', [(x, y, z - .002) for x, y, z in ((-.052, .872, .750), (.052, .872, .750), (.012, .811, .762), (-.012, .811, .762))], [[0, 1, 2], [0, 2, 3]], (.018, .018, .02, .6, .1), [(.005, .83), (.3, .83), (.2, .54), (.1, .54)])['F'] = np.array([[1, 0, 3], [1, 3, 2]])
    jala([[HIDUNG, DALAM], [(0, .748, .853), (.029, .747, .836)], [DAGU, (.013, .717, .834)]], CAT, 'muka', (0, 0, 1), uvmuka); jala([[DALAM, (.022, .770, .82)], [(.029, .747, .836), (.022, .745, .80)], [(.013, .717, .834), (.012, .717, .80)]], PLASTIK, 'hidung', (1, 0, 0))
    # headlamps: a dark frame, the glass a little inside it
    P = ALIS[::-1] + [SISI, (.156, .738, .786), (.112, .731, .803), (.038, .745, .832)]; jl = lambda V: np.column_stack([LAMPU[0] + LAMPU[2] * np.clip(np.abs(V[:, 0]) / .20, .01, .99), LAMPU[1] + LAMPU[3] * np.clip((.83 - V[:, 1]) / .13, .01, .99)])
    bid(P, (.94, .95, .98, .08, .10), (.42, -.1, .9), [(.10, .772, .822), (.14, .782, .790)], 'lampu', h=.03, tepi=.035, uv=jl, balik=None, bibir=.004, maju=-.004)
    jala([[LUAR, SISI, UJUNG], [(.176, .812, .722), (.160, .776, .742), (.160, .737, .776)]], KILAP, 'bingkai', (-.3, 0, 1)); jala([[UJUNG, (.150, .728, .790), (.112, .722, .806), (.038, .738, .838)], [(.166, .744, .774), (.150, .738, .784), (.112, .732, .800), (.038, .746, .830)]], KILAP, 'bingkai', (0, 1, .6))
    # side panel: the upper face leans in, a crease runs from its rear corner to the headlamp
    bid([SUDUT, (.205, .835, .690), LUAR, SISI, UJUNG, LIPAT, BLOK], CAT, (.75, .55, .45), nama='sayap', h=.04, bibir=.006)
    bawah = [f(1690, 622, .188), f(1650, 641, .199), f(1600, 666, .208), f(1560, 690, .217), f(1520, 712, .226), f(1470, 748, .232), f(1440, 800, .240), f(1412, 850, .238), f(1388, 890, .215, )]
    bid([BLOK, LIPAT, UJUNG] + bawah + [f(1352, 891, .206), f(1250, 913, .203), (*f(1103, 947, .200), .004), f(1200, 893, .212), f(1250, 868, .220), f(1288, 852, .225), f(1283, 818, .235), f(1300, 765, .243), f(1332, 698, .252), f(1366, 624, .262), (*f(1410, 593, .264), .01), f(1440, 587, .263), f(1500, 576, .256), (*f(1587, 567, .240), .004)], CAT, (1, 0, .12),
        [f(1480, 640, .262), f(1400, 700, .264), f(1600, 610, .232), f(1380, 800, .250), f(1330, 850, .236), f(1540, 640, .240)], 'sayap', h=.036, tepi=.030)
    # the black strut in front of it with the indicator, and the lower lip of the nose
    dp = [(.222, .628, .592), (.206, .600, .610), (.199, .560, .572), (.197, .530, .515), (.205, .485, .462), (.214, .440, .428)]; jala([[f(1545, 700, .220), f(1500, 726, .229), f(1470, 750, .232), f(1448, 786, .238), f(1425, 826, .239), f(1402, 868, .228)], dp, [(a - .012, b, c - .035) for a, b, c in dp]], KILAP, 'bingkai', (.6, 0, .8))
    bid([(.241, .634, .590), (.194, .628, .643), (.203, .537, .522), (.246, .592, .540)], (.30, .31, .32, .10, .1), (.85, 0, .5), nama='sein', h=.05, tepi=.05, bibir=.012, balik=None, maju=.004); bid([(.232, .612, .592), (.206, .610, .620), (.208, .575, .565), (.234, .592, .558)], (.55, .30, .10, .16, 0), (.85, 0, .5), nama='sein', h=.05, tepi=.05, bibir=.002, balik=None, maju=.0055)
    a_ = [(.030, .738, .846), (.100, .726, .815), (.155, .730, .790), (.180, .722, .764), (.193, .700, .715), (.206, .672, .662), (.219, .642, .610)]; b_ = [(.037, .722, .874), (.095, .705, .806), (.145, .690, .748), (.174, .674, .708), (.198, .654, .665), (.212, .636, .628), (.226, .616, .588)]
    jala([a_, b_, [(x - .002, y - .010, z - .004) for x, y, z in b_], [(x - .012, y + .004, z - .045) for x, y, z in b_]], KILAP, 'dagu', (.2, 0, 1)); jala([[(.037, .722, .874), (.030, .738, .846)], [(.030, .700, .80), (.026, .735, .80)]], KILAP, 'dagu', (-1, 0, .2))
    jala([[(.030, .715, .80), (.090, .700, .770), (.150, .680, .715), (.190, .650, .640), (.205, .610, .580)], [(.030, .725, .62), (.090, .72, .60), (.140, .70, .58), (.180, .66, .55), (.190, .60, .52)]], PLASTIK, 'dinding', (0, -1, .3))
    # belly pan: right side with the guard of the silencer behind it, left side longer
    xb = lambda y, k=1.: float(np.interp(y, [.14, .20, .26, .33, .41], [.090, .130, .163, .188, .206])) * k; bt = lambda g, L, k=1.: [(lambda y: g(a, b, xb(y, k * float(np.interp(g(a, b, .15)[2], [-.35, -.1, .1, .4], [.80, .88, 1, 1])))))(g(a, b, .15)[1]) for a, b in L]
    KA = [(1352, 891), (1388, 892), (1364, 930), (1359, 1000), (1371, 1085), (1366, 1122), (1270, 1110), (1130, 1086), (1000, 1072), (930, 1078), (868, 1055), (815, 1032), (830, 1012), (862, 990), (960, 981), (1103, 947), (1250, 913)]
    KI = [(640, 893), (655, 940), (665, 1010), (657, 1085), (656, 1118), (800, 1095), (940, 1082), (1048, 1098), (1245, 1085), (1284, 1051), (1200, 1059), (1110, 1067), (1045, 1062), (1000, 1038), (956, 990), (930, 968), (853, 946), (740, 916)]; KI[0] = (633, 893)
    for g, P, m, q in ((f, KA, -1, [(1300, 960), (1200, 1030), (1050, 1010)]), (l, KI, 1, [(720, 960), (820, 1030), (930, 1030)])):
        i0 = len(out); D = np.array(bt(g, q)); bid(bt(g, P), CAT, (1, -.25, .1), D + [.012, 0, 0], 'perut', h=.045, tepi=.04, cermin=False, bibir=.009); [p.update(V=p['V'] * [-1, 1, 1], F=p['F'][:, ::-1]) for p in out[i0:] if m < 0]
    i0 = len(out); bid([f(X_, Y_, x) for X_, Y_, x in ((735, 968, .170), (790, 968, .172), (855, 985, .172), (828, 1010, .172), (812, 1034, .165), (866, 1057, .150), (928, 1080, .128), (893, 1099, .112), (690, 1071, .128), (675, 1062, .134), (652, 1008, .150), (700, 996, .160))], RANGKA, (1, -.2, 0), nama='pelindung', h=.05, tepi=.05, cermin=False, bibir=.010); [p.update(V=p['V'] * [-1, 1, 1], F=p['F'][:, ::-1]) for p in out[i0:]]
    baut([(-.174, *f(767, 988, .172)[1:]), (-.150, *f(688, 1039, .150)[1:]), (-.155, *f(852, 1052, .150)[1:])], .009, MESIN); baut([(s * .209, .399, .347) for s in (1, -1)] + [(-.207, .349, .100), (.207, .349, .170)], .0075)
    kulit([[(x, y, z) for x, y in ((-w, b + .03), (-w, b + .006), (-w * .8, b), (w * .8, b), (w, b + .006), (w, b + .03))] for z, w, b in ((.18, .100, .150), (.30, .088, .146), (.385, .060, .150))], PLASTIK, 'perut_bawah')
    # covers beside the tank: the upper one from the seat to the cockpit, the lower one with the arm that comes down to the side panel
    seam = [(955, 676, .165), (1010, 650, .200), (1110, 635, .240), (1150, 631, .250), (1200, 609, .258), (1260, 570, .258), (1330, 555, .257), (1440, 543, .250), (1500, 538, .240)]
    ats = [(1480, 530, .222), (1415, 533, .222), (1330, 516, .212), (1300, 498, .200), (1250, 498, .196), (1150, 512, .200), (1110, 520, .202), (1060, 512, .196), (1010, 521, .182), (950, 541, .158), (898, 563, .132), (855, 592, .108), (795, 598, .102), (762, 606, .106), (860, 627, .124), (905, 642, .140)]
    bid([f(*p) for p in seam + ats], CAT, (.92, .4, 0), [f(960, 600, .172), f(1080, 590, .222), f(1200, 565, .232), f(1330, 537, .236)], 'tutup', h=.045, tepi=.036)
    B = [(975, 686, .160), (1010, 656, .194), (1110, 641, .234), (1153, 637, .244), (1208, 614, .252), (1264, 576, .252), (1330, 561, .251), (1440, 550, .245), (1500, 545, .238), (1590, 560, .232), (1590, 575, .232), (1500, 582, .248), (1440, 593, .256), (1408, 600, .257), (1372, 626, .254), (1345, 660, .247), (1290, 652, .240), (1240, 666, .236), (1205, 696, .232), (1185, 728, .228), (1190, 760, .225), (1208, 792, .225), (1290, 818, .228), (1292, 850, .222), (1240, 852, .218), (1200, 842, .217), (1150, 800, .218), (1095, 745, .220), (1048, 715, .206)]
    bid([f(*p) for p in B], CAT, (1, .1, 0), [f(1130, 690, .240), f(1160, 760, .234), f(1090, 700, .226)], 'tutup', h=.045, tepi=.036, bibir=.010); baut([(s * .226, .611, .066) for s in (1, -1)], .0095)
    jala([[f(1240, 672, .232), f(1208, 700, .226), f(1190, 730, .220), f(1196, 762, .218), f(1212, 790, .218)], [f(1330, 690, .200), f(1290, 720, .190), f(1270, 750, .185), f(1275, 780, .185), f(1290, 800, .185)]], HITAM, 'ventilasi', (1, 0, .3))
    # screen: the body has its frame, the smoked foot and the bolts; the clear sheet is drawn by the game (KACA_ASLI in modif.js)
    pipa([(*p, .0026) for p in kurva([(-x, y, z) for x, y, z in BUSUR[:0:-1]] + BUSUR, 2)], (.05, .055, .06, .12, .1), 5, 'kaca'); K = np.array(KACA); t = [0, .30, .55, .72, .82]
    M = [K[0], K[1], K[2], K[3], K[4] * .55 + K[3] * .45]; at = lambda p, y: np.array([p[0] * (1 - .25 * (y - p[1]) / .1), y, p[2] - (y - p[1]) * .92]); jala([[tuple(p + [0, .001, .001]) for p in M], [tuple(at(p, max(p[1], min(.962, p[1] + .045))) + [0, .003, .003]) for p in M], [tuple(at(p, max(p[1] + .0005, .972)) + [0, .002, .002]) for p in M]], (.012, .013, .016, .09, 0), 'kaca', (0, .6, .8))
    [putar((s * x, y, z), a, [(0, .0068), (.0035, .0062), (.0038, .003), (.0025, 1e-9)], BAJA, 8, 'baut') for s in (1, -1) for x, y, z, a in ((.180, 1.024, .495, (s, .3, .1)), (.107, .960, .667, (s * .4, .6, .7)))]
    # mirrors on a turning foot
    for s in (1, -1):
        c = np.array([s * .158, .932, .682]); putar(c + [s * -.022, -.004, .006], (s * .35, .55, .75), [(0, .021), (.006, .020), (.010, .013), (.014, .012)], RANGKA, 10, 'spion'); putar(c, (0, 1, 0), [(-.014, .013), (-.014, .0165), (.003, .0165), (.004, .0175), (.017, .0175), (.019, .014), (.019, 1e-9)], PLASTIK, 14, 'spion')
        j = np.array([s * .272, .987, .665]); pipa([(*(c + [s * .008, .008, 0]), .010), (*(c * .55 + j * .45 + [0, .002, 0]), .0065), (*j, .0072), (*(j + [s * .014, .004, 0]), .012)], RANGKA, 8, 'spion')
        c = np.array([s * .360, 1.010, .655]); n = np.array([-s * .16, .05, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u *= np.sign(u[0]) * s; v = np.cross(n, u); v *= np.sign(v[1]); O = bulat([(-.080, -.020, .012), (-.050, -.045, .014), (.030, -.040, .016), (.085, .012, .008), (.062, .043, .012), (-.055, .040, .016), (-.084, .014, .012)], .01); lp_ = lambda k, d, g=0: [c + u * (p[0] * k + g) + v * p[1] * k + n * d for p in O]
        kulit([lp_(.18, -.042, .012), lp_(.55, -.034, .008), lp_(.97, -.006), lp_(1, 0), lp_(.985, .004)], PLASTIK, 'spion'); kulit([lp_(.93, .0), lp_(.92, .0045)], (.5, .55, .6, .05, 1), 'cermin')

def kokpit(m):
    # inner side of the cowl, the ducts to the airbox, the display
    for s in (1, -1): X._isi('kokpit', [(s * x, y, z) for x, y, z in ((.066, .955, .60), (.150, .965, .56), (.175, .985, .50), (.186, .975, .575), (.200, .925, .610), (.200, .872, .640), (.066, .900, .64), (.115, .845, .55), (.190, .830, .56), (.225, .815, .585), (.235, .770, .480), (.210, .790, .420), (.120, .800, .440))], [[0, 1, 2]], PLASTIK)
    for p in out[-2:]:
        s = np.sign(p['V'][0, 0]); T = np.array([(0, 1, 6), (1, 4, 6), (1, 2, 3), (1, 3, 4), (4, 5, 6), (6, 5, 8), (6, 8, 7), (5, 9, 8), (8, 9, 10), (8, 10, 11), (7, 8, 11), (7, 11, 12)]); t = p['V'][T]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); b = n @ np.array([-s * .5, .7, -.6]) < 0; T[b] = T[b][:, ::-1]; p['F'] = np.vstack([T, T[:, ::-1] + len(p['V'])]); p['V'] = np.vstack([p['V'], p['V'] - [0, .003, -.003]]); p['UV'] = np.tile(X.PUTIH, (len(p['V']), 1))
    kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w * .9, b), (w * .9, b), (w, a)], .01)] for z, w, a, b in ((.60, .062, .885, .93), (.50, .070, .850, .895), (.42, .075, .845, .880))], RANGKA, 'kokpit')
    o = np.array([0, .972, .566]); n = np.array([0, .66, -.75]); n /= np.linalg.norm(n); u, v = np.array([-1., 0, 0]), np.cross(n, [-1., 0, 0]); v *= np.sign(v[1]); T = lambda a, b, h=0.: o + u * a + v * b + n * h
    S = [(-.074, -.018, .004), (-.052, -.047, .004), (.052, -.047, .004), (.074, -.018, .004), (.071, .036, .004), (.060, .047, .004), (-.060, .047, .004), (-.071, .036, .004)]; bt = lambda k, h: [T(p[0] * k, p[1] * k, h) for p in bulat(S, .004)]
    kulit([bt(.60, -.045), bt(.9, -.034), bt(1, -.006), bt(1, .004), bt(.96, .008), bt(.91, .005)], PLASTIK, 'jam'); kulit([bt(.915, .002), bt(.91, .0052)], (.010, .010, .011, .5, 0), 'jam'); w, h = .0455, .027
    p = X._isi('layar', [T(a, b, .0062) for a, b in ((-w, -h + .004), (w, -h + .004), (w, h + .004), (-w, h + .004))], [[0, 1, 2], [0, 2, 3]], (1.15, 1.15, 1.15, .6, 0), [(LAYAR[0] + LAYAR[2] * a, LAYAR[1] + LAYAR[3] * b) for a, b in ((.01, .99), (.99, .99), (.99, .01), (.01, .01))]); t = p['V'][p['F']]; b = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n < 0; p['F'] = np.array([[0, 1, 2], [0, 2, 3]]) if not b[0] and (p['F'][0] == [0, 1, 2]).all() else p['F']; t = p['V'][p['F']]; b = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n < 0; p['F'][b] = p['F'][b][:, ::-1]
    [putar(T(a, .022 - .017 * i, .005), n, [(0, .0026), (.0008, .0022), (.0009, 1e-9)], c, 6, 'jam') for a in (-.056, .056) for i, c in enumerate(((.05, .35, .08, .5, 0), (.04, .12, .4, .5, 0), (.5, .28, .02, .5, 0)))]
    kulit([[(s_ * .076, y, z) for y, z in ((.93, .60), (.93, .63), (.995, .61), (1.002, .585))] for s_ in (-1, 1)], PLASTIK, 'jam')
    # clip-ons under the top yoke: levers, switches and grips of the donor, turned down and back
    q = m.V[m.F]; k = m.komp.max() + 1; y0, x0 = np.full(k, 9.), np.full(k, 9.); np.minimum.at(y0, m.komp, q[:, :, 1].min(1)); np.minimum.at(x0, m.komp, np.abs(q[:, :, 0]).min(1)); kend = m.ada & (y0 > .995)[m.komp] & (x0 > .135)[m.komp]
    def pindah(V):
        s = np.sign(V[:, 0]); x, y, z = np.abs(V[:, 0]) - .369, V[:, 1] - 1.059, V[:, 2] - .252; b, a = np.radians(-9), np.radians(20); x, z = x * np.cos(b) - z * np.sin(b), x * np.sin(b) + z * np.cos(b); x, y = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); return np.column_stack([s * (STANG[0] + x), STANG[1] + y, STANG[2] + z]) - V
    donor(m, kend, pindah, tukar=lambda G: np.where(G[:, :1] > .3, np.where(G[:, 1:2] < .1, G, np.array([.03, .03, .032, .4, .5])), G), nama='stang')
    for s in (1, -1):
        A = np.array([[s * .369, 1.059, .252], [s * .179, 1.064, .335]]); A = A + pindah(A); d = (A[1] - A[0]) / np.linalg.norm(A[1] - A[0]); e = A[1] + d * (abs(A[1][0]) - .118) / abs(d[0]); pipa([(*(A[0] - d * .004), .0111), (*e, .0125)], RANGKA, 10, 'stang'); putar(A[0], -d, [(0, .0165), (.022, .0165), (.026, .013), (.026, 1e-9)], PLASTIK, 12, 'ujung_stang'); putar(np.array([s * .11, e[1] - .012, GP(e[1])]), (0, 1, -.47), [(-.014, .030), (-.014, .037), (.024, .037), (.026, .030)], MESIN, 14, 'stang')
    # ignition lock, steering nut, fork caps with their adjusters, reservoir of the front brake
    n = np.array([0, 1, -.47]); n /= np.linalg.norm(n); putar((.026, .962, .425), n, [(-.02, .024), (.006, .024), (.012, .021), (.012, 1e-9)], PLASTIK, 14, 'kepala'); putar((.026, .969, .422), n, [(.005, .0135), (.0068, .013), (.0068, 1e-9)], (.10, .10, .11, .4, .3), 12, 'kepala'); putar((0, .952, .362), n, [(0, .022), (.007, .021), (.0075, .012), (.004, .011), (.004, 1e-9)], ALU, 16, 'kepala')
    putar((-.112, .975, .452), (0, 1, -.1), [(0, .012), (.003, .021), (.034, .023), (.035, 1e-9)], (.62, .58, .46, .35, 0), 14, 'minyak_rem'); putar((-.112, 1.010, .449), (0, 1, -.1), [(0, .026), (.016, .026), (.019, .022), (.019, 1e-9)], PLASTIK, 14, 'minyak_rem'); selang([(-.112, .975, .452), (-.130, .945, .450), (-.165, .925, .425)], .0055, KARET); kotak((-.125, .965, .43), (.05, .012, .02), 0, RANGKA)
STANG = (.337, .831, .334)
GP = lambda y: AD[1] + .006 - .47 * (y - AD[0])  # z of the fork at height y

# ---------- wheels, fork, front mudguard ----------
def jari(ax, sudut, w):  # six thin spokes, forked a little at the hub
    y, z = ax
    for i in range(6):
        a = np.radians(sudut + i * 60); d, q = np.array([0, np.sin(a), np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)]); R = []
        for r, b, c in ((.030, .021, .026), (.075, .0125, .021), (.150, .0095, .0155), (.200, .0125, w)): R.append([np.array([v * c, 0, 0]) + np.array([0, y, z]) + d * r + q * u * b for u, v in ((1, .45), (.55, 1), (-.55, 1), (-1, .45), (-1, -.45), (-.55, -1), (.55, -1), (1, -.45))])
        kulit(R, PELEK, 'jari')['roda'] = ax
def pelek(ax, xx):  # the green line on the rim: four arcs on each side
    for s in (1, -1):
        for a0 in (20, 200):
            t = np.radians(np.linspace(a0, a0 + 96, 13)); R = [[(s * xx, ax[0] + r * np.sin(a), ax[1] + r * np.cos(a)) for r in (.2085, .2138)] for a in t]; jala(R, (.055, .40, .020, .35, 0), 'garis_pelek', (s, 0, 0), cermin=False); out[-1]['roda'] = ax
def roda():
    for ax, w, rw, n, a, h in ((AD, .060, .045, 'roda_depan', 8, 0), (AB, .087, .069, 'roda_belakang', 22, 0)): X.roda(ax, ax[0], w, rw, n); del out[-10:]; jari(ax, a, rw * .55); pelek(ax, rw + .0035)
    cakram(AD, .0705, .155, .117); cakram(AD, -.066, .155, .117); cakram(AB, -.098, .110, .074); lubang = lambda s, xx, ax, r, k, w: [X._isi('dudukan', [v + [d, 0, 0] for d in (-.003, .0035) for v in q], [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]] + [t for i_ in range(4) for j_ in [(i_ + 1) % 4] for t in ([i_, i_ + 4, j_], [j_, i_ + 4, j_ + 4])], RANGKA).update(roda=ax) for i in range(k) for a in [i * 2 * np.pi / k + .3] for q in [[np.array([xx, ax[0] + p * np.sin(a + b), ax[1] + p * np.cos(a + b)]) for p, b in ((.042, -.30), (r, -w), (r, w), (.042, .30))]]]
    for s in (1, -1): putar((s * .0685, *AD), (s, 0, 0), [(-.02, .036), (-.003, .052), (.003, .052), (.003, .03)], RANGKA, 20, 'dudukan')['roda'] = AD; lubang(s, s * .0683, AD, .120, 6, .13); [putar((s * .070, AD[0] + .121 * np.sin(a), AD[1] + .121 * np.cos(a)), (s, 0, 0), [(0, .0095), (.004, .009), (.004, 1e-9)], ALU, 6, 'baut').update(roda=AD) for a in np.arange(6) * np.pi / 3 + .3]
    putar((-.097, *AB), (-1, 0, 0), [(-.03, .034), (-.004, .046), (.002, .046), (.002, .03)], PELEK, 20, 'dudukan')['roda'] = AB; lubang(-1, -.097, AB, .076, 5, .14)
def garpu():
    L = lambda yy, r, s, d=0: (s * .107, yy, GP(yy) + d, r)
    for s in (1, -1):
        pipa([L(.955, .0265, s), L(.60, .0265, s), L(.598, .0285, s), L(.52, .0285, s), L(.505, .027, s)], (.020, .020, .022, .34, .4), 14, 'garpu'); pipa([L(.515, .0205, s), L(.36, .0205, s)], (.62, .62, .63, .16, .9), 14, 'garpu'); pipa([L(.405, .0225, s), L(.402, .0265, s), L(.31, .0275, s), L(.285, .025, s)], RANGKA, 14, 'garpu')
        putar((s * .107, .955, GP(.955)), (0, 1, -.47), [(0, .0275), (.004, .0275), (.007, .0245), (.007, 1e-9)], (.03, .03, .032, .25, .5), 16, 'kepala'); putar((s * .107, .961, GP(.961)), (0, 1, -.47), [(0, .009), (.002, .008), (.002, 1e-9)], ALU, 8, 'kepala')
        putar((s * .082, *AD), (s, 0, 0), [(0, .030), (.004, .033), (.046, .033), (.050, .029), (.050, .017), (.036, .015), (.036, 1e-9)], RANGKA, 18, 'kaki_garpu'); putar((s * .121, *AD), (s, 0, 0), [(0, .0145), (.006, .0135), (.0065, .008), (.002, .007), (.002, 1e-9)], BAJA, 12)
        # radial caliper on two arms behind the leg
        lempeng(bulat(sis([(1497, 912), (1518, 908), (1546, 916), (1549, 950), (1540, 1000), (1500, 1016), (1489, 1010), (1494, 975), (1506, 945)], .1), .005), s * .058, s * .108, MESIN2, .007, 'kaliper'); lempeng(bulat(sis([(1507, 930), (1533, 932), (1530, 970), (1512, 1000), (1503, 995), (1511, 960)], .1), .004), s * .106, s * .114, MESIN, .004, 'kaliper')
        pipa([(s * .100, *f(1540, 924, .1)[1:], .012), (s * .102, *f(1615, 940, .1)[1:], .013)], RANGKA, 8, 'kaliper'); pipa([(s * .100, *f(1525, 1005, .1)[1:], .012), (s * .102, *f(1625, 985, .1)[1:], .015)], RANGKA, 8, 'kaliper'); baut([(s * .110, *f(a, b, .1)[1:]) for a, b in ((1515, 915), (1498, 1010))], .0075)
        selang([(s * .100, *f(1492, 950, .1)[1:]), (s * .118, *f(1488, 900, .1)[1:]), (s * .118, *f(1474, 810, .1)[1:]), (s * .060, .640, .440), (s * .02, .69, .43)], .0046, KARET)
    for yy, d in ((.935, .046), (.665, .05)):
        a = GP(yy); kulit([[(q[0], yy + e, a - .47 * e + q[1]) for q in bulat([(-.139, .020, .02), (-.139, -.020, .02), (-.095, -.034, .012), (-.035, -d, .012), (.035, -d, .012), (.095, -.034, .012), (.139, -.020, .02), (.139, .020, .02), (.100, .033, .012), (.030, .012, .01), (-.030, .012, .01), (-.100, .033, .012)])] for e in (-.013, .009, .013)], RANGKA, 'segitiga')
    [lempeng(bulat([(.352, .9495), (.365, .9495), (.405, .9465), (.402, .9435)], .002), s * .032, s * .080, MESIN, .001, 'segitiga') for s in (1, -1)]; pipa([(0, .93, GP(.93) - .035, .026), (0, .66, GP(.66) - .035, .030)], RANGKA, 14, 'kepala'); pipa([(-.085, *AD, .011), (.085, *AD, .011)], BAJA, 8, 'as')
    selang([(.17, .905, .40), (.10, .945, .50), (.05, .90, .46), (.04, .80, .40)], .0045, KARET); selang([(-.18, .905, .41), (-.13, .945, .47), (-.06, .90, .46), (-.05, .80, .40)], .0045, KARET); putar((0, .700, .775), (0, -.3, 1), [(-.03, .030), (0, .040), (.010, .038), (.012, .030), (.012, 1e-9)], PLASTIK, 14, 'klakson')
    # mudguard: a ridge in the middle, a pointed front, ears down to the fork
    R = []; uh = lambda V: np.tile([(.80 - Z0) / (Z1 - Z0), .5 + .5 * (Y1 - .60) / (Y1 - Y0)], (len(V), 1)); t = np.array([-1, -.99, -.84, -.5, -.16, 0, .16, .5, .84, .99, 1])
    for q in np.concatenate([[60, 63, 67], np.linspace(73, 146, 11)]): a = np.radians(q); r = np.interp(q, [60, 72, 95, 120, 146], [.327, .331, .326, .321, .325]); w = np.interp(q, [60, 63, 70, 80, 95, 146], [.012, .034, .058, .072, .079, .078]); dl = np.interp(q, [60, 70, 85, 146], [.006, .020, .036, .040]); g = np.interp(np.abs(t), [0, .16, .5, .84, .99, 1], [0, .002, .006, .013, .62 * dl, dl]); S = [(w * b, r - e) for b, e in zip(t, g)]; R.append([(c, AD[0] + d * np.sin(a), AD[1] + d * np.cos(a)) for c, d in S + [(c * .94, d - .004) for c, d in S[::-1]]])
    kulit(R, CAT, 'spatbor', uh(np.zeros((sum(map(len, R)) + 2, 3))))
    TL = [f(1562, 742, .080), f(1660, 748, .080), f(1662, 786, .104), f(1680, 850, .122), (*f(1692, 926, .127), .004), (*f(1655, 921, .128), .004), f(1625, 865, .126), f(1602, 815, .120), f(1588, 780, .108)]; bid(TL, CAT, (1, .25, .15), [f(1625, 785, .110), f(1645, 850, .125)], 'spatbor', h=.04, tepi=.04, uv=uh, bibir=.006)
    bid([f(1595, 740, .084), f(1628, 737, .083), f(1650, 744, .083), f(1618, 758, .090)], HITAM, (1, .3, .1), nama='celah', h=.05, tepi=.05, balik=None, bibir=.001, maju=.003); baut([(s * .131, .399, .721) for s in (1, -1)], .007)
    for s in (1, -1): putar((s * .129, .492, .679), (s, 0, .1), [(0, .026), (.007, .026), (.009, .024)], KILAP, 18, 'pantul'); putar((s * .137, .492, .679), (s, 0, .1), [(0, .0235), (.0018, .022), (.0024, 1e-9)], (.62, .20, .03, .16, 0), 18, 'pantul')

# ---------- tank, seat, tail ----------
def tangki(m):
    # rings along z, half of each from the middle of the top down the +x side: a slightly hollow top, the ridge, a long face to the widest line, a face that goes in again above the seam
    n = lambda *P: (lambda z: np.interp(z, *zip(*sorted(P)))); px = lambda *P: n(*[(f(a, b, .0)[2], f(a, b, .0)[1]) for a, b in P]); pz = lambda *P: n(*[(f(a, b, .17)[2], f(a, b, .17)[1]) for a, b in P])
    at = px((862, 521), (868, 498), (876, 478), (890, 456), (912, 434), (950, 408), (985, 388), (1008, 378), (1060, 378), (1105, 382), (1150, 392), (1200, 406), (1250, 423), (1290, 441), (1308, 455), (1320, 470)); bw = pz((862, 524), (880, 546), (896, 566), (920, 560), (950, 546), (1010, 526), (1060, 517), (1110, 525), (1150, 518), (1230, 503), (1305, 489), (1322, 474))
    le = n((-.194, .045), (-.186, .066), (-.166, .088), (-.134, .106), (-.091, .126), (-.026, .152), (.028, .180), (.082, .206), (.125, .220), (.160, .220), (.190, .206), (.233, .168), (.277, .142), (.298, .120), (.324, .070)); bh = n((-.194, .62), (-.15, .66), (-.09, .70), (0, .74), (.06, .84), (.13, .90), (.20, .88), (.26, .80), (.324, .75)); tr = n((-.194, .008), (-.12, .014), (-.05, .016), (.05, .022), (.13, .026), (.20, .024), (.25, .018), (.324, .012))
    lb = n((-.194, .20), (-.12, .20), (0, .24), (.07, .42), (.13, .52), (.25, .45), (.324, .40)); ck = n((-.194, .002), (-.12, .010), (-.02, .012), (.07, .003), (.12, 0), (.324, 0)); lw = n((-.194, .97), (-.12, .93), (0, .92), (.13, .92), (.25, .97), (.324, .98)); zz = np.concatenate([[-.194, -.190, -.182, -.170, -.150, -.125, -.095, -.06, -.02, .02, .055, .085, .11, .13, .155, .18, .205, .23, .26, .285, .303, .315, .324]])
    def ring(z, e=0):
        t, w, b = at(z), le(z), min(bw(z), at(z) - .012); S = np.array([w * bh(z), t - tr(z)]); W = np.array([w, b + (S[1] - b) * lb(z)]); B = np.array([w * lw(z), b]); H = [np.array([0, t]), np.array([S[0] * .52, t - tr(z) * .30])]
        K = (S + W) / 2 - np.array([ck(z), 0])  # the hollow for the knee
        for a, c, d, r in ((H[1], S, K, .004), (S, K, W, .02), (K, W, B, .012)): u, v = a - c, d - c; lu, lv = np.linalg.norm(u), np.linalg.norm(v); H += [c + u / lu * min(r, lu * .4), c + v / lv * min(r, lv * .4)]
        H = np.array(H + [B]); d = np.gradient(H, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; H = H + e * np.column_stack([-d[:, 1], d[:, 0]]); H[0, 0] = 0; return np.column_stack([H, np.full(len(H), z)])
    R = [(lambda h: np.vstack([h, h[:0:-1] * [-1, 1, 1]]))(ring(z)) for z in zz]; V = np.vstack(R + [[R[0].mean(0)], [R[-1].mean(0)]]); kulit(R, CAT, 'tangki', uvsisi(V + [0, .062, 0]))
    zt = .030; yt = at(zt); donor(m, X_K(m, 93), lambda V: np.column_stack([np.zeros(len(V)), np.full(len(V), yt + .004 - .985), np.full(len(V), zt - .09)]) * 1, (.03, .03, .032, .4, .3), nama='tutup_tangki'); c = out[-1]['V'].mean(0); out[-1]['V'] += np.array([0, 0, zt - c[2]]); putar((0, yt - .004, zt), (0, 1, 0), [(0, .056), (.0052, .056), (.0066, .053), (.0066, 1e-9)], (.52, .52, .53, .28, .8), 28, 'tutup_tangki')
    putar((0, yt - .002, zt), (0, 1, 0), [(.004, .040), (.0072, .039), (.0074, 1e-9)], (.03, .03, .032, .45, .2), 24, 'tutup_tangki'); kotak((0, .60, .05), (.24, .26, .40), 0, HITAM); kotak((0, .74, .04), (.30, .10, .30), 0, HITAM); kotak((0, .885, .335), (.16, .03, .05), -10, RANGKA); baut([], .01)
def jok():
    def bantal(zz, top, bot, wid, e=3., bahu=None):
        t, b, w = garis(top), garis(bot), garis(wid); a = np.radians([-150, -90, -30, -4, 12, 28, 46, 68, 90, 112, 134, 152, 168, 184]); R = []
        for z in zz: T, B, W = t(z), b(z), w(z); c = B + .45 * (T - B); cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (T - c) * np.abs(sn) ** (2 / e), c - (c - B) * np.abs(sn) ** .5); x = W * np.sign(cs) * np.abs(cs) ** (2 / e); R.append(np.column_stack([x, y, np.full(len(a), z)]))
        kulit(R, JOK, 'jok')
    P = lambda *L: [f(a, b, 0.)[:0:-1] for a, b in L]
    bantal(np.concatenate([[-.186, -.190, -.198], np.linspace(-.215, -.52, 16), [-.535, -.548, -.553]]), P((872, 530), (868, 523), (860, 521), (800, 519), (750, 511), (700, 500), (650, 487), (620, 477), (600, 468), (585, 459), (570, 454), (555, 456), (543, 463)), P((872, 560), (860, 585), (800, 590), (740, 578), (660, 545), (600, 532), (570, 505), (543, 475)), [(-.186, .100), (-.20, .108), (-.24, .112), (-.30, .122), (-.38, .142), (-.46, .163), (-.52, .168), (-.553, .150)], 3.2)
    bantal(np.concatenate([[-.548, -.552, -.560, -.575], np.linspace(-.595, -.82, 9), [-.842, -.852]]), P((548, 450), (544, 440), (536, 420), (520, 388), (505, 373), (478, 365), (430, 355), (350, 343), (300, 336), (280, 333), (276, 336)), P((548, 462), (530, 440), (490, 414), (440, 392), (350, 365), (276, 346)), [(-.548, .050), (-.552, .058), (-.575, .085), (-.60, .102), (-.63, .108), (-.67, .104), (-.76, .076), (-.84, .046), (-.852, .040)], 3.6)
    kulit([[(x, y, -.608 + d) for x, y in cincin(.108, .0185, 14, 3.2, y=f(495, 383, 0)[1])] for d in (-.012, .012)], PLASTIK, 'tali_jok')
def ekor():
    GR = [(285, 353, .046), (340, 377, .097), (390, 401, .137), (447, 425, .1685), (480, 431, .160), (501, 445, .152)]  # the ridge from the tip to the corner beside the pillion seat
    bid([f(*p) for p in GR + [(520, 455, .118), (546, 472, .080), (545, 462, .068), (520, 428, .088), (485, 412, .106), (440, 391, .108), (350, 364, .072)]], CAT, (.55, .84, 0), nama='ekor', h=.035, tepi=.034, bibir=.006)
    bid([f(*p) for p in GR[:5] + [(500, 447, .154), (493, 452, .163), (530, 490, .173), (568, 530, .178), (590, 538, .178), (665, 546, .170), (740, 580, .148), (797, 589, .112, ), (742, 606, .130), (722, 623, .130), (672, 596, .150), (592, 598, .154), (575, 590, .150), (540, 566, .146), (430, 470, .129), (340, 396, .083)]], CAT, (1, 0, -.12), [f(500, 500, .181), f(560, 560, .176), f(600, 560, .184), f(545, 525, .186), f(680, 575, .168), f(400, 425, .145)], 'ekor', h=.032, tepi=.030, bibir=.010)
    bid([f(*p) for p in ((500, 449, .142), (520, 456, .112), (546, 473, .080), (572, 506, .110), (602, 530, .140), (664, 545, .150), (590, 537, .166), (568, 529, .166), (530, 489, .161), (495, 452, .151))], PLASTIK, (.8, .6, 0), nama='trim', h=.05, tepi=.05, balik=None)
    # black underside, its end round the lamp stands on a slant
    k = lambda a, b, x: f(a, b, x); R = [[k(700, 560, .125), k(700, 600, .125), k(690, 632, .110)], [k(560, 480, .130), k(552, 560, .137), k(545, 575, .110)], [k(440, 400, .105), k(432, 468, .122), k(418, 494, .085)], [k(350, 362, .068), k(345, 398, .082), k(345, 452, .070)], [k(292, 342, .050), k(318, 392, .080), k(330, 440, .066)], [k(262, 333, .044), k(312, 412, .086), k(312, 431, .058)], [k(240, 331, .036), k(300, 402, .072), k(300, 424, .050)]]
    kulit([[tuple(p) for p in r] + [(-x, y, z) for x, y, z in r[::-1]] for r in R], PLASTIK, 'buntut')
    P = [(0, 1.012, -.898), (.019, 1.012, -.897), (.027, .990, -.884), (.046, .967, -.850), (.099, .943, -.784), (.060, .921, -.806), (0, .934, -.840)]; el = lambda V: np.column_stack([EKOR[0] + EKOR[2] * np.clip(.5 + V[:, 0] / .2, .01, .99), EKOR[1] + EKOR[3] * np.clip((1.02 - V[:, 1]) / .105, .01, .99)])
    bid(P, (.50, .010, .012, .14, 0), (0, .35, -.94), nama='lampu_belakang', h=.03, tepi=.03, uv=el, balik=None, bibir=.012)
    for s in (1, -1): jala([[f(243, 330, .036), f(262, 355, .046), f(300, 388, .078), f(347, 414, .104)], [(.018, 1.016, -.899), (.029, .994, -.886), (.048, .971, -.852), (.101, .946, -.785)]], PLASTIK, 'buntut', (.2, .8, -.6)); break
    jala([[(0, f(243, 330, 0)[1] + .001, f(243, 330, 0)[2]), f(243, 330, .036)], [(0, 1.016, -.900), (.018, 1.016, -.899)]], PLASTIK, 'buntut', (0, .5, -1)); jala([[(0, .934, -.840), (.060, .921, -.806), (.101, .940, -.782)], [(0, .905, -.812), (.055, .900, -.790), (.090, .918, -.770)]], PLASTIK, 'buntut', (0, -.3, -1))
    # holder of the number plate with its lamp, indicators, reflector
    P = [(405, 470, .036, .016), (340, 478, .036, .020), (270, 492, .036, .022), (200, 502, .034, .022), (165, 502, .028, .018), (150, 505, .025, .010), (127, 510, .020, .006)]; kulit([[(x, f(a, b, 0)[1] + y, f(a, b, 0)[2]) for x, y in bulat([(-w * .6, h), (-w, -h * .1), (-w * .8, -h), (w * .8, -h), (w, -h * .1), (w * .6, h)], .004)] for a, b, w, h in P], PLASTIK, 'gantungan')
    lempeng(bulat(sis([(240, 505), (222, 525), (190, 585), (160, 600), (120, 664), (114, 660), (155, 590), (165, 520), (190, 500)], 0), .004), -.045, .045, PLASTIK, .004, 'gantungan'); kotak((0, f(161, 548, 0)[1], f(155, 548, 0)[2]), (.070, .030, .012), 0, MERAH); kotak((0, f(140, 508, 0)[1] - .006, f(140, 508, 0)[2]), (.034, .006, .022), 0, (.7, .7, .66, .3, 0))
    for s in (1, -1):
        c = np.array([s * .128, .838, -.905]); pipa([(s * .030, .845, -.895, .012), (s * .085, .840, -.900, .010)], PLASTIK, 8); O = bulat([(-.046, .006), (-.040, -.013), (.036, -.013), (.050, .001), (.036, .013), (-.040, .013)], .003)
        for D, mt in ((((.022, .6), (.012, .92), (0, 1), (-.006, 1)), PLASTIK), (((-.005, .97), (-.012, .92), (-.015, .75)), (.42, .30, .20, .10, .1))): kulit([[c + np.array([s * p[0] * k_, p[1] * k_, e + abs(p[0]) * .15]) for p in O] for e, k_ in D], mt, 'sein')

# ---------- frame, swing arm, foot rests, chain ----------
def rangka(m):
    gb = AB[0] - .3; mundur = AB[1] + .70
    dua(bulat(sis([(846, 640), (875, 640), (912, 660), (980, 690), (1010, 720), (975, 738), (928, 752), (914, 780), (913, 985), (870, 988), (866, 860), (848, 728)], .12), .006), .096, .138, RANGKA, .008, 'rangka'); dua(bulat(sis([(905, 660), (1000, 660), (1160, 640), (1300, 600), (1310, 640), (1180, 700), (1020, 722), (960, 735)], .13), .008), .100, .150, RANGKA, .008, 'rangka')
    dua(bulat(sis([(880, 870), (912, 850), (916, 905), (905, 985), (872, 985), (866, 930)], .15), .008), .130, .152, RANGKA, .006, 'rangka'); [putar((s * .150, .425, -.145), (s, 0, 0), [(0, .036), (.004, .034), (.005, .021), (.010, .020), (.010, .010), (.004, .009), (.004, 1e-9)], MESIN, 18, 'poros') for s in (1, -1)]; [putar((s * .155, .425, -.145), (s, 0, 0), [(0, .019), (.006, .018), (.006, .010), (.002, .009), (.002, 1e-9)], ALU, 6, 'poros') for s in (1, -1)]
    dua(bulat(sis([(575, 588), (680, 596), (725, 622), (850, 640), (850, 700), (835, 735), (800, 722), (745, 672), (640, 634), (612, 612)], .11), .008), .088, .116, RANGKA, .006, 'subrangka'); baut([(s * x, y, z) for s in (1, -1) for x, y, z in ((.138, .665, -.186), (.139, f(850, 855, .14)[1], f(850, 855, .14)[2]), (.139, f(861, 926, .14)[1], f(861, 926, .14)[2]))], .010, ALU)
    for s in (1, -1):
        A = f(805, 838, .150); B = f(793, 872, .150); pipa([(s * .132, *f(850, 855, .14)[1:], .012), (s * .150, *A[1:], .009)], RANGKA, 8); pipa([(s * .132, *f(861, 926, .14)[1:], .012), (s * .150, *f(775, 900, .15)[1:], .011), (s * .150, *B[1:], .009)], RANGKA, 8)
        O = bulat(sis([(692, 772), (702, 768), (790, 806), (818, 822), (823, 838), (806, 846), (799, 852), (797, 872), (780, 879), (728, 845)], .16), .005); lempeng(O, s * .159, s * .163, ALU, .0015, 'pelat_tumit'); [lempeng(sis(q, .16), s * .1632, s * .1634, HITAM, .0002, 'celah', False) for q in ([(716, 786), (720, 784), (737, 796), (733, 800)], [(710, 795), (714, 793), (728, 808), (722, 811)], [(745, 800), (750, 799), (756, 808), (751, 812)], [(731, 820), (736, 818), (744, 826), (738, 828)])]; baut([(s * .163, *A[1:]), (s * .163, *B[1:])], .008, ALU)
        pipa([(s * .168, .392, -.318, .011), (s * .176, .392, -.318, .0135), (s * .262, .398, -.322, .0115), (s * .272, .399, -.322, .009)], ALU, 8, 'pijakan'); kotak((s * .162, .393, -.316), (.030, .030, .036), 0, ALU, .004, 'pijakan'); pipa([(s * .262, .396, -.322, .0035), (s * .266, .362, -.326, .0035)], ALU, 5, 'pijakan')
        # hanger of the passenger's foot with the folded peg
        U1, U2, HB = np.array(f(657, 607, .125)) * [s, 1, 1], np.array(f(729, 652, .124)) * [s, 1, 1], np.array([s * .186, *f(524, 727, .186)[1:]]); pipa([(*U1, .015), (*(U1 * .75 + HB * .25), .0115), (*(U1 * .25 + HB * .75), .0105), (*HB, .013)], RANGKA, 7, 'gantungan_kaki'); pipa([(*U2, .015), (*(U2 * .75 + HB * .25), .0115), (*(U2 * .25 + HB * .75), .0105), (*HB, .013)], RANGKA, 7, 'gantungan_kaki'); baut([(U1[0] + s * .013, *U1[1:]), (U2[0] + s * .013, *U2[1:])], .0095, ALU, .006)
        a, b = np.array([s * .196, *f(530, 740, .19)[1:]]), np.array([s * .205, *f(488, 660, .2)[1:]]); kulit([[p + np.array([x, 0, 0]) + np.array([0, .35, .93]) * z for x, z in ((-.011, -.009), (.011, -.009), (.011, .009), (-.011, .009))] for p in (a, a * .5 + b * .5, b)], ALU, 'pijakan_belakang'); kotak(HB + [s * .006, -.004, .006], (.024, .034, .034), 20, RANGKA, .004, 'pijakan_belakang')
    # rear brake pedal on the right, gear lever with its rod on the left
    lempeng(bulat(sis([(752, 898), (775, 905), (862, 966), (866, 980), (856, 985), (765, 925), (745, 915)], .17), .004), -.166, -.176, ALU, .003, 'pedal'); kotak((-.192, *f(861, 976, .19)[1:]), (.040, .012, .020), 0, ALU, .003, 'pedal'); lempeng(bulat(sis([(1152, 966), (1225, 946), (1233, 920), (1246, 920), (1248, 948), (1225, 958), (1156, 975)], .17, l), .004), .166, .175, ALU, .003, 'pedal'); pipa([(.172, *l(1154, 971, .17)[1:], .0085), (.215, *l(1154, 971, .17)[1:], .0085)], KARET, 8, 'pedal'); pipa([(.168, *l(1085, 984, .17)[1:], .0045), (.168, *l(1150, 972, .17)[1:], .0045)], RANGKA, 6, 'pedal')
    # swing arm: two deep plates with a crescent of bare metal, joined in front of the wheel; axle blocks
    SW = lambda x: bulat(sis([(1140, 850), (1240, 822), (1335, 765), (1370, 752), (1420, 765), (1480, 805), (1600, 895), (1648, 928), (1662, 962), (1652, 996), (1570, 994), (1400, 966), (1270, 936), (1140, 915)], x, l), .010)
    dua(SW(.13), .118, .148, RANGKA, .008, 'lengan'); dua(bulat(sis([(1352, 768), (1392, 782), (1417, 812), (1417, 842), (1395, 870), (1350, 888), (1300, 890), (1345, 874), (1378, 850), (1388, 824), (1378, 796)], .15, l), .003), .146, .1505, (.055, .055, .058, .34, .35), .002, 'lengan'); dua(bulat(sis([(1250, 822), (1345, 806), (1386, 826), (1372, 852), (1340, 872), (1250, 880)], .15, l), .006), .146, .1486, PLASTIK, .001, 'lengan'); kotak((0, .42, -.345), (.26, .13, .10), 0, RANGKA, .008, 'lengan')
    dua(bulat([(-.745, .345), (-.660, .345), (-.655, .285), (-.745, .28)], .006), .146, .154, PLASTIK, .003, 'as_belakang'); [kotak((s * .156, AB[0], AB[1]), (.010, .042, .040), 0, ALU, .003, 'as_belakang') for s in (1, -1)]; [putar((s * .160, *AB), (s, 0, 0), [(0, .0165), (.008, .0165), (.008, .010), (.002, .009), (.002, 1e-9)], ALU, 6) for s in (1, -1)]; pipa([(-.13, *AB, .012), (.13, *AB, .012)], BAJA, 8)
    R = []
    for a in np.radians(np.linspace(100, 8, 17)): q = np.degrees(a); r = np.interp(q, [8, 40, 66, 100], [.352, .346, .343, .338]); w = .100 * np.interp(q, [8, 20, 66, 100], [.9, 1, 1, .8]); t = np.linspace(-1, 1, 7); S = [(w * b, r - .055 * abs(b) ** 3) for b in t]; R.append([(c, AB[0] + d * np.sin(a), AB[1] + d * np.cos(a)) for c, d in S + [(c * .95, d - .004) for c, d in reversed(S)]])
    kulit(R, PLASTIK, 'spatbor_belakang'); lempeng(bulat(sis([(1500, 832), (1610, 842), (1722, 868), (1640, 878), (1560, 872), (1490, 846)], .1, l), .004), .104, .118, PLASTIK, .003, 'tutup_rantai')
    A, B = np.array([0, .60, -.265]), np.array([0, .33, -.235]); pipa([(*A, .02), (*(A * .5 + B * .5), .02), (*(A * .49 + B * .51), .010), (*B, .010)], MESIN, 8); t = np.linspace(0, 1, 40); g = t * 6 * 2 * np.pi; d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.12 + .8 * a) + .036 * (u * np.cos(b) + v * np.sin(b))), .0065) for a, b in zip(t, g)], (.045, .30, .02, .35, .1), 4, 'per'); putar((.095, *l(1246, 752, .1)[1:]), (1, 0, 0), [(-.06, .024), (.03, .024), (.034, .021), (.035, .016), (.034, 1e-9)], MESIN, 16, 'tabung'); putar((.127, *l(1246, 752, .1)[1:]), (1, 0, 0), [(0, .018), (.003, .017), (.003, 1e-9)], ALU, 16, 'tabung')
    putar((-.128, *f(957, 800, .13)[1:]), (0, 1, 0), [(0, .010), (.004, .014), (.030, .016), (.031, .017), (.046, .017), (.049, .014), (.049, 1e-9)], (.62, .58, .46, .35, 0), 12, 'minyak_rem')
    pipa([(.118, *l(1130, 1015, .12)[1:], .014), (.140, *l(1180, 1016, .14)[1:], .011), (.150, *l(1345, 1005, .15)[1:], .0095)], RANGKA, 8, 'standar'); pipa([(.150, *l(1345, 1010, .15)[1:], .017), (.158, *l(1352, 1000, .15)[1:], .017)], RANGKA, 6, 'standar'); kotak((.112, *l(1128, 1016, .12)[1:]), (.03, .05, .05), 0, RANGKA)
    donor(m, X_K(m, 32), (-.004, gb, mundur), (.40, .40, .41, .38, .75), AB, 'gir'); donor(m, X_K(m, 45, 50, 177, 179), (-.026, gb, mundur), MESIN, nama='kaliper'); C.rantai((.398, -.080)); out[-1]['V'][:, 0] += .008

# ---------- engine and exhaust ----------
def mesin():
    P_ = lambda L, x=.13, g=f: bulat(sis(L, x, g), .010); kotak((0, .60, .03), (.17, .14, .30), 0, HITAM)
    lempeng(P_([(870, 990), (905, 870), (925, 800), (1040, 770), (1140, 760), (1215, 800), (1225, 900), (1180, 975), (1060, 1040), (900, 1050)]), -.118, .118, MESIN, .012, 'karter'); a = 26; ABU = (.05, .05, .053, .45, .5); d = lambda h, q=0., x=0.: (x, .545 + h * np.cos(np.radians(a)) - q * np.sin(np.radians(a)), .115 + h * np.sin(np.radians(a)) + q * np.cos(np.radians(a)))
    kotak(d(-.01), (.33, .13, .15), a, ABU, .008, 'silinder'); kotak(d(.085), (.35, .085, .165), a, MESIN2, .010, 'kepala_silinder'); kotak(d(.145), (.34, .045, .15), a, MESIN, .014, 'tutup_klep'); baut([(s * .176, *d(.085, q)[1:]) for s in (1, -1) for q in (-.06, 0, .06)], .006)
    # right side: clutch cover, starter gears, pulse cover
    lempeng(P_([(935, 850), (960, 815), (1010, 812), (1050, 850), (1085, 900), (1080, 960), (1030, 1000), (940, 1000), (915, 930)]), -.115, -.142, MESIN, .008, 'tutup_mesin', False); c = f(995, 922, .15); putar((-.140, *c[1:]), (-1, 0, 0), [(0, .092), (.010, .090), (.018, .082), (.021, .070), (.020, .064), (.024, .058), (.026, .026), (.024, .022), (.024, 1e-9)], MESIN2, 28, 'kopling'); [kotak((-.1655, c[1] + .046 * np.sin(b), c[2] + .046 * np.cos(b)), (.004, .005, .040), -np.degrees(b), MESIN, .0015, 'kopling') for b in np.radians(np.arange(7) * 51.4 + 12)]
    lempeng(P_([(1060, 800), (1085, 778), (1130, 778), (1160, 800), (1200, 830), (1205, 880), (1180, 925), (1120, 945), (1080, 920), (1060, 860)]), -.115, -.150, MESIN, .008, 'tutup_mesin', False); c = f(1103, 823, .15); putar((-.148, *c[1:]), (-1, 0, 0), [(0, .046), (.012, .045), (.016, .040), (.017, .012), (.015, .010), (.015, 1e-9)], MESIN2, 22, 'pompa'); c = f(1120, 890, .15); putar((-.148, *c[1:]), (-1, 0, 0), [(0, .017), (.004, .016), (.0045, 1e-9)], MESIN, 14, 'pompa')
    baut([(-.150, *f(a_, b_, .15)[1:]) for a_, b_ in ((1076, 791), (1129, 791), (1060, 829), (1140, 844), (1186, 844), (1078, 863), (1091, 863), (1072, 877), (1178, 888), (1100, 928))] + [(-.142, *f(a_, b_, .14)[1:]) for a_, b_ in ((948, 809), (997, 809), (1041, 838), (926, 857), (921, 918), (922, 975))], .0068, ALU, .005)
    # left side: generator, sprocket cover, water pump and its hoses
    c = l(905, 872, .15); lempeng(P_([(840, 850), (870, 815), (930, 808), (985, 835), (1000, 900), (960, 960), (890, 965), (845, 920)], .13, l), .115, .140, MESIN, .008, 'tutup_mesin', False); putar((.138, *c[1:]), (1, 0, 0), [(0, .076), (.014, .074), (.021, .068), (.023, .050), (.023, 1e-9)], MESIN2, 26, 'magnet'); lempeng(P_([(858, 868), (872, 862), (965, 885), (968, 910), (948, 912), (862, 888)], .16, l), .159, .164, MESIN, .002, 'magnet'); baut([(.140, *l(a_, b_, .14)[1:]) for a_, b_ in ((840, 875), (866, 838), (905, 825), (944, 838), (969, 916), (875, 945), (905, 952))], .0068, ALU, .005)
    lempeng(P_([(1005, 830), (1085, 820), (1105, 850), (1100, 950), (1050, 965), (1000, 930)], .13, l), .100, .132, MESIN2, .010, 'tutup_gir', False); lempeng(P_([(1030, 860), (1085, 850), (1088, 930), (1050, 935)], .13, l), .131, .135, MESIN, .002, 'tutup_gir'); c = l(976, 968, .13); putar((.112, *c[1:]), (1, 0, 0), [(0, .034), (.014, .033), (.020, .026), (.020, 1e-9)], MESIN2, 18, 'pompa'); baut([(.134, *l(a_, b_, .13)[1:]) for a_, b_ in ((1028, 943), (1052, 808))], .0068, ALU)
    selang([(.134, *l(978, 965, .13)[1:]), (.150, *l(990, 900, .15)[1:]), (.150, *l(988, 830, .15)[1:]), (.140, *l(930, 795, .14)[1:]), (.130, *l(850, 790, .13)[1:])], .0125, KARET, 8); [pipa([(.140 + e, *l(a_, 795, .14)[1:], .0145), (.140 + e, *l(a_ + 8, 796, .14)[1:], .0145)], ALU, 8, 'klem') for a_, e in ((896, 0), (934, 0))]; putar((.105, *l(990, 775, .1)[1:]), (1, 0, 0), [(0, .032), (.022, .031), (.026, .026), (.026, 1e-9)], MESIN, 16); selang([(-.120, .60, .02), (-.150, *f(1060, 775, .15)[1:]), (-.150, *f(1000, 800, .15)[1:]), (-.150, *f(958, 850, .15)[1:])], .006, KARET, 6); selang([(.12, .56, -.02), (.125, .50, -.08), (.12, .44, -.10)], .006, KARET, 5)
    # radiator with its side tanks, oil cooler below, the dark wall behind the nose
    a = 14; c = np.array([0, .545, .395]); ey, ez = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); tt = lambda x, y, z: c + np.array([x, 0, 0]) + ey * y + ez * z; AR = (.05, .05, .052, .45, .4)
    kotak(c, (.33, .25, .028), a, AR, .003, 'radiator'); p = X._isi('kisi_radiator', [tt(*q) for q in ((-.150, -.118, .0152), (.150, -.118, .0152), (.150, .118, .0152), (-.150, .118, .0152))], [[0, 1, 2], [0, 2, 3]], (.075, .075, .078, .6, .2), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]]); [kotak(tt(s * .160, 0, .002), (.024, .25, .036), a, MESIN, .005) for s in (1, -1)]
    lempeng(bulat([(.40, .70), (.44, .70), (.60, .745), (.80, .752), (.80, .760), (.60, .765), (.40, .735)], .006), -.15, .15, PLASTIK, .003, 'dinding')
def knalpot():
    # four header pipes, the collector under the engine, the box in front of the rear wheel, the link to the silencer
    TB = (.30, .27, .235, .34, .8)
    for i, x in enumerate((-.135, -.045, .045, .135)): x1 = (-.054, -.018, .018, .054)[i]; P = kurva([(x, .555, .235), (x, .520, .300), (x * .95, .450, .335), (x * .75, .330, .315), (x1 * 1.15, .225, .265), (x1, .185, .180), (x1, .180, .110)], 2); pipa([(*p, .0185) for p in P], TB, 8, 'pipa_knalpot')
    ABJ = (.36, .34, .31, .33, .85); kulit([[(x, y, z) for x, y in bulat([(-w, .180 + h), (-w, .180 - h), (w, .180 - h), (w, .180 + h)], .014)] for z, w, h in ((.150, .070, .024), (.105, .085, .036), (-.075, .085, .038), (-.115, .050, .026))], ABJ, 'ruang_knalpot'); [pipa([(x, .180, z, .0) if 0 else (x, .180, z, .003) for x in (-.086, .086)], ABJ, 4, 'ruang_knalpot') for z in ()]
    kulit([[(x, y, z) for x, y in bulat([(-w, .33), (-w, b), (w, b), (w, .33)], .018)] for z, w, b in ((-.285, .070, .165), (-.297, .078, .150), (-.372, .078, .148), (-.390, .070, .165))], ABJ, 'ruang_knalpot'); pipa([(0, .185, -.10, .024), (0, .195, -.20, .024), (0, .22, -.29, .024)], ABJ, 10, 'pipa_knalpot'); P = kurva([(-.06, .26, -.35), (-.115, .285, -.40), (-.150, .305, -.44), (-.168, .325, -.48)], 3); pipa([(*p, .0225) for p in P], ABJ, 10, 'pipa_knalpot'); pipa([(*P[4], .027), (*P[6], .027)], ALU, 10, 'klem')
    # the silencer: a triangle in section, its end and its shield; stations are (X, Y) of the upper and the lower edge, x of the inner and the outer side
    UV_ = bulat([(.085, 1.), (.60, 1.), (.94, .915), (1., .77), (.83, .38), (.61, .09), (.46, 0.), (.12, .05), (.01, .33), (0., .79)], .05, 2); ring = lambda a, b, xi, xo, k=1., e=0.: (lambda A, B: [tuple((np.array([-(xi + (xo - xi) * (.5 + (u - .5) * k)), *(B[1:] + (A[1:] - B[1:]) * (.5 + (v - .5) * k))]))) for u, v in UV_])(np.array(f(*a, .23)), np.array(f(*b, .23)))
    HT = (.020, .020, .021, .42, .15); S = [((331, 688), (256, 822), .178, .284), ((400, 716), (345, 862), .176, .286), ((470, 746), (412, 896), .172, .286), ((530, 784), (505, 940), .164, .276)]; kulit([ring(*s) for s in S], HT, 'knalpot')
    T_ = [((462, 736), (440, 915), .168, .291), ((474, 742), (450, 920), .166, .293), ((560, 796), (535, 958), .152, .278), ((612, 832), (592, 976), .140, .256), ((650, 868), (645, 985), .130, .226), ((700, 926), (694, 980), .122, .188), ((728, 958), (716, 974), .124, .170)]; kulit([ring(*s) for s in T_], (.017, .017, .018, .52, .05), 'pelindung_knalpot')
    for i in range(3): q = [((340 + 0 * i, 762 + 14 * i), (520, 850 + 14 * i))]; a, b = (np.array(f(*p, .29)) for p in q[0]); k_ = .74 - .15 * i; xo = lambda t: .178 + (.286 - .178) * float(np.interp(k_, [.38, .77], [.83, 1.])) + .0008; pipa([(-xo(0), a[1], a[2], .0022), (-xo(1), b[1], b[2], .0022)], (.03, .03, .031, .5, .1), 4, 'knalpot')
    baut([(-.262, *f(580, 922, .26)[1:])], .011, MESIN); BJ = (.50, .49, .48, .24, .88)
    kulit([ring((334, 690), (258, 823), .1775, .2845, 1.012), ring((330, 687), (254, 821), .177, .285, 1.02), ring((303, 673), (229, 808), .178, .284, 1.0), ring((292, 676), (226, 797), .183, .278, .93), ring((296, 690), (238, 797), .190, .270, .80)], BJ, 'ujung_knalpot')
    kulit([ring((288, 694), (232, 792), .193, .268, .74), ring((284, 692), (228, 790), .194, .267, .72), ring((292, 700), (240, 794), .200, .260, .60)], (.34, .335, .33, .3, .85), 'ujung_knalpot'); kulit([ring((289, 702), (237, 788), .202, .258, .62), ring((286, 701), (234, 786), .202, .258, .60)], HITAM, 'ujung_knalpot')
    pipa([(-.200, *f(500, 750, .2)[1:], .014), (-.180, *f(520, 735, .2)[1:], .011)], RANGKA, 8, 'gantungan_knalpot')

# ---------- together ----------
def simpan():
    KEL = {}; rata = {k: ((q ** 2.2).mean((0, 1)) @ [.3, .6, .1]) for k, q in tambal().items()}; L = None  # panels with a drawing are smoothed together, every other part by itself
    for i, p in enumerate(out): KEL.setdefault(p['name'] if p['name'] in BERGAMBAR | BUTA else i, []).append(p)
    for kk, P in KEL.items():
        V, UV, C_, RM, WH, F = [], [], [], [], [], []; n = 0
        for p in P: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(np.array(p['UV']) * (1 if p['name'] in BERGAMBAR else .5)); C_.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(np.array(p['F']) + n); n += k  # the picture of tools/xsr.py fills the first quarter
        V, UV, C_, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C_, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; q = X.halus(dict(V=V, UV=UV, C=C_, RM=RM, WH=WH, F=F)); p = P[0]
        if isinstance(kk, int) and np.allclose(p['UV'], X.PUTIH) and p['name'] not in ('sein', 'pantul') and not p['name'].startswith('kisi'): q = ausi(q, p, kk, rata)
        elif p['name'] == 'spatbor': a = np.clip((.02 + .22 * np.clip((.60 - q['V'][:, 1]) / .25, 0, 1)) * (1 + .5 * awan(q['V'], 41, 22)), 0, .45)[:, None]; q['C'][:, :3] = q['C'][:, :3] * (1 - a) + np.array([.95, .62, 1.6]) * a * .55  # dust on the ears
        elif p['name'].startswith('roda'): q['C'][:, :3] = q['C'][:, :3] * 1.75 + [.006, .004, .001]  # the tread, made up for its darker picture
        L = kd.join(L, q) if L else q
    lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_zx6r', [L], gambar(), size); print('p_zx6r:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv:  # the points of DUDUK.zx6r.potong in modif.js: one on each loose part of the silencer, the corner farthest from all other parts
        N = ('knalpot', 'pelindung_knalpot', 'ujung_knalpot', 'gantungan_knalpot'); bk = lambda p: p['name'] in N or (p['name'] == 'baut' and abs(p['V'][:, 0].mean() + .264) < .01); S = [p for p in out if bk(p)]; O = np.vstack([p['V'] for p in out if not bk(p)]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:  # the parts that touch the road first when leaning
        for y, k in sorted((min((v[1] / abs(v[0]) if abs(v[0]) > .05 else 9) for v in p['V']), p['name']) for p in out if p['roda'] is None)[:8]: print('  lean', round(float(np.arctan(y)), 3), k)
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__':
    m = Motor('naked'); roda(); garpu(); fairing(); kokpit(m); tangki(m); jok(); ekor(); rangka(m); mesin(); knalpot(); simpan()
