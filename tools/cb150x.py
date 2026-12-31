# Builds the adventure bike CB150X of 2021 on (jalan-desa/assets/models/p_cb150x.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/cb150x.py  and then  python -P tools/cat_motor.py cb150x        (--daftar: triangles per part, --potong: points of the silencer, --miring: what touches down first)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz). The engine block is mesin() of tools/xsr.py, also built in code. All else is built here in metres (nose at +z, y = 0 at the road, +x the
# left side) with the building blocks of tools/xsr.py, srgt.py, xmax.py and gs.py. The corner points were solved from six photographs whose cameras were fitted
# together (axles at z = +-0.6555, 1 to 3 pixels of error); f(u, v, x) is a pixel of the side photograph at the distance |x| from the middle plane.
# No maker's name, badge or lettering is on the bike, and the livery is drawn anew in the picture (LUKIS).
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as G0, xmax as M0, gs as Q
from PIL import Image, ImageDraw
from xsr import out, pipa, putar, kurva, selang, ciut, bulat, lempeng, kulit, kotak, cincin, garis, arahkan, cakram, pita
from srgt import balok, RATA
from xmax import lipat, sabuk
from gs import dua, cap, pipa2, batang, bidang, baut, bilah
from satria import derau, landai, NP, DASAR, PETAK
_isi = X._isi

AD, AB = np.array([.296, .6555]), np.array([.307, -.6555])  # axles: y, z
CAT = (.80, .80, .78, .3, .22)  # the paint: its colour is in the picture. Nothing else has this pair of roughness and metalness (aus() of gs.py looks for it)
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = Q.PLASTIK, Q.KASAR, Q.KILAP, Q.RANGKA, Q.MESIN, Q.KARET, Q.JOK
ALU, BAJA, KROM, HITAM, COR, STEN, PIPA = Q.ALU, Q.BAJA, Q.KROM, Q.HITAM, Q.COR, Q.STEN, Q.PIPA
MERAH, AMBER, BENING, KACA = Q.MERAH, Q.AMBER, Q.BENING, Q.KACA
ABU, TEKS, GARPU, PELAT = (.255, .260, .270, .36, .56), (.030, .031, .033, .62, 0), (.50, .26, .035, .28, .75), (.52, .52, .53, .40, .56)  # grey plates and mask, grained plastic, gold fork tubes, light metal of the engine guard
HIDUNG = (.026, .027, .0285, .42, .02)  # satin black of the nose
PERAK = (.40, .40, .41, .36, .55)  # cast light metal: fork feet, hangers, brackets
LENSA, PELEK, MERAHPER = (1., 1., 1., .07, .31), (.016, .016, .017, .40, .3), (.42, .010, .008, .34, .1)  # LENSA: the headlamp, drawn in the picture
SKALA, ZP, YP = 790, -.375, 1.040  # pixels per metre and upper left corner (z, y) of the chart of the paint
MS = np.array([[-496.08009, -10.058234, 1275.548391, 1722.039452], [-265.581394, -1300.730683, -8.939759, 1990.512775], [-.998948, -.02526, -.038268, 3.771926]])  # camera of the side photograph, for points with |x|
def f(u, v, x): a = np.array([u * MS[2] - MS[0], v * MS[2] - MS[1]]); return (float(x), *(float(q) for q in np.linalg.solve(a[:, 1:3], -(a[:, 0] * x + a[:, 3]))))
sis = lambda L, x: [(*f(q[0], q[1], x)[:0:-1], *q[2:]) for q in L]  # pixels of the side photograph -> outline (z, y) for lempeng(); a third number is the radius of the corner

def bangun():
    G0.PELEK = PELEK
    for ax, R, RP, w, rw, n, a in ((AD, .296, .217, .052, .038, 'roda_depan', 90), (AB, .307, .217, .067, .050, 'roda_belakang', 54)): G0.roda(ax, R, RP, w, rw, n, a)
    cakram(AD, -.066, .138, .104, .0045, 40); cakram(AB, -.080, .110, .080, .0045, 36)
    for ax, xx, k, m in ((AD, -.0655, .110, 5), (AB, -.0795, .086, 5)):
        putar((xx, *ax), (-1, 0, 0), [(-.03, .032), (-.006, .040), (.002, .040), (.002, .022)], PELEK, 18, 'dudukan')['roda'] = ax
        for i in range(m): a = i * 2 * np.pi / m + .3; q = lambda r, b: (ax[1] + r * np.cos(a + b), ax[0] + r * np.sin(a + b)); lempeng(np.array([q(.030, -.5), q(k, -.13), q(k, .13), q(.030, .5)]), xx + .004, xx - .002, PELEK, .001, 'dudukan')['roda'] = ax; c = q(k - .006, 0); putar((xx - .001, c[1], c[0]), (-1, 0, 0), [(0, .0075), (.004, .0066), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
    selubung(); moncong(); lampu(); kaca(); jam(); garpu(); kemudi(); tangki(); jok(); ekor(); rangka(); mesin(); lengan(); i1 = len(out); knalpot()
    for p in out[i1:]: p['lepas'] = p['V'][:, 2].max() < -.20  # the silencer with all that hangs on it: left out for the racing exhaust of modif.js

# ---------- shroud: a painted band round a grey plate, a dark groove, the painted horn that runs down in front of the engine ----------
W = dict(b1=(.178, .953, .030), b1b=(.180, .926, .014), b2=(.155, 1.023, .232), UT=(.103, .866, .578), b4=(.147, .838, .541), b5=(.190, .743, .199), b6=(.178, .700, .272), m1=(.177, .884, .487), m2=(.243, .967, .269), m4=(.236, .924, .106), m5=(.176, .715, .250), m6=(.170, .692, .299), m7=(.264, .880, .206), m8=(.262, .903, .316), m9=(.202, .876, .451), m10=(.262, .838, .236), e1=f(481, 200, .216), e2=f(537, 276, .196), b3=(.133, .966, .390),
    h1=(.272, .851, .252), h2=(.262, .877, .322), h4=(.242, .833, .386), h4b=(.256, .813, .339), h5=(.186, .753, .437), h6=(.152, .546, .336), h6b=f(566, 337, .160), h7=(.207, .668, .269), h8=(.203, .686, .311), h9=(.236, .784, .296), k1=f(577, 268, .238), k2=f(579, 306, .196), hm=f(640, 233, .158))
def selubung():
    o = (0, .80, .20); w = {k: np.array(v) for k, v in W.items()}; dlm = lambda k, d: tuple(w[k] - np.array([d, 0, 0])); mt = lambda a, b, t: tuple(w[a] * (1 - t) + w[b] * t)
    A = dict(W, M1=dlm('m1', .003), M2=dlm('m2', .005), M4=dlm('m4', .005), M5=dlm('m5', .004), s2=mt('b2', 'm2', .10), sU=mt('UT', 'm1', .10))
    lipat(A, ['b2 b3 M2', 'b3 UT M1 M2', 'UT b4 M1', 'b1 b2 M2 e1', 'e1 M2 M4', 'e1 M4 M5 e2', 'b1b b1 e1 e2 b5', 'e2 M5 b6 b5'], CAT, o, b=.003, tebal=.008, lembut=24, nama='selubung')
    lipat({k: tuple(w[k] + np.array([.003, 0, 0])) for k in ('m1', 'm2', 'm4', 'm5', 'm6', 'm7', 'm8', 'm9', 'm10')}, ['m1 m2 m8 m9', 'm2 m4 m7 m8', 'm7 m4 m5', 'm7 m5 m6 m10'], ABU, o, b=.0032, tebal=.008, lembut=20, nama='pelat')
    B = dict(a=dlm('m9', .004), b=dlm('m8', .012), c=dlm('m7', .016), d=dlm('m10', .014), e=dlm('m6', .010), h=dlm('h2', .012), i=dlm('h1', .012), j=dlm('h9', .016), k=dlm('h8', .010), l=dlm('b4', .006), n=dlm('m1', .008)); lipat(B, ['a l n', 'a b h l', 'b c i h', 'c d j i', 'd e k j'], KASAR, o, b=.002, tebal=.004, lapis=False, nama='alur'); [lempeng(np.array([(.36, .76), (.50, .79), (.53, .83), (.50, .862), (.36, .90)]), s * .1230 - .0015, s * .1230 + .0015, HITAM, .0005, 'rongga', False) for s in (1, -1)]  # behind it a black sheet, or the gold fork shows through. The dark groove between plate and horn
    for (a, b, c, d) in (((539, 241), (560, 259), (563, 268), (543, 253)), ((546, 263), (562, 274), (564, 281), (552, 273))): xs = lambda q: .1745 + (f(*q, .22)[1] - .692) * .630; lipat({k: f(*q, xs(q)) for k, q in zip('abcd', (a, b, c, d))}, ['a b c d'], HITAM, o, b=.001, tebal=.003, lapis=False, nama='celah')
    lipat(A, ['h1 h2 h4', 'h2 hm h4', 'hm b4 h4', 'h1 h4 h4b', 'h1 h4b k1 h9', 'h4b h5 k1', 'k1 h5 h6 k2', 'h9 k1 k2 h8', 'h8 k2 h7', 'k2 h6 h6b h7'], CAT, o, b=.003, tebal=.008, lembut=22, nama='tanduk')
    P = dict(a=f(585, 248, .250), b=f(601, 241, .236), c=f(640, 243, .154), c2=f(651, 251, .140), d=f(626, 258, .166), e=f(612, 268, .180), k=f(612, 250, .220), a1=f(585, 249, .225), e1=f(613, 272, .160)); lipat(P, ['a b k', 'b c d k', 'c c2 d', 'd e k', 'e a k'], TEKS, o, b=.002, tebal=.006, lembut=24, nama='isian')
    # black blade in front of the painted leg, its inner side towards the cooler
    V = dict(v0=f(651, 252, .138), v1=f(632, 259, .152), v2=f(617, 271, .170), v3=f(596, 326, .150), v4=f(579, 354, .140), h5=W['h5'], h6=W['h6'], w0=f(640, 262, .112), w1=f(618, 276, .118), w3=f(592, 326, .118), w4=f(574, 352, .118), y3=(.112, .640, .300), y4=(.108, .560, .290), y1=(.112, .760, .330))
    lipat(V, ['v0 v1 w0', 'v1 v2 w1 w0', 'v2 v3 w3 w1', 'v3 v4 w4 w3', 'h5 v2 v1', 'h5 h6 v3 v2', 'h6 v4 v3', 'w1 w3 y3 y1', 'w3 w4 y4 y3'], PLASTIK, (.2, .70, .25), b=.0025, tebal=.004, lembut=20, nama='bilah')
    n = np.array([.9, .35, .2]); n /= np.linalg.norm(n)
    for c, r in (((.252, .912, .124), .0085), ((.2045, .899, .4265), .0085)): cap(c, (.92, .30, .24), [(-.002, r), (.0045, r * .88), (.005, r * .5), (.003, 1e-9)], ALU, 10, 'baut')
    # cover between the shroud and the engine, black
    C = dict(a=f(487, 298, .140), b=f(508, 275, .152), c=f(556, 296, .150), d=f(553, 322, .150), e=f(557, 336, .142), g=f(534, 341, .140), h=f(456, 342, .118), i=f(440, 323, .118), j=f(470, 306, .128), m=f(515, 306, .160), n=f(548, 304, .158)); lipat(C, ['a b m', 'b c n m', 'c d n', 'a m g h i j', 'm n d e g'], KASAR, (.05, .60, .10), b=.003, lembut=16, nama='tutup_depan'); lipat(dict(a=f(476, 312, .1375), b=f(512, 303, .1600), c=f(546, 306, .1600), d=f(543, 320, .1600), e=f(520, 331, .1520), g=f(462, 333, .1300)), ['a b c d e g'], TEKS, (.05, .60, .10), b=.003, tebal=.006, lapis=False, nama='tutup_depan'); baut([(s * .152, *f(545, 331, .152)[1:]) for s in (1, -1)], .009, BAJA)
    kotak((0, .85, .42), (.21, .11, .22), 0, HITAM, .02, 'rongga'); kotak((0, .84, .25), (.24, .24, .16), -10, HITAM, .02, 'rongga'); kotak((0, .77, .12), (.20, .20, .26), 0, HITAM, .02, 'rongga')

# ---------- nose: black cowl, two arms that meet in the beak, middle piece, underside ----------
N = dict(NW=(.162, 1.030, .333), nb=(.140, 1.063, .456), HLt=(.0905, 1.047, .505), HLm=(.0665, .980, .566), HL2=(.0405, .915, .600), HL0=(0, .893, .611), g1=(.128, .958, .470), g2=(.080, .935, .555), UT=(.102, .868, .581), hp=(.088, .848, .612), q1=(.139, .808, .546), q1b=(.122, .797, .600), q2=(.072, .791, .668), TIP=(.016, .811, .739), tpu=(.030, .864, .682), b4=(.149, .834, .540), tc0=(0, .846, .646), tp0=(0, .811, .728), HLi=(.031, .905, .594), tpi=(.021, .848, .645), TPi=(.0145, .812, .727), b3=(.128, .970, .392), hm=(.140, .836, .541))
def moncong():
    o = (0, .88, .30); lipat(N, ['NW nb HLt g1', 'NW g1 b3', 'g1 UT b3', 'HLt HLm g2 g1', 'g1 g2 UT', 'HLm HL2 g2', 'g2 HL2 hp UT', 'UT hp q1', 'hp q2 q1b q1', 'HL2 tpu hp', 'hp tpu TIP q2', 'HL2 HLi tpi tpu', 'tpu tpi TPi TIP', ('tc0 tpi TPi tp0', (.075, .077, .081, .38, .3)), ('HL0 HLi tpi tc0', KILAP), ('UT q1 b4', KASAR)], HIDUNG, o, utuh=True, b=.0028, tebal=.007, lembut=20, nama='moncong')
    # the opening in each arm, and one behind the indicator
    lipat(dict(a=(.107, .8445, .5915), b=(.093, .8515, .6085), c=(.066, .8245, .6655), d=(.067, .8180, .6680), e=(.088, .8150, .6340)), ['a b c d e'], HITAM, o, b=.001, tebal=.002, lapis=False, nama='celah'); lipat(dict(a=(.1235, .978, .4745), b=(.1050, .985, .5060), c=(.0900, .945, .5440), d=(.0980, .938, .5340)), ['a b c d'], HITAM, o, b=.001, tebal=.002, lapis=False, nama='celah')
    K = {k: N[k] for k in ('q1', 'q1b', 'q2', 'TIP', 'tp0')}; K.update(u0=(0, .795, .600), u1=(.070, .795, .560), u2=(.118, .800, .480), t0=(0, .800, .690)); lipat(K, ['tp0 TIP q2 t0', 't0 q2 u1 u0', 'q2 q1b u2 u1', 'q1b q1 u2'], KASAR, (0, .95, .55), utuh=True, b=.002, tebal=.004, nama='bawah')
    kotak((0, .90, .50), (.16, .16, .10), 20, HITAM, .02, 'rongga')
    # indicators: a six-sided clear glass on a short stem
    for s in (1, -1):
        pipa([(s * .120, .985, .425, .011), (s * .150, .991, .428, .010)], KARET, 7, 'sein'); H = lambda k, d, dx=0: [(s * (.192 + dx + a * k), .9965 + b * k, .436 + d) for a, b in ((-.045, .000), (-.034, .0165), (.030, .0165), (.045, .004), (.034, -.0165), (-.030, -.0165))]
        kulit([H(.55, -.022), H(1.0, -.008), H(1.0, .008), H(.94, .010)], PLASTIK, 'sein'); kulit([H(.86, .006), H(.84, .0125), H(.70, .0145)], (.52, .47, .40, .12, .25), 'sein'); kotak((s * .192, .9965, .4497), (.010, .012, .003), 0, AMBER, .001, 'sein')

# ---------- headlamp: housing, glass with its drawing, grey mask over it ----------
ZL = garis([(.880, .616), (.899, .612), (.940, .616), (.985, .605), (1.031, .579), (1.06, .552)])
LAMPU = [(0, 1.022), (.045, 1.032), (.0855, 1.045), (.0800, 1.018), (.0605, .978), (.0520, .950), (.0365, .917), (.0230, .905), (0, .899)]  # right half of the glass: x, y
def lampu():
    kulit([[(x, y, .634 + (.79 - y) * .1 + d) for x, y in ((-.045, .690), (.045, .690), (.030, .800), (-.030, .800))] for d in (0, .004)], PLASTIK, 'dudukan_plat')
    Z = lambda x, y, d=0: ZL(y) - 8.0 * x * x + d; P = LAMPU + [(-x, y) for x, y in LAMPU[-2:0:-1]]; c = np.array([0, .965]); R = lambda k, d: [(x * k, c[1] + (y - c[1]) * k, Z(x, y, d)) for x, y in P]
    kulit([R(1.0, -.075), R(1.07, -.020), R(1.07, -.002), R(1.035, .0015), R(1.0, -.004)], KILAP, 'rumah_lampu')
    n = 7; V, F = [], []  # the glass: rows from the middle line of the outline outwards, so that it bulges softly
    for k in np.linspace(0, 1, n): V += [(x * k, c[1] + (y - c[1]) * k, Z(x * k, c[1] + (y - c[1]) * k, -.0005)) for x, y in P]
    m = len(P); F = [t for i in range(n - 1) for j in range(m) for a, b in [(i * m + j, i * m + (j + 1) % m)] for t in ([a, b, a + m], [b, b + m, a + m])]; p = _isi('lampu', V, F, LENSA); t = p['V'][p['F']]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p['F'] = np.where((q[:, 2] < 0)[:, None], p['F'][:, ::-1], p['F'])
    # mask: grey, from the foot of the screen down to the lamp, with a dark hollow under the screen
    K = dict(c1=(.114, 1.146, .436), nb=(.143, 1.066, .458), a=(.094, 1.050, .513), b=(.040, 1.034, .570), c0=(0, 1.028, .588), d0=(0, 1.072, .562), d=(.050, 1.082, .537), e=(.095, 1.118, .478), g=(.080, 1.066, .528)); lipat(K, ['c1 nb e', 'nb a g e', 'a b g', 'b c0 d0 d g', 'g d e'], ABU, (0, 1.05, .35), utuh=True, b=.0028, tebal=.006, lembut=30, nama='topeng')
    lipat(dict(d0=(0, 1.070, .559), d=(.049, 1.080, .534), e=(.093, 1.116, .475), c1=(.108, 1.142, .432), t=(.052, 1.150, .445), t0=(0, 1.140, .470), v=(.040, 1.205, .425), v0=(0, 1.205, .430)), ['d0 d t t0', 'd e t', 'e c1 t', 't0 t v v0'], PLASTIK, (0, 1.05, .35), utuh=True, b=.002, tebal=.005, lembut=20, nama='palung')

# ---------- screen: a thin rim and its screws; the clear pane itself is KACA_ASLI in modif.js ----------
BW = [(0, 1.062, .584), (.034, 1.071, .571), (.064, 1.092, .543), (.088, 1.124, .503), (.103, 1.158, .465), (.109, 1.193, .4365), (.121, 1.240, .398), (.133, 1.284, .3525)]
AT = [(0, 1.321, .383), (.034, 1.3205, .379), (.066, 1.319, .370), (.092, 1.316, .358), (.112, 1.3125, .346), (.124, 1.309, .3365), (.130, 1.300, .341), (.133, 1.285, .352)]
def kaca():
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L; pipa([(*p, .0021) for p in kurva(m(BW), 2)], (.055, .060, .066, .12, .1), 4, 'bibir_kaca'); pipa([(*p, .0021) for p in kurva(m(AT), 2)], (.055, .060, .066, .12, .1), 4, 'bibir_kaca')
    for x, y, z in ((.070, 1.112, .531), (.084, 1.168, .474)): cap((x, y, z), (.25, .62, .74), [(-.006, .0065), (.002, .0065), (.0025, .0090), (.0050, .0080), (.0055, .004), (.004, 1e-9)], RANGKA, 9, 'baut_kaca')

# ---------- instrument: one wide display in a hood ----------
def jam():
    lipat(dict(a=(.052, 1.176, .400), a0=(0, 1.178, .404), b=(.092, 1.150, .392), c=(.100, 1.090, .372), d=(.060, 1.046, .340), d0=(0, 1.046, .338), e=(.050, 1.172, .440), e0=(0, 1.174, .446), g=(.108, 1.135, .440), h=(.118, 1.040, .420), i=(.050, 1.160, .372), i0=(0, 1.162, .374), j=(.084, 1.140, .366), k=(.088, 1.092, .348), l=(.052, 1.060, .326), l0=(0, 1.060, .324)), ['a0 a e e0', 'a b g e', 'b c h g', 'c d h', 'a0 a i i0', 'a b j i', 'b c k j', 'c d l k', 'd d0 l0 l'], PLASTIK, (0, 1.09, .42), utuh=True, b=.002, tebal=.005, belakang=PLASTIK, lembut=16, nama='jam')
    n = np.array([0, .40, -.917]); n /= np.linalg.norm(n); o = np.array([0, 1.112, .358]); u, v = np.array([-1., 0, 0]), np.array([0, -n[2], n[1]]); T = lambda a, b, h=0: o + u * a + v * b + n * h
    def muka(P, mt, h, nama='jam'): A = np.array(P, float); F = np.array(X.telinga(A)); p = _isi(nama, [T(a, b, h) for a, b in A], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    muka([(-.084, -.052), (.084, -.052), (.088, .020), (.052, .049), (-.052, .049), (-.088, .020)], KASAR, -.008); L = [(-.066, .008), (-.046, .034), (.052, .034), (.064, .010), (.050, -.022), (-.018, -.022), (-.030, -.006), (-.058, -.006)]; muka(ciut(L, -.004), KILAP, -.0060); muka(L, (.215, .275, .235, .62, 0), -.0052)
    muka([(-.052, -.013), (-.030, -.013), (-.026, -.019), (-.030, -.025), (-.052, -.025), (-.056, -.019)], RANGKA, -.0055); muka([(-.040, -.042), (.040, -.042), (.050, -.031), (-.050, -.031)], RANGKA, -.0062)
    def seg(L_, mt, h=-.0044): p = _isi('jarum', [T(a, b, h) for x0, y0, x1, y1 in L_ for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + q for q in t] for i in range(len(L_)) for t in ((0, 1, 2), (0, 2, 3))], mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    GELAP = (.010, .012, .012, .55, 0); D = lambda x, y, k, s: [q for i, q in enumerate([(x - .005 * k, y + .0095 * k, x + .005 * k, y + .012 * k), (x + .0042 * k, y, x + .0068 * k, y + .0115 * k), (x + .0042 * k, y - .0115 * k, x + .0068 * k, y), (x - .005 * k, y - .012 * k, x + .005 * k, y - .0095 * k), (x - .0068 * k, y - .0115 * k, x - .0042 * k, y), (x - .0068 * k, y, x - .0042 * k, y + .0115 * k), (x - .005 * k, y - .00125 * k, x + .005 * k, y + .00125 * k)]) if s[i] == '1']
    seg(D(.0045, .003, 1.05, '1101101') + D(.0215, .003, 1.05, '1111110') + D(-.019, .004, .75, '1111001') + D(.041, .012, .36, '1011011') + D(.0475, .012, .36, '1100110') + [(.036, -.010, .052, -.0085), (.036, -.0145, .047, -.0130), (.034, -.018, .040, -.0168)] + [(-.043 + .0082 * i, .0265, -.0376 + .0082 * i, .0305 if i < 5 else .0275) for i in range(11)], GELAP); seg([(-.0305, -.0062, -.0275, .0150), (-.0275, .0125, -.0100, .0150), (-.0105, -.0080, -.0080, .0150)], (.42, .012, .010, .55, 0)); seg([(.016 + .0085 * i, -.0325, .0195 + .0085 * i, -.0295) for i in range(1)], (.02, .30, .05, .5, 0))
    kotak((0, 1.070, .420), (.15, .16, .05), 15, HITAM, .01, 'jam'); pipa2([(.070, 1.06, .42, .008), (.115, 1.02, .43, .008)], RANGKA, 6); kotak((0, 1.00, .395), (.21, .012, .20), 8, HITAM, .003, 'lantai')  # a dark floor: no daylight between dial and cowl

# ---------- front end ----------
GP = lambda y: .521 - .466 * (y - .541)
def garpu():
    L = lambda y, r, s, d=0: (s * .096, y, GP(y) + d, r)
    for s in (1, -1):
        pipa([L(.985, .0195, s), L(.800, .0195, s), L(.798, .0225, s), L(.600, .0225, s), L(.598, .0250, s), L(.577, .0250, s), L(.575, .0238, s), L(.568, .0238, s), L(.566, .0255, s), L(.541, .0255, s), L(.538, .022, s)], GARPU, 14, 'garpu'); pipa([L(.545, .0185, s), L(.400, .0185, s)], (.62, .62, .63, .16, .9), 12, 'garpu'); pipa([L(.415, .0205, s), L(.410, .0235, s), L(.345, .0245, s), L(.300, .0215, s), L(.275, .014, s)], PERAK, 12, 'kaki_garpu')
        putar((s * .096, .985, GP(.985)), (0, .906, -.422), [(0, .022), (.006, .022), (.009, .018), (.009, 1e-9)], KILAP, 14, 'garpu'); putar((s * .096, .994, GP(.994)), (0, .906, -.422), [(0, .010), (.004, .009), (.004, 1e-9)], (.05, .10, .40, .3, .6), 6, 'garpu')
        kulit([[(s * (.096 + a * 1.0), AD[0] + r * np.sin(t), AD[1] + r * np.cos(t)) for t in np.arange(12) * np.pi / 6] for a, r in ((-.020, .020), (-.014, .024), (.014, .024), (.019, .020))], PERAK, 'kaki_garpu'); putar((s * .114, *AD), (s, 0, 0), [(0, .0145), (.006, .0135), (.006, .008), (.001, .007), (.001, 1e-9)], BAJA, 10, 'as')
        lempeng(bulat([(.655, .320), (.640, .365), (.606, .400), (.596, .372), (.606, .345), (.632, .300)], .008), s * .082, s * .106, PERAK, .004, 'kaki_garpu')
    for y, d, m in ((.965, .040, RANGKA), (.775, .046, RANGKA)): a = GP(y); kulit([[(q[0], y + e, a - .466 * e + q[1]) for q in bulat([(-.126, .020, .02), (-.126, -.022, .02), (-.075, -.030, .012), (-.030, -d, .012), (.030, -d, .012), (.075, -.030, .012), (.126, -.022, .02), (.126, .020, .02), (.090, .030, .012), (.030, .012, .01), (-.030, .012, .01), (-.090, .030, .012)])] for e in (-.015, -.011, .011, .015)], m, 'segitiga')
    baut([(s * .126, .775 + e, GP(.775) + .012 - e * .4) for s in (1, -1) for e in (-.007, .008)], .0075, BAJA, .005); pipa([(0, .95, GP(.95) - .035, .027), (0, .76, GP(.76) - .035, .030)], RANGKA, 12, 'kepala'); pipa([(-.085, *AD, .010), (.085, *AD, .010)], BAJA, 8, 'as'); putar((0, .985, GP(.985) - .030), (0, .906, -.422), [(-.01, .020), (.006, .020), (.008, .017), (.008, .006), (.004, .005), (.004, 1e-9)], BAJA, 14, 'kepala')
    # caliper behind the right leg, hose, bracket
    P = bulat(sis([(622, 398), (640, 402), (649, 420), (646, 433), (634, 433), (622, 418)], .07), .008); lempeng(P, -.040, -.058, RANGKA, .004, 'kaliper'); lempeng(P, -.072, -.104, RANGKA, .006, 'kaliper'); [putar((-.103, *f(u, v, .1)[1:]), (-1, 0, 0), [(0, .014), (.005, .013), (.006, .009), (.006, 1e-9)], MESIN, 12, 'kaliper') for u, v in ((636, 409), (636, 424))]; lempeng(bulat(sis([(640, 398), (652, 392), (668, 415), (668, 424), (650, 424)], .09), .006), -.078, -.092, PERAK, .003, 'kaliper'); baut([(-.104, *f(u, v, .1)[1:]) for u, v in ((626, 403), (648, 418))], .007)
    selang([(-.095, *f(630, 400, .1)[1:]), (-.118, *f(622, 365, .11)[1:]), (-.112, *f(612, 338, .11)[1:]), (-.080, *f(598, 318, .08)[1:]), (-.05, .70, .40), (-.03, .80, .38)], .0046, KARET, 6)
    # mudguard: a pointed blade with a ridge, side plates down to the fork, a flap behind the wheel
    rr = garis([(62, .322), (70, .331), (88, .335), (108, .334), (135, .327), (168, .312)]); ww = garis([(62, .010), (65, .030), (72, .056), (86, .070), (110, .074), (145, .070), (168, .056)]); dd = garis([(62, .003), (74, .016), (92, .032), (118, .046), (150, .040), (168, .020)]); R = []
    for q in [62, 64, 68, 74, 82, 91, 100, 109, 118, 128, 140, 154, 168]: a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); t = np.array([-1, -.93, -.62, -.18, 0, .18, .62, .93, 1]); h = np.array([1, .45, .16, .03, -.03, .03, .16, .45, 1]); S = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, AD[0] + g * np.sin(a), AD[1] + g * np.cos(a)) for c, g in S + [(c * .96, g - .004) for c, g in reversed(S)]])
    kulit(R, PLASTIK, 'spatbor'); lipat(dict(a=f(652, 336, .076), b=f(684, 342, .076), c=f(693, 352, .080), d=f(700, 392, .086), e=f(684, 386, .086), g=f(664, 352, .082)), ['a b c g', 'g c d e'], PLASTIK, (0, .45, .62), b=.0025, tebal=.004, nama='penguat'); lipat(dict(a=(.078, *f(626, 344, .076)[1:]), b=(.080, *f(648, 350, .076)[1:]), c=(.084, *f(646, 372, .08)[1:]), d=(.080, *f(618, 366, .08)[1:])), ['a b c d'], KASAR, (0, .50, .50), b=.003, tebal=.01, nama='penguat')
    [bilah((s * .0772, *f(690 - 4, 333, .076)[1:]), (.003, .010, .036), HITAM, 'celah') for s in (1, -1)]

# ---------- handlebar: grips, switches, cups and levers of the donor on a tapered bar, mirrors ----------
def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DX, DY, DZ = -.062, -.0895, -.030  # against the place in gs.py
    for i, k in enumerate(d['k0']):
        s_ = K == i; u, g = np.unique(F[s_], return_inverse=True); P = V[u]; g = g.reshape(-1, 3)
        if np.ptp(P, axis=0).max() < .009: continue
        _, a, w = np.unique(np.round(P / .0025).astype(int), axis=0, return_index=True, return_inverse=True); g = w.ravel()[g]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; P, u = P[a], a; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] + s * (.021 + DX), P[:, 1] - .0035 + DY, P[:, 2] - (.038 if s > 0 else .046) + DZ]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=g.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        g = lambda x, y, z: (s * (x + DX), y + DY, z + DZ); T = kurva([g(.462, 1.2015, .162), g(.335, 1.199, .221), g(.250, 1.193, .258), (s * .145, 1.082, .250), (s * .095, 1.070, .254), (s * .045, 1.068, .255), (0, 1.068, .255)], 3); pipa([(*p, r) for p, r in zip(T, np.linspace(.0112, .0142, len(T)))], RANGKA, 10, 'stang'); pipa([(*g(.340, 1.199, .2185), .0165), (*g(.444, 1.201, .1705), .0165)], KARET, 10, 'gagang'); putar(g(.446, 1.2012, .1695), (s, 0, -.46), [(0, .0160), (.006, .0165), (.014, .0150), (.030, .0125), (.032, 1e-9)], RANGKA, 12, 'ujung_stang')
        P2 = lambda y, w: [(s * .042 + a * w, y, .262 - (y - 1.0) * .30 + b * w * 1.2) for a, b in bulat([(-1, -1), (1, -1), (1, 1), (-1, 1)], .3, 2)]; kulit([P2(.985, .015), P2(1.056, .0165)], RANGKA, 'jepit'); kotak((s * .042, 1.071, .254), (.034, .036, .046), -14, RANGKA, .006, 'jepit'); [putar((s * .042, 1.088, z), (0, 1, 0), [(0, .0062), (.004, .0058), (.004, .0034), (.001, .0034), (.001, 1e-9)], BAJA, 7, 'baut') for z in (.239, .273)]
        # mirror: rubber foot, bent stem, a six-sided head that is widest outside
        pipa([(s * .198, 1.105, .226, .0105), (s * .200, 1.140, .224, .0105), (s * .200, 1.143, .224, .0075)], KARET, 9, 'spion'); selang([(s * .200, 1.136, .224), (s * .202, 1.168, .222), (s * .220, 1.196, .214), (s * .285, 1.236, .186)], .0054, RANGKA, 6, 3); pipa([(s * .262, 1.222, .196, .0078), (s * .285, 1.237, .188, .0110), (s * .302, 1.247, .184, .0115)], PLASTIK, 8, 'spion')
        c = np.array([s * .352, 1.264, .163]); n = np.array([-s * .17, .03, -1.]); n /= np.linalg.norm(n); e = np.array([s * .95, .20, 0]); e -= n * (e @ n); e /= np.linalg.norm(e); v = np.cross(n, e); v *= np.sign(v[1]); H = bulat([(-.074, -.004, .008), (-.040, .036, .016), (.040, .042, .018), (.076, .012, .014), (.058, -.030, .016), (.010, -.043, .016), (-.048, -.032, .012)], .01, 4)
        O = lambda k, dn, gs=0, gy=0: [c + e * (a * k + gs) + v * (b * k + gy) + n * dn for a, b in H]; kulit([O(.42, -.036, -.010), O(.80, -.028, -.004), O(.98, -.010), O(1.0, .0), O(.975, .0045)], PLASTIK, 'spion'); kulit([O(.925, .0), O(.915, .0052)], (.5, .55, .6, .05, 1), 'cermin')
        selang([g(.215, 1.180, .295), (s * .120, 1.085, .360), (s * .065, 1.030, .400), (s * .040, .940, .360)], .0052, KARET, 4, 3); selang([g(.235, 1.200, .305), (s * .135, 1.115, .355), (s * .085, 1.040, .405), (s * .05, .930, .370)], .0040, KARET, 4, 3)

# ---------- tank: painted sides with a lower wing, grained cover on top with two rails, pad in front of the seat ----------
def tangki():
    o = (0, .85, .0); AA = [f(512, 181, .150), f(470, 180, .138), f(440, 183, .124), f(420, 195, .110), f(413, 204, .100)]; BB = [f(512, 206, .182), f(465, 204, .184), f(436, 210, .174), f(417, 217, .148), f(408, 222, .121)]; CC = [f(512, 262, .184), f(476, 242, .190), f(445, 236, .187), f(420, 246, .166), f(399, 258, .130)]
    from scipy.interpolate import PchipInterpolator as PI
    n = 8; t = np.linspace(0, 4, n + 1); rap = lambda A: PI(np.arange(5), np.array(A), axis=0)(t); r = [rap(L) for L in (AA, BB, CC)]; r.insert(1, r[0] * .45 + r[1] * .55 + [.006, 0, 0]); T = {f'{q}{i}': tuple(p) for q, L in zip('apbc', r) for i, p in enumerate(L)}; lipat(T, [f'{q}{i} {q}{i + 1} {w}{i + 1} {w}{i}' for q, w in ('ap', 'pb', 'bc') for i in range(n)], CAT, o, b=.0016, tebal=.006, lembut=17, nama='tangki')
    D = {f'c{i}': p for i, p in enumerate(CC)}; D.update(d0=f(509, 269, .176), d1=f(482, 259, .180), d2=f(447, 272, .176), d3=f(405, 286, .160), d4=f(380, 292, .146), d5=f(329, 294, .117), e5=f(350, 281, .120), e4=f(377, 272, .131)); lipat(D, ['c0 c1 d1 d0', 'c1 c2 d2 d1', 'c2 c3 d3 d2', 'c3 c4 e4 d4 d3', 'e4 e5 d5 d4'], CAT, o, b=.0028, tebal=.007, lembut=18, nama='sayap_tangki')
    # top cover: a skin with a hollow for the cap, over it two rails that run back beside the cap
    ta = [f(u, v, 0) for u, v in ((556, 172), (538, 170), (510, 174), (482, 174), (458, 176), (440, 185), (424, 196), (412, 205), (400, 217))]; lb = garis([(f(u, v, 0)[2], x) for u, v, x in ((556, 172, .118), (538, 170, .136), (510, 174, .148), (470, 180, .138), (440, 183, .124), (411, 206, .098), (400, 217, .090))]); tp = garis([(p[2], p[1]) for p in (AA + [f(556, 178, .13), f(400, 217, .09)])])
    bidang([[(lb(z) * k, y * (1 - k ** 2.4) + (tp(z) - .001) * k ** 2.4 - .010 * np.exp(-((z - .075) / .06) ** 2) * (k < .5), z) for _, y, z in ta] for k in (0, .33, .62, .86, 1)], 12, 7, TEKS, o, 'tangki_atas')
    R1 = dict(a=(.052, 1.030, .262), b=(.098, 1.022, .272), c=(.128, 1.010, .222), d=(.108, 1.012, .118), e=(.072, 1.006, .062), g=(.046, .996, .012), h=(.036, 1.020, .080), i=(.046, 1.044, .170), j=(.092, 1.040, .190), k=(.084, 1.032, .110), l=(.058, 1.022, .060), m=(.060, 1.046, .230), n=(.096, 1.038, .240)); lipat(R1, ['m n j i', 'i j k h', 'h k l', 'l g h', 'n c d j', 'j d k', 'k d e l', 'l e g', 'm i a', 'n b c', 'a b n m'], KASAR, (.07, .98, .13), b=.0028, tebal=.004, lapis=False, lembut=18, nama='rel_tangki'); kotak((0, 1.026, .222), (.11, .022, .070), 6, KASAR, .006, 'rel_tangki')
    lipat(dict(a=(.112, 1.0245, .245), b=(.128, 1.0135, .215), c=(.112, 1.0190, .150), d=(.098, 1.0310, .175)), ['a b c d'], HITAM, (.07, .95, .15), b=.001, tebal=.002, lapis=False, nama='celah'); [balok([(.095, 1.036 - .006 * i, .225 - .026 * i, .003, .003), (.129, 1.013 - .002 * i, .214 - .026 * i, .003, .003)], KASAR, 'kisi') for i in range(3)]
    n = np.array([0, .985, .17]); n /= np.linalg.norm(n); c = (0, 1.027, .075); putar(c, n, [(-.012, .047), (.003, .046), (.006, .043), (.006, .036)], RANGKA, 20, 'tutup_tangki'); putar(c, n, [(.0055, .036), (.0070, .035), (.0072, .014), (.0085, .013), (.0085, 1e-9)], MESIN, 20, 'tutup_tangki'); [putar((.0405 * np.cos(a), 1.0335 - .0405 * np.sin(a) * .17, .075 + .0405 * np.sin(a)), n, [(0, .0032), (.0012, 1e-9)], BAJA, 5, 'baut') for a in np.arange(4) * np.pi / 2 + .8]
    B = dict(a0=f(411, 206, 0), a1=f(388, 222, 0), a2=f(381, 239, 0), a3=f(385, 262, 0), t1=(.099, *f(412.5, 205, .099)[1:]), t2=(.128, *f(398, 259, .128)[1:]), s1=f(391, 223, .070), s2=f(384, 246, .082), s3=f(388, 264, .100), q=f(408, 222, .119)); lipat(B, ['a0 t1 s1 a1', 't1 q s2 s1', 'q t2 s3 s2', 'a1 s1 s2 a2', 'a2 s2 s3 a3'], TEKS, (0, .85, .10), utuh=True, b=.003, tebal=.008, lembut=34, nama='bantalan')
    # grained knee cover between tank and frame
    K = dict(a=f(331, 296, .117), b=f(380, 295, .146), c=f(447, 275, .172), d=f(483, 262, .176), e=f(508, 271, .172), g=f(466, 300, .150), h=f(402, 341, .138), i=f(384, 343, .134), j=f(331, 306, .118), k=f(440, 300, .166), l=f(388, 320, .150)); lipat(K, ['a b l j', 'b c k l', 'c d k', 'd e g k', 'k g h l', 'l h i j'], TEKS, (0, .68, .0), b=.003, tebal=.006, lembut=16, nama='tutup_lutut'); lipat(dict(a=f(406, 330, .1475), b=f(414, 319, .1545), c=f(462, 295, .1590), d=f(456, 303, .1530)), ['a b c d'], HITAM, (0, .68, 0), b=.001, tebal=.002, lapis=False, nama='celah'); baut([(s * .1375, *f(394, 330, .138)[1:]) for s in (1, -1)], .010, RANGKA)
    kotak((0, .76, -.02), (.18, .16, .36), 0, HITAM, .02, 'rongga')

# ---------- seat in one piece with a step ----------
def jok():
    P = [(383, 237, 266, .078, .100), (376, 236, 268, .086, .112), (362, 238, 273, .098, .120), (345, 241, 275, .110, .128), (325, 242, 268, .120, .134), (305, 239, 261, .126, .136), (292, 230, 257, .124, .134), (280, 218, 253, .116, .130), (270, 211.5, 249, .108, .128), (260, 209, 243, .104, .126), (240, 207.5, 235, .100, .118), (215, 206, 226, .090, .106), (198, 204.5, 219, .076, .090), (188, 204, 214, .062, .074), (184, 205, 211, .046, .056)]
    T = np.array([[f(u, a, 0)[2], f(u, a, 0)[1], f(u, b, .11)[1], w, w2] for u, a, b, w, w2 in P]); g = [garis([tuple(q) for q in T[:, [0, i]]]) for i in range(1, 5)]; R = []; zz = np.unique(np.concatenate([T[:, 0], (T[1:, 0] + T[:-1, 0]) / 2]).round(4))
    for z in zz: t, b, a, c = (q(z) for q in g); h = t - b; k = [(0, t), (a * .45, t - .002), (a * .78, t - .008), (a * .95, t - .024), (a * 1.02, t - .024 - .22 * h), (c, b + .22 * h), (c, b + .004), (c * .5, b)]; R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok')

# ---------- tail: side panels, grab rails, lamp, plate carrier ----------
def ekor():
    J = dict(r0=(0, .943, -.905), r=(.050, .936, -.892), s=(.078, .905, -.835), t=(.150, .846, -.560), u=(.150, .800, -.470), v=(.128, .735, -.300), l0=(0, .868, -.850), l1=(.030, .872, -.858), l2=f(200, 250, .092), l3=f(226, 263, .108), l4=f(252, 281, .112), l5=f(290, 298, .114), l6=f(331, 306, .118), k=(.140, .852, -.660), k2=f(246, 277, .124), k3=f(222, 240, .140), w=f(352, 283, .118), a=(.110, .917, -.700), b=(.134, .858, -.560))
    lipat(J, ['r s a', 's k a', 'a k t b', 's l1 l2 k3 k', 'k k3 t', 'l2 l3 k3', 'k3 l3 l4 k2', 'k3 k2 u t', 'k2 l4 l5 v u', 'v l5 l6 w'], KASAR, (0, .84, -.60), b=.0025, tebal=.006, lembut=26, nama='ekor')
    lipat({k: J[k] for k in ('l1', 'l2', 'l3', 'l4', 'l5', 'l0')} | dict(m=(0, .80, -.70), n=(0, .73, -.54), p=(0, .70, -.44)), ['l0 l1 l2 m', 'l2 l3 n m', 'l3 l4 p n', 'l4 l5 p'], KASAR, (0, .90, -.65), utuh=True, b=.002, tebal=.004, lapis=False, nama='bawah_ekor'); kotak((0, .815, -.60), (.17, .06, .36), 12, HITAM, .02, 'rongga')
    lipat(dict(a=f(183, 221, .1175), b=f(256, 241, .1535), c=f(262, 246, .1530), d=f(222, 236, .1440)), ['a b c d'], ABU, (0, .84, -.6), b=.001, tebal=.004, lapis=False, nama='garis'); cap((.137, *f(263, 262, .137)[1:]), (1, .1, -.2), [(-.004, .011), (.004, .0105), (.005, .008), (.003, 1e-9)], ALU, 10, 'kunci', (1,))
    # two grab rails, flat and pointed
    balok([(.063, .969, -.912, .004, .002), (.066, .966, -.890, .010, .005), (.079, .956, -.820, .013, .007), (.094, .936, -.740, .014, .010), (.104, .912, -.680, .012, .012), (.108, .885, -.640, .010, .012)], RANGKA, 'behel'); balok([(.100, .920, -.700, .010, .010), (.060, .915, -.720, .012, .010), (.0, .912, -.73, .012, .010)], RANGKA, 'behel')
    # lamp: a red wedge whose glass runs round both corners, a clear chevron in the middle
    lipat(dict(a0=(0, .938, -.918), a=(.040, .930, -.902), b=(.080, .904, -.828), c=(.060, .888, -.838), d=(.022, .876, -.866), d0=(0, .873, -.872), e=(.030, .906, -.898), e0=(0, .908, -.908), k=(.060, .902, -.866)), ['a0 a e e0', 'a b k e', 'b c k', 'c d e k', 'd d0 e0 e'], MERAH, (0, .905, -.78), utuh=True, b=.0018, tebal=.008, lembut=30, nama='lampu_belakang'); lipat(dict(a0=(0, .926, -.9175), a=(.012, .918, -.9120), b=(.030, .894, -.8900), c=(.017, .890, -.8900), d0=(0, .912, -.9130)), ['a0 a b c d0'], (.55, .20, .18, .12, .2), (0, .905, -.78), utuh=True, b=.0008, tebal=.004, lapis=False, nama='lampu_belakang')
    # plate carrier: an arm under the tail that widens to a blade
    P = kurva([(-.690, .770), (-.780, .795), (-.840, .792), (-.900, .735), (-.960, .660), (-1.015, .595), (-1.066, .538)], 2); w = np.interp(np.arange(len(P)), [0, 4, 6, 8, 12], [.060, .064, .085, .085, .030]); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; q = np.column_stack([d[:, 1], -d[:, 0]]) * .005
    kulit([[(k * a, p[1] + e * c[1], p[0] + e * c[0]) for k, e in ((-1, .6), (-.94, 1), (.94, 1), (1, .6), (1, -2.4), (.93, -2.4), (.93, -1), (-.93, -1), (-.93, -2.4), (-1, -2.4))] for p, a, c in zip(P, w, q)], PLASTIK, 'gantungan'); kotak((0, .812, -.868), (.10, .030, .03), 0, PLASTIK, .005, 'gantungan'); kotak((0, .652, -.980), (.070, .030, .014), 40, PLASTIK, .002, 'mata_kucing'); kotak((0, .653, -.986), (.060, .022, .010), 40, (.62, .10, .02, .16, 0), .002, 'mata_kucing')
    for s in (1, -1):
        pipa([(s * .035, .812, -.862, .0095), (s * .088, .812, -.866, .0085)], KARET, 7, 'sein'); H = lambda k, d: [(s * (.122 + a * k), .812 + b * k, -.868 - d) for a, b in ((-.038, 0), (-.029, .0145), (.026, .0145), (.038, .003), (.029, -.0145), (-.026, -.0145))]; kulit([H(.55, -.020), H(1.0, -.007), H(1.0, .008), H(.94, .010)], PLASTIK, 'sein'); kulit([H(.86, .006), H(.84, .0125), H(.70, .0145)], (.52, .47, .40, .12, .25), 'sein'); kotak((s * .122, .812, -.8817), (.010, .011, .003), 0, AMBER, .001, 'sein')

# ---------- frame: black tubes, pivot plates, foot rests, stands ----------
def rangka():
    pipa2([(*f(514, 267, .118), .0155), (*f(450, 306, .124), .0155), (*f(398, 338, .122), .0155), (*f(383, 352, .118), .0165)], RANGKA, 9, 'rangka'); pipa2([(*f(497, 284, .110), .0120), (*f(440, 320, .116), .0120), (*f(400, 350, .114), .0120)], RANGKA, 8, 'rangka'); pipa2([(*f(262, 281, .098), .0110), (*f(300, 301, .108), .0125), (*f(345, 326, .112), .0125), (*f(388, 347, .112), .0125)], RANGKA, 8, 'rangka')
    P = bulat(sis([(372, 338), (396, 338), (412, 350), (409, 366), (395, 372), (388, 386), (393, 402), (408, 420), (420, 441), (402, 447), (384, 430), (374, 404), (368, 376)], .12), .008); dua(P, .092, .124, RANGKA, .007, 'pelat_ayun'); dua(bulat(sis([(384, 356), (402, 352), (400, 364), (388, 376)], .12), .005), .1235, .1280, KASAR, .002, 'pelat_ayun', False); cap((.122, *f(403, 388, .12)[1:]), (1, 0, 0), [(-.02, .024), (.006, .024), (.010, .021), (.010, .012), (.007, .010), (.007, 1e-9)], RANGKA, 16, 'poros'); pipa([(-.12, *f(403, 388, .12)[1:], .016), (.12, *f(403, 388, .12)[1:], .016)], RANGKA, 8, 'poros')
    # rider's foot rests: a light plate with an open arm, peg, pedals
    X0 = .136; dua(bulat(sis([(333, 361), (342, 363), (352, 370), (362, 385), (377, 408), (371, 412), (357, 401), (343, 390), (336, 374)], X0), .004), X0 - .004, X0 + .004, PERAK, .0025, 'pijakan'); dua(bulat(sis([(348, 373), (351, 373), (360, 391), (358, 394)], X0), .002), X0 + .0035, X0 + .0046, HITAM, .0003, 'celah', False)
    for a, b, h in (((361, 393), (384, 391), .0052), ((384, 392), (396, 418), .0052), ((368, 403), (396, 420), .0060)): balok([(*f(*a, X0), .0048, h * 1.45), (*f(*b, X0), .0048, h * 1.45)], PERAK, 'pijakan')
    cap(f(384, 392, X0), (1, 0, 0), [(-.02, .0125), (.006, .0125), (.007, .008), (.004, .007), (.004, 1e-9)], PERAK, 10, 'baut'); cap(f(395, 419, X0), (1, 0, 0), [(-.02, .0125), (.006, .0125), (.007, .008), (.004, .007), (.004, 1e-9)], PERAK, 10, 'baut'); y, z = .318, -.238
    dua(bulat(sis([(360, 402), (374, 406), (378, 424), (372, 434), (362, 430)], X0), .004), X0 - .004, X0 + .003, PERAK, .002, 'pijakan')
    for s in (1, -1):
        kotak((s * .156, y - .002, z), (.040, .026, .032), 0, PERAK, .004, 'pijakan'); balok([(.165, y, z, .012, .008), (.245, y + .003, z - .008, .011, .007)], ALU, 'pijakan', (s,)); kotak((s * .212, y + .008, z - .004), (.078, .012, .034), 0, KARET, .003, 'pijakan'); [bilah((s * (.184 + .014 * i), y + .0148, z - .004), (.006, .003, .030), KARET, 'pijakan') for i in range(5)]
    pipa([(-.150, .300, -.215, .0090), (-.160, .286, -.150, .0065), (-.166, .290, -.095, .0065)], ALU, 6, 'tuas'); kotak((-.182, .295, -.090), (.044, .009, .026), 0, ALU, .002, 'tuas'); putar((-.150, .300, -.215), (-1, 0, 0), [(-.02, .014), (.008, .014), (.010, .009), (.010, 1e-9)], BAJA, 10, 'tuas'); pipa([(.150, .300, -.215, .0085), (.160, .296, -.150, .0065), (.164, .300, -.095, .0065)], ALU, 6, 'tuas'); pipa([(.160, .301, -.094, .0082), (.200, .301, -.092, .0082)], KARET, 7, 'tuas'); batang((.156, .300, -.19), (.118, .345, -.09), .0042, BAJA, sisi=(1,))
    # passenger's foot rests: a cast fork on two bolts with the peg folded up
    a, b, c = (.141, .640, -.417), (.141, .598, -.348), (.182, .497, -.463)
    for p in (a, b): batang((.105, *p[1:]), p, .012, RANGKA); cap(p, (1, 0, 0), [(-.006, .0135), (.006, .0135), (.007, .009), (.004, .008), (.004, 1e-9)], PERAK, 10, 'baut'); balok([(*p, .0070, .0115), (*(np.array(p) * .5 + np.array(c) * .5), .0065, .0092), (*c, .0075, .0110)], PERAK, 'pijakan_belakang')
    batang(f(311, 322, .145), f(303, 334, .160), .0050, PERAK); cap(c, (1, 0, 0), [(-.012, .013), (.012, .013), (.013, .008), (.013, 1e-9)], PERAK, 10, 'pijakan_belakang'); balok([(.188, .512, -.470, .010, .006), (.192, .560, -.512, .013, .007), (.192, .606, -.556, .012, .006)], PERAK, 'pijakan_belakang'); balok([(.200, .530, -.480, .0045, .0040), (.2045, .596, -.540, .0045, .0040)], KARET, 'pijakan_belakang')
    pipa([(.100, .265, -.145, .013), (.118, .236, -.190, .0105), (.124, .222, -.330, .0095)], RANGKA, 8, 'standar'); kotak((.126, .218, -.345), (.030, .010, .045), 0, RANGKA, .002, 'standar'); kotak((.098, .268, -.135), (.030, .050, .050), 0, RANGKA, .005, 'standar')
    kotak((0, .60, -.27), (.12, .20, .10), 8, HITAM, .02, 'rongga')

# ---------- engine: block of xsr.py moved up, brackets, cooler, guard plate ----------
def mesin():
    i0 = len(out); X.mesin(); L = [p for p in out[i0:] if p['name'] not in ('bak', 'radiator', 'kisi_radiator')]; del out[i0:]; ter = np.array([0, .050, .004])
    for p in L:
        lo, hi = p['V'].min(0), p['V'].max(0)
        if p['name'] in ('kotak', 'bubut', 'selang') and hi[2] > .24: continue  # what belongs to the cooler of that bike
        p['V'] = p['V'] * [.78, 1, 1] + ter
        if p['name'] == 'baut' and (lo[1] < .235 or lo[2] > .18): continue  # bolts of the pan that is left out
        out.append(p)
    HK = (.034, .033, .033, .40, .5)
    for p in L: p['mat'] = HK if p['mat'] in (X.MESIN2,) else p['mat']
    c = np.array([-.1275, .420, -.008]); [kotak(c + [0, .070 * np.sin(a), .070 * np.cos(a)], (.010, .007, .018), -np.degrees(a), HK, .002, 'kopling') for a in np.radians(np.arange(6) * 60 + 30)]  # ribs on the rim of the clutch cover
    putar((-.092, *f(418, 401, .12)[1:]), (-1, 0, 0), [(0, .024), (.030, .023), (.034, .017), (.030, .013), (.030, 1e-9)], HK, 16, 'pompa')
    # light brackets that hold the engine to the frame
    for q in (((514, 341), (536, 334), (540, 341), (530, 358), (518, 388), (508, 391), (507, 383), (518, 366)),): dua(bulat(sis(q, .118), .005), .112, .122, PERAK, .003, 'braket')
    dua(bulat(sis([(522, 348), (529, 345), (526, 356), (521, 362)], .118), .002), .1215, .1228, HITAM, .0003, 'celah', False)
    for u, v in ((535, 339), (519, 345), (514, 387)): cap(f(u, v, .12), (1, 0, 0), [(-.004, .0125), (.006, .012), (.007, .008), (.004, .007), (.004, 1e-9)], BAJA, 9, 'baut')
    batang(f(535, 339, .108), (.095, .70, .22), .014, RANGKA)
    # cooler between the shrouds, tilted like the fork
    a = 14; c = np.array([0, .655, .368]); ey, ez = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); tt = lambda x, y, z: c + np.array([x, 0, 0]) + ey * y + ez * z
    kotak(c, (.190, .180, .026), a, (.10, .10, .105, .5, .5), .003, 'radiator'); p = _isi('kisi_radiator', [tt(*q) for q in ((-.088, -.082, .0140), (.088, -.082, .0140), (.088, .082, .0140), (-.088, .082, .0140))], [[0, 1, 2], [0, 2, 3]], (.55, .55, .57, .5, .35), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]]); [kotak(tt(s * .098, 0, .001), (.020, .186, .034), a, (.10, .10, .105, .5, .5), .005, 'radiator') for s in (1, -1)]; selang([tt(-.095, -.075, -.01), (-.115, .530, .30), (-.112, .47, .24), (-.108, .42, .16)], .0110, KARET, 8); selang([tt(.095, .070, -.01), (.110, .68, .29), (.095, .64, .22)], .0110, KARET, 8); kotak((0, .77, .36), (.22, .06, .05), a, HITAM, .01, 'rongga')
    # guard plate: folded light sheet, kinked sides, a dark mouth in front
    A = dict(a=f(416, 415, .126), a2=f(420, 426, .126), b=f(500, 413, .132), c=f(515, 397, .131), d=f(533, 372, .124), e=f(558, 353, .084), g=f(561, 384, .070), h=f(546, 424, .068), i=f(495, 457, .066), j=f(462, 458, .084), l=f(439, 440, .114), k=f(532, 408, .118), k2=f(541, 377, .108), m=f(488, 446, .106))
    lipat(A, ['a b m l a2', 'b c k m', 'c d k2 k', 'd e k2', 'k2 e g', 'k k2 g h', 'm k h i', 'l m i j'], PELAT, (0, .40, .05), b=.0032, tebal=.005, lembut=18, belakang=KASAR, nama='pelat_mesin')
    U = dict(h=A['h'], i=A['i'], j=A['j'], g=A['g'], h0=(0, *f(548, 424, 0)[1:]), i0=(0, *f(495, 458, 0)[1:]), j0=(0, *f(462, 460, 0)[1:]), g0=(0, *f(560, 392, 0)[1:])); lipat(U, ['h0 h i i0', 'i0 i j j0', 'g0 g h h0'], PELAT, (0, .45, .05), utuh=True, b=.003, tebal=.005, lembut=30, nama='pelat_mesin'); kotak((0, .46, .285), (.13, .12, .012), 8, HITAM, .004, 'mulut')
    for u in (0, 11.5, 23): lipat(dict(a=f(435.5 + u, 421.2, .1290), b=f(441 + u, 421.2, .1292), c=f(455.5 + u * 1.08, 434, .1195), d=f(449.5 + u * 1.08, 434, .1190)), ['a b c d'], HITAM, (0, .40, .05), b=.0008, tebal=.0025, lapis=False, nama='celah')
    lipat(dict(a=f(537, 385, .1170), b=f(540, 383, .1150), c=f(542, 403, .1130), d=f(540.5, 402, .1140)), ['a b c d'], HITAM, (0, .40, .05), b=.0008, tebal=.0025, lapis=False, nama='celah'); cap(f(421, 420.5, .128), (1, 0, 0), [(-.004, .0105), (.004, .010), (.0045, .006), (.002, 1e-9)], BAJA, 9, 'baut')

# ---------- swingarm, chain, shock absorber, inner mudguard ----------
def lengan():
    PV = f(403, 388, .1)[1:]
    for s in (1, -1): pita([(-.165, .462, -.165, .378, s * .098), (-.250, .455, -.250, .360, s * .108), (-.400, .412, -.400, .322, s * .116), (-.560, .352, -.560, .285, s * .118), (-.690, .338, -.690, .278, s * .118), (-.722, .325, -.722, .290, s * .117)], .026, RANGKA, .006, nama='lengan'); kotak((s * .119, *AB), (.008, .040, .060), 0, BAJA, .003, 'as_belakang'); putar((s * .122, *AB), (s, 0, 0), [(0, .0165), (.008, .0165), (.008, .010), (.013, .009), (.013, 1e-9)], ALU, 6, 'as_belakang'); lempeng(bulat([(-.640, .322), (-.560, .336), (-.460, .366), (-.470, .350), (-.560, .312), (-.640, .302)], .006), s * .1175, s * .1190, (.030, .030, .031, .5, .2), .0005, 'lengan', False)
    kotak((0, .415, -.262), (.20, .10, .06), 0, RANGKA, .01, 'lengan'); pipa([(-.115, *AB, .011), (.115, *AB, .011)], BAJA, 8, 'as_belakang')
    # chain with both sprockets
    S0.rantai(((AB[0], AB[1], .094), (.392, -.105, .032), .088)); t = np.arange(76) * 2 * np.pi / 76; ge = [(AB[1] + r * np.cos(a), AB[0] + r * np.sin(a)) for a, r in zip(t, np.tile([.0935, .0985], 38))]; lempeng(np.array(ge), .0855, .0905, (.33, .32, .30, .40, .75), .0005, 'gir')['roda'] = AB; putar((.0905, *AB), (1, 0, 0), [(.0003, .078), (.0008, .077), (.0008, .058), (.0003, .057)], HITAM, 30, 'gir')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5; q = lambda r, b: (AB[1] + r * np.cos(a + b), AB[0] + r * np.sin(a + b)); lempeng(np.array([q(.050, -.17), q(.083, -.10), q(.083, .10), q(.050, .17)]), .0902, .0920, (.33, .32, .30, .40, .75), .0004, 'gir', False)['roda'] = AB; c = q(.050, 0); putar((.0915, c[1], c[0]), (1, 0, 0), [(0, .0078), (.006, .007), (.006, 1e-9)], ALU, 6, 'baut')['roda'] = AB
    putar((.055, *AB), (1, 0, 0), [(0, .040), (.032, .040), (.0365, .056), (.0370, .040), (.044, .028), (.044, 1e-9)], PELEK, 18, 'tromol')['roda'] = AB
    lipat(dict(a=(.118, .478, -.300), b=(.118, .420, -.300), c=(.118, .425, -.520), d=(.112, .407, -.760), e=(.112, .418, -.770), g=(.116, .452, -.520), h=(.120, .452, -.400)), ['a b h', 'h b c g', 'g c d e'], PLASTIK, (0, .43, -.5), b=.002, tebal=.014, sisi=(1,), nama='tutup_rantai')
    sabuk(AB, 26, 92, 11, garis([(26, .330), (60, .331), (92, .336)]), garis([(26, .056), (36, .080), (80, .084), (92, .070)]), garis([(26, .02), (45, .052), (92, .03)]), KASAR, 'spatbor_dalam')
    A, B = np.array([0, .640, -.215]), np.array([0, .395, -.285]); d = (B - A) / np.linalg.norm(B - A); q = lambda t, r: (*(A + (B - A) * t), r); pipa([q(0, .015), q(.12, .015), q(.13, .030), q(.18, .030), q(.19, .016), q(.62, .016), q(.63, .010), q(.86, .010), q(.87, .028), q(.92, .028), q(.93, .014), q(1, .014)], RANGKA, 9, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 43); pipa([(*(A + (B - A) * (.18 + .69 * a) + .034 * (u * np.cos(b) + v * np.sin(b))), .0068) for a, b in zip(t, t * 6 * 2 * np.pi)], MERAHPER, 4, 'per')
    # rear caliper over the disc, with its bracket and hose
    P = bulat([(-.590, .395), (-.560, .372), (-.545, .325), (-.566, .306), (-.592, .322), (-.612, .362)], .010); lempeng(P, -.060, -.076, RANGKA, .004, 'kaliper'); lempeng(P, -.086, -.112, RANGKA, .006, 'kaliper'); putar((-.111, .350, -.578), (-1, 0, 0), [(0, .016), (.005, .015), (.006, 1e-9)], MESIN, 12, 'kaliper'); selang([(-.100, .392, -.585), (-.112, .430, -.500), (-.110, .455, -.380), (-.095, .44, -.26)], .0042, KARET, 4)

# ---------- exhaust: pipe under the engine, a box before the rear wheel, one silencer that rises on the right ----------
def knalpot():
    HP = (.026, .026, .028, .46, .45); P = kurva([(-.040, .530, .215), (-.048, .505, .262), (-.056, .440, .282), (-.060, .350, .262), (-.062, .285, .215), (-.066, .250, .130), (-.070, .240, .030), (-.076, .238, -.035)], 3); pipa([(*p, .0170) for p in P], HP, 9, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(0, .028), (.010, .028), (.010, .017)], BAJA, 12, 'klem')
    pipa([(-.074, .238, -.020, .0180), (-.077, .234, -.045, .0265), (-.080, .232, -.060, .0300), (-.086, .231, -.135, .0300), (-.090, .232, -.155, .0265), (-.094, .234, -.170, .0215)], HP, 14, 'ruang_knalpot')
    P = kurva([(-.092, .234, -.160), (-.106, .234, -.215), (-.128, .238, -.262), (-.150, .254, -.300)], 3); pipa([(*p, .0205) for p in P], HP, 10, 'pipa_knalpot')
    A, B = np.array([-.158, .262, -.312]), np.array([-.221, .523, -.728]); d = (B - A) / np.linalg.norm(B - A); l = np.linalg.norm(B - A); u = np.array([-1., 0, 0]); u -= d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); v *= np.sign(v[1])
    K8 = bulat([(-.62, -1, .1), (.50, -1, .12), (1, -.42, .12), (1, .38, .12), (.46, 1, .12), (-.66, 1, .1), (-1, .5, .1), (-1, -.5, .1)], .1, 2); O = lambda t, k, a=.054, b=.0615, gu=0, gv=0: [A + d * t + u * (p[0] * a * k + gu) + v * (p[1] * b * k + gv) for p in K8]
    HM = (.021, .021, .0225, .50, .2); putar(A - d * .022, d, [(-.004, .0245), (.010, .0245), (.016, .021)], BAJA, 12, 'klem'); kulit([O(-.018, .42), O(.030, .72, gv=-.002), O(.085, .92), O(.150, 1.0), O(l - .012, 1.04), O(l - .006, 1.02)], HM, 'knalpot')
    kulit([O(l - .008, 1.05), O(l - .004, 1.075), O(l + .022, 1.075), O(l + .046, .86, gv=.004), O(l + .050, .74, gv=.005), O(l + .036, .66, gv=.005), O(l + .034, .30, gv=.005)], (.36, .355, .35, .34, .62), 'ujung_knalpot'); q = A + d * (l + .038) + v * .005; putar(q, d, [(0, .024), (.013, .024), (.014, .021), (-.02, .020), (-.02, 1e-9)], BAJA, 14, 'ujung_knalpot')
    e = lambda t, a, b, h=0: A + d * t + u * (.054 * a + h) + v * (.0615 * b); lipat({k: tuple(p * [-1, 1, 1]) for k, p in dict(a=e(l + .008, 1.075, -.20, .0006), b=e(l + .008, 1.075, .20, .0006), c=e(l + .020, 1.075, .10, .0006), d=e(l + .020, 1.075, -.24, .0006)).items()}, ['a b c d'], HITAM, (.15, .45, -.6), b=.0006, tebal=.002, sisi=(-1,), lapis=False, nama='celah')
    # shield over the upper outer edge, folded, from the box to two thirds of the silencer
    s1 = {k: tuple(e(t, a, b, h) * [-1, 1, 1]) for k, (t, a, b, h) in dict(a=(.000, .55, -.30, .010), b=(.030, .95, -.62, .012), c=(.120, 1.04, -.55, .012), d=(.175, 1.04, -.05, .012), g=(.330, 1.04, .12, .010), h=(.440, 1.02, .40, .006), i=(.420, .62, 1.10, .0), j=(.300, .52, 1.20, .0), k=(.140, .42, 1.12, .0), m=(.030, .25, .85, .0), n=(.330, .98, .62, .012), o=(.170, .98, .58, .013), p=(.060, .85, .42, .012)).items()}
    lipat(s1, ['a b p', 'b c d o p', 'a p m', 'p o k m', 'd g n o', 'o n j k', 'g h n', 'n h i j'], (.040, .040, .042, .50, .1), (.17, .42, -.55), b=.0028, tebal=.004, sisi=(-1,), lembut=20, nama='tameng'); putar(e(.032, 1.0, -.30, .012), u, [(-.004, .0085), (.004, .008), (.004, 1e-9)], ALU, 8, 'baut')
    pipa([(-.190, .470, -.520, .008), (-.172, .500, -.470, .008)], RANGKA, 6, 'gantungan_knalpot')

# ---------- picture ----------
MERAHCAT, GELAPCAT, TERANGCAT = (.430, .0085, .0085), (.040, .041, .045), (.240, .243, .250)
_p = lambda L, x: [f(u, v, x)[1:] for u, v in L]
LUKIS = [  # the livery: shapes in pixels of the side photograph on the plane |x|, plain bands without words
    (GELAPCAT, _p([(396, 262), (402, 250), (445, 224), (492, 246), (484, 252), (446, 238), (409, 262), (398, 270)], .185)), (TERANGCAT, _p([(336, 291), (351, 283), (378, 274), (402, 263), (446, 243), (478, 256), (447, 268), (405, 281), (380, 288)], .165)), (GELAPCAT, _p([(352, 284), (366, 278), (374, 288), (358, 290.5)], .13)), (GELAPCAT, _p([(420, 256), (430, 251.5), (424, 276), (412, 280)], .17)), (MERAHCAT, _p([(400, 265), (404, 263), (398, 284), (393, 285)], .16))]  # none on the strip beside the nose: it faces forward, and the chart is drawn from the side
def gambar():  # tread, disc, cooler and the tile of all plain parts as in tools/srgt.py; the chart of the paint and the headlamp are drawn here
    lama = G0.gambar(); g = np.random.default_rng(150); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); G = lin(lama)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar):
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; warna = np.ones((h, w, 3)) * MERAHCAT; k = 4
    for c, P in LUKIS: im = Image.new('L', (w * k, h * k), 0); ImageDraw.Draw(im).polygon([(((z - ZP) * SKALA + 4) * k, ((YP - y) * SKALA + 4) * k) for y, z in P], fill=255); a = np.asarray(im.resize((w, h), Image.LANCZOS), float)[..., None] / 255; warna = warna * (1 - a) + np.array(c) * a
    d = landai(.78, .56, yy) * (.16 + .08 * bising(h, w, 40) + .06 * bising(h, w, 12)); d = np.clip(d + .14 * np.clip(bising(h, w, 3) - 1.4 + 1.2 * d, 0, 1) * landai(.85, .60, yy), 0, .5)[..., None]; r = np.exp(.022 * bising(h, w, 30) + .014 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(-.05, .80, .06, .04, 46, 26, .3, .5, .42) + titik(.05, .90, .06, .04, 24, 22, .4, .4, .36) + titik(.30, .66, .04, .05, 30, 18, 1.0, .5, .40); T = titik(.40, .78, .06, .06, 46, 4, 0, 1.5, .8) + titik(.30, .60, .03, .04, 30, 5, 0, 1.5, .7); s = np.clip(gores(h, w, S, .5) * .5 + gores(h, w, T, .9) * .6, 0, .6)[..., None]
    warna = warna * r[..., None]; warna = warna * (1 - d) + np.array([.150, .120, .088]) * d * .8; warna = warna * (1 - s) + (warna * .5 + .10) * s; G[y0:y1, x0:x1] = np.clip(warna * DASAR / np.array(CAT[:3]), 0, 1)
    # the headlamp from the front: 1080 pixels a metre, x to the right as seen from ahead
    x0, y0, x1, y1 = PETAK['lampu']; h, w = y1 - y0, x1 - x0; k = 6; im = Image.new('RGB', (w * k, h * k), (16, 17, 19)); dr = ImageDraw.Draw(im); T = lambda L: [((108 + x * 1080) * k, (6 + (1.052 - y) * 960) * k) for x, y in L]; cer = lambda L: L + [(-x, y) for x, y in L[::-1]]; tb = lambda L, c: [dr.polygon(T(L), fill=c), dr.polygon(T([(-x, y) for x, y in L]), fill=c)]
    dr.polygon(T(cer(LAMPU)), fill=(150, 156, 164)); dr.polygon(T(cer([(0, 1.012), (.040, 1.021), (.074, 1.030), (.071, 1.018), (.058, .990), (0, .984)])), fill=(226, 230, 236)); dr.polygon(T(cer([(0, 1.006), (.034, 1.012), (.064, 1.012), (.061, 1.000), (.047, .966), (0, .962)])), fill=(14, 15, 17)); dr.polygon(T(cer([(0, .944), (.030, .951), (.043, .954), (.033, .921), (.018, .915), (0, .912)])), fill=(14, 15, 17))
    for i in range(11):  # upright mirrors behind the glass, bright and dark in turn
        a = -.052 + .0104 * i; z = 1 - .25 * abs(a) / .05; q = np.interp(abs(a), [0, .061], [.964, 1.002]); [dr.polygon(T([(a - .0036, y1_), (a + .0036, y1_), (a + .0033, y0_), (a - .0033, y0_)]), fill=c) for y1_, y0_, c in ((1.006, .990, (188, 176, 138) if i % 2 else (120, 124, 128)), (.987, max(q, .968), (150, 142, 116) if i % 2 == 0 else (84, 88, 92))) if y1_ - y0_ > .004]
    for i in range(7): a = -.030 + .010 * i; [dr.polygon(T([(a - .0034, y1_), (a + .0034, y1_), (a + .0030, y0_), (a - .0030, y0_)]), fill=c) for y1_, y0_, c in ((.947, .934, (182, 172, 136) if i % 2 == 0 else (110, 114, 118)), (.931, max(.917, .914 + abs(a) * .2), (140, 134, 112) if i % 2 else (80, 84, 88)))]
    dr.polygon(T(cer([(0, .957), (.040, .969), (.058, .976), (.053, .962), (.038, .957), (0, .946)])), fill=(236, 240, 245)); dr.polygon(T([(0, .952), (.009, .944), (0, .933), (-.009, .944)]), fill=(196, 200, 206)); dr.polygon(T([(0, .948), (.0055, .9435), (0, .937), (-.0055, .9435)]), fill=(24, 25, 28)); tb([(.0855, 1.045), (.0800, 1.018), (.0605, .978), (.0570, .981), (.0745, 1.018), (.0790, 1.040)], (232, 236, 242)); tb([(.0365, .917), (.0230, .905), (0, .899), (0, .905), (.0215, .910), (.0335, .920)], (222, 226, 232)); G[y0:y1, x0:x1] = lin(im.resize((w, h), Image.LANCZOS))
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together: smoothing as in tools/xmax.py, wear of tools/gs.py ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N_ = L['N'][i] * .2 + np.array([k[j] for j in i]) * .8; L['N'][i] = N_ / np.linalg.norm(N_, axis=1)[:, None]
    Q.CAT, Q.AD, Q.AB, Q.EMAS, Q.SKALA, Q.ZP, Q.YP, Q.gambar = CAT, AD, AB, PELEK, SKALA, ZP, YP, gambar; L, im = Q.aus(L); q = np.abs(L['RM'] - np.array(LENSA[3:])).max(1) < 2e-3; assert q.any(); x, y = L['V'][q, 0], L['V'][q, 1]; L['UV'][q] = np.column_stack([PETAK['lampu'][0] + 108 + x * 1080, PETAK['lampu'][1] + 6 + (1.052 - y) * 960]) / NP; q = np.abs(L['RM'] - [.42, .65]).max(1) < 2e-3; L['UV'][q] = (L['UV'][q] - [.315, .53]) / [.67, .16] * [686, 164] / NP + np.array([5, 210]) / NP  # the headlamp and the chain have their own places in the picture
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_cb150x', [L], im, size); print('p_cb150x:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])  # points of DUDUK.cb150x.potong in modif.js: one on each part, the corner farthest from all other parts
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f}', k, q)

if __name__ == '__main__': bangun(); simpan()
