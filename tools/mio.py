# Builds the Yamaha Mio Sporty of 2006 to 2007 (jalan-desa/assets/models/p_mio.glb and .jpg) after photographs, with the mechanical parts of the
# game's own "Yamaha Vino" (p_vino.glb, CC BY 4.0, see CREDITS.md). Needs nothing outside the repository.
#
#   python -P tools/mio.py  and then  python -P tools/cat_motor.py mio        (--potong prints the cut points for DUDUK.mio in modif.js, --daftar the triangles per part)
#
# Kept from the donor, moved to their new places: crankcase, fan housing, air box, swing plate, rear shock with its spring, centre stand, grips, levers and switches.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/satria.py. The outlines in
# z and y were read off a square-on photograph of the right side with a grid over it (axles at z = +-0.62); the widths come from photographs of the front, the
# rear and slanted ones. No maker's name is on the scooter.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S
from cat_motor import Motor
from PIL import Image, ImageDraw, ImageFont
from scipy.interpolate import PchipInterpolator
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import Delaunay
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, cakram, donor
from satria import derau, landai, rapat, dalam, _campur

AD, AB = np.array([.241, .62]), np.array([.250, -.62])  # axles: y, z
CAT = (.012, .062, .215, .3, .25)  # the paint: metallic blue. Nothing else has this pair of roughness and metalness
PLASTIK, PLASTIK2, RANGKA, MESIN, KARET, JOK, PELEK = (.018, .018, .019, .6, 0), (.015, .015, .016, .5, 0), (.014, .014, .015, .42, .2), (.030, .030, .031, .5, .4), (.012, .012, .012, .9, 0), (.020, .019, .019, .62, 0), (.013, .013, .014, .4, .3)
COR, ALU, BAJA, KROM, HITAM, KILAP = (.20, .20, .20, .5, .6), (.40, .40, .41, .36, .8), (.27, .27, .28, .42, .75), (.60, .60, .62, .16, .9), (.004, .004, .004, .9, 0), (.012, .012, .013, .16, 0)
PERAK, KACA = (.36, .37, .39, .36, .55), (1., 1., 1., .11, 0)  # silver paint of the grab rail; KACA: glass whose colour is in the picture
PIPA = (.020, .019, .020, .5, .4)

# ---------- places in the picture (pixels): tread and disc on top, three charts of the paint, lamps, dial, and one tile for all other parts ----------
NP, DASAR = 1024, .25  # picture size, brightness (linear) that means "no change"
PETAK = dict(depan=(0, 376, 340, 784), samping=(344, 376, 830, 636), spatbor=(344, 640, 830, 784), lampu=(834, 376, 1024, 480), ekor=(834, 484, 1024, 580), jam=(834, 584, 1024, 716), sein=(0, 214, 340, 370), putih=(834, 724, 1024, 780), umum=(0, 792, 1024, 1024))
SK = dict(depan=950, samping=640, spatbor=640, lampu=700, ekor=840, jam=1080, sein=1080)  # pixels per metre
def tempat(n, a, b): x0, y0, x1, y1 = PETAK[n]; return np.column_stack([np.clip(x0 + 4 + a * SK[n], x0 + 2, x1 - 2), np.clip(y0 + 4 + b * SK[n], y0 + 2, y1 - 2)]) / NP
uv_depan = lambda V: tempat('depan', V[:, 0] + .172, .915 - V[:, 1])
uv_samping = lambda V: tempat('samping', V[:, 2] + .82, .80 - V[:, 1])
uv_spatbor = lambda V: tempat('spatbor', V[:, 2] - .40 + (V[:, 1] - .45) * .5, V[:, 0] * .8 + .105 + 0 * V[:, 1])
uv_lampu = lambda V: tempat('lampu', V[:, 0] + .13, 1.032 - V[:, 1])
uv_sein = lambda V: tempat('sein', V[:, 0] + .1535, .757 - V[:, 1])
uv_ekor = lambda V: tempat('ekor', .11 - V[:, 0], .764 - V[:, 1])

# ---------- building blocks of this scooter ----------
def cangkang(P, M, mat, lubang=(), tekuk=(), h=.03, tebal=.005, b=.0035, r=.008, geser=0., luar=(0, 0, 1), belakang=PLASTIK, uv=None, nama='panel', sisi=(1,)):
    """A curved panel: outline P and holes in the plane (u, v), M(points) gives their places in space; `tekuk`: lines along which it folds, so that the fold stays sharp.
    Narrow bevel b all round, black inside `tebal` behind it. `luar`: rough direction it looks. sisi (1, -1): both sides of the bike."""
    T0 = [rapat(bulat(p, r), h) for p in (P, *lubang)]; arah = lambda p: np.sign((p[:, 0] * np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1) * p[:, 1]).sum()); T0 = [p if (arah(p) > 0) == (i == 0) else p[::-1] for i, p in enumerate(T0)]
    I0 = [ciut(T0[0], b)] + [ciut(p, -b) for p in T0[1:]]; Q = np.vstack(I0); lo, hi = Q.min(0), Q.max(0); isi = lambda g: g[dalam(g, I0[0]) & ~(np.any([dalam(g, p) for p in I0[1:]], axis=0) if len(I0) > 1 else np.zeros(len(g), bool))]; jauh = lambda g, q, d: g[np.linalg.norm(g[:, None] - q[None], axis=2).min(1) > d] if len(g) else g
    for t in tekuk: t = np.array(t, float); L = np.vstack([a + (c - a) * np.linspace(0, 1, max(1, int(np.ceil(np.linalg.norm(c - a) / (h * .5)))) + 1)[:-1, None] for a, c in zip(t, t[1:])] + [t[-1:]]); Q = np.vstack([Q, jauh(isi(L), Q, .12 * h)])
    g = np.array([(z + (j % 2) * h / 2, y) for j, y in enumerate(np.arange(lo[1], hi[1], h * .87)) for z in np.arange(lo[0], hi[0], h)]).reshape(-1, 2); A = np.vstack([Q, jauh(isi(g), Q, .55 * h)]); D = Delaunay(A).simplices; c = A[D].mean(1); ok = dalam(c, I0[0])
    for p in I0[1:]: ok &= ~dalam(c, p)
    e1, e2 = A[D[:, 1]] - A[D[:, 0]], A[D[:, 2]] - A[D[:, 0]]; s = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; ok &= np.abs(s) > 1e-9; D = np.where((s < 0)[:, None], D[:, ::-1], D)[ok]; E = np.vstack(T0); d = 1e-3
    def N(q): n = np.cross(M(q + [d, 0]) - M(q - [d, 0]), M(q + [0, d]) - M(q - [0, d])); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; return n
    na, ne = N(A), N(E); t = 1 if (na @ np.array(luar, float)).sum() > 0 else -1; na, ne = na * t, ne * t; a_, e_ = M(A) + na * geser, M(E) + ne * geser; n, m = len(A), len(E); V = np.vstack([a_, e_ - ne * b, e_ - ne * b, a_ - na * tebal]); F = [D, D[:, ::-1] + n + 2 * m]; o = 0
    for p in T0:
        k = len(p); i = np.arange(k) + o; j = (np.arange(k) + 1) % k + o; o += k
        for a, c_ in ((n, 0), (n + 2 * m, n + m)): F += [np.column_stack([a + i, a + j, c_ + i]), np.column_stack([a + j, c_ + j, c_ + i])]
    F = np.vstack(F); F = F if t > 0 else F[:, ::-1]; G = np.vstack([np.tile(mat, (n + m, 1)), np.tile(belakang, (n + m, 1))]).astype(float)
    for s in sisi:
        W = V * [s, 1, 1]; U = np.tile(X.PUTIH, (len(W), 1)).astype(float)
        if uv: U[:n + m] = uv(W[:n + m])
        out.append(dict(name=nama, V=W, F=F if s > 0 else F[:, ::-1], mat=G, UV=U, roda=None))
    return out[-1]
def cermin(L): return [*L, *[(-x, *q) for x, *q in reversed(L) if abs(x) > 1e-6]]  # half an outline (x, y), from the middle line round to the middle line
def lapis(R, mat, nama, uv=None):  # a closed body over rings given by their half (x >= 0)
    p = kulit([cermin([tuple(q) for q in r]) for r in R], mat, nama); p['UV'] = uv(p['V']) if uv else p['UV']; return p
def tab(T): T = np.array(T, float); f = PchipInterpolator(T[:, 0], T[:, 1:]); return lambda t: f(np.clip(t, T[0, 0], T[-1, 0]))

# ---------- wheels: five broad cast spokes on 14 inch rims ----------
def roda(ax, R, w, rw, nama, sudut, r0=.178):
    y, z = ax; i0 = len(out); k = 44; H = R - r0; n = 11; per = 4
    prof = [(-rw, r0 + .0005), (-rw - .004, r0 + .005)] + [(-w * a, r0 + H * b) for a, b in ((1, .5), (.94, .77))]; tap = [(a * w, r0 + H * b) for a, b in ((-.94, .77), (-.72, .90), (-.36, .98), (0, 1), (.36, .98), (.72, .90), (.94, .77))]
    ling = lambda L, m: (lambda V, F: X._isi(nama, V, F, m))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])])
    for s in (1, -1): p = ling([(x * s, r) for x, r in prof], X.BAN); arahkan(p, y, z, 0)
    V, F, U = [], [], []; m = len(tap); s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / k; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, (.004 + .49 * c) * .4] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    p = X._isi(nama, V, F, X.BAN, U); arahkan(p, y, z, 1)
    p = ling([(-rw, r0 + .0015), (-rw - .001, r0 - .009), (-rw + .008, r0 - .017), (0, r0 - .021), (rw - .008, r0 - .017), (rw + .001, r0 - .009), (rw, r0 + .0015)], PELEK); arahkan(p, y, z, -1)
    putar((-.034, y, z), (1, 0, 0), [(0, .012), (0, .032), (.006, .036), (.014, .030), (.054, .030), (.062, .036), (.068, .032), (.068, .012)], PELEK, 14, nama)
    titik = lambda a, r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)])
    for i in range(5):  # a spoke leaves the hub narrow, widens and ends in a broad foot on the rim; a groove runs along both faces
        a = np.radians(sudut + 72 * i); d = titik(a, 1) - titik(a, 0); q = np.cross(d, [1., 0, 0]); R_ = []
        for r, b, c in ((.026, .020, .022), (.072, .0165, .018), (.128, .0165, .0155), (.162, .026, .0165)): R_.append([titik(a, r) + q * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .45), (.62, 1), (.30, .78), (-.30, .78), (-.62, 1), (-1, .45), (-1, -.45), (-.62, -1), (-.30, -.78), (.30, -.78), (.62, -1), (1, -.45))])
        kulit(R_, PELEK, nama)
    for p in out[i0:]: p['roda'] = ax

# ---------- front panel: z over (x, y), with folds along the hood, along the flanks and at the edge ----------
DEPAN_ = tab([  # y, middle z, hood edge x, its drop, flank fold x, z, outer edge x, z
    (.555, .600, .012, .000, .100, .515, .112, .500), (.600, .655, .012, .000, .112, .555, .150, .475), (.617, .668, .012, .000, .117, .570, .155, .467), (.655, .664, .014, .003, .124, .568, .158, .460), (.690, .645, .036, .012, .131, .542, .160, .443),
    (.740, .600, .056, .017, .133, .490, .160, .398), (.790, .545, .066, .019, .127, .432, .156, .345), (.845, .460, .073, .018, .115, .370, .142, .296), (.880, .400, .076, .015, .103, .330, .128, .286), (.910, .345, .078, .011, .095, .303, .118, .280)])
def zd(x, y):  # the front panel's z
    x = np.abs(np.asarray(x, float)); T = DEPAN_(np.asarray(y, float)); z0, x1, d1, x2, z2, x3, z3 = T.T; z1 = z0 - d1; a, za = x1 + .007, z1 - .9 * d1; t = np.clip((x - a) / (x2 - a), 0, 1)
    return np.where(x < x1, z0 + (z1 - z0) * (x / x1) ** 2, np.where(x < a, z1 + (za - z1) * (x - x1) / .007, np.where(x < x2, za + (z2 - za) * t - .006 * t * (1 - t) * 4 * landai(.68, .76, y), z2 + (z3 - z2) * (x - x2) / np.maximum(x3 - x2, 1e-3))))
Md = lambda q: np.column_stack([q[:, 0], q[:, 1], zd(q[:, 0], q[:, 1])])
def depan():
    P = cermin([(0, .908), (.070, .908), (.110, .892), (.133, .862), (.149, .815), (.157, .76), (.1595, .70), (.1555, .64), (.149, .598), (.112, .565), (.086, .588), (.05, .603), (0, .6065)]); K = cermin([(0, .650), (.058, .677), (.104, .722), (.1385, .760), (.1505, .742), (.149, .700), (.124, .659), (.064, .627), (0, .6165)])
    gelap = [(.063, .760), (.094, .732), (.070, .700), (.030, .671), (.042, .700)]; yy = np.linspace(.57, .905, 12); T = DEPAN_(yy); lip = [[(s * (x + e), y) for x, y in zip(T[:, i], yy) if i == 3 or y > .66] for s in (1, -1) for i, e in ((1, 0), (1, .007), (3, 0))]
    cangkang(P, Md, CAT, [K, gelap, [(-x, y) for x, y in gelap]], lip, .026, uv=uv_depan, nama='depan'); cangkang([(p[0] * .992, p[1]) for p in K], Md, KACA, (), lip, .03, geser=-.0015, r=.006, b=.002, nama='sein', belakang=HITAM, uv=uv_sein)
    for s in (1, -1):
        cangkang([(s * x, y) for x, y in gelap], Md, HITAM, h=.05, geser=-.012, tebal=.002, b=.001, r=.003, nama='celah')
        baut([(s * .1445, .612, zd(.1445, .612))], .005, PLASTIK2, .003)

# ---------- leg shield behind it, floor, body under the seat ----------
def tengah():
    B = [  # y: front middle, front beside the wheel, half width, rear of the edge, rear at x 0.10, rear of the hump
        (.150, .340, .345, .134, .305, .290, .245), (.170, .352, .364, .142, .318, .296, .236), (.210, .358, .370, .148, .322, .298, .230), (.300, .365, .386, .151, .328, .300, .226), (.400, .392, .446, .153, .345, .306, .246), (.500, .418, .484, .155, .374, .330, .270), (.572, .470, .492, .154, .420, .374, .288)]
    R = [[(0, y, a), (.082, y, a), (.104, y, b - .010), (w - .014, y, b), (w, y, b - .018), (w, y, e), (w - .012, y, e - .012), (.094, y, c), (.056, y, d + .012), (0, y, d)] for y, a, b, w, e, c, d in B]
    A = tab([(.60, .385, .294), (.66, .396, .305), (.695, .350, .292), (.735, .302, .268), (.80, .285, .258), (.85, .262, .243), (.885, .258, .245)])
    for y in (.60, .655, .672, .70, .735, .77, .81, .85, .885): c, d = A(y); T = DEPAN_(y); xe, ze = T[5] - .004, T[6] - .004; e = float(np.interp(y, [.60, .655, .69], [.030, .020, .010])); f = lambda x: float(zd(x, y)) - .028; R.append([(0, y, f(0)), (.055, y, f(.055)), (.110, y, f(.110)), (xe - .006, y, ze - .002), (xe, y, ze - .005), (xe, y, ze - e), (xe - .010, y, ze - e - .010), (min(.094, xe - .02), y, min(c, ze - e - .012)), (.056, y, d + .012), (0, y, d)])
    lapis(R, PLASTIK, 'tameng'); [lempeng([(.372 + k * .02, y), (.385 + k * .02, y + .004), (.385 + k * .02, y + .011), (.372 + k * .02, y + .007)], -.084, .084, HITAM, .001, 'kisi') for k, y in enumerate((.30, .33, .36))]
    putar((-.052, .775, .272), (0, .12, -1), [(0, .016), (.008, .016), (.010, .012), (.0085, .010), (.0085, 1e-9)], BAJA, 14, 'kunci')  # ignition lock
    # floor: a flat board with a raised edge, grooved rubber on both sides
    F = [(.342, .276, .152, .146), (.225, .270, .148, .152), (.10, .279, .152, .154), (.0, .288, .158, .154), (-.10, .292, .185, .152), (-.17, .296, .222, .150)]
    lapis([[(0, a, z), (.108, a, z), (.120, a + .006, z), (w - .008, a + .003, z), (w, a - .010, z), (w - .003, (a + b) / 2 + .012, z), (w - .010, b + .020, z), (w - .030, b, z), (0, b, z)] for z, a, b, w in F], PLASTIK, 'lantai')
    for s in (1, -1): [lempeng([(-.02, .2885 + q), (.20, .272 + q), (.20, .276 + q), (-.02, .2925 + q)], s * x, s * (x + .012), KARET, .0012, 'karet') for x, q in ((.034, 0), (.058, 0), (.082, 0))]; baut([(s * .148, .205, .235)], .008, PLASTIK2)
    # body under the seat: narrow at the knees, wide at the floor
    B = [(.280, .056, .108, -.10), (.330, .038, .102, -.18), (.420, -.004, .099, -.27), (.500, -.044, .090, -.34), (.512, -.043, .093, -.35), (.600, -.028, .097, -.44), (.668, -.016, .104, -.50)]
    lapis([[(0, y, a), (w * .72, y, a - .003), (w * .93, y, a - .015), (w, y, a - .040), (w + .010, y, a - .14), (w + .010, y, b + .02), (w * .8, y, b), (0, y, b)] for y, a, w, b in B], PLASTIK, 'badan'); pipa([(0, .655, -.022, .004), (0, .632, .002, .004), (0, .612, .004, .004), (0, .606, .016, .004), (0, .618, .026, .003)], RANGKA, 6, 'gantungan')
    # side cover with the passenger's foot rest
    G = S.muka([(-.385, .48, .116), (-.30, .505, .122), (-.10, .455, .116), (0, .40, .120), (.045, .30, .1465), (.045, .17, .1440), (-.06, .17, .149), (-.16, .215, .152), (-.25, .28, .148), (-.33, .37, .134), (-.15, .35, .140)]); cangkang([(-.388, .470), (-.36, .506), (-.29, .508), (-.095, .455), (-.010, .400), (.045, .298), (.045, .176), (-.06, .178), (-.165, .218), (-.25, .274), (-.335, .365)], lambda q: np.column_stack([G(q), q[:, 1], q[:, 0]]), PLASTIK, h=.045, r=.014, luar=(1, 0, 0), nama='tutup_samping', sisi=(1, -1))
    for s in (1, -1):
        kulit([[(s * x, y + a, z) for x, a in ((.112, -.030), (w - .004, -.026), (w, -.018), (w, -.002), (w - .006, .004), (.112, .006))] for y, z, w in ((.462, -.392, .128), (.452, -.372, .152), (.395, -.290, .168), (.335, -.200, .172), (.292, -.135, .164), (.282, -.115, .140))], PLASTIK2, 'pijakan'); [kotak((s * .150, y + .0055, z), (.028, .005, .010), 35, KARET, .001, 'karet') for y, z in ((.437, -.35), (.4225, -.329), (.408, -.308), (.3935, -.287))]

# ---------- tail: painted side panels, lamp, grab rail, seat, inner parts ----------
LIPAT = tab([(-.82, .738, .100), (-.70, .684, .121), (-.55, .619, .132), (-.40, .558, .136), (-.25, .503, .127), (-.08, .444, .109)])  # z: height of the fold of the tail panel, x there
def xe_(z, y): yc, x1 = LIPAT(np.asarray(z, float)).T; d = np.asarray(y, float) - yc; return x1 - np.where(d < 0, -.30 * d, .26 * d)
def ekor():
    zz = np.linspace(-.81, -.10, 14); lip = [list(zip(zz, LIPAT(zz)[:, 0]))]
    cangkang([(-.098, .449), (-.20, .554), (-.30, .610), (-.40, .657), (-.50, .692), (-.60, .722), (-.70, .768), (-.806, .780), (-.806, .761), (-.704, .704), (-.785, .681), (-.780, .667), (-.70, .641), (-.60, .599), (-.50, .546), (-.425, .500), (-.375, .478), (-.33, .490), (-.28, .505), (-.20, .491)], lambda q: np.column_stack([xe_(q[:, 0], q[:, 1]), q[:, 1], q[:, 0]]), CAT, tekuk=lip, h=.034, r=.007, luar=(1, 0, 0), uv=uv_samping, nama='sayap', sisi=(1, -1))
    lapis([[(0, .787, z), (w * .8, .786, z), (w, .779, z), (w, .762, z), (0, .762, z)] for z, w in ((-.66, .098), (-.76, .098), (-.800, .090), (-.822, .060))], CAT, 'topi', uv_samping)
    # lamp: one glass round the tail, red in the middle and clear at the sides; its drawing is in the picture
    M = lambda q: np.column_stack([q[:, 0], q[:, 1], -.822 + 6.6 * np.maximum(np.abs(q[:, 0]) - .036, 0) ** 1.5 + .25 * np.maximum(.70 - q[:, 1], 0)]); cangkang(cermin([(0, .760), (.070, .760), (.0985, .748), (.1035, .712), (.092, .694), (.062, .686), (.050, .668), (0, .664)]), M, KACA, h=.030, luar=(0, 0, -1), belakang=HITAM, uv=uv_ekor, nama='lampu_belakang')
    # inner parts: black box over the wheel, tail end with the blade that carries the number plate
    lapis([[(0, b, z), (w, b, z), (w, a + .02, z), (w - .02, a, z), (0, a, z)] for z, a, b, w in ((-.30, .505, .64, .090), (-.45, .535, .67, .104), (-.60, .600, .715, .096), (-.70, .650, .765, .084), (-.79, .676, .762, .040))], PLASTIK, 'dalam')
    B = [(.668, -.66, .058, .020), (.640, -.725, .066, .022), (.612, -.765, .072, .026), (.560, -.800, .077, .030), (.500, -.845, .077, .030), (.440, -.893, .066, .026), (.395, -.930, .044, .018), (.372, -.950, .020, .008)]; R = []
    for i, (y, z, w, d) in enumerate(B): a, b = B[max(i - 1, 0)], B[min(i + 1, len(B) - 1)]; t = np.array([b[0] - a[0], b[1] - a[1]]); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]) * np.sign(-t[0] * 1e-9 + t[1] * -1 + 1e-12); n = n if n[0] > 0 or n[1] < 0 else -n; at = lambda x, h: (x, y + n[0] * h, z + n[1] * h); R.append([at(0, .004), at(.012, 0), at(w * .72, -.002), at(w, -d), at(w - .005, -d - .002), at(w * .70, -.008), at(0, -.006)])
    lapis(R, PLASTIK, 'spatbor_belakang'); lempeng([(-.775, .634), (-.828, .560), (-.823, .556), (-.770, .630)], -.062, .062, PLASTIK2, .001, 'dudukan_plat')
    # grab rail: a flat silver blade in a bow round the end of the seat
    J = kurva([(.106, .700, -.520), (.123, .735, -.610), (.127, .775, -.695), (.113, .808, -.768), (.066, .826, -.812), (0, .831, -.824)], 3); L = np.vstack([J, [[-x, y, z] for x, y, z in J[-2::-1]]]); n = len(L); D = np.gradient(L, axis=0); R = []
    for i in range(n):
        d = D[i] / np.linalg.norm(D[i]); k = np.array([L[i, 0], 0, L[i, 2] + .66]); k -= d * (k @ d); k /= np.linalg.norm(k); v = np.cross(d, k); v *= np.sign(v[1]); u = min(i, n - 1 - i) / 6; h, t = .009 + .009 * min(u, 1), .0095; R.append([L[i] + k * a * t + v * b * h for a, b in ((1, .35), (.55, 1), (-.7, 1), (-1, .5), (-.8, -1), (.45, -1))])
    kulit(R, PERAK, 'pegangan')
def jok():
    T = [(.036, .700, .672, .060), (.024, .728, .662, .082), (.0, .746, .656, .098), (-.05, .7575, .650, .111), (-.13, .757, .637, .121), (-.22, .754, .620, .128), (-.30, .757, .613, .131), (-.36, .768, .622, .131), (-.41, .780, .641, .129), (-.48, .783, .672, .124), (-.56, .784, .698, .117), (-.64, .789, .727, .107), (-.70, .789, .752, .090), (-.722, .778, .762, .070)]
    lapis([[(0, t + .001, z), (w * .45, t, z), (w * .78, t - .007, z), (w * .95, t - .022, z), (w, t - .042 if t - b > .07 else (t + b) / 2, z), (w * 1.0, b + .010, z), (w * .95, b, z), (0, b, z)] for z, t, b, w in T], JOK, 'jok')
    for s in (1, -1): Q = np.array([(s * (w * .955 + .0025), t - .020, z) for z, t, b, w in T[1:-1]]); pipa(np.column_stack([Q, np.full(len(Q), .0024)]), (.030, .030, .031, .6, 0), 4, 'jahitan')  # piping along the shoulder

# ---------- handlebar: painted cowl with the lamp, black cover with the instrument, grips, levers, mirrors ----------
ZK = tab([(.895, .362), (.905, .372), (.920, .405), (.935, .428), (.955, .437), (.980, .431), (1.0, .416), (1.020, .392), (1.040, .355), (1.058, .312)])
GK = tab([(0, 0), (.05, .009), (.10, .042), (.125, .070), (.16, .112), (.20, .162)])
zk = lambda x, y: ZK(np.asarray(y, float))[..., 0] - GK(np.abs(np.asarray(x, float)))[..., 0]
Mk = lambda q: np.column_stack([q[:, 0], q[:, 1], zk(q[:, 0], q[:, 1])])
LAMPU = [(0, 1.002), (.050, 1.009), (.112, 1.0265), (.1235, 1.012), (.108, .976), (.078, .941), (.042, .924), (0, .920)]
def stang(m, K):
    cangkang(cermin([(0, 1.057), (.050, 1.053), (.098, 1.036), (.140, 1.010), (.194, .989), (.200, .966), (.165, .948), (.128, .936), (.098, .912), (.060, .9035), (0, .902)]), Mk, CAT, [cermin(LAMPU)], h=.028, uv=uv_depan2, nama='batok'); cangkang([(x * .99, .965 + (y - .965) * .985) for x, y in cermin(LAMPU)], Mk, KACA, h=.026, geser=-.001, b=.002, belakang=HITAM, uv=uv_lampu, nama='lampu')
    z_ = lambda x, y: float(zk(x, y)) - .010; R = []
    for y, w, zr in ((.862, .048, .236), (.90, .056, .222), (.932, .074, .208), (.948, .120, .200), (.962, .180, .199), (.980, .190, .205), (.994, .166, .216), (1.018, .124, .249), (1.036, .090, .276), (1.045, .058, .292)): f = max(z_(w, max(y, .905)), zr + .03) if y > .94 else .30 + (y - .86) * .5; R.append([(0, y, max(f, min(z_(0, max(y, .905)), f + .05))), (w * .6, y, max(f, min(z_(w * .6, max(y, .905)), f + .03))), (w, y, f), (w, y, min(f, zr + .035)), (w * .82, y, zr + .008), (w * .45, y, zr), (0, y, zr)])
    lapis(R, PLASTIK, 'batok_belakang'); pipa([(0, .90, .285, .022), (0, .80, .325, .022)], RANGKA, 12, 'kepala')
    # instrument: a rounded triangle in a raised rim; the dial is drawn in the picture
    o, n = np.array([0, 1.0145, .2495]), np.array([0, .815, -.58]); n /= np.linalg.norm(n); u, v = np.array([-1., 0, 0]), np.array([0, .58, .815]) / np.hypot(.58, .815); W = bulat([(-.086, .034, .016), (-.030, .047, .03), (.030, .047, .03), (.086, .034, .016), (.024, -.046, .022), (-.024, -.046, .022)], .02, 4); T = lambda s, d: [o + u * a * s + v * b * s + n * d for a, b in W]
    kulit([T(1.10, -.030), T(1.13, .002), T(1.10, .0095), T(1.02, .0095), T(1.0, .003)], PLASTIK2, 'jam'); p = kulit([T(1.005, -.004), T(1.005, .0042)], (1., 1., 1., .6, 0), 'jam'); q = p['V'] - o; p['UV'] = tempat('jam', (q @ u) + .0885, .056 - (q @ v))
    for s, g, sk, tu, jp in ((-1, 37, 41, 61, 72), (1, 35, 42, 60, 69)):  # grips, switches, levers and their clamps of the donor
        d = lambda *k: K(*k); geser = lambda V, s=s: np.column_stack([V[:, 0] + s * .040, V[:, 1] - .012 - (np.abs(V[:, 0]) - .17) * .06, V[:, 2] - .012 - (np.abs(V[:, 0]) - .17) * .12]) - V
        donor(m, d(g), geser, nama='gagang', mat=KARET); donor(m, d(sk), (s * .036, -.012, -.018), nama='sakelar', mat=PLASTIK2); donor(m, d(tu), geser, nama='tuas', mat=ALU); donor(m, d(jp), geser, nama='tuas', mat=MESIN); putar((s * .328, .954, .232), (s, -.05, -.12), [(0, .0165), (.010, .0165), (.016, .012), (.016, 1e-9)], ALU, 12, 'ujung_stang')
        kotak((s * .197, .968, .214), (.024, .010, .012), -10, (.30, .02, .015, .4, 0) if s < 0 else (.25, .25, .24, .5, 0), .002, 'sakelar')
        # mirror: a rounded head on a bent stalk
        selang([(s * .128, .995, .262), (s * .134, 1.040, .262), (s * .160, 1.085, .258), (s * .212, 1.128, .250)], .0048, RANGKA, 7, 3); putar((s * .128, 1.000, .262), (0, 1, 0), [(0, .011), (.014, .010), (.018, .007), (.018, 1e-9)], KARET, 10)
        c = np.array([s * .244, 1.146, .236]); n_ = np.array([-s * .20, .02, -1.]); n_ /= np.linalg.norm(n_); a_ = np.cross([0, 1., 0], n_); a_ /= np.linalg.norm(a_); a_ *= np.sign(a_[0] * s); b_ = np.cross(n_, a_); b_ *= np.sign(b_[1]); O = lambda w, h, d: [c + a_ * a[0] + b_ * (a[1] * (1 + .16 * a[0] / w)) + n_ * d for a in cincin(w, h, 20, 2.7)]
        kulit([O(.030, .018, -.034), O(.050, .034, -.026), O(.0605, .0435, -.010), O(.062, .045, 0), O(.060, .043, .003)], PLASTIK, 'spion'); kulit([O(.0565, .040, 0), O(.0560, .0395, .0036)], (.5, .55, .6, .05, 1), 'cermin')
    kotak((-.150, .985, .283), (.050, .026, .034), 10, KILAP, .004, 'minyak_rem'); selang([(-.150, .955, .29), (-.105, .90, .36), (-.075, .84, .33)], .0042, KARET, 5)
uv_depan2 = lambda V: tempat('depan', V[:, 0] * .84 + .172, (1.062 - V[:, 1]) * .5)  # the cowl shares the clean upper part of the front chart

# ---------- fork, mudguard, front brake ----------
def garpu():
    G = lambda y: AD[1] + .004 - .455 * (y - AD[0]); L = lambda y, r, s: (s * .060, y, G(y), r)
    for s in (1, -1):
        pipa([L(.60, .0130, s), L(.49, .0130, s)], KROM, 10, 'garpu'); pipa([L(.512, .0150, s), L(.506, .0195, s), L(.30, .0185, s), L(.262, .0175, s), L(.232, .0165, s), L(.218, .010, s)], ALU, 12, 'kaki_garpu'); putar((s * .076, *AD), (s, 0, 0), [(-.006, .016), (.004, .016), (.004, .010), (.011, .009), (.011, 1e-9)], BAJA, 10)
        lempeng(bulat([(.474, .52), (.506, .505), (.516, .455), (.492, .45), (.476, .48)], .006), s * .076, s * .083, PLASTIK, .002, 'garpu')
    pipa([(-.074, *AD, .007), (.074, *AD, .007)], BAJA, 8, 'as'); lempeng(bulat([(G(.60) - .03, .59), (G(.60) + .03, .60), (G(.575) + .03, .565), (G(.575) - .03, .56)], .008), -.082, .082, RANGKA, .003, 'segitiga')
    cakram(AD, -.0440, .100, .064, .004, 40); out[-1]['UV'][:] = np.where((np.abs(out[-1]['UV'] - X.PUTIH).max(1) < 1e-6)[:, None], out[-1]['UV'], np.column_stack([out[-1]['UV'][:, 0], .212 + (out[-1]['UV'][:, 1] - .705) / .21 * .146]))
    for i in range(5):
        a = np.radians(18 + 72 * i); q = lambda r, b: (AD[1] + r * np.cos(a + b), AD[0] + r * np.sin(a + b)); lempeng(np.array([q(.026, -.42), q(.070, -.16), q(.070, .16), q(.026, .42)]), -.033, -.0425, PELEK, .002, 'dudukan')['roda'] = AD; c = q(.062, 0); putar((-.0425, c[1], c[0]), (-1, 0, 0), [(0, .0065), (.0045, .0058), (.0045, 1e-9)], BAJA, 6, 'baut')['roda'] = AD
    # caliper behind the leg, its hose up into the shield
    P = bulat([(.500, .272), (.556, .285), (.574, .236), (.560, .186), (.520, .178), (.498, .205)], .012); lempeng(P, -.030, -.066, RANGKA, .006, 'kaliper'); lempeng(bulat([(.545, .285), (.590, .262), (.586, .215), (.548, .195)], .008), -.050, -.060, MESIN, .003, 'kaliper'); putar((-.066, .243, .530), (-1, 0, 0), [(0, .019), (.009, .018), (.012, .014), (.012, 1e-9)], MESIN, 14, 'kaliper'); baut([(-.066, .272, .548), (-.066, .200, .532)], .0065, BAJA)
    selang([(-.062, .262, .515), (-.085, .330, .470), (-.082, .42, .448), (-.07, .50, .455), (-.05, .58, .44)], .0045, KARET, 5); selang([(.062, .250, .585), (.080, .33, .50), (.078, .44, .455), (.05, .56, .45)], .0036, KARET, 5)
    # mudguard: a pointed blade over the wheel; its skirts come down to the fork
    ry = garis([(47, .288), (52, .299), (60, .315), (75, .335), (90, .347), (103, .357), (116, .366)]); wy = garis([(47, .004), (50, .018), (56, .034), (66, .048), (80, .058), (95, .063), (116, .062)]); dy = garis([(47, .002), (52, .010), (60, .028), (72, .060), (84, .088), (96, .100), (106, .085), (116, .050)]); R = []
    for q in (47, 49, 52, 56, 61, 67, 74, 81, 88, 95, 102, 109, 116):
        a, r, w, d = np.radians(q), ry(q), wy(q), dy(q); r += .010; L_ = [(0, r), (w * .30, r - .001), (w * .52, r - .012), (w * .90, r - .020 - d * .12), (w, r - .026 - d * .25), (w * .98, r - .012 - d)]; L_ = L_ + [(c * .92, g - .003) for c, g in L_[::-1]]; R.append([(c, AD[0] + g * np.sin(a), AD[1] + g * np.cos(a)) for c, g in L_])
    lapis([r for r in R], CAT, 'spatbor', uv_spatbor)

# ---------- engine, swing unit, exhaust ----------
def mesin(m, K):
    d = (0, .036, -.060)
    donor(m, K(7), d, nama='karter', mat=COR); donor(m, K(10), (0, .040, -.060), nama='rumah_kipas', mat=PLASTIK2); donor(m, K(16, 21), d, nama='ayunan', mat=RANGKA); donor(m, K(11), (.004, .030, -.050), nama='saringan', mat=PLASTIK); donor(m, K(29), (-.030, .06, -.04), nama='karburator', mat=COR)
    donor(m, K(27), (0, .058, .030), nama='sok', mat=RANGKA); donor(m, K(31), (0, .058, .030), nama='sok', mat=BAJA); donor(m, K(24, 48, 76, 77), (0, .030, .010), nama='standar', mat=RANGKA)
    # cover of the belt drive: a long box with a step, bolts all round
    P = bulat([(-.700, .300), (-.655, .335), (-.40, .325), (-.285, .335), (-.225, .300), (-.215, .235), (-.255, .180), (-.36, .165), (-.60, .165), (-.675, .195), (-.708, .245)], .022, 3); lempeng(P, .070, .132, PLASTIK2, .007, 'tutup_cvt', False); lempeng(bulat([(-.670, .290), (-.640, .312), (-.42, .300), (-.40, .20), (-.59, .188), (-.655, .212)], .018), .130, .144, PLASTIK2, .005, 'tutup_cvt', False); putar((.128, .250, -.285), (1, 0, 0), [(0, .056), (.010, .054), (.016, .046), (.016, 1e-9)], PLASTIK2, 20, 'tutup_cvt'); baut([(.132, y, z) for z, y in ciut(P, .010)[::4]], .0062, BAJA, .005)
    # gear case beside the wheel, drum brake with its arm and cable
    putar((.030, *AB), (1, 0, 0), [(0, .070), (.034, .066), (.048, .050), (.048, 1e-9)], COR, 20, 'tutup_gir'); putar((-.034, *AB), (-1, 0, 0), [(0, .062), (.004, .066), (.014, .064), (.018, .030), (.030, .016), (.034, 1e-9)], COR, 20, 'tromol'); putar((-.052, *AB), (-1, 0, 0), [(0, .013), (.014, .012), (.014, .008), (.024, .007), (.024, 1e-9)], BAJA, 8)
    lempeng([(-.60, .200), (-.590, .200), (-.602, .152), (-.612, .152)], -.052, -.058, BAJA, .001, 'tuas_rem'); selang([(-.056, .155, -.606), (-.058, .165, -.52), (-.066, .19, -.42), (-.06, .22, -.33)], .0035, KARET, 5)
    # fan cover with its slots, cylinder that lies forward, right side
    putar((-.142, .262, -.268), (-1, 0, 0), [(0, .066), (.010, .064), (.013, .056), (.010, .050), (.010, .020), (.014, .016), (.014, 1e-9)], PLASTIK2, 24, 'kipas'); [lempeng([(-.268 + .022 * np.cos(a), .262 + .022 * np.sin(a)), (-.268 + .049 * np.cos(a - .1), .262 + .049 * np.sin(a - .1)), (-.268 + .049 * np.cos(a + .1), .262 + .049 * np.sin(a + .1))], -.150, -.155, MESIN, .0008, 'kipas') for a in np.arange(12) * np.pi / 6]
    kotak((0, .262, -.130), (.150, .105, .110), 0, PLASTIK2, .010, 'silinder'); kotak((0, .250, -.075), (.120, .080, .060), 0, COR, .008, 'silinder'); lempeng(bulat([(-.36, .165), (-.10, .165), (-.08, .19), (-.10, .235), (-.34, .235)], .01), -.080, .085, COR, .006, 'karter')
    pipa([(.052, .172, .30, .013), (.052, .172, -.10, .013), (.052, .250, -.24, .013)], RANGKA, 8, 'rangka'); pipa([(-.052, .172, .30, .013), (-.052, .172, -.10, .013), (-.052, .250, -.24, .013)], RANGKA, 8, 'rangka')
    lempeng(bulat([(-.40, .345), (-.34, .350), (-.32, .29), (-.36, .27), (-.42, .30)], .01), -.100, -.108, COR, .002, 'gantungan')
    # side stand, folded back
    pipa([(.095, .170, -.150, .011), (.128, .150, -.190, .010), (.134, .150, -.335, .0085)], RANGKA, 8, 'standar_samping'); kotak((.137, .146, -.345), (.030, .010, .034), 0, RANGKA, .002, 'standar_samping')
def knalpot():
    P = kurva([(-.030, .195, -.080), (-.060, .165, -.100), (-.092, .152, -.170), (-.112, .150, -.270), (-.130, .168, -.360), (-.139, .200, -.425), (-.140, .214, -.452)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 12, 18], [.0135, .0145, .0185])]), PIPA, 10, 'pipa_knalpot')
    A, B = np.array([-.140, .213, -.450]), np.array([-.146, .345, -.800]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1])
    O = lambda t, r, n=18: [A + d * t + r * (u * np.cos(a) + v * np.sin(a)) for a in np.arange(n) * 2 * np.pi / n]
    kulit([O(-.010, .019), O(.004, .034), O(.030, .047), O(.042, .0495), O(l - .045, .0495), O(l - .040, .0515), O(l - .026, .0515), O(l - .022, .046), O(l - .004, .036), O(l, .030)], (.020, .020, .021, .46, .35), 'knalpot'); kulit([O(l - .004, .0265, 14), O(l + .028, .0265, 14), O(l + .030, .0235, 14)], (.020, .020, .021, .46, .35), 'ujung_knalpot'); kulit([O(l + .010, .0205, 12), O(l + .0306, .0205, 12)], HITAM, 'ujung_knalpot')
    # heat shield: a chromed shell over the outer upper side, rounded at both ends
    a0, a1 = np.radians(-28), np.radians(78); W = [(t, m_) for t, m_ in zip(np.array([.034, .044, .062, .090, .262, .290, .308, .318]), (.30, .62, .88, 1, 1, .88, .62, .30))]; am, ah = (a0 + a1) / 2, (a1 - a0) / 2; R = []
    for t, q in W: s = [(am + ah * q * c, r) for c, r in ((-1, .053), (-.92, .0575), (-.5, .0590), (0, .0595), (.5, .0590), (.92, .0575), (1, .053), (.5, .0545), (-.5, .0545))]; R.append([A + d * t + r * (u * np.cos(a) + v * np.sin(a)) for a, r in s])
    kulit(R, KROM, 'pelindung'); [putar(A + d * t + (u * np.cos(am) + v * np.sin(am)) * .0585, u * np.cos(am) + v * np.sin(am), [(0, .0085), (.003, .008), (.0032, .0045), (.0015, 1e-9)], RANGKA, 10, 'baut_knalpot') for t in (.068, .284)]
    lempeng(bulat([(-.505, .262), (-.44, .275), (-.385, .245), (-.392, .22), (-.50, .235)], .008), -.086, -.093, RANGKA, .002, 'gantungan')

def bangun():
    m = Motor('vino'); K = lambda *a: np.isin(m.komp, a) & m.ada
    roda(AD, .241, .035, .025, 'roda_depan', 18); roda(AB, .250, .040, .029, 'roda_belakang', 54)
    depan(); tengah(); ekor(); jok(); stang(m, K); garpu(); mesin(m, K); knalpot()

# ---------- wear: an old everyday scooter. Broad wear in the corner colours, roughness and metalness, fine wear in the picture (see tools/satria.py) ----------
def halus(L, pecah):  # halus() of kendaraan.py per finish; flat panels keep folds from 24 degrees on, round parts from 42
    f = L['F'][:, 0]; key = np.round(np.column_stack([L['C'][f, :3], L['RM'][f], pecah[f]]) * 200).astype(int); _, g = np.unique(key, axis=0, return_inverse=True); g = g.ravel(); r = None
    for i in range(g.max() + 1): q = kd.halus(kd.sub({**L, 'N': np.zeros_like(L['V'])}, g == i), 24 if pecah[f[g == i][0]] else 42); r = kd.join(r, q) if r else q
    return r
def aus(L):
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; U = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy(); polos = np.abs(U - X.PUTIH).max(1) < 1e-6
    ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m); n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1)
    # pieces that hang together, and how far a corner stands out (edges are rubbed) or lies in a hollow (dirt stays there)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, plastik, gelap, cor, logam, karet, jok_, ban, pelek, pipa_, krom, perak = ini(CAT), ini(PLASTIK, PLASTIK2), ini(MESIN, RANGKA, (.020, .020, .021, .46, .35)), ini(COR), ini(ALU, BAJA), ini(KARET), ini(JOK, (.030, .030, .031, .6, 0)), ini(X.BAN), ini(PELEK), ini(PIPA), ini(KROM), ini(PERAK); tapak = ~polos & (U[:, 1] < .206) & ban
    # black plastic: grey and chalky where the sun reaches it, rubbed pale where shoes stand; edges paler
    campur(plastik, landai(.0, .8, atas) * (.28 + .42 * n1) * landai(.2, .5, y), (.060, .059, .058), .78); campur(plastik, .22 * n1, (.040, .039, .038), .72); campur(plastik, landai(.16, .36, -lek) * .30, (.080, .078, .075), .7)
    lantai = plastik & (y > .262) & (y < .305) & (N[:, 1] > .5) & (z > -.18) & (z < .33); campur(lantai, .45 + .35 * np.exp(-((np.abs(x) - .075) / .045) ** 2) * (.6 + .6 * n2), (.100, .092, .080), .66); campur(plastik & (z > .2) & (z < .40) & (y < .50) & (N[:, 2] < -.2), landai(.50, .28, y) * .40 * kotor, (.095, .084, .070), .75)
    campur(gelap, .35 + .3 * n1, (.030, .029, .028), .62); campur(ini(KILAP), .3 + .4 * atas, (.032, .032, .032), .38)
    # cases: dull aluminium with grease in the hollows; oil and road dirt low on the drive cover
    campur(cor, .25 + .45 * n1, (.120, .112, .102), .72, .35); campur(cor, landai(.02, .2, lek) * .8, (.030, .024, .018), .8, .1); mesin_ = plastik & (x > .06) & (z < -.21) & (y < .36); campur(mesin_, (.25 + .5 * landai(.32, .17, y)) * kotor, (.082, .064, .046), .88); campur(mesin_, landai(.52, .72, n2) * .55, (.012, .009, .006), .36)
    campur(logam, .22 + .35 * n1, (.17, .165, .155), .58, .6); campur(ini(BAJA) & (dada < .5), .5 + .3 * n2, (.15, .062, .026), .85, .15)
    # exhaust: rust-brown pipe, heat colours at the front of the silencer, soot at its end; chrome shield with rusty rims
    campur(pipa_, .55 + .35 * n1, (.085, .042, .024), .84, .1); campur(pipa_, landai(.45, .75, n2), (.17, .068, .028), .92, .05); redam = ini((.020, .020, .021, .46, .35)); campur(redam, landai(-.50, -.44, z) * (.35 + .4 * n2), (.120, .052, .025), .85, .1); campur(redam, landai(.62, .85, n2) * .30, (.13, .055, .024), .9, .05); campur(redam, landai(-.785, -.82, z) * .8, (.0065, .006, .0055), .95, 0)
    campur(krom, .18, (.38, .37, .36), .24); krom = krom & (z < 0); campur(krom, landai(.62, .85, n3) * .5 + landai(.05, .3, -lek) * .25, (.20, .100, .050), .6, .4); campur(krom, landai(-.53, -.485, z) * .55, (.34, .22, .12), .30)
    # seat: shiny and paler where the rider sits, chalky at the sides
    q = np.exp(-((z + .20) / .11) ** 2 - (x / .09) ** 2) * landai(.2, .8, atas); q2 = np.exp(-((z + .52) / .09) ** 2 - (x / .08) ** 2) * landai(.2, .8, atas); campur(jok_, np.clip(.9 * q + .5 * q2, 0, 1), (.050, .048, .046), .46); campur(jok_, landai(.25, .02, atas) * .35 * n1, (.045, .040, .034), .8); campur(karet & (y > .85), .5, (.042, .041, .040), .55); campur(karet & (y < .5) & (y > .26), .7, (.058, .054, .048), .72)
    campur(perak, .25 * n1, (.33, .33, .33), .5); campur(perak, landai(.70, .85, n2) * .5, (.10, .095, .09), .6)
    # tyres, wheels with brake dust, fork feet, road dust low down
    campur(ban & tapak, .75, (.060, .056, .050), .97); campur(ban & ~tapak, .32 * kotor, (.044, .040, .034)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, np.where(z > 0, .50, .42) * kotor * (.55 + .45 * landai(.07, .16, rr)), (.095, .072, .050), .8, .1); campur(logam & (z > .5) & (y < .46), landai(.46, .24, y) * .45 * kotor, (.110, .085, .060), .8, .2)
    td = landai(.48, .14, y) * kotor * (.17 + .26 * atas); campur((plastik | gelap | cor | logam) & ((rr > .20) | plastik), td, DEBU, .85, 0); belakang = plastik & (z < -.7) & (y < .66); campur(belakang, landai(.62, .38, y) * kotor * .5, DEBU, .88); campur(cat, landai(.62, .44, y) * kotor * .20 * (z > .4), DEBU)
    campur(cat, landai(.24, .42, -lek) * landai(.58, .76, n2) * .5, (.12, .115, .11), .6)
    # every plain part gets a place of its own in the tile
    P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])) * [1.25, 1, 1]; sb = fn.argmax(1); sb = np.where(polos[F[:, 0]], sb, 0); _, i, j = np.unique(np.column_stack([F.ravel(), np.repeat(sb, 3)]), axis=0, return_index=True, return_inverse=True); p = F.ravel()[i]; sb = np.repeat(sb, 3)[i]; V, N, C, U, W, K, M, kep, polos, cat, plastik, gelap, cor, logam, karet, jok_, pelek, pipa_, perak, ban, tapak = (a[p] for a in (V, N, C, U, W, K, M, kep, polos, cat, plastik, gelap, cor, logam, karet, jok_, pelek, pipa_, perak, ban, tapak)); F = j.reshape(-1, 3); L = {**{k: a[p] for k, a in L.items() if k != 'F'}, 'F': F}; kep = kep * 3 + sb
    U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][1] + PETAK['putih'][3]) / 2 / NP]; umum = polos & (plastik | gelap | cor | logam | karet | jok_ | pelek | pipa_ | perak | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        Q = V[q]; k = kep[q[0]] % 3; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    W[umum | cat] /= DASAR; C = C.copy(); C[:, :3] = W; return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}

def gambar():  # the picture; every random number comes from one seed
    lama = X.gambar(); n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(2006); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def taruh(box, x, y, w, h): G[y:y + h, x:x + w] = lin(lama.crop(tuple(int(q * n) for q in box)).resize((w, h), Image.LANCZOS))
    taruh((0, 0, 1, .515), 0, 0, 1024, 211); G[211:372] = .9; taruh((.673, .698, .99, .922), 689, 212, 325, 159)
    def bising(h, w, s, k=1): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std() * k
    def gores(h, w, L, lebar=1.):  # scratches: (x, y, length, angle, strength) in pixels
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    x0, y0, x1, y1 = PETAK['umum']; h, w = y1 - y0, x1 - x0; r = np.exp(.12 * bising(h, w, 26) + .10 * bising(h, w, 9) + .08 * bising(h, w, 3)); r *= 1 - .40 * np.clip(bising(h, w, 5) - 1.5, 0, 1); r += .9 * np.clip(bising(h, w, 3) - 2.0, 0, 1); r += gores(h, w, [(g.random() * w, g.random() * h, 5 + 26 * g.random() ** 2, g.normal(0, .5), .4 + 1.1 * g.random()) for _ in range(360)], .6); G[y0:y1, x0:x1] = DASAR * np.clip(r, .3, 3)[..., None] * np.array([1.03, 1, .95])
    # paint: scuffs, a few long scrapes, stone chips on the nose and the mudguard, a film of dust below
    def cat_(nama, S_, debu, batu):
        x0, y0, x1, y1 = PETAK[nama]; h, w = y1 - y0, x1 - x0; f = np.clip(debu(np.arange(h)[:, None], np.arange(w)[None]) * (.6 + .2 * bising(h, w, 30) + .14 * bising(h, w, 9)), 0, .7); r = np.exp(.035 * bising(h, w, 24) + .025 * bising(h, w, 4)); s = gores(h, w, S_, .5) * .8; c = np.zeros((h, w))
        for _ in range(batu[0]): cx, cy = int(batu[1] + g.normal(0, batu[3])), int(batu[2] + g.normal(0, batu[4])); c[max(cy, 0):max(cy, 0) + g.integers(1, 3), max(cx, 0):max(cx, 0) + g.integers(1, 3)] = 1
        G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.30, .42, .58])) * (1 - .55 * c[..., None]) + s[..., None], .2, 3.4)
    titik = lambda cx, cy, sx, sy, k, l, a, sa, s: [(cx + g.normal(0, sx), cy + g.normal(0, sy), l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    cat_('depan', titik(170, 300, 90, 30, 34, 18, .1, .5, 1.6) + titik(40, 180, 18, 60, 16, 22, 1.2, .4, 1.6) + titik(300, 190, 18, 60, 16, 22, 1.9, .4, 1.6) + titik(170, 120, 90, 60, 40, 8, 0, 1.5, 1.1), lambda y, x: landai(230, 330, y) * .5, (90, 170, 270, 80, 40)); cat_('samping', titik(300, 150, 110, 30, 46, 24, .35, .3, 1.8) + titik(90, 60, 50, 20, 26, 14, .3, .4, 2.0) + titik(400, 190, 40, 14, 16, 18, .5, .3, 1.8), lambda y, x: landai(120, 230, y) * .55, (20, 250, 160, 120, 40)); cat_('spatbor', titik(240, 70, 130, 34, 50, 14, 0, .5, 1.6), lambda y, x: .20 + .25 * landai(200, 400, x) * 0, (110, 260, 70, 90, 26))
    # headlamp: bowl with upright facets, bulb in the middle, bright rim
    x0, y0, x1, y1 = PETAK['lampu']; h, w = y1 - y0, x1 - x0; xx = np.abs((np.arange(w)[None] - 4) / SK['lampu'] - .13) * np.ones((h, 1)); yy = (1.032 - (np.arange(h)[:, None] - 4) / SK['lampu']) * np.ones((1, w)); j = np.hypot(xx, (yy - .965) * 1.15); r = .08 + .06 * landai(.018, .05, j) + .20 * landai(.045, .085, j) * (.7 + .3 * np.cos(xx * 2 * np.pi / .030) ** 2) + .10 * landai(.99, 1.015, yy); r += .70 * np.exp(-(j / .013) ** 2) + .20 * np.exp(-((j - .024) / .004) ** 2); G[y0:y1, x0:x1] = np.clip(r * np.exp(.05 * bising(h, w, 12)), 0, 1)[..., None] * np.array([.96, 1, 1.03])
    # lens band of the front: chromed bowl of the indicator with its amber bulb at both sides, ribbed glass, dark joints
    x0, y0, x1, y1 = PETAK['sein']; h, w = y1 - y0, x1 - x0; xx = np.abs((np.arange(w)[None] - 4) / SK['sein'] - .1535) * np.ones((h, 1)); yy = (.757 - (np.arange(h)[:, None] - 4) / SK['sein']) * np.ones((1, w)); r = .26 + .07 * np.cos(xx * 2 * np.pi / .0085) * landai(.062, .070, xx) + .05 * bising(h, w, 16) + .10 * landai(.64, .66, yy); r *= 1 - .55 * np.exp(-((np.hypot(xx - .121, yy - .700) - .027) / .006) ** 2); r *= 1 - .75 * np.exp(-((xx - .066) / .0016) ** 2); c = np.clip(r, .05, .8)[..., None] * np.array([.97, 1, 1.02]); k = np.exp(-(np.hypot(xx - .121, yy - .700) / .0125) ** 4)[..., None]; G[y0:y1, x0:x1] = np.clip(c * (1 - k) + np.array([.66, .27, .04]) * k, 0, 1)
    # tail lamp: red trapezoid, clear sides with an amber bulb, clear strip below
    x0, y0, x1, y1 = PETAK['ekor']; h, w = y1 - y0, x1 - x0; xx = np.abs((np.arange(w)[None] - 4) / SK['ekor'] - .11) * np.ones((h, 1)); yy = (.764 - (np.arange(h)[:, None] - 4) / SK['ekor']) * np.ones((1, w)); batas_ = .058 - .22 * (.76 - yy); merah = (xx < batas_) & (yy > .686); rus = .75 + .25 * np.cos(xx * 2 * np.pi / .007) * np.cos(yy * 2 * np.pi / .009); c = np.where(merah[..., None], np.array([.36, .010, .008]), np.array([.44, .45, .46])) * rus[..., None]; k = np.exp(-(np.hypot(xx - .080, yy - .724) / .012) ** 2)[..., None]; c = c * (1 - k) + np.array([.62, .26, .05]) * k; c *= (1 - .75 * np.exp(-((xx - batas_) / .0014) ** 2) * (yy > .686))[..., None] * (1 - .7 * np.exp(-((yy - .686) / .0012) ** 2))[..., None]; G[y0:y1, x0:x1] = np.clip(c, 0, 1)
    # dial: white scale to 140 on black, red arc, fuel gauge at the right, two tell-tales; drawn four times as large
    x0, y0, x1, y1 = PETAK['jam']; h, w = y1 - y0, x1 - x0; k = 4; im = Image.new('RGB', (w * k, h * k), (24, 25, 27)); dr = ImageDraw.Draw(im); s = SK['jam'] * k; T = lambda a, b: ((.0885 + a) * s + 4 * k, (.056 - b) * s + 4 * k); cx, cy = 0, -.008; ling = lambda r, **q: dr.ellipse((*T(cx - r, cy + r), *T(cx + r, cy - r)), **q); ling(.041, fill=(214, 216, 214)); dr.pieslice((*T(cx - .041, cy + .041), *T(cx + .041, cy - .041)), 12, 168, fill=(24, 25, 27)); arah = lambda v: np.radians(188 - 196 * v / 140)
    for v in range(0, 141, 10): a = arah(v); r0 = .033 if v % 20 == 0 else .036; dr.line([T(cx + r0 * np.cos(a), cy + r0 * np.sin(a)), T(cx + .040 * np.cos(a), cy + .040 * np.sin(a))], fill=(30, 30, 32), width=int(.0011 * s))
    dr.arc((*T(cx - .0405, cy + .0405), *T(cx + .0405, cy - .0405)), 180 - 8, 368, fill=(196, 28, 30), width=int(.0022 * s)); hur = ImageFont.load_default(int(.0068 * s))
    for v in range(0, 141, 20): a = arah(v); dr.text(T(cx + .0275 * np.cos(a), cy + .0275 * np.sin(a)), str(v), font=hur, fill=(28, 28, 30), anchor='mm')
    ling(.0175, fill=(120, 122, 124)); dr.rectangle((*T(-.012, .004), *T(.012, -.003)), fill=(14, 14, 15)); [dr.text(T(-.0095 + .0048 * i, .0005), q, font=ImageFont.load_default(int(.0058 * s)), fill=(225, 225, 220), anchor='mm') for i, q in enumerate('27418')]
    a = arah(0); dr.line([T(cx - .006 * np.cos(a), cy - .006 * np.sin(a)), T(cx + .037 * np.cos(a), cy + .037 * np.sin(a))], fill=(232, 120, 30), width=int(.0018 * s)); ling(.0045, fill=(20, 20, 22)); f = (.062, .021); dr.ellipse((*T(f[0] - .0125, f[1] + .0125), *T(f[0] + .0125, f[1] - .0125)), fill=(214, 216, 214)); dr.arc((*T(f[0] - .010, f[1] + .010), *T(f[0] + .010, f[1] - .010)), 200, 340, fill=(30, 30, 32), width=int(.0010 * s)); dr.line([T(f[0], f[1] - .005), T(f[0] + .006, f[1] + .007)], fill=(232, 120, 30), width=int(.0014 * s)); [dr.ellipse((*T(a_ - .0036, .0246), *T(a_ + .0036, .0174)), fill=c) for a_, c in ((-.066, (30, 60, 140)), (-.050, (24, 100, 50)))]
    G[y0:y1, x0:x1] = lin(im.resize((w, h), Image.LANCZOS)); G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
TAJAM = {'depan', 'sein', 'sayap', 'batok', 'lantai', 'badan', 'tutup_samping', 'pijakan', 'topi', 'dalam', 'spatbor', 'spatbor_belakang', 'tutup_cvt', 'batok_belakang'}
def simpan():
    V, UV, C, RM, WH, F, H = [], [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); H.append(np.full(k, p['name'] in TAJAM)); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = aus(halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F), np.concatenate(H).astype(float))); lo, hi = L['V'].min(0), L['V'].max(0)
    size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_mio', [L], gambar(), size); print('p_mio:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv:  # one point on each loose part of the silencer, the corner farthest from all other parts; the header loses what lies behind the clamp
        S_ = ('knalpot', 'ujung_knalpot', 'pelindung', 'baut_knalpot', 'pipa_knalpot'); O = np.vstack([p['V'] for p in out if p['name'] not in S_]); print('potong:', [[*(round(float(v), 3) for v in q[np.argmax([((O - a) ** 2).sum(1).min() for a in q])]), -.345 if p['name'] == 'pipa_knalpot' else 0] for p in out if p['name'] in S_ for q in [p['V'][p['V'][:, 2] < -.36]]])
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
