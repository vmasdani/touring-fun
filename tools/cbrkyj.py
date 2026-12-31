# Builds the first version of the single-cylinder 250, the Honda CBR250R of 2011 (jalan-desa/assets/models/p_cbrkyj.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/cbrkyj.py  and then  python -P tools/cat_motor.py cbrkyj        --potong, --miring, --daftar print the exhaust points, what touches the road first, the triangles per part
#
# Wheels, fork, brakes, engine, frame, swing arm, chain and clip-ons are the blocks of tools/cbr.py (key cbr, the later version on the same frame) with silver wheels; nose, screen, fairing, tank,
# seat, tail, silencer, belly pan, mirrors, lamps and dial are built here in metres (nose at +z, y = 0 at the road, +x the left side).
# One camera fit over six photographs gives the cameras KAM. Outlines are typed as pixels of a photograph and dropped along the sight lines onto the surface of the panel (jatuh), the surfaces run
# through points found in two or three photographs. The fairing has two layers: the inner one is the nose cowl with its strip to the tank and the wing beside the engine, the outer one the big shell.
import os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import RBFInterpolator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cbr as C, kendaraan as kd, xsr as X
from cbr import panel, dangkal, X_K, ausi, awan, isi_rapat
from xsr import pipa, putar, kurva, selang, bulat, ciut, lempeng, kulit, pita, kotak, baut, cincin, garis, donor, out, PLASTIK, RANGKA, MESIN, MESIN2, KARET, JOK, ALU, BAJA, HITAM, AMBER
from cat_motor import Motor

CAT = C.CAT  # the paint: roughness 0.27 and metalness 0.06, the pair tools/cat/cbrkyj.json asks for
KUNING, PERAK = (.79, .335, .006, .27, .06), (.50, .51, .53, .27, .06)  # the two layers of the livery: yellow outside, silver inside
CATHITAM = (.020, .020, .023, .27, .06)
GELAP, KACA = (.024, .024, .026, .5, 0), (.012, .013, .016, .07, 0)
X.PELEK = C.PELEK = (.40, .405, .415, .36, .56); C.CATMERAH = KUNING; C.STANG = (.335, .948, .252)
C.BERGAMBAR = {'cangkang', 'tangki', 'ekor', 'lampu', 'lampu_belakang'}; C.BUTA = {'kaca', 'cermin', 'jam', 'garis_tangki', 'celah', 'spatbor', 'spatbor_sisi', 'spatbor_hidung', 'spatbor_pipi', 'spatbor_sayap', 'spatbor_pundak', 'spatbor_sirip'}  # names that begin with spatbor are painted in one colour and get their dust in simpan() of tools/cbr.py

# ---------- cameras of the photographs: azimuth, height, distance, log of the focal length, aim y and z, roll; size of the picture ----------
KAM = dict(s=((-1.51481, 0.81773, 4.50303, 8.17319, 0.58279, -0.01326, -0.01115), (1680, 1026)), a=((0.89928, 0.6512, 5.30732, 8.4346, 0.54354, 0.0764, -0.01399), (1680, 1273)), r=((-0.79183, 0.89896, 5.32337, 8.32164, 0.49669, 0.05794, 0.02547), (1750, 1442)), f=((0.00603, 1.94505, 13.59307, 9.92179, 0.57458, -0.18318, -0.01485), (1920, 2560)))
def sinar(p, q):
    (a, h, d, lf, ty, tz, ro), (W, H) = KAM[p]; c = np.array([np.sin(a) * d, h, np.cos(a) * d + tz]); w = np.array([0, ty, tz]) - c; w /= np.linalg.norm(w); r = np.cross(w, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, w); r, u = np.cos(ro) * r + np.sin(ro) * u, np.cos(ro) * u - np.sin(ro) * r
    v = w + r * (q[0] - W / 2) / np.exp(lf) - u * (q[1] - H / 2) / np.exp(lf); return c, v / np.linalg.norm(v)
def jatuh(p, Q, g):  # pixels of photograph p -> points (|x|, y, z) where the sight line first meets the surface g(x, y, z) = 0; a line that misses it takes its closest point
    R = []
    for q in Q:
        c, v = sinar(p, q); t0 = np.linalg.norm(c - [0, .6, 0]); t = np.linspace(t0 - 1.1, t0 + 1.1, 700); P = c + np.outer(t, v); P[:, 0] = np.abs(P[:, 0]); k = g(P); i = np.where((k[:-1] > 0) & (k[1:] <= 0))[0]
        if len(i): i = i[0]; s = k[i] / (k[i] - k[i + 1]); R.append(P[i] * (1 - s) + P[i + 1] * s)
        else: R.append(P[np.argmin(np.abs(k))])
    return np.array(R)
def datar(p, Q, x): return np.array([(lambda c, v: (c + v * ((x * (-1 if p in 'sr' else 1) - c[0]) / v[0]))[[2, 1]])(*sinar(p, q)) for q in Q])  # pixels of a side photograph -> (z, y) in the plane at x

# ---------- the nose: a surface r(angle, y) round the upright axis of tools/cbr.py ----------
MUKA = [(0, .996, .600), (0, .975, .632), (0, .952, .657), (0, .927, .676), (0, .902, .695), (0, .874, .714), (0, .845, .730), (0, .822, .742), (0, .804, .750), (0, .782, .754), (0, .759, .748), (0, .715, .729),
    (.118, .992, .566), (.160, .963, .560), (.198, .945, .555), (.224, .914, .553), (.226, .905, .541), (.222, .891, .518), (.214, .882, .483), (.196, .877, .436), (.182, .867, .376), (.192, .848, .327), (.193, .832, .295), (.189, .941, .567), (.175, .898, .625), (.151, .879, .658), (.128, .925, .630),
    (.075, .732, .698), (.090, .806, .692), (.128, .840, .672), (.205, .831, .500), (.198, .819, .543), (.170, .797, .579), (.150, .765, .600), (.135, .742, .605), (.185, .87, .575), (.165, .835, .600), (.19, .845, .42), (.055, .86, .715), (.06, .97, .628), (.06, .93, .665), (.105, .90, .672)]
def buat_muka():
    T = np.array(MUKA); T = np.vstack([T, T[T[:, 0] > 0] * [-1, 1, 1]]); s = np.arctan2(T[:, 0], T[:, 2] - C.ZC); f = RBFInterpolator(np.column_stack([s * C.R_, T[:, 1]]), np.hypot(T[:, 0], T[:, 2] - C.ZC), smoothing=2.5e-4, kernel='thin_plate_spline'); C._r = f
    return lambda P: np.hypot(P[:, 0], P[:, 2] - C.ZC) - np.where((P[:, 1] > .55) & (P[:, 1] < 1.2), f(np.column_stack([np.arctan2(P[:, 0], P[:, 2] - C.ZC) * C.R_, P[:, 1]])), 0)
G_MUKA = buat_muka()
def pm(p, Q):  # pixels -> plane of the nose surface; x = 0 for a pixel given as (.., .., 0)
    V = jatuh(p, [q[:2] for q in Q], G_MUKA); a = np.arctan2(V[:, 0], V[:, 2] - C.ZC) * C.R_; return [(0. if len(q) > 2 and q[2] == 0 else s, y, *q[3:]) for q, s, y in zip(Q, a, V[:, 1])]
def rapikan(P, r=.006, d=0.): P = bulat([(a, b) if len(q) < 1 else (a, b, *q) for a, b, *q in P], r); t = np.abs(P[:, 0]) < 1e-6; P = ciut(P, d) if d else P; P[t, 0] = 0; return P
def belah(P, f, h=.018):  # an outline (z, y) cut in two along the line y = f(z), so that the fold runs along edges of triangles; it must cross the line twice
    P = np.array(P, float)[:, :2]; s = P[:, 1] > f(P[:, 0]); n = len(P); A, B, T = [], [], []
    for i in range(n):
        (A if s[i] else B).append(P[i]); j = (i + 1) % n
        if s[i] != s[j]:
            u, v = 0., 1.
            for _ in range(30): m = (u + v) / 2; q = P[i] + (P[j] - P[i]) * m; u, v = (m, v) if (q[1] > f(q[0])) == s[i] else (u, m)
            T.append(P[i] + (P[j] - P[i]) * u); A.append(('x', len(T) - 1)); B.append(('x', len(T) - 1))
    assert len(T) == 2, 'the outline crosses its fold %d times' % len(T); k = max(2, int(abs(T[1][0] - T[0][0]) / h)); z = np.linspace(T[0][0], T[1][0], k + 1); L = [T[0]] + [np.array([a, float(f(a))]) for a in z[1:-1]] + [T[1]]
    def sambung(Q):  # put the line between the two crossings
        i = [k for k, q in enumerate(Q) if isinstance(q, tuple)]; Q = Q[i[0]:] + Q[:i[0]]; j = [k for k, q in enumerate(Q) if isinstance(q, tuple)][1]; a, b = Q[0][1], Q[j][1]; lin = L if (a, b) == (0, 1) else L[::-1]
        return np.array(lin + Q[j + 1:]) if j == 1 else np.array(Q[1:j] + [q for q in (L if (b, a) == (0, 1) else L[::-1])])
    return sambung(A), sambung(B)
LENSA3 = None
def hidung():
    global LENSA3
    # typed in the front photograph on its left half (the right side of the bike), x = 0 at its middle
    tengah = [(947, 800, 0), (900, 802), (861, 809), (842, 802), (810, 770), (775, 742)]; tepi_l = [(669, 900), (750, 946), (850, 986), (900, 1002), (947, 1007, 0)]; luar_l = [(669, 900), (702, 995), (775, 1074), (802, 1098), (834, 1176), (890, 1198), (947, 1213, 0)]
    P = pm('f', tengah) + pm('f', [(762, 738), (715, 772), (645, 822)]) + pm('f', tepi_l); panel(rapikan(P, .004, .0012), C.muka, KUNING, h=.026, tepi=.02, nama='spatbor_hidung', bibir=.007)
    # cheek: from the seam past the widest point, back along the opening to the tank, and forward again under the shell to the foot of the lamp
    P = pm('f', [(645, 822), (592, 868)]) + pm('s', [(1290, 250), (1270, 262), (1240, 270), (1200, 275), (1150, 284), (1110, 300), (1083, 314), (1120, 309), (1160, 307), (1205, 312), (1260, 312), (1290, 322), (1318, 340)]) + pm('f', [(700, 1060), (716, 1110), (740, 1160), (836, 1182)]) + pm('f', luar_l[:5])[::-1]
    P = [(a, b, *([.012] if i in (1,) else [])) for i, (a, b, *_) in enumerate(P)]; panel(rapikan(P, .005, .0012), C.muka, PERAK, h=.017, tepi=.015, nama='spatbor_pipi', bibir=.009)
    # the one wide lamp: glass on the skin, the picture shows its bowl
    P = rapikan(pm('f', tepi_l) + pm('f', luar_l)[1:][::-1], .003, .0022); L = C.muka(P); L = np.abs(L[:, :2]); L = np.roll(L, -int(np.argmin(L[:, 0] * 100 + L[:, 1])), 0); LENSA3 = np.vstack([L, L[-2:0:-1] * [-1, 1]]); uv = lambda V: np.column_stack([LAMPU[0] + LAMPU[2] * np.abs(V[:, 0]) / .20, LAMPU[1] + LAMPU[3] * (.92 - V[:, 1]) / .23])
    panel(P, lambda Q: C.muka(Q, .0012), (.96, .97, 1, .08, .10), h=.022, tepi=.014, nama='lampu', uv=uv, balik=None, tebal=.006); panel(rapikan(pm('f', tepi_l) + pm('f', luar_l)[1:][::-1], .003, -.004), lambda Q: C.muka(Q, -.0085), HITAM, h=.05, tepi=.03, nama='celah', balik=None, tebal=.002)
    kulit([[(x, y, z) for x, z in ((-w, za), (-w * .5, zb), (0, zc), (w * .5, zb), (w, za), (w, za - .05), (-w, za - .05))] for y, w, za, zb, zc in ((.716, .062, .682, .70, .712), (.700, .055, .665, .685, .697))], PLASTIK, 'dagu')
    # foot of the screen: a dark strip along its lower edge; the clear pane is KACA_ASLI in modif.js
    b = C.muka(np.array([(a, y) for a, y, *_ in pm('f', tengah + [(764, 739)])])); b = np.vstack([b[:0:-1] * [-1, 1, 1], b]); n = len(b); nk = np.array([0, .62, .78]); V = np.vstack([b + nk * .0015 - [0, .010, -.004], b + nk * .004, b + [0, .017, -.0135] + nk * .0005, b + [0, .016, -.0155] - nk * .003])
    F = [f for j in range(3) for i in range(n - 1) for a in [j * n + i] for f in ([a, a + 1, a + n], [a + 1, a + 1 + n, a + n])]; F = np.array(F); g = V[F]; F = F if (np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]) @ nk)[:2 * (n - 1)].sum() > 0 else F[:, ::-1]; out.append(dict(name='kaca', V=V, F=F, mat=KACA, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None))
    K = [KACA3['atas'][0], *KACA3['atas'][1:]]; K = [(-x, y, z) for x, y, z in K[:0:-1]] + K; pipa([(*p, .0028) for p in kurva(K, 2)], (.10, .105, .11, .12, .1), 5, 'kaca'); [pipa([(s * x, y, z, .0024) for x, y, z in KACA3['bawah'][5:]], (.10, .105, .11, .12, .1), 5, 'kaca') for s in (1, -1)]
    baut([], .004); [putar((s * .062, .957, .642), (0, .62, .78), [(0, .005), (.004, .0045), (.005, 1e-9)], BAJA, 8, 'baut') for s in (1, -1)]
KACA3 = dict(bawah=[(0, .952, .659), (.028, .951, .656), (.055, .948, .650), (.068, .953, .643), (.088, .972, .614), (.112, .990, .574), (.137, 1.052, .492), (.163, 1.082, .398)], atas=[(0, 1.135, .474), (.04, 1.132, .469), (.08, 1.123, .452), (.115, 1.111, .423), (.144, 1.101, .388), (.156, 1.095, .378), (.163, 1.088, .385), (.164, 1.083, .397)])

# ---------- the outer shell, the wing inside it ----------
CANGKANG = [(.668, .693, .144), (.697, .713, .137), (.618, .660, .155), (.557, .617, .162), (.496, .578, .155), (.436, .511, .150), (.393, .430, .130), (.350, .348, .095), (.313, .271, .063), (.304, .250, .055), (.613, .804, .163), (.655, .765, .150),
    (.311, .786, .227), (.296, .746, .227), (.280, .698, .227), (.268, .644, .227), (.253, .584, .221), (.234, .498, .209), (.239, .423, .179), (.263, .358, .146), (.288, .289, .088), (.42, .795, .229), (.50, .775, .214), (.40, .66, .220), (.40, .74, .228), (.36, .55, .204), (.33, .45, .168), (.50, .69, .200), (.58, .74, .178)]
f_c = dangkal(CANGKANG, 6e-5); LIPAT = garis([(.18, .770), (.311, .789), (.35, .807), (.42, .806), (.50, .795), (.60, .771), (.70, .75)])  # the fold along the top of the shell: above it the skin leans in to the cowl
def cangkang_(Q, d=0.): V = f_c(Q, d); return V - np.outer(np.clip(Q[:, 1] - LIPAT(Q[:, 0]), 0, 1) * 1.12 * np.clip((.67 - Q[:, 0]) / .17, 0, 1), [1, 0, 0])
G_C = lambda P: P[:, 0] - cangkang_(P[:, [2, 1]])[:, 0]
ps = lambda Q, g, p='s': [(z, y, *q[2:]) for q, (x, y, z) in zip(Q, jatuh(p, [q[:2] for q in Q], g))]
SIRIP = dangkal([(.311, .789, .2265), (.296, .746, .2265), (.280, .698, .2265), (.129, .745, .154), (.194, .789, .165), (.243, .815, .176), (.294, .831, .196)], 1e-5)
SAYAP = [(.129, .745, .152), (.095, .713, .165), (.052, .674, .160), (.028, .643, .162), (.070, .622, .178), (.113, .597, .184), (.137, .559, .190), (.167, .495, .189), (.197, .429, .171), (.227, .363, .134), (.257, .303, .080), (.127, .672, .206), (.19, .715, .196), (.26, .69, .206), (.20, .62, .208), (.205, .54, .203), (.235, .45, .180), (.26, .38, .142), (.29, .29, .070), (.17, .60, .205)]
def fairing():
    depan = [(1415, 408, .004), (1390, 424), (1350, 452), (1300, 488), (1250, 522, .03), (1200, 575, .03), (1165, 640), (1130, 703), (1100, 762), (1092, 776, .003)]
    atas = [(1200, 311), (1250, 329), (1300, 348, .02), (1347, 332, .008)]; blk = [(1080, 750), (1060, 700), (1040, 650), (1028, 613, .006), (1035, 590), (1050, 520), (1062, 470), (1072, 425), (1085, 385)]
    [panel(Q, cangkang_, CAT, h=.026, tepi=.02, nama='cangkang', bibir=.010) for Q in belah(bulat(ps([(1097, 350, .002), (1108, 306, .003), (1150, 303)] + atas + depan + blk, G_C), .008), LIPAT)]
    # the small piece behind it, between the cowl strip and the wing
    g = lambda P: P[:, 0] - SIRIP(P[:, [2, 1]])[:, 0]; P = ciut(bulat(ps([(1096, 351, .002), (1106, 307, .002), (1083, 314), (1040, 329), (1000, 351), (949, 387, .003), (1003, 398), (1072, 422, .003)], g), .004), .0008); panel(P, SIRIP, CATHITAM, h=.03, tepi=.02, nama='spatbor_sirip', bibir=.009)
    # wing: a ridge runs from its rear corner forward and down, it is the front edge of the hollow beside the engine
    s = dangkal(SAYAP, 3e-5); g = lambda P: P[:, 0] - s(P[:, [2, 1]])[:, 0]
    P = ps([(950, 388, .003), (920, 413), (885, 445), (865, 470, .008), (880, 482), (904, 491), (935, 509, .02), (955, 541), (980, 592), (1005, 645), (1030, 695), (1055, 738), (1080, 772, .003), (1094, 770, .003), (1064, 700), (1040, 625), (1028, 560), (1016, 500), (1014, 474, .012), (1022, 450, .012), (1045, 436), (1078, 424, .003), (1003, 398)], g)
    panel(bulat(P, .006), s, PERAK, h=.024, tepi=.018, nama='spatbor_sayap', bibir=.012)
    # dark hollow behind the vent
    P = datar('s', [(1000, 410), (1110, 400), (1120, 540), (1075, 600), (1025, 600), (990, 480)], .16); lempeng(bulat(P, .01), .150, .154, HITAM, .001, 'ventilasi'); lempeng(bulat(P, .01), -.150, -.154, HITAM, .001, 'ventilasi')
    [putar((s_ * (g_ - .003), y, z), (s_, 0, 0), [(0, .0085), (.006, .008), (.0065, .0045), (.0045, .004), (.0045, 1e-9)], BAJA, 10, 'baut') for s_ in (1, -1) for g_, y, z in ((s(np.array([[.075, .635]]))[0][0], .635, .075),)]
    for s_ in (1, -1):  # front indicators in their round holes, mirrors
        h = np.array([s_ * (f_c(np.array([[.592, .731]]))[0][0] + .0005), .731, .592]); putar(h, (s_ * .96, 0, .28), [(-.014, .0225), (.004, .0225), (.0058, .020), (.0062, .012), (.0062, 1e-9)], HITAM, 16, 'sein')
        c = np.array([s_ * .246, .731, .592]); pipa([(*(h - [s_ * .01, 0, 0]), .0125), (*(c - np.array([s_ * .018, 0, 0])), .0115)], KARET, 8, 'sein'); ax = np.array([s_ * .80, 0, .60]); u = np.array([ax[2], 0, -ax[0] * 1.]) * s_; el = lambda d, w, h, o=0.: [c + ax * d + u * (a - o) + np.array([0, b * (1 - .30 * max(0, -a / w)), 0]) for a, b in cincin(w, h, 14, 1.8)]
        kulit([el(-.022, .012, .012), el(-.014, .030, .020), el(-.002, .039, .0255, .003), el(.002, .039, .0255, .003)], PLASTIK, 'sein'); kulit([el(.001, .0375, .024, .003), el(.012, .032, .021, .002), el(.020, .019, .012)], (.80, .42, .14, .14, 0), 'sein')
        a, b, c = np.array([s_ * .130, .936, .618]), np.array([s_ * .258, 1.045, .583]), np.array([s_ * .350, 1.071, .556]); R = [[a + np.array([s_ * .28, .60, .75]) * (d - .004) + np.array([x * s_, -.30 * x + yy * .78, -.10 * x - yy * .62]) for x, yy in cincin(w, l, 12, 2.4)] for d, w, l in ((0, .017, .034), (.010, .016, .032), (.018, .010, .022))]; kulit(R, RANGKA, 'spion')
        pipa([(*(a + [0, .008, .002]), .0105), (*(a * .82 + b * .18 + [0, .004, 0]), .0085), (*(a * .4 + b * .6), .0072), (*b, .0085), (*(b * .72 + c * .28), .013)], RANGKA, 8, 'spion'); putar(a + np.array([0, .004, .006]), (s_ * .1, .8, .6), [(.006, .0085), (.0125, .008), (.013, 1e-9)], BAJA, 8, 'spion')
        n_ = np.array([-s_ * .16, .06, -1.]); n_ /= np.linalg.norm(n_); u = np.cross([0, 1., 0], n_); u /= np.linalg.norm(u); u *= np.sign(u[0]) * s_; v = np.cross(n_, u); v *= np.sign(v[1]); O = bulat([(-.096, .004, .02), (-.066, -.030, .02), (.030, -.047, .03), (.080, -.036, .022), (.092, .010, .02), (.072, .042, .022), (-.030, .044, .035)], .02, 3); lp = lambda k, d, e=0.: [c + u * (p[0] * k + e) + v * p[1] * k + n_ * d for p in O]
        kulit([lp(.30, -.046, -.01), lp(.62, -.040, -.007), lp(.86, -.024, -.003), lp(.98, -.007), lp(1, 0), lp(.985, .004)], PLASTIK, 'spion'); kulit([lp(.93, .0), lp(.92, .0045)], (.5, .55, .6, .05, 1), 'cermin')
    kotak((0, .690, .722), (.05, .050, .010), -20, PLASTIK)  # bracket of the front plate
    # shoulder pieces between tank and shell
    f = dangkal([(.056, .755, .148), (.129, .745, .153), (.101, .819, .150), (.194, .836, .160), (.267, .847, .172), (.294, .833, .194), (.243, .815, .174), (.194, .789, .164), (.08, .78, .152), (.14, .80, .157)], 1e-5); g = lambda P: P[:, 0] - f(P[:, [2, 1]])[:, 0]
    panel(ciut(bulat(ps([(890, 379, .004), (911, 343), (926, 327, .01), (960, 319), (1000, 314), (1060, 307), (1084, 311, .002), (1040, 328), (1000, 350), (948, 386, .003)], g), .006), .0008), f, CATHITAM, h=.028, tepi=.02, nama='spatbor_pundak', bibir=.014)
    # the dark cover under the tank, with a fold from the seat to its lower bolt
    T = dangkal([(-.146, .552, .137), (-.11, .738, .118), (-.146, .517, .124), (-.236, .575, .130), (-.333, .708, .134), (.056, .755, .145), (.129, .745, .150), (.028, .643, .157), (-.05, .62, .146), (-.05, .70, .137), (-.2, .66, .136), (.06, .69, .152)], 2e-5); g = lambda P: P[:, 0] - T(P[:, [2, 1]])[:, 0]
    pan = garis([(-.33, .665), (-.20, .640), (-.06, .625), (.05, .610)]); tt = lambda Q: T(Q) - np.outer(np.clip(pan(Q[:, 0]) - Q[:, 1], 0, .2) * .30, [1, 0, 0])
    panel(bulat(ps([(652, 530, .004), (612, 470), (572, 421, .006), (600, 414), (757, 391), (890, 379), (948, 387, .004), (921, 412), (885, 445), (865, 468, .01), (878, 483), (868, 492), (800, 512, .01), (745, 565, .012), (712, 566, .012)], g), .006), tt, GELAP, h=.03, tepi=.026, nama='tutup_samping', bibir=.018); baut([(s_ * .1335, .552, -.146) for s_ in (1, -1)], .008, ALU)
def perut():  # the black belly pan: two sides that meet in a keel at the front
    B = dangkal([(-.115, .186, .114), (.0, .185, .112), (.123, .181, .096), (.22, .178, .060), (.324, .177, .020), (.327, .200, .020), (-.10, .255, .134), (.0, .262, .142), (.042, .328, .152), (.097, .385, .146), (.15, .37, .146), (.20, .33, .112), (.25, .28, .064), (.30, .25, .028), (.10, .25, .132), (.20, .23, .090)], 5e-5); g = lambda P: P[:, 0] - B(P[:, [2, 1]])[:, 0]
    KA = ps([(752, 772, .004), (838, 763, .01), (880, 735), (925, 680, .006), (975, 700), (1040, 738), (1092, 772, .004), (1112, 824, .006), (1107, 839, .005), (948, 839), (921, 843), (757, 837, .003)], g); KI = [(-.10, .262, .004), (-.035, .275), (.02, .33), (.085, .40, .01), (.13, .425, .008), (.17, .40), (.235, .315), (.292, .265, .004), (.332, .205, .006), (.325, .178, .005), (.13, .180), (.02, .184), (-.005, .190), (-.085, .196, .004)]
    for P, m in ((KI, 1), (KA, -1)):
        i0 = len(out); panel(bulat(P, .008), B, GELAP, h=.03, tepi=.024, nama='perut', cermin=False, bibir=.010)
        for p in out[i0:]:
            if m < 0: p['V'] = p['V'] * [-1, 1, 1]; p['F'] = p['F'][:, ::-1]
        V = B(datar('s', [(866, 777), (900, 772), (974, 770), (950, 782), (930, 789)], .12)); V[:, 0] += .002; V = V * [m, 1, 1]; X._isi('celah', V, X.telinga(V[:, [2, 1]]), HITAM); t = V[out[-1]['F']]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])[:, 0] * m; out[-1]['F'][n < 0] = out[-1]['F'][n < 0][:, ::-1]
    kulit([[(x, y, z) for x, y in ((-w, .205), (-w, .190), (-w * .8, .179), (w * .8, .179), (w, .190), (w, .205))] for z, w in ((-.10, .108), (.05, .102), (.123, .090), (.22, .060), (.318, .016))], PLASTIK, 'perut_dalam')

# ---------- tank, seat, tail ----------
def tangki(m):
    n = lambda P: (lambda z: np.interp(z, *zip(*P))); TT = n([(-.187, .785), (-.185, .800), (-.180, .823), (-.171, .845), (-.137, .888), (-.086, .930), (-.022, .964), (.042, .979), (.105, .979), (.168, .966), (.212, .951), (.270, .932), (.295, .917), (.319, .890), (.341, .855)]); at = lambda z: np.mean([TT(z + d) for d in (-.012, -.006, 0, .006, .012)]) if -.165 < z < .28 else TT(z)
    le = n([(-.187, .098), (-.180, .116), (-.171, .127), (-.137, .145), (-.086, .156), (-.022, .162), (.042, .165), (.105, .163), (.168, .155), (.212, .145), (.270, .124), (.319, .096), (.341, .070)]); bahu = n([(-.187, .72), (-.14, .78), (-.02, .80), (.12, .78), (.341, .70)]); turun = n([(-.187, .008), (-.171, .014), (-.10, .034), (-.015, .050), (.05, .058), (.15, .062), (.25, .060), (.341, .020)])
    lb = n([(-.187, .772), (-.14, .800), (-.05, .825), (.05, .835), (.15, .835), (.25, .835), (.341, .832)]); bw = n([(-.187, .752), (-.107, .741), (.058, .752), (.20, .795), (.341, .822)]); lw = n([(-.187, .93), (-.10, .90), (.06, .90), (.341, .92)])
    zz = np.array([-.187, -.184, -.178, -.170, -.160, -.148, -.135, -.115, -.09, -.06, -.03, 0, .03, .06, .09, .12, .15, .18, .21, .24, .265, .285, .30, .319, .341])
    def ring(z, e=0):
        t, w = at(z), le(z); S = np.array([w * bahu(z), t - turun(z)]); W = np.array([w, min(lb(z), S[1] - .012)]); B = np.array([w * lw(z), min(bw(z), W[1] - .010)]); A = np.array([0, t]); H = [A, A + (S - A) * [.32, .10], A + (S - A) * [.64, .38]]
        for a, b, c, r in ((H[2], S, W, .012), (S, W, B, .024)): u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); q = min(r, lu * .4, lv * .4); u, v = u / lu * q, v / lv * q; H += [b + u, b + (u + v) * .27, b + v]
        H = np.array(H + [B]); d = np.gradient(H, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; H = H + e * np.column_stack([-d[:, 1], d[:, 0]]); H[0, 0] = 0; return np.column_stack([H, np.full(len(H), z)])
    R = [(lambda h: np.vstack([h, h[:0:-1] * [-1, 1, 1]]))(ring(z)) for z in zz]; V = np.vstack(R + [[R[0].mean(0)], [R[-1].mean(0)]]); kulit(R, CAT, 'tangki', C.sisi_uv(V))
    donor(m, X_K(m, 93), lambda V: np.column_stack([np.zeros(len(V)), np.full(len(V), at(.075) + .001 - .985), np.full(len(V), .075 - .145)]), (.30, .30, .31, .35, .6), nama='tutup_tangki'); putar((0, at(.075) - .004, .075), (0, 1, 0), [(0, .044), (.0050, .044), (.0055, .037), (.0060, 1e-9)], (.33, .33, .34, .32, .6), 24, 'tutup_tangki')
    zs = lambda y: np.interp(y, [.835, .88, .940, .965], [.268, .243, .196, .165]); P = []  # the seam of the front cover
    for a_ in np.linspace(.3, 7.6, 15):
        z = .2
        for _ in range(12): h = ring(z, .0010); q = [np.interp(a_, np.arange(len(h)), h[:, c]) for c in range(3)]; z = zs(q[1])
        P.append((*q, .0017))
    pipa(P[::-1] + [(-x, y, z, r) for x, y, z, r in P], HITAM, 4, 'garis_tangki')
def jok():
    def bantal(zz, top, bot, wid, e):
        t, b, w = garis(top), garis(bot), garis(wid); a = np.radians([-150, -90, -30, -4, 12, 28, 46, 68, 90, 112, 134, 152, 168, 184]); R = []
        for z in zz: T, B, W = t(z), b(z), w(z); c = B + .45 * (T - B); cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (T - c) * np.abs(sn) ** (2 / e), c - (c - B) * np.abs(sn) ** .5); R.append(np.column_stack([W * np.sign(cs) * np.abs(cs) ** (2 / e), y, np.full(len(a), z)]))
        kulit(R, JOK, 'jok')
    bantal(np.concatenate([[-.110, -.116, -.13], np.linspace(-.15, -.47, 15), [-.485]]), [(-.110, .750), (-.13, .763), (-.16, .779), (-.19, .791), (-.25, .794), (-.33, .800), (-.39, .812), (-.445, .833), (-.485, .853)], [(-.110, .738), (-.20, .728), (-.32, .708), (-.36, .722), (-.41, .764), (-.455, .806), (-.485, .835)], [(-.110, .108), (-.15, .122), (-.2, .130), (-.3, .134), (-.36, .131), (-.42, .125), (-.485, .118)], 2.9)
    bantal(np.concatenate([[-.470, -.473, -.480, -.491, -.505, -.522], np.linspace(-.55, -.755, 8), [-.772, -.784]]), [(-.470, .850), (-.473, .862), (-.480, .882), (-.491, .900), (-.505, .911), (-.533, .915), (-.636, .922), (-.713, .932), (-.765, .946), (-.784, .932)], [(-.470, .835), (-.505, .840), (-.60, .866), (-.685, .890), (-.784, .915)], [(-.470, .088), (-.473, .098), (-.480, .108), (-.491, .115), (-.505, .118), (-.60, .113), (-.70, .100), (-.772, .080), (-.784, .070)], 3.4)
def ekor():
    f0 = dangkal([(-.239, .574, .131), (-.30, .64, .139), (-.36, .71, .143), (-.42, .765, .140), (-.50, .825, .131), (-.60, .858, .119), (-.68, .884, .110), (-.644, .832, .108), (-.494, .715, .128), (-.453, .71, .137), (-.40, .66, .137), (-.33, .60, .134), (-.56, .775, .120)], 2e-5); lip = garis([(-.70, .888), (-.60, .858), (-.51, .828), (-.45, .789), (-.36, .706), (-.24, .588)])
    f = lambda Q: f0(Q) - np.outer(np.clip(Q[:, 1] - lip(Q[:, 0]), 0, 1) * 1.15, [1, 0, 0]); g = lambda P: P[:, 0] - f0(P[:, [2, 1]])[:, 0]
    P = ps([(655, 527, .002), (560, 409), (520, 368), (482, 332), (462, 317, .014), (440, 309), (400, 301), (296, 275, .003), (330, 322, .004), (415, 380), (432, 396), (447, 425, .006), (540, 480), (620, 521)], g); [panel(Q, f, CAT, h=.022, tepi=.017, nama='ekor', bibir=.014) for Q in belah(bulat(P, .006), lip)]
    for s in (1, -1):
        putar((s * (f0(np.array([[-.453, .712]]))[0][0] - .001), .712, -.453), (s, 0, 0), [(0, .0135), (.003, .013), (.0035, .009), (.0015, .008), (.0015, 1e-9)], ALU, 14, 'baut')
        # grab rail: a blade on each side that runs out over the lamp
        pita([(-.655, .885, -.625, .800, s * .108), (-.70, .899, -.672, .828, s * .106), (-.76, .919, -.74, .862, s * .099), (-.82, .938, -.805, .905, s * .086), (-.862, .950, -.855, .930, s * .073), (-.888, .957, -.886, .947, s * .062)], .020, GELAP, .005, nama='pegangan')
    kulit([[(x, y, z) for x, y in ((-w, t), (-w * .7, t + .005), (w * .7, t + .005), (w, t), (w, b), (-w, b))] for z, t, b, w in ((-.74, .905, .880, .080), (-.80, .924, .906, .074), (-.845, .938, .926, .064), (-.856, .940, .932, .058))], PLASTIK, 'pegangan')
    R = [[(x, y, z) for x, z in ((-w, a), (-w * .97, b + .014), (-w * .78, b + .002), (-w * .3, b - .004), (w * .3, b - .004), (w * .78, b + .002), (w * .97, b + .014), (w, a))] for y, a, b, w in ((.850, -.760, -.814, .083), (.853, -.76, -.818, .085), (.876, -.775, -.833, .082), (.900, -.795, -.848, .074), (.922, -.815, -.861, .063), (.932, -.825, -.866, .056))]; V = np.vstack(R + [[np.mean(R[0], 0)], [np.mean(R[-1], 0)]])
    kulit(R, (.55, .010, .012, .13, 0), 'lampu_belakang', np.column_stack([C.EKOR[0] + C.EKOR[2] * (.02 + .96 * (V[:, 0] + .09) / .18), C.EKOR[1] + C.EKOR[3] * (.02 + .96 * np.clip((.935 - V[:, 1]) / .09, 0, 1))]))
    P = [(-.225, .64, .578, .100), (-.30, .69, .592, .112), (-.40, .75, .632, .116), (-.47, .80, .668, .116), (-.55, .835, .708, .108), (-.64, .862, .757, .101), (-.70, .875, .784, .098), (-.76, .864, .793, .096), (-.82, .848, .797, .088), (-.875, .832, .800, .072), (-.885, .826, .804, .066)]; kulit([[(x, y, z) for x, y in bulat([(-w, a), (-w * 1.02, (a + b) / 2), (-w * .72, b), (w * .72, b), (w * 1.02, (a + b) / 2), (w, a)], .012, 2)] for z, a, b, w in P], PLASTIK, 'buntut')
    # hugger behind the wheel, lamp of the plate, reflector, indicators
    P = kurva([(-.845, .795), (-.868, .755), (-.905, .705), (-.945, .652), (-.99, .592), (-1.028, .545)], 3); w = np.interp(np.arange(len(P)), [0, 3, 6, 9, 12, 15], [.060, .066, .066, .060, .046, .020]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.column_stack([d[:, 1], -d[:, 0]]) * .005
    kulit([[(k * a, p[1] + e * c[1], p[0] + e * c[0]) for k, e in ((-1, .6), (-.94, 1), (.94, 1), (1, .6), (1, -3), (.93, -3), (.93, -1), (-.93, -1), (-.93, -3), (-1, -3))] for p, a, c in zip(P, w, q)], PLASTIK, 'gantungan')
    kulit([[(x, y, z) for x, y in ((-w, a), (w, a), (w, b), (-w, b))] for z, a, b, w in ((-.87, .826, .785, .050), (-.94, .824, .795, .042), (-1.005, .816, .798, .036), (-1.012, .813, .801, .032))], PLASTIK, 'gantungan'); kotak((0, .770, -.915), (.052, .026, .012), 20, (.45, .02, .02, .2, 0)); kotak((0, .672, -.962), (.060, .10, .030), 34, PLASTIK, .002)
    for s in (1, -1):
        pipa([(s * .04, .800, -.900, .012), (s * .13, .792, -.898, .0105), (s * .155, .790, -.897, .0115)], KARET, 8, 'sein')
        for D, mt in ((((.034, .010, .009), (.022, .026, .018), (0, .037, .0235), (-.006, .037, .0235)), PLASTIK), (((-.005, .0355, .022), (-.016, .030, .019), (-.026, .017, .011)), (.80, .42, .14, .14, 0))): kulit([[(s * .186 + a, .789 + b, -.897 + e) for a, b in cincin(w_, h, 12, 1.9)] for e, w_, h in D], mt, 'sein')

# ---------- cockpit ----------
def kokpit(m):
    i0 = len(out); C.kokpit(m); out[i0:] = [p for p in out[i0:] if p['name'] not in ('kokpit', 'jam')]  # only the clip-ons of the later version stay
    L = [(.27, .828, .165, .775), (.33, .846, .185, .790), (.376, .864, .176, .80), (.436, .874, .189, .815), (.483, .879, .206, .83), (.518, .888, .214, .845), (.541, .902, .217, .87), (.552, .911, .214, .90), (.552, .943, .188, .94), (.556, .961, .152, .965), (.562, .988, .108, .985), (.60, .968, .088, .966), (.632, .950, .060, .950)]; t = np.linspace(-1, 1, 11); n = len(t); V = np.array([(w * a, d + (y - d) * abs(a) ** 3, z) for z, y, w, d in L for a in t]); F = np.array([f for j in range(len(L) - 1) for i in range(n - 1) for a in [j * n + i] for f in ([a, a + 1, a + n], [a + 1, a + 1 + n, a + n])]); g = V[F]; k = np.cross(g[:, 1] - g[:, 0], g[:, 2] - g[:, 0]); F = F if (k[:, 1] - k[:, 2]).sum() > 0 else F[:, ::-1]
    [out.append(dict(name='kokpit', V=V - np.array(e), F=f, mat=PLASTIK, UV=np.tile(X.PUTIH, (len(V), 1)), roda=None)) for e, f in (((0, 0, 0), F), ((0, .003, -.003), F[:, ::-1]))]; [putar((s * x, y, z), (0, .7, -.7), [(0, .0055), (.004, .005), (.0045, 1e-9)], BAJA, 8, 'baut') for s in (1, -1) for x, y, z in ((.078, .985, .558), (.165, .945, .546))]
    # the instrument: a round rev counter over a pale screen, between two bent silver struts
    o = np.array([0, .987, .492]); n_ = np.array([0, .74, -.67]); n_ /= np.linalg.norm(n_); u, v = np.array([-1., 0, 0]), np.cross(n_, [-1., 0, 0]); v *= np.sign(v[1]); T = lambda a, b, h=0: o + u * a + v * b + n_ * h; Ls = lambda P, k, h: [T(p[0] * k, p[1] * k, h) for p in P]
    B = bulat([(-.092, .004, .006), (-.050, -.050, .01), (.050, -.050, .01), (.092, .004, .006), (.052, .030, .012), (-.052, .030, .012)], .01, 3); kulit([Ls(B, .6, -.045), Ls(B, .95, -.028), Ls(B, 1, 0), Ls(B, 1, .006), Ls(B, .97, .008)], PLASTIK, 'jam'); G = np.linspace(0, 2 * np.pi, 28, endpoint=False); lk = lambda r, h, c=(0, .020): [T(c[0] + r * np.cos(a), c[1] + r * np.sin(a), h) for a in G]
    kulit([lk(.040, -.04), lk(.050, -.02), lk(.0508, .006)], PLASTIK, 'jam'); kulit([lk(.0508, .004), lk(.0518, .006), lk(.0518, .013), lk(.0505, .0165), lk(.0475, .0165), lk(.046, .012)], (.33, .335, .345, .3, .6), 'jam'); kulit([lk(.0465, .009), lk(.0463, .0125)], (.012, .013, .016, .55, 0), 'jam')
    def gores(P, mt):
        P = np.array(P); F = np.array([[4 * i + a for a in q] for i in range(len(P) // 4) for q in ((0, 1, 2), (0, 2, 3))]); t = P[F]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n_; F[c < 0] = F[c < 0][:, ::-1]; out.append(dict(name='jam', V=P, F=F, mat=mt, UV=np.tile(X.PUTIH, (len(P), 1)), roda=None))
    H_ = .0132; TR = (.72, .74, .76, .5, 0); jar = lambda g, r0, r1, w, H=H_: [T(r * np.sin(g) + e * np.cos(g), .020 + r * np.cos(g) - e * np.sin(g), H) for r, e in ((r0, -w), (r1, -w), (r1, w), (r0, w))]; kw = lambda a, b, w, h, H: [T(a - w, b - h, H), T(a + w, b - h, H), T(a + w, b + h, H), T(a - w, b + h, H)]
    G2 = np.radians(np.linspace(-128, 112, 25)); gores([p for i, g in enumerate(G2[:20]) for p in jar(g, .0355 if i % 2 else .032, .0415, .0006 if i % 2 else .0011)], TR); gores([p for g in G2[20:] for p in jar(g, .034, .0415, .0016)], (.70, .03, .02, .5, 0)); gores(jar(np.radians(-118), -.008, .036, .0012, .0150), (.85, .10, .03, .5, 0)); putar(T(0, .020, .0126), n_, [(0, .0065), (.004, .006), (.0045, 1e-9)], PLASTIK, 12, 'jam')
    q = [T(-.036, -.018, .0095), T(.036, -.018, .0095), T(.030, -.043, .0095), T(-.030, -.043, .0095)]; gores(q, (.42, .43, .34, .4, 0)); GL = (.03, .035, .03, .5, 0); segm = lambda cx, cy, D, k: [q for D_ in D for q in dict(a=kw(cx, cy + .012 * k, .005 * k, .0013 * k, .0102), g=kw(cx, cy, .005 * k, .0013 * k, .0102), d=kw(cx, cy - .012 * k, .005 * k, .0013 * k, .0102), b=kw(cx + .0065 * k, cy + .006 * k, .0013 * k, .0055 * k, .0102), c=kw(cx + .0065 * k, cy - .006 * k, .0013 * k, .0055 * k, .0102), e=kw(cx - .0065 * k, cy - .006 * k, .0013 * k, .0055 * k, .0102), f=kw(cx - .0065 * k, cy + .006 * k, .0013 * k, .0055 * k, .0102))[D_]]
    gores(segm(-.006, -.029, 'abcdef', .62) + segm(.007, -.029, 'abcdef', .62) + segm(-.024, -.026, 'abged', .32) + segm(-.017, -.026, 'abgcd', .32) + [p for i in range(5) for p in kw(.018 + .003 * i, -.034 + .0006 * i, .001, .0018 + .0006 * i, .0102)], GL)
    for s in (1, -1): gores([T(s * a, b, .0105) for a, b in ((.050, .006), (.060, .012), (.076, .004), (.062, .002))] + [T(s * a, b, .0105) for a, b in ((.062, .002), (.076, .004), (.044, -.046), (.038, -.040))] + [T(s * a, b, .0105) for a, b in ((.060, .012), (.088, .006), (.090, .002), (.076, .004))], (.40, .405, .42, .3, .6)); gores([T(s * a, b, .0098) for a, b in ((.080, .000), (.086, .000), (.060, -.030), (.056, -.032))], (.04, .35, .10, .5, 0) if s < 0 else (.5, .28, .02, .5, 0))

# ---------- silencer ----------
def knalpot():
    P = kurva([(-.03, .55, .17), (-.035, .50, .200), (-.045, .42, .205), (-.05, .34, .192), (-.05, .265, .155), (-.065, .220, .09), (-.085, .208, 0), (-.105, .214, -.09), (-.125, .224, -.135)], 3); pipa(np.column_stack([P, np.full(len(P), .0195)]), (.10, .095, .09, .42, .6), 10, 'pipa_knalpot')
    # stations along it: z of its middle, height of its middle, then the corners (x, y): top inside, top outside, widest, bottom outside, bottom inside, inner wall
    S = [(-.078, .214, (.108, .252), (.128, .252), (.150, .218), (.142, .188), (.112, .186), (.100, .215)), (-.185, .222, (.118, .272), (.142, .270), (.168, .232), (.150, .198), (.128, .194), (.110, .228)), (-.26, .246, (.126, .300), (.152, .297), (.190, .254), (.164, .212), (.134, .210), (.116, .252)), (-.34, .285, (.132, .345), (.160, .342), (.216, .292), (.190, .240), (.138, .236), (.120, .290)),
        (-.44, .335, (.136, .404), (.164, .401), (.243, .337), (.214, .280), (.140, .271), (.122, .336)), (-.55, .388, (.138, .470), (.166, .467), (.268, .386), (.246, .318), (.142, .312), (.124, .390)), (-.64, .430, (.140, .522), (.168, .519), (.282, .428), (.258, .354), (.144, .348), (.126, .434)), (-.705, .458, (.142, .546), (.170, .543), (.284, .452), (.262, .380), (.146, .374), (.128, .460))]
    al = lambda z, yc, y, k=.47: z + k * (y - yc); cin = lambda s, e=0., r=.014: [(-x, y, al(s[0], s[1], y)) for x, y in (ciut(bulat(s[2:], r, 3), e) if e else bulat(s[2:], r, 3))]; HB = (.030, .030, .032, .5, .1)
    kulit([cin(s, 0, .012) for s in S], HB, 'knalpot'); a = S[-1]; ge = lambda e, d: [np.array(p) + np.array([0, .46, -.89]) * d for p in cin(a, e)]; kulit([ge(-.0005, -.004), ge(.001, .004), ge(.010, .018), ge(.030, .026), ge(.032, .024)], (.045, .045, .048, .45, .2), 'ujung_knalpot'); d = np.array([0, .46, -.89]); q = np.array([-.205, .462, al(a[0], a[1], .462)]) + d * .020; putar(q, d, [(0, .024), (.012, .024), (.013, .020), (-.004, .0195), (-.004, 1e-9)], (.10, .10, .105, .4, .5), 18, 'ujung_knalpot')
    pipa([(*(np.array(cin(S[2], -.001)[i])), .0016) for i in range(0, 18)], HITAM, 4, 'ujung_knalpot')
    # the silver cover: a bent shield on the outer face, from the pointed front to the slanted end
    out_ = []
    for z, t, w in ((-.262, .72, .10), (-.30, .36, .34), (-.35, .12, .52), (-.42, .0, .56), (-.50, -.03, .42), (-.56, -.03, .24), (-.62, -.03, .10), (-.668, -.03, .05)):
        s = [np.interp(-z, [-q[0] for q in S], [np.hstack(q[1:])[i] for q in S]) for i in range(13)]; yc = s[0]; A, B, W, D = (np.array(s[1 + 2 * i:3 + 2 * i]) for i in range(4)); n1 = np.array([(B - W)[1], -(B - W)[0]]); n1 = n1 / np.linalg.norm(n1); n1 = n1 * np.sign(n1[0]); n2 = np.array([(W - D)[1], -(W - D)[0]]); n2 = n2 / np.linalg.norm(n2); n2 = n2 * np.sign(n2[0]); a0 = B + (W - B) * max(t, 0) + (A - B) * max(-t * 9, 0); e = .0045
        L = [a0 + n1 * [.2 * e, e], B + (W - B) * max(t + .02, .12) + n1 * e, B + (W - B) * .55 + n1 * (e + .004), W + (B - W) * .16 + n1 * e * 1.2, W + (n1 + n2) * e * .75, W + (D - W) * w * .5 + n2 * e, W + (D - W) * max(w, .03) + n2 * e]
        L = L + [p - (n1 if i < 4 else n2) * .0052 for i, p in reversed(list(enumerate(L)))]; out_.append([(-p[0], p[1], al(z, yc, p[1])) for p in L])
    kulit(out_, (.40, .405, .415, .34, .56), 'tameng_knalpot'); putar((-.2065, .287, -.333), (-.90, .42, 0), [(0, .012), (.004, .0115), (.005, .007), (.003, .006), (.003, 1e-9)], ALU, 12, 'tameng_knalpot'); putar((-.158, .214, -.188), (-1, 0, 0), [(0, .010), (.006, .009), (.0065, 1e-9)], ALU, 10, 'tameng_knalpot')
    kotak((-.128, .485, -.545), (.014, .07, .035), 30, RANGKA, .004, 'gantungan_knalpot')

# ---------- picture ----------
LAMPU = (.505, .005, .245, .245)  # place of the headlamp in the picture; it covers x 0 to .20 and y .69 to .92
WARNA = dict(k=(236, 158, 14), h=(27, 27, 30), p=(196, 199, 204), t=(250, 214, 120))
def gambar(n=1024):
    k = 3; im = Image.new('RGB', (n, n), (255, 255, 255)); im.paste(X.gambar(1024).resize((n // 2, n // 2), Image.LANCZOS), (0, 0)); K, HI, PR, TR = (WARNA[a] for a in 'khpt')
    W, H = n * k, n * k // 2; L = Image.new('RGB', (W, H), K); d = ImageDraw.Draw(L); q = lambda z, y: ((z - C.Z0) / (C.Z1 - C.Z0) * W, (C.Y1 - y) / (C.Y1 - C.Y0) * H); s = W / (C.Z1 - C.Z0); A = lambda P, c: d.polygon([q(*p) for p in P], fill=c); G = lambda P, c, w: d.line([q(*p) for p in P], fill=c, width=int(w * s), joint='curve')
    # shell: black above the fold, from the nose corner back to the tank, with a silver line below it; three slanted bars low on the shell
    zz = np.linspace(.285, .70, 30); turun = .010 + .016 * np.clip((zz - .45) / .2, 0, 1); A([(.72, .90), (.285, .90)] + list(zip(zz, LIPAT(zz) - turun)) + [(.72, .72)], HI); G(list(zip(zz[:-2], (LIPAT(zz) - turun * 1.1 - .010)[:-2])), PR, .0065)
    for z, w, y0, y1, c in ((.358, .032, .345, .600, HI), (.314, .015, .330, .555, HI), (.288, .007, .33, .520, PR)): m_ = .42; A([(z - w + (y0 - .45) * m_, y0), (z + (y0 - .45) * m_, y0), (z + (y1 - .45) * m_, y1), (z - w + (y1 - .45 - .035) * m_, y1 - .035)], c)
    # tank: the black goes on as a spear along its foot
    A([(-.15, .792), (.02, .822), (.20, .842), (.283, .842), (.283, .70), (-.107, .70), (.02, .762)], HI); G([(-.16, .800), (.02, .833), (.20, .853), (.268, .858)], PR, .0065)
    # tail: silver with a narrow yellow spear
    A([(-.95, 1.02), (-.215, 1.02), (-.215, .50), (-.95, .50)], PR); A([(-.625, .836), (-.50, .772), (-.385, .672), (-.47, .738), (-.54, .785)], K); A([(-.60, .812), (-.50, .748), (-.44, .698), (-.50, .738)], HI)
    im.paste(L.resize((n, n // 2), Image.LANCZOS), (0, n // 2))
    # headlamp: one bowl in the middle with upright flutes and a capped bulb, a small lamp in the outer corner
    u, v, w, h = (int(a * n * k) for a in LAMPU); L = Image.new('RGB', (w, h), (22, 23, 25)); d = ImageDraw.Draw(L); q = lambda x, y: (x / .20 * w, (.92 - y) / .23 * h); A = lambda P, c: d.polygon([q(*p) for p in P], fill=c); m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).polygon([q(*p) for p in ciut(LENSA3, .0035)], fill=255)
    abu = lambda t: tuple(int(c * t) for c in (222, 227, 236)); tinggi = lambda y: np.interp(y, [.70, .745, .775, .80, .825, .845, .87], [.80, .92, .62, .40, .46, .86, .70])
    for i in range(h): d.line([(0, i), (w, i)], fill=abu(tinggi(.92 - .23 * i / h)))
    for i in range(13):  # flutes: upright below, spreading above
        x = .0045 + .0075 * i; [A([(x, a), (x + .0026, a), (x + .0026 + (b - a) * x * k_, b), (x + (b - a) * x * k_, b)], abu(min(1, tinggi((a + b) / 2) * f))) for a, b, k_, f in ((.70, .772, 2.2, 1.22), (.820, .862, .8, 1.20))]; A([(x + .0045, .70), (x + .0056, .70), (x + .0056 + .072 * x * 2.2, .772), (x + .0045 + .072 * x * 2.2, .772)], abu(.52))
    E = lambda c, r, r2, col: d.ellipse((*q(c[0] - r, c[1] + r2), *q(c[0] + r, c[1] - r2)), fill=col)
    A([(.030, .822), (.075, .829), (.071, .803), (.030, .790)], abu(.62)); A([(.034, .817), (.070, .823), (.068, .813), (.034, .806)], abu(.95)); E((0, .803), .033, .031, abu(.88)); E((0, .803), .029, .027, abu(.42)); E((0, .803), .0225, .021, abu(.72)); E((0, .803), .019, .0175, abu(.24)); E((.004, .808), .006, .005, abu(.65))
    A([(.090, .87), (.0965, .87), (.0885, .80), (.072, .70), (.066, .70), (.0825, .79)], (40, 41, 45)); A([(.097, .872), (.175, .912), (.170, .88), (.12, .812), (.089, .790)], abu(.50)); A([(.104, .861), (.163, .893), (.157, .874), (.118, .823), (.099, .808)], abu(.78)); [A([(.107 + .010 * i, .855 + .005 * i), (.110 + .010 * i, .857 + .005 * i), (.103 + .010 * i, .818 + .011 * i), (.100 + .010 * i, .816 + .011 * i)], abu(.55)) for i in range(5)]; E((.127, .851), .011, .0095, abu(1)); E((.127, .851), .005, .0045, abu(.6))
    alas = Image.new('RGB', (w, h), (18, 19, 21)); alas.paste(L, (0, 0), m); im.paste(alas.resize((w // k, h // k), Image.LANCZOS), (u // k, v // k))
    u, v, w, h = (int(a * n) for a in C.EKOR); L = Image.new('RGB', (w, h), (205, 205, 205)); d = ImageDraw.Draw(L); [d.line([(0, h * i / 9), (w, h * i / 9)], fill=(150, 150, 150), width=3) for i in range(10)]; [d.line([(w * j / 16, 0), (w * j / 16, h)], fill=(165, 165, 165), width=2) for j in range(17)]; d.ellipse((w * .36, h * .25, w * .64, h * .85), fill=(255, 255, 255)); im.paste(L, (u, v)); return C.aus_gambar(im)

def simpan():
    asli = kd.save; kd.save = lambda nama, *a: asli('p_cbrkyj', *a); C.gambar = gambar  # the saving of tools/cbr.py under this bike's name, with this bike's picture
    try: C.simpan()
    finally: kd.save = asli
    KN = ('knalpot', 'ujung_knalpot', 'gantungan_knalpot', 'tameng_knalpot')
    if '--potong' in sys.argv: S = [p for p in out if p['name'] in KN]; O = np.vstack([p['V'] for p in out if p['name'] not in KN]); print('potong kyj:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])
    if '--miring' in sys.argv:
        for a, nm, x, y, z in sorted((np.arctan2(v[1], abs(v[0])), p['name'], *v) for p in out if p['roda'] is None and not p['name'].startswith('roda') for v in [p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))]])[:8]: print(f'  {a:.3f} rad {nm:18s} x {x:.3f} y {y:.3f} z {z:.3f}')

if __name__ == '__main__':
    m = Motor('naked'); C.roda(); C.garpu(); hidung(); fairing(); perut(); kokpit(m); tangki(m); jok(); ekor(); i0 = len(out); C.rangka(m)
    for p in out[i0:]:  # frame and foot hangers sit closer in than on the later model
        if p['name'] in ('rangka', 'pijakan', 'pijakan_belakang', 'baut') : p['V'] = p['V'] * [.92, 1, 1]
    i0 = len(out); C.mesin(); knalpot()
    for p in out[i0:]:
        if p['name'] == 'dinding': p['V'] = p['V'] * [.72, 1, 1]
    simpan()
