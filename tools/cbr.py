# Builds the Honda CBR250R of 2014 (jalan-desa/assets/models/p_cbr.glb and .jpg) after six photographs. Needs nothing outside the repository.
#
#   python -P tools/cbr.py  and then  python -P tools/cat_motor.py cbr
#
# The building blocks and the picture of tyres, chain and discs come from tools/xsr.py. From the game's own "Neo Retro 900" (p_naked.glb, "Three Cylinder Naked
# Street Bike" by Jamie Hamel-Smith, CC BY 4.0) it takes levers, switches, grips, rear caliper, rear sprocket and tank cap. All else is built here in metres
# (nose at +z, y = 0 at the road, +x the left side). The positions were found with one camera fit over all six photographs (33 points seen in two to seven of
# them), the outlines in z and y were read off the two side photographs after laying them on the plane of the panels. No maker's name is on the bike.
# The fairing is a surface r(angle, y) round an upright axis at z = ZC, smooth through measured points; a panel is an outline cut out of it.
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import Delaunay
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X
from xsr import pipa, putar, kurva, selang, bulat, ciut, lempeng, kulit, pita, kotak, baut, cincin, garis, halus_, cakram, arahkan, donor, out, PLASTIK, RANGKA, MESIN, MESIN2, KARET, JOK, BAN, PELEK, ALU, BAJA, KROM, HITAM, KILAP, AMBER, MERAH
from cat_motor import Motor

AD, AB = np.array([.293, .690]), np.array([.313, -.690])  # axles: y, z
CAT = (1., 1., 1., .27, .06)  # the paint; its colours are in the picture. Nothing else has this pair of roughness and metalness, tools/cat/cbr.json asks for it
CATMERAH = (.56, .012, .024, .27, .06)  # painted parts that are plain red in the bike's own livery
GELAP = (.021, .021, .023, .5, 0)  # the dark covers between tank, seat and fairing
Z0, Z1, Y0, Y1 = -.95, .80, .17, 1.02  # the part of the side view that the lower half of the picture shows
sisi_uv = lambda V: np.column_stack([np.clip((V[:, 2] - Z0) / (Z1 - Z0), .002, .998), .5 + .5 * np.clip((Y1 - V[:, 1]) / (Y1 - Y0), .004, .996)])
LAMPU = (.505, .005, .245, .245)  # place of the headlamp in the picture: u, v, width, height; it covers x 0 to .24 and y .72 to .94

# ---------- wear ----------
# A used bike in good care. Three layers, no shader work: patches of the picture for the parts that have no drawing of their own (TAMBALAN, laid on by ausi() as flat projections, in
# metres, every part at a place of its own), dust, rubbed edges and uneven gloss in the corner colours and roughness, and road dust drawn on the low panels of the livery.
# All noise has a fixed seed. Under a chosen colour the painted panels lose the picture, so they are clean then.
TAMBALAN = dict(umum=(516, 262, 1018, 508), jok=(4, 756, 372, 886), karet=(4, 892, 372, 1018), logam=(780, 134, 1018, 250), terang=(862, 136, 1016, 248))  # pixels: x0, y0, x1, y1
SKALA = 480  # pixels to a metre; `terang`, for bare bright metal, is the untinted end of `logam`
BUTA = {'kaca', 'cermin', 'jam', 'garis_tangki', 'celah', 'hidung', 'spatbor', 'spatbor_sisi'}  # keep the white spot of the picture: glass, dial, painted red
def bising(h, w, sig, seed, putar=False):  # soft noise, middle 0, spread 1; sig: size of its spots in pixels, down and across
    a = gaussian_filter(np.random.default_rng(seed).standard_normal((h, w)), sig, mode=('reflect', 'wrap') if putar else 'reflect'); return (a - a.mean()) / a.std()
def awan(V, seed, f=14.):  # the same in space, for corners: waves in fixed directions
    g = np.random.default_rng(seed); return sum(np.cos(V @ (g.standard_normal(3) * f * (1 + i * .5)) + g.uniform(0, 6.28)) / (1 + i * .3) for i in range(6)) / 2.2
def tambal():  # the patches: 0 to 1 as in the file
    P = {}; uk = lambda k: (TAMBALAN[k][3] - TAMBALAN[k][1], TAMBALAN[k][2] - TAMBALAN[k][0]); rgb = lambda a, w=0, c=(0, 0, 0): np.clip(a[..., None] + (np.asarray(w)[..., None] if np.ndim(w) else w) * np.array(c), .1, 1)
    def gores(h, w, n, seed, pj, arah=None):  # short thin scratches
        g = np.random.default_rng(seed); im = Image.new('L', (w * 3, h * 3), 0); d = ImageDraw.Draw(im)
        for _ in range(n): x, y, a, l = g.uniform(0, w * 3), g.uniform(0, h * 3), g.uniform(0, np.pi) if arah is None else g.normal(arah, .12), g.exponential(pj) * 3 + 6; d.line([(x, y), (x + l * np.cos(a), y + l * np.sin(a))], fill=int(g.uniform(60, 230)), width=int(g.integers(2, 4)))
        return np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255
    h, w = uk('umum'); b = bising(h, w, 26, 1); m = bising(h, w, 7, 2); t = bising(h, w, (16, 2.2), 3); kotor = np.clip(b * .6 + m * .45, 0, 2.5)
    P['umum'] = rgb(.70 + .065 * b + .032 * m + .05 * bising(h, w, .8, 4) + .035 * t + .30 * gores(h, w, 120, 5, 11), kotor, (.035, .012, -.03))
    h, w = uk('jok'); q = bising(h, w, 1.15, 6); P['jok'] = rgb(.74 + .085 * np.clip(q, -2, 1.2) + .06 * bising(h, w, 22, 7) + .12 * gores(h, w, 26, 8, 9))
    h, w = uk('karet'); P['karet'] = rgb(.70 + .055 * bising(h, w, (9, 16), 9, True) + .05 * bising(h, w, 1, 10, True) + .02 * bising(h, w, (.9, 30), 11, True), np.clip(bising(h, w, (9, 20), 12, True), 0, 2), (.035, .02, .0))
    h, w = uk('logam'); u = np.linspace(0, 1, w)[None]; a = .82 + .026 * bising(h, w, (.6, 22), 13) + .012 * bising(h, w, (3, 40), 14) + .035 * bising(h, w, 14, 15) + .14 * gores(h, w, 30, 16, 14, 0)
    panas = np.clip(1 - u / .30, 0, 1) ** 1.3 * np.clip(1 + .25 * bising(h, w, (14, 9), 17), .4, 1.4); biru = np.exp(-((u - .10) / .05) ** 2) * .5; P['logam'] = np.clip(a[..., None] + panas[..., None] * np.array([-.02, -.13, -.27]) + biru[..., None] * np.array([-.20, -.10, .13]), .1, 1); a, b, c, d = (v - w for v, w in zip(TAMBALAN['terang'], TAMBALAN['logam'][:2] * 2)); P['terang'] = P['logam'][b:d, a:c]; return P
def aus_gambar(im):  # the drawn parts of the picture: tread, radiator, discs, chain, and the dust on the low panels
    A = np.asarray(im, float) / 255; kali = lambda x0, y0, x1, y1, m: A.__setitem__((slice(y0, y1), slice(x0, x1)), np.clip(A[y0:y1, x0:x1] * (m if m.ndim == 3 else m[..., None]), 0, 1))
    v = np.abs(np.linspace(-1, 1, 262))[:, None]; tengah = np.clip(1.15 - v * 1.5, 0, 1); kali(0, 0, 512, 262, (.72 + .28 * tengah + .045 * bising(262, 512, (3, 9), 20, True) + .04 * bising(262, 512, .9, 21, True))[..., None] * (np.array([1, .985, .955]) if True else 1))
    kali(0, 272, 159, 430, .82 + .16 * bising(158, 159, 9, 22)); kali(159, 272, 512, 352, (.62 + .10 * bising(80, 353, (4, 9), 23))[..., None] * np.array([1, .93, .82]))
    kali(343, 357, 507, 472, .86 + .07 * bising(115, 1, (1.1, 0), 24) + .05 * bising(115, 164, (.7, 18), 25, True) - .16 * np.exp(-((np.linspace(0, 1, 115)[:, None] - .97) / .06) ** 2))
    Y, Z = np.mgrid[0:512, 0:1024]; y = Y1 - Y / 512 * (Y1 - Y0); z = Z0 + Z / 1024 * (Z1 - Z0); hal = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); L = A[512:]; aw = bising(512, 1024, 30, 26) * .5 + bising(512, 1024, (14, 5), 27) * .5
    a = hal(.50, .19, y) * (.36 + .20 * hal(.05, .32, z)) * np.clip(.85 + .28 * aw, .2, 1.4); bintik = np.clip(bising(512, 1024, .75, 28) - 1.9, 0, 1) * hal(.60, .22, y) * .8; a = np.clip(a + bintik, 0, .75)[..., None]; L[:] = L * (1 - a) + np.array([.56, .49, .40]) * a
    g = np.random.default_rng(29)  # stone marks on the nose of the belly pan
    d = ImageDraw.Draw(B := Image.new('L', (3072, 1536), 0)); [(lambda x, q, e: d.ellipse((x - e, q - e, x + e, q + e), fill=int(g.uniform(120, 230))))((zz - Z0) / (Z1 - Z0) * 3072, (Y1 - yy) / (Y1 - Y0) * 1536, g.uniform(1.5, 3.6)) for zz, yy in zip(.30 - np.abs(g.normal(0, .05, 34)), g.uniform(.22, .44, 34))]
    b = np.asarray(B.resize((1024, 512), Image.LANCZOS), float)[..., None] / 255; L[:] = L * (1 - b) + .24 * b
    for k, q in tambal().items(): x0, y0, x1, y1 = TAMBALAN[k]; A[y0:y1, x0:x1] = q
    return Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
def ausi(L, p, i, rata):  # wear on one part without a drawing: its place in a patch, then dust, edges and gloss at the corners; rata: middle of each patch in light
    nama, ax = p['name'], p['roda']; V, F = L['V'], L['F']; T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); luas = np.linalg.norm(n, axis=1); n /= np.maximum(luas, 1e-12)[:, None]; c = T.mean(1); ban = nama.startswith('roda') and L['RM'][0, 0] > .8
    k = 'jok' if nama == 'jok' else 'karet' if ban else 'logam' if nama == 'knalpot' and L['RM'][0, 1] > .5 else 'terang' if L['C'][0, 0] > .2 and L['RM'][0, 1] > .5 else 'umum'; x0, y0, x1, y1 = TAMBALAN[k]; W, H = x1 - x0 - 4, y1 - y0 - 4
    if k == 'karet': d = c[:, 1:] - ax; g = np.floor((np.arctan2(d[:, 0], d[:, 1]) + 1e-6) / (np.pi / 2)).astype(int)
    elif k == 'logam': g = np.zeros(len(F), int)
    else: g = np.argmax(np.abs(n) * [1.15, 1, 1], 1)
    key = np.column_stack([F.ravel(), np.repeat(g, 3)]); u, inv = np.unique(key, axis=0, return_inverse=True); F = inv.reshape(-1, 3); L = {a: (F if a == 'F' else b[u[:, 0]].copy()) for a, b in L.items()}; V, N, g = L['V'], L['N'], u[:, 1]; Q = np.zeros((len(V), 2)); rng = np.random.default_rng(100 + i)
    if k == 'karet': d = V[:, 1:] - ax; t = np.arctan2(d[:, 0], d[:, 1]) - g * np.pi / 2; t = np.where(t < -.5, t + 2 * np.pi, t); t = np.where(t > 4, t - 2 * np.pi, t); r = np.hypot(*d.T); Q = np.column_stack([t / (np.pi / 2) * W, np.clip((ax[0] - r) / (ax[0] - .214), 0, 1) * H])
    elif k == 'logam': A, B = np.array([-.158, .262, -.250]), np.array([-.200, .556, -.860]); d = (B - A) / np.linalg.norm(B - A); s = (V - A) @ d; q = V - A - np.outer(s, d); Q = np.column_stack([np.clip((s + .03) / .70, 0, 1) * W, np.abs(np.arctan2(q[:, 0], q[:, 1])) / np.pi * H])
    else:
        for a in np.unique(g):
            m = g == a; q = V[m][:, {0: (2, 1), 1: (2, 0), 2: (0, 1)}[a]] * SKALA; q[:, 1] *= -1; q -= q.min(0); b = q.max(0); f = min(1, W / max(b[0], 1), H / max(b[1], 1)); q *= f; Q[m] = q + rng.uniform(0, 1, 2) * np.maximum(0, [W - b[0] * f, H - b[1] * f])
    L['UV'] = (Q + [x0 + 2, y0 + 2]) / 1024; C = L['C'][:, :3] / rata[k]; R, M = L['RM'].T.copy(); aw = awan(V, 40); hal = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1); DEBU = np.array([.23, .19, .145]); hitam = M < .55
    if ax is None:
        a = (.04 + .15 * hal(.50, .15, V[:, 1]) + .10 * np.clip(N[:, 1], 0, 1) * hal(.95, .5, V[:, 1])) * np.clip(1 + .55 * aw, .15, 2) * (.35 if nama in ('jok', 'stang', 'kokpit', 'spion', 'kepala', 'bantalan') else 1) * np.where(hitam, 1, .8)
        # rubbed edges: the narrow bevels
        t = V[F]; e = np.stack([np.linalg.norm(t[:, x] - t[:, (x + 1) % 3], axis=1) for x in range(3)], 1); tipis = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / np.maximum(e.max(1), 1e-9) < .0062
        if nama not in ('baut', 'bubut', 'selang', 'per', 'gir', 'jok') and not nama.endswith('_dalam'): w = np.ones(len(V), bool); w[F[~tipis].ravel()] = False; C[w] = C[w] * (2.1 if hitam[0] else 1.25) + (.012 if hitam[0] else 0); R[w] -= .06
        if nama == 'jok': d = np.exp(-((V[:, 2] + .30) / .10) ** 2 - (V[:, 0] / .10) ** 2); R -= .09 * d; C *= 1 + .10 * d[:, None]
        if nama == 'bantalan': R -= .08
        if nama == 'pipa_knalpot': C *= np.array([1.25, .95, .72])
    elif ban: a = .07 * np.clip(1 + .4 * aw, .3, 2)
    else: r = np.hypot(V[:, 1] - ax[0], V[:, 2] - ax[1]); a = (.05 + .11 * hal(.12, .20, r)) * (1.15 if ax[1] > 0 else .65); DEBU = np.array([.16, .115, .08])
    a = np.clip(a, 0, .4); C = C * (1 - a)[:, None] + DEBU / rata[k] * a[:, None]; M = M * (1 - .8 * a); R = np.clip(R + .55 * a + .055 * aw, .12, .95); L['C'][:, :3] = C; L['RM'] = np.column_stack([R, M]); return L

# ---------- picture ----------
M_, B_, P_ = (200, 22, 40), (43, 44, 150), (240, 241, 245)
def gambar(n=1024):
    k = 3; im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0))
    W, H = n * k, n * k // 2; L = Image.new('RGB', (W, H), P_); d = ImageDraw.Draw(L); q = lambda z, y: ((z - Z0) / (Z1 - Z0) * W, (Y1 - y) / (Y1 - Y0) * H); s = W / (Z1 - Z0)
    A = lambda P, c: d.polygon([q(*p) for p in P], fill=c); G = lambda P, c, w: (d.line([q(*p) for p in P], fill=c, width=int(w * s), joint='curve'))
    # fairing: the blue band with its white stripe, the red and the white wedges behind the vent, the red field, white below
    A([(.235, .850), (.31, .836), (.40, .820), (.50, .790), (.60, .751), (.655, .726), (.62, .70), (.56, .655), (.545, .663), (.45, .676), (.34, .687), (.33, .732), (.20, .739), (.095, .748), (.09, .76), (.20, .85)], B_)
    G([(.17, .804), (.28, .792), (.42, .768), (.542, .737)], P_, .011); G([(.05, .742), (.20, .736), (.375, .729)], P_, .011)
    A([(.345, .681), (.45, .667), (.56, .650), (.40, .50), (.35, .443), (.238, .517), (.31, .675)], M_)
    A([(-.03, .63), (-.03, .68), (.095, .738), (.20, .731), (.285, .727), (.11, .690), (.06, .676), (.03, .662)], M_)
    A([(.150, .679), (.333, .712), (.32, .683), (.30, .678)], B_)
    A([(-.006, .642), (.055, .669), (.31, .667), (.25, .56), (.215, .553), (.13, .578), (.188, .581), (.10, .594)], M_)
    G([(-.02, .625), (.10, .588)], P_, .008); G([(.31, .69), (.198, .445)], P_, .016); G([(.60, .705), (.53, .655), (.43, .570), (.365, .475), (.35, .43)], P_, .012)
    # tank: two blue spears; the seam of its front cover; the red field under it
    A([(-.055, .926), (.07, .901), (.22, .858), (.10, .874), (.045, .862)], B_); A([(-.143, .876), (-.03, .853), (.016, .846), (-.032, .798)], B_)
    A([(-.40, .762), (-.135, .764), (.015, .754), (.05, .74), (.05, .64), (-.40, .64)], M_)
    # tail: red with a white spear
    A([(-.95, 1.02), (-.40, 1.02), (-.40, .64), (-.95, .64)], M_); A([(-.715, .869), (-.62, .838), (-.53, .807), (-.478, .742), (-.555, .778), (-.70, .848)], P_)
    im.paste(L.resize((n, n // 2), Image.LANCZOS), (0, n // 2))
    # headlamp: a dark surround, a bright bowl with facets, the round lens low and inside, the small lamp in the upper corner
    u, v, w, h = (int(a * n * k) for a in LAMPU); L = Image.new('RGB', (w, h), (30, 31, 34)); d = ImageDraw.Draw(L); q = lambda x, y: (x / .24 * w, (.94 - y) / .22 * h); A = lambda P, c: d.polygon([q(*p) for p in P], fill=c)
    I = ciut(LENSA, .0045); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([q(*p) for p in I], fill=255)
    for i in range(h): t = i / h; d.line([(0, i), (w, i)], fill=tuple(int(c * (1.06 - .45 * t)) for c in (222, 225, 231)))
    for i in range(9): x = .098 + .013 * i; A([(x, .95), (x + .0055, .95), (x - .006, .80), (x - .0125, .80)], (150, 154, 163) if i % 2 else (250, 251, 253))
    E = lambda c, r, r2, col: d.ellipse((*q(c[0] - r, c[1] + r2), *q(c[0] + r, c[1] - r2)), fill=col); A([(.075, .845), (.125, .835), (.14, .80), (.118, .762), (.085, .762)], (96, 99, 107)); A([(.103, .80), (.127, .792), (.118, .77), (.10, .77)], (30, 31, 34))
    E((.071, .806), .040, .037, (120, 124, 132)); E((.071, .806), .0365, .0335, (226, 229, 234)); E((.071, .808), .027, .025, (252, 253, 254)); E((.073, .806), .011, .010, (198, 202, 210)); E((.131, .853), .017, .0155, (120, 124, 132)); E((.131, .853), .0145, .013, (250, 251, 253)); A([(.02, .7685), (.05, .7725), (.10, .7765), (.126, .782), (.158, .828), (.18, .85), (.20, .80), (.14, .73), (.02, .73)], (20, 21, 23))
    alas = Image.new('RGB', (w, h), (24, 25, 27)); alas.paste(L, (0, 0), m); im.paste(alas.resize((w // k, h // k), Image.LANCZOS), (u // k, v // k))
    # tail lamp: rows of small red lights
    u, v, w, h = (int(a * n) for a in EKOR); L = Image.new('RGB', (w, h), (214, 214, 214)); d = ImageDraw.Draw(L)
    for i in range(6): d.line([(0, h * (i + .5) / 6), (w, h * (i + .5) / 6)], fill=(165, 165, 165), width=4); [d.ellipse((w * j / 12 + 4, h * i / 6 - 5, w * j / 12 + 13, h * i / 6 + 4), fill=(255, 255, 255)) for j in range(12)]
    im.paste(L, (u, v)); return aus_gambar(im)
EKOR = (.76, .005, .235, .12)
BERGAMBAR = {'fairing', 'sayap', 'perut', 'tangki', 'sisipan', 'ekor', 'ekor_atas', 'lampu', 'lampu_belakang'}  # parts that show the lower half of the picture or a lamp

# ---------- panels ----------
def isi_rapat(P, h, tepi=None):  # triangles of a flat outline: corners along the edge every `tepi` metres, a lattice of `h` inside
    P = np.array(P, float)[:, :2]; tepi = tepi or h; B = []
    for a, b in zip(P, np.roll(P, -1, 0)): n = max(1, int(np.ceil(np.linalg.norm(b - a) / tepi))); B += [a + (b - a) * i / n for i in range(n)]
    B = np.array(B); lo, hi = B.min(0), B.max(0); G = np.array([(a + (h / 2 if j % 2 else 0), b) for j, b in enumerate(np.arange(lo[1] + h * .43, hi[1], h * .866)) for a in np.arange(lo[0] + h * .3, hi[0], h)]).reshape(-1, 2)
    def dalam(Q):
        r = np.zeros(len(Q), bool)
        for a, b in zip(B, np.roll(B, -1, 0)): c = (a[1] > Q[:, 1]) != (b[1] > Q[:, 1]); r ^= c & (Q[:, 0] < (b[0] - a[0]) * (Q[:, 1] - a[1]) / (b[1] - a[1] if b[1] != a[1] else 1) + a[0])
        return r
    def jarak(Q): return np.min([np.linalg.norm(Q - a - np.clip(((Q - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1)[:, None] * (b - a), axis=1) for a, b in zip(B, np.roll(B, -1, 0))], 0)
    if len(G): G = G[dalam(G)]
    if len(G): G = G[jarak(G) > h * .45]
    for _ in range(8):  # an edge that the triangles do not follow gets a corner in its middle
        V = np.vstack([B, G]); T = Delaunay(V).simplices; E = {tuple(sorted(e)) for t in T for e in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0]))}; n = len(B); hilang = [i for i in range(n) if tuple(sorted((i, (i + 1) % n))) not in E]
        if not hilang: break
        B = np.array([p for i in range(n) for p in ([B[i], (B[i] + B[(i + 1) % n]) / 2] if i in hilang else [B[i]])])
    c = V[T].mean(1); T = T[dalam(c)]; q, r = V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]; a = q[:, 0] * r[:, 1] - q[:, 1] * r[:, 0]; T[a < 0] = T[a < 0][:, ::-1]; return V, T[np.abs(a) > 1e-9], len(B)
def panel(P, naik, mat, tebal=.006, h=.03, tepi=None, nama='panel', uv=sisi_uv, balik=PLASTIK, bibir=None, cermin=True, luar=1):
    """A panel cut out of a surface: P its outline in the plane of the surface, naik(Q) the points in space. With a rolled edge and a dark inner skin (balik).
    cermin: a second one on the other side; if the outline touches the middle line the two become one part."""
    V2, T, nb = isi_rapat(P, h, tepi); V = naik(V2); n = np.zeros_like(V); t = V[T]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); [np.add.at(n, T[:, i], c) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    s = 1 if (n[:, 0] * np.sign(V[:, 0] + 1e-9) + n[:, 2] * .3 + n[:, 1] * .2).sum() * luar > 0 else -1; n *= s; T = T if s > 0 else T[:, ::-1]
    b = np.arange(nb); w = b[np.abs(V[b, 0]) > 1e-6]; I = V - n * (bibir or tebal); I[:, 0] = np.where(np.abs(V[:, 0]) < 1e-6, 0, I[:, 0]); E = [(i, (i + 1) % nb) for i in b if not (abs(V[i, 0]) < 1e-6 and abs(V[(i + 1) % nb, 0]) < 1e-6)]
    RV = np.vstack([V[:nb], I[:nb]]); RF = np.array([t for i, j in E for t in ([i, i + nb, j], [j, i + nb, j + nb])]); t = RV[RF]; k = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); d = V2[[i for i, j in E for _ in (0, 1)]]
    # which way does the edge face? away from the middle of the triangle it belongs to
    pem = {}; [pem.__setitem__(frozenset((a, b_)), c_) for t_ in T for a, b_, c_ in ((t_[0], t_[1], t_[2]), (t_[1], t_[2], t_[0]), (t_[2], t_[0], t_[1]))]
    o = np.array([V[i] + V[j] - 2 * V[pem.get(frozenset((i, j)), i)] for i, j in E for _ in (0, 1)]); RF[(k * o).sum(1) < 0] = RF[(k * o).sum(1) < 0][:, ::-1]
    for m in ((1, -1) if cermin else (1,)):
        S = np.array([m, 1, 1]); f = (lambda F: F if m > 0 else F[:, ::-1])
        out.append(dict(name=nama, V=np.vstack([V, RV]) * S, F=np.vstack([f(T), f(RF) + len(V)]), mat=mat, UV=np.vstack([uv(V), uv(RV)]) if nama in BERGAMBAR else np.tile(X.PUTIH, (len(V) + len(RV), 1)), roda=None))
        if balik: v2, t2, _ = isi_rapat(P, h * 2, h * 1.6); J = naik(v2) - np.array([0, 0, 0]); a = cari(J, V, n); J = J - a * (tebal + .001); J[:, 0] = np.where(np.abs(naik(v2)[:, 0]) < 1e-6, 0, J[:, 0]); g = J[t2]; e = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); t2 = t2.copy(); x = (e * a[t2[:, 0]]).sum(1) > 0; t2[x] = t2[x][:, ::-1]; out.append(dict(name=nama + '_dalam', V=J * S, F=f(t2), mat=balik, UV=np.tile(X.PUTIH, (len(J), 1)), roda=None))
def cari(Q, V, n): return np.array([n[np.argmin(((V - q) ** 2).sum(1))] for q in Q])

# the surface of the fairing: x, y, z of points on it
ZC = .22
TITIK = [(0, 1.045, .592), (0, 1.00, .636), (0, .96, .668), (0, .92, .698), (0, .88, .722), (0, .84, .741), (0, .80, .752), (0, .765, .751), (0, .73, .735),
    (.075, .96, .640), (.05, .84, .728), (.05, .765, .738), (.131, .992, .580), (.201, .921, .604), (.125, .752, .690), (.10, .725, .700), (.248, .873, .555), (.145, 1.09, .386), (.150, 1.06, .47), (.137, 1.03, .54), (.247, .81, .54),
    (.225, .735, .575), (.240, .718, .329), (.245, .78, .42), (.21, .80, .28), (.150, .850, .228), (.150, .855, .30), (.215, .862, .42), (.188, .638, .048), (.172, .627, -.016), (.185, .72, .12), (.205, .66, .20), (.180, .497, .171), (.215, .60, .30), (.205, .62, .46), (.19, .52, .37),
    (.165, .42, .22), (.165, .40, .33), (.135, .30, .28), (.140, .28, .20), (.105, .225, .32), (.075, .185, .355), (.105, .19, .30), (.128, .20, .20), (.140, .25, .05), (.133, .19, .05), (.140, .26, -.12), (.133, .19, -.12), (.150, .34, .10), (.138, .23, -.27)]
_T = np.array(TITIK); _T = np.vstack([_T, _T[_T[:, 0] > 0] * [-1, 1, 1]]); _s = np.arctan2(_T[:, 0], _T[:, 2] - ZC)
R_ = .32  # one radian of the angle counts as this many metres in the plane of the surface
_r = RBFInterpolator(np.column_stack([_s * R_, _T[:, 1]]), np.hypot(_T[:, 0], _T[:, 2] - ZC), smoothing=2e-4, kernel='thin_plate_spline')
def muka(Q, d=0.):  # plane of the surface -> space, moved out by d
    r = _r(Q) + d; a = Q[:, 0] / R_; x = r * np.sin(a); return np.column_stack([np.where(np.abs(Q[:, 0]) < 1e-9, 0, x), Q[:, 1], ZC + r * np.cos(a)])
_a = np.linspace(0, 2.75, 551) * R_
def bidang(P):  # outline given as (z, y) on the side, or as (x, y, 'x') on the nose -> plane of the surface; a further number is the radius of the corner
    R = []
    for p in P:
        V = muka(np.column_stack([_a, np.full(len(_a), p[1])])); nx = len(p) > 2 and p[2] == 'x'; r = p[3:] if nx else p[2:]
        if nx: j = np.argmax(V[:, 0] > V[:, 0].max() - 1e-9); a = np.interp(p[0], V[:j + 1, 0], _a[:j + 1])
        else: j = np.argmax(V[:, 2]); a = np.interp(-p[0], -V[j:, 2], _a[j:])
        R.append((a, p[1], *r))
    return R
bidang_ = lambda P, r=.008: bulat(bidang(P), r)
def dangkal(T, h=1e-4):  # a side surface x(z, y) through measured points
    T = np.array(T, float); f = RBFInterpolator(T[:, :2], T[:, 2], smoothing=h, kernel='thin_plate_spline'); return lambda Q, d=0.: np.column_stack([f(Q[:, :2]) + d, Q[:, 1], Q[:, 0]])

LENSA = np.array([(.206, .924), (.165, .899), (.132, .884), (.090, .866), (.048, .845), (.038, .830), (.033, .800), (.031, .775), (.041, .758), (.078, .750), (.115, .750), (.138, .773), (.171, .820), (.200, .880)])
def fairing():
    # upper skin, from the nose over the side to the tank, with the long front field down to the road
    depan = [(.655, .722), (.61, .706), (.575, .688, .02), (.53, .655), (.48, .615), (.43, .570), (.39, .522), (.362, .475), (.348, .43), (.340, .38), (.341, .32), (.349, .25), (.358, .186, .004)]
    P = [(0, 1.045, 'x', 0), (.07, 1.045, 'x', 0), (.52, 1.058), (.46, 1.092), (.41, 1.105), (.372, 1.100, .006), (.375, 1.082, .006), (.43, 1.078, .02), (.475, 1.062, .02), (.505, 1.03), (.535, .975), (.556, .92), (.572, .876, .012), (.50, .869), (.40, .858), (.30, .853), (.232, .847, .004), (.19, .815), (.10, .750), (.088, .737, .003), (.20, .733), (.335, .724, .004), (.31, .672), (.265, .578), (.198, .440, .004), (.235, .36), (.268, .285), (.295, .232), (.342, .188, .004)] + depan[::-1] + [(.10, .727, 'x', 0), (.05, .736, 'x', 0), (0, .735, 'x', 0)]
    P = bulat(bidang(P), .008); P[np.abs(P[:, 0]) < 1e-6, 0] = 0; panel(P, muka, CAT, h=.028, tepi=.022, nama='fairing', bibir=.009)
    # the field behind the vent, sunk a little towards the vent
    P = bidang_([(.232, .846, 0), (.335, .724, .002), (.168, .506, .004), (.115, .575), (.09, .594), (.03, .609), (-.013, .624, .004), (.0, .65), (.05, .70), (.092, .742, .003), (.20, .735)][1:], .006)
    panel(P, lambda Q: muka(Q, 0) - np.outer(.014 * halus_(-.02, .30, muka(Q)[:, 2]) + .001, [1, 0, 0]), CAT, h=.03, tepi=.022, nama='sayap')
    # the black hollow of the vent, and the strut under the field behind it
    P = bidang_([(.37, .735), (.37, .60), (.30, .40), (.20, .40), (.13, .50), (.28, .735)], .01); panel(P, lambda Q: muka(Q, 0) - np.array([.040, 0, 0]), HITAM, h=.05, nama='ventilasi', balik=None)
    P = bidang_([(.03, .605), (.09, .595), (.13, .555), (.17, .497), (.21, .43), (.262, .315), (.29, .245), (.27, .245), (.235, .30), (.185, .39), (.13, .475), (.085, .545), (.04, .585)], .008); panel(P, lambda Q: muka(Q) - np.array([.016, 0, 0]), GELAP, h=.04, nama='penopang', balik=None)
    # belly: the left one is shorter at the rear
    bwh = [(.346, .186, .003), (.10, .184), (-.005, .186, .01)]
    atasan = [(.30, .230), (.268, .285), (.235, .355), (.19, .41)]
    KI = [(.137, .470, .003), (.145, .42), (.147, .37), (.135, .325), (.10, .302), (.06, .300), (.02, .312, .01), (.0, .291), (-.02, .284), (-.028, .252, .004), (.05, .252), (.18, .247), (.285, .246, .003)] + atasan[1:]
    KA = [(.137, .470, .003), (.105, .405), (.072, .335), (.045, .306), (.02, .311, .01), (-.05, .295), (-.14, .277), (-.19, .266), (-.215, .250, .003), (-.05, .252), (.10, .250), (.18, .247), (.285, .246, .003)] + atasan[1:]
    BI = [(-.022, .288, .004), (-.05, .277), (-.10, .268), (-.135, .272, .006), (-.143, .240, .006), (-.10, .231), (-.035, .223)] + bwh[::-1] + [(.30, .228), (.286, .248, .003), (.18, .249), (.05, .254), (-.020, .254, .004)]
    BA = [(-.216, .253, .004), (-.274, .187, .004)] + bwh[:2][::-1] + [(.30, .228), (.286, .248, .003), (.18, .249), (.10, .252), (-.05, .254)]
    dl = lambda Q: muka(Q) - np.outer(.013 + .10 * np.clip(Q[:, 1] - .25, 0, .11) * halus_(.17, .05, muka(Q)[:, 2]), [1, 0, 0]); lr = lambda Q: muka(Q) - np.array([.004, 0, 0])
    for P, f, m in ((KI, dl, 1), (BI, lr, 1), (KA, dl, -1), (BA, lr, -1)):
        i0 = len(out); panel(bidang_(P, .010), f, CAT, h=.03, tepi=.024, nama='perut', cermin=False)
        if m < 0:
            for p in out[i0:]: p['V'] = p['V'] * [-1, 1, 1]; p['F'] = p['F'][:, ::-1]
    kulit([[(x, y, z) for x, y in ((-w, .218), (-w, .196), (-w * .86, .188), (w * .86, .188), (w, .196), (w, .218))] for z, w in ((-.13, .112), (.05, .112), (.20, .104), (.30, .078), (.345, .050))], PLASTIK, 'perut')  # closes it from below
    B = muka(np.array([(a, b) for a, b in bidang([(.312, .228), (.05, .636), (.555, .70)])])); n = [(1, 0, 0)] * 3
    for s in (1, -1): [putar((s * (b[0] - .004), b[1], b[2]), (s, 0, 0), [(0, .0085), (.006, .008), (.0065, .0045), (.0045, .004), (.0045, 1e-9)], BAJA, 10, 'baut') for b in B[:2]]
    # headlamps: the glass lies on the skin; its picture shows the bowl
    uv = lambda V: np.column_stack([LAMPU[0] + LAMPU[2] * np.abs(V[:, 0]) / .24, LAMPU[1] + LAMPU[3] * (.94 - V[:, 1]) / .22])
    P = bulat(bidang([(a, b, 'x') for a, b in LENSA]), .006); panel(P, lambda Q: muka(Q, .0022), (.96, .97, 1, .09, .12), h=.022, tepi=.014, nama='lampu', uv=uv, balik=None, tebal=.004)
    # nose: the red point between the lamps, the dark slot of the air intake above it
    for P, mt in (([(0, .846, 'x', 0), (.012, .872, 'x', 0), (.022, .910, 'x', 0), (.037, .965, 'x', 0), (.058, 1.010, 'x', .003), (.047, 1.016, 'x', .003), (.024, .988, 'x', 0), (0, .966, 'x', 0)], CATMERAH), ([(0, .967, 'x', 0), (.024, .989, 'x', 0), (.046, 1.0165, 'x', .003), (.036, 1.026, 'x', .003), (0, 1.032, 'x', 0)], HITAM)):
        P = bulat(bidang(P), .003); P[np.abs(P[:, 0]) < 1e-6, 0] = 0; panel(P, lambda Q: muka(Q, .0012), mt, h=.02, nama='hidung', balik=None, tebal=.002)
    P = bidang([(0, .752, 'x', 0), (.112, .744, 'x', .004), (.10, .733, 'x', .003), (0, .741, 'x', 0)]); P = bulat(P, .003); P[np.abs(P[:, 0]) < 1e-6, 0] = 0; panel(P, lambda Q: muka(Q, .001), PLASTIK, h=.02, nama='hidung', balik=None, tebal=.002)
    # screen: from the upper edge of the skin to an arc above and behind it
    t = np.linspace(-1, 1, 17); q = np.abs(t); bw = np.column_stack([np.interp(q, [0, .5, .8, 1], [0, .072, .122, .143]) * np.sign(t), np.interp(q, [0, .5, .8, 1], [1.036, 1.043, 1.064, 1.093]), np.interp(q, [0, .5, .8, 1], [.601, .577, .507, .413])]); at = np.column_stack([.118 * np.sign(t) * q ** .9, 1.158 - .040 * q ** 2.6, .375 + .012 * q ** 2]); m_ = np.linspace(0, 1, 7)
    P = np.array([bw + (at - bw) * u + np.outer(np.sin(np.pi * u) * .014 * (1 - q ** 3), [0, .75, .6]) for u in m_]); V = np.vstack([P.reshape(-1, 3), P.reshape(-1, 3) - [0, .0035, .003]]); n = len(t); F = [f_ for j in range(6) for i in range(n - 1) for a in [j * n + i] for f_ in ([a, a + 1, a + n], [a + 1, a + 1 + n, a + n])]; F = np.array(F); g = V[F]; F = F if (np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0])[:, 1]).sum() > 0 else F[:, ::-1]; N = 7 * n
    e = [i for i in range(n)] ; tp = [6 * n + i for i in range(n)]; R = np.array([f_ for L in (tp, [j * n for j in range(7)], [j * n + n - 1 for j in range(7)]) for a, b in zip(L, L[1:]) for f_ in ([a, b, a + N], [b, b + N, a + N])]); g = V[R]; c = g.mean(1) - P.reshape(-1, 3).mean(0); w = (np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]) * c).sum(1) < 0; R[w] = R[w][:, ::-1]
    out.append(dict(name='kaca', V=V, F=np.vstack([F, F[:, ::-1] + N, R]), mat=(.012, .013, .016, .07, 0), UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
    # front indicators and mirrors
    for s in (1, -1):
        c = np.array([s * .262, .739, .574]); ax = np.array([s * .55, 0, .83]); ax /= np.linalg.norm(ax); pipa([(s * .215, .737, .555, .013), (*(c - ax * .02), .011)], KARET, 8); u = np.array([ax[2], 0, -ax[0]]) * s; el = lambda d, w, h: [c + ax * d + u * a + np.array([0, b, 0]) for a, b in cincin(w, h, 14, 2.2)]
        kulit([el(-.024, .012, .009), el(-.016, .027, .017), el(0, .036, .0215), el(.004, .036, .0215)], PLASTIK, 'sein'); kulit([el(.003, .0345, .020), el(.013, .030, .0175), el(.021, .018, .011)], (.80, .40, .12, .14, 0), 'sein')
        c = np.array([s * .322, 1.148, .510]); a, b = np.array([s * .133, .990, .588]), np.array([s * .268, 1.103, .520]); putar(a - np.array([0, .006, 0]), (s * .45, .8, .25), [(0, .021), (.008, .020), (.014, .013), (.02, .009)], RANGKA, 12, 'spion'); pipa([(*a, .0085), (*(a * .6 + b * .4), .0068), (*b, .0072), (*(b * .66 + c * .34 + np.array([0, 0, .022])), .010)], RANGKA, 8, 'spion')
        n_ = np.array([-s * .16, .06, -1.]); n_ /= np.linalg.norm(n_); u = np.cross([0, 1., 0], n_); u /= np.linalg.norm(u); u *= np.sign(u[0]) * s; v = np.cross(n_, u); v *= np.sign(v[1]); O = bulat([(-.058, -.050, .016), (.030, -.044, .022), (.070, .002, .02), (.070, .046, .016), (-.020, .056, .024), (-.074, .012, .02)], .02, 3); lp = lambda k, d: [c + u * p[0] * k + v * p[1] * k + n_ * d for p in O]
        kulit([lp(.30, -.034), lp(.62, -.028), lp(.88, -.015), lp(1, 0), lp(.985, .004)], PLASTIK, 'spion'); kulit([lp(.92, .0), lp(.91, .0045)], (.5, .55, .6, .05, 1), 'cermin')

    kotak((0, .708, .722), (.05, .045, .010), -20, PLASTIK)  # bracket of the front plate

def kokpit(m):
    # the dark inner side of the cockpit: a tray between the edges of the opening, the binnacle and the dial
    L = [(.29, .848, .145, .80), (.36, .850, .185, .82), (.44, .858, .213, .835), (.52, .868, .236, .85), (.566, .874, .238, .87), (.60, .90, .190, .90), (.615, .95, .140, .95), (.58, 1.0, .118, 1.0)]; t = np.linspace(-1, 1, 9); V = np.array([(w * a, d + (y - d) * abs(a) ** 3, z) for z, y, w, d in L for a in t]); n = 9
    F = np.array([f for j in range(len(L) - 1) for i in range(n - 1) for a in [j * n + i] for f in ([a, a + 1, a + n], [a + 1, a + 1 + n, a + n])]); g = V[F]; k = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); F = F if (k[:, 1] - k[:, 2]).sum() > 0 else F[:, ::-1]; out.append(dict(name='kokpit', V=V, F=F, mat=PLASTIK, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None)); out.append(dict(name='kokpit', V=V - [0, .003, -.003], F=F[:, ::-1], mat=PLASTIK, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
    for s in (1, -1): lempeng(bulat([(.33, .857), (.555, .873), (.545, .93), (.49, .925), (.40, .88)], .01), s * .150, s * .158, GELAP, .004, 'kokpit'); pipa([(s * .06, .93, .60, .011), (s * .055, 1.0, .555, .009)], RANGKA, 6)
    o = np.array([0, 1.000, .500]); n_ = np.array([0, .72, -.69]); n_ /= np.linalg.norm(n_); u, v = np.array([-1., 0, 0]), np.cross(n_, [-1., 0, 0]); v *= np.sign(v[1]); T = lambda a, b, h=0: o + u * a + v * b + n_ * h
    bentuk = lambda k, h: [T(p[0] * k, p[1] * k, h) for p in bulat([(-.098, -.030, .02), (-.05, -.052, .02), (.05, -.052, .02), (.098, -.030, .02), (.094, .022, .02), (.045, .050, .025), (-.045, .050, .025), (-.094, .022, .02)], .02, 3)]
    kulit([bentuk(.55, -.045), bentuk(.9, -.03), bentuk(1, 0), bentuk(1, .010), bentuk(.96, .012), bentuk(.93, .007)], PLASTIK, 'jam'); kulit([bentuk(.931, .004), bentuk(.93, .0072)], (.008, .009, .011, .6, 0), 'jam')
    def gores(P, mt):
        P = np.array(P); F = np.array([[4 * i + a for a in q] for i in range(len(P) // 4) for q in ((0, 1, 2), (0, 2, 3))]); t = P[F]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n_; F[c < 0] = F[c < 0][:, ::-1]; out.append(dict(name='jam', V=P, F=F, mat=mt, UV=np.tile(X.PUTIH, (len(P), 1)), roda=None))
    TR, H_ = (.66, .68, .70, .5, 0), .0078; c = np.array([.052, 0.]); kw = lambda a, b, w, h, H=H_: [T(a - w, b - h, H), T(a + w, b - h, H), T(a + w, b + h, H), T(a - w, b + h, H)]; jar = lambda g, r0, r1, w: [T(c[0] + r * np.sin(g) + e * np.cos(g), c[1] + r * np.cos(g) - e * np.sin(g), H_) for r, e in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
    G = np.radians(np.linspace(-125, 125, 14)); gores([p for i, g in enumerate(G[:11]) for p in jar(g, .026 if i % 2 else .023, .033, .0009)], TR); gores([p for g in G[11:] for p in jar(g, .023, .033, .0014)], (.6, .03, .02, .5, 0)); gores(jar(np.radians(-100), -.006, .029, .0011), (.75, .2, .05, .5, 0)); putar(T(*c, .0072), n_, [(0, .005), (.003, .0045), (.003, 1e-9)], PLASTIK, 10, 'jam')  # rev counter on the right, numbers on the left
    gores(kw(-.030, .002, .043, .030, .0074), (.10, .12, .11, .55, 0)); GL = (.75, .79, .76, .5, 0); segm = lambda cx, cy, D, k: [q for D_ in D for q in dict(a=kw(cx, cy + .012 * k, .005 * k, .0013 * k), g=kw(cx, cy, .005 * k, .0013 * k), d=kw(cx, cy - .012 * k, .005 * k, .0013 * k), b=kw(cx + .0065 * k, cy + .006 * k, .0013 * k, .0055 * k), c=kw(cx + .0065 * k, cy - .006 * k, .0013 * k, .0055 * k), e=kw(cx - .0065 * k, cy - .006 * k, .0013 * k, .0055 * k), f=kw(cx - .0065 * k, cy + .006 * k, .0013 * k, .0055 * k))[D_]]
    gores(segm(-.040, .008, 'abcdef', 1) + segm(-.018, .008, 'abcdef', 1) + segm(-.055, -.018, 'abcdef', .45) + segm(-.046, -.018, 'bc', .45) + segm(-.037, -.018, 'abged', .45) + segm(-.028, -.018, 'abgcd', .45) + [q for i in range(5) for q in kw(-.012 + .005 * i, -.018, .0016, .003 + .0008 * i)], GL)
    gores(kw(0, .040, .006, .0022), (.05, .3, .08, .5, 0)); gores(kw(-.02, .040, .006, .0022), (.4, .25, .02, .5, 0))
    # clip-ons: levers, switches and grips of the donor, turned down at the outer end
    q = m.V[m.F]; k = m.komp.max() + 1; y0, x0 = np.full(k, 9.), np.full(k, 9.); np.minimum.at(y0, m.komp, q[:, :, 1].min(1)); np.minimum.at(x0, m.komp, np.abs(q[:, :, 0]).min(1)); kend = m.ada & (y0 > .995)[m.komp] & (x0 > .135)[m.komp]
    def pindah(V):
        s = np.sign(V[:, 0]); x, y, z = np.abs(V[:, 0]) - .369, V[:, 1] - 1.059, V[:, 2] - .252; a, b = np.radians(8), np.radians(-3); x, y = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); x, z = x * np.cos(b) - z * np.sin(b), x * np.sin(b) + z * np.cos(b); return np.column_stack([s * (STANG[0] + x), STANG[1] + y, STANG[2] + z]) - V
    donor(m, kend, pindah, tukar=lambda G: np.where(G[:, :1] > .3, np.where(G[:, 1:2] < .1, G, np.array([.03, .03, .032, .4, .5])), G), nama='stang')
    for s in (1, -1):
        A = np.array([[s * .369, 1.059, .252], [s * .179, 1.064, .335]]); A = A + pindah(A); d = (A[1] - A[0]) / np.linalg.norm(A[1] - A[0]); e = A[1] + d * (abs(A[1][0]) - .112) / abs(d[0]); pipa([(*(A[0] - d * .004), .0111), (*e, .0125)], RANGKA, 10, 'stang'); putar(A[0], -d, [(0, .0165), (.018, .0165), (.022, .013), (.022, 1e-9)], ALU, 12, 'ujung_stang'); putar(np.array([s * .1, e[1] - .016, GP(e[1])]), (0, 1, -.47), [(-.012, .027), (-.012, .034), (.026, .034), (.028, .027)], MESIN, 14, 'stang')
STANG = (.345, .955, .235)
GP = lambda y: AD[1] - .012 - .47 * (y - AD[0])  # z of the fork at height y

# ---------- wheels, fork, front mudguard ----------
def jari(ax, sudut):  # five broad spokes with a hollow on each side
    y, z = ax
    for i in range(5):
        a = np.radians(sudut + i * 72); d, q = np.array([0, np.sin(a), np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)]); R = []
        for r, b, c, l in ((.030, .027, .024, .010), (.075, .019, .021, .009), (.150, .0145, .0165, .007), (.204, .0215, .019, .003)): R.append([np.array([v * c - np.sign(v) * (l if abs(u) < .4 else 0), 0, 0]) + np.array([0, y, z]) + d * r + q * u * b for u, v in ((1, .5), (.86, 1), (.36, 1), (-.36, 1), (-.86, 1), (-1, .5), (-1, -.5), (-.86, -1), (-.36, -1), (.36, -1), (.86, -1), (1, -.5))])
        kulit(R, PELEK, 'jari')['roda'] = ax
def roda():
    for ax, R, w, rw, n, a in ((AD, AD[0], .055, .038, 'roda_depan', 8), (AB, AB[0], .070, .052, 'roda_belakang', 62)): X.roda(ax, R, w, rw, n); del out[-10:]; jari(ax, a)
    s = -1; cakram(AD, -.0615, .148, .108); cakram(AB, -.084, .110, .074)
    for ax, xx, r in ((AD, -.0605, .106), (AB, -.083, .075)):
        putar((xx, *ax), (s, 0, 0), [(-.02, .034), (-.004, .046), (.002, .046), (.002, .03)], PELEK, 20, 'dudukan')['roda'] = ax
        for i in range(5): a = i * np.pi * .4 + .3; q = [np.array([xx, ax[0] + p * np.sin(a + b), ax[1] + p * np.cos(a + b)]) for p, b in ((.04, -.3), (r, -.12), (r, .12), (.04, .3))]; X._isi('dudukan', [v + [d, 0, 0] for d in (-.003, .0035) for v in q], [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]] + [t for i_ in range(4) for j_ in [(i_ + 1) % 4] for t in ([i_, i_ + 4, j_], [j_, i_ + 4, j_ + 4])], PELEK)['roda'] = ax
def garpu():
    L = lambda yy, r, s: (s * .1, yy, GP(yy), r)
    for s in (1, -1):
        pipa([L(.985, .0185, s), L(.70, .0185, s)], (.10, .10, .104, .3, .7), 12, 'garpu'); putar((s * .1, .985, GP(.985)), (0, 1, -.47), [(0, .0186), (.004, .0186), (.006, .013), (.006, 1e-9)], ALU, 12); pipa([L(.715, .0215, s), L(.712, .027, s), L(.69, .0285, s), L(.675, .0265, s), L(.33, .026, s)], RANGKA, 12, 'garpu')
        lempeng(bulat([(GP(.40) - .024, .405), (GP(.40) + .026, .42), (.695, .335), (.722, .315), (.725, .275), (.700, .258), (.665, .27), (.63, .335)], .012), s * .078, s * .120, RANGKA, .008, 'kaki_garpu'); putar((s * .116, *AD), (s, 0, 0), [(0, .019), (.008, .019), (.008, .012), (.002, .010), (.002, 1e-9)], BAJA, 14)
    for yy, h, d in ((.945, .028, .07), (.755, .036, .075)): a = GP(yy); kulit([[(q[0], yy + e, a - .47 * e + q[1]) for q in bulat([(-.132, .02, .025), (-.132, -.035, .025), (-.05, -d, .02), (.05, -d, .02), (.132, -.035, .025), (.132, .02, .025), (.09, .036, .02), (-.09, .036, .02)])] for e in (-h / 2, h / 2)], MESIN, 'segitiga')
    pipa([(0, .95, GP(.95) - .045, .027), (0, .73, GP(.73) - .045, .031)], RANGKA, 14, 'kepala'); pipa([(-.075, *AD, .009), (.075, *AD, .009)], BAJA, 8, 'as')
    lempeng(bulat([(.535, .41), (.58, .395), (.60, .34), (.592, .28), (.56, .268), (.535, .295), (.525, .355)], .012), -.103, -.066, MESIN2, .006, 'kaliper'); lempeng(bulat([(.545, .385), (.567, .382), (.58, .335), (.575, .29), (.555, .285), (.54, .325)], .01), -.112, -.1, MESIN, .004, 'kaliper'); baut([(-.111, .37, .56), (-.111, .31, .565)], .007); kotak((-.09, .36, .61), (.02, .05, .05), 0, MESIN)
    selang([(-.10, .395, .555), (-.125, .44, .53), (-.128, .54, .50), (-.09, .64, .45), (-.075, .80, .40), (-.10, .92, .38), (-.17, .985, .33)], .0042, KARET); selang([(.17, .985, .33), (.10, .92, .42), (.06, .85, .40), (.05, .74, .36)], .0045, KARET); selang([(-.17, .98, .325), (-.10, .90, .42), (-.055, .82, .40), (-.05, .74, .36)], .0045, KARET)
    # mudguard: a ridge in the middle, a pointed front, ears down to the fork
    R = []; A_ = np.concatenate([[57, 60, 64, 69], np.linspace(75, 160, 14)])
    for q in A_:
        a = np.radians(q); r = np.interp(q, [57, 64, 75, 100, 135, 172], [.324, .327, .331, .328, .322, .327]); w = np.interp(q, [57, 60, 66, 75, 90, 150, 160], [.004, .022, .046, .064, .071, .069, .060]); t = np.array([-1, -.985, -.8, -.45, -.12, 0, .12, .45, .8, .985, 1]); dl = np.interp(q, [57, 66, 75, 95, 172], [.006, .02, .034, .040, .038]); g = np.interp(np.abs(t), [0, .12, .45, .8, .985, 1], [0, .0025, .007, .018, .8 * 1, 1]); g = np.where(np.abs(t) > .9, dl * np.where(np.abs(t) == 1, 1, .62), g); lr = [(w * b, r - e) for b, e in zip(t, g)]; R.append([(c, AD[0] + d * np.sin(a), AD[1] + d * np.cos(a)) for c, d in lr + [(c * .93, d - .004) for c, d in lr[::-1]]])
    kulit(R, CATMERAH, 'spatbor')
    for s in (1, -1):
        lempeng(bulat([(.60, .585, .01), (.655, .605), (.725, .60, .02), (.76, .578, .012), (.735, .560), (.702, .548, .02), (.700, .46), (.690, .416, .008), (.676, .418, .008), (.63, .50), (.602, .555)], .012), s * .062, s * .0765, CATMERAH, .006, 'spatbor_sisi')
        lempeng(bulat([(.638, .588), (.662, .570), (.700, .572, .004), (.712, .583, .004), (.67, .591)], .006), s * .0745, s * .0768, HITAM, .0004, 'celah', False); baut([(s * .0765, .552, .625), (s * .0765, .445, .684)], .006)

# ---------- tank, seat, tail ----------
def tangki(m):
    # a broken-edged trapezoid across: a nearly flat top to the shoulder, an upright side that leans out to its widest line, a lower part that goes in again. Heights and half widths along z
    TT = [(-.207, .787), (-.202, .808), (-.187, .845), (-.170, .872), (-.150, .892), (-.125, .910), (-.034, .968), (-.012, .979), (.012, .984), (.06, .984), (.11, .977), (.17, .960), (.22, .941), (.26, .919), (.285, .897), (.298, .875)]
    WW = [(-.207, .112), (-.202, .125), (-.187, .139), (-.170, .149), (-.150, .1555), (-.125, .158), (-.045, .167), (.03, .173), (.11, .176), (.17, .168), (.23, .154), (.27, .137), (.298, .100)]
    n = lambda P: (lambda z: np.interp(z, *zip(*P))); at, le = (lambda z: np.mean([n(TT)(z + d) for d in (-.002, 0, .002)])), n(WW)
    bahu = n([(-.207, .80), (-.187, .85), (-.145, .87), (-.05, .86), (.05, .84), (.17, .80), (.298, .74)]); turun = n([(-.207, .010), (-.171, .013), (-.150, .020), (-.05, .030), (.05, .034), (.17, .032), (.27, .026), (.298, .02)])  # the shoulder: its share of the half width, how far under the middle of the top
    lb = n([(-.207, .77), (-.187, .79), (-.145, .805), (-.05, .825), (.02, .85), (.11, .862), (.20, .858), (.27, .855), (.298, .85)]); bw = n([(-.207, .745), (0, .74), (.20, .78), (.298, .835)]); lw = n([(-.207, .92), (-.10, .87), (0, .87), (.06, .92), (.1, .95), (.298, .9)])
    zz = np.array([-.207, -.202, -.195, -.187, -.179, -.170, -.160, -.150, -.138, -.125, -.095, -.06, -.034, -.022, -.012, .0, .012, .035, .06, .085, .11, .14, .17, .20, .22, .24, .26, .285, .298])
    def ring(z, e=0):  # half of it, from the middle of the top down the +x side
        t, w = at(z), le(z); S = np.array([w * bahu(z), t - turun(z)]); W = np.array([w, min(lb(z), S[1] - .012)]); B = np.array([w * lw(z), min(bw(z), W[1] - .012)]); A = np.array([0, t]); H = [A, A + (S - A) * [.55, .36]]
        for a, b, c, r in ((H[1], S, W, .007), (S, W, B, .03)):
            u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu * .4, lv * .4); u, v = u / lu * q, v / lv * q; H += [b + u, b + v] if r < .02 else [b + u, b + (u + v) * .27, b + v]
        H += [B]; H = np.array(H); d = np.gradient(H, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; H = H + e * np.column_stack([-d[:, 1], d[:, 0]]); H[0, 0] = 0; return np.column_stack([H, np.full(len(H), z)])
    R = [(lambda h: np.vstack([h, h[:0:-1] * [-1, 1, 1]]))(ring(z)) for z in zz]; V = np.vstack(R + [[R[0].mean(0)], [R[-1].mean(0)]]); kulit(R, CAT, 'tangki', sisi_uv(V))
    donor(m, X_K(m, 93), lambda V: np.column_stack([np.zeros(len(V)), np.full(len(V), at(.05) + .001 - .985), np.full(len(V), .055 - .145)]), (.05, .05, .052, .35, .6), nama='tutup_tangki')
    putar((0, at(.05) - .004, .05), (0, 1, 0), [(0, .038), (.0058, .038), (.0062, 1e-9)], (.05, .05, .052, .35, .6), 24, 'tutup_tangki')
    # the seam of the front cover of the tank: a dark line over the top, down both sides
    zs = lambda y: np.interp(y, [.85, .88, .955, .99], [.232, .226, .156, .13]); P = []
    for a_ in np.linspace(.4, 6.6, 15):
        z = .2
        for _ in range(12): h = ring(z, .0012); q = [np.interp(a_, np.arange(len(h)), h[:, c]) for c in range(3)]; z = zs(q[1])
        P.append((*q, .0016))
    P = P[::-1] + [(-x, y, z, r) for x, y, z, r in P]; pipa(P, HITAM, 4, 'garis_tangki')
    # the field under the tank, the dark knee pad, the cover below them, all as skins over the frame
    f = dangkal([(-.077, .653, .146), (.022, .744, .160), (-.315, .708, .122), (-.135, .765, .146), (0, .757, .160), (-.2, .74, .138), (-.40, .70, .125), (-.17, .552, .146), (-.04, .60, .158), (-.36, .60, .138), (-.2, .64, .144), (-.012, .625, .162), (.05, .69, .172), (.10, .745, .172), (.05, .61, .165)])
    panel(bulat([(-.315, .707, .003), (-.22, .727), (-.138, .748, .012), (-.137, .772, .006), (-.05, .765), (.008, .758, .008), (.022, .741, .008), (.0, .712), (-.07, .660, .012), (-.10, .655, .01), (-.20, .678)], .008), f, CAT, h=.03, nama='sisipan', bibir=.012)
    g = dangkal([(-.015, .80, .166), (.0, .765, .164), (.022, .744, .164), (.10, .868, .181), (.06, .862, .180), (.235, .846, .160), (.17, .80, .184), (.10, .75, .181), (.05, .70, .175), (.0, .65, .168), (-.07, .655, .150), (.09, .81, .186), (.03, .76, .174)])
    panel(bulat([(.234, .849, .004), (.17, .859), (.10, .871, .01), (.057, .861, .012), (.0, .822), (-.019, .796, .006), (-.004, .770), (.018, .748, .006), (.021, .732, .006), (-.0, .706), (-.065, .660, .01), (-.075, .652), (-.02, .615), (.0, .64), (.05, .695), (.115, .757), (.19, .81)], .008), lambda Q: g(Q, .001), GELAP, h=.03, nama='bantalan', bibir=.012)
    panel(bulat([(-.425, .714, .004), (-.315, .710), (-.20, .681), (-.10, .658), (-.06, .657), (-.0, .638), (-.012, .612), (-.10, .553), (-.155, .522, .012), (-.21, .531, .012), (-.30, .578), (-.40, .645, .004)], .01), lambda Q: f(Q, -.004), GELAP, h=.035, nama='tutup_samping', bibir=.03)
    P = bulat([(-.31, .676), (-.135, .640), (-.115, .600), (-.158, .548), (-.18, .552)], .006); panel(P, lambda Q: f(Q, -.0028), (.026, .026, .028, .42, 0), h=.04, nama='tutup_samping', balik=None); baut([(s * .1465, .553, -.170) for s in (1, -1)], .007, ALU)
def X_K(m, *a): return np.isin(m.komp, a) & m.ada
def jok():
    def bantal(zz, top, bot, wid, e=3., nama='jok'):
        t, b, w = garis(top), garis(bot), garis(wid); a = np.radians([-150, -90, -30, -4, 12, 28, 46, 68, 90, 112, 134, 152, 168, 184]); R = []
        for z in zz: T, B, W = t(z), b(z), w(z); c = B + .45 * (T - B); cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (T - c) * np.abs(sn) ** (2 / e), c - (c - B) * np.abs(sn) ** .5); x = W * np.sign(cs) * np.abs(cs) ** (2 / e); R.append(np.column_stack([x, y, np.full(len(a), z)]))
        kulit(R, JOK, nama)
    bantal(np.concatenate([[-.133, -.137, -.146], np.linspace(-.16, -.49, 15), [-.5]]), [(-.133, .755), (-.137, .764), (-.146, .774), (-.17, .788), (-.21, .797), (-.30, .797), (-.36, .808), (-.42, .834), (-.47, .858), (-.5, .866)], [(-.133, .744), (-.2, .727), (-.30, .706), (-.42, .712), (-.45, .758), (-.48, .81), (-.5, .84)], [(-.133, .128), (-.15, .136), (-.2, .142), (-.3, .146), (-.38, .150), (-.44, .152), (-.5, .150)], 2.9)
    bantal(np.concatenate([[-.478, -.4805, -.487, -.499], np.linspace(-.52, -.775, 9), [-.788, -.794]]), [(-.478, .872), (-.4805, .882), (-.487, .896), (-.499, .908), (-.52, .917), (-.56, .921), (-.62, .920), (-.70, .927), (-.775, .938), (-.788, .934), (-.794, .925)], [(-.478, .850), (-.49, .838), (-.55, .842), (-.65, .864), (-.72, .882), (-.794, .905)], [(-.478, .096), (-.4805, .106), (-.487, .120), (-.499, .130), (-.52, .136), (-.60, .131), (-.70, .115), (-.775, .100), (-.788, .094), (-.794, .088)], 3.4)
def ekor():
    # side panels: a crease runs from the front corner to the grab rail, above it the skin leans in to the seat
    f0 = dangkal([(-.401, .662, .155), (-.44, .735, .172), (-.50, .82, .186), (-.60, .75, .150), (-.60, .83, .166), (-.72, .815, .118), (-.72, .865, .130), (-.82, .87, .098), (-.52, .70, .152), (-.70, .84, .128)]); lipat = garis([(-.90, .915), (-.72, .866), (-.60, .834), (-.52, .806), (-.46, .77), (-.39, .72)])
    f = lambda Q: f0(Q) - np.outer(np.clip(Q[:, 1] - lipat(Q[:, 0]), 0, 1) * .85, [1, 0, 0])
    panel(bulat([(-.404, .658, .004), (-.44, .728), (-.47, .785), (-.503, .845, .012), (-.56, .853), (-.65, .872), (-.722, .887, .006), (-.715, .866), (-.70, .848), (-.78, .866), (-.825, .884, .003), (-.808, .862, .006), (-.72, .815), (-.65, .778), (-.57, .728), (-.50, .688)], .008), f, CAT, h=.025, tepi=.02, nama='ekor', bibir=.018)
    for s in (1, -1):
        putar((s * .150, .705, -.478), (s, 0, 0), [(0, .010), (.008, .009), (.0085, .005), (.006, .0045), (.006, 1e-9)], BAJA, 10, 'baut')
        pita([(-.685, .846, -.690, .834, s * .137), (-.72, .882, -.705, .838, s * .137), (-.78, .902, -.765, .865, s * .127), (-.84, .921, -.83, .890, s * .118), (-.89, .936, -.885, .915, s * .108), (-.922, .941, -.920, .930, s * .097)], .022, GELAP, .005, nama='pegangan')
    ring = lambda z, w, a, b, e=2.6: [(x, y, z) for x, y in cincin(w, (a - b) / 2, 20, e, y=(a + b) / 2)]
    R = [ring(z, w, a, b) for z, w, a, b in ((-.775, .100, .935, .880), (-.80, .099, .944, .878), (-.85, .092, .951, .885), (-.89, .082, .952, .897), (-.915, .070, .948, .912), (-.928, .052, .941, .924))]; V = np.vstack(R + [[np.mean(R[0], 0)], [np.mean(R[-1], 0)]]); kulit(R, CAT, 'ekor_atas', sisi_uv(V))
    R = [ring(z, w, a, b, 2.4) for z, w, a, b in ((-.79, .088, .905, .868), (-.83, .088, .915, .861), (-.87, .083, .925, .859), (-.90, .073, .931, .870), (-.918, .058, .932, .889), (-.926, .042, .929, .906))]; V = np.vstack(R + [[np.mean(R[0], 0)], [np.mean(R[-1], 0)]]); kulit(R, (.50, .010, .012, .14, 0), 'lampu_belakang', np.column_stack([EKOR[0] + EKOR[2] * (.02 + .96 * (V[:, 0] + .1) / .2), EKOR[1] + EKOR[3] * (.02 + .96 * np.clip((.935 - V[:, 1]) / .09, 0, 1))]))
    P = [(-.24, .70, .58, .105), (-.33, .70, .59, .118), (-.40, .73, .63, .132), (-.46, .80, .675, .136), (-.55, .85, .715, .124), (-.65, .87, .765, .108), (-.74, .875, .79, .098), (-.80, .868, .785, .092), (-.86, .848, .776, .082), (-.92, .818, .775, .066), (-.975, .806, .778, .055), (-.99, .80, .784, .045)]; kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w * 1.02, (a + b) / 2), (-w * .72, b), (w * .72, b), (w * 1.02, (a + b) / 2), (w, a)], .012, 2)] for z, a, b, w in P], PLASTIK, 'buntut')
    # number plate holder, its lamp, the red reflector, indicators
    P = kurva([(-.90, .785), (-.955, .755), (-.985, .70), (-1.01, .64), (-1.035, .575), (-1.058, .518)], 3); w = np.interp(np.arange(len(P)), [0, 3, 6, 9, 12, 15], [.055, .058, .066, .066, .058, .036]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.column_stack([d[:, 1], -d[:, 0]]) * .005
    kulit([[(k * a, p[1] + e * c[1], p[0] + e * c[0]) for k, e in ((-1, .6), (-.94, 1), (.94, 1), (1, .6), (1, -3), (.93, -3), (.93, -1), (-.93, -1), (-.93, -3), (-1, -3))] for p, a, c in zip(P, w, q)], PLASTIK, 'gantungan'); kotak((0, .775, -.985), (.075, .020, .02), 0, PLASTIK); kotak((0, .752, -.984), (.062, .022, .012), 12, MERAH)
    for s in (1, -1):
        pipa([(s * .05, .790, -.935, .010), (s * .12, .772, -.935, .008), (s * .135, .769, -.935, .010)], KARET, 8)
        for D, mt in ((((.040, .008, .007), (.026, .024, .015), (0, .034, .0205), (-.005, .034, .0205)), PLASTIK), (((-.004, .0325, .019), (-.016, .028, .0165), (-.026, .016, .010)), (.80, .40, .12, .14, 0))): kulit([[(s * .170 + a, .767 + b, -.930 + e) for a, b in cincin(w_, h, 12, 2.2)] for e, w_, h in D], mt, 'sein')

# ---------- frame, swing arm, foot rests, chain ----------
def rangka(m):
    gb = AB[0] - .3
    for s in (1, -1):
        pita([(.34, .80, .35, .72, s * .06), (.26, .76, .27, .67, s * .10), (.16, .70, .16, .60, s * .135), (.06, .64, .07, .545, s * .147), (-.04, .585, -.02, .49, s * .146), (-.13, .535, -.085, .44, s * .144), (-.205, .50, -.095, .39, s * .143), (-.228, .43, -.10, .335, s * .143), (-.222, .34, -.10, .29, s * .140), (-.205, .265, -.115, .245, s * .134)], .034, GELAP, .007, nama='rangka')
        baut([(s * .143, .40, -.155), (s * .142, .295, -.13)], .014, BAJA); baut([(s * .146, .555, -.02)], .009)
        pipa([(s * .125, .50, -.19, .011), (s * .126, .575, -.33, .011), (s * .110, .635, -.42, .010)], RANGKA, 8)
        # hanger of the rider's foot: heel plate, the frame with its hole, peg
        x = s * .160; lempeng(bulat([(-.330, .472), (-.322, .482), (-.268, .452), (-.240, .392), (-.262, .352), (-.286, .362)], .008), x - s * .006, x + s * .002, ALU, .003, 'pijakan')
        for a, b, w in (((-.245, .385), (-.172, .395), .009), ((-.268, .358), (-.140, .312), .0085), ((-.172, .395), (-.140, .312), .008), ((-.245, .39), (-.262, .355), .010)): a, b = np.array(a), np.array(b); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w; lempeng([a - n - d * w, b - n + d * w, b + n + d * w, a + n - d * w], x - s * .007, x + s * .003, ALU, .003, 'pijakan')
        baut([(x + s * .003, .395, -.172), (x + s * .003, .312, -.140)], .0085, BAJA)
        kotak((s * .172, .345, -.248), (.03, .028, .032), 0, ALU); pipa([(s * .180, .345, -.250, .011), (s * .186, .345, -.250, .0135), (s * .262, .350, -.256, .0125), (s * .268, .350, -.256, .009)], KARET, 8, 'pijakan')
        yt = .282 if s < 0 else .272; pipa([(s * .172, .310, -.200, .0075), (s * .176, .285, -.150, .007), (s * .178, yt, -.075, .007)], ALU, 6, 'pijakan'); pipa([(s * .172, yt, -.075, .0075), (s * .212, yt, -.073, .0075)], ALU if s < 0 else KARET, 6, 'pijakan'); kotak((s * .165, .312, -.200), (.018, .02, .02), 0, ALU)
        # hanger of the passenger's foot, with the loop behind it and the folded peg
        x = s * .150; bar = lambda a, b, w, w2=None: (lambda a, b: (lambda d: (lambda n: lempeng([a - n * w - d * w * .6, b - n * (w2 or w) + d * (w2 or w) * .6, b + n * (w2 or w) + d * (w2 or w) * .6, a + n * w - d * w * .6], x - s * .007, x + s * .005, ALU, .003, 'pijakan_belakang'))(np.array([-d[1], d[0]])))((b - a) / np.linalg.norm(b - a)))(np.array(a), np.array(b))
        bar((-.408, .612), (-.488, .482), .0085, .0095); bar((-.338, .568), (-.488, .474), .0085, .0095); bar((-.408, .612), (-.338, .568), .0085); bar((-.500, .482), (-.572, .552), .006, .005); bar((-.572, .552), (-.556, .506), .005); bar((-.556, .506), (-.500, .468), .005, .006); bar((-.478, .488), (-.515, .455), .013)
        [putar((x + s * .004, yy, zz), (s, 0, 0), [(0, .0135), (.004, .0125), (.0045, .008), (.002, .007), (.002, 1e-9)], ALU, 12, 'pijakan_belakang') for zz, yy in ((-.408, .612), (-.338, .568))]; pipa([(x + s * .010, .468, -.500, .012), (x + s * .014, .440, -.520, .013), (x + s * .016, .415, -.535, .010)], KARET, 8, 'pijakan_belakang')
        # swing arm: a deep beam with a ridge, the axle block
        pita([(-.16, .425, -.16, .335, s * .098), (-.28, .440, -.28, .335, s * .102), (-.38, .448, -.38, .328, s * .107), (-.47, .430, -.47, .315, s * .111), (-.56, .390, -.56, .296, s * .114), (-.64, .352, -.64, .283, s * .115), (-.745, .338, -.745, .288, s * .115)], .024, RANGKA, .008, .42, 'lengan')
        lempeng(bulat([(-.755, .345), (-.66, .345), (-.655, .285), (-.755, .28)], .008), s * .110, s * .121, RANGKA, .003, 'as_belakang'); kotak((s * .121, AB[0], AB[1] - .005), (.006, .032, .05), 0, BAJA); putar((s * .124, *AB), (s, 0, 0), [(0, .016), (.009, .016), (.009, .009), (.014, .009), (.014, 1e-9)], ALU, 12)
    pipa([(-.13, .395, -.155, .02), (.13, .395, -.155, .02)], RANGKA, 10); kotak((0, .39, -.31), (.19, .07, .05), 0, RANGKA); kotak((0, .70, -.27), (.19, .05, .30), 0, HITAM); kotak((0, .66, .06), (.20, .16, .34), 28, HITAM); pipa([(-.09, *AB, .011), (.09, *AB, .011)], BAJA, 8)
    # guard over the chain that runs out behind, mudguard over the rear tyre, spring, fluid bottle, stand
    lempeng(bulat([(-.87, .392), (-.86, .400), (-.56, .462), (-.46, .500), (-.36, .490), (-.36, .455), (-.45, .458), (-.54, .425), (-.70, .390)], .008), .086, .116, PLASTIK, .004, 'tutup_rantai')
    R = []
    for a in np.radians(np.linspace(74, 12, 15)): q = np.degrees(a); r = np.interp(q, [12, 40, 66, 74], [.345, .342, .345, .334]); w = .080 * np.interp(q, [12, 24, 66, 74], [.9, 1, 1, .6]); t = np.linspace(-1, 1, 7); L = [(w * b, r - .05 * abs(b) ** 3) for b in t]; R.append([(c, AB[0] + d * np.sin(a), AB[1] + d * np.cos(a)) for c, d in L + [(c * .95, d - .004) for c, d in reversed(L)]])
    kulit(R, PLASTIK, 'spatbor_belakang')
    A, B = np.array([0, .62, -.20]), np.array([0, .38, -.27]); pipa([(*A, .016), (*(A * .55 + B * .45), .016), (*(A * .54 + B * .46), .009), (*B, .009)], MESIN, 8); t = np.linspace(0, 1, 40); g = t * 6 * 2 * np.pi; d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.1 + .8 * a) + .034 * (u * np.cos(b) + v * np.sin(b))), .0062) for a, b in zip(t, g)], (.03, .03, .032, .35, .3), 4, 'per')
    putar((-.128, .525, -.352), (0, 1, 0), [(0, .0005), (0, .017), (.036, .019), (.037, .021), (.05, .021), (.054, .018), (.054, 1e-9)], (.42, .40, .34, .35, 0), 12, 'minyak_rem'); selang([(-.128, .525, -.352), (-.128, .47, -.30), (-.13, .42, -.26)], .004, KARET)
    pipa([(.115, .245, -.10, .013), (.128, .215, -.17, .0105), (.134, .205, -.33, .0095)], RANGKA, 8); kotak((.136, .203, -.345), (.03, .012, .045), 0, RANGKA); kotak((.115, .235, -.10), (.03, .045, .05), 0, RANGKA)
    donor(m, X_K(m, 32), (-.012, gb, AB[1] + .70), (.12, .12, .125, .45, .7), AB, 'gir'); donor(m, X_K(m, 45, 50, 177, 179), (-.012, gb, AB[1] + .70), MESIN, nama='kaliper')
    rantai()
def rantai(gd=(.355, -.075)):  # as in tools/xsr.py: a band along the two sprockets, its links are in the picture
    t = np.linspace(-np.pi / 2, np.pi / 2, 17); g0, g1 = .118, .037; P = [(AB[0] + g0 * np.sin(q), AB[1] - g0 * np.cos(q)) for q in t] + [(gd[0] + g1 * np.sin(q), gd[1] + g1 * np.cos(q)) for q in t[::-2]]; P = np.array(P); i = [np.linspace(P[k], P[(k + 1) % len(P)], 2 + int(np.hypot(*(P[(k + 1) % len(P)] - P[k])) / .06))[:-1] for k in range(len(P))]; P = np.vstack(i + [P[:1]]); d = np.gradient(P, axis=0); d[0] = d[-1] = d[0] + d[-1]; d /= np.linalg.norm(d, axis=1)[:, None]
    V, F, U = [], [], []; q = np.column_stack([-d[:, 1], d[:, 0]]) * .0078; j = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]) / .0254; pot = lambda w: (.32 + .66 * w)
    for i in range(len(P) - 1):
        l = (j[i + 1] - j[i]) / 8; u0 = (j[i] / 8) % 1; u0 = u0 if u0 + l <= 1 else 1 - l
        for (xa, sa), (xb, sb), v0, v1 in (((.107, 1), (.107, -1), .54, .60), ((.091, 1), (.091, -1), .54, .60), ((.107, 1), (.091, 1), .62, .68), ((.107, -1), (.091, -1), .62, .68)): o = len(V); V += [[xx, *(P[k] + q[k] * ss)] for k, xx, ss in ((i, xa, sa), (i, xb, sb), (i + 1, xb, sb), (i + 1, xa, sa))]; U += [[pot(u0), v0], [pot(u0), v1], [pot(u0 + l), v1], [pot(u0 + l), v0]]; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    V = np.array(V); F = np.array(F); T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k = np.repeat(np.arange(len(P) - 1), 8); c = T.mean(1) - np.column_stack([np.full(len(k), .099), (P[k] + P[k + 1]) / 2]); w = (n * c).sum(1) < 0; F[w] = F[w][:, ::-1]; out.append(dict(name='rantai', V=V, F=F, mat=(.34, .32, .28, .42, .65), UV=np.array(U), roda=None))

# ---------- engine and exhaust ----------
def mesin():
    lempeng(bulat([(-.115, .42), (-.09, .48), (.06, .50), (.13, .45), (.165, .37), (.150, .28), (.10, .235), (-.10, .235)], .02), -.105, .105, MESIN, .01, 'karter'); lempeng(bulat([(-.06, .46), (.03, .52), (.10, .50), (.165, .41), (.165, .31), (.12, .30), (.0, .40)], .012), -.092, .092, (.10, .10, .104, .45, .5), .008, 'karter')
    P = bulat([(-.105, .43), (-.08, .490), (-.02, .525), (.05, .515), (.095, .465), (.108, .40), (.09, .335), (.05, .295), (-.05, .285), (-.095, .33)], .022, 4); lempeng(P, -.1, -.134, MESIN, .008, 'tutup_mesin', False); lempeng(ciut(P, .012), -.13, -.141, MESIN, .006, 'tutup_mesin', False)
    putar((-.134, .435, .0), (-1, 0, 0), [(0, .078), (.016, .076), (.024, .071), (.028, .062), (.0275, .056), (.031, .052), (.033, .03), (.0335, 1e-9)], MESIN2, 26, 'kopling'); putar((-.13, .335, .045), (-1, 0, 0), [(0, .036), (.012, .034), (.017, .028), (.018, 1e-9)], MESIN2, 20, 'pompa'); baut([(-.133, yy, zz) for zz, yy in ciut(P, .007)[::4]], .0062, BAJA, .006); putar((-.134, .500, -.055), (-1, .5, 0), [(0, .014), (.014, .014), (.018, .010), (.018, 1e-9)], MESIN, 12)
    P = bulat([(-.01, .455), (.06, .475), (.125, .435), (.150, .37), (.135, .305), (.07, .275), (-.01, .29)], .025, 4); lempeng(P, .1, .125, MESIN, .008, 'tutup_mesin', False); putar((.123, .372, .074), (1, 0, 0), [(0, .074), (.014, .072), (.022, .065), (.024, .046), (.021, .042), (.022, 1e-9)], MESIN2, 24, 'magnet'); putar((.146, .385, .074), (1, 0, 0), [(-.004, .021), (.0015, .020), (.002, 1e-9)], ALU, 16, 'magnet'); putar((.124, .39, .014), (1, 0, 0), [(0, .011), (.006, .010), (.0065, 1e-9)], ALU, 10); baut([(.124, yy, zz) for zz, yy in ciut(P, .007)[::8]], .0062, BAJA, .006)
    lempeng(bulat([(-.115, .44), (-.02, .44), (-.012, .40), (-.012, .31), (-.05, .275), (-.105, .30), (-.125, .37)], .025, 4), .098, .121, MESIN2, .008, 'tutup_gir', False); baut([(.12, .425, -.10), (.12, .42, -.03), (.12, .30, -.06)], .0062, BAJA)
    a = 35; d = lambda h, f=0, xx=0: (xx, .465 + h * np.cos(np.radians(a)) - f * np.sin(np.radians(a)), .075 + h * np.sin(np.radians(a)) + f * np.cos(np.radians(a))); ABU = (.07, .07, .073, .45, .5)
    kotak(d(.045), (.13, .12, .12), a, ABU, .006, 'silinder'); kotak(d(.13), (.15, .08, .135), a, (.10, .10, .104, .45, .5), .008, 'kepala_silinder'); kotak(d(.185), (.15, .045, .13), a, MESIN, .012, 'tutup_klep'); baut([(s * .076, *d(.13, f)[1:]) for s in (1, -1) for f in (-.05, 0, .05)], .006, BAJA); putar(d(.13, 0, -.074), (-1, 0, 0), [(0, .030), (.01, .029), (.013, .024), (.013, 1e-9)], MESIN2, 16)
    selang([(-.08, .52, .06), (-.115, .55, .04), (-.118, .585, .0), (-.09, .61, -.06)], .009, KARET, 8); selang([(.08, .52, .06), (.115, .54, .03), (.118, .57, -.03), (.09, .60, -.08)], .008, KARET, 8); selang([(.10, .50, .02), (.124, .47, -.04), (.124, .42, -.09)], .005, KARET); kotak((-.112, .575, .035), (.022, .05, .06), 20, (.42, .41, .38, .4, .2), .004)
    # radiator behind the front wheel, with its fan housing
    a = 12; c = np.array([0, .575, .335]); ey, ez = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); titik = lambda x, y, z: c + np.array([x, 0, 0]) + ey * y + ez * z; AR = (.05, .05, .052, .45, .4)
    kotak(c, (.27, .19, .026), a, AR, .003, 'radiator'); p = X._isi('kisi_radiator', [titik(*q) for q in ((-.125, -.085, .0142), (.125, -.085, .0142), (.125, .085, .0142), (-.125, .085, .0142))], [[0, 1, 2], [0, 2, 3]], (.055, .055, .058, .6, .2), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]])
    kotak(titik(0, .10, .002), (.27, .016, .034), a, MESIN, .003); kotak(titik(0, -.10, .002), (.27, .016, .034), a, MESIN, .003); lempeng(bulat([(.30, .46), (.335, .46), (.32, .34), (.28, .27), (.255, .28), (.285, .35)], .01), -.10, .10, PLASTIK, .004, 'penahan')
    # what one sees between the fairing and the wheel: a dark back wall over the radiator
    lempeng(bulat([(.36, .68), (.385, .69), (.52, .735), (.66, .742), (.66, .752), (.50, .755), (.36, .72)], .006), -.16, .16, PLASTIK, .003, 'dinding')
def knalpot():
    P = kurva([(-.03, .55, .20), (-.04, .515, .245), (-.055, .44, .262), (-.065, .35, .250), (-.07, .27, .21), (-.08, .215, .14), (-.09, .205, 0), (-.105, .212, -.12), (-.135, .245, -.215), (-.150, .268, -.27)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 20, 27], [.0185, .020, .025])]), (.10, .095, .09, .42, .6), 10, 'pipa_knalpot')
    A, B = np.array([-.158, .262, -.250]), np.array([-.200, .556, -.860]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1]); BAJ = (.43, .425, .42, .27, .85); el = lambda t, w, h, o=0.: [A + d * t + u * a + v * (b + o) for a, b in cincin(w, h, 24, 2.3)]
    # the narrow part: pipe under a cover of bright steel that widens to the can
    kulit([el(-.03, .024, .026, -.004), el(.0, .031, .036, -.003), el(.06, .034, .040, -.002), el(.16, .036, .044), el(.22, .040, .048), el(.275, .046, .053), el(.305, .0485, .0555), el(.312, .048, .055)], (.36, .355, .35, .33, .85), 'knalpot')
    pipa([(*(A + d * .02 + u * .026 + v * .026), .012), (*(A + d * .15 + u * .030 + v * .032), .0135), (*(A + d * .27 + u * .034 + v * .040), .012)], (.42, .415, .41, .3, .85), 8, 'knalpot'); kulit([el(.306, .048, .055), el(.309, .0525, .0595), el(.316, .0525, .0595), el(.318, .051, .058)], HITAM, 'knalpot')
    kulit([el(.317, .0505, .0575), el(.320, .052, .059), el(l - .062, .0535, .0605), el(l - .058, .052, .059)], BAJ, 'knalpot')
    tk = lambda t, w, h, c: [A + d * (t + c * b / h) + u * a + v * b for a, b in cincin(w, h, 24, 2.3)]  # the black end, cut on a slant
    kulit([tk(l - .064, .054, .061, .004), tk(l - .060, .057, .064, .004), tk(l - .035, .0565, .0635, .010), tk(l - .006, .051, .057, .018), tk(l - .002, .045, .051, .018), tk(l - .012, .039, .045, .018)], (.018, .018, .02, .45, 0), 'ujung_knalpot')
    f = el(l - .030, .039, .045); kulit([f, el(l - .029, .039, .045)], HITAM, 'ujung_knalpot'); q = A + d * (l - .034) + v * .004; putar(q, d, [(0, .021), (.024, .021), (.024, .0165), (.004, .016), (.004, 1e-9)], BAJA, 16, 'ujung_knalpot')
    kotak(A + d * .40 + v * .062 - u * .012, (.02, .05, .035), 30, RANGKA, .004, 'gantungan_knalpot'); putar(A + d * .035 + u * .036 - v * .004, u, [(0, .010), (.004, .009), (.0045, 1e-9)], HITAM, 10, 'knalpot')

# ---------- together ----------
def simpan():
    KEL = {}; rata = {k: ((q ** 2.2).mean((0, 1)) @ [.3, .6, .1]) for k, q in tambal().items()}; L = None  # panels with a drawing are smoothed together, every other part by itself
    for i, p in enumerate(out): KEL.setdefault(p['name'] if p['name'] in BERGAMBAR | BUTA else i, []).append(p)
    for kk, P in KEL.items():
        V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
        for p in P:
            k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; uv = p['UV'] if p['name'] in BERGAMBAR and len(p['UV']) and p['mat'] is not PLASTIK else np.array(p['UV']) * .5  # the picture of tools/xsr.py fills the first quarter
            V.append(p['V']); UV.append(uv); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(np.array(p['F']) + n); n += k
        V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; q = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)); p = P[0]
        if isinstance(kk, int) and np.allclose(p['UV'], X.PUTIH) and p['mat'] is not AMBER and not (p['name'] == 'sein' and p['mat'][0] > .5): q = ausi(q, p, kk, rata)
        elif p['name'].startswith('spatbor'): a = np.clip((.02 + .20 * np.clip((.60 - q['V'][:, 1]) / .30, 0, 1)) * (1 + .5 * awan(q['V'], 41, 22)), 0, .45)[:, None]; q['C'][:, :3] = q['C'][:, :3] * (1 - a) + np.array([.27, .20, .14]) * a
        elif p['name'].startswith('roda'): q['C'][:, :3] = q['C'][:, :3] * 1.75 + [.006, .004, .001]  # the tread, made up for its darker picture
        L = kd.join(L, q) if L else q
    lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_cbr', [L], gambar(), size); print('p_cbr:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv:  # the points of DUDUK.cbr.potong in modif.js: one on each loose part of the silencer, the corner farthest from all other parts
        S = [p for p in out if p['name'] in ('knalpot', 'ujung_knalpot', 'gantungan_knalpot')]; O = np.vstack([p['V'] for p in out if p['name'] not in ('knalpot', 'ujung_knalpot', 'gantungan_knalpot')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__':
    m = Motor('naked'); roda(); garpu(); fairing(); kokpit(m); tangki(m); jok(); ekor(); rangka(m); mesin(); knalpot(); simpan()
