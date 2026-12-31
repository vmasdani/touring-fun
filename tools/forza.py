# Builds the Forza 250 of 2018 to 2020 (jalan-desa/assets/models/p_forza.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/forza.py  and then  python -P tools/cat_motor.py forza        (--potong prints the cut points for DUDUK.forza in modif.js, --miring the parts that touch down first, --daftar the triangles per part)
#
# Taken from the game's own "PCX 160" (p_pcx.glb, see CREDITS.md) and moved to their new places: grips, switches and brake levers. All else is built here in metres (nose at +z,
# y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and the folded panels, wheels and wear of tools/srgt.py. The corners of the panels were solved from
# three photographs (right side, front and rear three-quarter) whose cameras were fitted together; axles at z = +-0.755. A corner is given on the +x side and mirrored.
# No maker's name is on the scooter.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as G
from cat_motor import Motor
from PIL import Image, ImageDraw, ImageFont
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, baut, cincin, garis, arahkan, cakram, donor
from srgt import balok, RATA, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, COR, MERAH, AMBER, BENING, KACA, PUTIHL

AD, AB = np.array([.264, .755]), np.array([.267, -.755])  # axles: y, z
CAT = (.0100, .0280, .082, .3, .22)  # the paint: dark blue. Nothing else has this pair of roughness and metalness, tools/cat/forza.json asks for it
ABU = (.40, .42, .44, .42, .30)  # satin silver of the tunnel, the sills and the trim, as on the photographs (first built dark grey)
PERAK = (.34, .35, .36, .36, .45)  # satin silver of the blade above the lamps
LAYAR = (1., 1., 1., .61, 0)  # the instrument: its drawing is in the picture
G.AD, G.AB, G.CAT, G.HITAMCAT, G.ABUP, G.PELEK, G.ZP, G.YP, G.SKALA = AD, AB, CAT, CAT, ABU, (.016, .016, .017, .36, .3), -.965, 1.005, 400
def lipat(P, L, mat, dalam=(0, .6, 0), halus=34, **a):  # srgt.lipat, but faces that meet at less than `halus` degrees shade as one curved skin: this body is rounded between its creases
    lama = set(RATA); G.lipat(P, L, mat, dalam, **a); Q = np.array(list(P.values()), float); Q = np.vstack([Q, Q * [-1, 1, 1]]); K = [k for k in RATA if k not in lama]; X_ = np.array(K) / 1e5; n = np.array([RATA[k] for k in K]); i = np.array([((Q - p) ** 2).sum(1).argmin() for p in X_])
    for j, k in enumerate(K): q = n[(i == i[j]) & (n @ n[j] > np.cos(np.radians(halus)))].sum(0); RATA[k] = q / np.linalg.norm(q)
T3 = lambda L, k: {q: v for q, v in L.items() if q in k.split()}

def bangun():
    G.roda(AD, .2687, .203, .058, .044, 'roda_depan', 270); G.roda(AB, .2724, .1905, .068, .052, 'roda_belakang', 90)
    cakram(AD, .064, .128, .092, .0045, 40); cakram(AB, -.084, .120, .082, .0045, 40)
    for ax, xx, r, s in ((AD, .0600, .100, 1), (AB, -.0800, .090, -1)):
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(r, -.13), q(r, .13), q(.026, .5)]), s * .030, xx, RANGKA, .002, 'dudukan')['roda'] = ax; c = q(r - .008, 0); putar((xx, c[1], c[0]), (s, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
    putar((.0650, *AD), (1, 0, 0), [(0, .056), (.003, .056), (.003, .040), (0, .040)], BAJA, 30, 'cincin_abs')['roda'] = AD
    depan(); lampu(); visor(); dasbor(); stang(); spion(); garpu(); terowongan(); dek(); ekor(); jok(); mesin(); knalpot(); belakang()

# ---------- front: painted wings, the arrow-shaped trim, the dark shield behind them ----------
W = dict(A1=(.301, .930, .369), A2=(.289, .977, .416), A3=(.271, .985, .502), A4=(.297, .860, .424), A5=(.263, .764, .604), A6=(.268, .757, .649), A7=(.292, .919, .405), S1=(.225, .997, .536), S2=(.206, .944, .595), f1=(.190, .830, .728), f2=(.172, .771, .779), f3=(.158, .712, .808), r1=(.222, .859, .661), r2=(.193, .775, .751), r3=(.170, .710, .793), R4=(.150, .665, .812), A10=(.130, .658, .814),
    A13=(.226, .537, .654), A14=(.266, .788, .472), A15=(.260, .609, .572), A16=(.274, .707, .529), E1=(.226, .602, .645), c12=(.200, .610, .694), c12b=(.224, .592, .673), sl=(.262, .757, .549), V0=(.175, .974, .366), V1=(.130, .910, .309), V2=(.105, .807, .392), T1=(.303, .829, .435), T2=(.266, .601, .546), T3=(.231, .540, .637), T4=(.264, .769, .593), U1=(.262, .818, .401), U5=(.262, .585, .520), U3=(.074, .749, .396), U3b=(.101, .743, .407), U4=(.178, .557, .528), W1=(.222, .526, .649), W2=(.258, .510, .545), W3=(.238, .385, .405), H4=(.158, .432, .404), F1=(.268, .273, .376), F2=(.196, .318, .475), F3=(.142, .196, .460), G3=(.150, .290, .350))
def depan():
    o = (0, .75, .45)
    lipat(W, ['A1 A2 A3 r1 r2 A6 A7', 'A1 A7 A6 A5 A4', 'A3 S1 S2 f1 r1', 'r1 f1 f2 r2', 'r2 f2 f3 r3', 'r3 f3 A10 R4', 'A14 sl A5 A6 A16', 'A16 A6 r2 r3 E1', 'E1 r3 R4 c12', 'A16 E1 c12 c12b A13 A15'], CAT, o, nama='sayap')
    lipat(W, ['V0 V1 A1 A2', 'V1 V2 A4 A1'], CAT, (.1, .75, .55), nama='sayap_dalam')
    lipat(W, ['U1 T1 T4 A5 A4', ('T1 A14 sl T4', KASAR), ('T1 T2 A15 A14', KASAR), ('T2 T3 A13 A15', KASAR), 'U1 U5 T2 T1'], ABU, (.1, .70, .55), nama='panah')
    for a, b in (('T1', 'T2'), ('T2', 'T3'), ('T1', 'T4')): p, q = np.array(W[a]), np.array(W[b]); d = (q - p) * .02; [pipa([(*(p + d) * [s, 1, 1] + [s * .001, 0, 0], .0022), (*(q - d) * [s, 1, 1] + [s * .001, 0, 0], .0022)], ALU, 4, 'garis') for s in (1, -1)]  # bright line along the fold
    lipat(W, ['V2 U1 U5 U4 U3b U3', ('U5 T2 T3 W1 W2', PLASTIK), ('U4 U5 W2 W3 H4', PLASTIK), ('W2 W1 F2 F1 W3', PLASTIK), ('H4 W3 F1 G3', KASAR)], KASAR, (.15, .50, .75), nama='perisai')
    # inside of the wheel arch, with ribs beside the wheel and the flap behind it
    I = dict(T3(W, 'W1 F2 F3 A13 c12 A10'), i2=(.105, .525, .540), i3=(.105, .320, .462), i4=(.080, .165, .468), j2=(0, .530, .535), j3=(0, .320, .455), j4=(0, .165, .466), c1=(0, .634, .836), c2=(.100, .640, .775))
    lipat(I, ['W1 i2 i3 F2', 'F2 i3 i4 F3', 'i2 j2 j3 i3', 'i3 j3 j4 i4', 'A10 c12 i2 j2 c1 c2', 'c12 A13 W1 i2'], KASAR, (0, .60, .30), utuh=True, nama='sepatbor_dalam')
    for s in (1, -1): [kotak((s * .148, .300 + .030 * i, .478 + .0010 * i), (.075, .010, .020), 0, KASAR, .002, 'rusuk') for i in range(5)]
    lipat(dict(a=(.062, .400, .478), b=(.062, .280, .470), c=(.055, .155, .490), d=(.040, .138, .500), a0=(0, .400, .474), b0=(0, .280, .466), c0=(0, .155, .486), d0=(0, .136, .498)), ['a b b0 a0', 'b c c0 b0', 'c d d0 c0'], PLASTIK, (0, .25, .8), utuh=True, tebal=.006, nama='lidah_depan')

# ---------- lamps, the grey blade of the nose, chin ----------
N = dict(T3(W, 'S1 S2 f1 f2 f3 A10'), lt1=(.183, .886, .708), lt2=(.120, .823, .796), lt3=(.075, .752, .846), lt4=(.034, .706, .866), lb0=(.148, .668, .828), lb1=(.095, .655, .848), c0=(0, .640, .866), n0=(0, .706, .872), n1=(0, .841, .812), n2=(0, .800, .836), s1=(.198, .990, .628), s2=(.146, .893, .717), s3=(.070, .849, .802), s4=(.045, .822, .822), v2=(.080, .873, .772), mb=(.125, .968, .682), c1=(0, .626, .845), c2=(.100, .634, .775))
def lampu():
    o = (0, .80, .45)
    lipat(N, ['S1 s1 s2 lt1 S2', 's2 s3 lt2 lt1', 's3 s4 lt3 lt2', 's4 n1 n2 lt4 lt3', 'n2 n0 lt4', ('s1 mb v2 s3 s2', PLASTIK), ('v2 n1 s4 s3', PLASTIK)], PERAK, o, utuh=True, nama='hidung')
    lipat(N, ['S2 lt1 f1', 'f1 lt1 lt2 f2', 'f2 lt2 lt3 f3', 'f3 lt3 lt4 lb1 lb0', ('lt4 n0 c0 lb1', BENING)], KACA, o, utuh=True, b=.0015, nama='lampu')
    lipat(N, ['A10 f3 lb0', 'A10 lb0 lb1 c2', 'lb1 c0 c1 c2'], KASAR, o, utuh=True, nama='dagu')
    # what shines behind the glass: rows of fins along the blade, the bar below them, the reflector low beside the chin
    A = kurva([N['S2'], N['lt1'], N['lt2'], N['lt3'], N['lt4']], 12); B = kurva([N['S2'], N['f1'], N['f2'], N['f3'], N['lb1']], 12); n = len(A) - 1; Lt = lambda t, s: (lambda p, q: p * (1 - s) + q * s)(*[np.array([np.interp(t * n, range(n + 1), R[:, i]) for i in range(3)]) for R in (A, B)]); ang = lambda p: p + np.array([.0015, .0025, .0045])
    def jalur(t0, t1, s0, s1, m, mt, k=3, u0=None):
        tt = np.linspace(t0, t1, k + 1)
        for a, b in zip(tt, tt[1:]): lipat(dict(a=ang(Lt(a, s0)), b=ang(Lt(b, s0)), c=ang(Lt(b, s1)), d=ang(Lt(a, s1))), ['a b c d'], mt, o, b=.0005, tebal=.002, nama='lampu', lapis=False)
    for i in range(4): jalur(.50 + .07 * i, .96, .06 + .115 * i, .095 + .115 * i, 1, PUTIHL, 4)
    jalur(.05, .48, .50, .62, 1, PUTIHL, 4); jalur(.66, .95, .60, .68, 1, PUTIHL, 3)
    for s in (1, -1):
        c = ang(Lt(.86, .80)) * [s, 1, 1]; ax = np.array([s * .42, -.10, .9]); putar(c, ax, [(-.004, .024), (.001, .024), (.001, .020), (-.002, .014), (.003, 1e-9)], (.55, .57, .60, .12, .6), 10, 'lampu')

# ---------- black visor with its ears, screen, brackets ----------
def visor():
    o = (0, .95, .35)
    V = dict(M3=(.209, 1.216, .484), e1=(.128, 1.128, .600), vm=(0, 1.098, .660), w0=(0, 1.050, .700), w1=(.100, 1.045, .690), n1=(0, .843, .815), v2=(.079, .876, .775), v1=(.150, .972, .706), mb=(.126, .969, .686), M6=(.194, 1.030, .652), e2=(.178, 1.100, .588))
    lipat(V, ['M3 e1 w1 v1 e2', 'e2 v1 M6', 'e1 vm w0 w1', 'w0 w1 v2 n1', 'w1 v1 mb v2'], KILAP, o, utuh=True, nama='visor')
    K = dict(S1=(.225, .998, .534), i1=(.190, 1.074, .536), i2=(.209, 1.020, .556), M6=(.197, 1.026, .656), mb=(.127, .967, .684), s1=(.199, .991, .627), M3=(.200, 1.190, .500), e2=(.186, 1.100, .588))
    lipat(K, ['S1 i2 M6 s1', 's1 M6 mb', 'i2 i1 M3 e2 M6'], PLASTIK, (.08, .98, .55), nama='pangkal')
    for s in (1, -1):  # the open slot in the ear, screen holder with its bolt
        lipat(dict(a=(.196, 1.186, .5135), b=(.186, 1.178, .524), c=(.168, 1.105, .600), d=(.178, 1.112, .592)), ['a b c d'], ABU, (.1, 1.1, .45), b=.001, tebal=.003, sisi=(s,), lapis=False, nama='celah')
        balok([(.150, 1.215, .505, .014, .010), (.158, 1.130, .545, .016, .012), (.160, 1.06, .585, .018, .014)], PLASTIK, 'tiang_kaca', (s,)); putar((s * .170, 1.20, .512), (s * .3, .5, .8), [(-.004, .010), (.004, .0115), (.007, .008), (.006, 1e-9)], KARET, 10, 'baut_kaca')
    # rim of the clear pane (the pane itself is KACA_ASLI.forza in modif.js) and its dark foot
    R = kurva([(.198, 1.190, .496), (.186, 1.290, .447), (.172, 1.350, .417), (.150, 1.392, .402), (.118, 1.411, .402), (.060, 1.423, .404), (0, 1.426, .404)], 3); R = np.vstack([R, R[-2::-1] * [-1, 1, 1]]); pipa(np.column_stack([R, np.full(len(R), .0030)]), (.10, .105, .11, .15, .1), 5, 'tepi_kaca')
    lipat(dict(a=(.198, 1.192, .497), b=(.100, 1.150, .560), c=(0, 1.140, .592), d=(0, 1.085, .640), e=(.110, 1.090, .612), f=(.190, 1.100, .555)), ['a b e f', 'b c d e'], KACA, (0, 1.0, .50), utuh=True, b=.002, tebal=.004, nama='kaki_kaca', belakang=KACA)

# ---------- instrument under its hood ----------
def dasbor():
    o = (0, 1.05, .70)
    H = dict(h0=(0, 1.160, .492), h1=(.060, 1.160, .494), h2=(.100, 1.190, .504), h3=(.165, 1.128, .534), h4=(.200, 1.030, .520), h5=(.158, 1.024, .452), g0=(0, 1.108, .522), g1=(.064, 1.108, .522), g2=(.098, 1.132, .526), g3=(.138, 1.088, .516), g4=(.146, 1.030, .470), b0=(0, 1.012, .438), b1=(.120, 1.010, .444), k2=(.105, .985, .410), k0=(0, .985, .404), q0=(0, 1.100, .575), q1=(.10, 1.10, .575), q2=(.17, 1.06, .57))
    lipat(H, ['h0 h1 g1 g0', 'h1 h2 g2 g1', 'h2 h3 g3 g2', ('h3 h4 h5 g4 g3', ABU), ('g4 h5 k2 b1', ABU), 'b1 k2 k0 b0', ('h0 q0 q1 h2 h1', KASAR), ('h2 q1 q2 h3', KASAR), ('h3 q2 h4', KASAR)], KASAR, o, utuh=True, tebal=.004, nama='kap')
    lipat(dict(a=(.100, 1.1335, .5215), b=(.139, 1.089, .512), c=(.132, 1.0885, .5065), d=(.098, 1.125, .5175)), ['a b c d'], ALU, o, b=.001, lapis=False, nama='kap')
    P = [(0, 1.110, .523), (.064, 1.110, .523), (.099, 1.128, .527), (.140, 1.088, .516), (.147, 1.030, .471), (.121, 1.008, .444), (0, 1.010, .438)]; P = P + [(-x, y, z) for x, y, z in P[-2:0:-1]]; P = np.array(P) + [0, .001, .0015]
    c, n = np.array([0, 1.060, .480]), np.array([0, .62, -.785]); v = np.array([0, .785, .62]); V = np.vstack([c + np.outer(P[:, 0], [1, 0, 0]) + np.outer((P - c) @ v, v) - n * .012]); T = np.array(X.telinga(np.column_stack([P[:, 0], (P - c) @ v])))
    q = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) @ n; T[q < 0] = T[q < 0][:, ::-1]; out.append(dict(name='jam', V=V, F=T, mat=LAYAR, UV=np.column_stack([.45 - V[:, 0] / .30 * .2, .60 - ((V - c) @ v) / .20 * .13]), roda=None))
    lipat(dict(a=(0, 1.02, .425), b=(.150, 1.02, .455), c=(.12, .92, .42), d=(0, .92, .40)), ['a b c d'], HITAM, (0, 1.0, .6), utuh=True, nama='rongga', lapis=False)

# ---------- handlebar under its cover: grips, switches and levers of the donor ----------
def stang():
    m = Motor('pcx'); K = lambda *a: np.isin(m.komp, a) & m.ada
    for s, gg, sk, tu in ((1, 49, 43, 25), (-1, 51, 37, 29)):
        g = (s * .034, .030, .052); donor(m, K(gg), g, KARET, nama='gagang'); donor(m, K(sk), g, PLASTIK, nama='sakelar')
        donor(m, K(tu), (s * .030, .018 if s > 0 else .040, .050), ALU, nama='tuas'); pipa([(s * .13, 1.066, .335, .0125), (s * .20, 1.064, .302, .0125), (s * .365, 1.043, .226, .0125)], RANGKA, 9, 'stang'); putar((s * .352, 1.0447, .232), (s, -.12, -.46), [(0, .0165), (.004, .0175), (.024, .0175), (.029, .014), (.029, 1e-9)], KROM, 12, 'ujung_stang')
        kotak((s * .172, 1.103, .366), (.062, .036, .044), -14, KASAR, .003, 'minyak_rem'); kotak((s * .172, 1.084, .362), (.046, .018, .034), -14, PLASTIK, .003, 'minyak_rem'); kotak((s * .205, 1.083, .292), (.016, .010, .020), -30, (.42, .014, .010, .4, 0) if s < 0 else ABU, .002, 'sakelar'); kotak((s * .218, 1.066, .262), (.018, .018, .010), -30, ABU, .002, 'sakelar')
        selang([(s * .165, 1.045, .345), (s * .12, 1.02, .40), (s * .08, .99, .42), (s * .05, .95, .40)], .0055, KARET, 5)
    C = dict(a0=(0, 1.106, .398), a1=(.060, 1.106, .396), a2=(.112, 1.112, .384), a3=(.172, 1.088, .330), t0=(0, 1.112, .345), t1=(.055, 1.112, .343), w=(.126, 1.066, .322), c0=(0, .978, .288), c1=(.040, .978, .291), w2=(.066, .996, .297), c2=(.092, 1.006, .306), d3=(.172, 1.046, .304), e0=(0, .950, .345), e2=(.105, .985, .365), e3=(.172, 1.045, .345))
    lipat(C, ['a0 a1 t1 t0', 't0 t1 c1 c0', ('t1 w w2 c1', PERAK), ('a1 a2 w t1', PERAK), 'a2 a3 d3 w', 'w d3 c2 w2', 'c0 c1 w2 c2 e2 e0', 'c2 d3 e3 e2', 'a1 a0 e0 e2', 'a1 e2 e3 a3 a2'], PLASTIK, (0, 1.04, .345), utuh=True, b=.004, nama='tutup_stang'); lipat(dict(a=(0, 1.108, .3415), b=(.038, 1.108, .340), c=(.026, 1.000, .2968), d=(0, 1.000, .2958)), ['a b c d'], KASAR, (0, 1.04, .40), utuh=True, b=.002, tebal=.002, lapis=False, nama='tutup_stang')
    pipa([(0, 1.0, .36, .030), (0, .72, .50, .030)], RANGKA, 10, 'kepala')

def spion():
    for s in (1, -1):
        L = np.array([(.236, 1.168, .633), (.290, 1.208, .627), (.416, 1.196, .620), (.424, 1.180, .619), (.382, 1.119, .622), (.294, 1.119, .629)]); c = L.mean(0); O = lambda k, d, dy=0: [((c + (p - c) * k) + [0, dy, d]) * [s, 1, 1] for p in bulat3(L)]
        kulit([O(1.0, -.004), O(1.03, .004), O(1.03, .022), O(.97, .040), O(.80, .072, -.004), O(.50, .088, -.008)], PLASTIK, 'spion'); p = kulit([O(.93, -.0075), O(.93, .004)], (.5, .55, .6, .05, 1), 'cermin')
        lipat(dict(a=(.316, 1.182, .7225), b=(.380, 1.178, .7110), c=(.386, 1.160, .7110), d=(.368, 1.142, .7150), e=(.316, 1.148, .7245)), ['a b c d e'], (.50, .50, .50, .14, .1), (.33, 1.16, .60), b=.0015, tebal=.004, sisi=(s,), nama='sein'); lipat(dict(a=(.324, 1.1695, .7245), b=(.374, 1.167, .7150), c=(.374, 1.156, .7150), d=(.324, 1.158, .7255)), ['a b c d'], AMBER, (.33, 1.16, .60), b=.0008, tebal=.002, sisi=(s,), nama='sein', lapis=False)
        lipat(dict(a=(.186, 1.052, .600), b=(.194, 1.030, .656), c=(.190, .990, .660), d=(.212, .996, .600), a2=(.290, 1.128, .634), b2=(.306, 1.126, .674), c2=(.322, 1.120, .668), d2=(.316, 1.118, .634)), ['a b b2 a2', 'b c c2 b2', 'c d d2 c2', 'd a a2 d2'], PLASTIK, (.255, 1.065, .645), sisi=(s,), nama='tangkai', lapis=False)
def bulat3(L, r=.012):  # an outline in space with its corners broken
    R = []; n = len(L)
    for i in range(n):
        a, b, c = L[i - 1], L[i], L[(i + 1) % n]; R += [b + (a - b) / np.linalg.norm(a - b) * r, b + (c - b) / np.linalg.norm(c - b) * r]
    return R

# ---------- fork, mudguard, front brake ----------
def garpu():
    J = lambda y: .755 - .47 * (y - .264); L = lambda y, r, s: (s * .100, y, J(y), r)
    for s in (1, -1):
        pipa([L(.66, .0175, s), L(.50, .0175, s)], KROM, 12, 'garpu'); pipa([L(.548, .019, s), L(.544, .0265, s), L(.51, .0270, s), L(.40, .0245, s), L(.30, .0235, s), L(.255, .022, s), L(.236, .015, s)], RANGKA, 12, 'kaki_garpu'); putar((s * .102, *AD), (s, 0, 0), [(0, .023), (.021, .023), (.025, .018), (.025, .0115), (.032, .0105), (.032, 1e-9)], RANGKA, 12, 'kaki_garpu'); putar((s * .127, *AD), (s, 0, 0), [(0, .0125), (.007, .0115), (.007, 1e-9)], BAJA, 6, 'as')
        # guard on the leg: carries the reflector and the mudguard
        lipat(dict(a=(.118, .500, .620), b=(.112, .515, .690), c=(.122, .452, .776), d=(.128, .372, .772), e=(.130, .362, .735), f=(.128, .385, .690), g=(.124, .470, .640)), ['a b c d e f g'], PLASTIK, (.05, .43, .70), b=.003, tebal=.010, sisi=(s,), nama='pelindung_garpu'); lipat(dict(a=(.1255, .470, .664), b=(.1235, .480, .690), c=(.1300, .420, .720), d=(.1310, .410, .694)), ['a b c d'], (.55, .17, .02, .2, 0), (.05, .43, .70), b=.002, tebal=.004, sisi=(s,), nama='mata_kucing'); baut([(s * .131, .400, .734)], .0085)
    kulit([[(q[0], .655 + e, J(.655) - .45 * e + q[1]) for q in bulat([(-.130, .024, .02), (-.130, -.026, .02), (-.05, -.052, .015), (.05, -.052, .015), (.130, -.026, .02), (.130, .024, .02), (.06, .012, .015), (-.06, .012, .015)])] for e in (-.016, .016)], RANGKA, 'segitiga'); pipa([(-.09, *AD, .010), (.09, *AD, .010)], BAJA, 8, 'as')
    M = dict(p0=(0, .562, .676), p1=(.062, .552, .674), p2=(.114, .518, .680), q0=(0, .572, .736), q1=(.064, .558, .738), q2=(.114, .497, .728), r0=(0, .543, .874), r1=(.056, .530, .868), r2=(.092, .480, .840), s1=(.121, .449, .781), s2=(.112, .466, .806), t0=(0, .461, .974), t1=(.030, .466, .958), t2=(.070, .471, .903))
    lipat(M, ['p0 q0 q1 p1', 'q0 r0 r1 q1', 'r0 t0 t1 r1', 'p1 q1 q2 p2', 'q1 r1 r2 s2 s1 q2', 'r1 t1 t2 r2'], CAT, (0, .30, .77), utuh=True, tebal=.004, nama='spatbor')
    P = bulat([(.628, .350), (.690, .362), (.700, .318), (.690, .262), (.672, .225), (.628, .222), (.614, .265), (.612, .315)], .010); lempeng(P, .042, .092, MESIN, .006, 'kaliper'); lempeng(bulat([(.628, .338), (.674, .342), (.680, .292), (.668, .245), (.636, .245), (.626, .290)], .008), .090, .101, RANGKA, .004, 'kaliper'); baut([(.101, .318, .650), (.101, .262, .648)], .009)
    selang([(.094, .350, .650), (.110, .43, .635), (.090, .52, .60), (.055, .62, .57), (.03, .74, .50)], .0045, KARET, 5); selang([(.078, .285, .690), (.098, .37, .668), (.115, .47, .625), (.10, .56, .60), (.05, .64, .56)], .0035, KARET, 4)

# ---------- column, tunnel, sills, foot boards ----------
D = dict(T3(W, 'V0 V1 V2 U3 U3b U4 H4 G3 F1 F2 F3'), V3=(.046, .862, .270), v0=(0, .864, .264), k0=(0, .985, .404), k2=(.105, .985, .410), kk=(.060, .930, .335), kk0=(0, .930, .330), L0=(0, .672, .402), L1=(.068, .665, .406), L2=(.107, .597, .412), Lm=(0, .605, .372), L3=(.090, .535, .269), l0=(0, .537, .258), K1=(.134, .507, .309), Z1=(.144, .590, .057), Z2=(.140, .475, .330), sf=(.096, .584, .160), sf0=(0, .586, .165), B1=(.147, .528, .140), B2=(.188, .512, .016), B3=(.228, .584, -.215), B4=(.237, .544, -.379), H1=(.232, .508, -.238), H2=(.214, .512, -.098), H3=(.166, .417, .236),
    G2=(.160, .345, -.030), D8=(.272, .450, -.192), D7=(.266, .335, -.045), D1=(.243, .400, -.281), D9=(.270, .354, -.102), E2=(.262, .270, -.050), D2=(.216, .218, -.176), D3=(.205, .205, .028), D4=(.165, .174, .385), D5=(.254, .257, .263), D6=(.246, .251, .237), N1=(.142, .159, .364), b0=(.150, .160, -.112), m0=(0, .150, -.112), m1=(0, .150, .360), b9=(.130, .175, -.175), m9=(0, .170, -.175), sj=(.150, .605, -.020), i4=(.080, .165, .468), i9=(0, .165, .466))
def terowongan():
    o = (0, .45, .20); ab = lambda f: (f, ABU)
    lipat(D, [ab('v0 V3 U3 L1 L0'), ab('V3 V1 V2 U3'), 'v0 V3 kk kk0', 'kk kk0 k0 k2', ab('V3 V1 V0 k2 kk'), ab('U3 U3b L2 L1'), ab('U3b U4 K1 L2'), ab('L2 K1 L3'), ab('K1 U4 H4 Z2'), ab('L3 K1 Z2 Z1 sf'), ab('l0 L3 sf sf0'), ab('Z2 H4 H3'), ab('Z1 Z2 H3 B1'), ab('B1 H3 H2 B2'), ab('B2 H2 H1 B3'), ab('B3 H1 B4')], KASAR, o, utuh=True, tebal=.004, nama='terowongan')
    tut = {k: np.array(D[k]) + [0, .004, -.004] for k in ('L0', 'L1', 'L2', 'Lm', 'L3', 'l0')}; tut['L1'][0] -= .006; tut['L2'][0] -= .008; tut['L3'][0] -= .006; lipat(tut, ['L0 L1 L2 Lm', 'Lm L2 L3 l0'], PLASTIK, o, utuh=True, tebal=.006, nama='tutup_bensin'); kotak((0, .643, .3835), (.070, .012, .006), 20, HITAM, .001, 'celah'); [kotak((0, .565 - .012 * i, .302 - .022 * i), (.115 - .008 * i, .004, .007), 0, KASAR, .001, 'celah') for i in range(2)]
    lipat(dict(a=(.040, .905, .300), b=(.040, .865, .268), c=(-.046, .865, .268), d=(-.046, .905, .300)), ['a b c d'], PLASTIK, (0, .85, .40), b=.003, tebal=.008, sisi=(1,), nama='kunci', lapis=False); n = np.array([0, .62, -.785]); c = np.array([.012, .888, .2795]); putar(c, n, [(0, .019), (.006, .018), (.008, .014), (.007, .012), (.015, .009), (.015, 1e-9)], KASAR, 14, 'kunci'); [kotak((-.026, .892 - .015 * i, .2815 - .012 * i), (.020, .012, .010), 52, RANGKA, .002, 'kunci') for i in range(2)]
    # side of the footwell: wall, floor; the sill with its fold, the painted corner in front, the belly
    lipat(D, ['B4 H1 H2 G2 D8', 'H2 H3 H4 G3 G2', 'G2 D7 D8', ('G2 G3 F1 D7', PLASTIK)], KASAR, (0, .35, .10), nama='dinding'); lipat(D, ['B4 D8 D9 D1', 'D8 D7 D9', 'D1 D9 E2 D2', 'D9 D7 D6 E2', 'E2 D6 D5 D4 D3', 'E2 D3 D2'], ABU, (0, .33, .05), nama='sill'); lipat(D, ['D7 F1 D5 D6', 'F1 F2 F3 D4 D5'], CAT, (0, .33, .20), nama='sudut_bawah'); lipat(D, ['D2 D3 b0 b9', 'D3 D4 N1 b0', 'D4 F3 i4 N1', 'N1 i4 i9 m1', 'N1 b0 m0 m1', 'b0 b9 m9 m0'], PLASTIK, (0, .30, .10), utuh=True, nama='perut')
    for i in range(7): kotak((.208, .2985 - .0022 * i + .0145, .30 - .052 * i), (.070, .003, .012), -4, KARET, .001, 'karet_kaki'); kotak((-.208, .2985 - .0022 * i + .0145, .30 - .052 * i), (.070, .003, .012), -4, KARET, .001, 'karet_kaki')
    # slot in the sill with its tail, the small diamond, the folded foot rest of the passenger
    lipat(dict(a=(.2660, .372, -.190), b=(.2690, .361, -.168), c=(.2675, .318, -.108), d=(.2635, .288, -.082), e=(.2625, .294, -.098), f=(.2640, .330, -.150)), ['a b c d e f'], HITAM, (0, .33, -.10), b=.001, tebal=.002, lapis=False, nama='celah'); lipat(dict(a=(.2475, .246, .252), b=(.2440, .248, .272), c=(.2350, .236, .282), d=(.2440, .240, .262)), ['a b c d'], HITAM, (0, .25, .25), b=.001, tebal=.002, lapis=False, nama='celah')
    lipat(dict(a=(.252, .505, -.350), b=(.270, .492, -.335), c=(.291, .468, -.215), d=(.293, .435, -.205), e=(.288, .428, -.240), f=(.268, .462, -.318), g=(.250, .495, -.350)), ['a b c d e f g'], ALU, (.20, .46, -.27), b=.003, tebal=.014, nama='pijakan'); lipat(dict(a=(.284, .474, -.222), b=(.293, .470, -.196), c=(.292, .428, -.190), d=(.286, .414, -.214), e=(.292, .430, -.206), f=(.2935, .458, -.210)), ['a b c d e f'], KASAR, (.20, .45, -.21), b=.002, tebal=.012, nama='pijakan')
def dek():  # dark inside, so that nothing shines through the gaps
    kotak((0, .36, .12), (.24, .28, .42), 0, HITAM, .02, 'rongga'); kotak((0, .50, -.28), (.30, .14, .40), 0, HITAM, .02, 'rongga'); kotak((0, .60, -.45), (.24, .12, .40), 8, HITAM, .02, 'rongga'); kotak((0, .78, .52), (.26, .28, .16), -20, HITAM, .02, 'rongga'); kotak((0, .535, -.05), (.29, .09, .27), 0, HITAM, .02, 'rongga'); kotak((0, .625, -.25), (.34, .12, .30), 14, HITAM, .02, 'rongga')

# ---------- tail: painted sides, lamp, grab rails, undertray ----------
E = dict(q7=(.150, .819, -.830), le=(.204, .835, -.749), q1=(.224, .797, -.560), q2=(.246, .755, -.390), q3=(.264, .654, -.240), q4=(.225, .554, -.021), b1=(.186, .533, .038), B1=(.146, .530, .142), B2=(.194, .513, .016), B3=(.232, .585, -.215), B4=(.240, .544, -.379), q5=(.196, .647, -.595), q6=(.170, .714, -.695),
    z0=(0, .887, -.955), z1=(.060, .886, -.938), t1=(.105, .892, -.811), t2=(.166, .862, -.700), t3=(.196, .838, -.690), m0=(0, .898, -.800), l0=(0, .877, -.974), l1=(.058, .876, -.958), w1=(.100, .838, -.925), w0=(0, .838, -.955), r1=(.150, .815, -.905), r2=(.166, .762, -.815), r3=(.118, .772, -.875), r0=(.100, .800, -.921), c0=(0, .760, -.925), c1=(.080, .758, -.905), wt=(0, .678, -1.022), wa=(.120, .745, -.845), wb=(.160, .688, -.720), wc=(.112, .668, -.900), wd=(0, .728, -.895), we=(.060, .674, -.985),
    u1=(.150, .634, -.670), u2=(.175, .612, -.541), u3=(.180, .600, -.430), n1=(0, .634, -.700), n2=(0, .600, -.430), n3=(0, .672, -.900))
def ekor():
    o = (0, .68, -.45)
    lipat(E, ['q7 le q1 q5 q6', 'q1 q2 q3 B4 q5', 'q3 B3 B4', 'q3 q4 B2 B3', 'q4 b1 B2', 'q2 b1 q4 q3', 'b1 B1 B2'], CAT, o, nama='ekor_cat'); lipat(E, ['z0 z1 t1 m0', 't1 z1 le t3 t2'], CAT, (0, .80, -.75), utuh=True, nama='tutup_buntut')
    lipat(E, [('l0 l1 z1 z0', KACA), 'l1 r1 q7 le z1', 'l1 w1 r1', ('l0 w0 w1 l1', KACA)], (.12, .12, .125, .14, .1), (0, .80, -.60), utuh=True, b=.0015, nama='lampu_belakang'); lipat(E, ['w1 r1 r2 r3 r0', ('w0 w1 r0 c1 c0', KACA)], MERAH, (0, .80, -.60), utuh=True, b=.002, nama='lampu_belakang')
    lipat(E, ['r1 q7 q6 r2', 'r0 r3 c1', 'r3 r2 wa c1', 'r2 q6 wb wa', 'c0 c1 wa wd'], PLASTIK, o, utuh=True, nama='buntut'); lipat(E, ['wt we wa wd', 'we wc wa', 'wa wc wb', ('wt we n3', KASAR), ('we wc n3', KASAR), ('wc wb u1 n1 n3', KASAR)], PLASTIK, (0, .69, -.80), utuh=True, nama='sayap_hitam'); lipat(E, ['q6 q5 u1 wb', 'q5 B4 u3 u2 u1', ('u1 u2 u3 n2 n1', KASAR)], PLASTIK, (0, .70, -.55), utuh=True, nama='kolong')
    # black strip between the paint and the seat; grab rails, open at the rear
    lipat(dict(a=(.190, .842, -.700), b=(.222, .799, -.556), c=(.243, .757, -.390), d=(.205, .614, -.110), f=(.184, .537, .036), f1=(.120, .620, .040), e=(.142, .530, .140), a1=(.130, .872, -.700), b1=(.165, .830, -.556), c1=(.180, .790, -.390), d1=(.140, .675, -.110), e1=(.092, .590, .162)), ['a b b1 a1', 'b c c1 b1', 'c d d1 c1', 'd f f1 d1', 'f e e1 f1'], KASAR, (0, .55, -.35), nama='bibir')
    S = [(.128, .920, -.848, .007, .008), (.150, .916, -.800, .014, .013), (.198, .902, -.690, .017, .015), (.240, .880, -.575, .017, .015), (.254, .861, -.520, .016, .016), (.256, .815, -.450, .014, .016), (.248, .769, -.392, .008, .009)]
    for s in (1, -1): balok(S, ABU, 'behel', (s,)); balok([(.158, .905, -.780, .012, .010), (.150, .880, -.745, .014, .012), (.150, .855, -.700, .016, .012)], ABU, 'behel', (s,)); balok([(.222, .872, -.600, .012, .012), (.206, .840, -.600, .014, .012), (.200, .812, -.590, .016, .010)], ABU, 'behel', (s,))
    # number plate carrier and the long splash guard
    F = dict(a=(.088, .668, -.960), b=(.082, .610, -1.000), c=(.086, .455, -1.045), d=(.070, .370, -1.085), e=(.040, .318, -1.108), a0=(0, .668, -.985), b0=(0, .610, -1.012), c0=(0, .455, -1.060), d0=(0, .370, -1.098), e0=(0, .312, -1.114), f=(.094, .640, -.890), g=(.086, .500, -.950), h=(.070, .390, -1.020))
    lipat(F, ['a a0 b0 b', 'b b0 c0 c', 'c c0 d0 d', 'd d0 e0 e', 'a b g f', 'b c h g', 'c d h', 'd e h'], PLASTIK, (0, .50, -.85), utuh=True, tebal=.005, nama='lidah'); kotak((0, .640, -1.012), (.088, .034, .018), 10, PLASTIK, .003, 'mata_kucing'); kotak((0, .640, -1.022), (.078, .026, .009), 10, MERAH, .003, 'mata_kucing'); kotak((0, .535, -1.044), (.180, .140, .006), 17, KASAR, .002, 'dudukan_pelat')

# ---------- seat: the rider's place, the hump behind it, the passenger's place ----------
def jok():
    at = garis([(-.785, .905), (-.775, .917), (-.750, .924), (-.68, .918), (-.61, .913), (-.55, .914), (-.50, .921), (-.468, .924), (-.445, .919), (-.415, .893), (-.377, .858), (-.335, .821), (-.300, .797), (-.265, .7905), (-.15, .7865), (-.05, .790), (-.010, .791), (.015, .783), (.064, .746), (.115, .697), (.158, .653), (.176, .622), (.176, .600)]); bw = garis([(-.785, .895), (-.70, .872), (-.55, .832), (-.40, .786), (-.25, .720), (-.10, .660), (.05, .610), (.15, .592), (.176, .594)]); lb = garis([(-.785, .070), (-.77, .090), (-.74, .108), (-.65, .140), (-.55, .165), (-.47, .180), (-.38, .190), (-.28, .190), (-.18, .180), (-.08, .163), (.02, .142), (.10, .122), (.15, .104), (.17, .084), (.176, .070)])
    zz = [-.785, -.778, -.76, -.73, -.67, -.60, -.55, -.51, -.48, -.465, -.45, -.435, -.415, -.39, -.36, -.33, -.31, -.29, -.265, -.22, -.16, -.10, -.05, -.02, 0, .02, .05, .085, .12, .15, .168, .176]; R = []; A_ = [0, .30, .58, .78, .92, .98, .96, .5]
    def titik(z, a):
        t, b, w = at(z), bw(z), lb(z); h = t - b; d = float(np.interp(z, [-.60, -.47, -.40, -.30, -.10, .05], [.004, .010, .014, .012, .006, .010])); return np.array([w * a, float(np.interp(a, [0, .30, .58, .78, .92, .98], [t - d * .35, t, t - .003, t - .014 - .06 * h, t - .40 * h, t - .74 * h])), z])
    for z in zz:
        k = [titik(z, a) for a in A_[:6]] + [np.array([lb(z) * .96, bw(z) + .003, z]), np.array([lb(z) * .5, bw(z), z])]; k[0][0] = 0; R.append([tuple(q) for q in k] + [(-q[0], q[1], q[2]) for q in k[:0:-1]])
    kulit(R, JOK, 'jok')
    def jahit(Z, X_, h=.0015):
        for s in (1, -1): P = [titik(z, a) * [s, 1, 1] for z, a in zip(Z, X_)]; pipa([(*p + np.array([s * .001, .0008, 0]), h) for p in P], (.045, .045, .046, .6, 0), 3, 'jahitan')
    jahit([-.77, -.70, -.60, -.52, -.46, -.42, -.38, -.33, -.28, -.20, -.12, -.06, -.02, .03], [.60, .66, .70, .70, .67, .62, .66, .74, .80, .85, .88, .91, .94, .97]); jahit([-.318, -.314, -.312], [.02, .30, .62], .0022)
    kulit([[(x, y, z) for x, y in ((-w, b - .022), (w, b - .022), (w * 1.02, b + .002), (-w * 1.02, b + .002))] for z in (-.76, -.60, -.45, -.30, -.15, 0, .10, .155) for w, b in [(lb(z) * .93, bw(z))]], KASAR, 'alas_jok')

# ---------- engine and swing unit: silver belt case and air box at the left, what shows under the seat at the right ----------
def mesin():
    kotak((0, .33, -.36), (.22, .20, .30), 0, MESIN, .02, 'karter'); kotak((0, .27, -.56), (.13, .13, .22), 0, COR, .015, 'karter'); kotak((-.02, .235, -.27), (.20, .10, .16), 0, MESIN, .015, 'karter')
    # belt case: a flat cast case, the raised oval cover, the black fan cover in front
    C = [(-.300, .330), (-.330, .378), (-.450, .371), (-.600, .362), (-.720, .352), (-.800, .318), (-.848, .262), (-.832, .212), (-.770, .176), (-.590, .172), (-.450, .200), (-.340, .222), (-.300, .270)]
    lempeng(bulat(C, .024, 3), .070, .142, COR, .008, 'kotak_sabuk'); Dl = lambda L, d, x, n=0: [(x, y, z) for z, y in X.ciut(np.array(L), d)]; Q = [(-.540, .300), (-.640, .345), (-.740, .338), (-.815, .290), (-.822, .240), (-.770, .200), (-.660, .190), (-.560, .225)]; Q = bulat(Q, .05, 3); kulit([Dl(Q, 0, .138), Dl(Q, .004, .160), Dl(Q, .018, .178), Dl(Q, .040, .186), Dl(Q, .062, .187)], COR, 'kotak_sabuk')
    J = bulat([(-.555, .298), (-.660, .331), (-.775, .312), (-.800, .278), (-.700, .272), (-.590, .268)], .016, 2); lempeng(J, .176, .1885, COR, .004, 'kotak_sabuk', False)
    putar((.100, .306, -.383), (1, 0, 0), [(0, .083), (.052, .082), (.060, .076), (.062, .066), (.058, .058), (.060, .020), (.060, 1e-9)], PLASTIK, 28, 'tutup_kipas'); baut([(.160, .306 + .071 * np.sin(a), -.383 + .071 * np.cos(a)) for a in np.radians([50, 140, 270])], .0075, RANGKA, .004); baut([(.142, .314, -.520), (.142, .182, -.760), (.142, .180, -.640), (.142, .338, -.770), (.142, .220, -.838)], .0085)
    # air box above it: case with a flange of bolts and a folded lid
    A = [(-.384, .415), (-.395, .476), (-.434, .508), (-.543, .539), (-.637, .545), (-.699, .537), (-.752, .494), (-.780, .446), (-.776, .402), (-.637, .389), (-.512, .400)]
    lempeng(bulat(A, .014), .085, .148, KASAR, .003, 'rumah_filter'); L = dict(a=(.146, .428, -.410), b=(.146, .490, -.440), c=(.146, .528, -.560), d=(.146, .530, -.690), e=(.146, .455, -.764), f=(.146, .408, -.762), g=(.146, .406, -.640), h=(.146, .412, -.500), a1=(.186, .430, -.480), b1=(.192, .508, -.665), e1=(.190, .438, -.738), f1=(.188, .418, -.738), g1=(.194, .418, -.645), c1=(.188, .490, -.560), m=(.196, .470, -.650))
    lipat(L, ['a b c c1 a1', 'c d b1 c1', 'd e e1 b1', 'e f f1 e1', 'f g g1 f1', 'g h a a1 g1', 'a1 c1 b1 m g1', 'm b1 e1 f1 g1'], PLASTIK, (.05, .46, -.60), b=.004, sisi=(1,), nama='rumah_filter', lapis=False); baut([(.148, y, z) for z, y in X.ciut(np.array(A), .006)], .0075, RANGKA, .005)
    # right side: clutch cover, water pump and its hoses, intake
    putar((-.112, .313, -.362), (-1, 0, 0), [(0, .068), (.040, .066), (.050, .058), (.052, .044), (.060, .040), (.066, .036), (.064, .030), (.064, 1e-9)], MESIN, 26, 'kopling'); lempeng(bulat([(-.47, .37), (-.40, .40), (-.27, .385), (-.225, .33), (-.225, .24), (-.29, .205), (-.43, .21), (-.48, .27)], .02), -.090, -.128, MESIN, .008, 'tutup_mesin', False); baut([(-.130, .372, -.415), (-.130, .372, -.295), (-.130, .248, -.44), (-.130, .235, -.30), (-.130, .30, -.24)], .008)
    putar((-.120, .255, -.262), (-1, 0, 0), [(0, .030), (.018, .028), (.026, .018), (.026, 1e-9)], RANGKA, 14, 'pompa'); selang([(-.145, .255, -.262), (-.165, .262, -.25), (-.170, .30, -.245), (-.150, .34, -.235)], .011, KARET, 7); selang([(-.150, .245, -.255), (-.165, .243, -.21), (-.15, .243, -.15)], .012, KARET, 7); putar((-.165, .243, -.213), (0, 0, 1), [(0, .0145), (.008, .0145)], BAJA, 10); selang([(-.10, .405, -.44), (-.15, .43, -.39), (-.16, .42, -.32), (-.15, .39, -.24)], .010, KARET, 6)
    kotak((-.095, .47, -.42), (.08, .085, .13), 0, KASAR, .010, 'kotak'); kotak((-.075, .50, -.56), (.08, .06, .10), 20, PLASTIK, .012, 'kotak'); lempeng(bulat([(-.62, .43), (-.50, .425), (-.44, .39), (-.46, .37), (-.60, .39)], .01), -.085, -.110, RANGKA, .004, 'braket'); baut([(-.112, .403, -.475), (-.112, .407, -.37), (-.112, .41, -.345)], .009)
    # frame ends, stands
    for s in (1, -1): balok([(.150, .52, -.35, .012, .016), (.150, .40, -.29, .012, .016), (.150, .25, -.215, .012, .016), (.145, .195, -.19, .012, .018)], RANGKA, 'rangka', (s,)); putar((s * .150, .200, -.200), (s, 0, 0), [(0, .020), (.014, .020), (.016, .012), (.022, .011), (.022, 1e-9)], BAJA, 10, 'poros'); lempeng(bulat([(-.215, .185), (-.215, .138), (-.180, .142), (-.10, .165), (-.10, .185)], .006), s * .135, s * .143, RANGKA, .002, 'braket')
    for s in (1, -1): pipa([(s * .060, .185, -.415, .013), (s * .085, .160, -.500, .012), (s * .105, .144, -.615, .010), (s * .116, .140, -.640, .010)], RANGKA, 7, 'standar'); kotak((s * .104, .134, -.645), (.046, .012, .038), 0, RANGKA, .002, 'standar')
    pipa([(-.09, .190, -.405, .012), (.09, .190, -.405, .012)], RANGKA, 7, 'standar'); pipa([(.105, .146, -.605, .009), (.155, .180, -.615, .009), (.194, .210, -.605, .009), (.200, .325, -.560, .009), (.205, .345, -.580, .008)], RANGKA, 7, 'standar'); pipa([(.125, .205, -.20, .012), (.150, .190, -.24, .011), (.158, .180, -.41, .010)], RANGKA, 7, 'standar_samping'); kotak((.160, .176, -.420), (.028, .010, .042), 0, RANGKA, .002, 'standar_samping'); pipa([(.02, .185, -.40, .007), (.05, .15, -.52, .007)], BAJA, 5, 'per')

# ---------- exhaust, right side ----------
def knalpot():
    P = kurva([(-.030, .235, -.22), (-.065, .190, -.205), (-.100, .170, -.250), (-.120, .160, -.330), (-.140, .172, -.400), (-.165, .205, -.445), (-.190, .232, -.475)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 12, 18], [.0175, .0185, .024])]), (.27, .25, .22, .36, .7), 10, 'pipa_knalpot'); pipa([(*(P[-6] * .6 + P[-7] * .4), .0245), (*P[-5], .026), (*P[-1], .0275)], RANGKA, 10, 'pipa_knalpot'); H = (.022, .022, .023, .55, .05)
    A, B = np.array([-.200, .268, -.470]), np.array([-.226, .490, -.880]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1])
    K = [(1, -.30), (1, .30), (.55, .92), (-.45, 1), (-1, .55), (-1, -.55), (-.45, -1), (.45, -.95)]; O = lambda t, w, h, tp=0: [A + d * (t + tp * q) + u * p * w + v * q * h for p, q in bulat(K, .16, 2)]
    kulit([O(-.020, .024, .026), O(.02, .034, .044), O(.08, .048, .062), O(.16, .054, .070), O(l - .10, .055, .072), O(l - .055, .054, .071)], H, 'knalpot'); kulit([O(l - .056, .056, .073), O(l - .048, .057, .074), O(l - .012, .052, .066, -.012), O(l + .012, .042, .052, -.016), O(l + .012, .030, .038, -.016), O(l - .004, .028, .036, -.014)], RANGKA, 'ujung_knalpot')
    c = A + d * (l + .004) + v * .008; q = lambda r, t: [c + d * t + r * (u * np.cos(a) + v * np.sin(a)) for a in np.arange(12) * np.pi / 6]; kulit([q(.020, -.01), q(.020, .014), q(.0165, .0145), q(.0155, .004)], RANGKA, 'ujung_knalpot'); kulit([q(.0155, .002), q(.0155, .0045)], HITAM, 'ujung_knalpot')
    # guard: a black folded shell with the bright inlay
    M = dict(a=(.244, .556, -.845), b=(.262, .545, -.898), c=(.286, .470, -.918), d=(.286, .432, -.892), e=(.285, .362, -.766), f=(.274, .272, -.590), g=(.250, .236, -.468), h=(.236, .262, -.418), i=(.236, .335, -.450), j=(.240, .425, -.620), k=(.242, .500, -.745), m=(.290, .505, -.850), n=(.290, .322, -.530), p=(.291, .372, -.650), q=(.290, .455, -.740))
    lipat({q: np.array(p) * [-1, 1, 1] for q, p in M.items()}, ['a b c m', 'c d e p q m', 'e f n p', 'f g h i n', 'i j p n', 'j k q p', 'k a m q'], H, (-.18, .38, -.66), b=.004, tebal=.004, sisi=(1,), nama='tameng')
    lipat({q: np.array(p) * [-1, 1, 1] for q, p in dict(a=(.2475, .552, -.826), b=(.2475, .505, -.735), c=(.2455, .432, -.612), d=(.2760, .334, -.517), e=(.2930, .386, -.640), f=(.2925, .462, -.728)).items()}, ['a b f', 'b c e f', 'c d e'], ALU, (-.18, .38, -.66), b=.0015, tebal=.002, sisi=(1,), nama='tameng', lapis=False)
    lipat({q: np.array(p) * [-1, 1, 1] for q, p in dict(a=(.2945, .372, -.624), b=(.2935, .420, -.690), c=(.2945, .404, -.676), d=(.2925, .340, -.560)).items()}, ['a b c', 'a c d'], KASAR, (-.18, .38, -.66), b=.0008, tebal=.0015, sisi=(1,), nama='tameng', lapis=False); baut([(-.284, .500, -.880), (-.284, .398, -.600)], .0095, BAJA)

# ---------- rear: arm, shock absorbers, mudguard inside ----------
def belakang():
    lempeng(bulat([(-.856, .286), (-.846, .322), (-.800, .334), (-.765, .322), (-.708, .286), (-.700, .240), (-.600, .246), (-.505, .240), (-.505, .204), (-.690, .204), (-.770, .206), (-.812, .244)], .012), -.100, -.122, RANGKA, .005, 'lengan'); putar((-.120, *AB), (-1, 0, 0), [(0, .030), (.010, .028), (.012, .018), (.024, .017), (.024, 1e-9)], RANGKA, 12, 'as'); putar((-.134, *AB), (-1, 0, 0), [(0, .012), (.014, .0115), (.014, 1e-9)], BAJA, 6, 'as'); baut([(-.122, .320, -.786), (-.122, .258, -.650), (-.122, .226, -.612)], .0095); lempeng(bulat([(-.76, .37), (-.70, .37), (-.67, .33), (-.69, .29), (-.75, .31)], .008), -.066, -.112, MESIN, .005, 'kaliper')
    pipa([(-.12, *AB, .011), (.11, *AB, .011)], BAJA, 8, 'as'); putar((.070, *AB), (1, 0, 0), [(0, .040), (.05, .038), (.05, 1e-9)], COR, 14, 'as')
    for s in (1, -1):
        A, C = np.array([s * .130, .664, -.700]), np.array([s * .130, .284, -.856]); d = (C - A) / np.linalg.norm(C - A); L = np.linalg.norm(C - A); f = lambda t, r: (*(A + d * t), r); pipa([f(0, .015), f(.030, .015), f(.031, .023), f(.038, .023), f(.039, .010), f(.20, .010), f(.202, .018), f(L - .035, .018), f(L - .030, .012), f(L, .012)], RANGKA, 9, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 104); g = 2 * np.pi * (17 * t - 5 * t * t); pipa([(*(A + d * (.034 + .215 * (.16 * a + .84 * a ** 1.3)) + .0300 * (u * np.cos(b) + v * np.sin(b))), .0046) for a, b in zip(t, g)], KILAP, 3, 'per'); pipa([f(.246, .029), f(.252, .029), f(.253, .019)], RANGKA, 12, 'peredam'); putar(C + [s * .004, 0, 0], (s, 0, 0), [(-.016, .018), (.012, .018), (.012, .009), (.018, .008), (.018, 1e-9)], RANGKA, 12, 'peredam')
    R = []
    for a in np.radians(np.linspace(22, 118, 14)): q = np.degrees(a); r = np.interp(q, [22, 60, 118], [.318, .312, .312]); w = np.interp(q, [22, 45, 90, 118], [.078, .090, .086, .070]); e = .055; t = np.array([-1, -.94, -.55, 0, .55, .94, 1]); h = np.array([1, .25, .04, 0, .04, .25, 1]); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, AB[0] + g * np.sin(a), AB[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
    kulit(R, KASAR, 'spatbor_dalam')
    for s in (1, -1): balok([(.110, .640, -.900, .008, .014), (.095, .600, -.960, .008, .014)], PLASTIK, 'lengan_pelat', (s,))

# ---------- picture: the general patches of tools/srgt.py, a chart of the paint for this body and the instrument ----------
from satria import landai, derau, NP, DASAR, PETAK
def gambar():
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; dasar = np.asarray(_lama(), np.uint8).copy(); g = np.random.default_rng(2018); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def bising(s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(L, lebar):
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    yy = (G.YP - (np.arange(h) - 4) / G.SKALA)[:, None]; f = landai(.56, .28, yy) * (.20 + .10 * bising(40) + .07 * bising(12)); f = np.clip(f + .18 * np.clip(bising(3) - 1.4 + 1.2 * f, 0, 1) * landai(.62, .35, yy), 0, .7); r = np.exp(.030 * bising(30) + .020 * bising(4))
    titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - G.ZP) * G.SKALA, (G.YP - y - g.normal(0, sy)) * G.SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(.55, .66, .06, .06, 40, 20, .4, .4, .9) + titik(.42, .92, .06, .03, 30, 18, .3, .4, .8) + titik(-.35, .66, .12, .05, 46, 24, .25, .25, .9) + titik(-.78, .84, .08, .03, 26, 14, .3, .4, .8) + titik(.40, .24, .05, .04, 40, 18, .1, .4, 1.1) + titik(.82, .52, .07, .03, 26, 12, .5, .4, .9); T = titik(.72, .70, .06, .06, 30, 5, 0, 1.5, -.55) + titik(.43, .27, .05, .05, 30, 5, 0, 1.5, -.6) + titik(-.30, .62, .15, .06, 24, 5, 0, 1.5, -.5)
    s = gores(S, .5) * .7 + gores(T, .9); lin2 = lambda G_: np.round(255 * np.where((G_ := np.clip(G_, 0, 1)) <= .0031308, G_ * 12.92, 1.055 * G_ ** (1 / 2.4) - .055)).astype(np.uint8); dasar[y0:y1, x0:x1] = lin2(DASAR * np.clip(r[..., None] * (1 - f[..., None] * np.array([.42, .50, .60])) + s[..., None], .3, 2.6))
    x0, y0, x1, y1 = PETAK['lampu']; dasar[y0:y1, x0:x1] = np.asarray(jam_(x1 - x0, y1 - y0)); return Image.fromarray(dasar)
def jam_(w, h):  # the instrument: two dials, a blue display with bars, warning lamps; drawn four times as large
    k = 4; im = Image.new('RGB', (w * k, h * k), (9, 9, 10)); d = ImageDraw.Draw(im); T = lambda a, b: ((.5 + a / .30) * w * k, (.5 - b / .20) * h * k); s = w * k / .30; F = lambda q: ImageFont.load_default(int(q * s))
    kotak_ = lambda a0, b0, a1, b1, c: d.rectangle((*T(a0, b1), *T(a1, b0)), fill=c)
    for cx, n, m, v, lab in ((-.072, 9, 160, 20, 1), (.072, 11, 11, 1, 0)):
        cy = .002; ling = lambda r, **q: d.ellipse((*T(cx - r, cy + r), *T(cx + r, cy - r)), **q); ling(.0445, fill=(120, 122, 126)); ling(.0420, fill=(12, 12, 13)); ling(.0300, fill=(58, 60, 63)); ling(.0195, fill=(24, 25, 27)); jl = int(m / v); arah = lambda q: np.radians(236 - 262 * q)
        for i in range(jl * 4 + 1): a = arah(i / jl / 4); r0 = .0315 if i % 4 == 0 else .0355; d.line([T(cx + r0 * np.cos(a), cy + r0 * np.sin(a)), T(cx + .0405 * np.cos(a), cy + .0405 * np.sin(a))], fill=(224, 60, 40) if not lab and i > 36 else (232, 232, 228), width=int((.0016 if i % 4 == 0 else .0007) * s))
        for i in range(jl + 1): a = arah(i / jl); d.text(T(cx + .0248 * np.cos(a), cy + .0248 * np.sin(a)), str(i * v), font=F(.0075), fill=(235, 235, 232), anchor='mm')
        a = arah(0); d.line([T(cx - .008 * np.cos(a), cy - .008 * np.sin(a)), T(cx + .037 * np.cos(a), cy + .037 * np.sin(a))], fill=(236, 236, 240), width=int(.0016 * s)); ling(.0050, fill=(10, 10, 11))
    d.polygon([T(-.029, .038), T(.029, .038), T(.0265, .002), T(.022, -.014), T(-.022, -.014), T(-.0265, .002)], fill=(16, 40, 132)); d.text(T(0, .0300), '10:24', font=F(.0105), fill=(214, 226, 250), anchor='mm'); d.text(T(-.004, .0100), '18.6', font=F(.0120), fill=(214, 226, 250), anchor='mm'); d.text(T(.0, -.0065), '27 C', font=F(.0080), fill=(190, 206, 245), anchor='mm')
    for b in (.0215, .0005): d.line([T(-.026, b), T(.026, b)], fill=(150, 172, 235), width=int(.0006 * s))
    [kotak_(-.024 + .0032 * i, .0225, -.0216 + .0032 * i, .0250, (214, 226, 250)) for i in range(5)]
    for i, c in enumerate(((150, 30, 20), (150, 96, 20), (150, 96, 20), (30, 60, 130), (26, 110, 50))): a = -.026 + .013 * i; d.ellipse((*T(a - .0032, -.0235), *T(a + .0032, -.0299)), fill=c)
    for a, q in ((-.128, 1), (.128, -1)): d.polygon([T(a - .006 * q, .012), T(a + .003 * q, .018), T(a + .003 * q, .006)], fill=(24, 104, 48))
    return im.resize((w, h), Image.LANCZOS)
_lama = G.gambar; G.gambar = gambar

# ---------- together ----------
KNALPOT = ('knalpot', 'ujung_knalpot', 'tameng', 'pipa_knalpot')
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N_ = L['N'][i] * .3 + np.array([k[j] for j in i]) * .7; L['N'][i] = N_ / np.linalg.norm(N_, axis=1)[:, None]
    L['cat'] = np.abs(np.column_stack([L['C'][:, :3], L['RM']]) - np.array(CAT)).max(1) < 2e-3; L, im = G.aus(L); q = L.pop('cat'); L['C'][q, :3] = .35 * L['C'][q, :3] + .65 * np.array(CAT[:3]) / DASAR; L['RM'][q] = .35 * L['RM'][q] + .65 * np.array(CAT[3:]); j = np.abs(L['RM'][:, 0] - LAYAR[3]) < 1e-4; x0, y0, x1, y1 = PETAK['lampu']; q = np.column_stack([(L['UV'][j, 0] - .35) / .2, (L['UV'][j, 1] - .535) / .13]); L['UV'][j] = np.column_stack([x0 + q[:, 0] * (x1 - x0), y0 + q[:, 1] * (y1 - y0)]) / NP
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_forza', [L], im, size); print('p_forza:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--miring' in sys.argv:  # what touches the road first, left and right: smallest y / |x| per part
        for s in (1, -1): print('left' if s > 0 else 'right', sorted((round(float((p['V'][q][:, 1] / np.abs(p['V'][q][:, 0])).min()), 3), p['name']) for p in out if p['roda'] is None for q in [p['V'][:, 0] * s > .03] if q.any())[:6])
    if '--potong' in sys.argv:  # one point on each loose part of the silencer: the corner farthest from all other parts; the header loses what lies behind the clamp
        O = np.vstack([p['V'] for p in out if p['name'] not in KNALPOT]); print('potong:', [[*(round(float(v), 3) for v in q[np.argmax([((O - a) ** 2).sum(1).min() for a in q])]), -.36 if p['name'] == 'pipa_knalpot' else 0] for p in out if p['name'] in KNALPOT for q in [p['V'][p['V'][:, 2] < -.38]]])

if __name__ == '__main__': bangun(); simpan()
