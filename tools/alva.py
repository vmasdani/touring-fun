# Builds an electric maxi scooter of 2022 from Indonesia (jalan-desa/assets/models/p_alva.glb and .jpg) after the maker's own pictures. Needs nothing outside the repository.
#
#   python -P tools/alva.py  and then  python -P tools/cat_motor.py alva        (--daftar, --miring, --licin, --polos)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved: grips, switches, brake fluid cups and levers (tools/srgt_donor.npz).
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the blocks of tools/xsr.py, srgt.py, xmax.py, omo.py and wing.py. The corners of the
# panels were solved from the maker's turntable set of eight pictures (cameras fitted together, axles at z = +-0.685, errors of 1 to 5 px, 0.6 px a millimetre); s2() places a point by
# its pixel in the picture from the left (1.5 times enlarged, cut at 70, 130) and its distance from the middle. No maker's name, badge or lettering is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as S1, wing as W, omo as O
from PIL import Image
from srgt import balok, RATA
from xmax import lipat  # folds of less than `lembut` degrees are shaded as one curve
from wing import licin, NORMAL
from zx6r import jala
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram
from omo import PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ABU, ALU, BAJA, HITAM, MERAH, AMBER, NYALA, KACA, BENING
_isi = X._isi

AD, AB = np.array([.259, .685]), np.array([.266, -.685])  # axles: y, z
CAT = (.016, .400, .720, .3, .22)  # the paint: turquoise blue. Nothing else has this pair of roughness and metalness
PELEK, SATIN, OREN, ASAP = (.014, .014, .015, .42, .1), (.36, .36, .37, .34, .70), (.75, .11, .01, .5, 0), (.030, .026, .028, .12, 0)
S1.PELEK = O.PELEK = PELEK; O.CAT, O.AD, O.AB, O.SKALA, O.ZP, O.YP = CAT, AD, AB, 452, -.86, 1.035  # read by aus() and gambar() of omo.py: the wheels, the paint and its chart in the picture
O.S1.AD, O.S1.AB = AD, AB

# ---------- the camera of the picture from the left ----------
KAM = (4.0135, .7446, -.0472, -1.5673, -.0167, -.0183, 2363.471)
def s2(a, b, x):
    X_, Y_, Z_, y, q, r, f = KAM; o = np.array([X_, Y_, Z_]); d = np.array([np.sin(y) * np.cos(q), np.sin(q), np.cos(y) * np.cos(q)]); e = np.cross(d, [0, 1, 0]); e /= np.linalg.norm(e); u = np.cross(e, d); e, u = e * np.cos(r) + u * np.sin(r), u * np.cos(r) - e * np.sin(r)
    v = d + e * (70 + a / 1.5 - 677) / f - u * (130 + b / 1.5 - 544) / f; return o + v * (x - X_) / v[0]
def T(**k): return {n: s2(v[1], v[2], v[3]) if v[0] == 's' else np.array(v, float) for n, v in k.items()}  # (x, y, z) in metres or ('s', pixel, pixel, x)
unit = lambda v: np.array(v, float) / np.linalg.norm(v)

# corners that several panels share
P0 = T(n=(0, .656, .755), n0=(0, .668, .752), hA=(.029, .666, .748), hB=(.145, .789, .636), hX=(.1425, .857, .602), hC2=(.137, .917, .560), hC=(.134, .970, .510), hD=(.157, 1.018, .413), hE=(.236, .989, .325), v1=(.250, .874, .465), v2=(.252, .915, .311), v3=(.243, .976, .318), v4=(.245, .932, .442),
       c1=(.245, .850, .367), K=(.237, .799, .418), K2=(.264, .622, .331), a=(.052, .712, .690), c=(.179, .775, .574), d=(.203, .775, .470), hb=(.151, .664, .615), u1=(.194, .661, .528), u2=(.213, .648, .482), u3=(.264, .561, .397), I1=(.180, .622, .581), I2=(.206, .521, .500), I3=(.200, .616, .530), I4=(.226, .560, .500),
       f1=(.193, .480, .500), sm=(.169, .300, .393), r0=(.279, .553, .392), r1=(.272, .484, .429), r2=(.271, .318, .301), r3=(.252, .267, .187), m1=(.243, .270, .290), BF=(.143, .174, .428), b1=(.150, .165, .273), b2=(.175, .187, -.137), b3=(.207, .227, -.219), b4=(.227, .302, -.284), FE=(.254, .390, -.361),
       S1=(.149, .411, .332), S2=(.134, .382, .304), q1=(.187, .555, -.187), q2=(.177, .539, -.106), B1=(.202, .507, -.328), B2=(.184, .548, -.489), q3=(.176, .624, -.577), TL=(.146, .670, -.692), TT=(.133, .799, -.810), t1=(.168, .761, -.663), t2=(.160, .765, -.484), t3=(.150, .690, -.236), t4=(.126, .587, .001), k1=(.230, .574, -.307), k2=(.187, .714, -.706), k3=(.222, .702, -.571),
       d0=(.200, .977, .278), dm=(.105, .950, .214), dc=(0, .925, .200), db=(0, .782, .294), bm=(.085, .787, .325), bk=(.185, .806, .390), T1=(.172, .678, .346), T15=(.118, .628, .252), T2=(.066, .572, .163), wS=(.196, .520, .372))
P0.update(T(Ka=('s', 545, 625, .256), Kb=('s', 562, 660, .263), Kc=('s', 555, 712, .268), ra=('s', 486, 791, .278), rb=('s', 477, 838, .271), rc=('s', 522, 893, .272), rd=('s', 650, 999, .263), i0=('s', 545, 865, .226), i1=('s', 636, 966, .208), i2=('s', 700, 980, .205), i3=(.215, .363, -.110), pl=(.226, .412, -.183), pr=('s', 1165, 806, .214), pe=(.250, .420, -.350)))
bagi = lambda *k: {n: P0[n] for q in k for n in q.split()}

def bangun(): roda(); kap(); dalam(); lampu(); layar(); kemudi(); spatbor(); garpu(); lantai(); jok(); ekor(); lengan(); perut()

# ---------- wheels: eight single spokes; the motor drum lies in the rear one ----------
def roda():
    def satu(ax, R, w, rw, nama, sudut, xs):
        i0 = len(out); y, z = ax; asli = S1.kulit; asli_putar = S1.putar
        S1.kulit = lambda *a, **k: None; S1.roda(ax, R, .187, w, rw, nama, 90); S1.kulit = asli  # tyre, rim and hub of srgt.py without its forked spokes
        ti = lambda q, r, x: np.array([x, y + r * np.sin(q), z + r * np.cos(q)])
        for i in range(8):
            q = np.radians(sudut + 45 * i); L = [(.030, 0, .020, .020), (.080, 5, .0170, .016), (.130, 10, .0155, .013), (.158, 12.5, .0180, .012), (.173, 14, .0270, .011)]; G = []
            for r, g, b, c in L: a = q + np.radians(g); m = ti(a, r, xs); t = np.array([0, np.cos(a), -np.sin(a)]); G.append([m + t * u * b + np.array([v * c, 0, 0]) for u, v in ((1, .3), (.55, 1), (-.55, 1), (-1, .3), (-1, -.3), (-.55, -1), (.55, -1), (1, -.3))])
            kulit(G, PELEK, nama)
        return i0
    i0 = satu(AD, .259, .046, .036, 'roda_depan', 96, 0)
    cakram(AD, .057, .112, .074, .0045, 36); putar((.034, *AD), (1, 0, 0), [(0, .044), (.016, .042), (.021, .038), (.021, .030), (.030, .026), (.030, 1e-9)], PELEK, 20, 'roda_depan')
    for i in range(5): q = np.radians(20 + 72 * i); c = np.array([.055, AD[0] + .070 * np.sin(q), AD[1] + .070 * np.cos(q)]); putar(c, (1, 0, 0), [(-.010, .011), (.004, .010), (.005, .0065), (.009, .006), (.009, 1e-9)], SATIN, 8, 'roda_depan')
    pipa([(-.030, y0, z0, .003) for y0, z0 in ((AD[0] + .150, AD[1] - .020), (AD[0] + .172, AD[1] - .022))], ALU, 5, 'roda_depan')
    for p in out[i0:]: p['roda'] = AD
    i0 = satu(AB, .266, .056, .044, 'roda_belakang', 92, -.052)
    # drum of the hub motor: ribbed rim, cover with screws, cap and four large bolts on the right; the ring of the brake disc on the left
    putar((-.040, *AB), (1, 0, 0), [(0, 1e-9), (0, .118), (.004, .124), (.010, .128), (.010, .138), (.016, .141), (.022, .138), (.024, .130), (.066, .130), (.070, .141), (.078, .141), (.082, .134), (.086, .118), (.090, .092), (.092, 1e-9)], MESIN, 40, 'motor')
    for s, x in ((-1, -.046), (1, .040)): baut([(x, AB[0] + .134 * np.sin(q), AB[1] + .134 * np.cos(q)) for q in np.arange(9) * 2 * np.pi / 9 + .3], .0045, ALU)
    putar((-.064, *AB), (-1, 0, 0), [(-.02, .062), (.004, .060), (.007, .055), (.007, .032), (.005, .030), (.008, .027), (.010, .022), (.010, 1e-9)], PELEK, 24, 'roda_belakang')
    for i in range(4): q = np.radians(68 + 90 * i); c = np.array([-.071, AB[0] + .047 * np.sin(q), AB[1] + .047 * np.cos(q)]); putar(c, (-1, 0, 0), [(0, .0125), (.003, .0125), (.003, .0098), (.010, .0095), (.011, .006), (.016, .0055), (.016, 1e-9)], BAJA, 8, 'roda_belakang')
    cakram(AB, .066, .110, .072, .0045, 36)
    for p in out[i0:]: p['roda'] = AB

# ---------- the painted skin: hood, leg shield, belly, tail ----------
def kap():
    licin(bagi('n n0 hA hB hX hC2 hC hD hE v1 v2 v3 v4 c1 K Ka Kb K2 a c d hb u1 u2 u3'), ['n n0 hA', 'n hA a', 'n a hb', 'hA hB c a', 'a c u1 hb', 'c d u2 u1', 'hB hX hC2 v1', 'hC2 hC v4 v1', 'hC hD hE v3 v4', 'hB v1 c1', 'v1 v2 c1', 'hB c1 d c', 'c1 K d', 'K Ka Kb K2 u2 d', 'u2 K2 u3'], CAT, (0, .72, .35), utuh=True, tekuk='hA-a', lembut=50, h=.05, nama='kap')
    licin(bagi('hb u1 u2 u3 K2 Kc ra rb rc rd r0 r1 r2 r3 m1 sm f1 I1 I2 I3 I4'), ['hb u1 I3 I1', 'u1 u2 I4 I3', 'u2 u3 r0 I4', 'u3 K2 Kc r0', 'I4 r0 ra r1 rb f1 I2', 'f1 rb rc r2 m1 sm', 'r2 rd r3 m1'], CAT, (0, .45, .20), lembut=55, h=.05, nama='tameng')
    P = bagi('sm m1 r3 FE b4 b3 b2 b1 BF'); P.update(T(e1=('s', 790, 1035, .200), e2=('s', 1010, 985, .222)))
    licin(P, ['BF sm m1 b1', 'm1 r3 e1 b1', 'b1 e1 b2', 'e1 e2 b3 b2', 'r3 FE e2 e1', 'e2 FE b4 b3'], CAT, (0, .32, -.02), lembut=50, h=.05, nama='perut')
    licin(bagi('S1 S2 q1 q2 q3 B1 B2 TL TT t1 t2 t3 t4 k1 k2 k3'), ['S1 S2 q2 t4', 'q2 q1 t3 t4', 'q1 B1 k1', 'q1 k1 t3', 'k1 k3 t2 t3', 'k3 k2 t1 t2', 'k2 TT t1', 'k1 B1 B2 k3', 'k3 B2 q3 k2', 'k2 q3 TL TT'], CAT, (0, .62, -.35), tekuk='k1-k3-k2', lembut=60, h=.05, nama='badan')
    # grilles in the shoulders: a sunk dark plate with slats
    P = bagi('v1 v2 v3 v4'); n = unit(np.cross(P['v3'] - P['v1'], P['v2'] - P['v4'])); n *= np.sign(n[0]); m = sum(P.values()) / 4
    D = {k + 'd': v + (m - v) * .10 - n * .010 for k, v in P.items()}; lipat({**P, **D}, ['v1d v2d v3d v4d', 'v1 v2 v2d v1d', 'v2 v3 v3d v2d', 'v3 v4 v4d v3d', 'v4 v1 v1d v4d'], PLASTIK, (0, .85, .35), b=.001, lapis=False, lembut=0, nama='kisi')
    for i in range(7): t = (i + .7) / 7.4; f = lambda a, b, k=0: D[a] * (1 - t) + D[b] * t + n * k; p, q = f('v1d', 'v4d'), f('v2d', 'v3d'); w = unit(np.cross(q - p, n)) * .0028; lipat(dict(a=p + w, b=q + w, c=q - w + n * .005, d=p - w + n * .005), ['a b c d'], RANGKA, (0, .85, .3), b=.0006, lapis=False, lembut=0, nama='kisi')
    # indicators in the leg shield, smoked
    P = bagi('I1 I2 I3 I4'); m = sum(P.values()) / 4; n = unit(np.cross(P['I3'] - P['I2'], P['I4'] - P['I1'])); n *= np.sign(n[2]); lipat({k: v + (m - v) * .03 - n * .003 for k, v in P.items()}, ['I1 I3 I4 I2'], KACA, (0, .57, .2), b=.002, tebal=.004, nama='sein'); g = lambda u, v, k: ((P['I1'] * (1 - u) + P['I3'] * u) * (1 - v) + (P['I2'] * (1 - u) + P['I4'] * u) * v) - n * .003 + n * k
    lipat(dict(a=g(.22, .10, .0012), b=g(.72, .10, .0012), c=g(.72, .82, .0012), d=g(.36, .82, .0012)), ['a b c d'], (.13, .085, .055, .2, 0), (0, .57, .2), b=.001, lapis=False, nama='sein')
    # four openings under the crease of the tail panel, two slits in the strip over the floor
    J = lambda a, b, x: s2(a, b, x)
    xs = lambda a: .1885 + (a - 1005) / 160 * .049
    for a0, a1, b0, b1 in ((1005, 1048, 717, 702), (1053, 1096, 713, 699.5), (1101, 1140, 710.5, 698), (1145, 1166, 711.5, 697.5)): lipat(dict(a=J(a0, b0, xs(a0) + .004), b=J(a0 + 14, b1, xs(a0 + 14) + .004), c=J(a1, b1, xs(a1) + .004), d=J(a1 - 12, b0, xs(a1 - 12) + .004)), ['a b c d'], HITAM, (0, .57, -.2), b=.0008, tebal=.003, lembut=0, nama='celah')
    lipat(T(a=('s', 738, 840, .1525), b=('s', 762, 811, .1525), c=('s', 770, 809, .1535), d=('s', 746, 840, .1535)), ['a b c d'], HITAM, (0, .45, .1), b=.0006, tebal=.003, lembut=0, nama='celah'); lipat(T(a=('s', 809, 812, .1575), b=('s', 834, 783, .1580), c=('s', 842, 780, .1585), d=('s', 817, 812, .1580)), ['a b c d'], HITAM, (0, .45, .1), b=.0006, tebal=.003, lembut=0, nama='celah')

# ---------- behind the leg shield: dash, knee room, tunnel ----------
def dalam():
    licin(bagi('hE v3 v2 c1 K d0 dm dc db bm bk'), ['v3 v2 d0', 'v2 c1 K bk d0', 'd0 bk bm dm', 'dm bm db dc'], CAT, (0, .85, .50), utuh=True, tekuk='d0-bk', lembut=45, h=.05, nama='dasbor')
    B = bagi('d0 dm dc hE v3 hD'); B.update(T(e1=(.150, .990, .330), e0=(0, .975, .330), g1=(.125, .995, .440), g0=(0, 1.000, .440), sc=(.120, .960, .520), s0=(0, .960, .560)))
    lipat(B, ['v3 d0 e1 hE', 'd0 dm dc e0 e1', 'hE e1 hD', 'hD e1 g1', 'e1 e0 g0 g1', 'g1 g0 s0 sc', 'hD g1 sc'], KASAR, (0, .80, .38), utuh=True, b=.003, lembut=40, nama='lekuk')
    # stem: a stepped round cover, tilted back, with the clamps of the bar on it
    n = unit((0, .905, -.425)); c = np.array([0, .938, .232]); putar(c, n, [(-.012, .070), (-.004, .072), (.004, .070), (.006, .064), (.014, .062), (.017, .056), (.020, .040), (.024, .036), (.024, 1e-9)], SATIN, 28, 'poros'); putar(c + n * .024, n, [(0, .020), (.004, .019), (.005, .012), (.002, .011), (.002, 1e-9)], RANGKA, 14, 'poros')
    # lid of the glove box on the left, its groove; the key block on the right
    def bid(u, v, s, d):  # a place on the dash: u from the middle outwards, v from below
        a, b, e, g = (P0[k] for k in ('bm', 'bk', 'd0', 'dm')); p = (a * (1 - u) + b * u) * (1 - v) + (g * (1 - u) + e * u) * v; m = unit(np.cross(b - a, g - a)); m *= -np.sign(m[2]); return (p + m * d) * [s, 1, 1]
    LG = [(.05, .16), (.12, .05), (.62, .05), (.74, .17), (.78, .72), (.70, .84), (.20, .84), (.09, .74)]
    kulit([[bid(u, v, 1, .003) for u, v in LG], [bid(u, v, 1, .010) for u, v in LG], [bid(.42 + (u - .42) * .965, .45 + (v - .45) * .965, 1, .0125) for u, v in LG]], CAT, 'laci')
    lipat({k: bid(u, v, 1, .0135) for k, u, v in (('a', .30, .74), ('b', .56, .74), ('c', .54, .69), ('d', .32, .69))}, ['a b c d'], PLASTIK, (0, .85, .5), b=.001, sisi=(1,), lembut=0, nama='laci')
    for k, du, d, mt in ((0, 0, .011, PLASTIK), (1, .05, .0125, KASAR)): lipat({n_: bid(u, v, -1, d) for n_, u, v in (('a', .16 + du, .26 + du), ('b', .60 - du, .20 + du), ('c', .60 - du, .74 - du), ('d', .16 + du, .70 - du))}, ['a b c d'], mt, (0, .85, .5), b=.002, tebal=.010, sisi=(1,), lembut=0, nama='kunci')
    m = unit(bid(.4, .5, -1, 1) - bid(.4, .5, -1, 0)); putar(bid(.48, .50, -1, .012), m, [(0, .0165), (.004, .0155), (.005, .009), (.003, .0085), (.003, 1e-9)], ALU, 16, 'kunci'); kotak(bid(.26, .50, -1, .0135), (.022, .030, .006), -20, KILAP, .002, 'kunci')
    # knee room and tunnel
    N = bagi('K Ka Kb Kc ra rb K2 r0 r1 bk bm db T1 T15 T2 wS S1 S2 t4 i0 i1'); N.update(T(m1=('s', 603, 577, 0), m2=('s', 607, 607, 0), m3=('s', 690, 670, 0), m4=('s', 740, 700, 0), m5=('s', 790, 703, 0), m6=('s', 866, 684, 0), e1=(.100, .720, .330), g5=('s', 800, 713, .060), g6=('s', 880, 688, .078), g7=('s', 1000, 640, .085), m7=(0, .625, -.10)))
    licin(N, ['K Ka Kb K2 T1 bk', 'K2 Kc r0 wS T1', 'r0 ra r1 rb i0 wS', 'bk T1 e1 bm', 'bm e1 m1 db', 'e1 T1 T15 m2 m1', 'T15 T2 m4 m3 m2', 'T2 g5 m5 m4', 'g5 g6 m6 m5', 'g6 g7 m7 m6'], PLASTIK, (0, .60, .62), utuh=True, lembut=50, h=.055, nama='lutut')
    N['S1x'] = N['S1'] - [.004, 0, 0]
    licin(N, ['T1 wS S1x T15', 'T15 S1x t4 g5 T2', 'g5 t4 g6'], PLASTIK, (0, .45, .15), lembut=50, h=.055, nama='terowongan')
    lipat({**bagi('t3 t4'), 'g6': N['g6'], 'g7': N['g7'], 'h': np.array((.120, .640, -.236))}, ['t4 t3 h g7 g6'], PLASTIK, (0, .45, 0), lembut=0, b=.002, nama='terowongan')
    # the ribbed pad on the tunnel: ribs from the middle outwards and back
    jl = lambda L, z: np.array([np.interp(-z, [-q[2] for q in L], [q[i] for q in L]) for i in range(3)]); TP, TM = [N[k] for k in ('T1', 'T15', 'T2')], [N[k] for k in ('m1', 'm2', 'm3', 'm4')]
    for s in (1, -1):
        for i in range(17):
            z = .318 - .0095 * i; a, b = jl(TM, z), jl(TP, z - .030)
            if z - .030 < TP[-1][2] + .004: break
            a, b = a * .94 + b * .06, a * .06 + b * .94; pipa([(*(q * [s, 1, 1] + [0, .0035 * t + .001, 0]), .0022) for q, t in ((a, .6), (a * .6 + b * .4, 1), (b, .4))], KARET, 4, 'karet_kaki')
        pipa([(*(N[k] * [s, 1, 1] + [s * .001, .001, 0]), .0016) for k in ('T2', 'T15')] , HITAM, 4, 'alur')
        baut([tuple(s2(717, 733, .098) * [s, 1, 1])], .005, RANGKA); a, b = s2(715, 720, .072) * [s, 1, 1], s2(632, 846, .150) * [s, 1, 1]; pipa([(*a, .0015), (*b, .0015)], HITAM, 4, 'alur')

# ---------- floor: the boards slope outwards, a lid over the battery side, folding pegs behind ----------
def lantai():
    P = bagi('S1 S2 q1 q2 B1 i0 i1 i2 i3 pl pr wS r1 rb rc rd r2 r3 FE pe'); P.update(T(l1=('s', 660, 880, .176), l2=('s', 960, 790, .196), l3=('s', 1050, 765, .204), l4=('s', 1100, 778, .210)))
    licin(P, ['S2 S1 wS i0 i1', 'S2 i1 i2 l1', 'S2 l1 l2 q2', 'q2 l2 l3 q1', 'q1 l3 l4 B1', 'l1 i2 i3 l2', 'l2 i3 pl l4 l3', 'l4 pl pr B1'], PLASTIK, (0, .45, .05), lembut=36, h=.055, nama='sisi_lantai')
    licin(P, ['rb rc r2 i1 i0', 'r2 rd r3 i2 i1', 'r3 FE pe pl i3 i2'], KASAR, (.1, .10, .05), lembut=60, h=.06, nama='pijakan')
    def jalur(v):  # a line along the board, v from the outer edge
        A = [P['r1'], P['r2'], P['r3'], P['r3'] * .5 + P['FE'] * .5, P['r3'] * .12 + P['FE'] * .88]; B = [P['i0'], P['i1'], P['i2'], P['i3'], P['pl']]; Q = kurva([a * (1 - v) + b * v for a, b in zip(A, B)], 4); return Q[2:-1]
    for s in (1, -1):
        for v in (.16, .31, .46, .61, .76): pipa([(*(p * [s, 1, 1] + [0, .0022, 0]), .0032) for p in jalur(v)], KARET, 4, 'karet_kaki')
        # peg in its pocket
        balok([(.232, .432, -.205, .016, .010), (.250, .436, -.260, .017, .011), (.258, .438, -.335, .015, .011)], KILAP, 'pijakan_belakang', (s,)); balok([(.236, .4435, -.215, .010, .003), (.258, .449, -.330, .010, .003)], KARET, 'pijakan_belakang', (s,)); putar((s * .230, .432, -.200), (0, 1, 0), [(-.014, .009), (.014, .009), (.016, .006), (.016, 1e-9)], BAJA, 8, 'baut')
    lipat(T(a=('s', 1187, 778, .196), b=('s', 1165, 806, .208), c=('s', 1100, 845, .205), d=('s', 1125, 900, .190), e=('s', 1215, 880, .190), f=('s', 1215, 790, .170)), ['a b c d e f'], HITAM, (0, .45, -.3), b=.002, lembut=0, nama='rongga')

# ---------- lamps ----------
def lampu():
    A = T(o0=(0, .668, .752), hA=(.029, .666, .748), hB=(.145, .789, .636), hX=(.1425, .857, .602), Lf=(.104, .862, .612), Le=(.092, .912, .572), L0=(0, .905, .612))
    m = np.array([0, .800, .600]); D = {k + 'd': v + (m - v) * [.16, .10, 0] - np.array([0, .012, .045]) for k, v in A.items()}
    D['L0d'] = np.array([0, .895, .550]); D['o0d'] = np.array([0, .690, .672]); D['hAd'] = np.array([.024, .690, .670])
    V = {**A, **D}; urut = ['o0', 'hA', 'hB', 'hX', 'Lf', 'Le', 'L0']
    # one black bowl: its wall from the rim down, then the floor
    for a, b in zip(urut, urut[1:]): jala([[V[a], V[b]], [V[a + 'd'], V[b + 'd']]], KILAP, 'mangkuk', np.cross(V[b] - V[a], V[a + 'd'] - V[a]) * np.sign(np.cross(V[b] - V[a], V[a + 'd'] - V[a]) @ (np.array([0, .79, .66]) - (V[a] + V[b]) / 2)))
    jala([[V['L0d'], V['Led'], V['Lfd'], V['hXd']], [V['o0d'], V['hAd'], V['hAd'] * .5 + V['hBd'] * .5, V['hBd']]], HITAM, 'mangkuk', (0, .2, 1))
    for a, b in zip(urut[:4], urut[1:4]):
        for s in (1, -1): pipa([(*(V[k] * [s, 1, 1] - [s * .001, 0, .002]), .0040) for k in (a, b)], KILAP, 5, 'bingkai')
    # the line of light: a U of clear plastic, white inside
    G = [np.array(p) for p in ((.108, .858, .597), (.1330, .848, .594), (.1355, .796, .622), (.0420, .682, .727), (0, .680, .731))]; I = [np.array(p) for p in ((.108, .842, .593), (.1175, .835, .592), (.1185, .802, .612), (.0360, .704, .712), (0, .702, .715))]
    for s in (1, -1):
        for g, h, a, b, d in ((G, I, .0, 1., 0), (G, I, .30, .74, .0016)):
            w = np.array([0, .25, 1]) / 1.03; R = [[(p * (1 - t) + q * t + w * d) * [s, 1, 1] for t in (a, b)] for p, q in zip(g, h)]; lama = len(out); jala(R, (.42, .44, .47, .10, .2) if d == 0 else NYALA, 'garis_lampu', (0, .3, 1), cermin=False)
        jala([[p * [s, 1, 1] for p in I], [p * [s, 1, 1] - np.array([0, 0, .020]) for p in I]], KILAP, 'garis_lampu', (0, .6, .8), cermin=False)
    # middle housing: narrows downwards, two lenses above, the high beam's bowl below
    rr = lambda y, z, w, h: [np.array([x * w, y + b * h, z]) for x, b in ((-1, 0), (-.8, .8), (0, 1), (.8, .8), (1, 0), (.8, -.8), (0, -1), (-.8, -.8))]
    S = [(.893, .578, .066), (.868, .604, .069), (.820, .626, .066), (.770, .646, .054), (.728, .672, .036)]
    jala([[np.array([x * w, y, z - .030 * abs(x) ** 2.4]) for x in (0, .35, .7, .92, 1)] + [np.array([w * 1.02, y - .004, z - .060])] for y, z, w in S[:2] + [(.817, .628, .064)]], PLASTIK, 'rumah_lampu', (0, .2, 1)); a = S[-1]; jala([[np.array([x * a[2], a[0], a[1] - .030 * abs(x) ** 2.4]) for x in (0, .35, .7, .92, 1)], [np.array([x * a[2] * .8, a[0] - .012, a[1] - .035]) for x in (0, .35, .7, .92, 1)]], PLASTIK, 'rumah_lampu', (0, -.5, 1))
    def lensa(x0, y, z, w, h, tilt, mt, dl): t = np.radians(tilt); u, v = np.array([0, np.cos(t), -np.sin(t)]), np.array([0, np.sin(t), np.cos(t)]); c = np.array([x0, y, z]); E = lambda k, d: [c + np.array([a * w * k, 0, 0]) + u * b * h * k + v * d for a, b in ((-1, -.6), (-.85, -1), (.85, -1), (1, -.6), (1, .6), (.85, 1), (-.85, 1), (-1, .6))]; kulit([E(1.10, -.004), E(1.14, .003), E(1.0, .004), E(.96, dl)], mt[0], 'lensa'); kulit([E(.93, dl), E(.90, dl + .004), E(.55, dl + .009)], mt[1], 'lensa')
    TERANG = (.62, .65, .70, .14, .55)
    lensa(0, .857, .6125, .026, .013, 25, (ABU, NYALA), .000); [lensa(s * .046, .856, .6065, .013, .012, 25, (ABU, TERANG), .000) for s in (1, -1)]
    for y, z, w in ((.832, .622, .058), (.823, .626, .057)): jala([[(x * w, y, z - .030 * abs(x) ** 2.4 + .003) for x in np.linspace(0, 1, 5)], [(x * w, y - .005, z - .030 * abs(x) ** 2.4 + .005) for x in np.linspace(0, 1, 5)]], TERANG, 'rumah_lampu', (0, .2, 1))
    # the tall bowl of the high beam: ribbed, hollow, bright
    k = 8; B = [(.812, .6315, .046), (.790, .641, .044), (.760, .654, .037), (.733, .668, .027), (.722, .674, .020)]; G = []
    for j, (y, z, w) in enumerate(B): dl = (.008, .024, .026, .018, .004)[j]; G.append([np.array([w * i / k, y, z - .024 * (i / k) ** 2.4 + .0025 - dl * (1 - (i / k) ** 2) + (.0022 if i % 2 else 0)]) for i in range(k + 1)])
    jala([[q[-1], q[-1] + [.007, -.001, .001], q[-1] + [.012, -.004, -.045]] for q in G], PLASTIK, 'mangkuk_lampu', (.6, 0, 1)); jala(G, TERANG, 'mangkuk_lampu', (0, .2, 1)); jala([G[0], [q + np.array([0, .004, .012]) * [1, 1, 1 - i / k] for i, q in enumerate(G[0])]], KILAP, 'mangkuk_lampu', (0, -.5, 1)); lensa(0, .764, .628, .013, .016, 22, (ALU, NYALA), .002)
    # grey cheeks between lamp, screen and hood
    C = bagi('hC hC2 hX'); C.update(T(Lf=A['Lf'], Le=A['Le'], L0=A['L0'], s2=(.092, .945, .560), s1=(.134, .978, .490), s0=(0, .925, .600), h2=(.150, 1.012, .408))); C['hD'] = P0['hD']
    lipat(C, ['hX hC2 s2 Le Lf', 'hC2 hC s1 s2', 'hC hD h2 s1', 'Le s2 s0 L0'], (.026, .026, .028, .50, .2), (0, .85, .40), utuh=True, b=.002, lembut=50, nama='pipi')
    kotak((0, .860, .43), (.22, .15, .20), 0, HITAM, .02, 'rongga'); kotak((0, .76, .52), (.17, .12, .16), 0, HITAM, .02, 'rongga')

# ---------- screen: dark glossy sheet with a raised middle; the display behind it ----------
def layar():
    P = T(b0=(0, .918, .641), b1=(.050, .924, .622), b2=(.096, .944, .581), b3=(.136, .979, .511), w=(.156, 1.025, .408), n=(.108, 1.112, .379), t2=(.095, 1.156, .361), t3=(.087, 1.177, .352), t1=(.066, 1.189, .347), t0=(0, 1.190, .346), g3=(.045, .979, .606), g2=(.077, 1.008, .575), g1=(.090, 1.084, .490), c2=(0, 1.004, .600), c1=(0, 1.088, .500), g0=(.070, 1.128, .418), c0=(0, 1.130, .416))
    licin(P, ['b0 b1 g3 c2', 'b1 b2 b3 g2 g3', 'b3 w g1 g2', 'c2 g3 g2 g1 c1', 'c1 g1 g0 c0', 'g1 w n g0', 'c0 g0 n t2 t3 t1 t0'], KILAP, (0, .95, .35), utuh=True, tekuk='g3-g2-g1', lembut=60, h=.05, tebal=.004, belakang=KILAP, nama='kaca')
    f = lambda a, b, t, d=0: P[a] * (1 - t) + P[b] * t + unit((0, .62, .78)) * d
    for s in (1, -1):
        balok([(*f('g1', 'g2', t, .004), .0045, .0055) for t in (-.02, .3, .65, .97)], PLASTIK, 'rusuk', (s,)); balok([(*f('g2', 'g3', t, .004), .0045, .0050) for t in (.05, .55, 1.02)], PLASTIK, 'rusuk', (s,))
        for p in ((.076, 1.0745, .519), (.061, 1.0085, .597)): putar(np.array(p) * [s, 1, 1] + unit((0, .62, .78)) * .002, (0, .62, .78), [(0, .0085), (.003, .008), (.004, .005), (.0025, .004), (.0025, 1e-9)], ALU, 10, 'baut')
        balok([(.056, 1.012, .604, .008, .006), (.056, 1.030, .607, .008, .006), (.054, 1.046, .598, .009, .007)], KILAP, 'penjepit', (s,))
    kotak((0, 1.013, .606), (.128, .014, .010), -38, KILAP, .002, 'penjepit')
    # display: a flat panel under a small hood
    a, b = np.array([0, 1.026, .424]), np.array([0, 1.082, .456]); v = unit(b - a); n = np.cross([1., 0, 0], v); n *= -np.sign(n[2]); o = (a + b) / 2; h, w = np.linalg.norm(b - a) / 2, .074; Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d
    R = lambda sx, sy, d: [Q(p, q, d) for p, q in ((-w * sx, -h * sy + .007), (-w * sx, h * sy - .007), (-w * sx + .007, h * sy), (w * sx - .007, h * sy), (w * sx, h * sy - .007), (w * sx, -h * sy + .007), (w * sx - .007, -h * sy), (-w * sx + .007, -h * sy))]
    kulit([R(.7, .7, -.030), R(1.10, 1.14, -.016), R(1.12, 1.16, 0), R(1.04, 1.06, .002), R(1.0, 1.0, -.001)], PLASTIK, 'jam')
    lipat({k: np.array(p) for k, p in dict(a=(.112, 1.045, .418), b=(.100, 1.098, .448), b0=(0, 1.108, .452), c=(.096, 1.090, .478), c0=(0, 1.100, .490), d=(.128, 1.020, .470), e=(.118, .985, .398), e0=(0, .990, .392), f=(.086, 1.020, .408), f0=(0, 1.022, .404)).items()}, ['a b c d', 'b b0 c0 c', 'e f f0 e0', 'e a f', 'a d e'], KASAR, (0, 1.02, .50), utuh=True, b=.003, lembut=40, nama='kerudung')
    def gores(L, mt, d):
        V = [Q(x, y, d) for x0, y0, x1, y1 in L for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; p = _isi('jam', V, [[4 * i + a for a in q] for i in range(len(L)) for q in ((0, 1, 2), (0, 2, 3))], mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    e = lambda *c: (*c, .6, 0); W_, H_ = w * .985, h * .97; gores([(-W_, -H_, W_, H_)], e(.010, .014, .022), .0005); gores([(-W_, -H_, W_, -H_ * .72), (-W_, H_ * .74, W_, H_)], e(.020, .045, .075), .0008); TR = e(.80, .84, .88); k = .0024
    dig = lambda x0, y0, g, S: [(x0 + a * g - (k / 2 if a == c else 0), y0 + b * g - (k / 2 if b == d else 0), x0 + c * g + (k / 2 if a == c else 0), y0 + d * g + (k / 2 if b == d else 0)) for a, b, c, d in S]
    gores(dig(-.017, -.013, .013, [(1, 0, 1, 2)]) + dig(.004, -.013, .013, [(0, 0, 1, 0), (0, 1, 1, 1), (0, 2, 1, 2), (0, 0, 0, 2), (1, 0, 1, 2)]), TR, .0012)
    gores([(-.066, y, -.036, y + .0022) for y in (.012, .004)] + [(.040, y, .064, y + .0022) for y in (.012, .004)] + [(-.012, -.0195, .020, -.0175), (-.064, .0245, -.050, .0265), (.050, .0245, .064, .0265)], e(.45, .50, .55), .0012); gores([(-.066, -.012 + .0052 * i, -.058 + .0036 * i, -.0088 + .0052 * i) for i in range(3)], e(.05, .45, .60), .0012); gores([(.040 + .0052 * i, -.011, .0438 + .0052 * i, -.001) for i in range(5)], e(.06, .62, .20), .0012)

# ---------- handlebar: a bare tube, X-ADV switches and grips, mirrors ----------
def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DX, DY, DZ = .100, -.141, (-.108, -.116)
    for i, k in enumerate(d['k0']):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = P + [-s * DX, DY, DZ[0] if s > 0 else DZ[1]]; q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    g = lambda x: np.array([x, 1.064, .1045 + (.313 - x) * .455])  # the middle of the grip
    Q = kurva([(0, .984, .246), (.034, .984, .246), (.058, .990, .243), (.082, 1.018, .226), (.108, 1.052, .200), (.128, 1.065, .188), g(.165), g(.230)], 3)
    for s in (1, -1):
        pipa([(*(p * [s, 1, 1]), .0112) for p in Q], SATIN, 10, 'stang'); pipa([(*(g(x) * [s, 1, 1]), r) for x, r in ((.226, .0166), (.319, .0166))], KARET, 12, 'gagang'); putar(g(.313) * [s, 1, 1], (s, 0, -.455), [(0, .0172), (.024, .0172), (.031, .013), (.031, 1e-9)], KARET, 12, 'ujung_stang')
        for i in range(6): putar(g(.236 + .012 * i) * [s, 1, 1], (s, 0, -.455), [(0, .0166), (.001, .0178), (.005, .0178), (.006, .0166)], KARET, 10, 'gagang')
        n = unit((0, .905, -.425)); c = np.array([s * .036, .956, .240]); putar(c, n, [(0, .015), (.018, .013), (.018, 1e-9)], SATIN, 12, 'penjepit_stang'); kotak(c + n * .029, (.026, .030, .034), 25, SATIN, .004, 'penjepit_stang'); [putar(c + n * .043 + np.array([0, .42, .9]) * k, n, [(0, .0045), (.005, .0042), (.005, 1e-9)], BAJA, 6, 'baut') for k in (.010, -.010)]
        # mirror: a short upright stem, bent outwards, a six-cornered head
        b0 = np.array([.166, 1.088, .176]); L = [b0, b0 + [.002, .030, -.002], (.170, 1.148, .172), (.194, 1.178, .166), (.262, 1.212, .152)]
        pipa([(*(b0 * [s, 1, 1] + [0, y, 0]), r) for y, r in ((-.012, .012), (.016, .0115), (.020, .009), (.030, .007))], KARET, 10, 'spion'); selang([np.array(p) * [s, 1, 1] for p in L], .0055, RANGKA, 7, 3); pipa([(s * .246, 1.204, .155, .0068), (s * .284, 1.222, .147, .0105)], KARET, 8, 'spion')
        c = np.array([s * .338, 1.236, .136]); m = unit((-s * .20, .04, -1.)); e = unit(np.array([s, 0, 0]) - m * s * m[0]); v = np.cross(m, e); v *= np.sign(v[1]); B = bulat([(.068, .043, .010), (.046, -.004, .012), (.014, -.034, .014), (-.052, -.022, .012), (-.064, -.002, .010), (-.040, .024, .014)], .010, 3); Z = lambda k, dn, g_=0: [c + e * (a * k + g_) + v * b * k + m * dn for a, b in B]
        kulit([Z(.30, -.036, -.010), Z(.72, -.028, -.004), Z(.94, -.012), Z(1, -.002), Z(.985, .003)], PLASTIK, 'spion'); kulit([Z(.93, -.001), Z(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .140, 1.055, .222), (s * .100, 1.010, .270), (s * .070, .985, .300), (s * .050, .950, .330)], .0055, KARET, 5); selang([(s * .150, 1.045, .205), (s * .118, 1.000, .262), (s * .085, .975, .300), (s * .06, .95, .33)], .0042, KARET, 5)
    kotak((0, .991, .243), (.040, .012, .030), 25, SATIN, .003, 'penjepit_stang'); kotak((-.165, 1.098, .145), (.030, .012, .018), 25, (.60, .030, .015, .4, 0), .003, 'sakelar')

# ---------- front: mudguard, fork, brake ----------
def spatbor():
    P = T(f0=(0, .456, .868), f5=(.040, .462, .858), f4=(.086, .466, .687), f1=(.119, .426, .599), f2=(.127, .470, .519), f3=(.076, .562, .550), f7=(0, .556, .585), f8=(0, .545, .746), f6=(.054, .543, .757), f9=(.108, .524, .522), g0=(0, .515, .815), g1=(.052, .511, .815), g4=(.068, .470, .770), h3=(.068, .557, .650), h0=(0, .558, .660))
    licin(P, ['f0 f5 g1 g0', 'g0 g1 f6 f8', 'f5 g4 g1', 'g1 g4 f4 f6', 'f8 f6 h3 h0', 'h0 h3 f3 f7', 'f6 f4 f1 h3', 'h3 f1 f2 f9 f3'], CAT, (0, .40, .66), utuh=True, tekuk='', lembut=70, h=.04, pegas=9000, belakang=KASAR, nama='spatbor_depan')
def garpu():
    a = np.array([0, .259, .665]); d = unit((0, 1., -.462)); p = lambda t, x: a * [0, 1, 1] + [x, 0, 0] + d * t; y, z = AD
    for s in (1, -1):
        pipa([(*p(-.052, s * .086), .017), (*p(-.046, s * .086), .0215), (*p(.120, s * .082), .0215), (*p(.140, s * .080), .0195), (*p(.215, s * .076), .0190), (*p(.222, s * .076), .0165)], ABU, 14, 'garpu'); pipa([(*p(.215, s * .075), .0150), (*p(.600, s * .058), .0150)], ALU, 12, 'garpu'); pipa([(*p(.225, s * .075), .0185), (*p(.212, s * .075), .0205)], KARET, 12, 'garpu')
        putar((s * .062, y, z), (s, 0, 0), [(0, .018), (.030, .018), (.044, .012), (.049, .0115), (.049, 1e-9)], ABU, 12, 'as'); putar((s * .110, y, z), (s, 0, 0), [(0, .0105), (.007, .010), (.007, .006), (.004, .0055), (.004, 1e-9)], ALU, 10, 'baut')
        lipat({k: p(t, s * .1055) + [0, 0, w] + d * 0 for k, t, w in (('a', .098, .014), ('b', .104, -.012), ('c', .182, -.010), ('d', .186, .010), ('e', .112, .018))}, ['a b c d e'], AMBER, (0, .4, .6), b=.002, tebal=.006, sisi=(1,), lembut=0, nama='mata_kucing')
        balok([(*p(.205, .076), .012, .010), (.074, .485, .575, .006, .010)], RANGKA, 'garpu', (s,))
    pipa([(-.098, y, z, .009), (.098, y, z, .009)], BAJA, 8, 'as'); q = p(.47, 0); kotak(q, (.20, .050, .060), -25, RANGKA, .008, 'garpu'); pipa([(*p(.46, 0), .026), (0, .92, .262, .026)], RANGKA, 12, 'poros'); kotak((0, .76, .43), (.24, .12, .12), 0, HITAM, .02, 'rongga')
    # two-piston caliper behind the left leg
    kotak((.070, .300, .574), (.040, .078, .046), 28, MESIN, .008, 'kaliper'); kotak((.084, .300, .574), (.028, .056, .058), 28, RANGKA, .008, 'kaliper'); balok([(.080, .345, .600, .010, .014), (.084, .330, .628, .008, .012)], RANGKA, 'kaliper', (1,)); [putar((.096, y0, z0), (1, 0, 0), [(0, .010), (.005, .009), (.006, .005), (.003, .004), (.003, 1e-9)], ALU, 10, 'kaliper') for y0, z0 in ((.318, .567), (.282, .584))]
    selang([(.094, .335, .560), (.106, .385, .530), (.100, .450, .515), (.112, .530, .470), (.090, .620, .430)], .0048, KARET, 6)
    # wall behind the front wheel
    V = T(a=(.172, .600, .535), b=(.186, .480, .490), c=(.162, .300, .385), d=(.140, .178, .418), a0=(0, .720, .430), b0=(0, .500, .385), c0=(0, .300, .355), d0=(0, .176, .365)); lipat(V, ['a b b0 a0', 'b c c0 b0', 'c d d0 c0'], PLASTIK, (0, .40, .10), utuh=True, b=.003, lembut=50, nama='dinding')
    N = T(n=(0, .660, .742), h=(.148, .668, .606), i=(.176, .622, .570), a=(.170, .598, .530), n0=(0, .705, .60), a0=(0, .720, .430)); lipat(N, ['n h n0', 'h i a a0 n0'], KASAR, (0, .75, .55), utuh=True, b=.002, lembut=0, nama='bawah_hidung')

# ---------- seat: rows across, one skin ----------
def jok():
    S = [((838, 672), (846, 676), .040, .055), ((836, 645), (850, 672), .060, .078), ((872, 590), (868, 682), .080, .100), ((915, 535), (905, 684), .098, .122), ((958, 505), (960, 672), .108, .138), ((1040, 499), (1060, 637), .122, .152), ((1130, 499), (1150, 596), .132, .164), ((1195, 494), (1225, 560), .138, .170), ((1235, 474), (1262, 543), .138, .171), ((1262, 449), (1290, 529), .134, .170), ((1285, 437), (1315, 519), .128, .167), ((1345, 432), (1370, 504), .118, .160), ((1440, 425), (1455, 482), .104, .148), ((1535, 415), (1540, 462), .086, .130), ((1562, 418), (1565, 450), .075, .115)]
    R = []
    for (a, b), (c, e), w0, w1 in S:
        t, u = s2(a, b, 0), s2(c, e, w1); h = t[1] - u[1]; cek = (0, .35, .70, .90, 1.0, 1.06, 1.06, 1.0); tin = (0, .010, .045, .13, .27, .55, .86, 1.0)
        R.append([np.array([w0 * k if i < 5 else w0 + (w1 * (.97 if i == 7 else 1.0) - w0) * (i - 4) / 3, t[1] - h * q, t[2] + (u[2] - t[2]) * q]) for i, (k, q) in enumerate(zip(cek, tin))])
    jala(R, JOK, 'jok', (0, 1, 0)); p = out[-2:]
    for k, x in ((0, 0), (-1, 0)): L = R[k]; c = L[0] * [0, 1, 1] * .5 + L[-1] * [0, 1, 1] * .5; jala([L, [c] * len(L)], JOK, 'jok', (0, 0, 1) if k == 0 else (0, 0, -1))
    for s in (1, -1):  # stitched seams: round the front cushion, across before the pillion's part
        for L in ([R[j][5] * (1 - f) + R[j + 1][5] * f for j, f in ((2, 0),)] + [R[4][3], R[4][0]], [R[8][6], R[9][5], R[10][4], R[10][3], R[10][2], R[10][0]], [R[11][6], R[12][5], R[13][4], R[13][2]]): pipa([(*(np.array(q) * [s, 1, 1] + [s * .0004, .0006, 0]), .0014) for q in L], (.10, .10, .10, .6, 0), 4, 'jahitan')
    # black edge between the seat and the painted tail
    E = [(870, 688, .102), (960, 678, .142), (1060, 642, .156), (1150, 601, .168), (1262, 548, .175), (1370, 509, .166), (1470, 482, .154)]; B = [(880, 704, .124), (980, 663, .132), (1080, 626, .146), (1180, 586, .153), (1290, 548, .158), (1390, 528, .160), (1490, 526, .165)]
    lipat({**{f'e{i}': s2(*q) for i, q in enumerate(E)}, **{f'b{i}': s2(*q) for i, q in enumerate(B)}}, [f'e{i} e{i + 1} b{i + 1} b{i}' for i in range(6)], PLASTIK, (0, .6, -.3), b=.002, lembut=50, nama='tepi_jok')
    kotak((0, .70, -.34), (.24, .05, .50), 9, HITAM, .01, 'rongga'); kotak((0, .60, -.12), (.15, .08, .26), 24, HITAM, .01, 'rongga')

# ---------- tail: grab rail, lamp, number plate carrier ----------
def ekor():
    o = (0, .70, -.60)
    # flat rail round the back of the seat: upper face, thick rear edge, lower face
    P = T(a=(.166, .770, -.430), b=(.178, .806, -.560), wl=(.190, .808, -.592), wr=(.115, .893, -.905), rc=(0, .905, -.932), ia=(.140, .806, -.470), ib=(.128, .842, -.640), ic=(.098, .868, -.768), id=(0, .876, -.800), wl2=(.188, .797, -.592), wr2=(.110, .872, -.905), rc2=(0, .884, -.930), a2=(.160, .758, -.432), u1=(.140, .800, -.660), u0=(0, .845, -.860), u2=(.100, .838, -.850))
    licin(P, ['a b ib ia', 'b wl wr ic ib', 'wr rc id ic'], KILAP, (0, .60, -.55), utuh=True, lembut=60, h=.06, lapis=False, nama='behel'); lipat(P, ['a a2 wl2 wl b', 'wl wl2 wr2 wr', 'wr wr2 rc2 rc', 'wl2 u1 u2 wr2', 'wr2 u2 u0 rc2', 'a2 u1 wl2'], PLASTIK, (0, .84, -.62), utuh=True, b=.003, lembut=45, lapis=False, nama='behel')
    lipat(T(a=(.030, .884, -.932), b=(.030, .897, -.934), b0=(0, .897, -.9345), a0=(0, .884, -.933)), ['a0 a b b0'], KASAR, (0, .85, -.8), utuh=True, b=.001, lapis=False, lembut=0, nama='behel')
    # dark filler between the painted panel and the rail
    F = bagi('t1 t2 TT'); F.update(T(c1=(.135, .800, -.660), c2=(.142, .790, -.500), c3=(.110, .835, -.840), t9=(.144, .795, -.823))); lipat(F, ['t2 t1 c1 c2', 't1 TT c3 c1'], PLASTIK, o, b=.002, lembut=50, nama='isi_ekor')
    lipat(T(u1=(.140, .800, -.660), u0=(0, .846, -.858), u2=(.100, .839, -.848), a=(.140, .797, -.820), b=(.068, .835, -.883), c=(0, .839, -.903)), ['u1 u2 a', 'u2 b a', 'u2 u0 c b'], KILAP, (0, .70, -.7), utuh=True, b=.002, lembut=50, nama='isi_ekor')
    # lamp: smoked body that wraps round, a red band over it, a grey field in the middle
    L = T(a=(.143, .796, -.822), b=(.068, .836, -.885), c=(0, .840, -.905), d=(.158, .716, -.717), e=(.120, .725, -.800), f=(.052, .742, -.882), g=(0, .745, -.892), h=(.152, .690, -.722), m=(.108, .775, -.850), n=(.062, .800, -.900), p=(0, .802, -.912))
    lipat(L, ['a b n m', 'b c p n', 'a m e d', 'm n f e', 'n p g f', 'd e h'], ASAP, (0, .77, -.60), utuh=True, b=.002, lembut=50, nama='lampu_ekor')
    R = [((.158, .718, -.720), (.152, .693, -.726)), ((.110, .758, -.845), (.098, .738, -.846)), ((.066, .822, -.898), (.052, .797, -.901)), ((.048, .830, -.905), (.040, .803, -.908)), ((0, .832, -.914), (0, .806, -.916))]; w = unit((0, .1, -1)) * .0075
    lipat({**{f'a{i}': np.array(q[0]) + w for i, q in enumerate(R)}, **{f'b{i}': np.array(q[1]) + w for i, q in enumerate(R)}}, [f'a{i} a{i + 1} b{i + 1} b{i}' for i in range(4)], MERAH, (0, .77, -.60), utuh=True, b=.0015, tebal=.006, lembut=50, nama='lampu_belakang')
    lipat({k: np.array(v) for k, v in dict(a=(.044, .792, -.9135), a0=(0, .794, -.918), b=(.066, .752, -.893), b0=(0, .750, -.900)).items()}, ['a0 a b b0'], (.16, .16, .17, .35, .4), (0, .77, -.6), utuh=True, b=.002, tebal=.004, lembut=0, nama='lampu_ekor')
    lipat(T(h=(.153, .690, -.722), e=(.120, .722, -.802), f=(.052, .738, -.884), g=(0, .741, -.894), h2=(.150, .655, -.700), e2=(.118, .680, -.795), f2=(.052, .690, -.868), g2=(0, .692, -.878)), ['h e e2 h2', 'e f f2 e2', 'f g g2 f2'], PLASTIK, (0, .70, -.6), utuh=True, b=.003, lembut=50, nama='bawah_lampu')
    # tray under the lamp and its pointed end
    U = T(a=(.146, .668, -.690), b=(.172, .652, -.660), c=(.120, .672, -.850), d=(.070, .668, -.935), e=(0, .668, -.950), a2=(.140, .625, -.600), b2=(.168, .633, -.636), c2=(.118, .632, -.840), d2=(.068, .652, -.936), e2=(0, .652, -.951), f=(0, .625, -.830), g=(0, .610, -.600), i=(.10, .690, -.80), i0=(0, .695, -.86))
    lipat(U, ['a b c i', 'b d c', 'c d e i0 i', 'b b2 c2 d2 d', 'd d2 e2 e', 'b2 a2 c2', 'c2 a2 g f', 'c2 f e2 d2'], KASAR, (0, .645, -.76), utuh=True, b=.003, lembut=45, nama='baki'); lipat(T(q3=(.172, .622, -.575), TL=(.144, .668, -.690), b=(.168, .640, -.640), a=(.140, .600, -.560), c=(.140, .625, -.600)), ['q3 TL b c a'], KASAR, (0, .65, -.6), b=.002, lembut=0, nama='baki')
    # carrier: wide above, a blunt point below, the reflector and two lugs for the plate
    C = T(a=(.066, .622, -.830), b=(.116, .588, -.795), c=(.050, .300, -.996), d=(0, .290, -1.024), e=(.050, .615, -.872), f=(.034, .325, -1.032), a0=(0, .622, -.845), e0=(0, .610, -.880), b2=(.100, .560, -.770), c2=(.040, .310, -.975), d2=(0, .305, -.990), f0=(0, .322, -1.037))
    lipat(C, ['a b e', 'a e e0 a0', 'b c f e', 'e f f0 e0', 'c d f0 f', 'b b2 c2 c', 'c c2 d2 d'], KASAR, (0, .46, -.88), utuh=True, b=.003, lembut=40, nama='dudukan_pelat')
    n = unit((0, .47, -.88)); q = np.array([0, .575, -.900]); kotak(q, (.074, .034, .010), 28, PLASTIK, .002, 'mata_kucing'); kotak(q + n * .003, (.064, .026, .008), 28, MERAH, .001, 'mata_kucing')
    for s in (1, -1): kotak((s * .058, .495, -.9465), (.046, .075, .010), 28, PLASTIK, .003, 'dudukan_pelat'); [kotak((s * .056, .4975 + k, -.9465 + k * .53 - .0052), (.016, .007, .003), 28, HITAM, .001, 'dudukan_pelat') for k in (.024, -.024)]
    for i in range(-2, 3): balok([(i * .009, .545, -.921, .0016, .003), (i * .007, .345, -1.0265, .0014, .003)], PLASTIK, 'dudukan_pelat', (1,))
    balok([(0, .435, -.965, .004, .010), (0, .400, -.982, .004, .010)], RANGKA, 'dudukan_pelat', (1,))
    for s in (1, -1):  # indicators on ribbed stalks
        pipa([(s * .070, .618, -.832, .0105), (s * .108, .620, -.836, .0095)], KARET, 9, 'sein'); [putar((s * (.074 + .007 * i), .6185, -.8325), (s, 0, 0), [(0, .0125), (.003, .0125)], KARET, 9, 'sein') for i in range(5)]
        kulit([[(s * x, .620 + b * h, -.837 + c * w) for b, c in ((1, .4), (.6, 1), (-.6, 1), (-1, .4), (-1, -.4), (-.6, -1), (.6, -1), (1, -.4))] for x, h, w in ((.104, .008, .008), (.122, .014, .013), (.172, .012, .012), (.200, .005, .005))], (.26, .26, .27, .14, .1), 'sein')
        for i in range(3): kotak((s * (.133 + .016 * i), .620, -.8505), (.009, .008, .002), 0, AMBER, .0006, 'sein')

# ---------- rear: cast arm with its cover, brake, shock absorber, inner mudguard ----------
def lengan():
    y, z = AB
    # the cover on the left: a folded plate, its upper bevel catches the light
    P = T(a=(.196, .384, -.425), b=(.180, .366, -.520), c=(.150, .305, -.762), d=(.142, .275, -.790), e=(.140, .206, -.748), f=(.186, .184, -.560), g=(.202, .196, -.430), h=(.192, .242, -.338), a1=(.208, .352, -.436), c1=(.156, .276, -.756), e1=(.150, .228, -.735), g1=(.212, .222, -.436), t1=(.150, .396, -.440), t2=(.120, .372, -.545), t3=(.112, .312, -.760))
    lipat(P, ['a b c c1 a1', 'c d e e1 c1', 'a1 c1 e1 g1', 'g1 e1 e f g', 'a a1 g1 g h', 'a t1 t2 b', 'b t2 t3 c'], KILAP, (.02, .28, -.55), b=.004, sisi=(1,), lembut=0, tebal=.02, nama='lengan')
    f = lambda u, v: (P['a1'] * (1 - u) + P['c1'] * u) * (1 - v) + (P['g1'] * (1 - u) + P['e1'] * u) * v; n = unit(np.cross(P['c1'] - P['a1'], P['g1'] - P['a1'])); n *= np.sign(n[0])
    for (u, v) in ((.10, .42), (.58, .44)): putar(f(u, v) + n * .0005, n, [(0, .0125), (.002, .012), (.002, .008), (.007, .0075), (.008, .004), (.005, .0035), (.005, 1e-9)], ALU, 10, 'baut')
    L = [f(*q) + n * .0008 for q in ((.0, .55), (.12, .12), (.22, .10), (.97, .30))]; pipa([(*p, .0012) for p in L], HITAM, 4, 'alur'); L = [f(*q) + n * .0008 for q in ((.0, .70), (.30, .66), (.68, .82), (.80, .60))]; pipa([(*p, .0012) for p in L], HITAM, 4, 'alur')
    kotak((.105, .285, -.565), (.060, .110, .34), 0, MESIN, .012, 'lengan'); balok([(.098, .300, -.700, .012, .030), (.100, .280, -.790, .012, .026), (.098, .266, -.800, .012, .018)], RANGKA, 'lengan', (1,)); putar((.098, y, z), (1, 0, 0), [(-.02, .034), (.012, .032), (.016, .022), (.028, .018), (.030, .010), (.030, 1e-9)], ALU, 14, 'as'); pipa([(-.055, y, z, .010), (.120, y, z, .010)], BAJA, 8, 'as')
    lipat(T(a=(.120, .420, -.400), b=(.110, .415, -.555), c=(.105, .372, -.545), d=(.140, .392, -.440)), ['a b c d'], PLASTIK, (.05, .3, -.5), b=.002, sisi=(1,), lembut=0, nama='lengan')
    # caliper on the arm, its hose
    kotak((.076, .305, -.775), (.040, .062, .044), -20, MESIN, .007, 'kaliper'); kotak((.090, .300, -.780), (.026, .046, .054), -20, RANGKA, .006, 'kaliper'); baut([(.104, .322, -.772), (.104, .280, -.792), (.106, .245, -.800)], .0085, ALU, .006); selang([(.092, .335, -.775), (.100, .375, -.740), (.110, .395, -.640), (.118, .405, -.520), (.10, .44, -.42)], .0042, KARET, 5)
    # shock absorber on the left: spring round the damper
    a, b = np.array([.112, .392, -.622]), np.array([.120, .640, -.520]); g = lambda t: a * (1 - t) + b * t; d = unit(b - a); pipa([(*g(0), .012), (*g(.40), .0125)], RANGKA, 10, 'peredam'); pipa([(*g(.38), .0065), (*g(.98), .0065)], ALU, 7, 'peredam'); putar(g(.38), d, [(0, .024), (.006, .024), (.010, .014), (.010, 1e-9)], RANGKA, 14, 'peredam'); putar(g(.92), d, [(0, .024), (.008, .024), (.014, .014), (.014, 1e-9)], RANGKA, 14, 'peredam')
    e1 = unit(np.cross(d, [1., 0, 0])); e2 = np.cross(d, e1); q = np.linspace(0, 2 * np.pi * 9, 91); pipa([(*(g(.40 + .52 * t / q[-1]) + (e1 * np.cos(t) + e2 * np.sin(t)) * .0215), .0040) for t in q], RANGKA, 5, 'per'); putar(a + [-.014, 0, 0], (1, 0, 0), [(0, .016), (.028, .016), (.030, .008), (.036, .007), (.036, 1e-9)], RANGKA, 10, 'peredam')
    # inner mudguard, wider at the front
    R = []
    for q_ in np.linspace(75, 192, 15):  # angle from straight behind (0) over the top (90)
        t = np.radians(180 - q_); r = float(np.interp(q_, [75, 100, 150, 192], [.301, .292, .292, .300])); w = float(np.interp(q_, [75, 95, 130, 192], [.040, .066, .078, .080])); e = float(np.interp(q_, [75, 95, 192], [.004, .034, .050])); H = [(w * k, r - e * c) for k, c in zip((-1, -.95, -.60, 0, .60, .95, 1), (1, .25, .03, 0, .03, .25, 1))]; R.append([(c, y + g_ * np.sin(t), z + g_ * np.cos(t)) for c, g_ in H + [(c * .95, g_ - .005) for c, g_ in reversed(H)]])
    kulit(R, KASAR, 'spatbor_belakang'); balok([(.070, .470, -.480, .006, .014), (.090, .420, -.440, .008, .014)], RANGKA, 'spatbor_belakang')

# ---------- between the panels: battery and controller housing, frame, belly, stand ----------
def perut():
    lempeng(bulat([(-.225, .470), (-.250, .175), (-.480, .178), (-.462, .300), (-.420, .430)], .014), -.040, -.142, PLASTIK, .010, 'kotak_aki'); lempeng(bulat([(-.300, .420), (-.300, .230), (-.400, .230), (-.390, .420)], .012), -.140, -.152, KASAR, .005, 'kotak_aki'); lempeng(bulat([(-.250, .185), (-.255, .135), (-.440, .138), (-.455, .185)], .008), -.050, -.150, RANGKA, .006, 'kotak_aki'); baut([(-.151, .160, -.330), (-.150, .165, -.430), (-.143, .390, -.452), (-.143, .325, -.458)], .009, ALU, .006)
    lempeng(bulat([(-.200, .560), (-.225, .200), (-.400, .200), (-.430, .400), (-.420, .540)], .014), .030, .120, PLASTIK, .010, 'kotak_aki'); selang([(.150, .515, -.300), (.166, .470, -.312), (.160, .420, -.330), (.170, .372, -.330), (.158, .335, -.345)], .0065, OREN, 8, 4)
    kotak((0, .36, -.02), (.23, .20, .50), 0, HITAM, .02, 'rongga'); kotak((0, .47, -.30), (.24, .20, .30), 0, HITAM, .02, 'rongga'); kotak((0, .62, -.52), (.22, .10, .34), 12, HITAM, .02, 'rongga'); lipat(T(a=(.128, .560, -.40), b=(.120, .575, -.56), c=(.110, .625, -.62), d=(.120, .640, -.42)), ['a b c d'], KASAR, (0, .6, -.5), b=.002, lembut=0, nama='rangka')
    P = bagi('BF b1 b2 b3'); P = {k: v * [.94, 1, 1] + [0, .003, 0] for k, v in P.items()}; P.update(T(x=(.150, .165, -.330), y=(.120, .160, -.420))); P.update({k + '0': v * [0, 1, 1] - [0, .004, 0] for k, v in list(P.items())}); lipat(P, ['BF b1 b10 BF0', 'b1 b2 b20 b10', 'b2 b3 x x0 b20', 'x y y0 x0'], KASAR, (0, .35, .05), utuh=True, b=.003, lembut=40, nama='alas'); lipat(T(a=('s', 1030, 1068, .150), b=('s', 1075, 1040, .160), c=('s', 1130, 985, .170), d=('s', 1190, 1010, .160), e=('s', 1222, 1070, .140), f=('s', 1040, 1082, .130)), ['a b c d e f'], KASAR, (0, .3, -.2), b=.003, lembut=0, sisi=(1,), nama='alas'); pipa([(-.12, .235, -.395, .013), (.17, .235, -.395, .013)], BAJA, 10, 'as'); putar((.166, .235, -.395), (1, 0, 0), [(0, .018), (.006, .017), (.010, .010), (.010, 1e-9)], ALU, 8, 'baut')
    # side stand folded into its pocket on the left; a slot in the panel on the right
    n = lambda a, b, x: s2(a, b, x); K = dict(a=n(788, 1057, .1935), b=n(835, 1008, .205), c=n(905, 992, .214), d=n(985, 975, .223), e=n(968, 1008, .2185), f=n(1060, 1012, .2225), g=n(1035, 1034, .2175), h=n(890, 1050, .2045)); lipat(K, ['a b c h', 'c d e', 'c e g h', 'e f g'], HITAM, (0, .3, 0), b=.001, tebal=.003, sisi=(1,), lembut=0, nama='celah')
    balok([(*n(862, 1022, .214), .009, .012), (*n(905, 1020, .222), .008, .009), (*n(985, 1012, .229), .007, .008), (*n(1050, 1000, .232), .007, .008), (*n(1078, 997, .234), .009, .013)], RANGKA, 'standar', (1,)); balok([(*n(1020, 992, .230), .006, .006), (*n(1040, 1000, .232), .006, .006)], RANGKA, 'standar', (1,)); putar(n(855, 1026, .212), (1, 0, 0), [(-.01, .015), (.008, .014), (.010, .008), (.015, .007), (.015, 1e-9)], BAJA, 10, 'standar'); a, b = n(868, 994, .222), n(945, 1010, .230); q = np.linspace(0, 2 * np.pi * 9, 55); pipa([(*(a + (b - a) * t / q[-1] + np.array([.0045 * np.sin(t), .0045 * np.cos(t), 0])), .0013) for t in q], BAJA, 4, 'per')
    lipat({k: v * [-1, 1, 1] for k, v in T(a=(.214, .330, -.185), b=(.219, .322, -.225), c=(.214, .268, -.262), d=(.207, .240, -.262), e=(.205, .262, -.232)).items()}, ['a b c d e'], HITAM, (0, .3, 0), b=.002, tebal=.003, sisi=(1,), lembut=0, nama='celah')

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    for D, m, c in ((RATA, .85, .7), (NORMAL, 1., .75)): k = [D.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > c]); N = L['N'][i] * (1 - m) + np.array([k[j] for j in i]) * m; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    L, im = O.aus(L) if '--polos' not in sys.argv else (L, Image.new('RGB', (8, 8), 'white'))
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} rad {np.arctan(a):.3f}', k, q)
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_alva', [L], im, size); print('p_alva:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
