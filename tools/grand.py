# Builds the "Grandia" (key grand), an Indonesian 97 cc underbone of 1991 to 1994 (jalan-desa/assets/models/p_grand.glb and .jpg), after photographs. Needs nothing outside the repository.
#
#   python -P tools/grand.py  and then  python -P tools/cat_motor.py grand        (--potong: the cut points for DUDUK.grand in modif.js, --miring: what touches the road first, --daftar: triangles per part)
#
# Only the grips with their switches come from another model, the game's own "MX King 150" (p_mxking.glb, CC BY 4.0, see CREDITS.md). All else is built here in metres (nose at +z, y = 0 at the
# road, +x the left side) with the building blocks of tools/xsr.py, tools/satria.py and tools/xmax.py. The cameras of four photographs (two of each side) were fitted together with the wheelbase
# (1.203 m) and the width of the handlebar (0.667 m) as known lengths; the corners and edges of the panels were solved from two or three of them. No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, xmax
from srgt import RATA
from xmax import lipat
from cat_motor import Motor
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, donor
from satria import muka, panel, lembar, derau, landai, _campur
_isi = X._isi

AD, AB = np.array([.273, .6015]), np.array([.279, -.6015])  # axles: y, z
CAT, MERAHC, HIJAUC = (.0115, .0115, .0125, .3, .25), (.50, .012, .030, .3, .25), (.004, .235, .185, .3, .25)  # the paint: black, and the two colours of the stripes. Nothing else has this pair of roughness and metalness, tools/cat/grand.json asks for it
PERISAI = (.70, .69, .645, .33, 0)  # the leg shield stays light under every colour
PLASTIK, RANGKA, KARET, JOK, HITAM, KILAP, BAN = (.018, .018, .019, .6, 0), (.014, .014, .015, .42, .2), (.013, .013, .013, .9, 0), (.017, .017, .0175, .5, 0), (.004, .004, .004, .9, 0), (.012, .012, .013, .16, 0), X.BAN
COR, COR2, ALU, BAJA, KROM, JARI = (.33, .335, .345, .40, .6), (.42, .425, .435, .34, .62), (.40, .40, .41, .36, .8), (.27, .27, .28, .42, .75), (.62, .62, .64, .13, .95), (.50, .50, .51, .3, .85)  # COR: the silver paint of engine, chain case, swing arm and fork feet
SENYAP = (.62, .62, .64, .131, .95)  # chrome too, but of the silencer: aus() finds it by its roughness
MERAH, AMBER, BENING, KACA, GAMBAR = (.40, .008, .008, .14, 0), (.62, .23, .035, .14, 0), (1., 1., 1., .08, 0), (.55, .57, .58, .12, .1), (1., 1., 1., .6, 0)
lebih = lambda P, d: np.array(P, float) + np.array(d, float)

# ---------- places in the picture (pixels): two treads on top, the painted panels and the leg shield from the side, lamp, silencer, dial, seat, one tile for all other parts ----------
NP, DASAR, SKALA, ZP, YP = 1024, .25, 446, -.99, 1.075  # picture size, brightness (linear) that means "no change", pixels per metre and upper left corner (z, y) of the chart of the paint
PETAK = dict(cat=(0, 216, 800, 632), lampu=(808, 216, 1024, 336), kenalpot=(808, 344, 1024, 440), jam=(808, 448, 1024, 556), putih=(808, 564, 1024, 632), jok=(0, 640, 400, 784), umum=(0, 792, 1024, 1024))
def petak(n, a, b, s): x0, y0, x1, y1 = PETAK[n]; return np.column_stack([np.clip(x0 + 4 + np.asarray(a) * s, x0 + 2, x1 - 2), np.clip(y0 + 4 + np.asarray(b) * s, y0 + 2, y1 - 2)]) / NP

# ---------- wheels: chrome rims with 36 crossed spokes, drum brakes ----------
def roda(ax, R, w, v0, nama, sudut, kiri, kanan):  # kiri, kanan: (x of the flange, its radius) on the left and on the right
    y, z = ax; i0 = len(out); k = 40; RP = .2235; H = R - RP; rw = .0215; n = 10
    ling = lambda L, m, uv=None: _isi(nama, [[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])], m, uv)
    for s in (1, -1): p = ling([(x * s, r) for x, r in ((rw - .001, RP - .002), (rw + .003, RP + .004), (w * .95, RP + H * .30), (w, RP + H * .52), (w * .95, RP + H * .74))], BAN); arahkan(p, y, z, 0)
    tap = [(a * w, RP + H * b) for a, b in ((-.95, .74), (-.62, .925), (0, 1), (.62, .925), (.95, .74))]; s_ = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]; s_ /= s_[-1]; V, F, U = [], [], []; m = len(tap); per = k // n
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / k; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, v0 + .003 + .094 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    p = _isi(nama, V, F, BAN, U); arahkan(p, y, z, 1)
    p = ling([(-rw, RP - .001), (-rw - .0005, RP + .001), (-rw - .0005, RP - .004), (-rw + .005, RP - .0085), (-.010, RP - .0125), (0, RP - .015), (.010, RP - .0125), (rw - .005, RP - .0085), (rw + .0005, RP - .004), (rw + .0005, RP + .001), (rw, RP - .001)], KROM); arahkan(p, y, z, -1)
    q = lambda x, r, a: np.array([x, y + r * np.sin(a), z + r * np.cos(a)]); c = lambda P, r_, u, v: [P + r_ * (u * np.cos(b) + v * np.sin(b)) for b in (0, 2.0944, 4.1888)]; T = [[0, 1, 3], [1, 4, 3], [1, 2, 4], [2, 5, 4], [2, 0, 5], [0, 3, 5]]
    for j, (x, r) in enumerate((kiri, kanan)):
        for i in range(18):
            a = np.radians(sudut + i * 20 + j * 10); s = 1 if i % 2 else -1; A, B = q(x + s * .002, r, a - s * np.radians(26 if r > .06 else 48)), q(np.sign(x) * .005, RP - .013, a + s * np.radians(4)); d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
            _isi('jari', np.array(c(A, .0016, u, v) + c(B, .0016, u, v)), T, JARI); _isi('jari', np.array(c(B - d * .013, .0030, u, v) + c(B, .0030, u, v)), T, BAJA)
    for p in out[i0:]: p['roda'] = ax
def tromol():
    i0 = len(out); putar((0, *AD), (1, 0, 0), [(-.040, .040), (-.036, .064), (-.030, .0665), (-.026, .0665), (-.024, .060), (.020, .060), (.022, .0730), (.030, .0730), (.034, .070), (.034, .060)], COR, 26, 'tromol')
    [putar((-.040 + .0004, *AD), (-1, 0, 0), [(-.002, .040), (.004, .036), (.010, .024), (.012, .018), (.012, 1e-9)], COR, 20, 'tromol')]; baut([(-.033, AD[0] + .057 * np.sin(a), AD[1] + .057 * np.cos(a)) for a in np.arange(6) * np.pi / 3], .004, BAJA, .003)
    for p in out[i0:]: p['roda'] = AD
    # brake plate of the front wheel on the left with its cam lever and the drive of the speedometer; both stand still
    putar((0, *AD), (1, 0, 0), [(.034, .0725), (.040, .0725), (.044, .069), (.047, .050), (.052, .046), (.055, .030), (.062, .024), (.064, 1e-9)], COR, 28, 'piring_rem'); lempeng(bulat([(.632, .330), (.650, .324), (.664, .262), (.656, .255), (.646, .262), (.640, .300)], .006), .056, .062, BAJA, .002, 'piring_rem'); baut([(.062, .321, .641)], .008); lempeng(bulat([(.530, .285), (.532, .250), (.575, .245), (.575, .298)], .008), .042, .056, COR, .003, 'piring_rem')
    [kulit([[(x, AD[0] + r * np.sin(a + b), AD[1] + r * np.cos(a + b)) for r, b in ((.052, -.05), (.069, -.035), (.069, .035), (.052, .05))] for x in (.043, .0485)], COR, 'piring_rem') for a in np.radians([20, 75, 130, 235, 290, 340])]
    i0 = len(out); putar((0, *AB), (1, 0, 0), [(-.036, .064), (-.036, .0760), (-.028, .0760), (-.026, .070), (.022, .066), (.024, .072), (.030, .072), (.032, .050), (.046, .046), (.048, 1e-9)], COR, 26, 'tromol')
    for p in out[i0:]: p['roda'] = AB
    putar((0, *AB), (-1, 0, 0), [(.036, .0755), (.042, .0755), (.046, .072), (.049, .052), (.055, .047), (.058, .030), (.070, .024), (.072, 1e-9)], COR, 28, 'piring_rem'); lempeng(bulat([(-.572, .222), (-.556, .226), (-.560, .160), (-.572, .156), (-.580, .166)], .005), -.062, -.068, BAJA, .002, 'piring_rem'); pipa([(-.066, .166, -.569, .0032), (-.090, .168, -.35, .0032), (-.100, .185, -.10, .0032)], BAJA, 5, 'batang_rem')
    [kulit([[(x, AB[0] + r * np.sin(a + b), AB[1] + r * np.cos(a + b)) for r, b in ((.053, -.05), (.071, -.035), (.071, .035), (.053, .05))] for x in (-.045, -.051)], COR, 'piring_rem') for a in np.radians([15, 60, 110, 160, 200, 315])]

# ---------- fork with its covers, front mudguard ----------
GZ = lambda yy: .573 - .46 * (yy - AD[0])
def garpu():
    for s in (1, -1):
        L = lambda yy, r: (s * .079, yy, GZ(yy), r); pipa([L(.215, .010), L(.222, .0150), L(.29, .0168), L(.44, .0168), L(.452, .0185), L(.462, .0185), L(.466, .0150), L(.50, .0140)], COR, 12, 'kaki_garpu'); lempeng(bulat([(GZ(.31), .312), (.606, .305), (.622, .285), (.620, .258), (.600, .250), (GZ(.24), .242)], .008), s * .066, s * .092, COR, .004, 'kaki_garpu')
        putar((s * .091, *AD), (s, 0, 0), [(0, .0145), (.004, .0145), (.004, .0105), (.011, .0098), (.011, 1e-9)], BAJA, 6, 'mur')
        # the cover: a box with broken corners that widens towards the top, reflector on its outer side
        S = [[(s * .080 + x, yy - .46 * z, GZ(yy) + z) for x, z in bulat([(-w, -d), (w, -d), (w, d), (-w, d)], .008, 3)] for yy, w, d in ((.462, .0215, .0225), (.470, .0230, .0245), (.56, .0240, .0275), (.655, .0225, .0300), (.672, .0195, .0280))]; kulit(S, CAT, 'tutup_garpu')
        R = [(GZ(yy) + z, yy - .46 * z) for yy, z in ((.516, -.0125), (.516, .0125), (.578, .0125), (.578, -.0125))]; lempeng(bulat([(a, b) for a, b in R], .004), s * .1015, s * .1060, PLASTIK, .001, 'reflektor'); lempeng(ciut(bulat(R, .004), .0022), s * .1055, s * .1085, AMBER, .0012, 'reflektor'); baut([(s * .1025, .607, GZ(.607))], .006, BAJA, .003)
    pipa([(-.088, *AD, .0075), (.088, *AD, .0075)], BAJA, 8, 'as'); pipa([(0, .93, .265, .020), (0, .66, .385, .022)], RANGKA, 10, 'kepala'); kotak((0, .655, .392), (.190, .026, .055), 24, RANGKA, .006, 'segitiga')
    # mudguard: rows round the axle (degrees from the front, radius of the ridge, radius of the lip, half width)
    T = np.array([(62.6, .348, .3445, .008), (64.5, .354, .336, .024), (68, .3595, .325, .037), (74, .365, .316, .048), (83, .376, .310, .055), (92, .389, .308, .0585), (100, .403, .306, .060), (106, .415, .300, .060), (110, .425, .284, .060), (115, .432, .262, .060), (121, .425, .262, .060), (127, .398, .277, .0595), (133, .366, .289, .059), (141, .341, .289, .058), (152, .332, .287, .056), (163, .333, .290, .054), (173, .341, .306, .051), (181, .357, .335, .046), (185.5, .369, .363, .038)]); R = []
    for a, r, l, w in T:
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); h = r - l; e = [(w, h), (w * .985, h * .55), (w * .93, h * .22 + .003), (w * .80, h * .09 + .001), (w * .42, h * .015), (0, 0)]; e = e + [(-x, q) for x, q in e[-2::-1]]; e += [(x * .94, q - .000 + .004) for x, q in e[::-1]]; R.append([(x, AD[0] + (r - q) * s, AD[1] + (r - q) * c) for x, q in e])
    kulit(R, CAT, 'spatbor'); lembar([[(x, AD[0] + r * np.sin(np.radians(a)), AD[1] + r * np.cos(np.radians(a))) for x in (-w, 0, w)] for a, r, w in ((172, .347, .045), (181, .3625, .044), (187.5, .379, .034))], PLASTIK, .003, 'karet_spatbor', luar=(0, .27, .5))
    f = lambda a, r, x: (x, AD[0] + r * np.sin(np.radians(a)), AD[1] + r * np.cos(np.radians(a)))
    for s in (1, -1): pipa([(*f(a, r, s * x), .0022) for a, r, x in ((67, .349, .035), (76, .352, .0495), (88, .366, .0565), (100, .384, .0600), (107, .392, .0600))], CAT, 5, 'lipatan')  # the pressed crease along the side

# ---------- handlebar cover, lamp, indicators, dial ----------
def kepala(m):
    P = dict(R0=(0, 1.058, .238), R1=(.087, 1.046, .245), C0=(0, 1.056, .302), C1=(.091, 1.037, .288), U0=(0, 1.031, .354), U1=(.0905, 1.014, .3225), W1=(.122, 1.013, .226), Wf=(.112, .993, .306), O1=(.226, 1.004, .205), O2=(.212, .991, .252), O3=(.193, .941, .259), O4=(.187, .932, .198), I3=(.096, .934, .318), B1=(.0700, .922, .345), B0=(0, .917, .366), b1=(.070, .918, .215), b0=(0, .916, .215))
    lipat(P, ['R0 R1 C1 C0', 'C0 C1 U1 U0', 'R1 W1 Wf U1 C1', 'W1 O1 O2 Wf', 'Wf O2 O3 I3', 'O1 O4 O3 O2', 'I3 O3 O4 b1 B1', 'U1 Wf I3 B1', 'B0 B1 b1 b0'], CAT, (0, .98, .22), utuh=True, b=.0035, tebal=.004, lembut=24, nama='batok')
    D = dict(P); D.update(d1=(.081, 1.046, .216), d0=(0, 1.056, .213), d2=(.090, 1.000, .171), d3=(0, 1.002, .168), e1=(.116, .994, .172), e2=(.216, .986, .168), f2=(.184, .934, .163), f1=(.052, .921, .158), f0=(0, .921, .158)); lipat({k: D[k] for k in 'R0 R1 W1 O1 O4 b1 b0 d0 d1 d2 d3 e1 e2 f0 f1 f2'.split()}, ['R0 R1 d1 d0', 'd0 d1 d2 d3', 'R1 W1 e1 d2 d1', 'W1 O1 e2 e1', 'd3 d2 f1 f0', 'd2 e1 e2 f2 f1', 'O1 O4 f2 e2', 'O4 b1 f1 f2', 'b1 b0 f0 f1'], PLASTIK, (0, .97, .225), utuh=True, b=.003, tebal=.003, lembut=20, nama='dasbor')
    # headlamp: a rim and a lens with rounded corners that bulges forward; its flutes and the reflector are in the picture
    def lensa(k, d, n=7):  # rows from top to bottom
        R = []
        for v in np.linspace(-1, 1, n):
            yy = .9745 - v * .0405 * k; w = np.interp(v, [-1, 1], [.0815, .0665]) * k; w -= .010 * max(0, abs(v) - .62) / .38; ze = np.interp(v, [-1, 1], [.3345, .3525]); zt = np.interp(v, [-1, -.4, .4, 1], [.3480, .3640, .3690, .3660]); R.append([(w * u, yy + .0045 * (1 - u * u) * -v * (v < 0) * 2, ze + (zt - ze) * (1 - abs(u) ** 2.4) + d) for u in np.linspace(-1, 1, 11)])
        return np.array(R)
    lembar(lensa(1.06, -.0035), KILAP, .006, 'rim_lampu', luar=(0, .975, .20)); L = lensa(.985, .0012, 9); p = lembar(L, BENING, .003, 'lampu', luar=(0, .975, .20)); p['UV'][:] = petak('lampu', p['V'][:, 0] + .085, 1.024 - p['V'][:, 1], 1100)
    # indicators in the wings: amber outside, clear towards the lamp, in a black frame
    for s in (1, -1):
        q = {k: np.array(P[k]) for k in ('Wf', 'O2', 'O3', 'I3')}; n = np.cross(q['O2'] - q['Wf'], q['I3'] - q['Wf']); n = n / np.linalg.norm(n); n = n * np.sign(n[2]); T = lambda u, v, h: (((q['Wf'] * (1 - u) + q['O2'] * u) * (1 - v) + (q['I3'] * (1 - u) + q['O3'] * u) * v) + n * h) * [s, 1, 1]
        def kaca(U, mat, h0, h1, k=.0): kulit([[T(a, b, h0) for a, b in U], [T(a, b, h1 - .0015) for a, b in U], [T(a, b, h1) for a, b in ciut(U, .035)]], mat, 'sein')
        kaca(bulat([(.05, .10), (.95, .10), (.97, .90), (.10, .90)], .10, 3), KILAP, -.003, .0025); kaca(bulat([(.40, .17), (.905, .17, .07), (.925, .83, .07), (.47, .83)], .012, 3), AMBER, .001, .0050); kaca(bulat([(.10, .19, .10), (.385, .17), (.455, .83), (.16, .83, .10)], .012, 3), KACA, .001, .0046)
    # dial: the face lies in the picture, under a flat hood
    o = np.array([0, 1.0270, .1925]); v = np.array([0, .054, .045]); v /= np.linalg.norm(v); n = np.array([0, v[2], -v[1]]); T = lambda x, t, h: o + [-x, 0, 0] + v * t + n * h; B = bulat([(-.079, -.0265), (.079, -.0265), (.071, .0255), (-.071, .0255)], .010, 3); kulit([[T(a, b, h) for a, b in ciut(B, d)] for h, d in ((-.004, 0), (.0062, 0), (.0072, .0022), (.0030, .0040))], KILAP, 'jam')
    C = ciut(B, .0035); p = _isi('jam', [T(a, b, .0044) for a, b in C], X.telinga(C), GAMBAR, petak('jam', [.079 + a for a, b in C], [.0265 - b for a, b in C], 1290)); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    # key column below the dial, bolts of the cover
    kulit([[(x, yy, z) for x, z in bulat([(-w, a), (w, a), (w * .9, b), (-w * .9, b)], .014, 3)] for yy, w, a, b in ((.925, .050, .150, .250), (.900, .046, .160, .262), (.855, .043, .183, .280), (.838, .038, .195, .280))], PLASTIK, 'kolom'); putar((-.018, .895, .162), (0, .42, -1), [(-.006, .0150), (.004, .0145), (.006, .0125), (.006, .009), (.0035, .0085), (.0035, 1e-9)], BAJA, 14, 'kunci'); kotak((-.018, .8965, .1575), (.0025, .012, .003), -20, HITAM, .0005, 'kunci')
    K = lambda *a: np.isin(m.komp, a) & m.ada
    for s, k in ((-1, 27), (1, 28)):  # the grip of the donor, its end brought to the end of the handlebar, swept back and up a little
        Q = m.V[m.F[K(k)]].reshape(-1, 3); e = Q[np.abs(Q[:, 0]) > np.abs(Q[:, 0]).max() - .01].mean(0); a, b = np.radians(4) * s, np.radians(9) * s
        def geser(V, e=e, s=s, a=a, b=b): d = (V - e) * [.90, .94, .94]; x, z = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a); return np.column_stack([s * .326 + x * np.cos(b) - d[:, 1] * np.sin(b), .990 + d[:, 1] * np.cos(b) + x * np.sin(b), .150 + z]) - V
        donor(m, K(k), geser, nama='gagang', mat=KARET); putar((s * .323, .9895, .150), (s, .14, -.18), [(0, .0158), (.009, .0158), (.012, .0125), (.012, 1e-9)], KARET, 12, 'gagang'); kotak((s * .2150, .9715, .1475), (.018, .013, .009), 0, (.45, .02, .015, .4, 0), .002, 'saklar')
        if s < 0: Lv = kurva([(-.196, .955, .222), (-.222, .950, .234), (-.262, .950, .232), (-.300, .955, .222), (-.322, .959, .214)], 3); pipa(np.column_stack([Lv, np.interp(np.arange(len(Lv)), [0, 3, 11, 12], [.0075, .0062, .0052, .0082])]), ALU, 7, 'tuas')  # only a front brake lever: the clutch works by itself
        # mirror: bent stem, shell and glass
        c = np.array([s * .300, 1.180, .168]); n = np.array([-s * .20, .02, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u = u * np.sign(u[0] * s); v = np.cross(n, u); v = v * np.sign(v[1]); O = lambda w, h, d: [c + u * a[0] + v * (a[1] * (1 + .16 * a[0] / w) + .10 * a[0]) + n * d for a in cincin(w, h, 20, 2.45)]
        putar((s * .176, 1.004, .212), (0, 1, 0), [(0, .0125), (.016, .0115), (.018, .0085), (.026, .0085), (.028, .0055)], PLASTIK, 10, 'spion'); selang([(s * .176, 1.026, .212), (s * .178, 1.062, .210), (s * .200, 1.100, .203), (s * .250, 1.150, .190), c - u * .030 - n * .014 - v * .012], .0048, RANGKA, 7, 3); kulit([O(.018, .010, -.034), O(.040, .024, -.029), O(.056, .034, -.017), O(.0605, .0375, -.003), O(.0605, .0375, .001), O(.0580, .0352, .0035)], PLASTIK, 'spion'); kulit([O(.0565, .0338, .0), O(.0560, .0334, .0040)], (.50, .55, .60, .05, 1), 'cermin')
    selang([(-.185, .945, .215), (-.10, .900, .285), (-.050, .80, .335), (-.030, .72, .37)], .0040, KARET, 5); selang([(.185, .945, .205), (.10, .890, .270), (.045, .80, .33), (.030, .72, .37)], .0045, KARET, 5); selang([(.030, .60, .345), (.055, .48, .372), (.075, .36, .430), (.070, .310, .520), (.058, .285, .535)], .0036, KARET, 5); selang([(.045, .60, .335), (.070, .47, .355), (.088, .37, .42), (.075, .335, .56), (.058, .325, .625)], .0036, KARET, 5)

# ---------- leg shield, front cover, step strip ----------
DEPAN_Z = garis([(.875, .270), (.85, .289), (.80, .315), (.75, .339), (.70, .358), (.65, .361), (.60, .350), (.55, .331), (.50, .311), (.45, .292), (.40, .272), (.35, .251), (.30, .229), (.25, .206), (.20, .182), (.165, .163)])  # the foremost line of the shield
RUSUK_X = garis([(.875, .098), (.86, .122), (.84, .140), (.80, .153), (.75, .158), (.65, .162), (.55, .164), (.45, .160), (.35, .150), (.25, .131), (.20, .117), (.165, .104)]); RUSUK_M = garis([(.875, .014), (.86, .022), (.80, .040), (.70, .049), (.60, .050), (.40, .048), (.25, .043), (.20, .034), (.165, .008)])  # the ridge: its x and how far it lies behind the foremost line
DALAM_X = garis([(.875, .052), (.70, .056), (.60, .064), (.50, .074), (.40, .080), (.30, .083), (.20, .087), (.165, .092)])
TIRAI = muka([(.255, .875, .096), (.225, .87, .060), (.262, .84, .138), (.273, .80, .152), (.215, .80, .050), (.245, .80, .108), (.306, .70, .161), (.213, .70, .052), (.255, .70, .118), (.300, .60, .164), (.196, .60, .057), (.250, .60, .128), (.262, .50, .162), (.092, .50, .066), (.180, .50, .126), (.05, .47, .076), (.003, .47, .080), (.224, .40, .156), (.140, .40, .134), (.050, .40, .112), (-.06, .41, .098), (-.108, .37, .097), (0, .365, .106), (.090, .33, .130), (.181, .30, .143), (.090, .26, .112), (.140, .23, .118), (.148, .20, .117), (.155, .165, .104), (.120, .43, .124)])
def perisai():
    ys = np.array([.875, .866, .850, .825, .79, .74, .69, .64, .59, .53, .47, .41, .35, .29, .24, .20, .178, .165]); R = []
    for i, y in enumerate(ys):
        zf, xr, m, xd = DEPAN_Z(y), RUSUK_X(y), RUSUK_M(y), DALAM_X(y); a = np.array([(xd, zf - .010), (xd + .010, zf - .002), (xd + .4 * (xr - xd), zf + .000), (xd + .72 * (xr - xd), zf - .006 - .15 * m), (xr - .006, zf - .52 * m), (xr, zf - m)]); R.append([(x, y - .004 * k / 5 * (i < 2), z) for k, (x, z) in enumerate(a)])
    R = np.array(R)
    for s in (1, -1): lembar(R * [s, 1, 1], PERISAI, .0035, 'perisai', tuple(q * .8 for q in PERISAI[:3]) + PERISAI[3:], luar=(0, .55, .05))
    W = [(DEPAN_Z(y) - RUSUK_M(y), y, .0005) for y in ys[::-1]] + [(.228, .876, .02), (.212, .840, .01), (.214, .75, .01), (.214, .65, .01), (.196, .60, .01), (.161, .55, .01), (.093, .50, .01), (.047, .479, .004), (.003, .470, .003), (-.108, .371, .004), (-.040, .366, .004), (.020, .362, .012), (.042, .345, .010), (.066, .292, .008), (.082, .279, .012), (.086, .250, .014), (.112, .236, .014), (.124, .215, .010), (.146, .172, .008)]
    lub = [(.133, .466, .012), (.158, .492, .015), (.200, .487, .015), (.219, .462, .015), (.204, .432, .015), (.160, .422, .012)]
    panel(W, TIRAI, PERISAI, .0035, [lub], b=.0025, h=.030, nama='perisai', belakang=tuple(q * .8 for q in PERISAI[:3]) + PERISAI[3:])
    for s in (1, -1):
        for z, y, r in ((.108, .260, .0125), (-.053, .384, .0065), (.232, .705, .0055)): x = float(TIRAI(np.array([[z, y]]))[0]); putar((s * x, y, z), (s, 0, 0), [(-.001, r), (.0025, r), (.0040, r * .8), (.0030, r * .45), (.0030, 1e-9)], BAJA, 12, 'baut')
    # front cover: black, bent round the headstock; the stripes cross it at a slant
    Z = garis([(.905, .284), (.86, .315), (.80, .345), (.74, .374), (.69, .394), (.650, .392)]); W_ = garis([(.905, .042), (.86, .054), (.70, .058), (.650, .058)]); f = lambda x, y: (x, y, Z(y) + .006 - .030 * (abs(x) / .058) ** 2.6); lembar([[f(u * W_(y), y) for u in (-1, -.86, -.55, 0, .55, .86, 1)] for y in (.908, .895, .86, .82, .78, .74, .70, .665, .648)], CAT, .004, 'tutup_depan', luar=(0, .78, .20))
    for a, h, mat in ((.848, .024, MERAHC), (.820, .013, HIJAUC)): lembar([[lebih(f(u * W_(a), a - .30 * u * .055 - q), (0, .0003, .0012)) for u in (-.98, -.86, -.55, 0, .55, .86, .98)] for q in (0, h)], mat, .001, 'garis', luar=(0, .78, .20))
    kotak((0, .60, .300), (.085, .15, .06), 26, HITAM, .01, 'gelap'); kotak((0, .435, .150), (.120, .10, .20), 0, HITAM, .01, 'gelap')
    # the strip one steps over: ribbed rubber from the headstock down to the seat
    J = kurva([(.205, .862), (.196, .80), (.190, .735), (.170, .665), (.135, .604), (.092, .560), (.045, .538), (-.02, .530), (-.09, .528), (-.150, .528)], 5); d = np.gradient(J, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; n = np.column_stack([-d[:, 1], d[:, 0]]); n = n * np.sign(-n[:, :1] + n[:, 1:] + 1e-9); R = []
    for i, (q, a) in enumerate(zip(J, n)):
        t = i / (len(J) - 1); w = np.interp(t, [0, .3, .55, .75, 1], [.041, .061, .075, .079, .076]); e = .0016 * (i % 2) * (6 < i < 36); C = [(-w - .006, -.080), (-w - .002, -.012), (-w + .004, -.003 - e), (-w * .72, -e), (w * .72, -e), (w - .004, -.003 - e), (w + .002, -.012), (w + .006, -.080)]; R.append([(x, q[1] + a[1] * h, q[0] + a[0] * h) for x, h in C])
    kulit(R, PLASTIK, 'jalur')

# ---------- side covers, tail, rear mudguard, lamp, grab rail ----------
TUTUP = muka([(.003, .470, .083), (-.05, .487, .090), (-.15, .505, .092), (-.30, .518, .092), (-.375, .505, .092), (-.03, .455, .096), (-.15, .478, .107), (-.30, .490, .108), (-.36, .475, .102), (-.10, .425, .107), (-.22, .43, .111), (-.32, .43, .106), (-.12, .372, .098), (-.29, .382, .098)])
EKOR = muka([(-.135, .648, .092), (-.2, .637, .101), (-.3, .636, .104), (-.4, .641, .106), (-.5, .651, .107), (-.6, .660, .106), (-.7, .668, .104), (-.82, .678, .098), (-.155, .600, .092), (-.2, .595, .101), (-.3, .592, .110), (-.4, .600, .113), (-.5, .610, .115), (-.6, .620, .113), (-.7, .632, .109), (-.82, .648, .100), (-.19, .565, .088), (-.24, .552, .092), (-.3, .548, .097), (-.4, .557, .102), (-.5, .566, .106), (-.6, .579, .104), (-.7, .593, .098), (-.83, .614, .090)])
ATASE = garis([(-.115, .651), (-.135, .648), (-.2, .638), (-.3, .636), (-.4, .641), (-.5, .651), (-.6, .660), (-.7, .668), (-.835, .679)])
def garis_livery(f, L, h=.0010):  # stripes: outlines (z, y) on a panel, a hair above it; plain bands with slanted ends, no words
    for P, mat in L: panel([(*p, .002) for p in P], lambda Q: f(Q) + h, mat, .0012, b=.0004, h=.030, r=.002, nama='garis', belakang=mat)
def badan():
    panel([(.003, .471, .003), (-.05, .4885), (-.15, .507), (-.30, .520), (-.362, .520, .012), (-.383, .505, .010), (-.362, .458, .02), (-.306, .381, .012), (-.108, .371, .004)], TUTUP, CAT, .005, b=.003, h=.030, nama='penutup')
    t = lambda z: np.interp(z, [-.383, -.05], [.4615, .4390]); garis_livery(TUTUP, [([(-.3630, t(-.363)), (-.163, t(-.163)), (-.181, t(-.181) - .023), (-.3505, t(-.3505) - .023)], HIJAUC), ([(-.158, t(-.158)), (-.040, t(-.040)), (-.0680, t(-.068) - .026), (-.1785, t(-.1785) - .026)], MERAHC), ([(-.300, t(-.300) - .0265), (-.187, t(-.187) - .0265), (-.194, t(-.194) - .0335), (-.294, t(-.294) - .0335)], MERAHC)])
    lempeng(bulat([(-.394, .512), (-.370, .533), (-.14, .518), (.0, .480), (-.05, .42), (-.12, .352), (-.300, .345), (-.350, .405)], .015), -.086, .086, PLASTIK, .006, 'rangka'); kotak((0, .33, -.235), (.11, .10, .10), 0, HITAM, .01, 'gelap')
    # tail: the sides from one flat outline, with a crisp edge to the shoulder on which the seat lies
    A = [(-.130, .6485, .003)] + [(z, ATASE(z)) for z in (-.2, -.3, -.4, -.5, -.6, -.7, -.77)] + [(-.822, .678, .003), (-.836, .614, .003), (-.75, .601), (-.65, .586), (-.55, .572), (-.45, .561), (-.36, .553), (-.29, .548), (-.235, .553, .02), (-.185, .571, .03), (-.152, .606, .03)]
    panel(A, EKOR, CAT, .005, b=.0025, h=.034, nama='ekor')
    zt = [-.112, -.15, -.2, -.3, -.4, -.5, -.6, -.7, -.76, -.80, -.835, -.852]; R = []
    for z in zt: e = ATASE(z); x = float(EKOR(np.array([[min(z, -.13), e]]))[0]) - .003 if z > -.83 else .090 - (-.83 - z) * .5; k = landai(-.72, -.80, z); R.append([(-x, e, z), (-x + .010, e + .012 + .004 * k, z), (-x * .62, e + .022 + .006 * k, z), (0, e + .022 + .013 * k, z), (x * .62, e + .022 + .006 * k, z), (x - .010, e + .012 + .004 * k, z), (x, e, z)])
    R.append([(-.094, .681, -.846), (-.086, .682, -.858), (-.056, .682, -.874), (0, .682, -.876), (.056, .682, -.874), (.086, .682, -.858), (.094, .681, -.846)])  # closes down to the lamp
    lembar(R, CAT, .004, 'ekor_atas', luar=(0, .55, -.5)); b = garis([(-.152, .606), (-.185, .571), (-.235, .553), (-.29, .548), (-.45, .561), (-.65, .586), (-.836, .614)])
    for s in (1, -1): lembar([[(s * (float(EKOR(np.array([[z, b(z)]]))[0]) - .003), b(z) + .001, z), (s * .068, b(z) + .010, z)] for z in (-.16, -.19, -.235, -.29, -.45, -.65, -.836)], PLASTIK, .003, 'ekor_bawah', luar=(0, .62, -.5))
    s0 = lambda z: np.interp(z, [-.83, -.12], [.6640, .6255]); garis_livery(EKOR, [([(-.822, s0(-.822)), (-.395, s0(-.395)), (-.425, s0(-.425) - .026), (-.829, s0(-.829) - .026)], HIJAUC), ([(-.389, s0(-.389)), (-.170, s0(-.170)), (-.213, s0(-.213) - .034), (-.428, s0(-.428) - .034)], MERAHC), ([(-.560, s0(-.560) - .030), (-.434, s0(-.434) - .030), (-.4425, s0(-.4425) - .038), (-.552, s0(-.552) - .038)], MERAHC)])
    # neck between tail and step, inside filled dark
    kulit([[(x, yy, z) for x, z in bulat([(-w, a - .035), (-w * .82, a), (w * .82, a), (w, a - .035), (w, -.33), (-w, -.33)], .012, 2)] for yy, w, a in ((.655, .070, -.088), (.62, .074, -.112), (.58, .077, -.126), (.535, .080, -.134), (.505, .084, -.140))], CAT, 'leher'); kotak((0, .625, -.50), (.15, .055, .56), -4, HITAM, .01, 'gelap')
    for s in (1, -1): x = float(EKOR(np.array([[-.735, .634]]))[0]); putar((s * x, .634, -.735), (s, 0, 0), [(-.001, .0085), (.003, .0080), (.004, .006), (.003, .0035), (.003, 1e-9)], BAJA, 12, 'baut')
    # rear mudguard: rows round the axle (degrees from the rear, crown, lip, half width), its rubber end
    T = [(13, .386, .384, .046), (17, .366, .350, .054), (23, .352, .328, .059), (33, .352, .318, .062), (45, .358, .312, .064), (57, .352, .304, .064), (72, .322, .296, .063), (90, .304, .286, .062), (108, .299, .276, .060), (124, .299, .272, .058), (140, .299, .275, .055), (152, .299, .280, .050)]; R = []
    for a, r, l, w in T: c, s = np.cos(np.radians(a)), np.sin(np.radians(a)); h = r - l; e = [(w, h), (w * .98, h * .5), (w * .90, h * .12 + .002), (w * .5, 0), (0, 0)]; e = e + [(-x, q) for x, q in e[-2::-1]]; e += [(x * .94, q + .004) for x, q in e[::-1]]; R.append([(x, AB[0] + (r - q) * s, AB[1] - (r - q) * c) for x, q in e])
    kulit(R, CAT, 'spatbor_blk'); f = lambda a, r, x: (x, AB[0] + r * np.sin(np.radians(a)), AB[1] - r * np.cos(np.radians(a))); lembar([[f(a, r, x) for x in (-w, -w * .5, 0, w * .5, w)] for a, r, w in ((19, .361, .055), (13, .387, .050), (9.5, .399, .044), (8, .400, .034))], PLASTIK, .004, 'karet_spatbor', luar=(0, .279, -.60))
    n = np.array([0, np.sin(np.radians(27)), -np.cos(np.radians(27))]); c = np.array(f(27, .3535, 0)); kulit([[c + np.array([x, 0, 0]) + np.array([0, n[2], -n[1]]) * -t + n * h for x, t in ciut(bulat([(-.034, -.012), (.034, -.012), (.034, .012), (-.034, .012)], .004, 2), d)] for h, d in ((-.003, 0), (.003, 0), (.005, .002))], MERAH, 'reflektor')  # reflector low on the mudguard
    # plate holder
    kotak((0, .583, -.862), (.075, .030, .040), -20, PLASTIK, .004, 'pelat'); lembar([[(x, y, z) for x in (-.055, .055)] for y, z in ((.590, -.881), (.545, -.897), (.500, -.913))], PLASTIK, .003, 'pelat', luar=(0, .54, -.8))
    # tail lamp: red in the middle, amber round both corners
    U = [0, .028, .056, .078, .093, .0995, .1000]; ZL = [-.8840, -.8830, -.8790, -.8680, -.8480, -.8270, -.8150]
    def baris(v, d=0): y = .6790 - v * .0635; return [(x * (1 - .10 * v * (i > 3)), y, z - .017 * v * (i < 6) + .010 * abs(2 * v - 1) ** 3 + d) for i, (x, z) in enumerate(zip(U, ZL))]
    L = np.array([baris(v) for v in (0, .12, .5, .88, 1)]); utuh = lambda G: np.concatenate([(G * [-1, 1, 1])[:, :0:-1], G], 1); lembar(utuh(L) * [1.0, 1, 1], KILAP, .004, 'lampu_belakang', luar=(0, .65, -.70)); M = np.array([baris(v, -.0022) for v in (.05, .16, .5, .84, .95)]); lembar(utuh(M[:, :3]), MERAH, .002, 'lampu_belakang', luar=(0, .65, -.70))
    for s in (1, -1): q = M[:, 2:].copy(); q[:, 0, 0] += .0016; q[:, 1:, 0] += .0016; q[:, -1, 2] += .002; lembar(q * [s, 1, 1], AMBER, .002, 'sein', luar=(s * .03, .65, -.75))
    # grab rail: a bright flat tube round the back of the seat
    G = kurva([(.098, .672, -.728), (.100, .690, -.745), (.099, .728, -.785), (.093, .760, -.820), (.074, .773, -.838), (.040, .776, -.844), (0, .777, -.845)], 3); G = np.vstack([G, (G * [-1, 1, 1])[-2::-1]]); pipa(np.column_stack([G, np.full(len(G), .0092)]), KROM, 8, 'behel'); [kotak((s * .099, .678, -.733), (.020, .012, .040), -38, PLASTIK, .003, 'behel') for s in (1, -1)]

# ---------- seat: one long cushion, its pleats and seams are in the picture ----------
def jok():
    top = garis([(-.790, .742), (-.787, .758), (-.778, .772), (-.762, .782), (-.73, .7885), (-.65, .7915), (-.55, .7905), (-.47, .785), (-.42, .777), (-.37, .769), (-.30, .7645), (-.20, .7640), (-.12, .7655), (-.090, .7600), (-.070, .7510), (-.056, .7370), (-.047, .7200), (-.044, .7100)]); bot = garis([(-.790, .728), (-.780, .708), (-.75, .691), (-.70, .681), (-.5, .664), (-.3, .654), (-.15, .656), (-.09, .665), (-.060, .673), (-.049, .682), (-.044, .690)]); wid = garis([(-.790, .062), (-.784, .080), (-.770, .096), (-.74, .108), (-.65, .115), (-.50, .118), (-.40, .117), (-.28, .114), (-.18, .107), (-.11, .096), (-.075, .084), (-.055, .070), (-.044, .056)])
    zz = [-.790, -.786, -.778, -.764, -.745, -.715, -.67, -.62, -.57, -.52, -.48, -.445, -.41, -.375, -.34, -.29, -.24, -.19, -.145, -.11, -.085, -.068, -.056, -.048, -.044]; a = np.radians([-90, -20, 2, 16, 32, 50, 68, 90]); a = np.r_[a, np.pi - a[-2:0:-1]]; R = []
    for z in zz: t, b, w = top(z), bot(z), wid(z); c = b + .40 * (t - b); sn, cs = np.sin(a), np.cos(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.9), c - (c - b) * np.abs(sn) ** .55); x = w * np.sign(cs) * np.abs(cs) ** (2 / 2.9) * np.where(sn < 0, .985, 1); x[np.abs(cs) < 1e-9] = 0; R.append(np.column_stack([x, y, np.full(len(a), z)]))
    p = kulit(R, JOK, 'jok'); n = len(a); s = np.array([np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:8], axis=0), axis=1))] for r in R]); s = np.array([np.interp(range(n), range(8), q) if 0 else np.r_[q, q[6:0:-1]] for q in s]); p['UV'][:len(zz) * n] = petak('jok', np.repeat(np.array(zz) + .790, n), s.ravel(), 500); p['UV'][len(zz) * n:] = petak('jok', [0, .746], [0, 0], 500)
    r = np.array([(x * 1.012, .72 + (y - .72) * 1.012) for x, y, _ in (lambda i: R[i])(12)]); kulit([[(x * k, .72 + (y - .72) * k, z) for x, y in r] for z, k in ((-.433, 1.0), (-.431, 1.012), (-.409, 1.012), (-.407, 1.0))], KARET, 'sabuk'); kotak((0, .659, -.42), (.17, .014, .55), -1, PLASTIK, .004, 'jok')

# ---------- swing arm, closed chain case, shock absorbers, pegs, stands, pedals ----------
def rangka():
    K = [(-.150, .352, .02), (-.175, .371, .015), (-.32, .3765), (-.53, .3795, .03), (-.625, .3700, .05), (-.690, .3280, .05), (-.7080, .2780, .05), (-.690, .2280, .05), (-.625, .1860, .05), (-.53, .1790, .03), (-.41, .1860, .02), (-.23, .2280, .02), (-.180, .2350, .015), (-.158, .275, .02)]; K = bulat(K, .02, 3); lempeng(K, .049, .084, COR, .006, 'tutup_rantai'); lempeng(ciut(K, .013), .083, .0868, COR2, .0025, 'tutup_rantai', False); baut([(.0868, y, z) for z, y in ((-.23, .355), (-.40, .356), (-.58, .352), (-.67, .235), (-.45, .205), (-.27, .245))], .006); putar((.0865, .205, -.485), (1, 0, 0), [(0, .014), (.003, .013), (.003, 1e-9)], KARET, 12, 'tutup_rantai')
    for s in (1, -1):
        x = .101 if s > 0 else .094; X.pita([(-.190, .325, -.190, .268, s * x), (-.30, .318, -.30, .266, s * x), (-.50, .312, -.50, .262, s * x), (-.600, .310, -.600, .252, s * x), (-.655, .298, -.655, .262, s * x)], .016, COR, .004, nama='lengan'); lempeng(bulat([(-.225, .300), (-.390, .296), (-.390, .286), (-.225, .282)], .003), s * x, s * (x + .0008), HITAM, .0002, 'lengan', False)
        putar((s * x, .297, -.206), (s, 0, 0), [(0, .0125), (.004, .012), (.005, .008), (.009, .008), (.009, 1e-9)], BAJA, 10, 'mur'); putar((s * x, *AB), (s, 0, 0), [(0, .0145), (.004, .0145), (.004, .0105), (.013, .0100), (.013, 1e-9)], BAJA, 6, 'mur'); pipa([(s * (x + .003), .279, -.645, .0055), (s * (x + .003), .279, -.678, .0045)], BAJA, 6, 'setelan')
        A, B = np.array([s * .097, .578, -.5290]), np.array([s * .110, .322, -.589]); q = lambda t, r: (*(A + (B - A) * t), r); pipa([q(-.020, .012), q(-.012, .0190), q(.012, .0225), q(.66, .0225), q(.672, .0205)], COR2, 14, 'peredam'); pipa([q(.66, .0185), q(.90, .0180), q(.915, .013), q(.97, .012)], KROM, 12, 'peredam'); putar(B - [s * .014, 0, 0], (s, 0, 0), [(0, .0165), (.020, .0165), (.022, .0110), (.031, .0105), (.033, .008), (.033, 1e-9)], COR2, 12, 'peredam')
        # passenger's peg on the swing arm, folded up; rider's peg
        pipa([(s * .112, .262, -.415, .012), (s * .130, .262, -.415, .012)], BAJA, 8, 'pijakan_belakang'); pipa([(s * .125, .262, -.418, .011), (s * .128, .270, -.424, .0150), (s * .134, .336, -.470, .0150), (s * .135, .343, -.475, .011)], KARET, 9, 'pijakan_belakang')
        pipa([(s * .085, .200, -.062, .009), (s * .142, .203, -.062, .009)], RANGKA, 8, 'pijakan'); pipa([(s * .138, .203, -.062, .0115), (s * .141, .203, -.062, .0175), (s * .222, .2085, -.066, .0165), (s * .226, .2085, -.066, .0120)], KARET, 10, 'pijakan'); [putar((s * u, .2045 + (u - .15) * .05, -.0625), (s, 0, 0), [(0, .0172), (.002, .0188), (.004, .0172)], KARET, 10, 'pijakan') for u in (.153, .171, .189, .207)]
        lempeng(bulat([(-.200, .345), (-.140, .345), (-.150, .230), (-.090, .212), (-.095, .195), (-.215, .200), (-.222, .29)], .012), s * .066, s * .080, RANGKA, .003, 'rangka')
    pipa([(-.094, *AB, .0075), (.10, *AB, .0075)], BAJA, 8, 'as'); pipa([(-.09, .297, -.206, .017), (.09, .297, -.206, .017)], RANGKA, 10, 'rangka'); kotak((0, .288, -.290), (.150, .045, .035), 0, COR, .004, 'lengan')
    # stands, folded for the ride; the spring
    pipa([(-.10, .195, -.150, .010), (.10, .195, -.150, .010)], RANGKA, 8, 'standar')
    for s in (1, -1): pipa([(s * .070, .195, -.150, .0105), (s * .074, .172, -.260, .0095), (s * .078, .158, -.385, .0095)], RANGKA, 8, 'standar'); kotak((s * .080, .155, -.396), (.034, .010, .030), 8, RANGKA, .002, 'standar')
    pipa([(.104, .200, -.120, .0085), (.110, .180, -.200, .0078), (.113, .168, -.330, .0070), (.120, .166, -.352, .0070)], RANGKA, 7, 'standar'); pipa([(-.062, .215, -.185, .0055), (-.068, .180, -.300, .0055)], (.35, .24, .08, .4, .6), 6, 'per')
    # brake pedal on the right; the shift lever on the left with a pad for the toe and one for the heel
    P = kurva([(-.096, .188, -.120), (-.112, .164, -.070), (-.140, .152, -.010), (-.166, .158, .028), (-.172, .184, .044), (-.172, .210, .038)], 3); pipa(np.column_stack([P, np.full(len(P), .0062)]), KROM, 7, 'pedal'); kotak((-.170, .217, .026), (.046, .010, .038), -8, KROM, .003, 'pedal')
    P = kurva([(.150, .198, .078), (.140, .190, .045), (.134, .206, .005), (.130, .222, -.040), (.134, .246, -.090), (.140, .262, -.130)], 3); pipa(np.column_stack([P, np.full(len(P), .0062)]), ALU, 7, 'pedal'); [kotak((.156, y, z), (.040, .010, .034), a, ALU, .003, 'pedal') for y, z, a in ((.203, .084, 10), (.268, -.138, 18))]

# ---------- engine: one cylinder that lies almost flat, silver covers ----------
def mesin():
    lempeng(bulat([(-.175, .345), (-.11, .368), (.030, .350), (.060, .32), (.060, .24), (.020, .205), (-.12, .205), (-.175, .25)], .02), -.078, .080, COR, .008, 'karter')
    # right: broad cover with a round cap, oil filler, seam and bolts
    P = bulat([(-.158, .335), (-.140, .357), (-.050, .362), (.020, .352), (.050, .325), (.060, .280), (.052, .240), (.024, .214), (-.060, .210), (-.120, .216), (-.156, .240), (-.166, .290)], .022, 4); lempeng(P, -.076, -.100, COR, .004, 'tutup_mesin', False); lempeng(ciut(P, .005), -.099, -.128, COR2, .009, 'tutup_mesin', False); baut([(-.1005, y, z) for z, y in ciut(P, .0035)[::6]], .0055, BAJA, .006)
    putar((-.120, .286, -.012), (-1, 0, 0), [(0, .058), (.014, .056), (.019, .052), (.0205, .0485), (.0185, .0465), (.0185, .044), (.0215, .041), (.0215, 1e-9)], COR2, 30, 'kopling'); lempeng([(-.048, .2885), (.024, .2885), (.024, .2835), (-.048, .2835)], -.1412, -.1424, (.42, .012, .012, .35, 0), .0004, 'kopling', False); putar((-.112, .338, -.133), (-.35, 1, 0), [(0, .013), (.020, .013), (.024, .016), (.032, .0155), (.034, .012), (.034, 1e-9)], COR2, 12, 'tutup_oli'); [kulit([[(x, .286 + r * np.sin(a + b), -.012 + r * np.cos(a + b)) for r, b in ((.055, -.06), (.066, -.05), (.066, .05), (.055, .06))] for x in (-.124, -.1335)], COR2, 'kopling') for a in np.radians([48, 172, 292])]
    # left: round generator cover and the cover of the sprocket behind it
    P = bulat([(-.075, .368), (-.030, .366), (.028, .352), (.056, .318), (.054, .268), (.024, .232), (-.030, .226), (-.080, .236)], .025, 4); lempeng(P, .078, .108, COR, .006, 'tutup_mesin', False); putar((.106, .297, -.012), (1, 0, 0), [(0, .066), (.016, .065), (.024, .061), (.028, .054), (.0275, .044), (.030, .042), (.032, .030), (.030, .028), (.030, .012), (.033, .010), (.033, 1e-9)], COR2, 32, 'magnet'); baut([(.108, y, z) for z, y in ciut(P, .006)[::7]], .0055, BAJA, .005)
    P = bulat([(-.077, .366), (-.150, .360), (-.176, .330), (-.180, .275), (-.150, .240), (-.077, .240)], .02, 3); lempeng(P, .078, .104, COR2, .007, 'tutup_gir', False); baut([(.104, .345, -.155), (.104, .256, -.140), (.104, .348, -.088)], .0055, BAJA, .004)
    # cylinder and head, ten degrees above the level
    a = -80; c, s_ = np.cos(np.radians(10)), np.sin(np.radians(10)); d = lambda h, f=0, x=0: (x, .288 + h * s_ + f * c, .045 + h * c - f * s_); A = 80; kotak(d(.045), (.092, .090, .090), A, COR, .006, 'silinder'); [kotak(d(.018 + i * .0105), (.116, .0036, .112), A, COR, .0009, 'sirip') for i in range(6)]
    kotak(d(.105), (.100, .055, .096), A, COR, .008, 'kepala_silinder'); [kotak(d(.090 + i * .011), (.112, .0036, .106), A, COR, .0009, 'sirip') for i in range(3)]; kotak(d(.140), (.090, .020, .086), A, COR2, .008, 'kepala_silinder'); [putar(d(.112, f * .050), (0, f * c, -f * s_), [(-.006, .021), (.008, .021), (.011, .017), (.011, 1e-9)], COR2, 6, 'tutup_klep') for f in (1, -1)]; putar(d(.112, 0, .048), (1, 0, 0), [(0, .024), (.008, .023), (.010, .018), (.010, 1e-9)], COR2, 16, 'kepala_silinder'); pipa([(*d(.10, .01, -.046), .008), (*d(.105, .016, -.068), .009), (*d(.13, .04, -.076), .0065)], KARET, 8, 'busi'); selang([d(.13, .04, -.076), (-.06, .40, .17), (-.03, .47, .12)], .0035, KARET)
    putar((0, .375, .115), (0, .55, -1), [(0, .017), (.05, .018), (.055, .026), (.10, .026), (.10, 1e-9)], KARET, 12, 'karburator')
    # kick starter
    putar((-.126, .238, -.142), (-1, 0, 0), [(0, .016), (.016, .016), (.020, .013), (.020, 1e-9)], BAJA, 12, 'engkol'); K = kurva([(-.140, .238, -.142), (-.146, .246, -.186), (-.150, .272, -.212), (-.152, .315, -.226), (-.154, .365, -.246)], 3); pipa(np.column_stack([K, np.interp(np.arange(len(K)), [0, 12], [.0085, .0068])]), KROM, 8, 'engkol'); putar((-.146, .369, -.247), (-1, 0, 0), [(0, .011), (.020, .011), (.021, 1e-9)], KROM, 10, 'engkol'); pipa([(-.156, .371, -.244, .007), (-.157, .373, -.232, .0100), (-.160, .386, -.165, .0100), (-.160, .387, -.160, .007)], KARET, 9, 'engkol')

# ---------- exhaust: bright pipe under the engine, long chrome silencer on the right ----------
SA, SB = np.array([-.147, .200, -.200]), np.array([-.166, .2235, -.735])
def knalpot():
    P = kurva([(-.030, .262, .160), (-.034, .236, .172), (-.048, .203, .160), (-.074, .186, .110), (-.112, .184, .040), (-.134, .188, -.050), (-.142, .194, -.130), (-.147, .199, -.190)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 21], [.0130, .0145])]), KROM, 10, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(-.004, .024), (.004, .024), (.006, .015)], BAJA, 10, 'pipa_knalpot'); putar((-.146, .197, -.150), (0, .1, -1), [(-.012, .0165), (-.010, .0190), (.010, .0190), (.012, .0165)], KROM, 14, 'klem')['lepas'] = 1; kotak((-.146, .175, -.150), (.014, .014, .012), 0, BAJA, .002, 'klem')['lepas'] = 1
    d = SB - SA; l = np.linalg.norm(d); d = d / l; putar(SA, d, [(-.012, 1e-9), (-.012, .0165), (0, .0170), (.045, .0245), (.110, .0325), (.180, .0365), (l - .030, .0385), (l - .028, .0398), (l - .008, .0398), (l, .0370), (l + .010, .0300), (l + .014, .0190), (l + .030, .0165), (l + .030, .0135), (l + .004, .0130), (l + .003, 1e-9)], SENYAP, 26, 'knalpot')['lepas'] = 1
    lempeng(bulat([(-.470, .270), (-.430, .270), (-.420, .245), (-.480, .245)], .005), -.112, -.150, COR, .003, 'gantungan')['lepas'] = 1; p = out[-1]
    putar(SB + d * .0305, d, [(-.004, .0132), (-.0035, 1e-9)], HITAM, 12, 'knalpot')['lepas'] = 1

def bangun():
    m = Motor('mxking'); roda(AD, .273, .0295, 0, 'roda_depan', 4, (.030, .068), (-.030, .062)); roda(AB, .279, .0325, .104, 'roda_belakang', 7, (.028, .068), (-.032, .072)); tromol(); garpu(); kepala(m); perisai(); badan(); jok(); rangka(); mesin(); knalpot()

# ---------- wear ----------
# Broad wear (dust, dull castings, oil, faded plastic) lies in the corner colours and in roughness and metalness, fine wear (scratches, specks) in the picture. In the charts DASAR is "no change" and
# the corner colours are divided by it, so that a scratch can also be lighter than the colour under it. Roughness and metalness of the paint stay as they are: the colour menu finds it by them.
def petak_cat(V): return np.column_stack([(V[:, 2] - .5 * np.abs(V[:, 0]) * landai(.24, .40, V[:, 2]) - ZP) * SKALA + 4, (YP - V[:, 1]) * SKALA + PETAK['cat'][1] + 4])
def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); sama = lambda *ms: np.any([np.abs(b - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); q = sama(CAT, MERAHC, HIJAUC, PERISAI, tuple(v * .8 for v in PERISAI[:3]) + PERISAI[3:]) * 1
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 4e-4 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m)
    n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.50, .16, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, garis_, tirai, plastik, gelap, cor, logam, karet, jok_, ban, krom, redam = ini(CAT), ini(MERAHC, HIJAUC), ini(PERISAI, tuple(v * .8 for v in PERISAI[:3]) + PERISAI[3:]), ini(PLASTIK), ini(RANGKA), ini(COR, COR2), ini(ALU, BAJA), ini(KARET), ini(JOK), ini(BAN), ini(KROM), ini(SENYAP); tapak = ban & ~polos; putaran = L['WH'][:, 0] > 0
    campur(plastik, landai(.45, .70, y) * landai(.2, .9, atas) * (.30 + .4 * n1), (.046, .0455, .044), .7); campur(plastik, landai(.03, .25, -lek) * (.12 + .45 * n2), (.070, .069, .066), .55); campur(gelap, .30 + .3 * n1, (.030, .029, .028), .62)
    # silver paint: duller below, grime in the corners round covers and bolts, bright where boots rub; bolts and steel with a little rust
    campur(cor, landai(.02, .22, lek) * .60, (.075, .066, .055), .7, .3); campur(cor, .10 + .05 * n1, (.23, .23, .225), .48, .55); campur(cor, landai(.05, .3, -lek) * .18, (.55, .55, .55), .3, .7); campur(logam, .22 + .35 * n1, (.17, .165, .155), .58, .6); campur(ini(BAJA) & (dada < .22), .25 + .3 * n2, (.13, .070, .040), .8, .2); campur(krom, .04 + .03 * n1 + .10 * bawah * n2, (.36, .33, .28), .26); campur(redam, bawah * .05 * kotor, DEBU, .20)
    campur(jok_, np.exp(-((z + .22) / .10) ** 2 - (x / .085) ** 2) * landai(.2, .8, atas) * .8, (.034, .033, .032), .36); campur(jok_, landai(.25, .02, atas) * .25 * n1, (.034, .031, .028), .7); campur(karet & (np.abs(x) > .22) & (y > .9), .30, (.036, .035, .034), .6); campur(karet & (np.abs(x) > .12) & (y < .40), .65, (.058, .054, .047), .7)
    rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(ban & tapak, .70, (.058, .055, .050), .97); campur(ban & ~tapak, .30 * kotor, (.044, .040, .034)); campur(putaran & ini(KROM, JARI), landai(.20, .222, rr) * .30 * n1, (.20, .15, .10), .4)
    # road dust, thicker the lower and on what faces up; oil round the engine and the chain case
    td = bawah * kotor * (.22 + .32 * atas); td = np.where(cat, landai(.50, .18, y) * kotor * .34 + (z < -.70) * landai(.60, .36, y) * kotor * .16, td); td = np.where(tirai, landai(.42, .16, y) * kotor * .34, td); campur(cat | tirai, td, DEBU); campur((plastik | gelap | logam) & (rr > .23) | (plastik & (rr < .32)), td, DEBU, .85, 0); campur(cor, td * .45, DEBU, .7, .4); campur(cor & (np.abs(y - .21) < .05) & (np.abs(z + .05) < .16), landai(.4, .75, n2) * .55, (.030, .025, .019), .4, .3)
    campur(cat, landai(.24, .42, -lek) * landai(.60, .78, n2) * .35, (.10, .098, .095)); campur(tirai, landai(.02, .20, lek) * .35, (.33, .30, .25)); campur(tirai, landai(.45, .30, y) * landai(.50, .78, n3) * .22, (.42, .37, .29))
    # places in the picture
    U = UV0.copy(); U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][1] + PETAK['putih'][3]) / 2 / NP]; kena = peta == 1; U[kena] = petak_cat(V[kena]) / NP; x0, y0, x1, y1 = PETAK['cat']; assert (U[kena] * NP > [x0 - 1, y0]).all() and (U[kena] * NP < [x1, y1]).all(), (U[kena].min(0) * NP, U[kena].max(0) * NP)
    d = (SB - SA) / np.linalg.norm(SB - SA); e = np.cross([1., 0, 0], d); e = e / np.linalg.norm(e); e = e * np.sign(e[1]); q = V[redam] - SA; U[redam] = petak('kenalpot', .012 + q @ d, .043 - q @ e, 350); kena |= redam | (jok_ & ~polos)
    umum = polos & (peta == 0) & ~redam & (plastik | gelap | cor | logam | jok_ | karet | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        Q = V[q]; k = besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena |= umum; W[kena] /= DASAR; C = C.copy(); C[:, :3] = W; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}

def gambar():  # the picture; every random number comes from one seed
    n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(1991); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def bising(h, w, s, k=1): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std() * k
    def gores(h, w, L, lebar=1.):  # scratches: (x, y, length, angle, strength) in pixels, drawn three times as large
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    # treads: ribs along the front tyre, slanted blocks on the rear one
    im = Image.new('RGB', (n * 2, 208 * 2), (232, 232, 232)); d = ImageDraw.Draw(im); T = (54, 54, 54); H = 208
    for v in (.16, .36, .50, .64, .84): d.line([(x, (v + .012 * (-1) ** i) * H) for i, x in enumerate(range(0, n * 2 + 1, 64))], fill=T, width=7)
    for i in range(16): x = i * n * 2 / 16; d.line([(x, 0), (x + 30, .13 * H)], fill=T, width=9); d.line([(x + 64, H), (x + 94, .87 * H)], fill=T, width=9)
    d.line([(0, H * 1.5), (n * 2, H * 1.5)], fill=T, width=8)
    for i in range(12): x = i * n * 2 / 12; [d.line([(x + o, H * (1.5 + s * .06)), (x + o + 60, H * (1.5 + s * .28)), (x + o + 66, H * (1.5 + s * .5))], fill=T, width=17) for s, o in ((1, 0), (-1, 85))]; [d.line([(x + o + 60, H * (1.5 + s * .28)), (x + o + 140, H * (1.5 + s * .23))], fill=T, width=12) for s, o in ((1, 0), (-1, 85))]
    G[0:208] = lin(im.resize((n, 208), Image.LANCZOS))
    # tile of all other parts
    x0, y0, x1, y1 = PETAK['umum']; h, w = y1 - y0, x1 - x0; r = np.exp(.045 * bising(h, w, 26) + .045 * bising(h, w, 9) + .055 * bising(h, w, 3)); r *= 1 - .32 * np.clip(bising(h, w, 5) - 1.6, 0, 1); r += .6 * np.clip(bising(h, w, 3) - 2.1, 0, 1); r += gores(h, w, [(g.random() * w, g.random() * h, 5 + 24 * g.random() ** 2, g.normal(0, .5), .3 + .8 * g.random()) for _ in range(260)], .6); G[y0:y1, x0:x1] = DASAR * np.clip(r, .3, 3)[..., None] * np.array([1.02, 1, .97])
    # painted panels and shield: clean above, a film of dust with splashes below, scuffs where boots, knees and other bikes touch
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; f = landai(.44, .16, yy) * (.40 + .13 * bising(h, w, 40) + .10 * bising(h, w, 12)); f = np.clip(f + .26 * np.clip(bising(h, w, 3) - 1.2 + .6 * f, 0, 1) * landai(.56, .22, yy), 0, .7)
    r = np.exp(.030 * bising(h, w, 30) + .022 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(-.22, .45, .08, .03, 26, 18, .15, .35, 1.4) + titik(-.45, .61, .16, .025, 34, 22, .1, .25, 1.3) + titik(.62, .62, .06, .03, 22, 14, .3, .5, 1.5) + titik(.22, .98, .05, .03, 22, 13, .4, .7, 1.4) + titik(-.80, .66, .03, .02, 14, 10, .5, .5, 1.5) + titik(-.1, .60, .4, .15, 50, 9, 0, 1.5, .8) + titik(-.88, .47, .03, .05, 14, 12, 1.0, .4, 1.2); S2 = titik(.10, .37, .08, .06, 46, 17, .5, .6, -.5) + titik(.16, .24, .03, .04, 26, 12, 1.0, .5, -.55)
    s = gores(h, w, S, .5) * .7 + gores(h, w, S2, .6) * .7; G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.30, .37, .47])) + s[..., None], .2, 3.4)
    # silencer: a warm tint at its front, dull streaks, scuffs
    x0, y0, x1, y1 = PETAK['kenalpot']; h, w = y1 - y0, x1 - x0; t = (np.arange(w)[None] - 4) / 350; q = (np.arange(h)[:, None] - 19) / 14; r = np.exp(.02 * bising(h, w, 14) + .025 * bising(h, w, 4)) * (1.0 - .22 * landai(-.2, 1, q)); p = landai(.16, .0, t)[..., None]; s = gores(h, w, [(4 + 200 * g.random(), 19 + g.normal(0, 8), 5 + 16 * g.random(), g.normal(0, .15), g.choice([-.35, .3]) * g.random()) for _ in range(46)], .6); G[y0:y1, x0:x1] = DASAR * np.clip((r + s)[..., None] * (1 - p * np.array([.16, .28, .42])), .1, 2)
    # headlamp: upright flutes in front of a bright bowl, the bulb behind the middle
    x0, y0, x1, y1 = PETAK['lampu']; h, w = y1 - y0, x1 - x0; xx = (np.arange(w)[None] - 4) / 1100 - .085; yy = 1.024 - (np.arange(h)[:, None] - 4) / 1100; j = np.hypot(xx, (yy - .975) * 1.25); r = .30 + .26 * np.exp(-((xx - .030) / .030) ** 2) + .16 * np.exp(-((yy - 1.0) / .012) ** 2) - .14 * landai(.970, .940, yy); r = r * (.80 + .22 * np.cos(xx * 2 * np.pi / .0056)) * (1 - .30 * np.exp(-(j / .030) ** 2)) + .55 * np.exp(-(j / .0095) ** 2); r *= 1 - .45 * landai(.935, .930, yy); r = np.where(np.abs(yy - .957) < .0008, r * .7, r); G[y0:y1, x0:x1] = np.clip(r, .04, 1)[..., None] * np.array([.97, 1, 1.02])
    # dial: speed on a wide arc, fuel gauge, lamps for neutral, indicators and high beam
    x0, y0, x1, y1 = PETAK['jam']; k = 4; im = Image.new('RGB', ((x1 - x0) * k, (y1 - y0) * k), (9, 9, 11)); d = ImageDraw.Draw(im); q = lambda a, b: ((4 + a * 1290) * k, (4 + b * 1290) * k); c = (.060, .0345); PT = (222, 226, 226)
    for v in range(0, 121, 5): a = np.radians(-118 + v / 120 * 236); u = np.array([np.sin(a), -np.cos(a)]); [d.line([q(c[0] + u[0] * r0 * 1.32, c[1] + u[1] * r0 * .88), q(c[0] + u[0] * .0265 * 1.32, c[1] + u[1] * .0265 * .88)], fill=(226, 64, 40) if v >= 100 else PT, width=9 if v % 20 == 0 else 5) for r0 in (.0225 if v % 20 == 0 else .0245,)]
    ft = lambda s: ImageFont.load_default(s)
    for v in range(0, 121, 20): a = np.radians(-118 + v / 120 * 236); d.text(q(c[0] + np.sin(a) * .0180 * 1.36, c[1] - np.cos(a) * .0180 * .86), str(v), font=ft(27), fill=PT, anchor='mm', stroke_width=1, stroke_fill=PT)
    d.text(q(c[0], c[1] - .0065), 'km/h', font=ft(19), fill=(150, 156, 156), anchor='mm'); d.rectangle((*q(c[0] - .0105, c[1] + .0062), *q(c[0] + .0105, c[1] + .0118)), fill=(28, 28, 30), outline=(90, 90, 92)); [d.text(q(c[0] - .0083 + i * .0042, c[1] + .0090), t, font=ft(22), fill=(235, 235, 230), anchor='mm') for i, t in enumerate('27418')]
    a = np.radians(-118 + 3); u = np.array([np.sin(a) * 1.32, -np.cos(a) * .88]); d.line([q(c[0] - u[0] * .004, c[1] - u[1] * .004), q(c[0] + u[0] * .0225, c[1] + u[1] * .0225)], fill=(238, 70, 30), width=9); d.ellipse((*q(c[0] - .0030, c[1] - .0030), *q(c[0] + .0030, c[1] + .0030)), fill=(40, 40, 42))
    e = (.128, .0310); [d.line([q(e[0] + np.sin(b) * .0125, e[1] - np.cos(b) * .0125), q(e[0] + np.sin(b) * .0150, e[1] - np.cos(b) * .0150)], fill=(226, 64, 40) if i == 0 else PT, width=8) for i, b in enumerate(np.radians([-60, -30, 0, 30, 60]))]; d.text(q(e[0] - .0130, e[1] - .0020), 'E', font=ft(24), fill=PT, anchor='mm'); d.text(q(e[0] + .0130, e[1] - .0020), 'F', font=ft(24), fill=PT, anchor='mm'); b = np.radians(24); d.line([q(*e), q(e[0] + np.sin(b) * .0125, e[1] - np.cos(b) * .0125)], fill=(238, 70, 30), width=8)
    for x, col in ((.113, (30, 96, 44)), (.1235, (120, 74, 10)), (.134, (24, 44, 120))): d.rounded_rectangle((*q(x - .0038, .0425), *q(x + .0038, .0470)), 6, fill=col)
    G[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))
    # seat: grain, a piping seam along the side, slanted pleats, the edge of the passenger's part
    x0, y0, x1, y1 = PETAK['jok']; h, w = y1 - y0, x1 - x0; im = Image.new('L', (w * 4, h * 4), 0); d = ImageDraw.Draw(im); q = lambda z, s: ((4 + (z + .790) * 500) * 4, (4 + s * 500) * 4); [d.line([q(*p) for p in P], fill=255, width=6, joint='curve') for P in [[(-.400 + i * .024, .197), (-.330 + i * .026, .150), (-.262 + i * .026, .105)] for i in range(5)] + [[(-.735, .225), (-.70, .175), (-.60, .168), (-.50, .170), (-.44, .152), (-.36, .112)], [(-.112, .10), (-.118, .16), (-.112, .24)]]]
    c = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255; r = np.exp(.10 * bising(h, w, 2) + .07 * bising(h, w, 18)) * (1 - .62 * c) + .55 * np.roll(c, 1, 0) * (1 - c); G[y0:y1, x0:x1] = DASAR * np.clip(r, .2, 3)[..., None]
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L = aus(L); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_grand', [L], gambar(), size); print('p_grand:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} {np.arctan(a):.3f} rad', k, q)

if __name__ == '__main__': bangun(); simpan()
