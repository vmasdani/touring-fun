# Builds the Omo X, an electric scooter of 2025 (jalan-desa/assets/models/p_omo.glb and .jpg) after the maker's own pictures. Needs nothing outside the repository.
#
#   python -P tools/omo.py  and then  python -P tools/cat_motor.py omo
#
# Taken from p_ola.glb, the electric scooter of the game (CC BY 4.0, see CREDITS.md), and moved to their new places: grips and levers. All else is built here in metres
# (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/srgt.py. Most corner points are typed as they were read: the pixel
# in the maker's side picture (2200 x 1288) and the distance from the middle, which came from the same corner in the picture from the front left (cameras fitted together,
# axles at z = +-0.75, 4,674 pixels a unit); titik() turns them into metres. No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as S1
from cat_motor import Motor
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, cakram, donor
from srgt import lipat, balok, RATA
from satria import derau, landai, _campur, NP, DASAR, PETAK
_isi = X._isi

AD, AB = np.array([.262, .75]), np.array([.281, -.75])  # axles: y, z
CAT = (.56, .78, .012, .3, .22)  # the paint: lime. Nothing else has this pair of roughness and metalness
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = (.021, .021, .022, .48, 0), (.016, .016, .0165, .70, 0), (.012, .012, .013, .18, 0), (.013, .013, .014, .42, .2), (.024, .024, .026, .5, .4), (.012, .012, .012, .9, 0), (.021, .020, .020, .68, 0)
PELEK, ABU, ALU, BAJA, HITAM = (.017, .017, .018, .50, .1), (.045, .046, .049, .40, .35), (.30, .30, .31, .40, .75), (.27, .27, .28, .42, .75), (.004, .004, .004, .9, 0)
MERAH, AMBER, NYALA, KACA, BENING = (.50, .008, .006, .16, 0), (.80, .27, .02, .16, 0), (.90, .93, .97, .12, 0), (.020, .021, .024, .10, 0), (.16, .17, .18, .10, .3)
S1.PELEK = PELEK

# ---------- the camera of the side picture ----------
KAM = (np.array([4.76, 1.135, -.572]), -1.473, -.091, -.022, 4673.6, 1100 + .010 * 4673.6, 644 - .031 * 4673.6)
def _arah(px, py):
    _, y, q, r, f, cx, cy = KAM; d = np.array([np.sin(y) * np.cos(q), np.sin(q), np.cos(y) * np.cos(q)]); a = np.cross(d, [0, 1, 0]); a /= np.linalg.norm(a); u = np.cross(a, d); a, u = a * np.cos(r) + u * np.sin(r), u * np.cos(r) - a * np.sin(r); return d + a * (px - cx) / f - u * (py - cy) / f
def titik(px, py, x): d = _arah(px, py); return KAM[0] + d * (x - KAM[0][0]) / d[0]
def T(**k): return {n: titik(*v) if v[0] > 50 else np.array(v[1:], float) for n, v in k.items()}  # (pixel, pixel, x) or (0, x, y, z) in metres
def tengah(P, *k): P.update({n + '0': P[n] * [0, 1, 1] for n in k}); return P  # the same corner on the middle line
def tengahz(P, a, b, t): return P[a] * (1 - t) + P[b] * t

def bangun():
    S1.roda(AD, .262, .184, .056, .042, 'roda_depan', 90); S1.roda(AB, .281, .186, .070, .055, 'roda_belakang', 90)
    kap(); lampu(); badan(); kaki(); kaca(); layar(); stang(); depan(); jok(); ekor(); belakang()

# ---------- hood, the band round the opening, body ----------
def kap():  # one skin from the nose to the side boxes, so that no edge lies on another
    P = tengah(T(n1=(222, 536, .056), kb=(387, 430, .113), ky=(560, 333, .203), ap=(878, 265, .212), n2=(657, 527, .286), kx=(600, 529, .262), e1=(658, 499, .287), e2=(651, 591, .291), u1=(852, 805, .203), u2=(960, 805, .200), c0=(1134, 600, .172), sj=(1185, 537, .148), i0=(883, 300, .186), i1=(718, 517, .190), i2=(718, 577, .190), v1=(872, 766, .165), v2=(962, 766, .160), w0=(1100, 603, .138), w1=(1166, 530, .120),
                  b0=(372, 602, .205), b1=(478, 742, .150), l0=(713, 853, .176), q1=(1420, 537, .142), q2=(1506, 597, .165), c1=(1300, 606, .185), c2=(1420, 667, .236), fr=(1890, 593, .137), r1=(1892, 655, .222), d1=(1300, 806, .180), d2=(1412, 905, .232), l1=(1312, 853, .168), l2=(1408, 928, .220), r2=(1896, 818, .222), r3=(1700, 938, .212)), 'n1', 'kb'); P['g1'] = P['fr'] * [.40, 1, 1]; P['g2'] = P['q2'] * [.35, 1, 1]
    lipat(P, ['n10 n1 kb kb0', 'n1 ky kb', 'n1 kx ky', 'kx n2 e1 ap ky'] + ['ap i0 i1 e1', 'e1 i1 i2 e2 n2', 'e2 i2 v1 u1', 'u1 v1 v2 u2', 'u2 v2 w0 c0', 'c0 w0 w1 sj'] + ['b0 e2 u1 l0 b1', 'u1 u2 d1 l1 l0', 'u2 c0 c1 d1', 'c1 c2 d2 d1', 'd1 d2 l2 l1', ('c2 r1 r2 r3 l2 d2', KASAR)] + ['sj q1 q2 c1 c0', 'c1 q2 c2', 'q2 fr r1 c2', 'q2 g2 g1 fr'], CAT, (0, .60, .35), utuh=True, b=.0035, nama='kap')

# ---------- lamps: one block right across the nose and along both sides ----------
def lampu():
    P = T(a=(222, 538, .056), b=(222, 591, .056), c=(327, 535, .150), d=(320, 600, .150), e=(607, 531, .268), f=(607, 581, .272), g=(658, 529, .286), h=(658, 581, .288)); P = tengah(P, 'a', 'b')
    lipat(P, ['a0 a b b0', 'a c d b', 'c e f d'], KACA, (0, .68, .40), utuh=True, b=.003, tebal=.004, nama='lampu')
    lipat({k: P[k] for k in 'eghf'}, ['e g h f'], PLASTIK, (0, .68, .30), b=.004, nama='ujung_lampu'); m = titik(630, 561, .283); putar(m, (.93, 0, .36), [(0, .0085), (.004, .008), (.004, .005), (.002, .0045), (.002, 1e-9)], RANGKA, 10, 'kamera')
    lipat(dict(b=P['b'], d=P['d'], f=P['f'], h=P['h'], b0=P['b0'], x0=np.array([0, .60, .55]), x1=np.array([.13, .60, .50]), x2=np.array([.20, .62, .30])), ['b0 b d x1 x0', 'd f h x2 x1'], KASAR, (0, .75, .5), utuh=True, b=.002, nama='alas_lampu')
    q = lambda k, l, m_, n, u, v, o=.0025: (lambda p: p + o * (lambda w: w / np.linalg.norm(w))(p * [1, 0, 1] - [0, 0, .30]))((P[k] * (1 - u) + P[l] * u) * (1 - v) + (P[m_] * (1 - u) + P[n] * u) * v)
    def bilah(sisi_, u0, u1, v0, v1, mt, o=.0025, nama='garis_lampu'): k = sisi_; lipat(dict(a=q(*k, u0, v0, o), b=q(*k, u1, v0, o), c=q(*k, u1, v1, o), d=q(*k, u0, v1, o)), ['a b c d'], mt, (0, .68, .40), b=.0008, tebal=.002, lapis=False, nama=nama)
    A, B = ('a', 'c', 'b', 'd'), ('c', 'e', 'd', 'f')
    bilah(A, .10, .985, .47, .62, NYALA); bilah(B, .015, .97, .42, .58, NYALA)  # the strip of light
    for v0, v1 in ((.13, .20), (.27, .34), (.76, .83), (.89, .95)): bilah(A, .12, .55, v0, v1, BENING)
    bilah(B, .02, .84, .20, .30, BENING); bilah(B, .02, .84, .70, .79, BENING); bilah(A, .975, 1.0, .04, .96, (.55, .57, .60, .14, .2), .0032)
    z = P['a'][2] + .001; y0, y1 = P['b0'][1], P['a0'][1]; h = y1 - y0  # the projector in the middle of the nose
    kotak((0, y0 + h * .52, z), (.084, h * .74, .004), 0, KILAP, .0015, 'lampu'); kotak((0, y0 + h * .52, z + .0022), (.064, h * .50, .003), 0, NYALA, .001, 'proyektor')
    for s in (1, -1): kotak((s * .047, y0 + h * .52, z + .0012), (.003, h * .80, .003), 0, (.55, .57, .60, .14, .2), .0008, 'lampu')

# ---------- side boxes, tail lamps ----------
def badan():
    # the lid of the side box, its slot and handle
    K = T(bf=(1422, 935, .243), bu=(1422, 800, .247), bt=(1570, 665, .249), br=(1858, 665, .238), bl=(1850, 808, .238), bb=(1685, 937, .238)); m = np.mean(list(K.values()), 0); D = {k + 'x': (v + (m - v) * .055) + [.012, 0, 0] for k, v in K.items()}; R = list(K)
    lipat({**K, **D}, [' '.join(k + 'x' for k in R)] + [f'{a} {b} {b}x {a}x' for a, b in zip(R, R[1:] + R[:1])], CAT, (0, .42, -.6), b=.0025, nama='kotak_samping')
    lipat(T(a=(1862, 662, .2385), b=(1891, 659, .2235), c=(1895, 817, .2235), d=(1853, 812, .2385)), ['a b c d'], CAT, (0, .5, -.7), b=.002, nama='badan')
    lipat(T(d=(1853, 814, .236), c=(1895, 819, .2225), e=(1700, 944, .2125), f=(1688, 940, .236)), ['d c e f'], CAT, (0, .55, -.6), b=.002, nama='badan')
    lipat(T(a=(1433, 838, .2615), b=(1610, 838, .259), c=(1612, 870, .259), d=(1433, 872, .2615)), ['a b c d'], HITAM, (0, .4, -.6), b=.002, lapis=False, nama='gagang_kotak'); lipat(T(a=(1444, 847, .263), b=(1600, 847, .2605), b2=(1600, 855, .266), a2=(1444, 855, .268), c=(1600, 866, .2605), d=(1444, 867, .263)), ['a b b2 a2', 'a2 b2 c d'], PLASTIK, (0, .4, -.6), b=.0015, lapis=False, nama='gagang_kotak')
    lipat(T(a=(1424, 790, .246), b=(1424, 768, .241), c=(1520, 675, .241), d=(1556, 675, .246)), ['a b c d'], HITAM, (0, .42, -.6), b=.001, lapis=False, nama='celah')
    # black frame at the end, the red bar bent round its corner, small red fields inside
    Z = lambda y: -.862 + (y - .50) * -.03
    E = {k: np.array([x, y, Z(y) + d]) for k, x, y, d in (('a', .118, .604, 0), ('b', .137, .609, 0), ('c', .222, .543, 0), ('d', .222, .398, 0), ('e', .200, .392, 0), ('f', .170, .402, 0), ('g', .126, .565, 0))}; lipat(E, ['a b c d e f g'], KILAP, (.16, .5, -.6), b=.002, tebal=.012, nama='ujung_badan')
    M = lambda n, L, mt=MERAH, o=-.0035: lipat({c: np.array([x, y, Z(y) + o]) for c, (x, y) in zip('abcdefgh', L)}, [' '.join('abcdefgh'[:len(L)])], mt, (.17, .5, -.6), b=.001, tebal=.003, lapis=False, nama=n)
    M('lampu_belakang', [(.140, .5975), (.150, .600), (.213, .551), (.201, .546)]); M('lampu_belakang', [(.213, .550), (.213, .408), (.201, .408), (.201, .545)])
    for i in range(3): y = .543 - .034 * i; M('lampu_belakang', [(.196, y), (.196, y - .030), (.176 + .003 * i, y - .012)], (.30, .010, .008, .2, 0)); M('lampu_belakang', [(.193, y - .032), (.172, y - .0145), (.170, y - .036)], (.36, .010, .008, .2, 0)) if i < 2 else None
    lipat({k: np.array(v) for k, v in dict(a=(.118, .604, -.862), g=(.126, .565, -.862), f=(.170, .402, -.86), h=(.120, .600, -.50), i=(.12, .30, -.50), j=(.165, .300, -.62)).items()}, ['a g h', 'g f j i h'], KASAR, (.3, .5, -.6), b=.002, nama='rongga')
    kotak((0, .52, -.32), (.22, .20, .28), 0, HITAM, .02, 'rongga'); kotak((0, .53, -.58), (.22, .11, .30), 0, HITAM, .01, 'rongga'); kotak((0, .37, .02), (.26, .20, .56), 0, HITAM, .02, 'rongga')

# ---------- leg panels, foot boards, belly, the black liner of the opening ----------
def kaki():
    o = (0, .40, .10)
    P = T(pt=(325, 654, .226), pu=(455, 648, .315), pk=(743, 968, .303), j0=(737, 1015, .233), pb=(607, 1047, .174))
    lipat(P, ['pt pu pk pb', 'pk j0 pb'], CAT, (0, .40, .35), b=.006, tebal=.016, nama='panel_kaki')
    Q = T(pk=(744, 968, .302), sf=(1090, 957, .296), sg=(1165, 945, .270), sa=(1212, 936, .262), sb=(1378, 934, .214), se=(1443, 1015, .188), j2=(1242, 1015, .205), jb=(1190, 1000, .215), j1=(1090, 1000, .222), j0=(738, 1015, .233), sh=(1192, 948, .262))
    lipat(Q, ['pk sf j1 j0', 'sf sg jb j1', 'sg sa j2 jb', 'sa sb se j2'], CAT, (0, .30, 0), b=.004, tebal=.010, nama='ambang')
    F = T(pu=(462, 655, .300), pk=(746, 966, .300), sf=(1090, 955, .294), sg=(1165, 943, .269), sa=(1212, 934, .260), sb=(1378, 932, .212), t0=(500, 690, .168), t1=(752, 930, .168), t2=(1090, 928, .165), t3=(1310, 905, .165), l0=(713, 853, .174), l1=(1312, 853, .167), l2=(1408, 928, .200), b1=(478, 742, .149), t9=(498, 672, .20))
    lipat(F, ['pu pk t1 t0', 'pk sf t2 t1', 'sf sg sa sb t3 t2', ('l0 l1 t3 t2 t1', PLASTIK), ('t0 t1 l0 b1', PLASTIK), ('l1 l2 sb t3', PLASTIK)], KASAR, (.24, .10, .20), b=.003, nama='pijakan_kaki')
    f = lambda a, b, c, d, u, v: (F[a] * (1 - u) + F[b] * u) * (1 - v) + (F[d] * (1 - u) + F[c] * u) * v
    n1 = np.cross(F['pk'] - F['pu'], F['t0'] - F['pu']); n1 /= np.linalg.norm(n1); n1 *= np.sign(n1[1]); n2 = np.array([0, 1., 0])  # rubber ribs, chevrons in two rows
    for (a, b, c, d), n, k, N in ((('pu', 'pk', 't1', 't0'), n1, .0025, 13), (('pk', 'sf', 't2', 't1'), n2, .0025, 12)):
        for i in range(N):
            for v0, v1 in ((.12, .46), (.54, .88)):
                u = .06 + .9 * i / N; w = .034; e = .022; lipat({q: f(a, b, c, d, uu, vv) + n * k for q, uu, vv in (('a', u, v0), ('b', u + w, v0), ('c', u + w + e, v1), ('d', u + e, v1))}, ['a b c d'], KARET, (.24, .1, .2), b=.0012, tebal=.002, lapis=False, nama='karet_kaki')
    U = T(j0=(737, 1013, .229), j1=(1090, 998, .218), jb=(1190, 998, .211), j2=(1242, 1013, .201), se=(1441, 1013, .184), k0=(607, 1046, .172), k1=(700, 1047, .180), k2=(1422, 1046, .165)); U = tengah(U, 'k0', 'k1', 'k2')
    lipat(U, ['k0 j0 k1', 'j0 j1 jb j2 se k2 k1', 'k0 k1 k10 k00', 'k1 k2 k20 k10'], PLASTIK, (0, .40, .10), utuh=True, b=.003, nama='perut')
    # wall behind the front wheel
    V = {k: np.array(v) for k, v in dict(a=(.168, .165, .43), b=(.150, .47, .56), c=(.17, .60, .60), d=(0, .165, .43), e=(0, .47, .50), f=(0, .62, .53), g=(.205, .575, .65), h=(.165, .30, .47)).items()}
    lipat(V, ['a b e d', 'b c f e', ('a h g c b', KASAR)], KASAR, (0, .40, .10), utuh=True, b=.003, nama='dinding')
    # liner of the opening: battery hump between the knees and the wall behind the bars
    L = tengah(T(i0=(884, 302, .185), i1=(720, 517, .189), i2=(720, 577, .189), v1=(873, 768, .164), v2=(961, 768, .159), w0=(1099, 604, .137), w1=(1165, 531, .119), t0=(930, 284, .165), t1=(787, 478, .150), t2=(787, 532, .150), t3=(902, 700, .130), t4=(978, 700, .125), t5=(1086, 573, .110), t6=(1148, 569, .110)), 't0', 't1', 't2', 't3', 't4', 't5', 't6')
    lipat(L, ['i0 t0 t1 i1', 'i1 t1 t2 i2', 'i2 t2 t3 v1', 'v1 t3 t4 v2', 'v2 t4 t5 w0', 'w0 t5 t6 w1', ('t0 t00 t10 t1', PLASTIK), ('t1 t10 t20 t2', PLASTIK), ('t2 t20 t30 t3', PLASTIK), ('t3 t30 t40 t4', KASAR), ('t4 t40 t50 t5', PLASTIK), ('t5 t50 t60 t6', PLASTIK)], PLASTIK, (0, .62, .85), utuh=True, b=.004, nama='pelapis')
    g = lambda u, v, d=.003: (L['t1'] * (1 - v) + L['t0'] * v) * [u, 1, 1] + [0, .5 * d, -d]  # two lids of the glove box and the lock below the bars
    for s in (1, -1): lipat(dict(a=g(.12 * s, .86), b=g(.86 * s, .86), c=g(.86 * s, .52), d=g(.45 * s, .52), e=g(.12 * s, .66)), ['a b c d e'], KASAR, (0, .8, .6), b=.002, tebal=.003, sisi=(1,), lapis=False, nama='laci')
    putar(g(0, .60, .002), (0, .3, -1), [(0, .017), (.003, .016), (.004, .010), (.002, .009), (.002, 1e-9)], RANGKA, 12, 'kunci')
    for i in range(5): p = (L['t4'] * (1 - .2 - .13 * i) + L['t5'] * (.2 + .13 * i)) * [0, 1, 1]; kotak(p + [0, .002, .001], (.13, .003, .006), 45, KASAR, .001, 'karet_kaki')
    kotak(titik(1115, 566, 0), (.055, .006, .022), 0, KILAP, .002, 'kunci_jok')

# ---------- screen with its vent, deck, instrument ----------
def kaca():
    P = T(kb=(387, 430, .113), kt=(635, 78, .108), ks=(526, 232, .184), vt=(432, 366, .134)); P = tengah(P, 'kb', 'kt', 'vt'); o = (0, .85, .30); n = np.cross(P['kt'] - P['kt0'], P['kb0'] - P['kt0']); n /= np.linalg.norm(n); n *= np.sign(n[2])
    lipat(P, ['kb0 kb vt vt0'], KILAP, o, utuh=True, b=.002, tebal=.004, nama='kaki_kaca')
    e = lambda t, u: P['kb0'] * (1 - t) + P['vt0'] * t + np.array([u * (.113 + .021 * t), 0, 0]) + n * .003
    lipat({k: e(*v) for k, v in dict(a=(.14, .90), b=(.88, .92), a0=(.14, 0), b0=(.88, 0)).items()}, ['a0 a b b0'], HITAM, o, utuh=True, b=.001, tebal=.002, lapis=False, nama='lubang')
    for t in (.36, .62): p, q = e(t, .88) + n * .001, e(t + .10, .89) + n * .001; lipat(dict(a=p, b=q, a0=p * [0, 1, 1], b0=q * [0, 1, 1]), ['a0 a b b0'], PLASTIK, o, utuh=True, b=.001, tebal=.002, lapis=False, nama='lubang')
    L = [P[k] for k in ('vt', 'ks', 'kt')]; r = .0042  # the edge of the clear pane; the pane itself is KACA_ASLI in modif.js
    for s in (1, -1): pipa([(*(p * [s, 1, 1]), r) for p in L], KACA, 5, 'rangka_kaca')
    pipa([(*(P['kt'] * [s, 1, 1]), r) for s in (1, -1)], KACA, 5, 'rangka_kaca')
    # cheeks and deck between the screen and the hood
    D = T(kb=(390, 428, .112), ky=(560, 331, .193), ap=(876, 263, .208), vt=(436, 366, .130), c1=(515, 276, .160), c2=(556, 225, .150), d1=(690, 225, .120), d2=(800, 256, .150), r0=(932, 247, .176), r1=(932, 284, .166), i0=(884, 301, .186)); D = tengah(D, 'vt', 'c1', 'c2', 'd1', 'd2', 'r0', 'r1')
    lipat(D, ['kb ky c1 vt', 'ky d2 d1 c2 c1', 'ky ap r0 d2', ('vt c1 c10 vt0', HITAM), ('c1 c2 c20 c10', KASAR), ('c2 d1 d10 c20', KASAR), ('d1 d2 d20 d10', KASAR), 'r0 r1 i0 ap'], PLASTIK, (0, .82, .30), utuh=True, b=.003, nama='geladak')
    # open bin behind the instrument
    G = dict(a=D['d2'], b=D['r0'], a0=D['d20'], b0=D['r00']); G['m'] = (G['a'] + G['b']) / 2 * [.88, 1, 1] - [0, .045, 0]; G['m0'] = G['m'] * [0, 1, 1]; lipat(G, ['a0 a m m0', 'm b b0 m0', 'a b m'], KASAR, (0, .5, .24), utuh=True, b=.002, nama='laci_atas'); [kotak(G['m0'] + [.011 * i, .008, .005], (.004, .004, .05), 0, HITAM, .001, 'kisi') for i in range(-6, 7)]

def layar():
    a, b = titik(637, 143, 0), titik(668, 228, 0); v = (a - b) / np.linalg.norm(a - b); n = np.cross([1., 0, 0], v); n *= -np.sign(n[2]); o = (a + b) / 2; h = np.linalg.norm(a - b) / 2; w = .142; Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d
    R = lambda sx, sy, d, y=0: [Q(p, q + y, d) for p, q in ((-w * sx, -h * sy + .01), (-w * sx, h * sy - .01), (-w * sx + .01, h * sy), (w * sx - .01, h * sy), (w * sx, h * sy - .01), (w * sx, -h * sy + .01), (w * sx - .01, -h * sy), (-w * sx + .01, -h * sy))]
    kulit([R(.55, .55, -.060), R(.96, .92, -.030), R(1, 1, -.004), R(.985, .98, 0), R(.955, .90, 0), R(.95, .89, -.002)], PLASTIK, 'layar'); kotak(o - n * .040 - [0, .055, 0], (.16, .07, .04), 20, KASAR, .006, 'layar')
    def gores(P, F, mt, d): p = _isi('layar', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; seg = lambda L, mt, d=.0010: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, d)
    W, H = w * .945, h * .885; m = lambda *c: (*c, .6, 0)  # pale sky over blue hills, as the maker shows it; white numbers
    for i in range(4): seg([(-W, -H + 2 * H * (.25 + .1875 * i), W, -H + 2 * H * (.25 + .1875 * (i + 1)))], m(*(np.array([.17, .33, .56]) * (1 - .22 * i) + np.array([.0, .02, .05]))), -.0005)
    x = np.linspace(-W, W, 13); y1 = -H + 2 * H * (.30 + .10 * np.array([.2, .9, .5, 1.4, .8, .2, .5, 0, .6, 1.2, .7, 1.1, .4])); y2 = -H + 2 * H * (.17 + .08 * np.array([.6, .2, .9, .4, .1, .8, .5, 1., .3, .5, .9, .3, .7]))
    for y, mt, d in ((y1, m(.055, .125, .235), 0), (y2, m(.020, .050, .105), .0004)): gores([(p, q) for p, r_ in zip(x, y) for q in (-H, r_)], [t for i in range(12) for t in ([2 * i, 2 * i + 2, 2 * i + 1], [2 * i + 1, 2 * i + 2, 2 * i + 3])], mt, d)
    TERANG = m(.80, .84, .88); t = .0022; dig = lambda x0, S: [(x0 + a * .012, .000 + b * .012, x0 + c * .012 + (t if a == c else 0), .000 + d * .012 + (t if b == d else 0)) for a, b, c, d in S]
    seg(dig(-.014, [(1, 0, 1, 2)]) + dig(.002, [(0, 0, 1, 0), (0, 1, 1, 1), (0, 2, 1, 2), (0, 0, 0, 2), (1, 0, 1, 2)]), TERANG)
    seg([(-.095, .020, -.082, .0225), (-.095, .013, -.0925, .0225), (-.074, .018, -.050, .021), (-.074, .011, -.058, .0125), (-.100, .002, -.050, .0035), (.060, .018, .085, .0205), (.112, .020, .1145, .032), (.1145, .0205, .120, .023), (.1145, .029, .120, .0315), (.119, .0225, .1215, .0295)] + [(.055 + .0065 * i, .004 + [0, .003, .005, .003, .001, .004, .006, .004][i], .0615 + .0065 * i, .0055 + [0, .003, .005, .003, .001, .004, .006, .004][i]) for i in range(8)] + [(-.115, -.0365, -.104, -.032), (-.100, -.036, -.070, -.033), (-.050, -.036, -.010, -.0335), (.070, -.036, .090, -.034)], TERANG); seg([(.106, .008, .121, .0105)], m(.05, .60, .12))

# ---------- handlebar ----------
def stang():
    m = Motor('ola'); K = lambda *a: np.isin(m.komp, a) & m.ada
    pipa([(0, .90, .31, .030), (0, 1.005, .275, .030)], RANGKA, 12, 'kepala')
    lipat({k: np.array(v) for k, v in dict(a=(.085, 1.018, .345), b=(.085, 1.030, .285), c=(.075, .985, .355), d=(.075, .985, .262), a0=(0, 1.020, .350), b0=(0, 1.034, .285), c0=(0, .980, .360), d0=(0, .980, .255)).items()}, ['a0 a b b0', 'a c d b', 'a0 c0 c a', 'b d d0 b0'], PLASTIK, (0, 1.0, .31), utuh=True, b=.004, nama='jepit')
    for s, g, tu in ((1, 37, 55), (-1, 38, 54)):
        balok([(.062, 1.000, .318, .022, .024), (.110, 1.028, .255, .023, .025), (.160, 1.062, .178, .024, .027), (.182, 1.068, .150, .022, .024)], PLASTIK, 'lengan_stang', (s,))
        # the block with the switches: a tilted face with a ringed knob and a white mark
        c = np.array([s * .205, 1.068, .118]); u = np.array([s * .90, -.09, -.43]); u /= np.linalg.norm(u); w = np.array([0, .72, -.69]); w -= u * (w @ u); w /= np.linalg.norm(w); v = np.cross(u, w); v *= np.sign(v[1]); O = lambda a, b, d: c + u * a + v * b + w * d
        rg = lambda k, d: [O(a * k, b * k, d) for a, b in ((-.040, -.016), (-.030, -.026), (.026, -.026), (.042, -.016), (.042, .012), (.034, .024), (-.026, .026), (-.040, .016))]
        kulit([rg(.75, -.034), rg(1, -.020), rg(1, .012), rg(.93, .017)], PLASTIK, 'sakelar'); putar(O(.010, 0, .0165), w, [(0, .0140), (.0018, .0136), (.0018, .0118)], (.62, .64, .66, .3, .1), 18, 'sakelar'); putar(O(.010, 0, .0160), w, [(0, .0118), (.0035, .0100), (.0045, .004), (.0045, 1e-9)], KILAP, 14, 'sakelar'); kotak(O(-.022, .010, .0172), (.013, .0035, .003), 45, (.60, .62, .64, .4, 0), .0005, 'sakelar')
        kotak(O(.030, -.006, -.030), (.016, .012, .010), 0, KASAR, .002, 'sakelar'); kotak(O(.044, -.014, .012), (.008, .020, .010), 20, (.10, .10, .105, .5, 0), .001, 'sakelar')
        # brake fluid box ahead of it
        lipat({k: np.array([s * x_, y, z]) for k, x_, y, z in (('a', .146, 1.104, .232), ('b', .212, 1.098, .206), ('c', .220, 1.092, .152), ('d', .158, 1.098, .176), ('e', .146, 1.070, .236), ('f', .212, 1.064, .210), ('g', .220, 1.062, .156), ('h', .158, 1.068, .180))}, ['a b c d', 'a e f b', 'b f g c', 'c g h d', 'd h e a'], PLASTIK, (s * .18, 1.08, .19), b=.003, sisi=(1,), nama='minyak_rem')
        d_ = np.array([s * .064, -.018, -.232]); donor(m, K(g), d_, nama='gagang', mat=KARET); donor(m, K(tu), d_ + [0, .004, .006], nama='tuas', mat=ABU); e = np.array([s * .386, 1.0405, .030]); putar(e, (s * .90, -.09, -.43), [(-.004, .0165), (.012, .0165), (.017, .012), (.017, 1e-9)], ABU, 12, 'ujung_stang'); pipa([(s * .20, 1.066, .118, .0105), (s * .385, 1.041, .036, .0105)], RANGKA, 8, 'stang')
        # mirror: bent stem, a five-sided head
        selang([(s * .172, 1.095, .200), (s * .186, 1.128, .196), (s * .225, 1.158, .186), (s * .262, 1.172, .178)], .0052, RANGKA, 6, 3); putar((s * .172, 1.092, .200), (0, 1, 0), [(0, .010), (.012, .009), (.015, .006), (.015, 1e-9)], KARET, 10)
        c = np.array([s * .312, 1.190, .165]); n = np.array([-s * .20, .03, -1.]); n /= np.linalg.norm(n); e = np.cross([0, 1., 0], n); e /= np.linalg.norm(e); e *= np.sign(e[0] * s); f = np.cross(n, e); f *= np.sign(f[1]); G = np.array([(-.062, .010), (-.050, .034), (.010, .045), (.062, .030), (.066, -.004), (.040, -.036), (-.030, -.034), (-.058, -.014)]); O2 = lambda k, d: [c + e * a * k + f * b * k + n * d for a, b in G]
        kulit([O2(.50, -.030), O2(.86, -.020), O2(1, -.004), O2(.98, .003)], PLASTIK, 'spion'); kulit([O2(.93, .0), O2(.92, .0038)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .150, 1.075, .230), (s * .115, 1.050, .290), (s * .06, 1.01, .335), (s * .03, .95, .36)], .0045, KARET, 5)

# ---------- front wheel cover, mudguard, wishbone fork ----------
def depan():
    y, z = AD
    for s in (1, -1):
        # dished cover, a plate that runs back from it to the arm
        a = np.radians(np.arange(0, 360, 15)); r_ = lambda q: np.where((q > np.radians(75)) & (q < np.radians(170)), 1., 1.)
        R = lambda r, x: [(s * x, y + r * np.sin(q), z + r * np.cos(q)) for q in a]
        kulit([R(.150, .046), R(.170, .052), R(.166, .058), R(.128, .078), R(.112, .090)], PLASTIK, 'tutup_roda')
        lempeng(bulat([(z + .070, y + .118), (z - .060, y + .110), (z - .176, y + .050), (z - .186, y - .010), (z - .178, y - .058), (z - .060, y - .112), (z + .050, y - .108), (z + .108, y), ], .020, 3), s * .060, s * .098, PLASTIK, .012, 'tutup_roda')
        putar((s * .096, y, z), (s, 0, 0), [(0, .102), (.008, .098), (.009, .078), (.004, .075), (.006, .070), (.012, .068), (.014, .048), (.010, .046), (.018, .043), (.027, .038), (.028, 1e-9)], ABU, 28, 'tutup_roda')
        for i in range(36): q = i * np.pi / 18; p = np.array([s * .1052, y + .088 * np.sin(q), z + .088 * np.cos(q)]); t1, t2 = np.array([0, np.sin(q), np.cos(q)]), np.array([0, np.cos(q), -np.sin(q)]); lipat(dict(a=p + t1 * .0085 + t2 * .0022, b=p + t1 * .0085 - t2 * .0022, c=p - t1 * .0085 - t2 * .0018, d=p - t1 * .0085 + t2 * .0018), ['a b c d'], HITAM, (0, y, z), b=.0005, tebal=.001, lapis=False, sisi=(1,), nama='sirip')
        # arm from the axle up to the frame, amber reflector on its front edge
        A = {k: np.array(v) * [s, 1, 1] for k, v in dict(a=(.088, .425, .800), b=(.092, .552, .708), c=(.092, .540, .640), d=(.088, .400, .600), e=(.098, .330, .590), f=(.098, .345, .840)).items()}; lipat(A, ['a b c d e f'], PLASTIK, (0, .45, .7), b=.004, tebal=.014, sisi=(1,), nama='garpu')
        lipat({k: v * [s, 1, 1] for k, v in T(a=(290, 726, .1045), b=(342, 726, .1035), c=(336, 742, .1045), d=(290, 800, .1065), e=(256, 820, .1065)).items()}, ['a b c d e'], AMBER, (0, .4, .7), b=.0015, tebal=.004, sisi=(1,), nama='mata_kucing')
        balok([(.080, .52, .690, .014, .030), (.092, .60, .610, .013, .026), (.080, .70, .540, .012, .022)], RANGKA, 'garpu', (s,)); pipa([(s * .06, .56, .60, .011), (s * .14, .50, .52, .011)], ABU, 7, 'garpu'); pipa([(s * .06, .66, .55, .010), (s * .14, .60, .50, .010)], ABU, 7, 'garpu')
        selang([(s * .085, .36, .58), (s * .115, .42, .55), (s * .10, .50, .53), (s * .07, .60, .50)], .0042, KARET, 5)
        kotak((s * .070, .33, .575), (.020, .085, .045), 25, MESIN, .005, 'kaliper')
    pipa([(-.095, y, z, .010), (.095, y, z, .010)], BAJA, 8, 'as'); cakram(AD, .052, .130, .090, .0045, 36)
    pipa([(0, .60, .585, .026), (0, .72, .52, .026)], ABU, 12, 'peredam'); kotak((0, .60, .575), (.17, .05, .06), 20, RANGKA, .006, 'garpu'); kotak((0, .72, .47), (.20, .16, .16), 0, HITAM, .02, 'rongga')
    sabuk(AD, 78, 143, 13, garis([(78, .292), (100, .290), (125, .288), (143, .292)]), garis([(78, .062), (95, .078), (125, .080), (137, .070), (143, .052)]), garis([(78, .03), (90, .06), (125, .085), (137, .06), (143, .008)]), KASAR, 'spatbor_depan')
def sabuk(ax, q0, q1, n, rr, ww, dd, mat, nama):  # a mudguard with side walls; angles from straight ahead (0) over the top (90)... here counted from the rear
    R = []
    for q in np.linspace(q0, q1, n):
        a = np.radians(180 - q); r, w, e = float(rr(q)), float(ww(q)), float(dd(q)); L = [(w * b, r - e * c) for b, c in zip([-1, -.96, -.62, 0, .62, .96, 1], [1, .22, .03, 0, .03, .22, 1])]; R.append([(c, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
    kulit(R, mat, nama)

# ---------- seat ----------
def jok():
    P = T(m0=(1146, 443, 0), a0=(1152, 446, .098), a1=(1143, 461, .100), f0=(1190, 518, .146), g0=(1188, 529, .147), n0=(1143, 461, 0), n1=(1165, 500, .108), n2=(1165, 500, 0), f1=(1430, 455, .150), m1=(1433, 434, 0), e1=(1433, 435, .098), g1=(1430, 528, .156), f2=(1590, 402, .132), m2=(1600, 381, 0), e2=(1598, 383, .090), g2=(1610, 459, .146), f3=(1905, 402, .098), m3=(1908, 383, 0), e3=(1908, 384, .072), g3=(1780, 447, .128), g4=(1905, 432, .102), g40=(1905, 432, 0))
    lipat(P, ['m0 a0 e1 m1', 'a0 f0 f1', 'a0 f1 e1', 'm1 e1 e2 m2', 'e1 f1 f2 e2', 'm2 e2 e3 m3', 'e2 f2 f3 e3', 'f0 g0 g1 f1', 'f1 g1 g2 f2', 'f2 g2 g3 g4 f3', 'm0 n0 a1 a0', 'a0 a1 n1 f0', 'n0 n2 n1 a1', 'n1 g0 f0', 'm3 e3 f3 g4 g40'], JOK, (0, .68, -.5), utuh=True, b=.007, tebal=.012, nama='jok', belakang=KASAR)
    B = T(a=(1192, 533, .140), b=(1430, 533, .140), c=(1605, 470, .125), d=(1880, 450, .095), e=(1880, 470, .08)); kotak((0, .69, -.30), (.24, .03, .30), 0, KASAR, .005, 'alas_jok'); kotak((0, .70, -.14), (.20, .05, .05), 0, HITAM, .005, 'alas_jok')
    L = [P[k] for k in ('f0', 'f1', 'f2', 'f3')]
    for s in (1, -1): pipa([(*(p * [s, 1, 1] + [s * -.001, -.004, 0]), .0016) for p in L], (.07, .07, .07, .6, 0), 3, 'jahitan')

# ---------- tail: beam, grab rails, fins with the red strip ----------
def ekor():
    o = (0, .72, -.60)
    P = T(a=(1440, 530, .150), b=(1466, 545, .152), c=(1515, 593, .154), d=(1580, 595, .154), e=(1628, 552, .150), f=(1640, 530, .146), g=(1680, 522, .140), h=(1890, 510, .098), i=(1885, 462, .098), j=(1780, 452, .125), k=(1612, 463, .144), kk=(1602, 486, .150)); P = tengah(P, 'g', 'h')
    lipat(P, ['a k kk f e d c b', 'k j i h g f kk', 'g h h0 g0'], PLASTIK, o, b=.004, tebal=.010, nama='balok_ekor')
    lipat(T(a=(1467, 541, .159), b=(1597, 490, .157), c=(1572, 578, .160), d=(1562, 585, .160), e=(1510, 583, .160)), ['a b c d e'], KASAR, o, b=.003, tebal=.004, lapis=False, nama='sisipan')
    D = tengah(T(a=(1905, 385, .072), b=(1996, 396, .098), c=(1998, 404, .104), d=(1950, 440, .108), e=(1905, 420, .098), f=(1988, 462, .098), g=(1935, 462, .100), h=(1905, 455, .098)), 'a', 'b', 'c', 'd', 'f')
    lipat(D, ['a0 a b b0', 'a e c b', 'b c c0 b0', 'e h g d c', 'c d d0 c0'], PLASTIK, o, utuh=True, b=.003, nama='ujung_ekor')
    M = tengah(T(a=(1946, 441, .110), b=(1994, 442, .096), c=(1990, 459, .094), d=(1942, 460, .110)), 'b', 'c'); lipat(M, ['a b c d', 'b b0 c0 c'], MERAH, o, utuh=True, b=.0012, tebal=.003, nama='lampu_ekor', lapis=False)
    F = T(a=(1886, 462, .104), b=(1936, 462, .112), c=(2012, 530, .118), d=(2006, 536, .118), e=(1962, 535, .112), f=(1892, 512, .100)); F.update({k + 'i': v - [.030, 0, 0] for k, v in F.items()}); lipat(F, ['a b c d e f', 'b bi ci c', 'c ci di d', 'ai fi ei di ci bi', 'd di ei e', 'e ei fi f'], PLASTIK, (.09, .70, -.92), b=.002, lapis=False, nama='sirip_ekor')
    for i in range(6): t = i / 6; p, q = F['b'] * (1 - t) + F['c'] * t, F['f'] * (1 - t) + F['e'] * t; r = p * .75 + q * .25; lipat(dict(a=p * .96 + q * .04 + [.002, 0, 0], b=r + [.002, 0, 0], c=r + [.002, -.004, 0], d=p * .96 + q * .04 + [.002, -.004, 0]), ['a b c d'], HITAM, (.09, .70, -.92), b=.0005, tebal=.001, lapis=False, nama='sirip_ekor')
    lipat({k: np.array(v) for k, v in dict(a=(.075, .725, -.955), b=(.075, .675, -.945), a0=(0, .725, -.955), b0=(0, .670, -.945), c=(.085, .720, -.90), d=(.085, .675, -.90)).items()}, ['a0 a b b0', 'a c d b'], KASAR, (0, .7, -.8), utuh=True, b=.003, nama='ujung_ekor')
    # grab rails: a flat bar on each side that starts under the seat
    for s in (1, -1): balok([(*(titik(px, py, x)), a, h) for px, py, x, a, h in ((1782, 446, .128, .008, .006), (1808, 430, .150, .010, .010), (1840, 414, .164, .012, .010), (1900, 413, .168, .013, .010), (1960, 414, .166, .012, .010), (1988, 408, .160, .010, .007))], PLASTIK, 'behel', (s,)); balok([(*titik(1945, 418, .160), .008, .008), (*titik(1940, 425, .100), .008, .010)], PLASTIK, 'behel', (s,))
    # frame between the seat and the body: battery box, struts, shock absorber
    a, b = titik(1700, 560, 0), titik(1873, 591, 0); kotak((a + b) / 2, (.19, abs(b - a)[1], abs(b - a)[2]), 0, KASAR, .004, 'kotak_rangka'); [putar((s * .095, *((a + b) / 2 + [0, 0, -.04])[1:]), (s, 0, 0), [(0, .009), (.003, .008), (.003, .004), (.001, 1e-9)], RANGKA, 8, 'baut') for s in (1, -1)]
    for s in (1, -1): balok([(*titik(1640, 545, .115), .012, .014), (*titik(1700, 600, .110), .012, .014)], RANGKA, 'rangka', (s,)); pipa([(*(titik(1615, 556, .085) * [s, 1, 1]), .012), (*(titik(1700, 610, .085) * [s, 1, 1]), .012)], ALU, 9, 'peredam')

# ---------- rear: drive unit at the left, arm and disc at the right, mudguard with plate carrier ----------
def belakang():
    y, z = AB
    kotak((.075, .300, -.52), (.075, .110, .36), 0, MESIN, .014, 'karter'); lempeng(bulat([(-.36, .330), (-.40, .270), (-.52, .238), (-.72, .222), (-.74, .300), (-.60, .345)], .014), .060, .128, RANGKA, .008, 'karter')
    c = (.098, .270, -.706); putar(c, (1, 0, 0), [(-.02, .118), (.014, .114), (.018, .100), (.030, .094), (.034, .074), (.026, .070), (.026, .056), (.036, .052), (.038, 1e-9)], ABU, 30, 'motor'); baut([(.112, c[1] + .107 * np.sin(q), c[2] + .107 * np.cos(q)) for q in np.arange(9) * 2 * np.pi / 9 + .2], .0065, RANGKA)
    kotak((.118, .272, -.835), (.018, .040, .050), 0, MESIN, .005, 'kaliper'); balok([(.118, .345, -.800, .008, .022), (.112, .318, -.845, .008, .018), (.108, .285, -.860, .008, .014)], RANGKA, 'kaliper', (1,)); baut([(.127, .350, -.800), (.128, .288, -.842)], .007)
    cakram(AB, -.074, .125, .080, .0045, 36); cakram(AB, .090, .130, .100, .004, 36); putar((-.066, *AB), (-1, 0, 0), [(0, .078), (.012, .074), (.014, .05), (.03, .045), (.03, 1e-9)], PELEK, 20, 'roda_belakang')['roda'] = AB
    lempeng(bulat([(-.36, .335), (-.38, .270), (-.70, .232), (-.785, .250), (-.800, .290), (-.775, .325), (-.60, .345)], .016), -.108, -.132, RANGKA, .006, 'lengan'); lempeng(bulat([(-.42, .318), (-.43, .288), (-.72, .262), (-.765, .285), (-.74, .310), (-.60, .325)], .010), -.130, -.135, ABU, .002, 'lengan'); putar((-.134, *AB), (-1, 0, 0), [(0, .022), (.008, .020), (.008, .012), (.016, .011), (.016, 1e-9)], BAJA, 12, 'as'); pipa([(-.13, y, z, .010), (.10, y, z, .010)], BAJA, 8, 'as'); kotak((-.092, .355, -.690), (.030, .040, .070), 15, MESIN, .006, 'kaliper')
    S1.AB[:], lama = AB, S1.AB.copy(); ax = AB
    R = []  # broad mudguard: it starts under the body and ends in a pointed flap
    for q, r, w, e in ((62, .312, .080, .05), (80, .322, .104, .07), (95, .325, .118, .10), (110, .322, .122, .13), (125, .318, .120, .13), (138, .315, .112, .11), (150, .314, .100, .09), (162, .318, .086, .07), (172, .322, .066, .045), (180, .326, .040, .012)):
        a = np.radians(q); L = [(w * b, r - e * c_) for b, c_ in zip([-1, -.97, -.60, 0, .60, .97, 1], [1, .20, .03, 0, .03, .20, 1])]; R.append([(p, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for p, g in L + [(p * .95, g - .004) for p, g in reversed(L)]])
    kulit(R, KASAR, 'spatbor_belakang'); S1.AB[:] = lama
    D = tengah(T(a=(1905, 628, .062), b=(2030, 660, .055), c=(2094, 678, .045), d=(2040, 684, .055), e=(1985, 668, .060)), 'a', 'b', 'c', 'd', 'e'); lipat(D, ['a0 a b b0', 'b c c0 b0', 'a e d c b', 'c d d0 c0', 'd e e0 d0'], PLASTIK, (0, .54, -.95), utuh=True, b=.002, nama='lidah')  # tongue over the mudguard
    a, b = titik(2042, 688, 0), titik(2050, 720, 0); kotak((a + b) / 2, (.076, .034, .010), 12, PLASTIK, .002, 'mata_kucing'); kotak((a + b) / 2 - [0, 0, .005], (.068, .027, .006), 12, MERAH, .001, 'mata_kucing')
    kotak((0, .400, -1.088), (.200, .130, .006), 14, KASAR, .002, 'dudukan_pelat'); [balok([(.030, .440, -1.050, .006, .008), (.030, .425, -1.085, .006, .008)], RANGKA, 'dudukan_pelat', (s,)) for s in (1, -1)]
    kotak((0, .590, .878), (.05, .07, .010), 0, PLASTIK, .002, 'dudukan_pelat')  # holder of the front plate under the nose
    # side stand
    pipa([(.120, .182, -.16, .011), (.150, .174, -.20, .010), (.160, .170, -.36, .009)], RANGKA, 7, 'standar'); kotak((.160, .168, -.372), (.026, .010, .040), 0, RANGKA, .002, 'standar'); kotak((.09, .185, -.19), (.13, .02, .05), 0, RANGKA, .003, 'standar')

# ---------- light wear: a new bike that has seen a few dusty roads ----------
SKALA, ZP, YP = 452, -.905, .985  # pixels per metre and upper left corner (z, y) of the chart of the paint
def aus(L):
    b = np.column_stack([L['C'][:, :3], L['RM']]); q = (np.abs(b - np.array(CAT)).max(1) < 2e-3) * 1
    t = np.repeat(q[L['F']].max(1), 3); _, i, j = np.unique(np.column_stack([L['F'].ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3); peta = t[i]
    P = L['V'][L['F']]; sb = np.repeat(np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])).argmax(1), 3); lebar = np.array([tuple(q) in RATA for q in np.round(L['V'] * 1e5).astype(int)])[L['F']].any(1); sb[~np.repeat(lebar, 3)] = 3; _, i, j = np.unique(np.column_stack([L['F'].ravel(), sb]), axis=0, return_index=True, return_inverse=True); peta = peta[L['F'].ravel()[i]]; sb = sb[i]; L = {k: a if k == 'F' else a[L['F'].ravel()[i]] for k, a in L.items()}; L['F'] = j.reshape(-1, 3)
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'], L['RM']; UV0 = L['UV'].copy(); x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy()
    polos = np.abs(UV0 - X.PUTIH).max(1) < 1e-6; ini = lambda *ms: np.any([np.abs(B - np.array(m[:5])).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m)
    n1, n2 = derau(V, .070), derau(V, .022); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.185, .150, .108]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.50, .18, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]
    cat, plastik, gelap, logam = ini(CAT), ini(PLASTIK, KASAR), ini(MESIN, RANGKA, ABU), ini(ALU, BAJA); tapak = ~polos & (UV0[:, 1] < .505); ban = ini(X.BAN); pelek = ini(PELEK); kilap = ini(KILAP); jok_ = ini(JOK)
    campur(plastik, landai(.03, .25, -lek) * (.10 + .3 * n2), (.055, .054, .052), .5); campur(plastik, landai(.40, .60, y) * landai(.3, .95, atas) * .25 * n1, (.034, .034, .033), .62)
    papan = (np.abs(x) > .165) & (y < .60) & (y > .24) & (z > -.35) & (z < .60) & (N[:, 1] > .4); campur(papan & plastik, .30 + .45 * n1, (.070, .063, .052), .85); campur(papan & ini(KARET), .5, (.050, .047, .042), .6)
    q = np.exp(-((z + .32) / .12) ** 2 - (x / .11) ** 2) * landai(.2, .8, atas); campur(jok_, .6 * q, (.036, .035, .034), .46); campur(ini(KARET) & (np.abs(x) > .24) & (y > 1.0), .35, (.030, .029, .028), .65)
    campur(ban & tapak, .70, (.055, .051, .046), .97); campur(ban & ~tapak, .25 * kotor, (.040, .036, .031)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, .30 * kotor, (.060, .050, .038), .75, .05); campur((gelap | plastik) & (rr < .19), .16 * kotor * (.4 + atas), (.085, .070, .052), .75, .1)
    td = bawah * kotor * (.08 + .20 * atas); td = np.where(cat, landai(.48, .18, y) * kotor * .16, td); td = np.where((z < -.80) & (y > .16) & (N[:, 1] < .3) & plastik, .20 * kotor * landai(.60, .3, y), td); campur((cat | plastik | gelap | logam | kilap) & (rr > .23), td, DEBU, .8, 0)
    u, v = UV0.T; U = np.column_stack([u, v]); U[tapak, 1] = v[tapak] * .4; c_ = ~polos & (v > .70) & (u > .6); U[c_, 1] = .212 + (v[c_] - .705) / .21 * .146
    U[polos] = [(PETAK['putih'][0] + PETAK['putih'][2]) / 2 / NP, (PETAK['putih'][3] - 6) / NP]; kena = peta == 1; U[kena] = np.column_stack([(z[kena] - ZP) * SKALA + 4, (YP - y[kena]) * SKALA + PETAK['cat'][1] + 4]) / NP; assert (U[kena] > [0, PETAK['cat'][1] / NP]).all() and (U[kena] < [PETAK['cat'][2] / NP, PETAK['cat'][3] / NP]).all()
    umum = polos & (peta == 0) & (plastik | gelap | logam | jok_ | pelek | ini(KARET) | (ban & ~tapak)); x0, y0, x1, y1 = PETAK['umum']; P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(11); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        for t in range(4):
            q = urut[batas[i]:batas[i + 1]]; q = q[umum[q] & (sb[q] == t)]
            if len(q): Q = V[q]; k = t if t < 3 else besar[kep[q[0]]]; s = np.column_stack([(Q[:, 2] + .35 * Q[:, 0], -Q[:, 1] + .35 * Q[:, 0]), (Q[:, 2] + .35 * Q[:, 1], Q[:, 0] + .35 * Q[:, 1]), (Q[:, 0] + .35 * Q[:, 2], -Q[:, 1] + .35 * Q[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena = kena | umum; W[kena] /= DASAR; C = C.copy(); C[:, :3] = W; print('wear: corners in the charts', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}, gambar()

def gambar():  # tread, disc and the tile of all plain parts as in tools/satria.py, softer; the chart of the paint: a little dust low down, a few fine scratches where shoes and luggage touch
    lama = S0.gambar(np.array([[.01, .80], [.05, .85], [.02, .88]])); g = np.random.default_rng(2025); q = np.asarray(lama, float) / 255; G = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    x0, y0, x1, y1 = PETAK['umum']; G[y0:y1, x0:x1] = DASAR * (G[y0:y1, x0:x1] / DASAR) ** .42
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; f = np.clip(landai(.50, .20, yy) * (.12 + .07 * bising(h, w, 40) + .05 * bising(h, w, 12)), 0, .4); r = np.exp(.014 * bising(h, w, 30) + .008 * bising(h, w, 4))
    im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
    for z, y, sz, sy, k, l, a, sa, s in ((.30, .33, .06, .05, 16, 18, .5, .4, .55), (0, .27, .14, .02, 14, 16, .1, .3, .5), (-.60, .43, .12, .06, 14, 18, .2, .4, .45), (.10, .50, .05, .05, 10, 12, .8, .5, .5), (-.12, .60, .04, .03, 8, 10, .3, .5, .45)):
        for _ in range(k): px, py, ln, an = (z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa); dr.line([(px * 3, py * 3), ((px + ln * np.cos(an)) * 3, (py + ln * np.sin(an)) * 3)], fill=float(s * (.35 + .65 * g.random())), width=2)
    s = np.asarray(im.resize((w, h), Image.BOX)); G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.42, .50, .60])) + s[..., None], .3, 2.6)
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    if '--polos' not in sys.argv: L, im = aus(L)
    else: im = Image.new('RGB', (8, 8), 'white')
    if '--miring' in sys.argv:  # what touches the road first when the bike leans
        o = [(float((p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min()), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:12])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_omo', [L], im, size); print('p_omo:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
