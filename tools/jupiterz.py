# Builds the "Jupe Z 110" (key jupiterz), a sporty 110 cc underbone of 2006 to 2009 without a clutch lever, with cast wheels and a front disc (jalan-desa/assets/models/p_jupiterz.glb and .jpg), after photographs.
# Needs nothing outside the repository.
#
#   python -P tools/jupiterz.py  and then  python -P tools/cat_motor.py jupiterz        (--potong: the cut points for DUDUK.jupiterz in modif.js, --miring: what touches the road first, --daftar: triangles per part)
#
# Only the grips come from another model, the game's own "King 150" (p_mxking.glb, CC BY 4.0, see CREDITS.md). All else is built here in metres (nose at +z, y = 0 at the road, +x the left side)
# with the building blocks of tools/xsr.py, tools/satria.py and tools/xmax.py; wheels, chain, wear and the tiles of the picture follow tools/suprax.py. The cameras of seven photographs (both sides, front, rear, two from the front
# right, one from the rear right) were fitted together with the wheelbase (1.225 m) and the width of the handlebar (0.67 m) as known lengths. No maker's name is on the bike; colour and slashes are drawn for the game.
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

AD, AB = np.array([.279, .6125]), np.array([.287, -.6125])  # axles: y, z
CAT, PERAK, OREN = (.55, .060, .006, .3, .25), (.60, .61, .62, .3, .25), (.020, .021, .024, .3, .25)  # the paint: a warm red, and the two colours of the slashes, pale grey and graphite. Nothing else has this pair of roughness and metalness, tools/cat/jupiterz.json asks for it
PERISAI = (.36, .365, .38, .33, .2)  # silver plastic
PLASTIK, RANGKA, KARET, JOK, HITAM, KILAP, BAN = (.018, .018, .019, .6, 0), (.014, .014, .015, .42, .2), (.013, .013, .013, .9, 0), (.017, .017, .0175, .5, 0), (.004, .004, .004, .9, 0), (.012, .012, .013, .16, 0), X.BAN
COR, COR2, ALU, BAJA, KROM, PELEK = (.33, .335, .345, .40, .6), (.42, .425, .435, .34, .62), (.40, .40, .41, .36, .8), (.27, .27, .28, .42, .75), (.62, .62, .64, .13, .95), (.034, .034, .037, .34, .35)  # COR: the silver paint of engine, brackets and drums
KAKI = (.15, .15, .155, .38, .5)  # the legs of the fork
KALIPER, SENYAP = (.42, .29, .10, .38, .6), (.62, .62, .64, .131, .95)  # SENYAP: chrome too, but of the silencer: aus() finds it by its roughness
MERAH, AMBER, BENING, KACA, GAMBAR, CERMIN = (.40, .008, .008, .14, 0), (.62, .23, .035, .14, 0), (1., 1., 1., .08, 0), (.55, .57, .58, .12, .1), (1., 1., 1., .6, 0), (.62, .64, .66, .10, .75)
lebih = lambda P, d: np.array(P, float) + np.array(d, float)

# ---------- places in the picture (pixels): two treads on top, the painted panels and the leg shield from the side, silencer, dial, seat, one tile for all other parts ----------
NP, DASAR, SKALA, ZP, YP = 1024, .25, 440, -.985, 1.085  # picture size, brightness (linear) that means "no change", pixels per metre and upper left corner (z, y) of the chart of the paint
PETAK = dict(cat=(0, 216, 800, 632), kenalpot=(808, 344, 1024, 440), jam=(808, 216, 1024, 336), putih=(808, 564, 1024, 632), jok=(0, 640, 400, 784), umum=(0, 792, 1024, 1024))
def petak(n, a, b, s): x0, y0, x1, y1 = PETAK[n]; return np.column_stack([np.clip(x0 + 4 + np.asarray(a) * s, x0 + 2, x1 - 2), np.clip(y0 + 4 + np.asarray(b) * s, y0 + 2, y1 - 2)]) / NP

def kisi(R, M, t=.004, luar=(0, .55, 0), nama='kisi', sisi=(1, -1), belakang=PLASTIK):  # a skin over rows of points whose columns have finishes of their own (M, one per column); it is shaded as one surface across them
    R = np.array(R, float); a, b = R.shape[:2]; V = R.reshape(-1, 3); q = np.array([t_ for i in range(a - 1) for j in range(b - 1) for k in [i * b + j] for t_ in ([k, k + 1, k + b], [k + 1, k + b + 1, k + b])]); T = V[q]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); balik = (n * (T.mean(1) - luar)).sum() < 0
    if balik: q = q[:, ::-1]; n = -n
    N = np.zeros_like(V); [np.add.at(N, q[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; W, F, G = [], [], []; kol = np.tile(np.repeat(np.arange(b - 1), 2), a - 1)
    for m in dict.fromkeys(M):
        f = q[np.isin(kol, [j for j in range(b - 1) if M[j] == m])]; u, g = np.unique(f, return_inverse=True); F.append(g.reshape(-1, 3) + sum(map(len, W))); W.append(V[u]); G.append(np.tile(m, (len(u), 1)))
        for p, w in zip(V[u], N[u]): RATA.update({tuple(np.round(p * [s, 1, 1] * 1e5).astype(int)): w * [s, 1, 1] for s in sisi})
    o = sum(map(len, W)); W += [V, V - N * t]; G += [np.tile(belakang, (len(V), 1))] * 2; F.append(q[:, ::-1] + o + len(V)); e = [*range(b), *[i * b + b - 1 for i in range(1, a)], *range(a * b - 2, (a - 1) * b - 1, -1), *[i * b for i in range(a - 2, 0, -1)]]; E = np.array([t_ for i in range(len(e)) for p, r in [(e[i], e[(i + 1) % len(e)])] for t_ in ([p, r, p + len(V)], [r, r + len(V), p + len(V)])]); d = {(x, y) for f in q.tolist() for x, y in ((f[0], f[1]), (f[1], f[2]), (f[2], f[0]))}; F.append((E if (e[1], e[0]) in d else E[:, ::-1]) + o)
    W, F, G = np.vstack(W), np.vstack(F), np.vstack(G).astype(float)
    for s in sisi: out.append(dict(name=nama, V=W * [s, 1, 1], F=F if s > 0 else F[:, ::-1], mat=G, UV=np.tile(X.PUTIH, (len(W), 1)), roda=None))
def rapat_(P, n): P = np.array(P, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return np.column_stack([np.interp(np.linspace(0, s[-1], n), s, P[:, i]) for i in range(P.shape[1])])  # n points evenly along a line

# ---------- wheels: cast, five single spokes; disc in front, drum behind ----------
def roda(ax, R, w, rw, v0, nama, sudut):
    y, z = ax; i0 = len(out); k = 40; RP = .2225; H = R - RP; n = 10
    ling = lambda L, m, uv=None: _isi(nama, [[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for a in [i * len(L) + j] for t in ([a, a + 1, a + len(L)], [a + 1, a + 1 + len(L), a + len(L)])], m, uv)
    for s in (1, -1): p = ling([(x * s, r) for x, r in ((rw - .001, RP - .002), (rw + .003, RP + .004), (w * .95, RP + H * .30), (w, RP + H * .52), (w * .95, RP + H * .74))], BAN); arahkan(p, y, z, 0)
    tap = [(a * w, RP + H * b) for a, b in ((-.95, .74), (-.62, .925), (0, 1), (.62, .925), (.95, .74))]; s_ = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]; s_ /= s_[-1]; V, F, U = [], [], []; m = len(tap); per = k // n
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / k; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, v0 + .003 + .094 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    arahkan(ling([(-rw, RP - .001), (-rw - .0005, RP + .001), (-rw - .0005, RP - .006), (-rw + .004, RP - .0125), (-rw + .010, RP - .0165), (-.006, RP - .0230), (.006, RP - .0230), (rw - .010, RP - .0165), (rw - .004, RP - .0125), (rw + .0005, RP - .006), (rw + .0005, RP + .001), (rw, RP - .001)], PELEK), y, z, -1)
    ti = lambda a, r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)])
    for i in range(5):  # a spoke is a pair of slim rails with a slot between them; they part at the hub and run together at the rim
        a = np.radians(sudut + 72 * i); d = ti(a, 1) - ti(a, 0); q = np.cross(d, [1., 0, 0])
        for o in (1, -1):
            S = []
            for r, m, b, c in ((.026, .0115, .0080, .0190), (.060, .0125, .0062, .0170), (.110, .0120, .0056, .0145), (.160, .0100, .0060, .0130), (.186, .0085, .0080, .0125), (RP - .0185, .0125, .0135, .0118)): S.append([ti(a, r) + q * (o * m + b * u) + np.array([v * c, 0, 0]) for u, v in ((1, .5), (.55, 1), (-.55, 1), (-1, .5), (-1, -.5), (-.55, -1), (.55, -1), (1, -.5))])
            kulit(S, PELEK, nama)
        kulit([[ti(a, r) + q * (.013 * u) + np.array([v * .0075, 0, 0]) for u, v in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for r in (.150, .200)], PELEK, nama)
    putar((-.034, y, z), (1, 0, 0), [(0, 1e-9), (0, .026), (.005, .031), (.026, .033), (.042, .033), (.063, .031), (.068, .026), (.068, 1e-9)], PELEK, 18, nama)
    for p in out[i0:]: p['roda'] = ax
def geser_(i0, dy, dz):  # moves the parts made since i0
    for p in out[i0:]: p['V'] = p['V'] + np.array([0, dy, dz])
def rem():
    k = 40; i0 = len(out); xx = -.060  # the disc with its row of holes: rings and holes are geometry, the holes dark discs in both faces
    putar((xx, *AD), (-1, 0, 0), [(0, .083), (0, .110), (.0042, .110), (.0042, .083), (0, .083)], (.42, .42, .43, .30, .85), k, 'cakram')
    for i in range(20):
        a = i * 2 * np.pi / 20; [putar((xx - (.00435 if s else -.00015), AD[0] + r * np.sin(a + b), AD[1] + r * np.cos(a + b)), (-1 if s else 1, 0, 0), [(-.0006, .0032), (.0002, .0032), (.0002, 1e-9)], HITAM, 6, 'cakram') for r, b in ((.1035, 0), (.0905, .157)) for s in (1,)]
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (AD[1] + r_ * np.cos(a + b), AD[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.55), q(.060, -.24), q(.088, -.13), q(.088, .13), q(.060, .10), q(.026, .55)]), -.030, xx + .0025, BAJA, .002, 'dudukan'); c = q(.0865, 0); putar((xx - .003, c[1], c[0]), (-1, 0, 0), [(0, .0065), (.004, .0060), (.004, 1e-9)], BAJA, 6, 'baut')
    for p in out[i0:]: p['roda'] = AD
    # caliper behind the leg of the fork, on its bracket; both stand still
    j0 = len(out); C = bulat([(.498, .338), (.527, .346), (.549, .318), (.553, .270), (.538, .237), (.510, .232), (.492, .256), (.489, .305)], .012); lempeng(C, -.0480, -.0810, KALIPER, .004, 'kaliper'); [putar((-.081, yy, zz), (-1, 0, 0), [(0, .0165), (.006, .0160), (.008, .0135), (.008, 1e-9)], KALIPER, 14, 'kaliper') for yy, zz in ((.312, .519), (.268, .519))]; baut([(-.081, .334, .512), (-.081, .246, .526)], .006, BAJA, .006); lempeng(bulat([(.545, .335), (.572, .345), (.600, .270), (.590, .245), (.545, .262)], .006), -.066, -.074, COR, .002, 'kaliper'); geser_(j0, -.028, .000)
    putar((-.034, *AD), (-1, 0, 0), [(0, .024), (.030, .022), (.034, .016), (.034, 1e-9)], COR, 14, 'mur'); putar((.034, *AD), (1, 0, 0), [(0, .030), (.018, .030), (.022, .026), (.036, .020), (.036, 1e-9)], COR, 18, 'mur')
    # rear: brake drum on the right, sprocket on the left
    i0 = len(out); putar((-.030, *AB), (1, 0, 0), [(-.006, .066), (0, .0700), (.030, .0700), (.036, .058), (.048, .050), (.048, 1e-9)], PELEK, 26, 'tromol'); t = np.arange(72) * 2 * np.pi / 72; r = np.where(np.arange(72) % 2, .0705, .0755); lempeng(np.column_stack([AB[1] + r * np.cos(t), AB[0] + r * np.sin(t)]), .050, .0565, BAJA, .0012, 'gir'); baut([(.0565, AB[0] + .046 * np.sin(a), AB[1] + .046 * np.cos(a)) for a in np.arange(4) * np.pi / 2 + .4], .0075, BAJA, .005); [lempeng(bulat([(AB[1] + r_ * np.cos(a + b), AB[0] + r_ * np.sin(a + b)) for r_, b in ((.040, -.30), (.061, -.22), (.061, .22), (.040, .30))], .004), .0562, .0568, HITAM, .0002, 'gir', False) for a in np.arange(4) * np.pi / 2 + .4 + np.pi / 4]
    for p in out[i0:]: p['roda'] = AB
    putar((-.036, *AB), (-1, 0, 0), [(0, .0690), (.006, .0690), (.010, .065), (.014, .044), (.020, .038), (.026, .022), (.036, .020), (.038, 1e-9)], COR, 28, 'piring_rem'); j0 = len(out); lempeng(bulat([(-.555, .236), (-.540, .240), (-.532, .170), (-.542, .160), (-.552, .166)], .005), -.056, -.063, BAJA, .002, 'piring_rem'); pipa([(-.062, .168, -.541, .0032), (-.088, .176, -.33, .0032), (-.100, .196, -.10, .0032)], BAJA, 5, 'batang_rem'); pipa([(-.058, .222, -.560, .008), (-.066, .215, -.52, .0075), (-.074, .238, -.36, .0075)], RANGKA, 7, 'batang_rem')
    geser_(j0, 0, .0085); j0 = len(out)
    # the chain: two runs of links, dark, with a thin guard above
    for y0, y1 in ((.362, .345), (.212, .268)): lempeng([(-.632, y0 - .0065), (-.632, y0 + .0065), (-.085, y1 + .0065), (-.085, y1 - .0065)], .0475, .0590, (.11, .105, .095, .45, .6), .001, 'rantai')
    for y0, y1 in ((.362, .345), (.212, .268)): T = np.linspace(0, 1, 30); [baut([(.0590, y0 + (y1 - y0) * a, -.625 + .535 * a)], .0040, (.36, .35, .33, .35, .7), .0018) for a in T]
    lempeng(bulat([(-.705, .300), (-.690, .350), (-.655, .385), (-.60, .398), (-.30, .388), (-.225, .380), (-.225, .345), (-.30, .352), (-.60, .368), (-.640, .356), (-.668, .330), (-.680, .298)], .012), .062, .066, PLASTIK, .001, 'tutup_rantai'); lempeng(bulat([(-.690, .350), (-.655, .385), (-.60, .398), (-.225, .380), (-.225, .372), (-.60, .390), (-.655, .377), (-.684, .346)], .006), .040, .066, PLASTIK, .001, 'tutup_rantai'); geser_(j0, 0, .0085)

# ---------- fork and front mudguard ----------
GZ = lambda yy: .588 - .500 * (yy - .256)
def garpu():
    for s in (1, -1):
        L = lambda yy, r: (s * .083, yy, GZ(yy), r); pipa([L(.212, .010), L(.219, .0165), L(.30, .0185), L(.44, .0190), L(.455, .0205), L(.470, .0205), L(.474, .0140), L(.64, .0140)], COR2, 12, 'kaki_garpu'); lempeng(bulat([(GZ(.31), .312), (.612, .306), (.632, .294), (.632, .266), (.612, .254), (GZ(.24), .242)], .008), s * .068, s * .095, COR2, .004, 'kaki_garpu'); putar((s * .083, .462, GZ(.462)), (0, 1, -.500), [(-.012, .0215), (.014, .0215), (.016, .018)], RANGKA, 12, 'kaki_garpu')
        putar((s * .094, *AD), (s, 0, 0), [(0, .0145), (.004, .0145), (.004, .0105), (.012, .0098), (.012, 1e-9)], BAJA, 6, 'mur')
    pipa([(-.090, *AD, .0075), (.090, *AD, .0075)], BAJA, 8, 'as'); pipa([(0, .87, .205, .020), (0, .60, .390, .022)], RANGKA, 10, 'kepala'); kotak((0, .615, .408), (.196, .028, .055), 26, RANGKA, .006, 'segitiga')
    # mudguard: rows from the tip backwards (z and y of the crown, height of the lip, half width, half width of the flat crown); its sides run down over the fork
    T = np.array([(.784, .5760, .5735, .007, .003), (.766, .5900, .5745, .022, .009), (.728, .6130, .5755, .037, .016), (.680, .6360, .5765, .049, .022), (.622, .6550, .5770, .059, .027), (.566, .6655, .5745, .069, .032), (.530, .6670, .5700, .077, .037), (.508, .6640, .5540, .086, .042), (.494, .6600, .4760, .098, .046), (.462, .6500, .4690, .106, .050), (.430, .6340, .4720, .106, .050), (.402, .6080, .5150, .099, .046), (.384, .5850, .5500, .084, .040)]); R = []
    for z, y, l, w, c in T: h = y - l; e = float(landai(-.56, -.50, -z)) * .17; R.append([(x, yy, z + .10 * (y - yy) * (z < .50) * (z > .47)) for x, yy in ((-w, l), (-w * 1.0, l + h * .30), (-(c + (w - c) * (.80 + e)), l + h * .68), (-(c + (w - c) * (.36 + e * 1.8)), y - h * .075), (-c, y - .001), (0, y + .002), (c, y - .001), (c + (w - c) * (.36 + e * 1.8), y - h * .075), (c + (w - c) * (.80 + e), l + h * .68), (w, l + h * .30), (w, l))])
    lembar(R, CAT, .004, 'spatbor', luar=(0, .45, .50)); f = lambda i, s, d=.0012: lebih(R[i][10 if s > 0 else 0], (s * d, .004, 0))
    kulit([[(x, y - .10, z) for x, z in bulat([(-.062, .362), (.062, .362), (.050, .392), (-.050, .392)], .008, 2)] for y in (.60, .69)], HITAM, 'gelap')
    # the black splash guard behind the wheel
    R = [[(x * w, y, z - .010 * abs(x) ** 2 * 0 + .030 * abs(x) ** 2) for x in (-1, -.8, -.4, 0, .4, .8, 1)] for y, z, w in ((.620, .345, .060), (.560, .345, .068), (.482, .338, .072), (.400, .308, .070), (.317, .278, .062), (.262, .262, .052), (.244, .260, .040))]; lembar(R, PLASTIK, .003, 'kolong', luar=(0, .40, 0))

# ---------- handlebar cover with its two lamps, dial, controls ----------
ATASL = [(0, .944, .380), (.017, .950, .374), (.037, .968, .360), (.060, .981, .342), (.088, .988, .325), (.118, .990, .305), (.143, .988, .289), (.168, .985, .271)]  # upper and lower edge of the glass, from the middle outwards
BAWAHL = [(0, .885, .370), (.018, .884, .365), (.036, .883, .358), (.070, .886, .338), (.096, .900, .320), (.123, .922, .300), (.147, .953, .285), (.168, .984, .271)]
def kepala(m):
    o = (0, .960, .22); A = [np.array(p) for p in ATASL]
    # the V between the lamps: rows from the dial forward and down to its point
    R = []
    for (y, z), e in (((1.030, .222), (.136, 1.036, .222)), ((1.0405, .262), (.152, 1.018, .248)), ((1.0385, .300), (.165, .994, .268)), ((1.026, .330), (.118, .996, .304)), ((1.004, .354), (.088, .994, .324)), ((.980, .3705), (.060, .987, .342)), ((.957, .3805), (.030, .966, .364)), ((.945, .3825), (.006, .948, .379))):
        e = np.array(e); c = np.array([0, y, z]); q = [c * (1 - t) + e * t + np.array([0, h, h * .8]) for t, h in ((0, 0), (.30, .0035), (.58, .0045), (.62, .0005), (1, 0))]; R.append([p * [-1, 1, 1] for p in q[:0:-1]] + q)
    lembar(R, CAT, .004, 'batok', luar=(0, .95, .18))
    P = dict(V1=(.136, 1.036, .222), q=(.152, 1.018, .248), LH=(.168, .985, .271), G1=(.172, 1.030, .204), E3=(.206, 1.012, .190), E4=(.210, .955, .206), E5=(.198, .925, .172), X1=(.146, .926, .222), X2=(.066, .872, .285), X3=(0, .868, .295), LB1=(.123, .922, .300), LB0=(.147, .953, .285), LB2=(.070, .886, .338), LBm=(.036, .883, .358), LM=(0, .885, .370), h1=(.052, .880, .128), h0=(0, .878, .121), up=(.165, .994, .268))
    lipat({k: P[k] for k in ('V1', 'G1', 'E3', 'up', 'q', 'E4', 'LH')}, ['V1 G1 q', 'G1 E3 up q', 'E3 E4 LH up'], KILAP, o, b=.0028, tebal=.004, lembut=30, nama='batok_sisi')
    lipat({k: P[k] for k in ('LH', 'E4', 'E5', 'X1', 'X2', 'X3', 'LB0', 'LB1', 'LB2', 'LBm', 'LM', 'h1', 'h0')}, ['LH E4 X1 LB0', 'LB0 X1 LB1', 'LB1 X1 X2 LB2', 'LB2 X2 LBm', 'LBm X2 X3 LM', 'E4 E5 h1 X1', 'X1 h1 X2', 'X2 h1 h0 X3'], PLASTIK, o, utuh=True, b=.0028, tebal=.004, lembut=34, nama='batok_bawah')
    # rear side: black, in its middle a silver frame round the shield-shaped dial
    D = dict(V1=P['V1'], G1=P['G1'], E3=P['E3'], E5=P['E5'], h1=P['h1'], T=(.128, 1.028, .200), B=(.050, .945, .118), s1=(.186, .982, .160), s2=(.184, .936, .146), q=(.116, .922, .136)); lipat(D, ['V1 G1 T', 'G1 E3 s1 T', 'E3 E5 s2 s1', 'T s1 s2 q B', 'E5 h1 B q s2'], PLASTIK, (0, .965, .225), b=.0030, tebal=.003, lembut=20, nama='dasbor'); lipat(dict(B=(.050, .945, .118), B0=(0, .940, .115), h1=P['h1'], h0=P['h0']), ['B B0 h0 h1'], PLASTIK, (0, .92, .25), utuh=True, b=.0015, tebal=.003, lembut=30, nama='dasbor')
    lembar([[(x, 1.0345 - .06 * abs(x), .197 + .012 * (1 - abs(x) / .134)) for x in (-.134, -.067, 0, .067, .134)], [(x, 1.0315 + .015 * abs(x), .2185) for x in (-.134, -.067, 0, .067, .134)], [(x, 1.0180 - .10 * abs(x), .240) for x in (-.125, -.067, 0, .067, .125)], [(x, 1.0170 - .15 * abs(x), .300) for x in (-.105, -.067, 0, .067, .105)]], PLASTIK, .003, 'dasbor', luar=(0, .90, .22))  # closes the gap between the dial and the V, seen from the saddle
    J = dict(T=(.128, 1.028, .200), T0=(0, 1.046, .216), B=(.050, .945, .118), B0=(0, .940, .115), t=(.106, 1.018, .1895), t0=(0, 1.036, .2065), a=(.078, .988, .1610), b=(.034, .966, .1400), b0=(0, .960, .1340)); lipat(J, ['T T0 t0 t', 'T t a B', 'a b B', 'b b0 B0 B'], (.30, .305, .32, .34, .3), (0, .965, .25), utuh=True, b=.0020, tebal=.003, lembut=16, nama='bingkai')
    C = [(-.106, .0730), (-.055, .0850), (0, .0895), (.055, .0850), (.106, .0730), (.078, .0350), (.034, .0060), (0, -.0015), (-.034, .0060), (-.078, .0350)]; o2 = np.array([0, .961, .1350]); v = np.array([0, .086, .0820]); v /= np.linalg.norm(v); n = np.array([0, v[2], -v[1]]); T = lambda x, t, h: o2 + [-x, 0, 0] + v * t * 1.14 + n * h  # the face of the dial lies 4 mm deep in the frame
    kulit([[T(a, b, h) for a, b in ciut(C, d)] for h, d in ((-.012, .004), (-.0045, .001), (-.0040, .002))], KILAP, 'jam'); q = ciut(C, .002); p = _isi('jam', [T(a, b, -.0036) for a, b in q], X.telinga(q), GAMBAR, petak('jam', [.110 + a for a, b in q], [(.0920 - b) * 1.19 for a, b in q], 940)); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    # two lamps: each a bowl of bent mirrors four centimetres deep, in it a round reflector with its bulb and, further out, the amber bulb of the indicator; the clear glass is a sheet of its own (KACA_ASLI in modif.js)
    k = 1; rim = np.array([(.004, .954, .370), (.017, .958, .364), (.037, .975, .349), (.060, .987, .331), (.088, .994, .314), (.118, .995, .294), (.143, .992, .279), (.165, .985, .265), (.147, .955, .278), (.123, .924, .293), (.096, .902, .313), (.070, .888, .331), (.036, .885, .351), (.018, .886, .358), (.004, .887, .362)]); k = len(rim); c0 = np.array([.066, .934, .288])
    for s in (1, -1):
        R = [rim]
        for f, d in ((.86, .50), (.70, .85), (.52, 1.0)): R.append(np.array([[c0[0] + (p[0] - c0[0]) * f, c0[1] + (p[1] - c0[1]) * f, p[2] + (c0[2] - .33 * (p[0] - c0[0]) - p[2]) * d + .003 * (i % 2) * (f > .6)] for i, p in enumerate(rim)]))
        V = np.vstack(R + [c0[None] - [0, 0, .004]]) * [s, 1, 1]; F = np.array([t for j in range(3) for i in range(k) for a, b in [(j * k + i, j * k + (i + 1) % k)] for t in ([a, b, a + k], [b, b + k, a + k])] + [[3 * k + i, 3 * k + (i + 1) % k, 4 * k] for i in range(k)]); t = V[F]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); F = np.where((q[:, 2] < 0)[:, None], F[:, ::-1], F); G = np.tile(CERMIN, (len(V), 1)).astype(float); G[2 * k:, :3] = (.36, .37, .39)
        out.append(dict(name='lampu', V=V[F].reshape(-1, 3), F=np.arange(3 * len(F)).reshape(-1, 3), mat=G[F].reshape(-1, 5), UV=np.tile(X.PUTIH, (3 * len(F), 1)), roda=None))
        u = np.array([s * .16, -.06, 1.]); c = np.array([s * .064, .932, .289]); putar(c, u, [(.026, .0375), (.031, .0385), (.033, .0370), (.026, .0345), (.012, .0270), (.004, .0160), (.002, 1e-9)], CERMIN, 24, 'lampu'); putar(c, u, [(.002, .0085), (.018, .0085), (.021, .0060), (.021, 1e-9)], (.55, .56, .58, .16, .6), 12, 'lampu')
        c = np.array([s * .134, .965, .262]); u = np.array([s * .45, -.02, 1.]); putar(c, u, [(.012, .0205), (.015, .0212), (.016, .0195), (.006, .0140), (.002, 1e-9)], CERMIN, 18, 'lampu'); putar(c, u, [(.002, .0100), (.014, .0112), (.021, .0070), (.022, 1e-9)], AMBER, 14, 'sein')
    # column under the cover
    kulit([[(x, yy, z) for x, z in bulat([(-w, a), (w, a), (w * .8, b), (-w * .8, b)], .014, 3)] for yy, w, a, b in ((.900, .056, .150, .290), (.870, .052, .160, .296), (.835, .050, .176, .300))], PLASTIK, 'kolom')
    i0 = len(out)
    K = lambda *a: np.isin(m.komp, a) & m.ada
    for s, k in ((-1, 27), (1, 28)):  # the grip of the donor, its end brought to the end of the handlebar, swept back a little
        Q = m.V[m.F[K(k)]].reshape(-1, 3); e = Q[np.abs(Q[:, 0]) > np.abs(Q[:, 0]).max() - .01].mean(0); a, b = np.radians(5) * s, np.radians(1.5) * s
        def geser(V, e=e, s=s, a=a, b=b): d = (V - e) * [.90, .94, .94]; x, z = d[:, 0] * np.cos(a) - d[:, 2] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 2] * np.cos(a); return np.column_stack([s * .340 + x * np.cos(b) - d[:, 1] * np.sin(b), .984 + d[:, 1] * np.cos(b) + x * np.sin(b), .157 + z]) - V
        donor(m, K(k), geser, nama='gagang', mat=KARET); putar((s * .337, .984, .1565), (s, .02, -.10), [(0, .0158), (.009, .0158), (.012, .0125), (.012, 1e-9)], KARET, 12, 'gagang')
        kulit([[(s * x, y, z) for y, z in bulat([(.958 - a, .156 - a), (1.012 + a, .158 - a), (1.016 + a, .200 + a), (.952 - a, .202 + a)], .012, 3)] for x, a in ((.196, -.004), (.200, 0), (.232, 0), (.237, -.004))], PLASTIK, 'saklar'); kotak((s * .2080, .9905, .1550), (.020, .013, .006), 6, KILAP, .0015, 'saklar'); kotak((s * .2080, .9705, .1545), (.020, .010, .007), 6, (.62, .40, .05, .4, 0), .0015, 'saklar')
        if s < 0: Lv = kurva([(-.214, .966, .214), (-.236, .962, .236), (-.272, .958, .246), (-.318, .952, .248), (-.346, .951, .244)], 3); pipa(np.column_stack([Lv, np.interp(np.arange(len(Lv)), [0, 3, 11, 12], [.0075, .0062, .0052, .0082])]), ALU, 7, 'tuas'); lempeng(bulat([(.196, .990), (.236, .986), (.236, .956), (.196, .952)], .006), -.205, -.238, RANGKA, .004, 'tuas'); lempeng(bulat([(.206, 1.030), (.244, 1.026), (.244, .996), (.206, .996)], .005), -.184, -.232, RANGKA, .003, 'tabung_rem'); kotak((-.208, 1.031, .225), (.050, .006, .040), -6, RANGKA, .0015, 'tabung_rem')  # only a front brake lever, with the cup of its fluid: the clutch works by itself
        # mirror: bent stem, six-cornered shell and glass
        c = np.array([s * .318, 1.178, .215]); n = np.array([-s * .22, .04, -1.]); n /= np.linalg.norm(n); u = np.cross([0, 1., 0], n); u /= np.linalg.norm(u); u = u * np.sign(u[0] * s); v = np.cross(n, u); v = v * np.sign(v[1]); B = bulat([(-.056, .036, .022), (.044, .043, .026), (.074, .016, .024), (.062, -.028, .026), (.006, -.044, .024), (-.070, -.036, .022)], .02, 4); O = lambda k, h, d: [c + u * a + v * b + n * d for a, b in B * [k, h]]
        putar((s * .163, 1.060, .236), (0, 1, 0), [(0, .0125), (.012, .0115), (.014, .0085), (.024, .0085), (.026, .0055)], PLASTIK, 10, 'spion'); selang([(s * .163, 1.082, .236), (s * .167, 1.104, .234), (s * .192, 1.128, .230), (s * .236, 1.146, .224), c - u * .050 - n * .006 - v * .026], .0046, RANGKA, 7, 3); kulit([O(.30, .28, -.030), O(.66, .64, -.026), O(.92, .92, -.015), O(1, 1, -.003), O(1, 1, .001), O(.95, .94, .0035)], PLASTIK, 'spion'); kulit([O(.93, .91, 0), O(.92, .90, .0040)], (.50, .55, .60, .05, 1), 'cermin')
    selang([(-.205, .950, .215), (-.13, .905, .255), (-.050, .86, .30), (-.030, .72, .37)], .0040, KARET, 5); selang([(.200, .950, .205), (.12, .900, .250), (.045, .85, .30), (.030, .74, .37)], .0045, KARET, 5); geser_(i0, -.042, -.030); selang([(-.045, .60, .385), (-.088, .50, .400), (-.096, .43, .424), (-.092, .35, .462), (-.070, .312, .498)], .0036, KARET, 5); selang([(.045, .60, .385), (.080, .47, .395), (.088, .35, .46), (.075, .30, .56), (.050, .295, .612)], .0036, KARET, 5)

# ---------- front: two raised wings with a sunken black middle between them, leg panels, inner shield, black tunnel ----------
SISI_KAKI = [((.175, .712, .229), (.100, .664, .452)), ((.172, .670, .234), (.152, .632, .430)), ((.168, .620, .210), (.146, .585, .394)), ((.168, .560, .172), (.134, .532, .350)), ((.168, .499, .136), (.131, .483, .302)), ((.163, .430, .122), (.123, .413, .262)), ((.137, .366, .078), (.114, .355, .234)), ((.115, .318, .047), (.104, .300, .203)), ((.109, .262, .064), (.084, .240, .190)), ((.094, .200, .130), (.066, .185, .191)), ((.060, .157, .166), (.057, .153, .182))]  # rear and front edge of the leg panel, from its top to its pointed foot
def depan():
    # wings: from the blunt corner beside the bars to the nose; crest, flat upper face, crease, hollow band under it
    B0 = [np.array(p) for p in ((.066, .850, .300), (.096, .841, .269), (.187, .783, .210), (.178, .748, .223), (.175, .712, .229))]; B1 = [np.array(p) for p in ((.036, .700, .497), (.041, .694, .5005), (.047, .684, .500), (.066, .674, .474), (.100, .664, .452))]; R = []
    for t in np.linspace(0, 1, 9):
        a = [p * (1 - t) + q * t for p, q in zip(B0, B1)]; h = np.sin(np.pi * t); u = np.array([.55, .55, .45]); m = (a[1] + a[2]) / 2 + u * (.0045 + .0085 * h); a[1] = a[1] + u * .004 * h; a[2] = a[2] + np.array([.8, .1, .5]) * .007 * h; a[3] = a[3] + np.array([.6, -.2, .4]) * (.004 * h - .006 * (1 - t)); a[4] = a[4] + np.array([.8, 0, .5]) * .010 * h + np.array([.0035, -.0060, .0030])
        R.append([a[0] * [.80, 1, 1] + [0, -.012, -.006], a[0], a[1], m, a[2], a[3], a[4]])
    kisi(R, [CAT] * 6, .004, (0, .62, .15), 'sayap')
    # black middle, two centimetres deep between them
    R = []
    for (y, z), e in (((.856, .262), (.056, .842, .292)), ((.832, .318), (.052, .815, .330)), ((.782, .392), (.044, .768, .396)), ((.728, .458), (.034, .718, .463)), ((.696, .490), (.030, .688, .490)), ((.672, .486), (.040, .666, .480))): e = np.array(e); c = np.array([0, y, z]); q = [c + [0, .004, .004], c * .55 + e * .45 + [0, .003, .003], c * .40 + e * .60 + [0, -.003, -.003], e]; R.append([p * [-1, 1, 1] for p in q[:0:-1]] + q)
    lembar(R, KILAP, .004, 'tutup_depan', luar=(0, .70, .15)); kotak((0, .60, .385), (.110, .14, .05), 24, HITAM, .01, 'gelap')
    # leg panels: a sharp crease from the shoulder to the foot, a shallow hollow in front of it
    R = []
    for i, (a, b) in enumerate(SISI_KAKI):
        a, b = np.array(a), np.array(b); w = np.linalg.norm(b - a); u = np.array([.80, .02, .55]); k = min(1, w / .10); q = lambda t, h: a + (b - a) * t + u * h * k; e = float(np.interp(i, [0, 3, 10], [.30, .46, .55])); R.append([a, q(.10, .0035), q(e, .0125), q(e + .06, .0095), q((e + 1) / 2, .0065), q(.94, .004), b])
    R[0] = [p + np.array([-.009, .012, -.004]) for p in R[0]]; kisi(R, [CAT] * 6, .004, (0, .50, .10), 'panel_kaki')
    for s in (1, -1): lembar([[np.array(b) * [s, 1, 1], np.array(b) * [s * .66, 1, 1] + [0, .004, -.040]] for a, b in SISI_KAKI[1:-1]], CAT, .003, 'panel_kaki', luar=(0, .45, .08))
    # inner side: black, from the outer edge to the tunnel
    L = [((.096, .838, .269), (.034, .846, .238)), ((.187, .781, .210), (.036, .800, .240)), ((.178, .748, .223), (.036, .765, .250)), ((.175, .712, .229), (.040, .725, .246)), ((.170, .640, .222), (.054, .665, .196)), ((.168, .560, .172), (.070, .592, .140)), ((.168, .499, .136), (.092, .532, .078)), ((.163, .430, .122), (.098, .470, .055))]; R = [[np.array(a) + [-.003, 0, -.001], np.array(a) * .65 + np.array(b) * .35 + [0, 0, .010], np.array(a) * .3 + np.array(b) * .7 + [0, 0, .006], np.array(b)] for a, b in L]; [lembar([[p * [s, 1, 1] for p in r] for r in R], PLASTIK, .003, 'perisai', luar=(0, .60, .60)) for s in (1, -1)]
    # tunnel: one black skin from the wall of the seat box over the step and up to the column
    J = [((-.150, .640), .066, (-.176, .636), .088), ((-.160, .590), .068, (-.190, .588), .092), ((-.163, .548), .070, (-.186, .530), .098), ((-.140, .526), .070, (-.150, .497), .100), ((-.100, .511), .068, (-.105, .483), .0985), ((-.053, .507), .066, (-.045, .474), .097), ((0, .516), .062, (.020, .478), .096), ((.051, .539), .058, (.075, .500), .094), ((.089, .576), .055, (.120, .548), .084), ((.115, .613), .053, (.150, .590), .073), ((.150, .678), .050, (.188, .662), .058), ((.182, .738), .046, (.216, .728), .052), ((.193, .770), .044, (.220, .772), .050), ((.172, .806), .044, (.210, .806), .050), ((.146, .850), .044, (.196, .850), .052), ((.128, .878), .046, (.185, .878), .053), ((.126, .900), .040, (.185, .900), .048)]; R = []
    for (z, y), w, (ze, ye), xe in J: R.append([(-xe, ye, ze), (-(w * .45 + xe * .55), y * .62 + ye * .38, z * .62 + ze * .38), (-w * .72, y - .0015, z + .001), (-w * .25, y, z), (w * .25, y, z), (w * .72, y - .0015, z + .001), (w * .45 + xe * .55, y * .62 + ye * .38, z * .62 + ze * .38), (xe, ye, ze)])
    lembar(R, PLASTIK, .004, 'tengah', luar=(0, .45, .60)); kotak((0, .60, .215), (.070, .30, .05), 30, HITAM, .01, 'gelap'); kotak((0, .450, -.02), (.170, .035, .16), 0, HITAM, .008, 'gelap')
    putar((-.0525, .720, .190), (-.80, .25, -.75), [(-.014, .0145), (.003, .0140), (.005, .0125), (.005, .0090), (.003, .0085), (.003, 1e-9)], KROM, 18, 'kunci'); kotak((-.0560, .7212, .1868), (.0028, .015, .004), -15, HITAM, .0006, 'kunci'); putar((0, .5165, -.105), (0, 1, .1), [(-.004, .0100), (.003, .0095), (.004, .006), (.002, .0055), (.002, 1e-9)], BAJA, 12, 'baut'); pipa([(-.012, .744, .190, .0033), (-.012, .738, .170, .0033), (.012, .738, .170, .0033), (.012, .744, .190, .0033)], BAJA, 5, 'gantungan_tas')

# ---------- side covers: a long blade from the leg panel to the pointed tail ----------
ATAS = [(-.911, .784, .020), (-.863, .750, .060), (-.819, .722, .082), (-.722, .698, .100), (-.642, .669, .110), (-.552, .636, .116), (-.475, .601, .119), (-.431, .583, .120), (-.353, .564, .118), (-.286, .540, .114), (-.208, .514, .108), (-.156, .492, .104), (-.105, .478, .101), (-.030, .4685, .0985)]  # upper and lower edge: z, y, x from the tail to the front
BAWAH = [(-.898, .756, .022), (-.834, .701, .078), (-.793, .650, .094), (-.752, .625, .108), (-.699, .602, .116), (-.641, .573, .121), (-.574, .541, .125), (-.507, .514, .127), (-.440, .488, .127), (-.360, .462, .124), (-.295, .441, .121), (-.187, .421, .114), (-.136, .409, .110), (-.078, .391, .106), (-.030, .374, .104)]
def badan():
    n = 25; s = np.linspace(0, 1, n); f = lambda L: np.column_stack([np.interp(s, [(p[0] - L[0][0]) / (L[-1][0] - L[0][0]) for p in L], np.array(L)[:, i]) for i in range(3)]); A, B = f(ATAS), f(BAWAH); R = []
    for i, t in enumerate(s):  # columns: rim, upper face, the crease, lower face that tucks in, rim
        c = float(np.interp(t, [0, .3, .7, 1], [.55, .46, .42, .44])); g = float(np.interp(t, [0, .10, .25, .55, .85, 1], [.002, .009, .015, .019, .013, .006])); baris = []
        for q, h in ((0, 0), (.06, .30), (c * .55, .80), (c, 1), (c + .05, .93), ((1 + c) / 2 + .04, .55), (.95, .16), (1, 0)): p = A[i] * (1 - q) + B[i] * q; baris.append((p[2] + g * h, p[1], p[0]))
        R.append(baris)
    kisi(R, [CAT] * 7, .004, (0, .58, -.42), 'badan')
    # in front it parts into two prongs that run under the leg panel, with a dark opening between them
    U = [[(.0985, .4685, -.030), (.1100, .452, -.030), (.1080, .432, -.030)], [(.0990, .474, .031), (.1110, .462, .031), (.1080, .446, .031)], [(.1060, .492, .080), (.1180, .482, .080), (.1150, .464, .080)], [(.1500, .508, .142), (.1600, .493, .144), (.1570, .470, .144)]]; W = [[(.1080, .420, -.030), (.1120, .402, -.030), (.1040, .374, -.030)], [(.1090, .399, .038), (.1140, .380, .038), (.1060, .350, .038)], [(.1220, .374, .090), (.1260, .358, .090), (.1160, .332, .085)]]
    for s_ in (1, -1):
        for L in (U, W): kisi_ = lembar([[np.array(p) * [s_, 1, 1] for p in r] for r in L], CAT, .004, 'cabang', luar=(0, .42, 0))
        lembar([[(s_ * .1080, .436, -.034), (s_ * .1075, .412, -.034)], [(s_ * .095, .470, .031), (s_ * .095, .380, .031)], [(s_ * .100, .496, .100), (s_ * .100, .345, .100)]], PLASTIK, .003, 'celah', luar=(0, .42, 0)); lembar([[(s_ * .1072, .482, -.1000), (s_ * .1205, .444, -.0990), (s_ * .1100, .396, -.0930)], [(s_ * .1072, .4815, -.0980), (s_ * .1205, .4435, -.0970), (s_ * .1100, .3955, -.0910)]], HITAM, .0006, 'sambungan', luar=(0, .44, -.1)); putar((s_ * .1140, .4030, -.0780), (s_, -.1, 0), [(-.004, .0125), (.0030, .0125), (.0030, .0085), (.0055, .0085), (.0065, .0065), (.0045, .0040), (.0045, 1e-9)], BAJA, 12, 'baut')
        lembar([[(s_ * (x - .001), y + .001, z), (s_ * .070, y + .016, z)] for z, y, x in BAWAH[2:12]], PLASTIK, .003, 'badan_bawah', luar=(0, .68, -.5))
    # black cover below the blade, with two ribs and the battery box
    P = bulat([(-.445, .484), (-.407, .474), (-.295, .438), (-.187, .420), (-.090, .392), (-.078, .384), (-.080, .345), (-.200, .330), (-.352, .326), (-.372, .392), (-.418, .437)], .008); lempeng(P, .070, .1040, PLASTIK, .006, 'tutup_bawah'); lempeng([(z, -1) if 0 else (z, y) for z, y in P], -.1040, -.070, PLASTIK, .006, 'tutup_bawah')
    for s_ in (1, -1): [lempeng(bulat([(-.365, y0), (-.120, y0 - .062), (-.120, y0 - .070), (-.352, y0 - .012)], .002), s_ * .1035, s_ * .1075, PLASTIK, .0015, 'tutup_bawah', False) for y0 in (.440, .418)]
    kotak((0, .590, -.55), (.17, .050, .34), 20, HITAM, .01, 'gelap')
    # wall under the seat
    lempeng(bulat([(-.158, .636), (-.172, .534), (-.215, .508), (-.330, .548), (-.450, .592), (-.500, .636), (-.360, .628)], .008), -.090, .090, PLASTIK, .006, 'bak')

def buntut():
    T = [(-.918, .789, .012, .782), (-.905, .7885, .024, .779), (-.888, .785, .038, .768), (-.863, .778, .060, .750), (-.819, .766, .082, .722), (-.770, .750, .092, .710), (-.722, .735, .100, .698), (-.660, .708, .108, .676), (-.60, .676, .1125, .654), (-.54, .640, .1150, .6305), (-.48, .6035, .1165, .6020), (-.43, .578, .1175, .5815)]; baris = lambda q: [[(-w, e, z), (-w * .93, e * .45 + y * .55, z), (-w * .74, y - .002, z), (-w * .3, y, z), (w * .3, y, z), (w * .74, y - .002, z), (w * .93, e * .45 + y * .55, z), (w, e, z)] for z, y, w, e in q]; lembar(baris(T[3:]), CAT, .004, 'ekor_atas', luar=(0, .55, -.6)); lembar(baris(T[:4]), PLASTIK, .004, 'ekor_ujung', luar=(0, .60, -.6)); lembar([[(-.012, .782, -.918), (0, .789, -.919), (.012, .782, -.918)], [(-.022, .756, -.898), (0, .752, -.901), (.022, .756, -.898)]], PLASTIK, .003, 'ekor_ujung', luar=(0, .76, -.7))
    # tail lamp: red in the middle, clear at both sides with an amber bulb behind
    M = [(0, .752, -.9005), (0, .728, -.8985), (0, .702, -.8880), (0, .672, -.8620)]; E = [(.030, .748, -.8920), (.046, .726, -.8860), (.050, .700, -.8750), (.036, .670, -.8540)]; lembar([[np.array(e) * [-1, 1, 1], np.array(m) * .45 + np.array(e) * [-.55, .55, .55] + [0, 0, -.002], np.array(m) * .45 + np.array(e) * .55 + [0, 0, -.002], np.array(e)] for m, e in zip(M, E)], MERAH, .004, 'lampu_belakang', luar=(0, .71, -.75)); [pipa([(-w, y, z, .0009), (0, y, z2, .0009), (w, y, z, .0009)], (.55, .03, .03, .12, 0), 4, 'lampu_belakang') for y, w, z, z2 in ((.738, .038, -.8895, -.9000), (.715, .048, -.8812, -.8945), (.688, .043, -.8655, -.8770))]
    a = np.array([(.031, .7475, -.8915), (.050, .7330, -.8735), (.068, .7200, -.8540), (.082, .7010, -.8360), (.0925, .6700, -.8130)]); b = np.array([(.0365, .6690, -.8535), (.050, .6645, -.8480), (.065, .6600, -.8380), (.078, .6560, -.8260), (.088, .6510, -.8090)]); P, Q = rapat_(a, 11), rapat_(b, 11); m = (P + Q) / 2 + np.linspace(.004, .010, 11)[:, None] * [1, 0, -.5]
    for s in (1, -1): lembar([[p * [s, 1, 1] for p in (P[i], (P[i] + m[i]) / 2 + [.003, .002, -.002], m[i], (Q[i] + m[i]) / 2 + [.003, -.002, -.002], Q[i])] for i in range(11)], (.40, .41, .42, .10, .35), .004, 'lampu_belakang', luar=(0, .71, -.70)); [pipa([(*((P[i] * .90 + m[i] * .10 + [.0014, 0, -.001]) * [s, 1, 1]), .0011), (*((m[i] + [.0016, 0, -.001]) * [s, 1, 1]), .0014), (*((Q[i] * .90 + m[i] * .10 + [.0014, 0, -.001]) * [s, 1, 1]), .0011)], (.74, .76, .78, .10, .1), 4, 'lampu_belakang') for i in (1, 3, 5, 7, 9)]; c = m[6] * [s, 1, 1]; putar(c + [s * .0005, 0, -.0005], (s * .7, 0, -.8), [(-.002, .0150), (.0010, .0140), (.0024, .0090), (.0028, 1e-9)], AMBER, 14, 'sein')
    # black mudguard with the holder of the plate
    L = [((-.800, .665), (-.735, .640), .078), ((-.822, .640), (-.752, .612), .072), ((-.851, .604), (-.785, .570), .064), ((-.876, .560), (-.812, .535), .058), ((-.893, .520), (-.840, .505), .053), ((-.912, .475), (-.874, .462), .048), ((-.937, .430), (-.905, .425), .043), ((-.976, .384), (-.955, .386), .036)]; R = []
    for (z, y), (zi, yi), w in L: R.append([(-w, yi, zi), (-w * .97, y * .6 + yi * .4, z * .6 + zi * .4), (-w * .80, y, z), (-w * .3, y + .001, z - .003), (w * .3, y + .001, z - .003), (w * .80, y, z), (w * .97, y * .6 + yi * .4, z * .6 + zi * .4), (w, yi, zi)])
    lembar(R, PLASTIK, .004, 'spatbor_blk', luar=(0, .62, -.60)); kotak((0, .648, -.832), (.150, .030, .030), -20, PLASTIK, .004, 'pelat'); lembar([[(x, y, z) for x in (-.055, .055)] for y, z in ((.640, -.862), (.590, -.884), (.545, -.902))], PLASTIK, .003, 'pelat', luar=(0, .60, -.7)); kotak((0, .600, -.866), (.090, .030, .024), -24, PLASTIK, .004, 'pelat')
    lembar([[(x, y, z) for x in (-.060, -.02, .02, .060)] for z, y in ((-.740, .640), (-.64, .610), (-.55, .597), (-.45, .570), (-.37, .520), (-.32, .450), (-.300, .390), (-.302, .340))], PLASTIK, .004, 'kolong_blk', luar=(0, .30, -.62))
    for s in (1, -1): putar((s * .074, .628, -.782), (s, 0, 0), [(-.002, .0085), (.004, .0080), (.005, .006), (.004, .0035), (.004, 1e-9)], BAJA, 12, 'baut')
    # grab rail: two flat silver blades that rise to the rear and meet in a short bow over the tail
    G = np.array([(.1150, .7060, -.7220, .010, .0055), (.1180, .7180, -.7400, .016, .0060), (.1120, .7400, -.7680, .017, .0060), (.0980, .7660, -.8020, .016, .0060), (.0800, .7860, -.8280, .014, .0070), (.0580, .7990, -.8440, .012, .0085), (.0300, .8060, -.8480, .010, .0100), (0, .8080, -.8480, .010, .0100)]); G = np.vstack([G, (G * [-1, 1, 1, 1, 1])[-2::-1]]); d = np.gradient(G[:, :3], axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; R = []
    for g, t in zip(G, d): k = g[:3] - [0, g[1] * .5 + .33, -.66]; k = k * [1, .35, 1]; k -= t * (k @ t); k /= np.linalg.norm(k); v = np.cross(t, k); v = v * np.sign(v[1] if abs(v[1]) > .2 else 1); R.append([g[:3] + v * g[3] * a + k * g[4] * b for a, b in ((1, .3), (.72, 1), (-.72, 1), (-1, .3), (-1, -.3), (-.72, -1), (.72, -1), (1, -.3))])
    n_ = len(R) // 2; R = R[:n_ + 1] + [[q * [-1, 1, 1] for q in r] for r in R[:n_][::-1]]; kulit(R, ALU, 'behel')

# ---------- seat: long and low, rising to the rear in one sweep ----------
def jok():
    top = garis([(-.795, .756), (-.785, .768), (-.753, .779), (-.720, .7765), (-.675, .7705), (-.570, .757), (-.466, .7385), (-.395, .724), (-.325, .7135), (-.237, .709), (-.190, .708), (-.160, .7035), (-.130, .694), (-.108, .675), (-.099, .652)]); bot = garis([(-.795, .748), (-.785, .738), (-.747, .716), (-.689, .699), (-.609, .668), (-.520, .637), (-.420, .613), (-.354, .608), (-.217, .617), (-.151, .626), (-.111, .637), (-.099, .646)]); wid = garis([(-.795, .040), (-.785, .058), (-.760, .076), (-.70, .092), (-.62, .104), (-.54, .112), (-.45, .119), (-.36, .121), (-.27, .114), (-.20, .101), (-.15, .085), (-.12, .066), (-.105, .048), (-.099, .036)])
    zz = [-.795, -.785, -.77, -.745, -.70, -.65, -.60, -.55, -.50, -.45, -.40, -.35, -.30, -.25, -.21, -.18, -.155, -.135, -.12, -.109, -.102, -.099]; a = np.radians([-90, -20, 2, 16, 32, 50, 68, 90]); a = np.r_[a, np.pi - a[-2:0:-1]]; R = []
    for z in zz: t, b, w = top(z), bot(z), wid(z); c = b + .40 * (t - b); sn, cs = np.sin(a), np.cos(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.8), c - (c - b) * np.abs(sn) ** .55); x = w * np.sign(cs) * np.abs(cs) ** (2 / 2.8) * np.where(sn < 0, .985, 1); x[np.abs(cs) < 1e-9] = 0; R.append(np.column_stack([x, y, np.full(len(a), z)]))
    p = kulit(R, JOK, 'jok'); n = len(a); s = np.array([np.r_[0, np.cumsum(np.linalg.norm(np.diff(r[:8], axis=0), axis=1))] for r in R]); s = np.array([np.r_[q, q[6:0:-1]] for q in s]); p['UV'][:len(zz) * n] = petak('jok', np.repeat(np.array(zz) + .795, n), s.ravel(), 540); p['UV'][len(zz) * n:] = petak('jok', [0, .708], [0, 0], 540)
    lembar([[(-w, y, z), (0, y + .004, z), (w, y, z)] for z, y, w in ((-.73, .716, .078), (-.54, .645, .106), (-.35, .608, .112), (-.15, .628, .078))], PLASTIK, .008, 'jok', luar=(0, .9, -.4))

# ---------- swing arm, shock absorbers, silver brackets with the passenger's pegs, stands, pedals ----------
def rangka():
    lempeng(bulat([(-.255, .360), (-.200, .380), (-.120, .372), (-.120, .240), (-.165, .200), (-.240, .205), (-.262, .28)], .015), -.070, .070, RANGKA, .006, 'rangka'); kotak((0, .435, -.10), (.13, .07, .20), 0, HITAM, .01, 'gelap')
    for s in (1, -1):
        X.pita([(-.222, .298, -.222, .254, s * .090), (-.30, .306, -.30, .266, s * .092), (-.48, .307, -.48, .267, s * .095), (-.585, .308, -.585, .264, s * .097), (-.668, .300, -.668, .266, s * .097)], .020, COR2, .004, nama='lengan'); putar((s * .097, *AB), (s, 0, 0), [(0, .0145), (.004, .0145), (.004, .0105), (.013, .0100), (.013, 1e-9)], BAJA, 6, 'mur'); lempeng(bulat([(-.655, .300), (-.584, .302), (-.584, .272), (-.655, .274)], .004), s * .0965, s * .0995, ALU, .001, 'setelan'); pipa([(s * .098, .287, -.640, .0045), (s * .098, .287, -.692, .0040)], BAJA, 6, 'setelan')
        # shock: black spring round the damper, silver foot
        A, B = np.array([s * .112, .497, -.525]), np.array([s * .112, .318, -.606]); q = lambda t, r: (*(A + (B - A) * t), r); d = (B - A) / np.linalg.norm(B - A); u = np.cross(d, [1., 0, 0]); w = np.cross(d, u); pipa([q(-.10, .012), q(-.07, .0215), q(.21, .0215), q(.22, .0120), q(.55, .0120), q(.80, .0120)], KROM, 12, 'peredam'); pipa([q(.78, .0205), q(.82, .0205), q(.835, .0165), q(.90, .0155), q(.915, .012), q(.98, .012)], COR2, 12, 'peredam')
        t = np.linspace(0, 1, 7 * 9 + 1); K = [A + (B - A) * (.23 + .55 * k) + .0190 * (u * np.cos(k * 7 * 2 * np.pi) + w * np.sin(k * 7 * 2 * np.pi)) for k in t]; pipa(np.column_stack([K, np.full(len(K), .0042)]), RANGKA, 4, 'pegas'); putar(B - [s * .014, 0, 0], (s, 0, 0), [(0, .0165), (.020, .0165), (.022, .0110), (.031, .0105), (.033, .008), (.033, 1e-9)], COR2, 12, 'peredam'); putar(A - [s * .014, 0, 0], (s, 0, 0), [(0, .0145), (.024, .0145), (.026, .0100), (.032, .0095), (.032, 1e-9)], RANGKA, 10, 'peredam')
        # bracket: a bent silver hook that carries the passenger's peg, with a long window, on a black arm
        lempeng(bulat([(-.232, .352), (-.215, .330), (-.300, .292), (-.420, .296), (-.452, .318), (-.440, .340), (-.330, .330)], .008), s * .090, s * .104, RANGKA, .003, 'penyangga')
        P = bulat([(-.410, .446, .006), (-.392, .430, .012), (-.366, .404, .012), (-.363, .384, .012), (-.392, .346, .02), (-.424, .312, .010), (-.446, .306, .008), (-.462, .322, .008), (-.476, .352, .010), (-.504, .386, .006), (-.494, .396, .006), (-.452, .380, .012), (-.430, .372, .012), (-.421, .388, .012), (-.421, .420, .012)], .01); lempeng(P, s * .102, s * .124, COR2, .004, 'penyangga'); lempeng(bulat([(-.404, .420), (-.382, .398), (-.378, .386), (-.398, .358), (-.412, .366)], .005), s * .1232, s * .1246, HITAM, .0002, 'penyangga', False)
        putar((s * .100, .276, -.236), (s, 0, 0), [(-.001, .0135), (.003, .0130), (.003, .0090), (.006, .0085), (.006, 1e-9)], BAJA, 12, 'mur'); kotak((s * .126, .330, -.440), (.026, .028, .028), 30, BAJA, .004, 'pijakan_belakang'); V = np.array([[s * .138, .338, -.440], [s * .152, .404, -.530]]); d = (V[1] - V[0]) / np.linalg.norm(V[1] - V[0]); u = np.cross(d, [0, .6, .8]); u /= np.linalg.norm(u); w = np.cross(d, u); kulit([[V[0] + (V[1] - V[0]) * t_ + u * a * k + w * b * k for a, b in bulat([(-.011, -.018), (.011, -.018), (.011, .018), (-.011, .018)], .005, 2)] for t_, k in ((0, .85), (.06, 1), (.94, 1), (1, .85))], KARET, 'pijakan_belakang'); [kulit([[V[0] + (V[1] - V[0]) * (t_ + e) + u * a * k + w * b * k for a, b in bulat([(-.011, -.018), (.011, -.018), (.011, .018), (-.011, .018)], .005, 2)] for e, k in ((-.016, 1.0), (0, 1.12), (.016, 1.0))], KARET, 'pijakan_belakang') for t_ in np.linspace(.14, .86, 6)]
        # rider's peg on a bar under the engine
        j0 = len(out); pipa([(s * .075, .222, -.055, .010), (s * .110, .232, -.052, .010), (s * .152, .272, -.046, .010)], RANGKA, 8, 'pijakan'); pipa([(s * .144, .277, -.046, .0120), (s * .148, .277, -.046, .0185), (s * .228, .283, -.046, .0175), (s * .233, .283, -.046, .0120)], KARET, 12, 'pijakan'); [putar((s * h, .2775 + (h - .15) * .07, -.046), (s, .07, 0), [(0, .0182), (.002, .0200), (.004, .0182)], KARET, 12, 'pijakan') for h in (.156, .170, .184, .198, .212)]; geser_(j0, -.026, -.108)
    pipa([(-.094, *AB, .0075), (.10, *AB, .0075)], BAJA, 8, 'as'); kotak((0, .284, -.300), (.180, .040, .035), 0, RANGKA, .004, 'lengan'); pipa([(-.106, .276, -.236, .009), (.106, .276, -.236, .009)], RANGKA, 8, 'rangka')
    j0 = len(out)
    # stands, folded for the ride, with the spring
    pipa([(-.10, .195, -.180, .010), (.10, .195, -.180, .010)], RANGKA, 8, 'standar')
    for s in (1, -1): pipa([(s * .070, .195, -.180, .0110), (s * .074, .172, -.290, .0100), (s * .078, .160, -.405, .0100)], RANGKA, 8, 'standar'); kotak((s * .080, .157, -.416), (.034, .010, .030), 8, RANGKA, .002, 'standar')
    pipa([(.104, .206, -.110, .0085), (.110, .186, -.200, .0078), (.113, .176, -.330, .0070), (.122, .180, -.355, .0070)], RANGKA, 7, 'standar'); pipa([(-.062, .222, -.215, .0055), (-.068, .186, -.330, .0055)], (.35, .24, .08, .4, .6), 6, 'per'); geser_(j0, -.018, -.050); j0 = len(out)
    # brake pedal on the right; the shift lever on the left with a pad for the toe and one for the heel
    P = kurva([(-.100, .200, -.120), (-.116, .176, -.070), (-.140, .166, .010), (-.160, .176, .070), (-.164, .206, .090), (-.164, .232, .084)], 3); pipa(np.column_stack([P, np.full(len(P), .0066)]), KROM, 8, 'pedal'); kotak((-.166, .240, .076), (.048, .011, .040), -8, KROM, .003, 'pedal'); [kotak((-.166, .2465, .076 + a), (.042, .003, .004), -8, BAJA, .0008, 'pedal') for a in (-.012, -.004, .004, .012)]; geser_(j0, -.004, -.056); j0 = len(out)
    P = kurva([(.152, .214, .124), (.142, .204, .090), (.132, .214, .045), (.128, .226, .000), (.134, .222, -.060), (.142, .230, -.115), (.150, .252, -.142)], 3); pipa(np.column_stack([P, np.full(len(P), .0062)]), RANGKA, 7, 'pedal'); putar((.108, .226, .004), (1, 0, 0), [(0, .009), (.022, .009), (.026, .012), (.036, .012), (.036, 1e-9)], BAJA, 10, 'pedal'); [putar((.140, y, z), (1, 0, 0), [(0, .0085), (.002, .0105), (.034, .0105), (.036, .0085), (.036, 1e-9)], KARET, 10, 'pedal') for y, z in ((.216, .128), (.258, -.146))]; geser_(j0, -.004, -.100)

# ---------- engine: one cylinder that lies almost flat, silver covers ----------
def mesin():
    j0 = len(out)
    lempeng(bulat([(-.140, .370), (-.080, .400), (.040, .398), (.092, .360), (.100, .300), (.080, .236), (-.03, .222), (-.125, .240), (-.145, .30)], .02), -.074, .076, COR, .008, 'karter'); [kulit([[(x, .232 - .006 * abs(k), z) for x, z in ((-.05, .07), (-.05, -.10), (-.046, -.10), (-.046, .07))] if 0 else [(k * .018 - .002, .228 + d, .075), (k * .018 + .002, .228 + d, .075), (k * .018 + .002, .222 + d, -.09), (k * .018 - .002, .222 + d, -.09)] for d in (0, -.010)], COR, 'karter') for k in range(-3, 4)]
    # right: round clutch cover at the back, a raised square one with the oil filler before it
    j1 = len(out); P = bulat([(-.152, .300), (-.142, .362), (-.110, .386), (-.055, .386), (-.008, .368), (.022, .334), (.028, .286), (.012, .246), (-.055, .215), (-.120, .218), (-.150, .250)], .022, 4); lempeng(P, -.072, -.100, COR, .004, 'tutup_mesin', False); lempeng(ciut(P, .006), -.099, -.116, COR2, .009, 'tutup_mesin', False); baut([(-.1005, y, z) for z, y in ciut(P, .0038)[::5]], .0058, BAJA, .007)
    c = (-.108, .2740, -.0800); putar(c, (-1, 0, 0), [(0, .060), (.014, .058), (.021, .053), (.0225, .050), (.0225, .031), (.0200, .029), (.0200, .026), (.0225, .024), (.0225, 1e-9)], COR2, 34, 'kopling'); [kulit([[(x, .274 + r * np.sin(a + b), -.080 + r * np.cos(a + b)) for r, b in ((.034, -.12), (.056, -.08), (.056, .08), (.034, .12))] for x in (-.128, -.1335)], COR2, 'kopling') for a in np.radians([90, 210, 330])]
    lempeng(bulat([(-.020, .322), (.004, .306), (.014, .280), (.004, .248), (-.022, .236), (-.030, .262), (-.030, .298)], .008), -.113, -.1215, COR2, .003, 'tutup_mesin', False); lempeng(bulat([(-.075, .370), (-.020, .358), (-.012, .338), (-.036, .334), (-.070, .346)], .008), -.113, -.1225, COR2, .003, 'tutup_mesin', False); putar((-.112, .3225, -.0040), (-1, .15, .1), [(0, .0145), (.010, .0145), (.012, .0125), (.012, 1e-9)], KARET, 14, 'tutup_oli'); kotak((-.1255, .3245, -.0035), (.006, .022, .005), 20, KARET, .001, 'tutup_oli'); [kotak((-.1165, y, -.004), (.004, .0022, .046), -4, COR, .0006, 'tutup_mesin') for y in (.262, .254, .246)]
    geser_(j1, .030, .080)
    # left: square cover over the generator with two slotted plugs, behind it the cover of the front sprocket
    P = bulat([(-.036, .330), (-.028, .398), (.018, .414), (.064, .392), (.112, .350), (.116, .296), (.094, .246), (.040, .232), (-.014, .240), (-.034, .270)], .020, 4); lempeng(P, .074, .101, COR, .005, 'tutup_mesin', False); lempeng(ciut(P, .008), .100, .110, COR2, .007, 'tutup_mesin', False); baut([(.1015, y, z) for z, y in ciut(P, .0042)[::5]], .0058, BAJA, .006); putar((.108, .300, .046), (1, 0, 0), [(0, .052), (.010, .050), (.0125, .046), (.0125, .034), (.0105, .032), (.0105, 1e-9)], COR2, 30, 'magnet')
    for y, z, r in ((.300, .046, .0165), (.326, .072, .0085)): putar((.1195, y, z), (1, 0, 0), [(0, r), (.004, r * .96), (.004, r * .72), (.003, r * .70), (.003, 1e-9)], BAJA, 16, 'magnet'); kotak((.1232, y, z), (.0010, r * 1.1, .0022), 12, HITAM, .0002, 'magnet')
    P = bulat([(-.034, .392), (-.105, .388), (-.150, .356), (-.156, .290), (-.125, .250), (-.034, .246)], .024, 4); lempeng(P, .070, .096, COR2, .008, 'tutup_gir', False); baut([(.096, .372, -.118), (.096, .266, -.112), (.096, .378, -.052)], .0058, BAJA, .005)
    # cylinder and head, eight degrees above the level, with deep fins
    e = np.radians(8); c, s_ = np.cos(e), np.sin(e); d = lambda h, f=0, x=0: (x, .312 + h * s_ + f * c, .085 + h * c - f * s_); A = 82; kotak(d(.040), (.086, .084, .080), A, COR, .006, 'silinder'); [kotak(d(.012 + i * .0092), (.118, .0032, .116), A, COR, .0008, 'sirip') for i in range(8)]
    kotak(d(.108), (.104, .060, .096), A, COR, .010, 'kepala_silinder'); [kotak(d(.092 + i * .010), (.114, .0032, .108), A, COR, .0008, 'sirip') for i in range(3)]; kotak(d(.146), (.092, .024, .084), A, COR2, .009, 'kepala_silinder'); [putar(d(.122, f * .046), (0, f * c, -f * s_), [(-.006, .020), (.010, .020), (.013, .016), (.013, 1e-9)], COR2, 6, 'tutup_klep') for f in (1, -1)]; putar(d(.116, 0, .050), (1, 0, 0), [(0, .027), (.008, .026), (.010, .021), (.010, 1e-9)], COR2, 18, 'kepala_silinder'); baut([(.0605, *d(.116 + .018 * np.cos(a), .018 * np.sin(a))[1:]) for a in (.5, 2.6, 4.7)], .004, BAJA, .003)
    pipa([(*d(.104, .010, -.050), .008), (*d(.110, .016, -.070), .009), (*d(.135, .038, -.078), .0070)], KARET, 8, 'busi'); selang([d(.135, .038, -.078), (-.072, .43, .175), (-.05, .47, .10)], .0036, KARET); putar((-.040, .425, .070), (-1, .1, 0), [(0, .026), (.010, .030), (.034, .030), (.040, .026), (.040, .012), (.044, .010), (.044, 1e-9)], ALU, 16, 'saringan_oli'); pipa([(0, .375, .165, .016), (0, .400, .135, .017), (0, .430, .110, .022), (0, .450, .070, .022)], KARET, 10, 'karburator'); kotak((.030, .418, .120), (.040, .046, .040), 10, ALU, .006, 'karburator')
    geser_(j0, -.030, -.080); j0 = len(out)
    # kick starter, folded: arm up along the bracket, black rubber
    putar((-.118, .264, -.112), (-1, 0, 0), [(0, .016), (.016, .016), (.020, .013), (.020, 1e-9)], BAJA, 12, 'engkol'); K = kurva([(-.134, .264, -.112), (-.140, .276, -.140), (-.144, .320, -.152), (-.146, .370, -.156), (-.148, .408, -.168)], 3); pipa(np.column_stack([K, np.interp(np.arange(len(K)), [0, 12], [.0085, .0068])]), KROM, 8, 'engkol'); putar((-.138, .412, -.169), (-1, 0, 0), [(0, .011), (.020, .011), (.021, 1e-9)], KROM, 10, 'engkol'); pipa([(-.148, .413, -.166, .007), (-.149, .414, -.156, .0105), (-.150, .422, -.092, .0105), (-.150, .423, -.086, .007)], KARET, 9, 'engkol'); geser_(j0, .002, -.052)

# ---------- exhaust: bright pipe under the engine, long chrome silencer on the right with a pressed shield ----------
SA, SB = np.array([-.153, .214, -.225]), np.array([-.203, .331, -.748])
def knalpot():
    P = kurva([(-.026, .252, .130), (-.034, .222, .140), (-.050, .192, .120), (-.074, .176, .070), (-.104, .170, .000), (-.124, .174, -.070), (-.137, .185, -.140), (-.148, .203, -.195)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 21], [.0125, .0150])]), BAJA, 10, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(-.004, .024), (.004, .024), (.006, .015)], BAJA, 10, 'pipa_knalpot'); putar((-.1405, .1910, -.160), (-.12, .28, -1), [(-.012, .0165), (-.010, .0195), (.010, .0195), (.012, .0165)], KROM, 14, 'klem')['lepas'] = 1; kotak((-.1405, .1680, -.160), (.014, .014, .012), 0, BAJA, .002, 'klem')['lepas'] = 1
    d = SB - SA; l = np.linalg.norm(d); d = d / l; u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u = u * np.sign(-u[0]); v = np.cross(u, d); v *= np.sign(v[1]); O = lambda t, w, h, g=0: [SA + d * (t + g * q) + u * p + v * q for p, q in cincin(w, h, 22, 2.25)]
    LB = lambda t: (np.interp(t, [0, .05, .12, .175, .20, .32], [.0225, .0270, .0290, .0300, .0385, .0410]), np.interp(t, [0, .05, .12, .175, .20, .32], [.0240, .0295, .0320, .0335, .0430, .0465]))  # a slim front part, a step, the drum
    kulit([O(-.022, .0165, .0165), O(-.008, .0195, .0200), O(.012, .0245, .0265), *[O(t, *LB(t)) for t in (.05, .12, .175, .183, .20, .32)], O(l - .030, .0415, .0480, -.04), O(l - .008, .0415, .0480, -.05), O(l, .0385, .0450, -.05)], SENYAP, 'knalpot')['lepas'] = 1; kulit([O(l - .002, .0350, .0415, -.05), O(l + .005, .0340, .0405, -.05)], (.05, .05, .052, .5, .5), 'knalpot')['lepas'] = 1; putar(SB + d * .003, d, [(0, .0150), (.012, .0145), (.012, .0110), (.003, .0105), (.003, 1e-9)], RANGKA, 14, 'knalpot')['lepas'] = 1
    # shield: two pressed plates along the outer side, a dark slot in each and one slanted across the joint; four screws
    f = lambda t, q, h: SA + d * t + v * q * LB(t)[1] + u * (LB(t)[0] * (1 - abs(q) ** 2.25) ** (1 / 2.25) + h)
    for A in ([(.030, -.40, .46), (.090, -.52, .60), (.160, -.56, .66)], [(.196, -.60, .72), (.300, -.62, .76), (.400, -.62, .80), (.500, -.58, .84), (.530, -.50, .84)]): lembar([[f(t, a, .001), f(t, a * .82 + b * .18, .0062), f(t, (a + b) / 2, .0062), f(t, a * .18 + b * .82, .0062), f(t, b, .001)] for t, a, b in A], SENYAP, .0015, 'pelindung', luar=SA + d * .26)['lepas'] = 1
    for A in ([(.070, -.02, .16), (.128, .02, .20)], [(.205, -.30, -.10), (.214, .10, .36)], [(.348, -.42, -.24), (.372, .22, .42)]): lembar([[f(t, a, .0068), f(t, (a + b) / 2, .0070), f(t, b, .0068)] for t, a, b in A], HITAM, .0006, 'pelindung', luar=SA + d * .26)['lepas'] = 1
    for t, q in ((.052, .02), (.145, .10), (.262, .12), (.478, .26)): putar(f(t, q, .0060), u, [(0, .0095), (.0024, .0095), (.0024, .0065), (.0054, .0062), (.0054, 1e-9)], BAJA, 12, 'pelindung')['lepas'] = 1
    lempeng(bulat([(-.430, .322), (-.395, .322), (-.385, .282), (-.440, .282)], .005), -.112, -.150, COR, .003, 'gantungan')['lepas'] = 1

def bangun():
    m = Motor('mxking'); roda(AD, .279, .0330, .029, 0, 'roda_depan', 18); rem(); roda(AB, .287, .0380, .033, .104, 'roda_belakang', 54); garpu(); kepala(m); depan(); badan(); buntut(); jok(); rangka(); mesin(); knalpot()

# ---------- livery ----------
# Angular slashes of our own: pale grey and graphite shards that point to the tail and to the nose. Each is a convex outline (z, y) seen from the side; the triangles of the paint are cut along its edges,
# so a slash lies in the panel itself, needs no lift and takes the chosen colour like the rest of the paint.
GARIS = [([(-.790, .694), (-.600, .612), (-.150, .432), (-.330, .488), (-.620, .592)], OREN, .02),
         ([(-.800, .688), (-.560, .566), (-.260, .446), (-.420, .488), (-.640, .585)], PERAK, .02),
         ([(-.420, .572), (-.140, .474), (-.020, .440), (-.180, .462)], PERAK, .02),
         ([(.440, .650), (.140, .556), (.372, .574)], OREN, .06),
         ([(.366, .566), (.128, .494), (.318, .508)], PERAK, .06),
         ([(.306, .492), (.116, .408), (.268, .432)], OREN, .06),
         ([(.244, .398), (.118, .330), (.212, .322)], OREN, .06),
         ([(.235, .786), (.470, .700), (.490, .686), (.290, .742)], OREN, .03), ([(.250, .812), (.440, .722), (.300, .764)], PERAK, .03)]
def belah(L):
    V, N, UV, C, RM, WH = (np.array(L[k]) for k in ('V', 'N', 'UV', 'C', 'RM', 'WH')); A = np.hstack([V, N, UV, C, RM, WH]); lebar = np.cumsum([0, 3, 3, 2, C.shape[1], 2, 2]); F = np.array(L['F']); w0 = np.array(CAT); kena = (np.abs(C[:, :3] - w0[:3]).max(1) < 1e-4) & (np.abs(RM - w0[3:]).max(1) < 1e-4); m = kena[F].all(1); lain, T = F[~m], list(A[F[m]]); siap = [A[lain].reshape(-1, 3, A.shape[1])]
    def potong(t, a, b):  # one triangle on both sides of the line through a and b: (inside, outside)
        s = [(b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[2] - a[0]) for p in t]; s = [0. if abs(q) < 1e-9 else q for q in s]
        if min(s) >= 0: return [t], []
        if max(s) <= 0: return [], [t]
        I, O = [], []
        for i in range(3):
            p, q, x, y = t[i], t[(i + 1) % 3], s[i], s[(i + 1) % 3]
            if x >= 0: I.append(p)
            if x <= 0: O.append(p)
            if x * y < 0: c = p + (q - p) * (x / (x - y)) if x > y else q + (p - q) * (y / (y - x)); I.append(c); O.append(c)
        return [np.array([K[0], K[i], K[i + 1]]) for K in (I,) for i in range(1, len(K) - 1)], [np.array([K[0], K[i], K[i + 1]]) for K in (O,) for i in range(1, len(K) - 1)]
    for P, mat, xmin in GARIS:
        P = np.array(P, float); luas = (P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]).sum(); P = P if luas > 0 else P[::-1]; sisa = []; lo, hi = P.min(0), P.max(0)
        for t in T:
            zy = t[:, [2, 1]]
            if (zy.max(0) < lo).any() or (zy.min(0) > hi).any() or np.abs(t[:, 0]).min() < xmin or abs(t[:, 3].mean()) < .22: sisa.append(t); continue
            I = [t]
            for a, b in zip(P, np.roll(P, -1, 0)):
                J = []
                for q in I: x, y = potong(q, a, b); J += x; sisa += y
                I = J
            for q in I: q = q.copy(); q[:, lebar[3]:lebar[3] + 3] = mat[:3]; siap.append(q[None])
        T = sisa
    B = np.vstack(siap + ([np.array(T)] if T else [])).reshape(-1, A.shape[1]); U, i = np.unique(np.round(B, 7), axis=0, return_inverse=True); F = i.reshape(-1, 3); P = U[:, :3][F]; F = F[np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-9]; q = lambda i: U[:, lebar[i]:lebar[i + 1]]
    return dict(V=q(0), N=q(1), UV=q(2), C=q(3), RM=q(4), WH=q(5), F=F)

# ---------- wear ----------
# Broad wear (dust, dull castings, oil, faded plastic) lies in the corner colours and in roughness and metalness, fine wear (scratches, specks) in the picture. In the charts DASAR is "no change" and
# the corner colours are divided by it, so that a scratch can also be lighter than the colour under it. Roughness and metalness of the paint stay as they are: the colour menu finds it by them.
def petak_cat(V): return np.column_stack([(V[:, 2] - .5 * np.abs(V[:, 0]) * landai(.24, .40, V[:, 2]) - ZP) * SKALA + 4, (YP - V[:, 1]) * SKALA + PETAK['cat'][1] + 4])
def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); sama = lambda *ms: np.any([np.abs(b - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); q = sama(CAT, PERAK, OREN) * 1
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 4e-4 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m)
    n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.50, .16, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]; dada = np.random.default_rng(7).random(kep.max() + 1)[kep]
    cat, tirai, plastik, gelap, cor, logam, karet, jok_, ban, krom, redam = ini(CAT, PERAK, OREN), ini(PERISAI), ini(PLASTIK), ini(RANGKA, KAKI), ini(COR, COR2), ini(ALU, BAJA), ini(KARET), ini(JOK), ini(BAN), ini(KROM), ini(SENYAP); tapak = ban & ~polos; putaran = L['WH'][:, 0] > 0
    campur(plastik, landai(.45, .70, y) * landai(.2, .9, atas) * (.30 + .4 * n1), (.046, .0455, .044), .7); campur(plastik, landai(.03, .25, -lek) * (.12 + .45 * n2), (.070, .069, .066), .55); campur(gelap, .30 + .3 * n1, (.030, .029, .028), .62)
    # silver paint: duller below, grime in the corners round covers and bolts, bright where boots rub; bolts and steel with a little rust
    campur(cor, landai(.02, .22, lek) * .45, (.075, .066, .055), .7, .3); campur(cor, .10 + .05 * n1, (.23, .23, .225), .48, .55); campur(cor, landai(.05, .3, -lek) * .18, (.55, .55, .55), .3, .7); campur(logam, .22 + .35 * n1, (.17, .165, .155), .58, .6); campur(ini(BAJA) & (dada < .22), .25 + .3 * n2, (.13, .070, .040), .8, .2); campur(krom, .04 + .03 * n1 + .10 * bawah * n2, (.36, .33, .28), .26); campur(redam, bawah * .05 * kotor, DEBU, .20)
    campur(jok_, np.exp(-((z + .22) / .10) ** 2 - (x / .085) ** 2) * landai(.2, .8, atas) * .8, (.034, .033, .032), .36); campur(jok_, landai(.25, .02, atas) * .25 * n1, (.034, .031, .028), .7); campur(karet & (np.abs(x) > .22) & (y > .9), .30, (.036, .035, .034), .6); campur(karet & (np.abs(x) > .12) & (y < .40), .65, (.058, .054, .047), .7)
    rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(ban & tapak, .70, (.058, .055, .050), .97); campur(ban & ~tapak, .30 * kotor, (.044, .040, .034)); campur(putaran & ini(PELEK), (.10 + .22 * landai(.15, .22, rr)) * n1, DEBU, .6)
    # road dust, thicker the lower and on what faces up; oil round the engine and the chain case
    td = bawah * kotor * (.22 + .32 * atas); td = np.where(cat, landai(.50, .18, y) * kotor * .34 + (z < -.70) * landai(.60, .36, y) * kotor * .16, td); td = np.where(tirai, landai(.42, .16, y) * kotor * .34, td); campur(cat | tirai, td, DEBU); campur((plastik | gelap | logam) & (rr > .23) | (plastik & (rr < .32)), td, DEBU, .85, 0); campur(cor, td * .32, DEBU, .7, .4); campur(cor & (np.abs(y - .21) < .05) & (np.abs(z + .05) < .16), landai(.4, .75, n2) * .55, (.030, .025, .019), .4, .3)
    campur(cat, landai(.24, .42, -lek) * landai(.60, .78, n2) * .35, (.10, .098, .095)); campur(tirai, landai(.02, .20, lek) * .35, (.33, .30, .25)); campur(tirai, landai(.45, .30, y) * landai(.50, .78, n3) * .22, (.42, .37, .29))
    # places in the picture
    U = UV0.copy(); U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][1] + PETAK['putih'][3]) / 2 / NP]; kena = peta == 1; U[kena] = petak_cat(V[kena]) / NP; x0, y0, x1, y1 = PETAK['cat']; assert (U[kena] * NP > [x0 - 1, y0]).all() and (U[kena] * NP < [x1, y1]).all(), (U[kena].min(0) * NP, U[kena].max(0) * NP)
    d = (SB - SA) / np.linalg.norm(SB - SA); e = np.cross([1., 0, 0], d); e = e / np.linalg.norm(e); e = e * np.sign(e[1]); q = V[redam] - SA; U[redam] = petak('kenalpot', .012 + q @ d, .0560 - q @ e, 350); kena |= redam | (jok_ & ~polos)
    umum = polos & (peta == 0) & ~redam & (plastik | gelap | cor | logam | jok_ | karet | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        Q = V[q]; k = besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena |= umum; W[kena] /= DASAR; C = C.copy(); C[:, :3] = W; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}

def gambar():  # the picture; every random number comes from one seed
    n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(2005); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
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
    # dial: a black shield with one large fan of a scale, blue ticks, a white hand; small lamps for the gears on its left, the fuel gauge on its right
    x0, y0, x1, y1 = PETAK['jam']; k = 5; im = Image.new('RGB', ((x1 - x0) * k, int((y1 - y0) * k / 1.19)), (16, 17, 19)); d = ImageDraw.Draw(im); q = lambda a, b: ((4 + (a + .110) * 940) * k, (4 / 1.19 + (.0920 - b) * 940) * k); c = np.array([0, .0330]); PT = (226, 229, 230); BR = (70, 140, 200); ft = lambda s: ImageFont.load_default(s); bulatan = lambda p, r, **o: d.ellipse((*q(p[0] - r, p[1] + r), *q(p[0] + r, p[1] - r)), **o)
    arah = lambda v: np.array([np.sin(b := np.radians(-104 + v / 140 * 208)), np.cos(b)]); bulatan(c, .0460, fill=(9, 10, 12), outline=(74, 78, 82), width=6)
    for v in range(0, 141, 5): u = arah(v); d.line([q(*(c + u * (.0335 if v % 20 == 0 else .0385))), q(*(c + u * .0425))], fill=PT if v % 20 == 0 else BR, width=10 if v % 20 == 0 else 5)
    for v in range(0, 141, 20): d.text(q(*(c + arah(v) * .0275)), str(v), font=ft(34), fill=PT, anchor='mm', stroke_width=1, stroke_fill=PT)
    d.text(q(0, .0480), 'km/h', font=ft(20), fill=BR, anchor='mm'); d.rectangle((*q(-.0105, .0210), *q(.0105, .0135)), fill=(150, 160, 150)); [d.text(q(-.0082 + i * .0041, .0172), t, font=ft(29), fill=(16, 18, 18), anchor='mm') for i, t in enumerate('18342')]; u = arah(3); d.line([q(*(c - u * .009)), q(*(c + u * .0365))], fill=(236, 238, 240), width=14); bulatan(c, .0052, fill=(30, 31, 34), outline=(80, 82, 86), width=3)
    for s, t in ((-1, 'N1234'), (1, '')): bulatan((s * .0700, .0560), .0190, fill=(9, 10, 12), outline=(74, 78, 82), width=5); [d.text(q(s * .0700 + r_ * np.sin(a), .0560 + r_ * np.cos(a)), w_, font=ft(26), fill=(60, 190, 90) if w_ == 'N' else PT, anchor='mm') for r_, a, w_ in zip([.0118] * 5, np.radians([-120, -60, 0, 60, 120]), t)]
    c2 = np.array([.0700, .0520]); [d.line([q(*(c2 + r1 * np.array([np.sin(a), np.cos(a)]))), q(*(c2 + r2 * np.array([np.sin(a), np.cos(a)])))], fill=PT, width=6) for a in np.radians([-60, -30, 0, 30, 60]) for r1, r2 in ((.0140, .0180),)]; d.line([q(*c2), q(*(c2 + .0135 * np.array([np.sin(.5), np.cos(.5)])))], fill=(240, 110, 20), width=9); d.text(q(.0565, .0510), 'E', font=ft(24), fill=PT, anchor='mm'); d.text(q(.0835, .0510), 'F', font=ft(24), fill=PT, anchor='mm')
    for x, y, col in ((-.034, .0180, (24, 100, 44)), (.034, .0180, (30, 60, 150)), (-.027, .0100, (130, 84, 12)), (.027, .0100, (130, 84, 12))): d.rounded_rectangle((*q(x - .0050, y + .0024), *q(x + .0050, y - .0024)), 6, fill=col)
    G[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))
    # seat: grain and one seam that runs down from the passenger's part to the front
    x0, y0, x1, y1 = PETAK['jok']; h, w = y1 - y0, x1 - x0; im = Image.new('L', (w * 4, h * 4), 0); d = ImageDraw.Draw(im); q = lambda z, s: ((4 + (z + .795) * 540) * 4, (4 + s * 540) * 4); [d.line([q(*p) for p in P], fill=255, width=6, joint='curve') for P in ([(-.745, .185), (-.70, .176), (-.60, .172), (-.50, .172), (-.44, .150), (-.38, .120), (-.33, .085)], [(-.33, .085), (-.30, .110), (-.22, .125), (-.12, .118), (-.07, .095)])]
    c = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255; r = np.exp(.10 * bising(h, w, 2) + .07 * bising(h, w, 18)) * (1 - .62 * c) + .55 * np.roll(c, 1, 0) * (1 - c); G[y0:y1, x0:x1] = DASAR * np.clip(r, .2, 3)[..., None]
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L = belah(L); L = aus(L); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_jupiterz', [L], gambar(), size); print('p_jupiterz:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} {np.arctan(a):.3f} rad', k, q)

if __name__ == '__main__': bangun(); simpan()
