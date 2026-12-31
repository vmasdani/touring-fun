# Builds the Honda Nova Sonic 125 RS as sold in Indonesia in 2001, its first body (jalan-desa/assets/models/p_sonic.glb and .jpg), after photographs.
# Needs nothing outside the repository.
#
#   python -P tools/sonic.py  and then  python -P tools/cat_motor.py sonic
#   --potong prints the points for DUDUK in modif.js, --miring the parts that touch the road first, --daftar the triangles per part (all three also write the model)
#
# The building blocks come from tools/satria.py, xsr.py, cbr.py, zx6r.py and ninja.py. From the game's own "King 150" (p_mxking.glb, CC BY 4.0, see CREDITS.md) come the grips with
# their switches; all else is built here in metres (nose at +z, y = 0 at the road, +x the left side). The cameras of nine photographs were solved together; outlines are typed as
# pixels of the two side photographs: b(X, Y, x) for the right side, k(X, Y, x) for the left one, x the distance from the middle. No maker's name, badge or model lettering is on
# the bike, and the livery is our own.
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, cbr as C, zx6r as Z, ninja as J, satria as S
from xsr import pipa, putar, kurva, selang, bulat, ciut, lempeng, kulit, pita, kotak, baut, cincin, garis, cakram, donor, out, PLASTIK, RANGKA, MESIN, KARET, JOK, ALU, BAJA, HITAM, KILAP, AMBER
from cbr import tambal, awan
from zx6r import jala, dua
from cat_motor import Motor

AD, AB = np.array([.280, .615]), np.array([.286, -.615]); C.AD, C.AB, Z.AD, Z.AB = AD, AB, AD, AB  # axles: y, z (wheelbase 1.23, 17-inch tyres)
CAT = (1., 1., 1., .27, .06)  # the paint; its colours are in the picture. Nothing else has this pair of roughness and metalness, tools/cat/sonic.json asks for it
Z0, Z1, Y0, Y1 = -.90, .84, .13, .885; J.Z0, J.Z1, J.Y0, J.Y1 = Z0, Z1, Y0, Y1  # the part of the side view that the lower half of the picture shows; what is higher (the cowl, plain red) takes its uppermost row. The patches of cbr.py lie in it left below y 0.525, clear of the tail
uvsisi = lambda V: np.column_stack([np.clip((V[:, 2] - Z0) / (Z1 - Z0), .002, .998), .5 + .5 * np.clip((Y1 - V[:, 1]) / (Y1 - Y0), .004, .996)])
def _sinar(o, M, c):  # the point where the line of sight through a pixel meets the plane at x
    def f(X_, Y_, x): d = (X_ - c[0]) * M[0] + (c[1] - Y_) * M[1] + M[2]; t = (x - o[0]) / d[0]; return (abs(x), float(o[1] + t * d[1]), float(o[2] + t * d[2]))
    return f
_b = _sinar((-5.6587, -0.31304, 1.167), np.array([[0.196588, 0.0292699, 0.980049], [-0.157975, 0.987441, 0.00219766], [3656.33, 586.627, -750.943]]), (630, 430))
k = _sinar((1.5343, 0.66728, -0.11887), np.array([[-0.0366436, -0.0125013, -0.99925], [-0.0614674, 0.998057, -0.0102323], [-922.475, -56.4585, 34.5346]]), (600, 450))
b = lambda X_, Y_, x=0.: _b(X_, Y_, -x); sis = lambda P, x=.1, g=None: [(*(g or b)(p[0], p[1], x)[:0:-1], *p[2:]) for p in P]  # an outline of pixels as (z, y), the way lempeng() wants it
RODA, PERAK, TITAN, ABU, BLOK, SLOT = (.62, .62, .60, .36, .05), (.42, .42, .43, .40, .55), (.215, .180, .140, .40, .5), (.10, .10, .105, .5, .35), (.17, .17, .172, .46, .5), (.50, .50, .50, .45, .1)
CHROM, KACA_, SEIN = (.52, .52, .535, .16, .9), (.60, .62, .64, .10, .25), (.62, .155, .004, .22, 0)
EKOR, LAYAR = (.76, .005, .235, .12), (.162, .352, .172, .105)  # places in the picture: u, v, width, height
BERGAMBAR = {'sayap', 'topeng', 'perut', 'ekor', 'spatbor', 'lampu_belakang', 'layar'}  # parts that show a drawing
BUTA = {'mangkuk', 'bohlam', 'cermin', 'jam', 'celah', 'sein', 'pantul'}  # plain colour, no wear
Z.BERGAMBAR = BERGAMBAR; Z.PANAS = {'pipa_kepala'}
def bid(*a, **k): return Z.bid(*a, **{'uv': uvsisi, **k})
def cat(i0):  # paint made by satria.py's tools: its outer corners take their place in the side view, the dark inside keeps the plain white spot
    for p in out[i0:]:
        G = np.asarray(p['mat'], float); luar = (np.tile(G, (len(p['V']), 1)) if G.ndim == 1 else G)[:, 3] == CAT[3]; p['UV'] = np.where(luar[:, None], uvsisi(np.array(p['V'])), np.array(X.PUTIH) * .5)
_p0, _p1 = np.array(b(858, 262, .076)), np.array(b(958, 478, .076)); GP = lambda y: _p0[2] + (_p1[2] - _p0[2]) * (y - _p0[1]) / (_p1[1] - _p0[1]); RAKE = (_p1[2] - _p0[2]) / (_p1[1] - _p0[1])  # middle of the fork legs over height

# ---------- wheels, brakes ----------
def roda(ax, w, rw, nama, sudut):  # tyre and rim of xsr.py, six spokes that widen toward hub and rim, white
    i0 = len(out); X.roda(ax, ax[0], w, rw, nama); bagian = out[i0:]; del out[i0:]; out.extend(p for i, p in enumerate(bagian) if i < 5)
    for p in out[i0:]: p['mat'] = RODA if p['mat'] is X.PELEK else p['mat']
    for i in range(6):
        a = np.radians(sudut + 60 * i); d, q = np.array([0, np.sin(a), np.cos(a)]), np.array([0, np.cos(a), -np.sin(a)]); R = []
        for r, l, c in ((.030, .0165, .023), (.070, .0145, .019), (.130, .0120, .0145), (.178, .0135, .0135), (.193, .021, .0145), (.203, .031, .0155)): R.append([np.array([v * c, *ax]) + d * r + q * u * l for u, v in ((1, .30), (.62, 1), (-.62, 1), (-1, .30), (-1, -.30), (-.62, -1), (.62, -1), (1, -.30))])
        kulit(R, RODA, nama)['roda'] = ax
        for s in (1, -1): kulit([[np.array([s * (c + e), *ax]) + d * r + q * u for u, e in ((l, -.002), (l * .5, .0035), (-l * .5, .0035), (-l, -.002))] for r, l, c in ((.045, .0050, .0205), (.110, .0045, .0155), (.182, .0045, .0130))], RODA, nama)['roda'] = ax  # the rib along its middle
def rem():
    cakram(AD, -.050, .1125, .078); cakram(AB, -.082, .092, .054)
    for i in range(5):  # bronze carrier of the front disc
        a = np.radians(14 + 72 * i); q = lambda r, e: (AD[1] + r * np.cos(a + e), AD[0] + r * np.sin(a + e)); lempeng(np.array([q(.026, -.60), q(.058, -.36), q(.084, -.15), q(.084, .15), q(.058, .36), q(.026, .60)]), -.038, -.0485, TITAN, .002, 'dudukan')['roda'] = AD; c = q(.080, 0); putar((-.0485, c[1], c[0]), (-1, 0, 0), [(0, .0078), (.004, .007), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = AD
    putar((-.036, *AD), (-1, 0, 0), [(0, .040), (.010, .040), (.014, .034), (.014, .020), (.018, .018), (.018, 1e-9)], PERAK, 18, 'dudukan')['roda'] = AD; putar((-.055, *AB), (-1, 0, 0), [(0, .056), (.024, .056), (.030, .046), (.030, 1e-9)], ABU, 18, 'dudukan')['roda'] = AB
    # front caliper: two pistons in bronze behind the leg, on a silver bracket
    P = sis([(934, 572, 6), (958, 566, 6), (966, 584, 5), (964, 640, 6), (944, 646, 8), (930, 634, 8), (928, 600, 6)], .066); P = [(p[0], p[1], .008) for p in P]; lempeng(bulat(P, .008, 2), -.052, -.078, TITAN, .005, 'kaliper')
    for v in (594, 622): q = b(945, v, .08); putar((-.076, *q[1:]), (-1, 0, 0), [(0, .0195), (.013, .0195), (.018, .016), (.018, 1e-9)], TITAN, 14, 'kaliper')
    lempeng(bulat(sis([(948, 556), (968, 552), (986, 585), (1000, 632), (985, 636), (966, 610)], .066), .006), -.062, -.072, PERAK, .002, 'kaliper'); baut([(-.074, *b(964, 562, .07)[1:]), (-.074, *b(984, 624, .07)[1:]), (-.080, *b(932, 612, .08)[1:])], .0072)
    # rear caliper above the arm
    lempeng(bulat([(AB[1] - .035, AB[0] + .062), (AB[1] + .030, AB[0] + .070), (AB[1] + .045, AB[0] + .100), (AB[1] + .010, AB[0] + .122), (AB[1] - .030, AB[0] + .108)], .010), -.070, -.100, TITAN, .006, 'kaliper'); lempeng(bulat([(AB[1] - .012, AB[0] + .03), (AB[1] + .055, AB[0] + .03), (AB[1] + .050, AB[0] + .085), (AB[1] + .0, AB[0] + .085)], .008), -.092, -.099, PERAK, .002, 'kaliper'); baut([(-.101, AB[0] + .094, AB[1] + .022), (-.101, AB[0] + .088, AB[1] - .016)], .007)

# ---------- fork, clamps, front mudguard ----------
def garpu():
    L = lambda y, r, s, e=0: (s * .076, y, GP(y) + e, r); atas = b(0, 262, .076)[1]
    for s in (1, -1):
        pipa([L(atas + .012, .0135, s), L(.50, .0135, s)], CHROM, 12, 'garpu'); pipa([L(.534, .0165, s), L(.530, .0205, s), L(.515, .0210, s), L(.500, .0200, s), L(.330, .0200, s), L(.300, .019, s), L(.268, .016, s), L(.262, .010, s)], PERAK, 14, 'garpu'); pipa([L(.542, .0155, s), L(.530, .0175, s)], KARET, 12, 'garpu')
        lempeng(bulat([(AD[1] - .022, .318), (AD[1] + .014, .318), (AD[1] + .022, .285), (AD[1] + .012, .262), (AD[1] - .012, .260), (AD[1] - .024, .288)], .008), s * .062, s * .090, PERAK, .005, 'kaki_garpu'); putar((s * .089, *AD), (s, 0, 0), [(0, .0145), (.007, .0135), (.0075, .008), (.003, .007), (.003, 1e-9)], BAJA, 6)
        putar((s * .076, atas + .010, GP(atas + .010)), (0, 1, RAKE), [(0, .0150), (.004, .0150), (.007, .012), (.007, 1e-9)], CHROM, 6, 'kepala')
    for y, e, w in ((atas - .012, .040, ABU), (.655, .046, RANGKA)):  # clamps
        a = GP(y); kulit([[(q[0], y + o, a + RAKE * o + q[1]) for q in bulat([(-.100, .018, .016), (-.100, -.020, .016), (-.055, -.030, .012), (-.026, -e - .012, .012), (.026, -e - .012, .012), (.055, -.030, .012), (.100, -.020, .016), (.100, .018, .016), (.055, .022, .012), (-.055, .022, .012)])] for o in (-.012, .008, .012)], w, 'segitiga')
    a = lambda y: GP(y) - .036; pipa([(0, atas - .02, a(atas - .02), .024), (0, .655, a(.655), .029)], RANGKA, 14, 'kepala'); putar((0, atas, a(atas)), (0, 1, RAKE), [(0, .021), (.008, .020), (.010, .015), (.014, .014), (.014, 1e-9)], CHROM, 16, 'kepala'); pipa([(-.075, *AD, .009), (.075, *AD, .009)], BAJA, 8, 'as')
    putar((0, atas - .002, GP(atas) + .020), (0, 1, RAKE), [(0, .017), (.012, .017), (.016, .015), (.016, 1e-9)], PLASTIK, 14, 'kepala'); putar((0, atas + .013, GP(atas) + .013), (0, 1, RAKE), [(0, .011), (.0025, .0105), (.0025, 1e-9)], ALU, 12, 'kepala')  # ignition lock
    baut([(s * .098, .655, GP(.655) - .008) for s in (1, -1)], .008)
    # hoses: brake, clutch cable, throttle cables, loom under the clamp
    selang([(-.070, .400, .480), (-.082, .47, .468), (-.080, .54, .452), (-.060, .64, .455), (-.050, .74, .43), (-.09, .86, .39), (-.150, .905, .335)], .0042, KARET); selang([(.145, .925, .325), (.095, .90, .38), (.05, .80, .40), (.045, .66, .345), (.05, .55, .25)], .0042, KARET); selang([(-.15, .925, .315), (-.085, .87, .37), (-.045, .74, .37), (-.04, .62, .28)], .0042, KARET); selang([(.062, .30, .635), (.068, .36, .52), (.058, .52, .46), (.045, .66, .45), (.03, .80, .43)], .0036, KARET)
    selang([(-.055, .665, .375), (-.04, .630, .41), (0, .618, .425), (.04, .630, .41), (.055, .665, .375)], .010, KARET, 6)
    # mudguard: a ridge in the middle, a pointed front, ears that reach down to the fork legs; a black tail behind it
    ry = garis([(51, .3010), (60, .3035), (75, .3035), (95, .2985), (115, .2935), (133, .2880)]); wy = garis([(51, .016), (53, .032), (58, .042), (66, .048), (80, .051), (100, .055), (120, .054), (133, .050)]); dy = garis([(51, .003), (58, .012), (66, .024), (76, .046), (86, .074), (94, .098), (101, .110), (107, .110), (113, .092), (120, .062), (127, .042), (133, .034)])
    t = np.array([-1, -1, -1, -.90, -.62, -.16, 0, .16, .62, .90, 1, 1, 1]); e = np.array([1, .55, .20, .10, .035, .0, 0, .0, .035, .10, .20, .55, 1.]); R = []
    for q in (51, 52.5, 55, 59, 64, 70, 76, 82, 88, 93, 98, 103, 108, 113, 118, 123, 128, 133):
        a, r, w, d = np.radians(q), ry(q), wy(q), dy(q); g = np.interp(q, [70, 98, 108, 124], [0, .024, .024, 0]); G = [((w + g * max(0, (c - .20) / .8)) * p, r - max(d * c, .022 * abs(p) ** 2.5 * min(1, d / .03)) - (.0035 if abs(p) > .1 else 0)) for p, c in zip(t, e)]; R.append([(c, AD[0] + h * np.sin(a), AD[1] + h * np.cos(a)) for c, h in G + [(c * .95, h - .003) for c, h in reversed(G)]])
    kulit(R, CAT, 'spatbor', np.tile([(.81 - Z0) / (Z1 - Z0), .5 + .5 * (Y1 - .60) / (Y1 - Y0)], (sum(map(len, R)) + 2, 1)))
    R = []
    for q in np.linspace(129, 180, 11): a, r, w = np.radians(q), np.interp(q, [129, 180], [.2850, .2900]), np.interp(q, [129, 140, 170, 180], [.047, .050, .046, .034]); G = [(w * c, r - .024 * abs(c) ** 3) for c in np.linspace(-1, 1, 7)]; R.append([(c, AD[0] + h * np.sin(a), AD[1] + h * np.cos(a)) for c, h in G + [(c * .95, h - .003) for c, h in reversed(G)]])
    kulit(R, PLASTIK, 'spatbor_bawah')
    for s in (1, -1): T = [np.array(b(x_, y_, w_)) * [s, 1, 1] for x_, y_, w_ in ((974, 458, .0555), (1026, 458, .0545), (1010, 479, .0590), (1001, 479, .0590))]; o = np.array([s * .0035, .001, 0]); jala([[T[0] + o, T[1] + o], [T[3] + o, T[2] + o]], HITAM, 'celah', (s, .2, 0), cermin=False); baut([tuple(np.array(b(x_, y_, w_)) * [s, 1, 1]) for x_, y_, w_ in ((976, 496, .088), (950, 512, .088))], .008)

# ---------- cowl, lamps, dials, bars ----------
def topeng():
    B = [((.058, .700, .486), (.042, .694, .508), (.022, .690, .520), (0, .688, .526)),  # rows from below: rear edge, middle of the side, edge of the lamp, middle line
         ((.088, .729, .440), (.076, .728, .478), (.054, .729, .513), (0, .729, .546)),
         ((.105, .778, .418), (.093, .775, .474), (.0635, .775, .539), (0, .776, .572)),
         ((.111, .820, .403), (.103, .815, .458), (.0700, .814, .527), (0, .811, .570)),
         ((.1125, .856, .397), (.104, .853, .443), (.0745, .852, .507), (0, .840, .554)),
         ((.104, .880, .415), (.095, .880, .449), (.064, .879, .496), (0, .877, .537)),
         ((.092, .905, .437), (.083, .908, .460), (.052, .911, .486), (0, .913, .513)),
         ((.080, .930, .438), (.071, .934, .455), (.043, .940, .473), (0, .944, .485)),
         ((.058, .953, .437), (.050, .958, .443), (.028, .966, .449), (0, .970, .452))]
    P = [[np.array(q) for q in r] for r in B]; HB = lambda rows, k_: np.array([kurva([r[i] for r in rows], k_) for i in range(len(rows[0]))]).transpose(1, 0, 2); n = 2
    A = HB([kurva([r[0], r[1], r[2]], 4) for r in P], n); D = HB([[r[2] + (r[3] - r[2]) * t + np.array([0, 0, (.010 if i < 7 else 0) * np.sin(np.pi * t)]) for t in np.linspace(0, 1, 5)] for i, r in enumerate(P)], n); utuh = lambda G: np.concatenate([G, (G * [-1, 1, 1])[:, -2::-1]], 1); i0 = len(out)
    S.lembar(A, CAT, .004, 'topeng', luar=(0, .80, .40)); S.lembar(A * [-1, 1, 1], CAT, .004, 'topeng', luar=(0, .80, .40)); S.lembar(utuh(D[:n + 1]), CAT, .004, 'topeng', luar=(0, .80, .40)); S.lembar(utuh(D[4 * n:]), CAT, .004, 'topeng', luar=(0, .80, .40)); cat(i0)
    _u = lambda V: uvsisi(V + [0, -.09, .06])  # a plain red field of the picture
    for p in out[i0:]: p['UV'] = np.where(np.isclose(p['UV'], np.array(X.PUTIH) * .5).all(1)[:, None], p['UV'], _u(np.array(p['V'])))
    lampu(utuh(D[n:4 * n + 1]))
    # amber lamps let into the sides: a spear that stands up along the edge of the headlamp
    T = np.array([(.108, .863, .4425), (.0885, .812, .509), (.0785, .774, .529), (.0905, .772, .500), (.1015, .793, .470), (.1075, .828, .449)]); arah = (.72, .05, .69); a = np.array(arah) / np.linalg.norm(arah)
    bid([(*(p + a * .0035), .004) for p in T], KILAP, arah, nama='rim_sein', h=.03, bibir=.006, balik=None); c = T.mean(0); K_ = c + (T - c) * .90; bid([(*(p + a * .0055), .004) for p in K_], SEIN, arah, isi=[c + [.023, .004, .009]], nama='sein', h=.016, tepi=.016, bibir=.004, balik=None)
    for s in (1, -1): baut([(s * .1095, .808, .417)], .0085); baut([(s * .0875, .915, .4525)], .004, HITAM)
    # what lies behind the cowl: dark floor, horn, stay
    kotak((0, .785, .455), (.150, .105, .070), 0, HITAM, .01); kotak((0, .722, .465), (.10, .03, .06), 0, PLASTIK, .008); putar((-.018, .672, .462), (0, 0, 1), [(-.02, .020), (-.01, .032), (.010, .033), (.014, .027), (.014, 1e-9)], RANGKA, 14, 'klakson'); lempeng(bulat([(.470, .668), (.548, .660), (.550, .653), (.470, .658)], .002), -.03, .03, PLASTIK, .001, 'pelat')
def lampu(G):  # headlamp: a dark rim round the opening of the cowl, a bowl of bent mirrors 5 cm deep and the bulb; the clear glass in front is a sheet of its own (KACA_ASLI in modif.js)
    a, c = G.shape[:2]; o = np.array([0, .792, 0]); keliling = [(0, i) for i in range(c)] + [(i, c - 1) for i in range(1, a)] + [(a - 1, i) for i in range(c - 2, -1, -1)] + [(i, 0) for i in range(a - 2, 0, -1)]; susut = lambda V, f, z: o + (V - o) * [f, f, 1] + [0, 0, z]
    E = np.array([G[k_] for k_ in keliling + keliling[:1]])
    for (f0, z0), (f1, z1), w in (((1.0, -.0015), (.965, .0010), KILAP), ((.965, .0010), (.945, -.0010), (.42, .43, .45, .2, .3)), ((.945, -.0010), (.940, -.0070), KILAP)):  # each strip looks forward or inward
        V = np.vstack([susut(E, f0, z0), susut(E, f1, z1)]); m = len(E); F = np.array([t for q in range(m - 1) for t in ([q, q + 1, q + m], [q + 1, q + 1 + m, q + m])]); t = V[F]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); F = np.where(((q[:, 2] if f0 - f1 > .01 else -(q * (t.mean(1) - o))[:, :2].sum(1)) < 0)[:, None], F[:, ::-1], F); out.append(dict(name='rim_lampu', V=V, F=F, mat=w, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
    # the bowl: walls from the rim back to a hollow mirror; its lower half has upright folds, the two upper corners lean inward as mirrors of their own
    nr, nc = 11, 19; H = np.array([[np.interp(np.linspace(0, 1, nr), np.linspace(0, 1, a), G[:, q, d]) for d in range(3)] for q in range(c)]).transpose(2, 0, 1); H = np.array([[np.interp(np.linspace(0, 1, nc), np.linspace(0, 1, c), H[r, :, d]) for d in range(3)] for r in range(nr)]).transpose(0, 2, 1)
    H = susut(H, .940, -.0070); R = H.copy(); T = np.empty((nr, nc))
    for r in range(nr):
        for q in range(nc):
            tepi = r in (0, nr - 1) or q in (0, nc - 1); p = o + (H[r, q] - o) * [.95, .95, 1]
            if tepi: T[r, q] = .42; continue
            x, y = p[0], p[1] - .797; z = .4985 + 2.6 * (x * x + 1.2 * y * y)
            if y < -.012 and abs(x) < .05: z += .0024 * (-1) ** q  # upright folds
            if y > .010 and abs(x) > .028: z += .10 * (abs(x) - .028)  # the corners
            if r == nr // 2: z += .0022
            R[r, q] = (x, p[1], min(z, H[r, q][2] - .004)); T[r, q] = 1 - .42 * np.clip(np.hypot(x / .07, y / .062), 0, 1) ** 2
    jala(R, (1., 1., 1., .14, .22), 'mangkuk', (0, 0, 1), cermin=False); p = out[-1]; p['mat'] = np.tile(np.array(p['mat'], float), (len(p['V']), 1)); p['mat'][:, :3] *= T.reshape(-1)[:, None]; F = p['F']; [p.update({k_: np.asarray(p[k_])[F].reshape(-1, np.asarray(p[k_]).shape[1])}) for k_ in ('V', 'UV', 'mat')]; p['F'] = np.arange(3 * len(F)).reshape(-1, 3)
    # the bulb in its socket
    putar((0, .797, .499), (0, 0, 1), [(0, .0175), (.004, .0170), (.005, .0140), (.002, .0105)], (.30, .31, .33, .2, .6), 16, 'bohlam'); putar((0, .797, .499), (0, 0, 1), [(0, .0085), (.018, .0085), (.026, .0072), (.031, .0040), (.032, 1e-9)], (.86, .88, .92, .08, .1), 12, 'bohlam'); putar((0, .797, .499), (0, 0, 1), [(.0305, .0050), (.0335, .0042), (.0345, 1e-9)], (.40, .41, .43, .2, .6), 10, 'bohlam')
def jam():  # three round dials in a dark panel: speed on the right, fuel and water on the left, five small lamps
    o = np.array([0, .892, .395]); n = np.array([0, np.cos(np.radians(38)), -np.sin(np.radians(38))]); u = np.array([-1., 0, 0]); v = np.cross(n, u); v *= np.sign(v[1]); T = lambda a, c, e=0.: o + u * a + v * c + n * e; w, t = .088, .054
    H = bulat([(-.084, -.012, .02), (-.066, -.046, .02), (.060, -.050, .02), (.086, -.020, .02), (.084, .022, .02), (.052, .050, .02), (-.046, .050, .02), (-.078, .026, .02)], .01, 2); bt = lambda f, e: [T(p[0] * f, p[1] * f, e) for p in H]
    kulit([bt(.55, -.050), bt(.92, -.040), bt(1.03, -.010), bt(1.03, .001), bt(1.0, .0035)], PLASTIK, 'jam'); uv = lambda a, c: (LAYAR[0] + LAYAR[2] * (.5 + a / (2 * w)), LAYAR[1] + LAYAR[3] * (.5 - c / (2 * t))); V = [T(0, 0, .0042)] + bt(.985, .0042); p = X._isi('layar', V, [[0, i + 1, (i + 1) % len(H) + 1] for i in range(len(H))], (1.05, 1.05, 1.05, .6, 0), [uv(0, 0)] + [uv(*(q * .985)) for q in H]); e = p['V'][p['F']]; r = np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]) @ n < 0; p['F'][r] = p['F'][r][:, ::-1]
    for x, y, r in DIAL: putar(T(x, y, .0042), n, [(-.002, r * 1.16), (.008, r * 1.16), (.0105, r * 1.10), (.0085, r * 1.0), (.0005, r * .99)], (.010, .010, .011, .4, .1), 24, 'jam')
DIAL = ((.036, .004, .036), (-.024, .024, .0195), (-.030, -.021, .0195))  # x to the rider's right, up, radius
def stang(m):
    K = lambda *a: np.isin(m.komp, a) & m.ada
    for s, i in ((-1, 27), (1, 28)):  # the grip of the donor, its end brought to |x| 0.316, y 0.912, z 0.222
        P = m.V[m.F[K(i)]].reshape(-1, 3); e = P[np.abs(P[:, 0]) > np.abs(P[:, 0]).max() - .01].mean(0); a = np.radians(7) * s
        def geser(V, e=e, s=s, a=a): d = V - e; x, z = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a); return np.column_stack([s * .312 + x, .912 + d[:, 1], .224 + z]) - V
        donor(m, K(i), geser, nama='stang', mat=KARET); putar((s * .308, .912, .2245), (s, -.02, -.42), [(0, .0165), (.012, .0165), (.020, .0130), (.020, 1e-9)], KARET, 12, 'ujung_stang')
        at = _p0[1]; pipa([(s * .205, .922, .262, .0108), (s * .158, .928, .284, .0112), (s * .118, .925, .312, .0112), (s * .092, .905, .338, .0118), (s * .080, at + .018, GP(at + .018) - .012, .0125), (s * .078, at + .002, GP(at) - .008, .0125)], RANGKA, 9, 'stang'); putar((s * .077, at - .004, GP(at)), (0, 1, RAKE), [(0, .0165), (0, .023), (.018, .023), (.021, .018)], ABU, 14, 'stang')
        # lever: from its clamp outward, bare metal, a ball at the end
        kotak((s * .146, .930, .312), (.034, .028, .038), 8, MESIN, .005, 'stang'); T = kurva([(s * .148, .929, .328), (s * .185, .924, .337), (s * .23, .913, .322), (s * .285, .894, .300), (s * .318, .883, .291)], 3); r = np.interp(np.arange(len(T)), [0, 3, 10.4, 12], [.0075, .0066, .0050, .0085]); pipa(np.column_stack([T, r]), ALU, 6, 'tuas')
        # mirror: stem and a head with a flat edge
        A = np.array(b(816, 172, .140)) * [s, 1, 1]; c = np.array(b(770, 77, .285)) * [s, 1, 1]; selang([A, np.array(b(817, 142, .145)) * [s, 1, 1], np.array(b(806, 112, .195)) * [s, 1, 1], np.array(b(790, 92, .250)) * [s, 1, 1]], .0048, RANGKA, 6, 3); putar(A - [0, .006, 0], (0, 1, 0), [(0, .010), (.014, .010), (.018, .007), (.018, 1e-9)], RANGKA, 9)
        n = np.array([-s * .20, .05, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u *= np.sign(u[0]) * s; v = np.cross(n, u); v *= np.sign(v[1]); w, t = .058, .040; O = bulat([(-w * .95, -t * .55, .016), (-w * .30, -t * .95, .02), (w * .60, -t, .02), (w, -t * .35, .02), (w * .92, t * .60, .02), (w * .35, t, .02), (-w * .60, t * .72, .02), (-w, t * .10, .016)], .01, 2); lp = lambda k_, d, g=0: [c + u * (p[0] * k_ + g) + v * p[1] * k_ + n * d for p in O]
        kulit([lp(.22, -.040, -.012), lp(.62, -.032, -.006), lp(.94, -.013), lp(1, -.003), lp(1, .001), lp(.97, .0035)], PLASTIK, 'spion'); kulit([lp(.91, .0), lp(.90, .0042)], (.5, .55, .6, .05, 1), 'cermin')
    kotak((-.126, .948, .330), (.058, .036, .044), 8, KILAP, .005, 'minyak_rem'); kotak((-.126, .968, .333), (.062, .007, .048), 8, MESIN, .002, 'minyak_rem')

# ---------- painted wings beside the cylinder, black body, belly pan ----------
SAYAP = S.muka([(*b(860, 359, .045)[:0:-1], .045), (*b(786, 363, .044)[:0:-1], .044), (.321, .673, .052), (*b(842, 391, .080)[:0:-1], .080), (*b(855, 410, .096)[:0:-1], .096), (*b(853, 432, .100)[:0:-1], .100), (*b(828, 468, .102)[:0:-1], .102), (.30, .560, .126), (.255, .572, .121), (.25, .62, .096), (.20, .625, .080), (*b(710, 406, .070)[:0:-1], .070), (*b(731, 421, .086)[:0:-1], .086), (*b(745, 445, .108)[:0:-1], .108), (*b(700, 446, .095)[:0:-1], .095), (*b(720, 470, .110)[:0:-1], .110), (*b(655, 472, .097)[:0:-1], .097), (*b(690, 500, .109)[:0:-1], .109), (*b(790, 480, .118)[:0:-1], .118), (*b(745, 510, .118)[:0:-1], .118), (*b(740, 541, .100)[:0:-1], .100), (*b(695, 553, .098)[:0:-1], .098), (*b(664, 520, .102)[:0:-1], .102), (*b(603, 506, .092)[:0:-1], .092)])
def sayap():
    W = sis([(603, 506, .004), (622, 494), (655, 472), (700, 446), (727, 426, .008), (733, 416, .008), (724, 407, .008), (710, 406, .004), (735, 387), (766, 367, .02), (790, 362), (860, 358, .003), (843, 391, .008), (855, 407, .012), (858, 428, .02), (849, 450, .02), (828, 470), (790, 501), (758, 529, .02), (728, 548, .02), (700, 553, .015), (682, 552, .012), (670, 537, .012), (654, 526, .02), (622, 514)], .10)
    J_ = sis([(778, 431, .003), (760, 453), (734, 483), (705, 517, .004), (699, 509, .006), (698, 495, .01), (703, 476, .012), (721, 460, .02), (747, 446)], .112)
    i0 = len(out); S.panel(W, SAYAP, CAT, .006, [J_], b=.0035, h=.028, nama='sayap'); cat(i0)
    B = sis([(787, 424), (764, 460), (738, 490), (706, 524), (690, 512), (690, 485), (700, 463), (722, 450), (752, 434)], .10); dua(B, .055, .092, HITAM, .004, 'celah')  # darkness behind the grille
    for (x0, y0), (x1, y1) in zip(((752, 427), (738, 434), (724, 441), (713, 449), (703, 458), (695, 466), (690, 475), (688, 484), (688, 494), (690, 504)), ((778, 435), (770, 443), (761, 452), (753, 461), (745, 470), (737, 479), (728, 488), (720, 498), (712, 507), (706, 514))):  # ten thin slats that start on the panel behind the opening
        p = [np.array(sis([q], .112)[0]) for q in ((x0, y0), ((x0 * 2 + x1) / 3, (y0 * 2 + y1) / 3), (x1, y1))]
        for s in (1, -1): pipa([(s * (SAYAP([q])[0] + e), q[1], q[0], r) for q, e, r in zip(p, (.0005, .0032, .0018), (.0012, .0024, .0022))], SLOT, 5, 'slat')
    for s in (1, -1): baut([(s * (SAYAP([sis([q], .1)[0]])[0] + .001), *b(*q, .1)[1:]) for q in ((829, 370), (625, 503))], .0085, ALU)
def badan():
    # the black body in one folded skin: station X of the photograph; upper line, crease, lower line; half widths there
    T = [(368, 412, 428, 452, .066, .088, .078), (430, 416, 430, 487, .070, .099, .086), (492, 422, 441, 520, .072, .1015, .091), (530, 427, 455, 527, .070, .103, .094), (560, 430, 467, 522, .066, .103, .096), (585, 431, 476, 512, .058, .102, .094), (603, 438, 482, 508, .050, .101, .092), (620, 444, 484, 505, .046, .100, .088), (640, 443, 474, 505, .044, .096, .082), (665, 433, 459, 500, .043, .089, .076), (692, 419, 443, 490, .042, .083, .070), (716, 403, 424, 470, .040, .076, .064), (742, 385, 402, 455, .036, .058, .058), (770, 366, 380, 445, .032, .044, .050)]; R = []
    for x, t, c, d, wt, wc, wd in T: y = lambda v, w: b(x, v, w)[1:]; q = [(wt * .62, y(t, wt)), (wt, y(t + 4, wt)), ((wt + wc) / 2 + .004, y((t + c) / 2 + 2, wc)), (wc, y(c, wc)), (wc - .002, y(c + 5, wc)), ((wc + wd) / 2, y((c + d) / 2, wc)), (wd, y(d, wd))]; R.append([(a, *p) for a, p in q] + [(-a, *p) for a, p in reversed(q)])
    kulit(R, PLASTIK, 'badan')
    # the pillar under the seat, hollowed toward its front edge
    R = []
    for v, u, w in ((374, 607, .064), (386, 603, .064), (398, 594, .062), (409, 585, .059), (420, 581, .056), (430, 584, .053), (440, 598, .050)): Q = [b(372, v, .076), b(530, v, .076), b(u - 22, v, w + .010), b(u - 4, v, w - .006), b(u, v, w - .026)]; R.append([(-x, y, z) for x, y, z in Q] + [(x, y, z) for x, y, z in reversed(Q)])
    kulit(R, PLASTIK, 'badan'); [lempeng(bulat(sis([(508, 412, .003), (572, 392, .01), (585, 398, .01), (568, 420, .01), (545, 423, .01)], .08), .004, 2), s * .070, s * .0775, HITAM, .002, 'celah') for s in (1, -1)]
    # cover round the headstock
    R = []
    for v, z0, z1, w, f in ((366, 772, 860, .046, .5), (356, 785, 859, .044, .5), (330, 799, 853, .039, .5), (304, 815, 848, .033, .5), (297, 822, 846, .028, .6)): A, B = b(z0, v, w * .7), b(z1, v, w); R.append([(x, y, z) for x, y, z in ((-w * f, *A[1:]), (-w, A[1], A[2] + .016), (-w, *B[1:]), (w, *B[1:]), (w, A[1], A[2] + .016), (w * f, *A[1:]))])
    kulit(R, PLASTIK, 'badan')
    # three slits in the spine cover, tank and air box inside
    for i in range(3): p = np.array(b(706 + i * 9, 411 - i * 6, .02)); lempeng([(p[2], p[1] - .002), (p[2] + .010, p[1] + .0055), (p[2] + .013, p[1] + .0045), (p[2] + .003, p[1] - .004)], -.024, .024, HITAM, .0008, 'celah')
    kotak((0, .56, .14), (.12, .10, .26), -32, HITAM, .01); kotak((0, .55, -.22), (.15, .10, .36), 0, HITAM, .01)
def perut():
    f = S.muka([(*b(558, 677, .106)[:0:-1], .106), (*b(622, 622, .112)[:0:-1], .112), (*b(690, 606, .113)[:0:-1], .113), (*b(698, 618, .110)[:0:-1], .110), (*b(669, 671, .108)[:0:-1], .108), (*b(610, 660, .110)[:0:-1], .110), (*b(716, 630, .104)[:0:-1], .104), (*b(740, 657, .086)[:0:-1], .086), (*b(735, 690, .080)[:0:-1], .080), (*b(765, 685, .052)[:0:-1], .052), (*b(790, 702, .010)[:0:-1], .010), (*b(680, 688, .100)[:0:-1], .100), (*b(768, 698, .044)[:0:-1], .044)])
    N = [(698, 605, .012), (714, 622), (741, 655), (775, 689, .02), (792, 701, .005), (790, 709, .005), (760, 702), (710, 693)]; ka = sis([(558, 678, .003), (598, 642), (621, 621, .003), (634, 629, .012), (651, 628, .012), (671, 617), (686, 607, .01)] + N + [(640, 685)], .10); ki = sis([(652, 655, .012), (672, 632, .015), (686, 607, .01)] + N + [(660, 688), (640, 678, .01)], .10)
    i0 = len(out); S.panel(ka, f, CAT, .005, b=.003, h=.026, nama='perut', sisi=(-1,)); S.panel(ki, f, CAT, .005, b=.003, h=.026, nama='perut', sisi=(1,))
    P = [b(776, 692, .036), b(793, 703, .003), b(790, 709, .003)]; cat(i0); baut([(-(f([b(*q, .1)[:0:-1]])[0] + .001), *b(*q, .1)[1:]) for q in ((698, 618), (669, 671))] + [(f([b(682, 660, .1)[:0:-1]])[0] + .001, *b(682, 660, .1)[1:])], .0078, ALU)

# ---------- tail, tail lamp, rear mudguard, rail, seat ----------
def ekor():
    G = lambda u, v, x: (*b(u, v, x)[:0:-1], x)
    f = S.muka([G(101, 282, .004), G(112, 284, .030), G(130, 285, .050), G(155, 286, .066), G(120, 298, .058), G(145, 315, .086), G(172, 342, .106), G(195, 303, .086), G(210, 340, .113), G(230, 311, .092), G(262, 324, .098), G(262, 372, .117), G(330, 348, .104), G(320, 395, .122), G(300, 416, .113), G(395, 366, .104), G(417, 372, .101), G(369, 420, .124), G(352, 461, .110), G(430, 420, .117), G(425, 452, .109), G(465, 418, .107), G(491, 440, .104)])
    A = sis([(101, 281, .003), (128, 284), (156, 285), (196, 302), (230, 311), (262, 324), (330, 348), (395, 366), (417, 370, .003), (418, 378, .006), (441, 393), (466, 416), (482, 429), (492, 439, .006), (486, 446, .005), (462, 450), (425, 453), (385, 459), (354, 463, .008), (341, 453, .015), (325, 436), (300, 418), (270, 398), (230, 374), (174, 347, .003), (172, 338, .004), (150, 321), (124, 304), (106, 290, .003)], .10)
    i0 = len(out); S.panel(A, f, CAT, .006, b=.0035, h=.032, nama='ekor')
    R = [[(x, y + e, z) for x, e in ((-w - .004, -.012), (-w - .002, -.001), (-w * .5, .004), (0, .006), (w * .5, .004), (w + .002, -.001), (w + .004, -.012))] for y, z, w in [(*b(u, v, .05)[1:], w) for u, v, w in ((101, 281, .004), (108, 283, .023), (118, 283.5, .038), (130, 284, .049), (156, 285, .066), (178, 292, .076), (198, 302, .085))]]; S.lembar(R, CAT, .003, 'ekor', luar=(0, .3, -.7)); cat(i0)  # the deck behind the seat
    for s in (1, -1): q = b(369, 420, .124); kotak((s * .1235, q[1], q[2]), (.010, .028, .009), 0, HITAM, .002, 'celah')
    for s in (1, -1): kotak((s * .070, *b(168, 349, .1)[1:]), (.05, .012, .05), 20, PLASTIK, .003)
    # lamp: red in the middle, amber on both sides, all in one dark tray
    P = [(0, *b(104, 291, 0)[1:]), (.020, *b(106, 292, .02)[1:]), (.036, *b(110, 294.5, .036)[1:]), (.050, *b(115, 299, .050)[1:]), (.060, *b(121, 307, .060)[1:]), (.050, *b(127, 338, .050)[1:]), (.030, *b(125, 341, .030)[1:]), (0, *b(124, 342, 0)[1:])]
    bid([(p[0] * 1.04, p[1], p[2] + .004) for p in P], KILAP, (0, .25, -.97), nama='rim_lampu', bibir=.02, balik=None); lo, hi = P[-1][1], P[0][1]
    bid([(p[0] * .97, lo + .003 + (p[1] - lo) * .95, p[2] - .002) for p in P], (.62, .008, .012, .12, 0), (0, .25, -.97), isi=[(0, (lo + hi) / 2, (P[0][2] + P[-1][2]) / 2 - .010)], nama='lampu_belakang', h=.03, tepi=.03, uv=lambda V: np.column_stack([EKOR[0] + EKOR[2] * np.clip(.5 + V[:, 0] / .122, .01, .99), EKOR[1] + EKOR[3] * np.clip((hi - V[:, 1]) / (hi - lo), .01, .99)]), balik=None, bibir=.010)
    Q = np.array([b(122, 305, .061), b(148, 320, .089), b(172, 338, .107), b(173, 347, .107), b(152, 347, .083), b(128, 339, .052)]); a = np.array([.62, .05, -.78]); a /= np.linalg.norm(a); bid([tuple(q) for q in Q], KILAP, a, nama='rim_sein', h=.04, bibir=.012, balik=None); c = Q.mean(0); bid([(*(c + (q - c) * .92 + a * .0025), .003) for q in Q], SEIN, a, isi=[c + a * .010], nama='sein', h=.02, tepi=.02, bibir=.006, balik=None)
    # black floor below the tail and the long blade of the mudguard, plate bracket and reflector
    R = [(300, 398, 425, .090), (250, 372, 400, .090), (205, 352, 388, .084), (172, 345, 390, .072), (150, 350, 402, .066), (128, 378, 420, .064), (95, 414, 448, .061), (60, 452, 477, .056), (30, 485, 499, .050), (14, 501, 509, .042), (9, 506, 510, .034)]
    H = []
    for u, v0, v1, w in R:
        A_, B_ = np.array(b(u, v0, .04)[1:]), np.array(b(u + (8 if u < 160 else 0), v1, .04)[1:]); H.append([(x, *(B_ + (A_ - B_) * t)) for x, t in ((-w, 0), (-w * 1.0, .72), (-w * .86, .97), (-w * .3, 1), (w * .3, 1), (w * .86, .97), (w * 1.0, .72), (w, 0), (w * .92, .03), (w * .88, .62), (-w * .88, .62), (-w * .92, .03))])
    kulit(H, PLASTIK, 'spatbor_belakang'); q = b(138, 352, 0); kotak((0, q[1] + .002, q[2] - .010), (.066, .028, .014), -38, PLASTIK, .003); kotak((0, q[1] + .002, q[2] - .017), (.058, .022, .006), -38, (.42, .010, .012, .16, 0), .002, 'pantul')
    for s in (1, -1): p = b(96, 414, .05); kotak((s * .058, p[1] + .004, p[2] - .006), (.030, .034, .012), -42, PLASTIK, .004, 'pelat')
    # frame loops under the tail (a hook for luggage), inner mudguard
    for s in (1, -1): selang([(s * .092, *b(274, 406, .092)[1:]), (s * .098, *b(277, 420, .098)[1:]), (s * .100, *b(300, 440, .1)[1:]), (s * .100, *b(332, 456, .1)[1:]), (s * .094, *b(345, 452, .094)[1:])], .0055, RANGKA, 7)
    kulit([[(x, y, z) for x, y in ((-w, a_), (w, a_), (w, a_ + .03), (-w, a_ + .03))] for a_, z, w in [(b(u, v, .05)[1], b(u, v, .05)[2], w) for u, v, w in ((440, 455, .085), (380, 455, .092), (330, 425, .096), (270, 392, .096), (200, 355, .085), (160, 335, .070))]], PLASTIK, 'kolong')
    R = []
    for a in np.radians(np.linspace(80, 14, 11)): q = np.degrees(a); r = np.interp(q, [14, 60, 80], [.312, .314, .318]); w = .058 * np.interp(q, [14, 26, 70, 80], [.85, 1, 1, .9]); E_ = [(w * c_, r - .034 * abs(c_) ** 3) for c_ in np.linspace(-1, 1, 7)]; R.append([(c_, AB[0] + e * np.sin(a), AB[1] + e * np.cos(a)) for c_, e in E_ + [(c_ * .95, e - .004) for c_, e in reversed(E_)]])
    kulit(R, PLASTIK, 'spatbor_dalam')
    # grab rail: a grey blade on each side that stands up behind the seat, joined across the top
    F = S.muka([G(196, 303, .088), G(163, 297, .080), G(172, 270, .076), G(150, 270, .070), G(140, 252, .058), G(156, 252, .060)]); P = sis([(138, 251, .003), (156, 251, .004), (175, 275), (198, 300, .003), (193, 305, .003), (164, 297, .006), (152, 276)], .075); S.panel(P, F, PERAK, .011, b=.003, h=.03, nama='behel', belakang=PERAK)
    kulit([[(x, y + e, z + g) for e, g in ((.003, .000), (.004, .020), (-.002, .034), (-.008, .030), (-.010, .008), (-.006, .000))] for t in np.linspace(-1, 1, 9) for x, y, z in [(.060 * t, b(142, 252, .05)[1] - .004 * t * t, b(142, 252, .05)[2] - .008 * (1 - t * t))]], PERAK, 'behel')
def jok():
    g = lambda P: garis([(lambda q: (q[2], q[1]))(b(u, v, .0 if len(w) < 1 else w[0])) for u, v, *w in P]); top = g([(181, 276), (185, 273), (200, 271.5), (230, 274), (262, 279), (300, 286), (335, 292), (355, 299), (375, 307), (400, 313), (440, 318), (480, 321), (520, 322), (555, 324), (574, 327), (590, 337), (605, 352), (615, 365), (619, 374)]); bot = g([(181, 279), (198, 299, .09), (262, 323, .1), (330, 347, .11), (395, 365, .11), (416, 370, .11), (500, 372, .11), (560, 373, .11), (600, 378, .09), (619, 379)])
    z = lambda u: b(u, 330, .05)[2]; wid = garis([(z(180), .034), (z(186), .054), (z(200), .076), (z(230), .092), (z(270), .102), (z(330), .114), (z(390), .122), (z(450), .126), (z(510), .124), (z(550), .114), (z(580), .098), (z(600), .080), (z(619), .050)]); n = 22; a = np.arange(n) * 2 * np.pi / n + np.pi / n; cs, sn = np.cos(a), np.sin(a); R = []
    for u in (181, 184, 189, 197, 208, 224, 245, 270, 298, 325, 345, 362, 382, 405, 435, 470, 505, 535, 558, 575, 588, 599, 608, 614, 618): q = z(u); t, d, w = top(q), min(bot(q), top(q) - .006), wid(q); c = d + .42 * (t - d); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.6), c - (c - d) * np.abs(sn) ** .6); x = w * np.sign(cs) * np.where(sn > 0, np.abs(cs) ** (2 / 2.6), np.abs(cs) ** (2 / 3.4)); R.append(np.column_stack([x * (1 - .07 * np.clip((c - y) / max(c - d, 1e-6), 0, 1)), y, np.full(n, q)]))
    kulit(R, JOK, 'jok'); y = lambda u, v: b(u, v, .1)[1:]; kulit([[(x_, p[0] + e, p[1]) for x_, e in ((-w, -.012), (w, -.012), (w, .006), (-w, .006))] for p, w in ((y(400, 371), .098), (y(480, 372), .104), (y(560, 374), .092), (y(600, 378), .066))], KILAP, 'jok_bawah')
    for s in (1, -1): q = b(603, 383, .06); putar((s * .052, *q[1:]), (s, 0, 0), [(0, .0075), (.012, .0075), (.012, 1e-9)], BAJA, 8)

# ---------- frame, swing arm, pegs, stands ----------
def rangka():
    rk = lambda P, x0, x1, b, nama: [lempeng(P, s * x0, s * x1, PERAK if s < 0 else RANGKA, b, nama) for s in (1, -1)]  # silver on the right, black on the left
    rk(bulat(sis([(449, 505, .004), (480, 522), (506, 530), (550, 522, .008), (565, 525, .008), (563, 538, .012), (548, 548), (518, 560, .02), (508, 572, .015), (508, 600), (510, 650, .004), (494, 643, .01), (479, 632, .01), (466, 582), (458, 542)], .11), .006, 2), .092, .110, .006, 'plat')
    rk(bulat(sis([(403, 539, .004), (430, 543), (446, 552, .006), (463, 600, .005), (459, 606, .005), (443, 601), (428, 588)], .12), .004, 2), .112, .124, .004, 'plat')
    for s in (1, -1):
        baut([(s * .124, *b(*q, .12)[1:]) for q in ((444, 556), (453, 570), (455, 581))] + [(s * .111, *b(551, 531, .11)[1:])], .0068, ALU); baut([(s * .110, *b(487, 625, .11)[1:]), (s * .105, *b(515, 588, .1)[1:])], .011, BAJA, .006)
        lempeng(bulat(sis([(496, 560), (545, 545), (560, 640), (545, 690), (500, 700), (480, 660)], .1), .01), s * .060, s * .092, RANGKA, .006, 'rangka')
        # tubes from the headstock down behind the wings and up to the tail
        pipa([(s * .052, *b(560, 540, .05)[1:], .014), (s * .062, *b(640, 520, .06)[1:], .014), (s * .050, *b(760, 440, .05)[1:], .015), (s * .024, .690, .34, .016)], RANGKA, 9, 'rangka'); pipa([(s * .080, *b(470, 520, .08)[1:], .011), (s * .088, *b(400, 480, .09)[1:], .011), (s * .086, *b(300, 410, .09)[1:], .010)], RANGKA, 8, 'rangka'); selang([(s * .090, *b(410, 470, .09)[1:]), (s * .096, *b(414, 500, .1)[1:]), (s * .098, *b(410, 535, .1)[1:]), (s * .100, *b(392, 545, .1)[1:]), (s * .104, *b(350, 563, .1)[1:])], .0062, RANGKA, 7)
        # hanger of the passenger's peg: a silver triangle, open in the middle; the peg folded up against it
        i0 = len(out); S.panel(sis([(369, 463, .006), (383, 461, .006), (403, 486, .006), (398, 498, .008), (347, 519, .005), (337, 512, .005), (337, 504, .005), (357, 477)], .115), lambda Q: np.full(len(Q), .118), PERAK, .012, [sis([(375, 478, .003), (386, 490, .003), (352, 506, .003)], .115)], b=.003, h=.03, r=.004, nama='gantungan_kaki', sisi=(s,), belakang=PERAK); baut([(s * .118, *b(*q, .118)[1:]) for q in ((377, 471), (394, 487), (338, 536))], .0072, ALU)
        pipa([(s * .118, *b(335, 510, .118)[1:], .008), (s * .130, *b(330, 512, .13)[1:], .0095), (s * .134, *b(322, 508, .13)[1:], .0135), (s * .134, *b(300, 480, .13)[1:], .0140), (s * .132, *b(294, 473, .13)[1:], .009)], KARET, 8, 'pijakan_belakang')
        # swing arm: a square silver tube
        pita([(*b(500, 588, .085)[:0:-1], *b(500, 616, .085)[:0:-1], s * .086), (*b(440, 592, .1)[:0:-1], *b(440, 620, .1)[:0:-1], s * .100), (*b(300, 601, .1)[:0:-1], *b(300, 632, .1)[:0:-1], s * .110), (*b(182, 607, .1)[:0:-1], *b(182, 638, .1)[:0:-1], s * .112)], .026, PERAK, .004, nama='lengan'); kotak((s * .113, AB[0], AB[1] - .004), (.006, .026, .044), 0, BAJA, .002, 'as_belakang'); putar((s * .115, *AB), (s, 0, 0), [(0, .0145), (.008, .0145), (.008, .008), (.015, .008), (.015, 1e-9)], ALU, 6, 'as_belakang'); pipa([(s * .100, AB[0] - .002, AB[1] - .03, .0040), (s * .100, AB[0] - .002, AB[1] - .066, .0040)], ALU, 6, 'as_belakang')
        # rider's peg
        pipa([(s * .108, .285, -.135, .010), (s * .150, .285, -.135, .012), (s * .153, .285, -.135, .0155), (s * .232, .288, -.138, .0150), (s * .238, .288, -.138, .010)], KARET, 9, 'pijakan'); kotak((s * .132, .284, -.135), (.034, .030, .034), 0, ABU, .004, 'pijakan')
    kotak((0, .325, -.30), (.19, .05, .05), 0, PERAK, .008, 'lengan'); pipa([(-.10, *AB, .010), (.10, *AB, .010)], BAJA, 8, 'as_belakang'); pipa([(-.108, *b(515, 588, .1)[1:], .016), (.108, *b(515, 588, .1)[1:], .016)], RANGKA, 10); kotak((0, .255, -.165), (.17, .08, .06), 10, RANGKA, .008)
    # brake pedal and brake light switch on the right, gear lever on the left
    P = kurva([(-.128, *b(505, 632, .13)[1:]), (-.132, *b(530, 648, .13)[1:]), (-.136, *b(570, 655, .14)[1:]), (-.142, *b(594, 648, .14)[1:]), (-.150, *b(612, 628, .15)[1:])], 2); r = np.interp(np.arange(len(P)), [0, 2, 6, 8], [.012, .010, .008, .007]); pipa(np.column_stack([P, r]), RANGKA, 7, 'pedal'); q = P[-1]; kotak((q[0] - .012, q[1] + .004, q[2] + .004), (.046, .010, .024), 0, RANGKA, .003, 'pedal')
    pipa([(.118, .262, -.075, .008), (.136, .258, -.055, .0065), (.142, .250, .010, .006), (.142, .246, .040, .006)], RANGKA, 7, 'pedal'); pipa([(.140, .246, .040, .0085), (.186, .247, .042, .0085)], KARET, 8, 'pedal'); pipa([(.138, .256, -.09, .0065), (.140, .252, -.17, .0065), (.142, .262, -.215, .0065)], RANGKA, 7, 'pedal')
    # chain, sprockets, the long cover over the upper run
    S.AB = AB; i0 = len(out); S.rantai(((AB[0], AB[1], .072), (.300, -.080, .029), .074)); putar((.070, *AB), (1, 0, 0), [(0, .034), (0, .071), (.006, .071), (.006, .034)], BAJA, 26, 'gir')['roda'] = AB; putar((.055, *AB), (1, 0, 0), [(0, .046), (.014, .046), (.018, .038), (.022, .038), (.022, 1e-9)], RODA, 16, 'gir')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5; putar((.0762, AB[0] + .050 * np.sin(a), AB[1] + .050 * np.cos(a)), (1, 0, 0), [(0, .0115), (.0008, .0115), (.0008, 1e-9)], HITAM, 8, 'gir')['roda'] = AB
    P = bulat([k(u, v, .1)[:0:-1] for u, v in ((702, 555), (780, 557), (905, 560), (985, 570), (1024, 591), (985, 589), (948, 594), (900, 600), (880, 592), (780, 589), (705, 594))], .004, 1); lempeng(P, .080, .108, PLASTIK, .005, 'tutup_rantai', False); baut([(.109, *k(710, 591, .1)[1:]), (.109, *k(902, 610, .1)[1:])], .007)
    A, B = np.array([0, .52, -.215]), np.array([0, .325, -.285]); pipa([(*A, .015), (*(A * .5 + B * .5), .015), (*(A * .49 + B * .51), .008), (*B, .008)], MESIN, 8); d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*(A + (B - A) * (.12 + .74 * a) + .030 * (u * np.cos(q) + v * np.sin(q))), .0055) for a, q in ((t, t * 6 * 2 * np.pi) for t in np.linspace(0, 1, 37))], (.34, .012, .010, .4, .1), 4, 'per')
    putar((-.092, .375, -.300), (0, 1, 0), [(0, .0005), (0, .015), (.034, .017), (.035, .019), (.044, .019), (.048, .015), (.048, 1e-9)], (.32, .30, .26, .35, 0), 10, 'minyak_rem'); selang([(-.092, .375, -.300), (-.094, .34, -.28), (-.098, .30, -.215)], .0038, KARET); selang([(-.088, .38, -.60), (-.096, .355, -.52), (-.098, .335, -.38), (-.098, .32, -.24)], .0036, KARET)
    # side stand and centre stand, folded back
    pipa([(.088, .225, -.115, .012), (.108, .205, -.165, .010), (.116, .198, -.335, .009)], RANGKA, 8, 'standar'); kotak((.118, .196, -.345), (.028, .011, .040), 0, RANGKA, .003, 'standar')
    for s in (1, -1): pipa([(s * .062, .215, -.135, .011), (s * .074, .190, -.22, .010), (s * .078, .186, -.360, .009)], RANGKA, 7, 'standar'); kotak((s * .080, .182, -.368), (.026, .012, .034), 0, RANGKA, .003, 'standar')
    kotak((0, .213, -.130), (.17, .036, .04), 0, RANGKA, .006, 'standar')

# ---------- engine: one water-cooled cylinder that leans far forward, bronze-grey covers ----------
def mesin():
    i0 = len(out); lempeng(bulat(sis([(512, 565), (545, 545), (620, 538), (660, 552), (690, 590), (690, 640), (660, 670), (590, 684), (540, 685), (512, 650)], .08), .02), -.080, .080, BLOK, .010, 'karter')
    # right: clutch cover with a raised round lid, water pump with its elbow
    P = bulat(sis([(548, 590), (556, 560), (585, 547), (622, 548), (668, 560), (688, 582), (684, 606), (662, 624), (640, 630), (612, 646), (576, 648), (552, 628)], .11), .016, 3); lempeng(P, -.084, -.108, TITAN, .006, 'tutup_mesin', False); baut([(-.1085, y_, z_) for z_, y_ in ciut(P, .007)[::4]], .0058, BAJA, .005)
    q = b(591, 600, .131); putar((-.106, *q[1:]), (-1, 0, 0), [(0, .0665), (.010, .0655), (.016, .0625), (.0175, .0545), (.0165, .0515), (.022, .0500), (.0245, .046), (.0255, 1e-9)], TITAN, 32, 'kopling')
    for i in range(12): a = i * np.pi / 6 + .2; putar((-.1215, q[1] + .0575 * np.sin(a), q[2] + .0575 * np.cos(a)), (-1, 0, 0), [(0, .0052), (.0022, .0048), (.0022, 1e-9)], TITAN, 6, 'baut')
    p = b(650, 590, .118); putar((-.106, *p[1:]), (-1, 0, 0), [(0, .036), (.007, .036), (.013, .031), (.016, .020), (.022, .018), (.022, 1e-9)], TITAN, 20, 'pompa'); baut([(-.114, p[1] + .031 * np.sin(a), p[2] + .031 * np.cos(a)) for a in np.radians([35, 125, 215, 305])], .0058, BAJA, .006)
    pipa([(-.122, *p[1:], .0135), (-.130, p[1] + .012, p[2], .0135), (-.130, p[1] + .040, p[2] - .001, .0130)], TITAN, 10, 'pompa'); selang([(-.130, p[1] + .036, p[2] - .001), (-.126, p[1] + .085, p[2] - .003), (-.095, p[1] + .115, p[2] + .015), (-.060, p[1] + .12, p[2] + .06)], .0125, KARET, 9, 3); putar((-.130, p[1] + .040, p[2] - .001), (0, 1, 0), [(0, .0150), (.009, .0150)], BAJA, 12, 'klem')
    selang([(-.112, *b(676, 588, .11)[1:]), (-.112, *b(700, 580, .11)[1:]), (-.108, *b(724, 581, .1)[1:]), (-.100, *b(743, 592, .1)[1:]), (-.080, *b(742, 606, .08)[1:]), (-.05, *b(728, 610, .05)[1:])], .0120, KARET, 9, 3)
    # kick starter: up from its shaft, bent forward at the top
    K = b(541, 612, .13); putar((-.100, *K[1:]), (-1, 0, 0), [(0, .017), (.026, .017), (.032, .022), (.044, .022), (.048, .016), (.048, 1e-9)], RANGKA, 12, 'engkol'); E = kurva([(-.140, *b(542, 612, .14)[1:]), (-.140, *b(541, 575, .14)[1:]), (-.140, *b(545, 520, .14)[1:]), (-.141, *b(549, 474, .14)[1:])], 2); pipa(np.column_stack([E, np.interp(np.arange(len(E)), [0, 6], [.0085, .0065])]), RANGKA, 7, 'engkol'); pipa([(-.141, *b(549, 474, .14)[1:], .0065), (-.143, *b(552, 465, .14)[1:], .0070), (-.146, *b(570, 456, .145)[1:], .0070), (-.150, *b(591, 445, .15)[1:], .0070), (-.150, *b(592, 444, .15)[1:], .0050)], RANGKA, 7, 'engkol')
    # left: round generator cover, black sprocket cover with its leg shield
    c = np.array([.305, .041]); P = bulat([k(u, v, .1)[:0:-1] for u, v in ((470, 622), (488, 590), (530, 570), (562, 565), (574, 590), (578, 640), (566, 672), (530, 676), (490, 662))], .016, 3); lempeng(P, .084, .102, TITAN, .006, 'tutup_mesin', False); baut([(.1025, y_, z_) for z_, y_ in ciut(P, .007)[::4]], .0058, BAJA, .005); putar((.100, *c), (1, 0, 0), [(0, .076), (.012, .0745), (.020, .069), (.023, .054), (.0205, .051), (.0205, .030), (.024, .027), (.0245, 1e-9)], TITAN, 30, 'magnet'); lempeng([(c[1] - .012, c[0] + .0008), (c[1] + .012, c[0] + .0008), (c[1] + .012, c[0] - .0008), (c[1] - .012, c[0] - .0008)], .1240, .1250, HITAM, .0003, 'magnet', False)
    lempeng(bulat([k(u, v, .1)[:0:-1] for u, v in ((580, 580), (600, 568), (626, 575), (632, 640), (622, 690), (590, 690), (578, 650))], .014, 3), .080, .106, MESIN, .008, 'tutup_gir', False); baut([(.107, *k(u, v, .1)[1:]) for u, v in ((597, 578), (585, 678))], .006)
    # cylinder and head along the axis d: h along it, f across
    A, B = np.array(b(655, 575, 0)[1:]), np.array(b(785, 512, 0)[1:]); e = (B - A) / np.linalg.norm(B - A); a = np.degrees(np.arctan2(e[1], e[0])); d = lambda h, f=0, x=0: (x, A[0] + h * e[0] - f * e[1], A[1] + h * e[1] + f * e[0])
    kotak(d(.045), (.124, .11, .110), a, BLOK, .008, 'silinder'); [kotak(d(.030 + i * .016), (.134, .0045, .120), a, BLOK, .001, 'sirip') for i in range(4)]; kotak(d(.095), (.142, .012, .124), a, ALU, .003, 'silinder'); kotak(d(.135), (.136, .068, .118), a, BLOK, .008, 'kepala_silinder'); kotak(d(.180), (.144, .024, .126), a, ALU, .005, 'kepala_silinder'); kotak(d(.205), (.120, .034, .104), a, BLOK, .010, 'tutup_klep')
    baut([(s * .069, *d(.095, f)[1:]) for s in (1, -1) for f in (-.045, .045)] + [(s * .073, *d(.180, f)[1:]) for s in (1, -1) for f in (-.045, .045)], .0068, BAJA, .006); putar(d(.140, 0, .066), (1, 0, 0), [(0, .024), (.008, .023), (.011, .016), (.011, 1e-9)], ALU, 14); pipa([d(.150, -.01, -.066) + (.007,), d(.150, -.01, -.088) + (.007,)], PERAK, 6); selang([d(.150, -.01, -.088), (-.092, *d(.13, -.08)[1:]), (-.050, *d(.14, -.13)[1:])], .0045, KARET)
    # carburettor above the crankcase, its hose to the air box
    C_ = np.array(b(640, 535, 0)); putar(C_ + [0, 0, -.01], (0, -.15, 1), [(-.05, .024), (-.01, .024), (-.006, .029), (.030, .029), (.034, .020), (.075, .020)], KARET, 14, 'karburator'); kotak(C_ + [0, -.036, .0], (.050, .045, .045), 0, PERAK, .008, 'karburator'); putar(C_ + [0, .01, .0], (0, 1, .1), [(0, .022), (.030, .022), (.036, .016), (.036, 1e-9)], MESIN, 14, 'karburator')
    # radiator ahead of the head, leaning; frame, tubes across, core drawn in the picture
    T0, T1 = np.array(b(845, 440, .09)[1:]), np.array(b(822, 534, .08)[1:]); q = (T0 - T1) / np.linalg.norm(T0 - T1); n = np.array([-q[1], q[0]]); n *= np.sign(n[1]); w = .092; R = lambda t, x, e: (x, *(T1 + (T0 - T1) * t + n * e)); a = np.degrees(np.arctan2(q[1], q[0])); g = (T0 + T1) / 2; h = np.linalg.norm(T0 - T1)
    kotak((0, *(g - n * .014)), (w * 2, h, .026), a, MESIN, .004, 'radiator'); [kotak((s * (w + .006), *(g - n * .014)), (.018, h + .010, .034), a, RANGKA, .004, 'radiator') for s in (1, -1)]; [kotak((0, *(T1 + (T0 - T1) * t - n * .010)), (w * 2 + .02, .014, .034), a, RANGKA, .003, 'radiator') for t in (.0, 1.)]; U, V_ = X.KISI[:2], X.KISI[2:]
    G = [R(t, x, .0005) for t in (.05, .95) for x in (-w, w)]; X._isi('kisi_radiator', G, [[0, 1, 2], [1, 3, 2]], (.10, .10, .105, .5, .4), [(U[0], V_[1]), (V_[0], V_[1]), (U[0], U[1]), (V_[0], U[1])]); p = out[-1]; t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ np.array([0, *n]) < 0; p['F'][c] = p['F'][c][:, ::-1]
    for i in range(9): kotak((0, *(T1 + (T0 - T1) * (.10 + i * .10) + n * .004)), (w * 2, .0045, .008), a, RANGKA, .001, 'radiator')
    dua(bulat(sis([(787, 497, .006), (842, 446, .006), (848, 448), (816, 530), (786, 520, .008)], .09), .006, 2), .070, .094, PLASTIK, .005, 'tutup_radiator'); selang([(.06, *b(830, 470, .06)[1:]), (.058, *b(800, 505, .06)[1:]), (.05, *b(775, 520, .05)[1:])], .012, KARET, 8, 3)

# ---------- exhaust ----------
def knalpot():
    P = kurva([(-.012, *b(748, 566, .01)[1:]), (-.020, *b(768, 578, .02)[1:]), (-.030, *b(782, 606, .03)[1:]), (-.036, *b(778, 640, .04)[1:]), (-.040, *b(757, 672, .04)[1:]), (-.046, *b(722, 698, .05)[1:]), (-.054, *b(680, 707, .06)[1:]), (-.062, *b(600, 710, .07)[1:]), (-.072, *b(540, 703, .08)[1:]), (-.090, *b(495, 688, .09)[1:]), (-.116, *b(440, 662, .12)[1:]), (-.136, *b(390, 636, .14)[1:]), (-.146, *b(362, 621, .146)[1:])], 3)
    P = P + np.array([0, .004, 0]) * (P[:, 2:3] < .2); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 26, 29, 33, 36], [.0160, .0165, .0205, .0235, .0245])]), (.045, .042, .042, .46, .55), 12, 'pipa_kepala'); putar(P[0], P[1] - P[0], [(0, .027), (.008, .027), (.008, .016)], BAJA, 10); putar(P[27], P[28] - P[27], [(0, .0200), (.001, .0225), (.012, .0225), (.013, .0200)], BAJA, 12, 'klem')
    A, B = np.array(b(345, 611, .148)), np.array(b(146, 511, .186)); A[0] *= -1; B[0] *= -1; d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u = u * -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1]); O = lambda t, w, h, n=26: [A + d * t + u * p + v * q for p, q in cincin(w, h, n, 2.05)]
    kulit([O(-.022, .026, .026), O(-.014, .038, .040), O(-.002, .0425, .0455)], RANGKA, 'knalpot'); kulit([O(-.002, .0435, .0465), O(.010, .0435, .0465)], BAJA, 'knalpot'); kulit([O(.009, .0425, .0455), O(l - .010, .0425, .0455)], CHROM, 'knalpot'); kulit([O(l - .012, .0440, .0470), O(l + .003, .0440, .0470), O(l + .008, .040, .043), O(l + .004, .030, .033)], CHROM, 'ujung_knalpot'); q = B + v * .010; putar(q, d, [(0, .0165), (.036, .0165), (.036, .0135), (.006, .0130), (.006, 1e-9)], CHROM, 18, 'ujung_knalpot')
    # the long bracket with a slot that ties the front of the silencer to the frame
    i0 = len(out); S.panel(sis([(352, 588, .008), (366, 584, .008), (400, 598), (436, 620, .010), (437, 632, .010), (424, 634, .008), (372, 606), (356, 602, .008)], .15), lambda Q: np.interp(Q[:, 0], [-.45, -.28], [.168, .128]), RANGKA, .006, [sis([(366, 591, .003), (398, 605), (424, 621, .004), (420, 626, .004), (372, 599)], .15)], b=.002, h=.03, r=.003, nama='gantungan_knalpot', sisi=(-1,), belakang=RANGKA); baut([(-.168, *b(368, 593, .16)[1:])], .006, ALU)

# ---------- picture ----------
MERAH_, KUNING_, HITAM_, PUTIH_ = (204, 22, 14), (250, 176, 18), (20, 20, 22), (240, 240, 238)
def gambar(n=1024):
    k_ = 3; im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0)); W, H = n * k_, n * k_ // 2; q = lambda p: ((p[0] - Z0) / (Z1 - Z0) * W, (Y1 - p[1]) / (Y1 - Y0) * H)
    # our own livery: red that runs into amber at the foot of the wing and at the front of the tail, a black arrow with a white edge in each, no words
    zz, yy = np.meshgrid(np.linspace(Z0, Z1, W // 4), np.linspace(Y1, Y0, H // 4)); hal = lambda a, c, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (c - a), 0, 1)); t = np.maximum(hal(.545, .475, yy + .16 * (zz - .15)) * (zz > -.10) * (zz < .45), hal(-.400, -.300, zz + .25 * (yy - .58)) * (zz < -.12) * (yy > .5)); t = np.where((yy < .345) & (zz > -.12) & (zz < .4), 1, t)[..., None]
    L = Image.fromarray((np.array(MERAH_) * (1 - t) + np.array(KUNING_) * t).astype(np.uint8)).resize((W, H), Image.BILINEAR); d = ImageDraw.Draw(L); A = lambda P, c: d.polygon([q(p) for p in P], fill=c); G = lambda P, c, w: d.line([q(p) for p in P], fill=c, width=int(w * W / (Z1 - Z0)), joint='curve')
    A([(-.660, .738), (-.500, .672), (-.310, .632), (-.365, .607), (-.265, .572), (-.330, .515), (-.400, .515), (-.470, .605), (-.570, .682)], HITAM_); G([(-.700, .762), (-.505, .686), (-.275, .637)], PUTIH_, .0055); A([(-.560, .655), (-.440, .600), (-.355, .515), (-.385, .515), (-.460, .585)], MERAH_); G([(-.455, .625), (-.370, .583), (-.300, .515)], PUTIH_, .0045)  # tail
    A([(.140, .425), (.220, .470), (.292, .575), (.345, .612), (.390, .620), (.390, .596), (.350, .582), (.312, .545), (.248, .450), (.190, .405)], HITAM_); G([(.200, .394), (.262, .440), (.326, .533), (.392, .574)], PUTIH_, .0055)  # wing
    A([(.0, .240), (.110, .262), (.160, .312), (.186, .300), (.150, .240), (.250, .165), (.200, .165), (.090, .215)], HITAM_); G([(.198, .292), (.166, .240), (.262, .172)], PUTIH_, .0045); A([(.035, .222), (.095, .207), (.150, .165), (.10, .165)], MERAH_)  # belly
    im.paste(L.resize((n, n // 2), Image.LANCZOS), (0, n // 2))
    # tail lamp: facets, two bulbs, a dark seam
    g = np.random.default_rng(125); u, v, w, h = (int(a * n) for a in EKOR); L = Image.new('RGB', (w * k_, h * k_), (150, 150, 150)); d = ImageDraw.Draw(L)
    for i in range(12):
        for j_ in range(5): x0, y0 = i / 12 * w * k_, j_ / 5 * h * k_; c = int(g.uniform(120, 185)); d.polygon([(x0, y0), (x0 + w * k_ / 12, y0 + 8), (x0 + w * k_ / 12, y0 + h * k_ / 5), (x0, y0 + h * k_ / 5 - 8)], fill=(c, c, c))
    for x in (.33, .67): d.ellipse((x * w * k_ - 46, .52 * h * k_ - 40, x * w * k_ + 46, .52 * h * k_ + 40), fill=(250, 250, 250))
    im.paste(L.filter(ImageFilter.GaussianBlur(5)).resize((w, h), Image.LANCZOS), (u, v))
    # dials: deep blue faces, white marks and hands
    u, v, w, h = (int(a * n) for a in LAYAR); s = 4; W, H = w * s, h * s; L = Image.new('RGB', (W, H), (58, 58, 60)); d = ImageDraw.Draw(L); m = W / .176
    def bundar(x, y, r, dari, ke, n_, jarum, merah):
        x, y, r = W / 2 + x * m, H / 2 - y * m, r * m; d.ellipse((x - r * 1.1, y - r * 1.1, x + r * 1.1, y + r * 1.1), fill=(10, 10, 12)); d.ellipse((x - r, y - r, x + r, y + r), fill=(22, 26, 104)); T = lambda a, f: (x + r * f * np.sin(np.radians(a)), y - r * f * np.cos(np.radians(a)))
        for i in range(n_ + 1): a = dari + (ke - dari) * i / n_; d.line([T(a, .95), T(a, .74 if i % 2 == 0 else .84)], fill=(228, 40, 26) if i / n_ in merah else (238, 238, 240), width=6 if i % 2 == 0 else 4)
        a = dari + (ke - dari) * jarum; d.ellipse((x - r * .17, y - r * .17, x + r * .17, y + r * .17), fill=(16, 16, 20)); d.line([T(a + 180, .15), T(a, .78)], fill=(250, 250, 250), width=7)
    x, y, r = DIAL[0]; bundar(x, y, r, -130, 130, 16, .02, ()); d.rectangle((W / 2 + (x - .014) * m, H / 2 - (y - .016) * m, W / 2 + (x + .014) * m, H / 2 - (y - .024) * m), fill=(16, 16, 18)); [d.rectangle((W / 2 + (x - .012 + i * .0052) * m, H / 2 - (y - .0175) * m, W / 2 + (x - .0095 + i * .0052) * m, H / 2 - (y - .0225) * m), fill=(200, 200, 200)) for i in range(5)]; bundar(*DIAL[1], -50, 50, 4, .55, (0,)); bundar(*DIAL[2], -50, 50, 4, .30, (1.,))
    for x, y, c in ((-.050, .034, (90, 60, 20)), (-.058, .018, (40, 70, 140)), (-.060, .002, (90, 60, 20)), (-.058, -.014, (110, 30, 24)), (-.041, .006, (40, 170, 90)), (.004, .040, (60, 130, 60))): d.ellipse((W / 2 + (x - .0042) * m, H / 2 - (y + .0042) * m, W / 2 + (x + .0042) * m, H / 2 - (y - .0042) * m), fill=c)
    im.paste(L.resize((w, h), Image.LANCZOS), (u, v)); return J.aus_gambar(im)

# ---------- together ----------
def bangun():
    m = Motor('mxking'); roda(AD, .038, .026, 'roda_depan', 20); roda(AB, .044, .031, 'roda_belakang', 30); rem(); garpu(); topeng(); jam(); stang(m); sayap(); badan(); perut(); ekor(); jok(); rangka(); mesin(); knalpot()
def polos(q, p, rata):  # light paint without the cloudy patch, which makes it look like raw zinc: dust and rubbed edges at the corners stay
    G = np.asarray(p['mat'], float).reshape(-1, len(p['mat']) if isinstance(p['mat'], tuple) else 5)[0]
    if G[0] > .3 and G[4] < .6: q['UV'] = np.tile(np.array(X.PUTIH) * .5, (len(q['V']), 1)); q['C'][:, :3] = q['C'][:, :3] * rata['terang' if G[4] > .5 else 'umum']
    return q
def simpan():
    KEL = {}; rata = {k_: ((q ** 2.2).mean((0, 1)) @ [.3, .6, .1]) for k_, q in tambal().items()}; L = None  # panels with a drawing are smoothed together, every other part by itself
    for i, p in enumerate(out): KEL.setdefault(p['name'] if p['name'] in BERGAMBAR | BUTA else i, []).append(p)
    for kk, P in KEL.items():
        V, UV, C_, RM, WH, F = [], [], [], [], [], []; n = 0
        for p in P: j = len(p['V']); G = np.tile(p['mat'], (j, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(np.array(p['UV']) * (1 if p['name'] in BERGAMBAR else .5)); C_.append(np.column_stack([G[:, :3], np.ones(j)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (j, 1))); F.append(np.array(p['F']) + n); n += j  # the picture of tools/xsr.py fills the first quarter
        V, UV, C_, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C_, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; q = X.halus(dict(V=V, UV=UV, C=C_, RM=RM, WH=WH, F=F)); p = P[0]
        if isinstance(kk, int) and np.allclose(p['UV'], X.PUTIH): q = polos(Z.ausi(q, p, kk, rata), p, rata)
        elif p['name'] == 'spatbor': a = np.clip((.02 + .20 * np.clip((.56 - q['V'][:, 1]) / .20, 0, 1)) * (1 + .5 * awan(q['V'], 41, 22)), 0, .40)[:, None]; q['C'][:, :3] = q['C'][:, :3] * (1 - a) + np.array([.45, 2.2, 2.4]) * a * .4  # dust on the ears
        elif p['name'].startswith('roda'): q['C'][:, :3] = q['C'][:, :3] * 1.75 + [.006, .004, .001]  # the tread, made up for its darker picture
        L = kd.join(L, q) if L else q
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_sonic', [L], gambar(), size); print('p_sonic:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--potong' in sys.argv:  # the points of DUDUK.sonic.potong in modif.js: one on each loose part of the silencer, the corner farthest from all other parts
        N = ('knalpot', 'ujung_knalpot', 'gantungan_knalpot'); i = [j for j, p in enumerate(out) if p['name'] == 'gantungan_knalpot'][-1] + 1; bk = lambda j: out[j]['name'] in N or j == i; T = [p for j, p in enumerate(out) if bk(j)]; O = np.vstack([p['V'] for j, p in enumerate(out) if not bk(j)]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in T])
    if '--miring' in sys.argv:
        for y, j in sorted((min((v[1] / abs(v[0]) if abs(v[0]) > .05 else 9) for v in p['V']), p['name']) for p in out if p['roda'] is None)[:10]: print('  lean', round(float(np.arctan(y)), 3), j)
    if '--daftar' in sys.argv:
        for j in sorted({p['name'] for p in out}): print(f"  {j:18s}", sum(len(p['F']) for p in out if p['name'] == j))

if __name__ == '__main__': bangun(); simpan()
