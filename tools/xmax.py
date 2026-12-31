# Builds the XMAX 250 of 2017 to 2022 (jalan-desa/assets/models/p_xmax.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/xmax.py  and then  python -P tools/cat_motor.py xmax        (--daftar: the triangles per part)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz). The drive case, air box and shock absorbers of the NMax were tried and left out: they are coarse and their detail is only in its picture.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py and tools/srgt.py. The corner points of the
# folded panels were solved from a turntable set of 36 photographs with one fitted camera (axles at z = +-0.77, errors of 1 to 3 px, 0.6 px a millimetre).
# No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as G
from srgt import lipat, balok, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK, ALU, BAJA, KROM, HITAM, COR, PERAK, MERAH, AMBER, BENING, KACA, PUTIHL, RATA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, cincin, garis, cakram
_isi = X._isi

NAIK = .007  # the points were measured with the front axle at 0.268 m: the whole bike goes up by this much at the end
AD, AB = np.array([.268, .77]), np.array([.2655, -.77])  # axles: y, z
CAT = (.030, .052, .092, .42, .35)  # the paint: matt dark blue
PELEK = (.014, .014, .015, .36, .3); OREN = (.55, .30, .12, .14, 0); ABUG = (.05, .05, .055, .16, .2)
G.AD, G.AB, G.CAT, G.PELEK, G.SKALA, G.ZP, G.YP = AD, AB, CAT, PELEK, 392, -1.03, 1.06  # the functions of srgt.py read these: wheels, wear and the chart of the paint (pixels per metre, its upper left corner)
_lipat = lipat
def lipat(P, L, *a, lembut=38, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curved skin: sheet that is bent softly, with sharp creases only where they are on the bike
    lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T = np.array([np.array(v, float) * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
cer = lambda P: {k: np.array(v) * [-1, 1, 1] for k, v in P.items()}  # the points on the right side

def bangun():
    for ax, R, RP, w, rw, n, a in ((AD, .2745, .200, .061, .044, 'roda_depan', 90), (AB, .2725, .188, .071, .055, 'roda_belakang', 126)): G.roda(ax, R, RP, w, rw, n, a)
    for ax, xx, R, r, k in ((AD, -.070, .133, .098, .105), (AB, -.094, .120, .080, .088)):  # both discs on the right, on five arms
        cakram(ax, xx, R, r, .0045, 40)
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(k, -.13), q(k, .13), q(.026, .5)]), -.032, xx + .0035, PELEK, .002, 'dudukan')['roda'] = ax; c = q(k - .008, 0); putar((xx, c[1], c[0]), (-1, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
    putar((-.0735, *AD), (-1, 0, 0), [(0, .058), (.003, .058), (.003, .040), (0, .040)], BAJA, 30, 'cincin_abs')['roda'] = AD
    putar((-.034, *AD), (-1, 0, 0), [(0, .040), (.036, .036), (.040, .024), (.040, 1e-9)], RANGKA, 16, 'naf')['roda'] = AD
    depan(); lampu(); garpu(); kaca(); jam(); stang(); perisai(); samping(); badan(); jok(); mesin(); kiri(); knalpot(); belakang()

# ---------- front: wings, nose, beak, indicators ----------
W = dict(A=(.219, 1.032, .380), B=(.226, .967, .326), C=(.253, .880, .340), D=(.268, .853, .386), E=(.271, .812, .435), F=(.262, .762, .486), G=(.238, .671, .555), H=(.212, .671, .641), U=(.155, .664, .725), T=(.166, .649, .722), V=(.183, .788, .674), L=(.206, .903, .621), M=(.204, .962, .506), k1=(.249, .895, .489), k2=(.235, .689, .615), n=(.226, .800, .610))
N = dict(A=(.2165, 1.0355, .384), M=(.2005, .9655, .511), L=(.2025, .9055, .627), a=(.185, 1.038, .442), b=(.144, 1.007, .550), c=(.0715, .950, .691), n0=(0, .942, .706), n1=(0, .890, .731), n2=(0, .828, .767), n3=(0, .773, .794), nb=(.018, .774, .787), l1=(.189, .899, .634), l2=(.158, .857, .702), l3=(.096, .827, .745), l4=(.045, .800, .763), t=(.034, .782, .776), m=(.166, .958, .580))
def depan():
    o = (0, .80, .30)
    lipat(W, ['A k1 C B', 'C k1 E D', 'k1 k2 G F E', 'k2 H G', 'A M L n k1', 'L V U k2 n', 'k1 n k2', 'U T H k2'], CAT, o, nama='sayap')
    lipat(N, ['A a l1 L M', 'a b m l1', 'b l2 l1 m', 'b c l3 l2', 'c nb t l4 l3', 'c n0 n1 n2 n3 nb'], CAT, o, utuh=True, lembut=17, nama='moncong')
    pipa([(-.070, .9535, .6925, .0016), (-.036, .918, .7235, .0016), (0, .884, .7370, .0016), (.036, .918, .7235, .0016), (.070, .9535, .6925, .0016)], HITAM, 4, 'lipatan')  # the V below the screen
    # black beak: the two arms of the Y with the small lamp between them, the hollow below the headlamps
    P = dict(k1=(.021, .765, .785), k2=(.041, .770, .764), k3=(.067, .680, .734), k4=(.149, .703, .687), k5=(.176, .706, .672), k6=(.045, .708, .752), g1=(.022, .755, .780), g0=(0, .755, .782), g6=(.040, .706, .748), g7=(0, .704, .750), p0=(0, .765, .787), l4=(.050, .765, .764), l3=(.080, .748, .731), l2=(.152, .774, .680), l5=(.178, .800, .660), u3=(.060, .672, .690), u4=(.145, .692, .650), u6=(.042, .700, .705), u7=(0, .696, .705))
    lipat(P, ['k2 k1 k6 k3', 'l4 k2 k3 l3', ('l3 k3 k4 l2', KASAR), ('l2 k4 k5 l5', KASAR), ('k3 u3 u4 k4', KASAR), ('k6 u6 u3 k3', KASAR), ('g6 g7 u7 u6', KASAR), ('k1 g1 g6 k6', KASAR), ('g1 g0 g7 g6', KILAP), ('p0 k1 g1 g0', KASAR)], PLASTIK, (0, .78, .45), utuh=True, b=.0025, nama='paruh')
    kulit([[(x * s, .7105 + .0035 * np.sin(a), .7575 + .0035 * np.cos(a)) for a in np.arange(6) * np.pi / 3] for x, s in ((-.036, 1), (0, 1), (.036, 1))], (.35, .36, .37, .14, .1), 'lampu')
    for i in range(3): lipat(dict(a=(.085 + .012 * i, .741 - .010 * i, .7245 - .006 * i), b=(.150, .765 - .013 * i, .682), c=(.150, .761 - .013 * i, .683), d=(.085 + .012 * i, .737 - .010 * i, .7255 - .006 * i)), ['a b c d'], KILAP, o, b=.0008, tebal=.004, lapis=False, nama='rusuk')
    # indicators: long clear glass under the wing, a bulb behind the lower end
    I = dict(a=(.230, .591, .563), b=(.205, .655, .690), c=(.153, .645, .719), d=(.184, .544, .561), e=(.206, .550, .557), f=(.222, .566, .558))
    for i, (t0, t1) in enumerate(((0, .34), (.35, .67), (.68, 1))): q = lambda a, b, t: np.array(I[a]) * (1 - t) + np.array(I[b]) * t; lipat(dict(a=q('a', 'e', t0), b=q('b', 'c', t0), c=q('b', 'c', t1), d=q('a', 'e', t1) if i < 2 else np.array(I['d'])), ['a b c d'], (.30, .27, .23, .10, .35), o, b=.0022, tebal=.006, belakang=HITAM, nama='sein')
    lipat(dict(a=(.2225, .5835, .5660), b=(.2170, .6060, .6110), c=(.1860, .5830, .6160), d=(.1950, .5530, .5690)), ['a b c d'], OREN, o, b=.003, tebal=.001, lapis=False, nama='sein')
    R = dict(G=W['G'], H=W['H'], b=(.207, .660, .686), T=W['T'], a=(.232, .597, .566), q=(.234, .620, .590), h=(.200, .640, .640)); lipat(R, ['G H h q', 'H T b h', 'q h b a'], PLASTIK, o, nama='sudut')
    # hollow behind the beak: headstock, clamp, cables, dark inside
    kotak((0, .84, .50), (.30, .18, .22), 0, HITAM, .03, 'rongga'); kotak((0, .66, .44), (.30, .24, .05), -12, HITAM, .02, 'rongga'); selang([(.02, .70, .69), (-.005, .655, .665), (-.045, .60, .62), (-.06, .55, .60)], .0055, KARET, 6)
    kotak((0, .672, .670), (.165, .012, .030), 0, RANGKA, .003, 'braket'); baut([(s * .0828, .674, .672) for s in (1, -1)], .006)

def lampu():
    # tray, light guide along the upper edge, projector in the dark middle, clear wedge below
    Q = {k: np.array(v) for k, v in dict(a=(.190, .895, .630), b=(.158, .853, .698), c=(.097, .823, .741), d=(.046, .796, .762), e=(.040, .781, .771), f=(.050, .769, .765), g=(.081, .752, .733), h=(.151, .780, .682), i=(.186, .842, .652)).items()}; o = (0, .82, .45)
    ps = np.mean(list(Q.values()), 0); lipat({k: v + [.0, 0, -.012] for k, v in Q.items()}, ['a b c d e f g h i'], KILAP, o, b=.002, tebal=.02, nama='rim_lampu')
    A, B = np.array([Q[k] for k in 'abcd']), np.array([Q[k] for k in 'ihgf']); s_ = lambda P, s: np.array([np.interp(s, [0, .38, .78, 1], P[:, j]) for j in range(3)]); T = lambda s, t, d=0: s_(A, s) * (1 - t) + s_(B, s) * t + np.array([0, .3, .95]) * (.006 * np.sin(np.pi * s) - .004 + d)
    S = [.02, .16, .30, .44, .58, .72, .86, .97]; H = lambda s: .24 + .19 * np.sin(np.pi * min(1, .12 + s))
    for i in range(7): a, b = S[i], S[i + 1]; lipat(dict(a=T(a, .02), b=T(b, .02), c=T(b, H(b)), d=T(a, H(a))), ['a b c d'], PUTIHL, o, b=.0003, tebal=.004, lapis=False, nama='lampu')  # light guide
    lipat(dict(a=T(.22, .40, -.004), b=T(.58, .42, -.004), c=T(.90, .44, -.004), d=T(.90, .80, -.004), e=T(.66, .84, -.004), f=T(.30, .74, -.004)), ['a b c d e f'], ABUG, o, b=.002, tebal=.004, lapis=False, nama='lampu')
    n = np.array([.16, .12, .98]); n /= np.linalg.norm(n)
    for s in (1, -1):
        for t, r in ((.74, .0195), (.46, .0125)): c = T(t, .60, -.001) * [s, 1, 1]; m = n * [s, 1, 1]; putar(c, m, [(-.004, r * 1.18), (.003, r * 1.14), (.003, r), (.006, r * .8), (.008, 1e-9)], (.10, .11, .125, .06, .5), 14, 'lampu')
    lipat(dict(a=T(.06, .30), b=T(.21, .40), c=T(.36, .72), d=T(.66, .86), e=T(.62, .985), f=T(.34, .985), g=T(.10, .94)), ['a b c g', 'g c d e f'], PUTIHL, o, b=.0012, tebal=.004, lapis=False, nama='lampu')
    lipat(dict(a=T(.64, .92), b=T(.94, .88), c=T(.94, .97), d=T(.66, .985)), ['a b c d'], PUTIHL, o, b=.001, tebal=.003, lapis=False, nama='lampu')

# ---------- fork like a motorcycle's, front mudguard ----------
def garpu():
    Z = lambda y: .627 + (.573 - y) * .47; L = lambda y, r, s: (s * .1155, y, Z(y), r)
    for s in (1, -1):
        pipa([L(.70, .0165, s), L(.51, .0165, s)], KROM, 12, 'garpu'); pipa([L(.552, .019, s), L(.548, .0245, s), L(.515, .0250, s), L(.505, .0225, s), L(.345, .0215, s), L(.335, .0250, s), L(.290, .0255, s), L(.255, .0225, s), L(.236, .015, s)], RANGKA, 12, 'kaki_garpu'); putar((s * .096, *AD), (s, 0, 0), [(0, .022), (.040, .021), (.043, .016), (.043, 1e-9)], RANGKA, 12, 'kaki_garpu'); putar((s * .139, *AD), (s, 0, 0), [(0, .0125), (.006, .0115), (.006, .006), (.002, .005), (.002, 1e-9)], BAJA, 8, 'as')
    # lower triple clamp, seen from the front under the beak
    y = .628; kulit([[(q[0], y + e, Z(y) - .47 * e + q[1]) for q in bulat([(-.146, .024, .022), (-.146, -.026, .022), (-.06, -.050, .015), (.06, -.050, .015), (.146, -.026, .022), (.146, .024, .022), (.07, .008, .015), (-.07, .008, .015)])] for e in (-.017, .017)], RANGKA, 'segitiga'); baut([(s * .1465, y_, Z(y_) - .004) for s in (1, -1) for y_ in (.637, .619)], .008); pipa([(0, .60, .600, .026), (0, 1.00, .412, .026)], RANGKA, 12, 'kepala'); pipa([(-.09, *AD, .009), (.09, *AD, .009)], BAJA, 8, 'as')
    # caliper and its bracket behind the right leg, brake hose, sensor cable
    P = bulat([(.622, .335), (.662, .345), (.684, .300), (.676, .245), (.640, .232), (.612, .262)], .012); lempeng(P, -.058, -.104, RANGKA, .006, 'kaliper'); lempeng(bulat([(.655, .405), (.690, .400), (.728, .300), (.700, .250), (.672, .262)], .010), -.086, -.099, MESIN, .003, 'kaliper'); [putar((-.104, y, z), (-1, 0, 0), [(0, .017), (.006, .016), (.008, .012), (.008, 1e-9)], MESIN, 12, 'kaliper') for y, z in ((.305, .650), (.268, .646))]; baut([(-.099, .392, .672), (-.099, .315, .706), (-.104, .240, .652)], .0085)
    selang([(-.100, .335, .628), (-.120, .385, .600), (-.128, .455, .560), (-.118, .54, .545), (-.09, .62, .57)], .0048, KARET, 5); selang([(-.105, .28, .70), (-.112, .36, .640), (-.105, .47, .575), (-.112, .55, .570)], .0034, KARET, 4)
    # mudguard: black blade in the middle, painted plates that stand beside the legs, a flap behind the wheel
    M = dict(a=(0, .576, .660), b=(0, .568, .848), t=(0, .479, .982), t1=(.036, .479, .968), f=(.061, .482, .943), a1=(.060, .572, .662), b1=(.052, .561, .842), c=(.105, .553, .672), d=(.098, .520, .800), e=(.103, .500, .764), a0=(0, .560, .600), a2=(.100, .540, .610))
    lipat(M, ['a b b1 a1', 'b t t1 b1', 'b1 t1 f d', 'a1 b1 d c', 'c d f e', 'a0 a a1 a2', 'a1 c a2'], KASAR, (0, .30, .76), b=.003, tebal=.004, utuh=True, nama='spatbor')
    S = dict(a=(.108, .564, .661), b=(.128, .537, .640), c=(.122, .504, .762), d=(.130, .486, .785), e=(.127, .293, .859), f=(.131, .343, .757), g=(.129, .395, .818)); lipat(S, ['a c d b', 'b d g f', 'g e f'], CAT, (.04, .42, .74), b=.003, tebal=.006, nama='spatbor_cat'); baut([(s * .1305, y, z) for s in (1, -1) for y, z in ((.471, .719), (.390, .760))], .0085, BAJA, .004)
    sabuk(AD, 118, 200, 12, garis([(118, .305), (150, .300), (200, .305)]), garis([(118, .098), (135, .092), (165, .078), (188, .058), (200, .020)]), garis([(118, .02), (140, .04), (200, .03)]), KASAR, 'spatbor_belakang_roda')
def sabuk(ax, q0, q1, n, rr, ww, dd, mat, nama):  # a trough round a wheel from angle q0 to q1: radius, half width, depth of its sides
    R = []; t = np.array([-1, -.94, -.55, 0, .55, .94, 1]); h = np.array([1, .25, .04, 0, .04, .25, 1])
    for q in np.linspace(q0, q1, n): a = np.radians(q); r, w, e = rr(q), ww(q), dd(q); L = [(w * b, r - e * c) for b, c in zip(t, h)]; R.append([(c, ax[0] + g * np.sin(a), ax[1] + g * np.cos(a)) for c, g in L + [(c * .95, g - .004) for c, g in reversed(L)]])
    kulit(R, mat, nama)

# ---------- screen: its frame and dark foot (the pane itself is KACA_ASLI in modif.js), the hood behind it, the black wings ----------
ATAS = [(0, 1.407, .390), (.060, 1.405, .389), (.104, 1.398, .385), (.133, 1.380, .384), (.150, 1.345, .387), (.163, 1.285, .398), (.172, 1.225, .430), (.178, 1.165, .474)]
BAWAH = [(0, .982, .690), (.030, .993, .679), (.062, 1.006, .663), (.098, 1.024, .640), (.128, 1.055, .604), (.155, 1.090, .558), (.172, 1.128, .516)]
def kaca():
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L
    pipa([(*p, .0024) for p in kurva(m(ATAS + BAWAH[::-1][:3]), 2)], (.055, .060, .066, .12, .1), 5, 'kaca')
    o = (0, 1.0, .40); lipat(dict(c=(.0735, .953, .692), w=(.099, 1.021, .637), w1=(.062, 1.003, .661), s=(0, .977, .688), n=(0, .945, .708)), ['c w w1', 'c w1 s n'], KASAR, o, utuh=True, nama='kaki_kaca')
    S = dict(a=(.117, 1.177, .526), b=(.086, 1.038, .650), c=(.040, 1.006, .678), d=(.044, 1.036, .664), e=(.088, 1.098, .612), f=(.144, 1.160, .522), g=(.142, 1.118, .556)); lipat(S, ['a f g e', 'e g b d', 'd b c'], (.026, .026, .028, .42, .1), (.06, 1.05, .50), b=.0025, tebal=.006, nama='penyangga'); [putar((s * .0735, 1.052, .6535), (s * .15, .55, .82), [(-.004, .010), (.003, .0098), (.004, .006), (.002, .005), (.002, 1e-9)], BAJA, 10, 'baut_kaca') for s in (1, -1)]
    S = dict(p=(.110, .989, .660), q=(.247, 1.113, .524), r=(.274, 1.072, .526), s=(.193, 1.031, .613), t=(.075, .953, .694), u=(.102, 1.022, .641), v=(.166, 1.112, .528), w=(.161, 1.070, .566), q0=(.240, 1.122, .480), v0=(.166, 1.122, .480), r0=(.262, 1.070, .480))
    lipat(S, ['q r s w v', 'w s t u', 'v w u', ('v v0 q0 q', KASAR), ('q q0 r0 r', KASAR)], PLASTIK, (.10, .95, .45), b=.003, nama='sayap_hitam')
    # hood round the instrument: two peaks and a dip between them, a pale edge towards the rider
    V = dict(a=(.119, 1.177, .480), b=(.040, 1.130, .505), c=(0, 1.127, .507), d=(.118, 1.116, .398), e=(.043, 1.086, .400), f=(0, 1.086, .400), g=(.166, 1.116, .482), h=(.172, 1.050, .400), i=(.098, 1.020, .636), j=(0, .980, .684), k=(.045, 1.000, .664), l=(.120, 1.060, .385), a0=(.119, 1.168, .492), m=(.255, 1.066, .482), n=(.215, 1.036, .390))
    lipat(V, ['a d e b', 'b e f c', 'a g h d', 'd h l', ('g m n h', KASAR), ('a b k i', KASAR), ('b c j k', KASAR), ('a i g', KASAR)], PLASTIK, (0, 1.06, .56), utuh=True, b=.0025, nama='topi_jam', belakang=PLASTIK)
    for p, q in (((.118, 1.1165, .3975), (.043, 1.0865, .3995)), ((.043, 1.0865, .3995), (0, 1.0865, .3995))): [pipa([(s * p[0], p[1], p[2], .0032), (s * q[0], q[1], q[2], .0032)], PERAK, 5, 'topi_jam') for s in (1, -1)]

def jam():  # two round dials with a display between them
    n = np.array([0, .78, -.626]); n /= np.linalg.norm(n); o = np.array([0, 1.060, .405]); u, v = np.array([-1., 0, 0]), np.array([0, .626, .78]); v /= np.linalg.norm(v); T = lambda a, b, h=0: o + u * a + v * b + n * h
    Q = lambda k, h: [T(a * k, b * k, h) for a, b in ((-.116, .012), (-.100, .046), (-.044, .050), (.044, .050), (.100, .046), (.116, .012), (.096, -.046), (.040, -.052), (-.040, -.052), (-.096, -.046))]; kulit([Q(.9, -.05), Q(1.02, -.02), Q(1.02, .004), Q(.97, .004), Q(.95, 0)], PLASTIK, 'jam'); kulit([Q(.96, -.006), Q(.96, .0005)], (.012, .013, .016, .6, 0), 'jam')
    def gores(P, F, mt, h): p = _isi('jarum', [T(a, b, h) for a, b in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    kisi = lambda k: [[4 * i + a for a in q] for i in range(k) for q in ((0, 1, 2), (0, 2, 3))]; kotak_ = lambda L, mt, h: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], kisi(len(L)), mt, h); PUT, BIRU, LCD = (.62, .66, .70, .5, 0), (.10, .20, .36, .5, 0), (.30, .34, .27, .55, 0)
    for s, j in ((-1, -.9), (1, -1.6)):  # the dials: ring, marks, needle
        cx, cy, r = s * .068, -.002, .040; g = np.linspace(-2.2, 2.2, 25); B = [(cx + q * np.sin(a), cy + q * np.cos(a)) for a in g for q in (r * .97, r)]; gores(B, [t for i in range(24) for t in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])], BIRU, .0014)
        a = np.linspace(-2.2, 2.2, 13); gores([(cx + q * np.sin(b + d), cy + q * np.cos(b + d)) for i, b in enumerate(a) for q, d in ((r * (.74 if i % 2 == 0 else .83), -.02), (r * .93, -.02), (r * .93, .02), (r * (.74 if i % 2 == 0 else .83), .02))], kisi(13), PUT, .0014)
        d = np.array([np.sin(j), np.cos(j)]); e = np.array([d[1], -d[0]]); c = np.array([cx, cy]); gores([c - d * .008 - e * .0016, c + d * r * .8 - e * .0006, c + d * r * .8 + e * .0006, c - d * .008 + e * .0016], kisi(1), (.75, .12, .04, .5, 0), .0024); gores([c + .0055 * np.array([np.sin(q), np.cos(q)]) for q in np.arange(8) * np.pi / 4], [[0, i, i + 1] for i in range(1, 7)], (.05, .05, .055, .4, 0), .0030)
    kotak_([(-.024, -.030, .024, .024)], LCD, .0012); g = (.03, .035, .03, .6, 0); kotak_([(-.004, .004, .001, .018), (.004, .015, .017, .0175), (.0145, .004, .017, .016), (.004, .009, .017, .0112), (.004, .003, .017, .0055), (-.018, -.006, .018, -.0045), (-.018, -.013, -.003, -.0105), (.003, -.013, .018, -.0105), (-.018, -.022, .018, -.0195)] + [(-.020 + .0032 * i, .004, -.018 + .0032 * i, .006 + .0022 * i) for i in range(4)], g, .0020)
    kotak_([(-.034 + .0085 * i, .034, -.030 + .0085 * i, .038) for i in range(3)], (.02, .30, .08, .5, 0), .0012); kotak_([(.012, .034, .016, .038)], (.6, .25, .02, .5, 0), .0012); kotak_([(.024, .034, .028, .038)], (.5, .02, .02, .5, 0), .0012)

# ---------- handlebar: grips, switches, cups and levers of the donor under a wide cover ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DY, DZ = .015, .052
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156 + DY, P[:, 2] - (.060 if s > 0 else .068) + DZ]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    n = np.array([0, .97, -.25])
    for s in (1, -1):
        pipa([(s * .345, 1.049 + DY, .147 + DZ, .0112), (s * .235, 1.046 + DY, .199 + DZ, .0112), (s * .150, 1.052, .272, .0112)], RANGKA, 9, 'stang'); putar((s * .334, 1.049 + DY, .1525 + DZ), (s, 0, -.47), [(0, .0172), (.038, .0172), (.045, .013), (.045, 1e-9)], KARET, 10, 'ujung_stang'); pipa([(s * .247, 1.0465 + DY, .193 + DZ, .0165), (s * .340, 1.049 + DY, .150 + DZ, .0165)], KARET, 10, 'gagang')
        kotak((s * .205, 1.080, .262), (.030, .014, .020), -20, (.42, .02, .015, .4, 0) if s < 0 else (.05, .05, .052, .5, 0), .003, 'sakelar')
        # mirrors: long bent stems, five-cornered heads that point outwards
        pipa([(s * .163, 1.098, .262, .0125), (s * .163, 1.140, .258, .0105), (s * .1625, 1.146, .2575, .0075)], KARET, 10, 'spion'); selang([(s * .1625, 1.140, .258), (s * .164, 1.176, .254), (s * .186, 1.200, .250), (s * .278, 1.243, .240)], .0056, RANGKA, 7, 3); pipa([(s * .262, 1.2355, .2415, .0072), (s * .296, 1.2515, .239, .0105)], KARET, 8, 'spion')
        c = np.array([s * .355, 1.250, .232]); m = np.array([-s * .16, .03, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); B = bulat([(.0845, .011, .010), (.060, .041, .014), (-.030, .043, .014), (-.072, .002, .010), (-.062, -.015, .008), (-.002, -.042, .014), (.052, -.026, .02)], .012, 3); O = lambda k, dn, g=0: [c + e * (a * k + g) + v * b * k + m * dn for a, b in B]
        kulit([O(.32, -.040, -.012), O(.70, -.032, -.006), O(.93, -.014), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .185, 1.035, .300), (s * .150, 1.000, .315), (s * .100, .960, .345), (s * .06, .90, .38)], .0060, KARET, 5); selang([(s * .200, 1.030, .285), (s * .170, .985, .300), (s * .120, .955, .330), (s * .07, .89, .38)], .0045, KARET, 5)
    # cover: two arms that run together in a block with a hexagonal plate on top
    C = dict(a=(.178, 1.112, .262), b=(.186, 1.078, .240), c=(.178, 1.036, .248), d=(.057, 1.056, .232), e=(.060, .957, .238), f=(.075, 1.076, .262), g=(.180, 1.094, .305), h=(.090, 1.070, .335), i=(.176, 1.045, .296), j=(.070, .965, .310), k=(.030, .948, .232), l=(0, .945, .230), k1=(.036, 1.030, .212), l1=(0, 1.026, .208), m=(.034, 1.070, .240), l2=(0, 1.074, .238), o=(.042, 1.078, .300), l3=(0, 1.080, .300), p=(.045, 1.074, .345), l4=(0, 1.074, .347), j1=(0, .955, .315))
    lipat(C, ['a b d f', 'b c e d', 'a f h g', 'c i j e', 'g h j i', 'f o p h', 'd k1 k e', 'k1 l1 l k', 'd m k1', 'f d m o', ('h p l4 j1 j', KASAR), ('e k l j1 j', KASAR), ('o l3 l4 p', PLASTIK), 'a g i c b'], PLASTIK, (0, 1.01, .28), utuh=True, b=.004, nama='tutup_stang')
    lipat(dict(a=(.043, 1.0815, .286), b=(.037, 1.075, .240), c=(.022, 1.050, .216), z=(0, 1.049, .2145), y=(0, 1.0835, .290), x=(0, 1.0785, .238)), ['a b x y', 'b c z x'], (.050, .050, .052, .38, .35), (0, 1.0, .28), utuh=True, b=.002, tebal=.004, lapis=False, nama='tutup_stang'); putar((0, 1.0815, .264), (0, .99, -.10), [(-.001, .0125), (.0015, .012), (.0015, 1e-9)], KILAP, 14, 'tutup_stang')
    putar((0, .990, .2195), (0, .1, -1), [(-.004, .0065), (.003, .006), (.003, .004), (.001, .0035), (.001, 1e-9)], BAJA, 8, 'baut')

# ---------- leg shield, glove boxes, key, tunnel, foot wells ----------
def perisai():
    o = (0, .72, .60)
    # cheek between the painted wing and the rider: its rim is the widest line of the front
    R = dict(C=(.253, .880, .340), D=(.268, .853, .386), E=(.271, .812, .435), F=(.262, .762, .486), G=(.238, .671, .555), q=(.234, .620, .590), i=(.231, .592, .562), f0=(.186, .504, .522), f1=(.173, .404, .456), f2=(.134, .199, .454), r1=(.274, .579, .468), r2=(.264, .424, .372), r3=(.255, .312, .357), r4=(.152, .199, .447), c2=(.268, .755, .362), r0=(.276, .660, .440))
    lipat(R, ['C D E c2', 'c2 E F r0', 'F G q r1 r0', 'q i f0 r1', 'r1 f0 f1 r2', 'r2 f1 f2 r4', 'r2 r4 r3'], PLASTIK, (0, .55, .30), nama='pipi')
    P = dict(A=(.219, 1.030, .378), B=(.226, .967, .322), C=(.252, .880, .336), c2=(.267, .755, .358), m=(.222, .974, .287), g1=(.226, .940, .275), g2=(.226, .885, .335), g3=(.129, .861, .253), g4=(.094, .716, .290), g5=(.123, .665, .379), g6=(.258, .733, .336), r1=(.273, .579, .464), r0=(.275, .660, .436), v1=(.161, .614, .442), v2=(.187, .568, .452), v4=(.158, .414, .318), r2=(.263, .424, .369), n1=(.030, .906, .300), n0=(0, .909, .300), n2=(.008, .705, .303), n3=(0, .700, .303), h=(.120, .912, .290), d1=(.110, .985, .405), d0=(0, .965, .420), d2=(.200, 1.035, .395), kx=(.010, .800, .306), k0=(0, .800, .306))
    lipat(P, [('A B m d2', KASAR), 'm B g2 g1', 'B C g2', 'C c2 g6 g2', 'm g1 g3 h', 'h g3 n1', 'n1 g3 g4 n2 kx', ('n0 n1 kx k0', KASAR), ('k0 kx n2 n3', KASAR), ('m h d1 d2', KASAR), ('h n1 n0 d0 d1', KASAR), ('c2 r0 g6', KASAR), ('g6 r0 r1 v2 v1 g5', KASAR), ('v2 r1 r2 v4', KASAR)], PLASTIK, (0, .80, .62), utuh=True, b=.003, lembut=62, nama='perisai')
    lipat(dict(a=(.2215, .932, .270), b=(.2215, .885, .325), c=(.133, .853, .247), d=(.100, .722, .282), e=(.126, .672, .368), f=(.250, .735, .326), x=(.176, .800, .262), y=(.205, .872, .268)), ['a c x y', 'c d e x', 'x e f', 'y x f b', 'a y b'], KASAR, (.15, .80, .50), b=.004, tebal=.012, lembut=30, nama='laci')
    # key: a boss that narrows downwards, the round switch and two buttons under it
    B = [(-.050, .034, .012), (-.044, -.030, .014), (-.010, -.118, .010), (.010, -.118, .010), (.044, -.030, .014), (.050, .034, .012)]; K = lambda k, z: [(x * k, .868 + y * k, z + (.0 if y > -.1 else .018)) for x, y in bulat(B, .012, 2)]; kulit([K(1.06, .312), K(1.02, .286), K(.93, .282), K(.90, .288)], PLASTIK, 'kunci'); c = np.array([0, .872, .288]); n = np.array([0, .10, -1.]); putar(c, n, [(0, .030), (.010, .029), (.013, .025), (.013, .0225), (.011, .022), (.011, 1e-9)], KILAP, 20, 'kunci'); putar(c + n * .011, n, [(0, .0150), (.010, .0140), (.012, .011), (.012, 1e-9)], RANGKA, 14, 'kunci'); kotak(c + n * .024 + [.002, .001, 0], (.007, .024, .008), 6, PLASTIK, .002, 'kunci')
    for s in (1, -1): kotak((s * .0118, .834, .2835), (.021, .017, .012), 8, KASAR, .003, 'kunci'); kotak((s * .0118, .834, .2772), (.009, .002, .001), 8, (.30, .30, .30, .5, 0), .0002, 'kunci')
    # tunnel with the lid of the filler, stitched seams beside it, dark sides down to the paint
    T = dict(z1=(0, .700, .296), t1=(.080, .698, .298), z2=(0, .578, .188), t2=(.068, .575, .190), z3=(0, .588, .130), t3=(.072, .588, .130), g4=(.092, .714, .300), g5=(.123, .664, .380), v1=(.159, .614, .442), v0=(.166, .575, .400), a=(.150, .521, .272), b=(.153, .532, .198), c=(.145, .576, .076), u=(.120, .628, .262), w=(.112, .548, .190))
    lipat(T, ['z1 t1 t2 z2', ('z2 t2 t3 z3', KASAR), 't1 g4 g5 u', 't1 u w t2', 'u g5 v1 v0 a', 'u a b w', ('w b c t3 t2', KASAR)], PLASTIK, (0, .48, .30), utuh=True, nama='terowongan')
    for s in (1, -1): balok([(s * .0745, .698, .294, .0032, .003), (s * .066, .580, .1905, .0032, .003)], KASAR, 'jahitan', (1,)); pipa([(s * .086, .6985, .2965, .0011), (s * .0775, .5825, .1955, .0011)], (.16, .16, .155, .7, 0), 3, 'jahitan')
    pipa([(x, .628 + .022 * (1 - (x / .066) ** 2), .2325 + .0205 * (1 - (x / .066) ** 2), .0018) for x in np.linspace(-.066, .066, 9)], HITAM, 3, 'celah')
    # wall behind the front wheel: smooth sides, slats of the air intake in the middle
    D = dict(f0=(.184, .504, .518), f1=(.171, .404, .452), f2=(.133, .199, .450), i=(.226, .592, .556), a0=(0, .600, .500), a=(.110, .600, .500), b0=(0, .480, .452), b=(.105, .480, .452), c0=(0, .200, .418), c=(.092, .200, .418))
    lipat(D, ['i f0 b a', 'f0 f1 b', 'f1 f2 c b', ('a b b0 a0', KASAR), ('b c c0 b0', KASAR)], PLASTIK, (0, .45, .20), utuh=True, nama='dinding_depan'); [kotak((0, .235 + .021 * i, .4245 + .0026 * i), (.150 - .001 * i, .010, .010), -8, PLASTIK, .002, 'kisi') for i in range(11)]

def samping():
    # painted sweep along the tunnel to the tail; the lower half falls back behind a ridge, with an air slot in it
    S = dict(v1=(.161, .614, .442), v2=(.187, .568, .452), v3=(.182, .540, .435), v4=(.158, .412, .314), v5=(.166, .449, .198), v6=(.200, .483, .006), v7=(.258, .437, -.266), v8=(.243, .566, -.462), v9=(.206, .606, -.236), v10=(.191, .616, -.063), v11=(.150, .576, .076), v12=(.154, .532, .198), v13=(.150, .521, .272), p0=(.263, .569, -.288), pr=(.198, .505, -.030), px=(.190, .520, .080))
    lipat(S, ['v1 v2 v3 v13', 'v13 v3 v4', 'v13 v4 v5 v12', 'v12 v5 v6 px', 'v12 px v11', 'v11 px pr p0 v10', 'v10 p0 v8 v9', 'p0 pr v7 v8', 'px v6 pr', 'pr v6 v7'], CAT, (0, .48, .05), nama='sapuan')
    lipat(dict(a=(.2545, .550, -.252), b=(.2490, .505, -.196), c=(.2380, .532, -.150)), ['a b c'], HITAM, (.1, .53, -.2), b=.002, tebal=.001, lapis=False, nama='celah'); lipat(dict(a=(.2495, .5035, -.200), b=(.2360, .5225, -.105), c=(.2350, .5120, -.108), d=(.2490, .4975, -.195)), ['a b c d'], CAT, (.1, .50, -.2), b=.001, tebal=.002, lapis=False, nama='celah'); baut([(s * .1625, .466, .302) for s in (1, -1)], .009, BAJA, .003)
    # foot well: inner wall, floor with ribs, rim, flank
    F = dict(b1=(.252, .447, -.225), b2=(.196, .500, -.030), b3=(.168, .482, .134), b4=(.156, .425, .318), b5=(.176, .336, .331), b6=(.212, .355, .033), b7=(.229, .374, -.097), o0=(.262, .388, -.180), o1=(.258, .345, -.090), o2=(.248, .326, .033), o3=(.250, .320, .200), o4=(.255, .322, .309), o5=(.257, .336, .353), r2=(.262, .424, .366), m5=(.180, .324, .325), m6=(.214, .342, .033), m7=(.231, .362, -.092), h0=(.264, .384, -.182))
    lipat(F, ['b1 b2 b6 b7', 'b2 b3 b6', 'b3 b4 b5 b6', ('b7 b6 m6 m7', KASAR), ('b6 b5 m5 m6', KASAR), 'b1 b7 m7 o0', 'm7 m6 o2 o1 o0', ('m6 m5 o4 o3 o2', KASAR), 'm5 b5 b4 r2 o5 o4'], PLASTIK, (.24, .60, .10), nama='pijakan_kaki')
    for s in (1, -1): [lipat(dict(a=(.190 + .011 * i + .004, .3255 + .0008 * i, .300), b=(.194 + .011 * i + .004, .3255 + .0008 * i, .300), c=(.219 + .006 * i, .3375 - .0010 * i, .045), d=(.215 + .006 * i, .3375 - .0010 * i, .045)), ['a b c d'], KARET, (.2, .2, .15), b=.001, tebal=.003, sisi=(s,), lapis=False, nama='karet_kaki') for i in range(5)]
    L = dict(o0=(.262, .388, -.180), o1=(.260, .345, -.090), o2=(.250, .326, .033), o3=(.252, .320, .200), o4=(.257, .322, .309), o5=(.258, .336, .353), r3=(.256, .312, .357), r4=(.155, .200, .447), a1=(.265, .383, -.182), a2=(.252, .336, -.095), a3=(.240, .290, .072), a4=(.192, .211, .371), a5=(.173, .193, .402), k=(.246, .278, .300), k4=(.235, .268, .352))
    lipat(L, ['a1 o0 o1 a2', 'o1 o2 a3 a2', 'o2 o3 k a3', 'o3 o4 o5 r3 k4 k', 'a3 k k4 a4', 'r3 r4 a5 a4 k4'], PLASTIK, (.05, .30, .05), nama='panggul')
    # painted blade under it, belly pan
    A = dict(a9=(.268, .367, -.258), a1=(.265, .382, -.182), a2=(.253, .335, -.095), a3=(.241, .289, .072), a4=(.193, .210, .371), a5=(.174, .192, .402), a8=(.186, .204, .277), a7=(.236, .260, -.074), a6=(.230, .261, -.162), m=(.246, .305, -.110)); lipat(A, ['a9 a1 a2 m a6', 'a2 a3 a7 m', 'm a7 a6', 'a3 a4 a5 a8 a7'], CAT, (0, .32, .05), nama='bilah')
    B = dict(a6=(.227, .259, -.162), a7=(.233, .258, -.074), a8=(.183, .202, .277), a5=(.171, .190, .402), r4=(.150, .197, .446), g1=(.160, .139, -.229), g2=(.158, .165, -.064), g3=(.135, .172, .324), f2=(.130, .197, .450), z1=(0, .139, -.229), z2=(0, .160, -.064), z3=(0, .168, .324), z4=(0, .198, .418), a9=(.222, .262, -.235), g0=(.175, .180, -.262)); lipat(B, ['a9 a6 g1 g0', 'a6 a7 g2 g1', 'a7 a8 g3 g2', 'a8 a5 r4 g3', ('g1 g2 z2 z1', KASAR), ('g2 g3 z3 z2', KASAR), ('g3 r4 f2 z4 z3', KASAR)], KASAR, (0, .30, .05), utuh=True, nama='perut')
    # struts from the seat to the belly with the folded foot pegs of the passenger
    for s in (1, -1):
        balok([(.232, .530, -.420, .010, .018), (.244, .430, -.315, .010, .018), (.232, .310, -.225, .010, .018), (.196, .185, -.205, .012, .014)], KASAR, 'tiang', (s,)); balok([(.262, .505, -.352, .010, .014), (.276, .452, -.297, .013, .014), (.280, .407, -.252, .013, .013)], ALU, 'pijakan_belakang', (s,)); kotak((s * .268, .397, -.236), (.036, .030, .026), 30, KROM, .004, 'pijakan_belakang'); baut([(s * .243, .360, -.262)], .008)

# ---------- tail: painted flank, lamps, black end, grab rails ----------
def badan():
    o = (0, .70, -.45)
    E = dict(t1=(.224, .777, -.757), t8=(.182, .868, -.875), t7=(.205, .838, -.712), t6=(.236, .784, -.562), t5=(.244, .752, -.500), t4=(.240, .742, -.424), t3=(.206, .636, -.238), v9=(.208, .610, -.240), v8=(.245, .572, -.462), r=(.306, .690, -.614), q=(.278, .648, -.430))
    lipat(E, ['t1 t8 t7 r', 't7 t6 t5 r', 't5 t4 q r', 't4 t3 v9 q', 'q v9 v8', 'r q v8', 't1 r v8'], CAT, o, nama='ekor_cat')
    K = dict(t8=(.180, .871, -.875), t9=(.146, .890, -.990), t10=(.030, .876, -1.011), z=(0, .876, -1.012), s1=(.165, .885, -.850), s0=(0, .902, -.868), t7=(.203, .841, -.712), s2=(.180, .852, -.712)); lipat(K, ['t8 t9 s1', 't9 t10 z s0 s1', 't7 t8 s1 s2'], CAT, o, utuh=True, nama='topi_ekor')
    # lamps: red glass round the corner, a clearer field at its side, a row of small lights behind the upper edge
    M = dict(t1=(.222, .776, -.761), t8=(.180, .865, -.880), t9=(.145, .884, -.992), t10=(.032, .869, -1.012), l2=(.058, .829, -.972), l1=(.143, .773, -.888), l4=(.178, .768, -.849), n=(.160, .822, -.930)); lipat(M, ['t1 t8 n', 't8 t9 n', 't9 t10 l2 n', 'n l2 l1', 't1 n l1 l4'], MERAH, o, b=.0018, tebal=.004, nama='lampu_belakang', belakang=HITAM)
    m = {k: np.array(v) for k, v in M.items()}; pt = lambda a, b, c, i, j: m[a] * (1 - i - j) + m[b] * i + m[c] * j + np.array([.001, .001, -.002]); lipat(dict(a=pt('t1', 't8', 'n', .10, .08), b=pt('t1', 't8', 'n', .72, .08), c=pt('t1', 't8', 'n', .30, .56)), ['a b c'], (.60, .16, .13, .12, .1), o, b=.001, tebal=.001, lapis=False, nama='lampu_belakang'); lipat(dict(a=pt('n', 'l2', 'l1', .10, .20), b=pt('n', 'l2', 'l1', .56, .20), c=pt('n', 'l2', 'l1', .20, .66)), ['a b c'], (.66, .075, .05, .12, 0), o, b=.001, tebal=.001, lapis=False, nama='lampu_belakang')
    for i in range(6): t = .10 + .145 * i; a, b = m['t9'] * (1 - t) + m['t10'] * t, m['n'] * (1 - t) + m['l2'] * t; p, q = a * .74 + b * .26 + [0, .0005, -.0015], a * .50 + b * .50 + [0, .0005, -.0015]; w = (m['t10'] - m['t9']) * .045; lipat(dict(a=p - w, b=p + w, c=q + w, d=q - w), ['a b c d'], (.75, .045, .035, .12, 0), o, b=.0008, tebal=.001, lapis=False, nama='lampu_belakang')
    # black end below: flank with a ridge, two arms that meet over the hollow with the reflector
    B = dict(t1=(.221, .774, -.757), l4=(.177, .765, -.846), l1=(.142, .770, -.885), l2=(.056, .826, -.969), l3=(.029, .870, -1.009), z=(0, .872, -1.010), u1=(.179, .702, -.936), u2=(.174, .672, -.895), a=(.122, .688, -.925), b=(.030, .820, -.990), b0=(0, .822, -.992), u3=(.252, .648, -.611), v8=(.243, .570, -.466), c=(.085, .705, -.925), c0=(0, .705, -.925), d0=(0, .812, -.950), d=(.028, .810, -.948), k1=(.170, .628, -.690), k2=(.158, .584, -.597), k3=(.185, .588, -.520), h0=(0, .640, -.880), h=(.110, .650, -.885), j1=(0, .620, -.690), j2=(0, .580, -.590), y=(.232, .705, -.730))
    lipat(B, ['t1 l4 y', 'l4 l1 u1 y', 't1 y u3 v8', 'y u1 u2 k1 u3', 'u3 k1 k2 k3 v8', 'l1 l2 b a u1', 'l2 l3 z b0 b', 'u1 a u2', ('b d c a', KASAR), ('b b0 d0 d', KASAR), ('d d0 c0 c', KASAR), ('a c h u2', KASAR), ('c c0 h0 h', KASAR), ('u2 h k1', KASAR), ('h h0 j1 k1', KASAR), ('k1 j1 j2 k2', KASAR)], PLASTIK, (0, .72, -.72), utuh=True, nama='buntut')
    kotak((0, .765, -.965), (.104, .040, .012), -18, PLASTIK, .003, 'mata_kucing'); kotak((0, .765, -.971), (.092, .030, .010), -18, MERAH, .002, 'mata_kucing')
    # grab rails: from the hump of the seat back to a free end over the lamp, one post
    for s in (1, -1): balok([(.250, .752, -.436, .006, .012), (.268, .782, -.520, .011, .021), (.270, .822, -.615, .013, .021), (.254, .862, -.725, .015, .016), (.215, .898, -.805, .016, .011), (.160, .921, -.868, .016, .009), (.128, .930, -.893, .010, .007)], CAT, 'behel', (s,)); balok([(.262, .842, -.680, .009, .020), (.225, .815, -.650, .010, .024)], CAT, 'behel', (s,)); lipat(dict(a=(.202, .838, -.710), b=(.232, .786, -.565), c=(.240, .753, -.500), d=(.205, .800, -.500), e=(.190, .862, -.700)), ['a b c d e'], KASAR, o, sisi=(s,), nama='sela')
    kotak((0, .598, -.03), (.22, .075, .28), 0, HITAM, .01, 'rongga'); kotak((0, .62, -.35), (.26, .16, .42), 0, HITAM, .02, 'rongga'); kotak((0, .72, -.70), (.24, .12, .28), 0, HITAM, .02, 'rongga'); kotak((0, .40, .05), (.24, .30, .42), 0, HITAM, .02, 'rongga')

# ---------- seat: rider's part, hump, passenger's part ----------
def jok():
    at = garis([(-.875, .898), (-.868, .915), (-.850, .928), (-.80, .926), (-.728, .917), (-.62, .902), (-.545, .892), (-.514, .894), (-.490, .888), (-.451, .852), (-.411, .806), (-.347, .787), (-.209, .793), (-.090, .803), (-.036, .800), (-.005, .787), (.026, .765), (.060, .728), (.087, .690), (.112, .648), (.128, .618)]); bw = garis([(-.875, .885), (-.715, .858), (-.578, .820), (-.498, .785), (-.424, .738), (-.329, .690), (-.219, .620), (-.103, .632), (-.035, .630), (.027, .608), (.073, .592), (.128, .590)]); lb = garis([(-.875, .110), (-.865, .135), (-.840, .155), (-.76, .178), (-.60, .205), (-.48, .218), (-.40, .216), (-.30, .212), (-.20, .203), (-.10, .186), (-.035, .166), (.027, .142), (.073, .118), (.110, .092), (.128, .070)])
    zz = [-.875, -.868, -.850, -.80, -.73, -.66, -.60, -.55, -.514, -.490, -.470, -.451, -.430, -.411, -.38, -.347, -.29, -.23, -.17, -.11, -.07, -.036, -.005, .026, .056, .083, .105, .120, .128]; R = []
    prof = lambda z: (lambda t, b, w, h, d: [(0, t - d), (w * .30, t - d * .6), (w * .56, t - .002), (w * .74, t - .012 - .05 * h), (w * .88, t - .36 * h), (w * .97, t - .72 * h), (w, b + .012), (w * .985, b), (w * .5, b - .004)])(at(z), bw(z), lb(z), at(z) - bw(z), float(np.interp(z, [-.60, -.42, -.35, -.10, 0], [.004, .002, .007, .004, .010])))
    for z in zz: k = prof(z); R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, 'jok')
    # pale stitching, folds of the cover where the hump begins
    for d in (0, .007):
        Z = [-.60, -.54, -.48, -.42, -.36, -.28, -.20, -.12, -.05, .01, .055, .09, .112]
        for s in (1, -1): Q = []; [Q.append((s * (np.interp(3.62 + d * 14, range(9), [p[0] for p in prof(z)]) + .0012), np.interp(3.62 + d * 14, range(9), [p[1] for p in prof(z)]) + .0010, z, .0011)) for z in Z]; pipa(Q, (.17, .17, .165, .7, 0), 3, 'jahitan')
    for z in (-.417, -.500): Q = [(x, y + .0006, z, .0016) for x, y in prof(z)[:5]]; pipa([(-x, y, z_, r) for x, y, z_, r in Q[:0:-1]] + Q, KASAR, 3, 'jahitan')
    lipat(dict(a=(.052, .800, -.399), b=(.034, .831, -.434), c=(0, .832, -.435), d=(0, .797, -.396)), ['a b c d'], (.055, .055, .056, .5, 0), (0, .78, -.50), utuh=True, b=.003, tebal=.006, lapis=False, nama='sisipan')

# ---------- engine between the frame and the wheel ----------
def mesin():
    kotak((0, .31, -.37), (.20, .20, .34), 0, MESIN, .02, 'karter'); kotak((0, .30, -.60), (.15, .12, .22), 0, COR, .015, 'karter'); pipa([(-.16, .335, -.30, .018), (.16, .335, -.30, .018)], RANGKA, 10, 'poros')
    # right side: cast cover of the generator, water pump, drain, ribs of the cylinder
    lempeng(bulat([(-.500, .405), (-.440, .450), (-.350, .455), (-.310, .410), (-.300, .330), (-.350, .290), (-.460, .300), (-.500, .345)], .018), -.09, -.142, COR, .008, 'karter'); lempeng(bulat([(-.460, .400), (-.420, .425), (-.365, .420), (-.345, .380), (-.360, .330), (-.430, .325), (-.460, .355)], .014), -.140, -.156, MESIN, .005, 'karter', False); baut([(-.142, y, z) for y, z in ((.440, -.430), (.440, -.345), (.400, -.313), (.330, -.312), (.302, -.440), (.350, -.488))], .0065, BAJA)
    lempeng(bulat([(-.475, .268), (-.440, .290), (-.310, .285), (-.280, .240), (-.300, .185), (-.360, .165), (-.455, .180), (-.480, .220)], .014), -.07, -.150, COR, .008, 'karter'); putar((-.150, .245, -.330), (-1, 0, 0), [(0, .030), (.010, .029), (.013, .024), (.013, 1e-9)], COR, 16, 'karter'); putar((-.150, .235, -.425), (-1, 0, 0), [(0, .024), (.006, .023), (.008, .018), (.008, 1e-9)], BAJA, 14, 'karter'); baut([(-.150, .262, -.455), (-.150, .195, -.440), (-.150, .182, -.340), (-.150, .272, -.370)], .0065, BAJA)
    # intake hose, throttle body, cables, tank strap
    pipa([(-.075, .52, -.52, .026), (-.095, .53, -.47, .027), (-.095, .53, -.43, .024), (-.06, .52, -.36, .024)], KARET, 10, 'karburator'); [putar((-.088 + .004 * i, .5285, -.490 + .016 * i), (-.2, .1, 1), [(0, .0295), (.004, .0295)], KARET, 10, 'karburator') for i in range(4)]; selang([(-.150, .40, -.63), (-.165, .475, -.56), (-.160, .505, -.47), (-.150, .47, -.36), (-.145, .42, -.31)], .0075, KARET, 6); selang([(-.12, .56, -.42), (-.135, .52, -.40), (-.125, .46, -.44)], .005, KARET, 5); selang([(.11, .55, -.44), (.15, .52, -.40), (.16, .46, -.36), (.15, .40, -.33)], .006, KARET, 5)
    # stands: the centre stand folded up under the case, side stand, their springs
    for s in (1, -1): pipa([(s * .080, .195, -.330, .012), (s * .105, .160, -.400, .012), (s * .120, .150, -.490, .011)], RANGKA, 7, 'standar'); kotak((s * .124, .147, -.500), (.044, .012, .034), 0, RANGKA, .002, 'standar')
    pipa([(-.120, .164, -.440, .0095), (.120, .164, -.440, .0095)], RANGKA, 7, 'standar'); pipa([(-.10, .200, -.325, .012), (.10, .200, -.325, .012)], RANGKA, 7, 'standar'); pipa([(.120, .165, -.440, .008), (.185, .175, -.455, .008), (.225, .225, -.420, .0085), (.262, .292, -.375, .008)], RANGKA, 7, 'standar'); putar((.258, .300, -.370), (1, 0, 0), [(0, .0145), (.022, .0145), (.024, .012), (.024, 1e-9)], KARET, 12, 'standar')
    pipa([(.135, .200, -.215, .012), (.165, .185, -.240, .011), (.172, .178, -.420, .010), (.185, .182, -.445, .009)], RANGKA, 7, 'standar'); kotak((.176, .172, -.435), (.030, .010, .040), 0, RANGKA, .002, 'standar'); lempeng(bulat([(-.250, .235), (-.190, .235), (-.180, .180), (-.225, .165), (-.255, .190)], .010), .115, .135, RANGKA, .003, 'braket')
    for x, a, b in ((.150, (.215, -.235), (.200, -.395)), (.045, (.205, -.300), (.172, -.430))):  # springs
        A, B = np.array([x, *a]), np.array([x, *b]); d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 44); pipa([(*(A + (B - A) * q + .008 * (u * np.cos(g) + v * np.sin(g))), .0018) for q, g in zip(t, t * 9 * 2 * np.pi)], RANGKA, 3, 'per')

# ---------- left side: air box over the drive case ----------
def kiri():
    o = (.05, .46, -.60)
    A = dict(a1=(.250, .438, -.392), a2=(.256, .518, -.507), a6=(.247, .511, -.642), a7=(.222, .532, -.801), a3=(.208, .436, -.862), a8=(.196, .386, -.800), a5=(.250, .388, -.660), a4=(.277, .394, -.539), f0=(.212, .444, -.368), f3=(.214, .536, -.475), f1=(.196, .549, -.803), f2=(.186, .436, -.876), f8=(.170, .374, -.806), f5=(.200, .368, -.640), f4=(.205, .378, -.440), m=(.268, .450, -.600))
    lipat(A, ['a1 a2 a6 m a4', 'a6 a3 a8 a5 m', 'm a5 a4', 'a6 a7 a3', 'a2 f3 f1 a7 a6', 'a1 f0 f3 a2', 'a7 f1 f2 a3', 'a3 f2 f8 a8', 'a8 f8 f5 a5', 'a4 a5 f5 f4', 'a1 a4 f4 f0'], KASAR, o, sisi=(1,), b=.005, tebal=.004, nama='rumah_filter')
    F = [(-.362, .446), (-.470, .545), (-.540, .543), (-.640, .548), (-.806, .557), (-.832, .550), (-.884, .438), (-.812, .366), (-.640, .360), (-.430, .370)]; lempeng(bulat(F, .012), .092, .200, KASAR, .004, 'rumah_filter'); baut([(.2005, y, z) for z, y in ((-.505, .541), (-.690, .550), (-.822, .545), (-.878, .443), (-.372, .444))], .008, RANGKA, .006); selang([(.202, .449, -.366), (.202, .541, -.473), (.202, .543, -.640), (.200, .553, -.812), (.190, .440, -.880)], .0035, PLASTIK, 5, 4)
    for i in range(3): a, b = np.array([.258, .430 - .011 * i, -.402]), np.array([.283, .396 - .011 * i, -.545]); lipat(dict(a=a, b=b, c=b - [.002, .006, 0], d=a - [.002, .006, 0]), ['a b c d'], PLASTIK, o, b=.0015, tebal=.006, sisi=(1,), lapis=False, nama='rusuk')
    [putar(p, (1, .12, -.12), [(0, .0095), (.0012, .009), (.0012, .0070), (0, .0065), (0, 1e-9)], PLASTIK, 12, 'rumah_filter') for p in ((.2705, .441, -.500), (.2690, .428, -.590), (.2510, .412, -.690))]
    # drive case: front pod, a dark band across, long rear part with a ridge
    o = (.05, .28, -.60); B = dict(b1=(.248, .391, -.353), b2=(.272, .351, -.487), b6=(.252, .261, -.478), b7=(.215, .305, -.306), b3=(.256, .349, -.547), c6=(.238, .252, -.545), n2=(.250, .350, -.500), n6=(.232, .256, -.496), b4=(.190, .284, -.858), b5=(.226, .224, -.655), b8=(.190, .366, -.791), b9=(.180, .236, -.840), g1=(.185, .245, -.340), g2=(.180, .204, -.480), g3=(.170, .188, -.640), g4=(.160, .200, -.800), t1=(.190, .402, -.350), t2=(.190, .372, -.540))
    lipat(B, ['b1 b2 b6 b7', 'b3 b4 b5 c6', 'b3 b8 b4', 'b4 b9 b5', ('n2 b3 c6 n6', KASAR), ('b2 n2 n6 b6', KASAR), ('b7 b6 g2 g1', KASAR), ('b6 n6 c6 b5 g3 g2', KASAR), ('b5 b9 g4 g3', KASAR), 'b1 t1 t2 b3 n2 b2', 't2 b8 b3'], MESIN, o, sisi=(1,), b=.005, tebal=.004, nama='kotak_sabuk')
    lempeng(bulat([(-.300, .320), (-.345, .400), (-.560, .372), (-.790, .368), (-.862, .285), (-.845, .232), (-.800, .196), (-.640, .184), (-.480, .200), (-.335, .242)], .016), .075, .182, KASAR, .005, 'kotak_sabuk'); baut([(.196, .226, -.500), (.184, .212, -.822), (.192, .372, -.625)], .0095, RANGKA, .006); lipat(dict(a=(.222, .230, -.700), b=(.192, .262, -.846), c=(.186, .238, -.842), d=(.205, .212, -.720)), ['a b c d'], KILAP, o, sisi=(1,), b=.002, tebal=.003, lapis=False, nama='kotak_sabuk')
    lempeng(bulat([(-.880, .325), (-.830, .350), (-.780, .345), (-.700, .270), (-.720, .215), (-.800, .200), (-.850, .235)], .016), .082, .128, COR, .006, 'lengan'); [kotak((.129, .235 + .016 * i, -.775), (.004, .004, .09), 8, BAJA, .001, 'karter') for i in range(4)]

# ---------- exhaust on the right ----------
def knalpot():
    P = kurva([(-.030, .270, -.250), (-.075, .215, -.230), (-.130, .205, -.255), (-.185, .235, -.300), (-.215, .285, -.350), (-.228, .325, -.420)], 3); pipa(np.column_stack([P, np.interp(np.arange(len(P)), [0, 9, 15], [.0175, .020, .026])]), (.27, .25, .22, .36, .7), 10, 'pipa_knalpot'); putar(P[7], P[8] - P[6], [(0, .024), (.013, .024), (.013, .019)], BAJA, 10, 'klem')
    S = dict(a0=(.185, .428, -.452), a1=(.200, .550, -.800), b0=(.232, .432, -.446), b1=(.236, .553, -.795), c0=(.270, .405, -.459), c1=(.262, .524, -.812), d0=(.314, .345, -.500), d1=(.318, .458, -.842), e0=(.298, .291, -.545), e1=(.304, .398, -.872), f0=(.290, .283, -.550), f1=(.296, .390, -.876), g0=(.258, .250, -.553), g1=(.262, .358, -.876), h0=(.195, .262, -.530), h1=(.200, .372, -.868)); o = (-.235, .40, -.66)
    lipat(cer(S), ['a0 a1 b1 b0', 'b0 b1 c1 c0', 'c0 c1 d1 d0', 'd0 d1 e1 e0', ('e0 e1 f1 f0', HITAM), 'f0 f1 g1 g0', 'g0 g1 h1 h0', 'h0 h1 a1 a0', 'a0 b0 c0 d0 e0 f0 g0 h0', 'a1 b1 c1 d1 e1 f1 g1 h1'], (.030, .030, .031, .50, .2), o, sisi=(1,), b=.005, tebal=.004, lapis=False, nama='knalpot')
    # end piece: narrows to an upright oval with the outlet at its top
    n = np.array([0, .10, -.995]); C = lambda w, h, z, y0, x=-.236, m=18: [(x + a, y0 + b + .0, z - .12 * b) for a, b in cincin(w, h, m, 2.6)]
    kulit([C(.058, .098, -.838, .458), C(.056, .097, -.868, .456), C(.044, .092, -.895, .450), C(.040, .088, -.908, .448), C(.033, .080, -.910, .447)], RANGKA, 'ujung_knalpot'); putar((-.236, .499, -.914), (0, .05, -1), [(-.004, .0275), (.004, .026), (.005, .021), (-.012, .019), (-.012, 1e-9)], HITAM, 16, 'ujung_knalpot'); putar((-.236, .455, -.910), (0, .05, -1), [(-.002, .008), (.003, .0075), (.003, 1e-9)], BAJA, 8, 'baut'); lipat(dict(a=(-.256, .438, -.9115), b=(-.216, .438, -.9115), c=(-.222, .378, -.905), d=(-.250, .378, -.905)), ['a b c d'], KASAR, (-.236, .42, -.80), sisi=(1,), b=.002, tebal=.002, lapis=False, nama='ujung_knalpot')
    baut([(-.3185, .457, -.759), (-.3165, .394, -.566)], .0085, RANGKA, .003)
    T = dict(a=(.292, .372, -.482), b=(.288, .298, -.538), c=(.246, .262, -.540), d=(.215, .392, -.462), e=(.262, .392, -.462), f=(.252, .322, -.272), g=(.256, .300, -.262), h=(.238, .280, -.285), i=(.205, .315, -.275)); lipat(cer(T), ['e a f', 'a b g f', 'b c h g', 'd e f i', 'c d i h', 'f g h i'], (.030, .030, .031, .55, .1), (-.24, .33, -.40), sisi=(1,), b=.004, tebal=.004, lapis=False, nama='tameng')
    lempeng(bulat([(-.625, .452), (-.585, .462), (-.560, .425), (-.560, .400), (-.600, .400)], .010), -.150, -.190, MESIN, .003, 'gantungan'); baut([(-.196, .447, -.592)], .011)

# ---------- rear: arm, shock absorbers, mudguard with the plate ----------
def belakang():
    lempeng(bulat([(-.862, .330), (-.835, .340), (-.770, .312), (-.690, .290), (-.590, .250), (-.500, .215), (-.480, .190), (-.500, .170), (-.600, .195), (-.690, .202), (-.770, .205), (-.815, .228), (-.850, .285)], .014), -.102, -.124, RANGKA, .005, 'lengan'); putar((-.124, *AB), (-1, 0, 0), [(0, .033), (.006, .032), (.007, .020), (.012, .019), (.012, .013), (.018, .012), (.018, 1e-9)], ALU, 12, 'as'); baut([(-.124, .310, -.808), (-.124, .235, -.590), (-.124, .197, -.500)], .011); pipa([(-.12, *AB, .010), (.110, *AB, .010)], BAJA, 8, 'as'); putar((.050, *AB), (1, 0, 0), [(0, .060), (.034, .056), (.034, 1e-9)], COR, 16, 'lengan')
    P = bulat([(-.700, .335), (-.660, .330), (-.640, .285), (-.655, .235), (-.690, .230), (-.705, .280)], .010); lempeng(P, -.076, -.120, MESIN, .005, 'kaliper')
    for s in (1, -1):
        A, C = np.array([s * .137, .640, -.838]), np.array([s * .141, .298, -.859]); L = np.linalg.norm(C - A); d = (C - A) / L; f = lambda t, r: (*(A + d * t), r); pipa([f(0, .014), f(.030, .015), f(.031, .0265), f(.040, .0265), f(.041, .012), f(.215, .012), f(.216, .024), f(.225, .025), f(.232, .019), f(.300, .019), f(.302, .012), f(L, .012)], RANGKA, 9, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); v /= np.linalg.norm(v); t = np.linspace(0, 1, 90); g = 2 * np.pi * (17 * t - 6 * t * t); pipa([(*(A + d * (.044 + .170 * (.30 * a + .70 * a ** 1.5)) + .0265 * (u * np.cos(b) + v * np.sin(b))), .0042) for a, b in zip(t, g)], KILAP, 3, 'per'); kotak(C, (.030, .036, .036), 0, COR, .005, 'peredam'); kotak(A, (.036, .032, .032), 0, COR, .005, 'peredam'); baut([(C[0] + s * .015, C[1], C[2]), (A[0] + s * .018, A[1], A[2])], .009)
    # bridge that carries the shocks, the lamp of the plate, the carrier that hangs from it
    H = dict(a=(.150, .672, -.880), b=(.146, .648, -.800), c=(.150, .628, -.880), d=(.146, .620, -.800), e=(.060, .686, -1.000), e0=(0, .690, -1.005), f=(.064, .660, -1.005), f0=(0, .650, -1.012), g=(.060, .690, -.870), g0=(0, .692, -.870), h=(.060, .632, -.880), h0=(0, .630, -.880)); lipat(H, ['a e g b', 'e e0 g0 g', 'a c f e', 'e f f0 e0', 'c h f', 'f h h0 f0', 'a b d c'], PLASTIK, (0, .66, -.90), utuh=True, b=.003, nama='jembatan')
    kulit([[(w * np.cos(a), .672 + .013 * np.sin(a) + y, z) for a in np.arange(10) * np.pi / 5] for w, y, z in ((.026, 0, -.995), (.026, .001, -1.050), (.022, .001, -1.075), (.012, .001, -1.082))], KASAR, 'lampu_pelat')
    C = dict(a=(.052, .640, -.985), a0=(0, .640, -.990), b=(.110, .615, -.925), c=(.106, .560, -.985), d=(.088, .520, -1.030), e=(.066, .440, -1.108), e0=(0, .430, -1.140), m=(.046, .540, -1.052), m0=(0, .540, -1.060), f=(.098, .570, -.925), g=(.060, .430, -1.090)); lipat(C, ['a0 a m m0', 'a b c m', 'm c d', 'm0 m e e0', 'm d e', 'b f c', 'c f g d', 'd g e'], PLASTIK, (0, .53, -.94), utuh=True, b=.003, nama='spatbor_belakang'); kotak((0, .5545, -1.054), (.170, .024, .006), 20, KASAR, .002, 'dudukan_pelat')
    for s in (1, -1): putar((s * .120, .574, -1.018), (s, 0, -.10), [(-.006, .010), (0, .0270), (.006, .0270), (.007, .0245), (.007, 1e-9)], (.60, .16, .035, .16, 0), 16, 'mata_kucing'); pipa([(s * .095, .570, -1.000, .006), (s * .120, .574, -1.018, .006)], RANGKA, 6, 'mata_kucing')
    sabuk(AB, 28, 122, 13, garis([(28, .300), (60, .302), (122, .306)]), garis([(28, .078), (60, .088), (122, .080)]), garis([(28, .03), (60, .06), (122, .03)]), KASAR, 'spatbor_dalam')

# ---------- together: smoothing and wear as in tools/srgt.py ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); g = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([g[:, :3], np.ones(k)])); RM.append(g[:, 3:5]); WH.append(np.tile(p['roda'] + [NAIK, 0] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]
    L, im = G.aus(L); L['V'] = L['V'] + [0, NAIK, 0]
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_xmax', [L], im, size); print('p_xmax:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
