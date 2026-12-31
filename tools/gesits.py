# Builds the Gesits G1, an electric scooter made in Indonesia since 2019 (jalan-desa/assets/models/p_gesits.glb and .jpg) after the maker's own pictures. Needs nothing outside the repository.
#
#   python -P tools/gesits.py  and then  python -P tools/cat_motor.py gesits        (--daftar parts, --miring what touches the road first, --polos without wear)
#
# Taken from p_ola.glb, the electric scooter of the game (CC BY 4.0, see CREDITS.md), and moved to their new places: grips and levers. All else is built here in metres
# (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, srgt.py, xmax.py and wing.py. Most corner points are typed as they were read: the pixel in the
# maker's side picture (6000 x 4000) and the distance from the middle, solved from the same corner in six other photographs (cameras fitted together, axles at z = +-0.645,
# a few millimetres of error); titik() turns them into metres. No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as S1, omo as O
from cat_motor import Motor
from PIL import Image
from wing import licin, NORMAL
from xmax import lipat
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram, donor
from srgt import balok, RATA
_isi = X._isi

AD, AB = np.array([.242, .645]), np.array([.258, -.645])  # axles: y, z
CAT = (.56, .008, .010, .3, .22)  # the paint: red. Nothing else has this pair of roughness and metalness
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, PELEK, ABU, ALU, BAJA, HITAM = O.PLASTIK, O.KASAR, O.KILAP, O.RANGKA, O.MESIN, O.KARET, O.JOK, O.PELEK, O.ABU, O.ALU, O.BAJA, O.HITAM
MERAH, AMBER, NYALA, KACA, BENING = (.36, .004, .005, .14, 0), (.72, .22, .02, .16, 0), O.NYALA, (.020, .021, .024, .10, 0), (.30, .31, .33, .12, .3)
PEGAS, KROM, BENANG = (.50, .012, .014, .30, .02), (.52, .53, .55, .22, .8), (.30, .012, .014, .7, 0)
O.CAT, O.AD, O.AB, O.SKALA, O.ZP, O.YP = CAT, AD, AB, 425, -.915, 1.135; S1.PELEK = PELEK  # read by aus() and gambar() of omo.py and by roda() of srgt.py

# ---------- the camera of the side picture ----------
KAM = (np.array([8.83281, 1.36343, 1.05292]), -1.68914, -0.07766, -0.02037, 21996.80385)
def _arah(px, py):
    _, y, q, r, f = KAM; d = np.array([np.sin(y) * np.cos(q), np.sin(q), np.cos(y) * np.cos(q)]); a = np.cross(d, [0, 1, 0]); a /= np.linalg.norm(a); u = np.cross(a, d); a, u = a * np.cos(r) + u * np.sin(r), u * np.cos(r) - a * np.sin(r); return d + a * (px - 3000) / f - u * (py - 2000) / f
def titik(px, py, x): d = _arah(px, py); return KAM[0] + d * (x - KAM[0][0]) / d[0]
def T(**k): return {n: titik(*v) for n, v in k.items()}  # (pixel, pixel, x)
def J(px, py, x): return titik(px, py, -x) * [-1, 1, 1]  # a corner of the outline that belongs to the far side: the camera looks 7 degrees from the front and 4 from above
def tengah(P, *k): P.update({n + '0': P[n] * [0, 1, 1] for n in k}); return P  # the same corner on the middle line
def geser(P, k, d): return {n: np.array(v) + (np.array(d) if n in k else 0) for n, v in P.items()}
def dua(f):  # the same part on both sides
    for s in (1, -1): f(s)

def bangun():
    S1.roda(AD, .242, .184, .043, .030, 'roda_depan', 0); S1.roda(AB, .258, .184, .053, .038, 'roda_belakang', 18)
    moncong(); lampu(); pipi(); tameng(); kepala(); layar(); stang(); depan(); lantai(); kotak_baterai(); jok(); ekor(); belakang()

# ---------- nose: one skin between the lamps, with the slots of the two light strips ----------
def moncong():
    P = T(r0=(2060, 1388, 0), r1=(2138, 1428, .166), c1=(1800, 1488, 0), c2=(1600, 1640, 0), c3=(1440, 1815, 0), c4=(1330, 1955, 0), t0=(1279, 2045, 0), dt=(1995, 1462, .134), do=(1985, 1484, .150), ki=(1605, 1672, .120), ko=(1590, 1712, .140), da=(1462, 1782, .060), db=(1452, 1806, .072),
          e1=(1850, 1598, .182), e2=(1610, 1752, .181), e3=(1475, 1868, .108), e4=(1322, 1995, .035), g2=(1470, 1790, .046), g3=(1345, 1945, .023), tx=(1281, 2045, .024), l2=(1325, 2045, .033), l3=(1408, 2126, .045), l4=(1398, 2147, .040))
    licin(P, ['r0 r1 dt c1', 'c1 dt ki c2', 'c2 ki da g2', 'c2 g2 c3', 'c3 g2 g3 c4', 'c4 g3 tx t0', 'g3 e4 l2 tx', 'g2 da db e3 g3', 'g3 e3 e4', 'r1 e1 do', 'dt r1 do', 'do e1 e2 ko', 'ko e2 e3 db', 'tx l2 l3 l4'], CAT, (0, .72, .35), utuh=True, tekuk='tx-l2 g2-g3 g3-tx', nama='moncong', h=.05)
    lipat(tengah({k: P[k] for k in ('tx', 'l4')}, 'tx', 'l4'), ['tx l4 l40 tx0'], CAT, (0, .75, .5), utuh=True, b=.002, nama='dagu')
    D = {k: P[k] + [0, -.004, -.003] for k in ('dt', 'do', 'ki', 'ko', 'da', 'db')}; lipat(D, ['dt do ko ki', 'ki ko db da'], KILAP, (0, .7, .35), b=.001, nama='garis_lampu')
    n = np.array([.18, .80, .55]); n /= np.linalg.norm(n); m = lambda a, b, t: D[a] * (1 - t) + D[b] * t + n * .003
    lipat(dict(a=m('dt', 'do', .55), b=m('dt', 'do', .95), c=m('ki', 'ko', .92), d=m('ki', 'ko', .45), e=m('da', 'db', .95), f=m('da', 'db', .25)), ['a b c d', 'd c e f'], BENING, (0, .7, .35), b=.0008, tebal=.002, lapis=False, nama='garis_lampu')
    for i in range(12): t = (i + .5) / 12; (A, B) = (m('dt', 'do', .75), m('ki', 'ko', .70)) if t < .66 else (m('ki', 'ko', .70), m('da', 'db', .62)); u = t / .66 if t < .66 else (t - .66) / .34; dua(lambda s: kotak((A * (1 - u) + B * u + n * .0015) * [s, 1, 1], (.0052, .003, .0062), 35, NYALA, .0008, 'titik_lampu'))
    # the small arch on the nose and the two bolts under the plate
    B = [titik(px, py, x) + [0, .0010, .0012] for px, py, x in ((1288, 2030, .0255), (1330, 1952, .0225), (1368, 1902, .0195), (1385, 1884, .012), (1388, 1880, 0))]; pipa([(*q, .0026) for q in B] + [(*(q * [-1, 1, 1]), .0026) for q in B[-2::-1]], CAT, 5, 'lengkung')
    dua(lambda s: putar(titik(1640, 1610, .035) * [s, 1, 1], (0, .85, .5), [(0, .007), (.004, .006), (.004, .003), (.002, 1e-9)], RANGKA, 8, 'baut'))
    # black band between nose and cheek
    Q = T(a=(2138, 1428, .165), b=(2138, 1478, .180), c=(1900, 1622, .183), d=(1602, 1806, .181), e=(1610, 1752, .180), f=(1850, 1598, .181)); lipat(Q, ['a b c f', 'f c d e'], PLASTIK, (0, .75, .35), b=.002, nama='pita_hitam')

# ---------- headlamps: an open bowl on each side with a projector, a reflector and a light bar ----------
def lampu():
    P = T(l1=(1596, 1806, .180), e3=(1475, 1870, .108), e4=(1322, 1997, .035), l2=(1326, 2047, .034), l3=(1410, 2126, .046), w1=(1468, 2098, .083), w2=(1535, 1985, .150), w3=(1575, 1895, .172)); R = ['l1', 'e3', 'e4', 'l2', 'l3', 'w1', 'w2', 'w3']; m = np.mean([P[k] for k in R], 0); D = {k + 'd': P[k] + (m - P[k]) * .20 + [-.012, -.004, -.040] for k in R}
    lipat({**P, **D}, [(f'{a} {b} {b}d {a}d', KILAP) for a, b in zip(R, R[1:] + R[:1])] + ['l1d e3d w3d', 'e3d w2d w3d', 'e3d w1d w2d', 'e3d e4d l2d l3d w1d'], KACA, (0, .66, .50), b=.0012, lapis=False, nama='lampu')
    f = lambda a, b, t, dn, dz: P[a] * (1 - t) + P[b] * t + [0, -dn, dz]  # points a little under the upper edge
    A = [f('l1', 'e3', .22, .016, -.010), f('l1', 'e3', .85, .012, -.008), f('e3', 'e4', .82, .014, -.010)]; balok([(*q, .003, .0042) for q in A], (.20, .215, .24, .14, .1), 'garis_lampu')
    Z = np.array([.25, -.03, .97]); Z /= np.linalg.norm(Z)
    def isi(s):
        g = np.array([s, 1, 1]); c = titik(1500, 1985, .112) * g + [0, 0, -.012]; putar(c, Z * g, [(-.030, .021), (0, .021), (.003, .019), (.001, .0135)], (.30, .31, .33, .14, .85), 16, 'lampu'); putar(c, Z * g, [(0, .0135), (.005, .0110), (.0075, .0065), (.0085, 1e-9)], NYALA, 16, 'proyektor')
        for q, w, h, a in ((titik(1440, 2045, .066), .034, .026, -18), (titik(1450, 2010, .080), .020, .016, -10)): lipat({k: (q + np.array([x_, y_, z_])) * g for k, x_, y_, z_ in (('a', -w / 2, -h / 2, 0), ('b', w / 2, -h / 2, -.004), ('c', w / 2, h / 2, -.018), ('d', -w / 2, h / 2, -.012), ('m', 0, 0, -.016))}, ['a b m', 'b c m', 'c d m', 'd a m'], (.26, .27, .29, .12, .85), (0, .66, .3), b=.0008, sisi=(1,), lapis=False, nama='pemantul')
    dua(isi)
    lipat({**{k: P[k] - [0, .002, .004] for k in ('l1', 'w3', 'w2', 'w1')}, **{k: titik(*q) - [.004, 0, .004] for k, q in dict(m0=(1604, 1814, .184), m1=(1548, 1958, .163), p=(1452, 2178, .130)).items()}}, ['l1 m0 m1 w2 w3', 'w2 m1 p w1'], KASAR, (0, .66, .40), b=.0015, nama='bingkai_lampu')
    # black shell under the lamps, open towards the fork
    Q = tengah(T(l3=(1412, 2128, .044), l4=(1400, 2148, .038), w1=(1470, 2100, .083), p=(1470, 2175, .118), u1=(1520, 2210, .060), u2=(1640, 2260, .165), u3=(1700, 2240, .070)), 'l4', 'u1', 'u3'); lipat(Q, ['l40 l4 u1 u10', 'l4 l3 w1 p u1', 'u1 p u2 u3', 'u10 u1 u3 u30'], KASAR, (0, .85, .5), utuh=True, b=.002, nama='rahang')

# ---------- cheek and side wing, the black field behind them ----------
def pipi():
    P = T(g=(2138, 1478, .184), h=(2138, 1562, .187), i=(1908, 1697, .189), pk=(1848, 1912, .197), m0=(1604, 1814, .184), m1=(1548, 1958, .163), cr=(1640, 2000, .182), p=(1452, 2178, .130), bah=(2083, 1977, .244), w1=(1810, 2075, .226), tk=(1647, 2268, .191), b1=(2100, 2110, .245), b2=(2120, 2350, .238), b3=(2118, 2560, .226), b4=(2106, 2720, .206), bw=(1983, 2910, .170), f1=(1770, 2500, .186))
    licin(P, ['g h i m0', 'm0 i pk cr m1', 'm1 cr p', 'pk bah w1 cr', 'cr w1 p', 'p w1 tk', 'w1 bah b1 b2 tk', 'tk b2 b3 f1', 'f1 b3 b4 bw'], CAT, (0, .62, .30), tekuk='i-m0 pk-cr cr-p bah-w1 w1-p', alur='', nama='pipi', h=.05)
    q = lambda k, dx=0, dz=0: P[k] - [dx, 0, dz]
    lipat(dict(h=q('h', .007), i=q('i', .008), pk=q('pk', .008), bah=q('bah', .014), r=titik(2098, 1950, .222), s=titik(2136, 1570, .176)), ['h i pk bah r s'], PLASTIK, (0, .7, .3), b=.002, nama='sisi_hitam')
    # the edge of the wing turned in, behind it the well of the wheel
    lipat({**{k: q(k, .001) for k in ('p', 'tk', 'f1', 'bw')}, 'pi': q('p', .030, .030), 'ti': q('tk', .040, .055), 'fi': q('f1', .045, .055), 'bi': q('bw', .040, .045)}, ['p pi ti tk', 'tk ti fi f1', 'f1 fi bi bw'], KASAR, (0, .6, .6), b=.002, sisi=(1, -1), nama='tepi_sayap')
    V = {k: np.array(v) for k, v in dict(a=(.150, .575, .505), b=(.140, .490, .420), c=(.128, .300, .372), d=(0, .60, .470), e=(0, .47, .375), f=(0, .290, .345), g=(.135, .64, .57), h=(0, .67, .53)).items()}; lipat(V, ['a b e d', 'b c f e', 'g a d h'], KASAR, (0, .45, 0), utuh=True, b=.003, nama='dinding')
    lipat(T(a=(1690, 2702, .062), b=(1862, 2800, .105), c=(1908, 2832, .140), d=(1815, 2650, .145), e=(1760, 2640, .070)), ['a b c d e'], CAT, (.1, .5, .1), b=.002, nama='sekat_merah'); dua(lambda s: putar(titik(1762, 2680, .108) * [s, 1, 1], (s * .5, .2, .8), [(0, .010), (.006, .009), (.006, .004), (.003, 1e-9)], RANGKA, 8, 'baut'))

# ---------- inner shield: walls from the wings to the ridge between the knees ----------
def tameng():
    R = [((2138, 1432, .165), (2146, 1446, .148), (2300, 1500, .110), (2415, 1562, .080)), ((2132, 1565, .176), (2160, 1610, .150), (2310, 1650, .108), (2398, 1665, .080)), ((2094, 1965, .224), (2160, 1880, .152), (2260, 1900, .104), (2318, 1930, .074)), ((2102, 2110, .236), (2130, 2120, .152), (2230, 2130, .102), (2292, 2150, .072)), ((2118, 2350, .230), (2125, 2360, .150), (2240, 2380, .106), (2345, 2370, .080)), ((2106, 2690, .202), (2080, 2640, .150), (2260, 2640, .116), (2405, 2600, .094)), ((2012, 2880, .172), (2140, 2955, .150), (2330, 2920, .130), (2492, 2880, .112))]
    P = {}; [P.update({f'{c}{i}': titik(*q) + ([-.012, 0, .034 * (0 < i < 6)] if c == 'f' else [0, 0, 0]) for c, q in zip('wfgr', r)}) for i, r in enumerate(R)]; P = tengah(P, *[f'r{i}' for i in range(len(R))]); [P.__setitem__(f'r{i}0', P[f'r{i}0'] - [0, 0, .010]) for i in range(len(R))]
    L = [f'{a}{i} {b}{i} {b}{i + 1} {a}{i + 1}' for i in range(len(R) - 1) for a, b in ('wf', 'fg', 'gr')] + [f'r{i} r{i}0 r{i + 1}0 r{i + 1}' for i in range(len(R) - 1)] + ['w0 f0 g0 r0 r00']
    lipat(P, L, (.017, .017, .018, .82, 0), (0, .62, .55), utuh=True, b=.003, nama='tameng', lembut=28)
    # ignition lock on a boss at the right, hook in the middle, warning lid lines, bolts
    c = titik(2350, 1640, -.098); n = np.array([-.45, .35, -.82]); n /= np.linalg.norm(n); putar(c - n * .030, n, [(0, .046), (.022, .040), (.034, .033), (.036, 1e-9)], KASAR, 14, 'kunci'); putar(c + n * .006, n, [(0, .024), (.004, .0225), (.005, 1e-9)], (.36, .37, .38, .42, .6), 18, 'kunci'); putar(c + n * .011 + [0, -.008, 0], n, [(0, .0085), (.003, .008), (.003, 1e-9)], KROM, 6, 'kunci'); kotak(c + n * .014 + [0, .009, 0], (.004, .016, .010), 20, HITAM, .001, 'kunci')
    h = titik(2400, 1690, 0); pipa([(*(h + [0, 0, -.004]), .006), (*(h + [0, -.012, -.018]), .006), (*(h + [0, .002, -.028]), .005), (*(h + [0, .020, -.026]), .0035)], KILAP, 7, 'kait')
    dua(lambda s: [putar(titik(*q) * [s, 1, 1], (s * .4, 0, -1), [(-.002, .007), (.001, .006), (.001, .003), (-.001, 1e-9)], HITAM, 8, 'baut') for q in ((2392, 1700, .052), (2400, 2560, .060))])
    lipat(T(a=(2126, 1625, .172), b=(2178, 1690, .152), c=(2176, 1760, .152), d=(2150, 1800, .160), e=(2122, 1720, .176)), ['a b c d e'], KASAR, (0, .7, .4), b=.0015, nama='tutup_sisi')
    kotak((0, .66, .40), (.22, .34, .10), 12, HITAM, .02, 'rongga')

# ---------- handlebar cover with the smoked visor ----------
def kepala():
    P = T(z=(1880, 1293, 0), zb=(1894, 1322, 0), c1=(1893, 1260, 0), v2=(1918, 1232, .025), v3=(1948, 1196, .038), v1=(2008, 1118, .071), c2=(2134, 985, .095), f1=(1950, 1268, .038), f2=(2065, 1130, .091), c4=(2172, 1000, .107), c4r=(2200, 1040, .112), c7=(2215, 1085, .156), c5=(2272, 1092, .216), c5r=(2305, 1175, .216), c6r=(2362, 1255, .215), c6=(2360, 1315, .213), c8=(2130, 1306, .125), u1=(2140, 1415, .070), u2=(2262, 1468, .078), zc=(1985, 1341, .060), ub=(2125, 1412, 0), n1=(2225, 1180, .190), n2=(2210, 1260, .190))
    lipat(P, ['z f1 v2 c1', 'v2 f1 f2 v1 v3', 'v1 f2 c4 c2', 'f1 z zb zc', 'zb zc u1 ub', 'f1 zc c8', 'f1 c8 f2', 'f2 c8 c7 c4', 'c4 c7 c4r', 'c7 n1 c5', 'n1 c5r c5', 'c8 n2 n1 c7', 'c8 c6 c6r n2', 'zc u1 c8', 'c8 u1 u2 c6'], CAT, (0, .98, .27), utuh=True, b=.0028, lembut=24, nama='kepala')
    V = T(c1=(1890, 1258, 0), v2=(1915, 1228, .024), v3=(1945, 1190, .037), v1=(2005, 1112, .070), c2=(2134, 978, .094), c3=(2153, 948, .094), c4=(2150, 920, .058), vm=(2137, 897, 0), vk=(2050, 980, 0), vb=(1955, 1078, 0), va=(2050, 1000, .052)); V['va'] += [0, .006, .010]
    lipat(V, ['c1 v2 vb', 'v2 v3 v1 va vb', 'va v1 c2 c3', 'vb va vk', 'vk va c4 vm', 'va c3 c4'], KACA, (0, .98, .27), utuh=True, b=.002, tebal=.004, lembut=20, nama='kaca'); dua(lambda s: selang([V[k] * [s, 1, 1] + [0, .002, .003] for k in ('v2', 'v3', 'v1', 'c2')], .0022, KILAP, 4, 2))
    # black rear half: deck round the screen, shoulders to the switches, neck
    B = tengah(T(a=(2140, 985, .098), b=(2196, 1022, .114), c=(2260, 1085, .160), d=(2280, 1096, .205), e=(2440, 1130, .185), f=(2452, 1140, .110), g=(2462, 1175, .190), h=(2458, 1300, .185), i=(2470, 1310, .092), j=(2470, 1200, .100), k=(2445, 1470, .084), l=(2425, 1543, .078), m=(2275, 1470, .092), n=(2290, 1320, .110), o=(2362, 1312, .200), p=(2310, 1180, .200)), 'a', 'f', 'j', 'i', 'k', 'l')
    lipat(B, ['a0 a b f f0', 'b c e f', 'c d e', 'f0 f j j0', 'f e g j', 'j g h i', 'j0 j i i0', 'i0 i k k0', 'k0 k l l0', 'i n m k', 'k m l', 'i h o n', 'd p g e', 'p o h g'], PLASTIK, (0, 1.0, .30), utuh=True, b=.003, lembut=24, nama='rumah_stang')
    dua(lambda s: [putar(titik(*q) * [s, 1, 1], ax, [(-.002, .007), (.001, .006), (.001, .003), (-.001, 1e-9)], HITAM, 8, 'baut') for q, ax in (((2458, 1420, .050), (0, 0, -1)), ((2466, 1290, .150), (0, 0, -1)), ((2215, 1418, .082), (s, -.2, .2)))])
    kotak((0, .92, .27), (.10, .10, .07), 15, HITAM, .01, 'rongga'); return B

def layar():
    a, b = titik(2180, 1012, 0), titik(2438, 1128, 0); v = (a - b) / np.linalg.norm(a - b); n = np.cross([1., 0, 0], v); n *= np.sign(n[1]); o = (a + b) / 2 + n * .001; Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d
    R = lambda w, h, d, p=.012: [Q(x, y, d) for x, y in ((-w, -h + p), (-w, h - p), (-w + p, h), (w - p, h), (w, h - p), (w, -h + p), (w - p, -h), (-w + p, -h))]
    kulit([R(.092, .047, -.010), R(.092, .047, .004), R(.088, .043, .007), R(.084, .040, .005), R(.080, .037, -.001, .008)], KILAP, 'layar')
    def gores(P, F, mt, d): p = _isi('layar', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, d=.0010: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, d); m = lambda *c: (*c, .6, 0)
    W, H = .070, .034; seg([(-W, -H, W, H)], m(.62, .66, .70), 0)  # by day the screen is light: arc of the speed at the left, dark field at the right, range circle, battery
    GELAP, JNG = m(.030, .034, .042), m(.60, .035, .030); cx, cy, r = -.038, .000, .0295; q = np.radians(np.linspace(235, 90, 15)); gores([(cx + k * np.cos(t), cy + k * np.sin(t)) for t in q for k in (r, r - .0055)], [t for i in range(14) for t in ([2 * i, 2 * i + 2, 2 * i + 1], [2 * i + 1, 2 * i + 2, 2 * i + 3])], GELAP, .001); seg([(cx, cy + r - .0055, cx + .044, cy + r)], GELAP)
    seg([(cx + r * np.cos(t) * .74 - .0012, cy + r * np.sin(t) * .74 - .0006, cx + r * np.cos(t) * .74 + .0012, cy + r * np.sin(t) * .74 + .0006) for t in np.radians(np.linspace(230, 95, 7))] + [(cx + .006 * i, cy + r - .0085, cx + .003 + .006 * i, cy + r - .0070) for i in range(1, 6)], GELAP)
    t = .0026; dig = lambda x0, y0, w, h, S: [(x0 + a * w, y0 + b * h, x0 + c * w + (t if a == c else 0), y0 + e * h + (t if b == e else 0)) for a, b, c, e in S]; NOL = [(0, 0, 1, 0), (0, 2, 1, 2), (0, 0, 0, 2), (1, 0, 1, 2)]; seg(dig(-.029, -.003, .010, .0105, NOL) + [(-.036, -.0105, -.018, -.0080), (-.040, -.0180, -.014, -.0155)], GELAP)
    seg([(.012, .004, .064, .029)], GELAP); seg([(.026, .0155, .050, .0175), (.030, .0115, .046, .0125)], m(.55, .56, .58), .0016); c2 = (.019, -.0145); q = np.radians(np.arange(0, 361, 30)); gores([(c2[0] + k * np.cos(t_), c2[1] + k * np.sin(t_)) for t_ in q for k in (.0160, .0142)], [t_ for i in range(12) for t_ in ([2 * i, 2 * i + 2, 2 * i + 1], [2 * i + 1, 2 * i + 2, 2 * i + 3])], JNG, .001); seg([(c2[0] - .0125, c2[1] - .0006, c2[0] + .0125, c2[1] + .0006)], JNG); seg([(.010, -.010, .026, -.008), (.011, -.021, .025, -.0185), (.038, -.008, .048, -.006), (.038, -.018, .046, -.016)], GELAP)
    seg([(.051, -.009, .064, -.004)], m(.06, .50, .10)); seg([(-.066 + .0095 * i, -.031, -.060 + .0095 * i, -.0265) for i in range(8)], m(.20, .22, .26)); seg([(-.0565, -.031, -.0505, -.0265)], m(.04, .40, .08), .0014)

# ---------- handlebar ----------
def stang():
    m = Motor('ola'); K = lambda *a: np.isin(m.komp, a) & m.ada
    pipa([(0, .90, .335, .026), (0, 1.00, .300, .026)], RANGKA, 10, 'kepala')
    for s, g, tu in ((1, 37, 55), (-1, 38, 54)):
        V = m.V[m.F[K(g)]].reshape(-1, 3); ujung = np.abs(V[:, 0]).argmax(); e = V[np.abs(V[:, 0]) > np.abs(V[:, 0]).max() - .012].mean(0); tuju = titik(2496, 1246, .327) * [s, 1, 1]; d = tuju - e + [0, 0, .004]; donor(m, K(g), d, nama='gagang', mat=KARET); donor(m, K(tu), d + [0, .003, .004], nama='tuas', mat=(.030, .030, .032, .38, .4))
        i = V[np.abs(V[:, 0]) < np.abs(V[:, 0]).min() + .012].mean(0) + d; r = (e + d - i) / np.linalg.norm(e + d - i); putar(e + d - r * .004, r, [(0, .0175), (.012, .0175), (.017, .013), (.017, 1e-9)], RANGKA, 12, 'ujung_stang'); pipa([(*(i - r * .06), .011), (*(e + d - r * .01), .011)], RANGKA, 8, 'stang'); putar(i - r * .012, r, [(0, .0215), (.014, .0205), (.018, .017), (.018, .010)], PLASTIK, 14, 'pangkal_gagang')
        # switch box with its buttons, on the cover's rear face
        c = titik(2462, 1215, .196) * [s, 1, 1]; kotak(c + [s * .006, .002, .012], (.052, .052, .046), -18, PLASTIK, .006, 'sakelar'); f = lambda x_, y_, u, v, w, mt: kotak(c + [s * x_, y_, -.012 - y_ * .30], (u, v, w), -18, mt, .0012, 'sakelar')
        f(.006, .017, .013, .013, .010, KASAR); f(.006, .000, .018, .009, .008, HITAM); (f(.010, -.016, .024, .010, .012, (.42, .42, .41, .5, 0)), f(-.012, -.016, .009, .009, .008, HITAM)) if s < 0 else (f(.008, -.016, .020, .010, .012, KASAR), f(-.012, .010, .008, .010, .009, (.45, .10, .02, .4, 0)))
        lipat({k: titik(px, py, x) * [s, 1, 1] for k, px, py, x in (('a', 2255, 1085, .165), ('b', 2262, 1088, .212), ('c', 2385, 1112, .212), ('d', 2385, 1112, .165))} | {}, ['a b c d'], PLASTIK, (s * .19, .9, .28), b=.003, sisi=(1,), nama='minyak_rem')
        # mirror: rubber foot, bent stem with a bellows, round shell
        A = titik(2375, 1105, .190); pipa([(*(q * [s, 1, 1]), r_) for q, r_ in zip([A, A + [.001, .035, .0], A + [.005, .062, -.002], A + [.018, .085, -.004], A + [.036, .099, -.007]], (.0085, .0068, .0065, .0065, .0062))], RANGKA, 9, 'spion')
        for j in range(4): q = (A + [.034 + .0065 * j, .0975 + .0040 * j, -.007 - .001 * j]) * [s, 1, 1]; putar(q, (s * .88, .45, -.1), [(0, .0065), (.003, .0105 + .0008 * j), (.006, .0105 + .0008 * j), (.009, .0065)], KARET, 10, 'spion')
        c = (titik(2435, 775, .300) + [.014, .0, 0]) * [s, 1, 1]; n_ = np.array([-s * .22, -.02, -1.]); n_ /= np.linalg.norm(n_); e1 = np.cross([0, 1., 0], n_); e1 /= np.linalg.norm(e1); e1 *= np.sign(e1[0] * s); f1 = np.cross(n_, e1); f1 *= np.sign(f1[1]); G = np.array([(-.076, -.030), (-.074, -.014), (-.050, .010), (.004, .034), (.052, .050), (.074, .046), (.084, .026), (.074, -.008), (.050, -.034), (.010, -.043), (-.045, -.043)]); O2 = lambda k_, d_: [c + e1 * a * k_ + f1 * b * k_ + n_ * d_ for a, b in G]
        kulit([O2(.35, -.045), O2(.72, -.038), O2(.93, -.020), O2(1, -.002), O2(.985, .004), O2(.95, .005)], RANGKA, 'spion'); kulit([O2(.94, .002), O2(.93, .0062)], (.5, .55, .6, .05, 1), 'cermin')
    selang([titik(2330, 1230, .170), titik(2240, 1330, .150), titik(2200, 1420, .070)], .0045, KARET, 5)

# ---------- fork, front mudguard, brake ----------
def depan():
    y, z = AD; A, B = titik(1455, 3128, .078), titik(1708, 2530, .078); d = (B - A) / np.linalg.norm(B - A); C = A + d * .62
    def sisi(s):
        g = np.array([s, 1, 1]); a, b = A * g, B * g; e = d * g; P = [(-.012, .017), (0, .0235), (.06, .0245), (.08, .0265), (.215, .0265), (.222, .028), (.250, .028), (.255, .0255)]; L = np.linalg.norm(B - A); pipa([(*(a + e * t * L / .255), r) for t, r in P], RANGKA, 14, 'garpu'); pipa([(*(b - e * .02), .0155), (*(C * g), .0155)], KROM, 12, 'garpu'); putar(b - e * .002, e, [(0, .0255), (.006, .022), (.010, .0165)], KARET, 14, 'garpu'); putar(a + [s * .020, 0, 0], (s, 0, 0), [(0, .013), (.009, .012), (.009, .006), (.006, 1e-9)], BAJA, 6, 'as')
    dua(sisi); pipa([(-.080, y, z, .009), (.080, y, z, .009)], BAJA, 8, 'as'); pipa([(-.055, y, z, .015), (-.036, y, z, .015)], ALU, 10, 'as')
    kotak(C - d * .06, (.21, .035, .05), -20, RANGKA, .006, 'segitiga'); pipa([(0, .64, .50, .026), (0, .92, .345, .026)], RANGKA, 10, 'segitiga')
    # disc on the left with its carrier, caliper behind the fork leg
    cakram(AD, .058, .116, .080, .0042, 40); a = np.arange(5) * 2 * np.pi / 5 + .3
    for q in a: lempeng(np.array([(z + r * np.cos(q + b), y + r * np.sin(q + b)) for r, b in ((.028, -.45), (.086, .10), (.086, .34), (.028, .45))]), .050, .057, (.30, .30, .31, .38, .8), .0015, 'cakram')['roda'] = AD
    putar((.040, *AD), (1, 0, 0), [(0, .034), (.014, .033), (.020, .024), (.020, 1e-9)], RANGKA, 16, 'roda_depan')['roda'] = AD
    p = titik(1740, 2960, .075); lempeng(bulat([(p[2] + .045, p[1] + .045), (p[2] - .005, p[1] + .050), (p[2] - .030, p[1] + .020), (p[2] - .030, p[1] - .030), (p[2], p[1] - .042), (p[2] + .030, p[1] - .020)], .010), .044, .088, MESIN, .005, 'kaliper'); [putar((.088, p[1] + q, p[2] - .004), (1, 0, 0), [(0, .014), (.004, .013), (.004, .007), (.002, 1e-9)], RANGKA, 12, 'kaliper') for q in (.018, -.016)]; baut([(.090, p[1] + .040, p[2] + .012), (.090, p[1] - .034, p[2] + .010)], .006); balok([(.078, *(titik(1610, 2850, 0)[1:]), .008, .014), (.078, p[1] + .02, p[2] + .02, .008, .014)], RANGKA, 'kaliper', (1,)); selang([(.080, p[1] + .045, p[2]), (.098, p[1] + .09, p[2] + .004), (.098, p[1] + .17, p[2] + .012), (.085, .56, .50), (.06, .66, .46)], .0042, KARET, 5)
    # mudguard: ridge, two flanks and a leg down to the fork on each side
    P = T(lc=(1100, 2572, 0), lk=(1096, 2556, .050), l2=(1112, 2520, .046), rc0=(1110, 2520, 0), r1=(1290, 2440, .045), r1c=(1290, 2436, 0), rk=(1508, 2360, .046), rc=(1508, 2352, 0), rr=(1636, 2412, .050), rrc=(1636, 2404, 0), s0=(1275, 2584, .060), s1=(1450, 2600, .068), sm=(1475, 2500, .068), sr=(1640, 2455, .074), rm=(1520, 2388, .056), q1=(1482, 2650, .080), q2=(1520, 2843, .087), q3=(1552, 2800, .091), q4=(1610, 2600, .087))
    licin(P, ['lc lk l2 rc0', 'rc0 l2 r1 r1c', 'r1c r1 rk rc', 'rc rk rr rrc', 'l2 lk s0 sm r1', 'r1 sm rm rk', 'rk rm sr rr', 'sm s0 s1', 'rm sm sr', 'sm s1 q1 q4 sr', 'q1 q2 q3 q4'], CAT, (0, .36, .62), utuh=True, tekuk='l2-r1 r1-rk rk-rr sm-r1 sm-rm rm-sr', nama='spatbor_depan', h=.045)
    dua(lambda s: putar(titik(1541, 2730, .091) * [s, 1, 1], (s, 0, 0), [(-.002, .009), (.002, .008), (.002, .004), (0, 1e-9)], RANGKA, 8, 'baut'))

# ---------- floor, belly ----------
def lantai():
    F = tengah(T(a=(2020, 2885, .172), b=(2058, 3012, .157), c=(2680, 2950, .186), d=(3290, 2872, .197), e=(3400, 2800, .197), f=(3372, 2742, .197), a1=(2150, 2950, .150), c1=(2680, 2925, .165), d1=(3280, 2850, .172), e1=(3390, 2790, .175), z1=(2490, 2895, .112), y1=(2930, 2870, .120)), 'z1', 'y1')
    lipat(F, ['a b a1', 'b c c1 a1', 'c d d1 c1', 'd e e1 d1', 'e f e1', 'a1 c1 y1 z1', 'c1 d1 y1', 'z1 y1 y10 z10'], KASAR, (0, .1, .1), utuh=True, b=.0025, nama='lantai')
    f = lambda u, v: (F['a1'] * (1 - u) + F['d1'] * u) * (1 - v) + (F['z10'] * (1 - u) + F['y10'] * u) * v  # rubber ribs, slanted, and rows of studs at the edge
    V = out[-1]['V'] if out[-1]['name'] == 'lantai' else [p for p in out if p['name'] == 'lantai'][-1]['V']; t = V[[p for p in out if p['name'] == 'lantai'][-1]['F']]; t = t[np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 1] > 1e-9]
    def atas(q):  # the same point on the floor's surface
        A, B, C_ = t[:, 0], t[:, 1], t[:, 2]; D = (B[:, 0] - A[:, 0]) * (C_[:, 2] - A[:, 2]) - (C_[:, 0] - A[:, 0]) * (B[:, 2] - A[:, 2]); D = np.where(abs(D) < 1e-9, 1e-9, D); b = ((q[0] - A[:, 0]) * (C_[:, 2] - A[:, 2]) - (C_[:, 0] - A[:, 0]) * (q[2] - A[:, 2])) / D; c = ((B[:, 0] - A[:, 0]) * (q[2] - A[:, 2]) - (q[0] - A[:, 0]) * (B[:, 2] - A[:, 2])) / D
        i = (b > -.01) & (c > -.01) & (b + c < 1.01); return q if not i.any() else np.array([q[0], (A[i, 1] + b[i] * (B[i, 1] - A[i, 1]) + c[i] * (C_[i, 1] - A[i, 1])).max(), q[2]])
    def pita(s, L):  # a flat strip of rubber: pairs of corners along it
        P = {f'{c}{i}': (atas(q) + [0, .004, 0]) * [s, 1, 1] for i, k in enumerate(L) for c, q in zip('ab', k)}; lipat(P, [f'a{i} b{i} b{i + 1} a{i + 1}' for i in range(len(L) - 1)], KARET, (0, .1, .1), b=.0012, tebal=.006, lapis=False, sisi=(1,), nama='karet_kaki')
    def karet(s):
        for i in range(11): u = .06 + .072 * i; pita(s, [(f(u + .13 * w, .14 + .52 * w), f(u + .13 * w + .026, .14 + .52 * w)) for w in (0, .5, 1)])
        for i in range(7): u = .37 + .05 * i; pita(s, [(f(u, v), f(u + .020, v)) for v in (.72, .96)])
        for i in range(12): kotak((atas(f(.10 + .07 * i, .06)) + [0, .002, 0]) * [s, 1, 1], (.010, .004, .014), 0, KARET, .001, 'karet_kaki')
    dua(karet)
    P = T(q=(2057, 3020, .156), m=(2690, 2958, .187), d=(3290, 2882, .198), e=(3402, 2822, .198), f=(3564, 2796, .186), h=(3480, 3010, .172), b=(3400, 3130, .150), g=(3180, 3140, .150), n1=(3120, 3055, .172), n2=(2950, 3090, .160), n3=(2820, 3185, .128), r=(2212, 3180, .120)); P['q0'], P['r0'] = np.array([0, P['q'][1] + .004, .352]), np.array([0, P['r'][1], .318])
    licin(P, ['q m n3 r', 'm d n1 n2 n3', 'd e h b g n1', 'e f h', 'q0 q r r0'], CAT, (0, .30, 0), utuh=True, tekuk='q-r', nama='lambung', h=.055)
    U = tengah(T(r=(2214, 3176, .117), n3=(2820, 3182, .125), n2=(2950, 3092, .156), n1=(3120, 3057, .168), g=(3180, 3138, .146), b=(3400, 3128, .146)), 'r', 'n3', 'b'); U['g'] = titik(3180, 3138, .146); lipat(U, ['r n3 n30 r0', 'n3 g b b0 n30', 'n3 n2 n1 g'], KASAR, (0, .40, .1), utuh=True, b=.002, nama='perut'); lipat(T(a=(2850, 3172, .135), b=(2960, 3095, .163), c=(3120, 3062, .168), d=(3180, 3140, .150), e=(3250, 3178, .140), f=(2980, 3185, .130)), ['a b c d e f'], HITAM, (0, .28, -.1), b=.002, nama='perut')
    kotak((0, .275, .08), (.22, .05, .44), 0, HITAM, .01, 'rongga')
    # folded main stand with its spring, side stand
    dua(lambda s: (pipa([(s * .095, .225, -.175, .012), (s * .115, .185, -.34, .011), (s * .125, .172, -.415, .010)], RANGKA, 8, 'standar'), kotak((s * .128, .166, -.425), (.034, .008, .036), 0, RANGKA, .002, 'standar'))); pipa([(-.105, .225, -.180, .011), (.105, .225, -.180, .011)], RANGKA, 8, 'standar'); pipa([(-.112, .190, -.320, .008), (.112, .190, -.320, .008)], RANGKA, 7, 'standar'); pipa([(.118, .190, -.330, .008), (.160, .200, -.390, .007), (.170, .210, -.400, .007)], RANGKA, 7, 'standar'); S = [(.080 + .008 * np.cos(t * 1.9), .218 + .008 * np.sin(t * 1.9), -.20 - .0045 * t) for t in np.arange(26)]; pipa([(*p, .0017) for p in S], ALU, 4, 'pegas_standar')
    kotak((0, .255, -.215), (.20, .075, .10), 0, RANGKA, .008, 'rangka')

# ---------- battery box under the seat ----------
def kotak_baterai():
    P = tengah({**dict(a=J(2957, 2140, .088), c=J(2990, 2330, .092), e=J(2985, 2520, .096), g=J(2925, 2872, .102)), **T(b=(3180, 2098, .140), d=(3080, 2330, .138), f=(3030, 2520, .138), h=(2992, 2856, .124), k=(3290, 2846, .176), l=(3385, 2745, .186), m=(3452, 2712, .183), o=(3612, 2347, .198), o1=(3500, 2232, .198), o2=(3178, 2142, .160), t=(3250, 2400, .176))}, 'a', 'c', 'e', 'g')
    lipat(P, ['a0 a c c0', 'c0 c e e0', 'e0 e g g0', 'a b d c', 'c d f e', 'e f h g', 'b o2 t d', 'd t f', 'f t k h', 'o2 o1 o t', 'o m l k t'], PLASTIK, (0, .52, -.12), utuh=True, b=.004, lembut=30, nama='kotak_baterai')
    dua(lambda s: [kotak((P['o1'] * (1 - t) + P['o'] * t if t <= 1 else P['o'] * (2 - t) + P['m'] * (t - 1)) * [s, 1, 1] + [s * .002, -.006, .006], (.003, .003, .020), -10, HITAM, .0008, 'kisi') for t in np.linspace(.15, 1.85, 13)])
    c = J(2925, 2295, .02) * [0, 1, 1] + [-.022, 0, 0]; putar(c + [0, 0, -.022], (0, .05, 1), [(0, .013), (.018, .012), (.021, .009), (.021, 1e-9)], RANGKA, 12, 'kunci_jok'); kotak(c + [0, .001, .004], (.004, .016, .010), 0, KROM, .001, 'kunci_jok')
    # foot rest of the passenger: bracket, folded silver peg
    K = T(a=(3375, 2735, .192), b=(3445, 2712, .192), c=(3640, 2682, .180), d=(3660, 2720, .176), e=(3450, 2752, .194), f=(3420, 2805, .194), g=(3385, 2800, .194)); lipat(K, ['a b e f g', 'b c d e'], PLASTIK, (0, .4, -.15), b=.0025, nama='dudukan_pijakan')
    def pijak(s): a, b, c_ = (titik(*q) * [s, 1, 1] for q in ((3435, 2778, .200), (3540, 2765, .203), (3745, 2735, .196))); balok([(*(a + [0, 0, .012]), .010, .015), (*b, .010, .012)], KROM, 'pijakan', (1,)); balok([(*b, .012, .008), (*(b * .6 + c_ * .4), .014, .0075), (*c_, .013, .006)], KROM, 'pijakan', (1,)); putar(a + [s * .008, 0, 0], (s, 0, 0), [(0, .0105), (.004, .0100), (.004, .005), (.002, 1e-9)], BAJA, 12, 'pijakan')
    dua(pijak); kotak((0, .55, -.14), (.26, .26, .22), 0, HITAM, .02, 'rongga')

# ---------- seat ----------
def jok():
    # rows from front to rear: middle line, half of the top, seam, flank, lower edge
    R = [((2905, 2095, 0), (2908, 2098, .045), (2915, 2100, .082), (2935, 2125, .094), (2957, 2142, .092)), ((2930, 1985, 0), (2935, 1985, .052), (2950, 1990, .092), (2990, 2080, .122), (3020, 2135, .120)), ((2990, 1865, 0), (2995, 1870, .056), (3015, 1890, .100), (3060, 2020, .142), (3090, 2115, .138)), ((3090, 1802, 0), (3095, 1810, .058), (3105, 1840, .101), (3160, 1980, .152), (3185, 2090, .150)), ((3300, 1760, 0), (3300, 1768, .062), (3310, 1805, .108), (3360, 1930, .162), (3370, 2030, .160)),
         ((3500, 1715, 0), (3500, 1722, .068), (3520, 1775, .120), (3560, 1880, .168), (3565, 1972, .165)), ((3690, 1660, 0), (3690, 1668, .072), (3720, 1730, .132), (3750, 1830, .168), (3750, 1918, .164)), ((3830, 1612, 0), (3830, 1622, .074), (3850, 1668, .134), (3890, 1780, .164), (3890, 1878, .160)), ((3945, 1580, 0), (3945, 1590, .074), (3925, 1628, .131), (3990, 1745, .160), (4000, 1846, .157)), ((4200, 1548, 0), (4200, 1556, .070), (4190, 1598, .122), (4220, 1700, .150), (4230, 1775, .147)), ((4450, 1516, 0), (4450, 1522, .060), (4440, 1566, .105), (4450, 1630, .132), (4460, 1688, .130)), ((4595, 1498, 0), (4595, 1504, .046), (4600, 1532, .082), (4590, 1570, .102), (4590, 1620, .100)), ((4642, 1518, 0), (4642, 1524, .036), (4640, 1545, .062), (4640, 1570, .072), (4640, 1600, .070))]
    G = [[J(r[1][0], r[1][1], r[1][2]) * [0, 1, 1] + [0, .002, .001], J(*r[1]), *[titik(*q) for q in r[2:]]] for r in R]
    def halus_(A, n): A = np.array(A); i = np.linspace(0, len(A) - 1, (len(A) - 1) * n + 1); from scipy.interpolate import PchipInterpolator as Pc; return Pc(np.arange(len(A)), A, axis=0)(i)  # curve through all points without overshoot
    Gh = halus_([halus_(r, 2) for r in G], 3)
    kulit([[*r[::-1], *[q * [-1, 1, 1] for q in r[1:]], r[-1] * [-.5, 1, 1] + [0, .010, 0], r[-1] * [.5, 1, 1] + [0, .010, 0]] for r in Gh], JOK, 'jok')
    dua(lambda s: [pipa([(*(r[2] * [s, 1, 1] + [s * o, .0012, 0]), .0010) for r in Gh[2:, ::2]], mt, 3, 'jahitan') for o, mt in ((-.0035, BENANG), (.0045, BENANG))])
    a, b = G[7], G[8]; pipa([(*((q * [s, 1, 1]) + [0, .0010, 0]), .0010) for s, L in ((1, b[2::-1]), (-1, b[1:3])) for q in L], BENANG, 3, 'jahitan')
    B = T(a=(2960, 2146, .098), b=(3180, 2104, .152), c=(3565, 1984, .166), d=(4000, 1856, .158), e=(4460, 1700, .132)); dua(lambda s: balok([(*(B[k] * [s, 1, 1] - [s * .008, -.002, 0]), .006, .008) for k in 'abcde'], HITAM, 'alas_jok', (1,)))

# ---------- side panel, tail with the bent lamps, plate carrier ----------
def ekor():
    P = T(n=(3163, 2098, .162), n2=(3180, 2141, .168), a1=(3550, 1988, .173), a2=(4000, 1858, .164), a3=(4405, 1708, .142), a4=(4500, 1718, .138), a5=(4640, 1655, .124), a6=(4745, 1605, .110), m1=(3500, 2105, .192), m2=(3950, 1990, .194), m3=(4400, 1838, .172), l1=(4600, 1818, .154), l2=(4245, 2036, .186), lt=(4206, 2108, .186), b1=(4008, 2192, .194), b2=(3850, 2345, .197), b3=(3722, 2500, .195), b4=(3640, 2692, .187), p=(3450, 2706, .186), o=(3617, 2347, .204), o1=(3500, 2230, .203), l0=(4735, 1648, .120))
    licin(P, ['n a1 m1 o1 n2', 'a1 a2 m2 m1', 'a2 a3 m3 m2', 'a3 a4 a5 m3', 'a5 l1 m3', 'a5 a6 l0 l1', 'm3 l1 l2', 'm2 m3 l2 lt b1', 'm1 m2 b1 b2 o o1', 'o b2 b3', 'o b3 b4 p'], CAT, (0, .60, -.35), tekuk='', nama='samping', h=.055)
    # lamps: amber above, red below, going up round the corner to the tail
    L = T(l2=(4245, 2036, .185), l1=(4600, 1818, .153), l0=(4735, 1648, .119), u=(4800, 1592, .098), v=(4872, 1572, .066), lt=(4206, 2112, .184), x1=(4440, 2002, .166), x2=(4562, 1938, .144), x3=(4640, 1862, .108), x4=(4735, 1735, .082), x5=(4815, 1645, .068), x6=(4892, 1584, .052), i0=(4250, 2056, .186), i1=(4440, 1950, .1735), i2=(4580, 1868, .158))
    lipat(L, [('l2 l1 i2 i1 i0', AMBER), ('lt l2 i0', MERAH), 'lt i0 i1 x1', 'x1 i1 i2 x2', 'l1 x3 x2 i2', 'l1 l0 x4 x3', 'l0 u x5 x4', 'u v x6 x5'], MERAH, (0, .72, -.50), b=.0015, tebal=.004, nama='lampu_ekor')
    G = lambda a, b, t: L[a] * (1 - t) + L[b] * t; q = [G('lt', 'i0', .30), G('x1', 'i1', .15), G('x2', 'i2', .30), G('l1', 'x3', .45), G('l0', 'x4', .45), G('u', 'x5', .5), G('v', 'x6', .5)]; dua(lambda s: pipa([(*(k * [s, 1, 1] + [s * .001, 0, 0]), .0040) for k in q], (.95, .13, .04, .3, 0), 4, 'lampu_ekor')); dua(lambda s: pipa([(*(L[k] * [s, 1, 1] + [s * .0015, .001, 0]), .0024) for k in ('lt', 'l2', 'l1', 'l0', 'u', 'v')], HITAM, 4, 'lampu_ekor'))
    # deck between seat and tail, black end face, strip under the lamps
    D = tengah(T(a6=(4745, 1604, .109), a5=(4640, 1654, .122), k=(4700, 1562, .080), v=(4872, 1571, .067), te=(4924, 1566, .058), tu=(4922, 1556, .052), d1=(4650, 1590, .080), u=(4800, 1592, .097)), 'te', 'tu', 'd1', 'k'); lipat(D, ['d10 d1 k k0', 'd1 a5 a6 k', 'k a6 u v', 'k v tu tu0 k0', 'v te tu', 'tu te te0 tu0'], CAT, (0, .6, -.65), utuh=True, b=.002, lembut=24, nama='dek')
    E = tengah(T(te=(4922, 1572, .056), x6=(4892, 1586, .051), x5=(4815, 1648, .066), x4=(4735, 1738, .080), x3=(4640, 1865, .106), e1=(4885, 1640, .054), e2=(4838, 1672, .050), e3=(4840, 1800, .055), e4=(4690, 1812, .070), e5=(4612, 1925, .100)), 'te', 'e1', 'e2', 'e3'); lipat(E, ['te0 te e1 e10', 'te x6 x5 e1', 'e10 e1 e2 e20', 'e1 x5 x4 e2', 'e2 x4 e4 e3', 'e20 e2 e3 e30', 'x4 x3 e5 e4'], PLASTIK, (0, .72, -.55), utuh=True, b=.002, lembut=24, nama='buritan')
    S = tengah(T(b2=(3850, 2350, .190), b1=(4008, 2198, .188), lt=(4206, 2114, .180), x1=(4440, 2006, .162), x2=(4562, 1942, .140), x3=(4636, 1870, .104), s0=(3790, 2425, .165), s1=(4040, 2258, .165), s2=(4300, 2110, .155), s3=(4545, 1968, .118), s4=(4608, 1930, .098), e4=(4690, 1818, .080)), 's1', 's2', 's3', 'e4'); S['s00'] = titik(3900, 2300, 0)
    lipat(S, ['b2 b1 s1 s0', 'b1 lt s2 s1', 'lt x1 x2 s3 s2', 'x2 x3 s4 s3', 's0 s1 s10 s00', 's1 s2 s20 s10', 's2 s3 s30 s20', 's3 s4 e4 e40 s30'], PLASTIK, (0, .72, -.40), utuh=True, b=.002, lembut=24, nama='kolong'); dua(lambda s: putar(titik(4055, 2232, .176) * [s, 1, 1], (s * .8, -.6, 0), [(-.004, .012), (0, .011), (-.002, .007), (-.004, 1e-9)], HITAM, 10, 'baut'))
    # reflector, arm of the plate with its lamp, long flap
    r = titik(4853, 1738, 0); kotak(r + [0, 0, .004], (.118, .048, .012), -10, KASAR, .003, 'mata_kucing'); kotak(r - [0, 0, .005], (.104, .036, .006), -10, MERAH, .001, 'mata_kucing')
    A = tengah(T(a=(4840, 1786, .056), b=(5075, 1816, .034), c=(5090, 1910, .034), d=(5040, 1932, .046), e=(4970, 1842, .058), f=(4850, 1862, .062), g=(4690, 1812, .074)), 'a', 'b', 'c', 'd', 'g', 'f'); lipat(A, ['a0 a b b0', 'g f e a', 'a e d c b', 'b c c0 b0', 'c d d0 c0', 'g0 g a a0', 'g0 f0 f g'], PLASTIK, (0, .71, -.80), utuh=True, b=.0025, nama='lengan_pelat')
    a, b = titik(5080, 1850, 0), titik(5182, 1845, 0); balok([(*a, .030, .017), (*(a * .4 + b * .6), .029, .016), (*b, .024, .010)], KILAP, 'lampu_pelat', (1,)); kotak((a + b) / 2 - [0, .016, 0], (.036, .003, .020), 0, BENING, .001, 'lampu_pelat')
    H = tengah(T(a=(4972, 1846, .058), b=(5042, 1940, .062), c=(5120, 2050, .070), d=(5284, 2310, .064), d2=(5304, 2340, .068), e=(5478, 2622, .036), f=(5442, 2646, .034), g=(5310, 2556, .066), h=(5000, 2075, .078), i=(4895, 1942, .076), j=(4852, 1866, .064)), 'a', 'b', 'c', 'd', 'd2', 'e', 'f', 'g', 'h', 'i'); H['c0'] -= [0, 0, -.012]; H['d0'] -= [0, 0, -.010]
    lipat(H, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'd0 d d2 d20', 'd20 d2 e e0', 'e0 e f f0', 'f0 f g g0', 'g0 g h h0', 'h0 h i i0', 'a j i h c b', 'h g d2 d c', 'g f e d2'], PLASTIK, (0, .58, -.88), utuh=True, b=.002, lembut=20, nama='lidah')
    # grab rails: flat, rising to a tip
    def rel(s): S_ = [(4405, 1690, .146, .010, .006), (4470, 1640, .146, .014, .013), (4560, 1590, .137, .016, .017), (4680, 1540, .119, .016, .017), (4790, 1476, .094, .015, .017), (4850, 1440, .074, .013, .014), (4880, 1432, .062, .009, .007)]; balok([(*(titik(px, py, x) * [s, 1, 1]), w, h) for px, py, x, w, h in S_], RANGKA, 'behel', (1,)); balok([(*(titik(4600, 1590, .125) * [s, 1, 1]), .010, .012), (*(titik(4640, 1645, .080) * [s, 1, 1]), .010, .012)], RANGKA, 'behel', (1,))
    dua(rel); kotak((0, .67, -.40), (.18, .08, .30), 14, HITAM, .02, 'rongga')

# ---------- rear: shock, swingarm, motor, belt drive, cover ----------
def belakang():
    y, z = AB; a, b = titik(3835, 2360, 0), titik(3890, 2665, 0); d = (b - a) / np.linalg.norm(b - a); u = np.array([1., 0, 0]); v = np.cross(d, u); l = np.linalg.norm(b - a); pipa([(*(a - d * .03), .020), (*(a + d * l * .72), .020), (*(a + d * l * .72), .026), (*(a + d * l * .86), .026), (*(a + d * l * .86), .016), (*b, .016)], (.40, .40, .41, .34, .7), 12, 'peredam')
    t = np.linspace(0, 1, 5 * 10 + 1); pipa([(*(a + d * l * (.02 + .78 * q) + u * .034 * np.cos(q * 10 * np.pi) + v * .034 * np.sin(q * 10 * np.pi)), .0062) for q in t], PEGAS, 6, 'pegas'); putar(a + d * l * .80, d, [(0, .036), (.006, .036), (.006, .020)], BAJA, 14, 'peredam')
    # motor with the front pulley, in line with the pivot of the arm
    c = titik(3612, 2948, 0); putar(c * [0, 1, 1] + [-.105, 0, 0], (1, 0, 0), [(0, 1e-9), (0, .050), (.010, .068), (.040, .072), (.150, .072), (.160, .068), (.163, .040), (.163, 1e-9)], MESIN, 22, 'motor')
    for i in range(10): q = i * np.pi / 5; kotak(c * [0, 1, 1] + [.0 - .02, .071 * np.sin(q), .071 * np.cos(q)], (.10, .006, .006), 0, MESIN, .001, 'motor')
    putar(c * [0, 1, 1] + [.060, 0, 0], (1, 0, 0), [(0, .058), (.003, .061), (.004, .056), (.022, .056), (.023, .061), (.026, .058), (.026, .040), (.022, .034), (.022, 1e-9)], RANGKA, 20, 'puli_depan'); g = titik(3612, 2905, .118); putar(g, (1, 0, 0), [(-.03, .024), (-.004, .024), (-.004, .012), (.004, .012), (.006, .010), (.006, 1e-9)], RANGKA, 12, 'poros'); putar(g + [.004, 0, 0], (1, 0, 0), [(0, .010), (.006, .0095), (.006, 1e-9)], BAJA, 6, 'poros'); dua(lambda s: lempeng(bulat([(g[2] + .034, g[1] + .030), (g[2] - .020, g[1] + .034), (g[2] - .030, g[1] - .010), (g[2] - .010, g[1] - .040), (g[2] + .030, g[1] - .040), (g[2] + .055, g[1] + .010)], .012), s * .088, s * .098, RANGKA, .002, 'rangka'))
    # swingarm: square tube on both sides, bridge, chain adjusters
    A = lambda s: (T(a=(3700, 2822, .120), b=(4792, 2962, .137), c=(4792, 3082, .137), d=(3700, 2972, .120)), s)
    def lengan(s):
        P = {k: q * [s, 1, 1] for k, q in A(s)[0].items()}; w = np.array([s * .026, 0, 0]); lipat({**P, **{k + 'i': q - w for k, q in P.items()}}, ['a b c d', 'a ai bi b', 'd c ci di', 'b bi ci c', 'ai di ci bi', 'a d di ai'], (.012, .012, .013, .26, .2), (s * .115, .30, -.45), b=.0025, lapis=False, sisi=(1,), nama='lengan_ayun')
        m = titik(4636, 3012, .138) * [s, 1, 1]; q = lambda dy, dz: (m[2] + dz, m[1] + dy); lempeng(np.array([q(.030, .024), q(.030, -.026), q(-.032, -.026), q(-.032, .024)]), s * .134, s * .1415, RANGKA, .0015, 'setelan'); putar(m + [s * .003, 0, 0], (s, 0, 0), [(0, .017), (.003, .016), (.003, .0115), (.012, .0115), (.013, .009), (.013, 1e-9)], BAJA, 6, 'as'); e = titik(4792, 3022, .124) * [s, 1, 1]; pipa([(*e, .004), (*(e - [0, 0, .020]), .004)], BAJA, 6, 'setelan'); putar(e - [0, 0, .002], (0, 0, -1), [(0, .009), (.007, .0088), (.007, .004)], BAJA, 6, 'setelan')
    dua(lengan); kotak(titik(3850, 2870, 0) * [0, 1, 1], (.235, .060, .050), 6, RANGKA, .006, 'lengan_ayun'); kotak(b * [0, 1, 1] + [0, -.012, 0], (.050, .035, .045), 0, RANGKA, .004, 'lengan_ayun'); balok([(0, *(b[1:] + [-.02, -.01]), .022, .016), (0, *(titik(3850, 2850, 0)[1:]), .030, .020)], RANGKA, 'lengan_ayun', (1,)); pipa([(-.140, y, z, .0085), (.140, y, z, .0085)], BAJA, 8, 'as')
    # rear pulley: toothed ring on five spokes; belt with its teeth, lower run; the upper run lies in the cover
    x0, x1 = .072, .096; rp = .143; q = np.arange(41) * 2 * np.pi / 40; R = [[(x_, y + r * np.sin(t), z + r * np.cos(t)) for x_, r in ((x0, rp - .016), (x0, rp), (x0 + .003, rp + .003), (x0 + .003, rp), (x1 - .003, rp), (x1 - .003, rp + .003), (x1, rp), (x1, rp - .016))] for t in q]; V = [p for r in R for p in r]; F = [t for i in range(40) for j in range(8) for a_, b_ in [(i * 8 + j, i * 8 + (j + 1) % 8)] for t in ([a_, b_, a_ + 8], [b_, b_ + 8, a_ + 8])]; _isi('puli', V, F, RANGKA)['roda'] = AB
    for i in range(5):
        t = i * 2 * np.pi / 5 + .75; p = lambda r, w_, x_: [(x_ + dx, y + r * np.sin(t) + w_ * k * np.cos(t), z + r * np.cos(t) - w_ * k * np.sin(t)) for dx, k in ((-.007, -1), (.007, -1), (.007, 1), (-.007, 1))]; kulit([p(.030, .017, .080), p(rp - .010, .012, .084)], RANGKA, 'puli')['roda'] = AB
    putar((.040, *AB), (1, 0, 0), [(0, .040), (.030, .040), (.036, .036), (.055, .034), (.055, 1e-9)], RANGKA, 18, 'puli')['roda'] = AB
    for i in range(72): t = i * 2 * np.pi / 72; kotak((x1 - .0035, y + (rp - .0035) * np.sin(t), z + (rp - .0035) * np.cos(t)), (.009, .005, .005), -np.degrees(t), KARET, .0006, 'gigi')['roda'] = AB
    f0 = c[1:] + np.array([-.058, -.006]); t = np.radians(-105); f1 = np.array([y + (rp + .001) * np.sin(t), z + (rp + .001) * np.cos(t)]); N = 9; S = [(f0 + (f1 - f0) * i / N) for i in range(N + 1)] + [np.array([y + (rp + .002) * np.sin(t_), z + (rp + .002) * np.cos(t_)]) for t_ in np.radians(np.arange(-112, -300, -14))]; balok([(.084, *p, .009, .0032) for p in S], KARET, 'sabuk', (1,)); D_ = (f1 - f0) / np.linalg.norm(f1 - f0)
    for i in range(26): p = f0 + (f1 - f0) * (i + .5) / 26 + np.array([D_[1], -D_[0]]) * -.0042 * np.sign(-D_[1]) * -1; kotak((.084, p[0], p[1]), (.017, .0034, .0048), -np.degrees(np.arctan2(D_[0], -D_[1])), KARET, .0006, 'sabuk')
    g0 = c[1:] + np.array([.058, 0]); balok([(.084, *g0, .009, .0032), (.084, y + rp, z + .02, .009, .0032)], KARET, 'sabuk', (1,))
    # rear disc and caliper on the right
    cakram(AB, -.066, .110, .074, .0042, 36); a_ = np.arange(5) * 2 * np.pi / 5
    for t in a_: lempeng(np.array([(z + r * np.cos(t + k), y + r * np.sin(t + k)) for r, k in ((.030, -.45), (.080, -.14), (.080, .14), (.030, .45))]), -.060, -.0655, RANGKA, .0015, 'cakram')['roda'] = AB
    lempeng(bulat([(z + .125, y + .070), (z + .070, y + .100), (z + .045, y + .085), (z + .060, y + .045), (z + .105, y + .025)], .010), -.052, -.098, MESIN, .005, 'kaliper'); baut([(-.098, y + .075, z + .070), (-.098, y + .045, z + .100)], .006); selang([(-.095, y + .080, z + .12), (-.115, y + .085, z + .22), (-.110, y + .11, z + .36), (-.08, y + .16, z + .44)], .004, KARET, 5)
    # cover over belt and tyre: a flank on the left that turns over the wheel, a second leaf beside the pulley
    P = T(a=(3700, 2722, .100), a2=(3780, 2700, .100), b=(3950, 2682, .104), c=(3972, 2560, .100), d=(4130, 2400, .088), e=(4300, 2305, .078), f=(4440, 2246, .070), g=(4538, 2212, .058), g2=(4536, 2252, .066), h=(4452, 2368, .092), i=(4352, 2560, .108), j=(4384, 2690, .116), k=(4440, 2866, .119), l=(3962, 2808, .117), m=(3705, 2782, .114), n=(4140, 2520, .110))
    P.update({k: J(*q) for k, q in dict(c=(3972, 2560, .100), d=(4130, 2400, .088), e=(4300, 2305, .078), f=(4440, 2246, .070), g=(4538, 2212, .058)).items()}); P.update({k + '0': P[k] * [0, 1, 1] + [0, .010, 0] for k in ('c', 'd', 'e', 'f', 'g')}); P['h0'] = P['h'] * [.86, 1, 1]
    lipat(P, ['a a2 b l m', 'b c n i j k l', 'c d n', 'n d e', 'n e f h i', 'f g g2 h', 'c c0 d0 d', 'd d0 e0 e', 'e e0 f0 f', 'f f0 g0 g'], PLASTIK, (0, .40, -.45), utuh=True, b=.0025, lembut=26, nama='penutup_sabuk')
    lipat(T(a=(4386, 2690, .117), b=(4360, 2622, .113), c=(4640, 2530, .112), d=(4682, 2543, .114), e=(4640, 2640, .120), f=(4636, 2778, .124), g=(4500, 2862, .124), h=(4442, 2862, .121)), ['a b c d e f g h'], PLASTIK, (0, .40, -.55), b=.0025, nama='penutup_sabuk'); baut([tuple(titik(4408, 2838, .122))], .007)
    lipat(T(a=(3705, 2784, .116), b=(4440, 2868, .121), c=(4440, 2905, .124), d=(3705, 2820, .120)), ['a b c d'], (.012, .012, .013, .26, .2), (0, .38, -.45), b=.0015, nama='penutup_sabuk')

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    kunci = [tuple(q) for q in np.round(L['V'] * 1e5).astype(int)]; k = [RATA.get(q) for q in kunci]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .2 + np.array([k[j] for j in i]) * .8; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    k = [NORMAL.get(q) for q in kunci]; i = [j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .75]; L['N'][i] = np.array([k[j] for j in i])
    if '--polos' not in sys.argv: L, im = O.aus(L)
    else: im = Image.new('RGB', (8, 8), 'white')
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_gesits', [L], im, size); print('p_gesits:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3).tolist())) for p in out if p['roda'] is None and not p['name'].startswith('roda'))[:12]: print(f'  {np.arctan(a):.3f} rad', k, q)
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
