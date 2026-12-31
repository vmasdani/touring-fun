# Builds the adventure bike V-Strom 250 SX of 2022 on (jalan-desa/assets/models/p_vstrom.glb and .jpg) after photographs. Needs nothing outside the repository.
#
#   python -P tools/vstrom.py  and then  python -P tools/cat_motor.py vstrom        (--daftar: triangles per part, --potong: points of the silencer, --miring: what touches down first)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md) and moved to their new places: grips, switches, brake fluid cups and levers
# (tools/srgt_donor.npz). All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, srgt.py,
# xmax.py and gs.py. The corners were solved from a turntable set of 72 photographs (5 degrees apart, one camera, axles at z = +-0.72, 1 to 3 pixels of error);
# r(u, v, x) and l(u, v, x) are pixels of its right and left side views at the distance x from the middle plane.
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

AD, AB = np.array([.331, .720]), np.array([.314, -.720])  # axles: y, z
CAT = (.80, .80, .78, .3, .22)  # the paint: its colour is in the picture. Nothing else has this pair of roughness and metalness (aus() of gs.py looks for it)
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = Q.PLASTIK, Q.KASAR, Q.KILAP, Q.RANGKA, Q.MESIN, Q.KARET, Q.JOK
ALU, BAJA, KROM, HITAM, COR, STEN = Q.ALU, Q.BAJA, Q.KROM, Q.HITAM, Q.COR, Q.STEN
MERAH, AMBER = Q.MERAH, Q.AMBER
TANGKI = (.0135, .0135, .015, .24, .12)  # gloss black of the tank
SAMPING = (.026, .027, .029, .44, .02)  # satin black covers
TEKS = (.030, .031, .033, .62, 0)  # grained plastic
PERUNGGU = (.062, .047, .041, .40, .45)  # bronze-grey engine covers
KELABU = (.175, .178, .185, .38, .45)  # silver-grey cast plate over the frame, heel plates
PERAK = (.36, .365, .375, .36, .50)  # light rack
SEIN = (.52, .47, .42, .10, .25)
PELEK, PERPUTIH = (.016, .016, .017, .40, .3), (.36, .36, .35, .42, .1)
SKALA, ZP, YP = 500, -.835, 1.050  # pixels per metre and upper left corner (z, y) of the chart of the paint
MR = np.array([[999.2022, 175.1014, 8981.8712, 12923.5431], [-292.7349, -8995.3774, 265.6467, 12871.2105], [.9957, -.0925, -.0021, 13.2933]])  # cameras of the side views
ML = np.array([[-970.2292, -67.8158, -8986.4972, 13015.3133], [293.1977, -8999.2584, -21.4296, 12862.9505], [-.9957, -.0924, .0014, 13.3246]])
def _f(M, u, v, x): a = np.array([u * M[2] - M[0], v * M[2] - M[1]]); return [float(q) for q in np.linalg.solve(a[:, 1:3], -(a[:, 0] * x + a[:, 3]))]
r = lambda u, v, x: (x, *_f(MR, u, v, -x))
l = lambda u, v, x: (x, *_f(ML, u, v, x))
sis = lambda L, x, f=r: [(*f(q[0], q[1], x)[:0:-1], *q[2:]) for q in L]  # pixels of a side view -> outline (z, y) for lempeng(); a third number is the radius of the corner

def bangun():
    G0.PELEK = PELEK
    for ax, R, RP, w, rw, n, a in ((AD, .331, .2415, .051, .036, 'roda_depan', 90), (AB, .314, .2160, .070, .050, 'roda_belakang', 54)): G0.roda(ax, R, RP, w, rw, n, a)
    cakram(AD, -.070, .150, .112, .0045, 44); cakram(AB, -.082, .110, .072, .0045, 36)
    for ax, xx, k, m in ((AD, -.0695, .117, 6), (AB, -.0815, .078, 5)):
        putar((xx, *ax), (-1, 0, 0), [(-.03, .034), (-.006, k * .78 if m == 5 else .050), (.002, k * .78 if m == 5 else .050), (.002, .026)], PELEK, 24, 'dudukan')['roda'] = ax
        for i in range(m): a = i * 2 * np.pi / m + .3; q = lambda t, b: (ax[1] + t * np.cos(a + b), ax[0] + t * np.sin(a + b)); lempeng(np.array([q(.036, -.34), q(k, -.10), q(k, .10), q(.036, .34)]), xx + .004, xx - .002, PELEK, .001, 'dudukan')['roda'] = ax; c = q(.040, .52); putar((xx - .001, c[1], c[0]), (-1, 0, 0), [(0, .0062), (.004, .0054), (.004, 1e-9)], BAJA, 6, 'baut')['roda'] = ax
        if m == 6: putar((xx - .003, *ax), (-1, 0, 0), [(0, .116), (.0015, .116), (.0015, .108), (0, .108)], PELEK, 36, 'dudukan')['roda'] = ax
    selubung(); moncong(); lampu(); kowl(); kaca(); jam(); garpu(); kemudi(); pelindung(); tangki(); jok(); ekor(); rak(); rangka(); mesin(); lengan(); i1 = len(out); knalpot()
    for p in out[i1:]: p['lepas'] = p['V'][:, 2].max() < -.20  # the silencer with all that hangs on it: left out for the racing exhaust of modif.js

# ---------- painted shroud, black insert before it, dark gap with three fins between shroud and beak ----------
W = dict(s0=(.066, 1.0225, .036), s1=(.075, 1.0105, .015), su1=(.092, 1.0190, .172), su3=(.134, .985, .275), s2=(.183, .936, .134), s13=(.175, .944, .3115), s3=(.191, .801, .207), s4=(.1865, .616, .2365), s5=(.189, .5345, .285), s6=(.186, .537, .308), s7=(.188, .582, .336), s8=(.209, .6255, .3315), s9=(.2225, .826, .390), s10=(.162, .835, .4565), s11=(.163, .8625, .4513), s12=(.164, .8815, .436), e=(.214, .884, .262))
B = dict(su3=W['su3'], s13=W['s13'], b1=(.206, .989, .392), bq=(.139, .9875, .3915), b2=(.1245, 1.0125, .4643), b3=(.0757, .897, .599), b4=(.0739, .879, .6116), b5=(.0304, .800, .7387), b6=(.0425, .7965, .727), b7=(.0697, .8145, .661), b7b=(.0954, .8327, .597), b8=(.1203, .828, .5527), b9=(.1465, .848, .4987), b10=(.1525, .8695, .4817), b11=(.1355, .880, .4935), b12=(.160, .936, .362), fa=(.176, .928, .458), fb=(.096, .834, .640))
def selubung():
    o = (0, .78, .20)
    lipat(W, ['s0 s1 su1', 's1 s2 e su1', 'su1 e s13 su3', 's13 e s9 s12', 's12 s9 s11', 's11 s9 s10', 's2 s3 s9 e', 's3 s4 s8 s9', 's4 s5 s6 s7 s8'], CAT, o, b=.003, tebal=.008, lembut=27, nama='selubung')
    lipat(B, ['su3 bq b1', 'su3 b1 s13', 's13 b1 b12', 'bq b2 b1', 'b2 fa b1', 'b2 b3 fb fa', 'b3 b4 fb', 'b4 b5 b6 fb', 'b1 fa b12', 'fa b11 b12', 'fa fb b7b b8', 'fa b8 b9 b11', 'b9 b10 b11', 'fb b6 b7 b7b'], CAT, (0, .85, .40), b=.003, tebal=.008, lembut=27, nama='paruh')
    I = dict(i1=(.219, .823, .3925), i2=(.161, .832, .4575), i3=(.157, .802, .4585), i4=(.1745, .594, .3595), i5=(.187, .5835, .338), i6=(.2055, .625, .333), v1=(.110, .800, .430), v2=(.125, .600, .335)); lipat(I, ['i1 i2 i3', 'i1 i3 i4 i6', 'i6 i4 i5', 'i3 v1 v2 i4'], SAMPING, o, b=.0028, tebal=.008, lembut=22, nama='sisipan')
    lipat(dict(a=(.156, .884, .432), b=(.150, .866, .478), c=(.143, .847, .496), d=(.117, .826, .551), e=(.133, .8174, .525), f=(.1565, .8015, .4607), g=(.160, .833, .4525), h=(.160, .864, .446)), ['a b h', 'b c g h', 'c d e', 'c e f g'], SAMPING, o, b=.0025, tebal=.008, lembut=20, nama='isian')
    lipat(dict(a=(.150, .940, .300), b=(.134, .938, .365), c=(.124, .870, .505), d=(.140, .862, .455), e=(.142, .886, .425)), ['a b c d e'], HITAM, o, b=.001, tebal=.004, lapis=False, nama='celah')
    for i in range(3): t = i * .031; lipat(dict(a=(.166 - i * .003, .934 - t * .78, .352 + t * .92), b=(.152 - i * .003, .934 - t * .78, .374 + t * .92), c=(.150 - i * .003, .922 - t * .78, .385 + t * .92), d=(.165 - i * .003, .916 - t * .78, .366 + t * .92)), ['a b c d'], KILAP, o, b=.002, tebal=.005, nama='sirip_celah')
    cap(r(1111, 479, .160), (1, 0, 0), [(-.004, .0085), (.002, .0085), (.003, .006), (.001, .004), (.001, 1e-9)], RANGKA, 10, 'baut'); [cap((*p,), (.25, .95, 0), [(-.002, .0062), (.0015, .006), (.002, .003), (.001, 1e-9)], ALU, 9, 'baut') for p in ((.0765, 1.0185, .062), (.0945, 1.0135, .176))]
    kotak((0, .86, .36), (.21, .13, .20), 0, HITAM, .02, 'rongga'); kotak((0, .84, .20), (.27, .20, .16), -6, HITAM, .02, 'rongga')
    # dark inner side of the shroud towards the engine, and the folded black cover beside the cylinder
    lipat(dict(a=(.168, .790, .215), b=(.166, .620, .242), c=(.166, .555, .290), d=(.115, .600, .325), e=(.110, .780, .330)), ['a b c d e'], KASAR, (.3, .68, .25), b=.002, tebal=.004, lapis=False, nama='dalam'); lipat(dict(a=(.150, .745, .190), b=(.172, .740, .215), c=(.170, .640, .235), d=(.142, .640, .170), e=(.140, .692, .150), f=(.120, .580, .235), g=(.163, .580, .262)), ['a b c e', 'e c d', 'c g f d'], PLASTIK, o, b=.0028, tebal=.006, lembut=8, nama='tutup_silinder')

# ---------- between the beak's arms: ridge, chin, underside ----------
def moncong():
    N = dict(b3=(.0757, .894, .599), b4=(.0720, .877, .6105), b5=(.0290, .7985, .7375), k=(.030, .862, .628), k0=(0, .858, .634), t=(.0150, .796, .744), t0=(0, .796, .746), j=(.052, .872, .620)); lipat(N, ['b4 b5 t k j', 'k t t0 k0'], (.030, .031, .034, .36, .05), (0, .8, .5), utuh=True, b=.002, tebal=.006, lembut=8, nama='moncong')
    U = dict(b5=(.029, .797, .737), t0=(0, .794, .745), b6=(.0415, .795, .726), b7=(.068, .812, .660), b7b=(.093, .830, .597), b8=(.118, .826, .552), u0=(0, .800, .640), u1=(0, .815, .540), u2=(.060, .812, .540)); lipat(U, ['t0 b5 b6 b7 u0', 'b7 b7b u2 u1 u0', 'b7b b8 u2'], KASAR, (0, .95, .55), utuh=True, b=.002, tebal=.004, nama='bawah')
    kotak((0, .885, .515), (.15, .15, .10), 18, HITAM, .02, 'rongga')
    # indicators on arms
    for s in (1, -1):
        balok([(.085, 1.040, .530, .010, .013), (.142, 1.041, .528, .009, .011)], PLASTIK, 'sein', (s,)); H = lambda x, k: [(s * x, 1.0405 + .0175 * k * np.sin(a) * (1.0 if np.sin(a) > 0 else .9), .531 + .0215 * k * np.cos(a)) for a in np.arange(10) * np.pi / 5]
        kulit([H(.138, .62), H(.144, .95), H(.152, 1.0)], PLASTIK, 'sein'); kulit([H(.152, .97), H(.166, .95), H(.182, .74), H(.194, .40), H(.198, .10)], SEIN, 'sein'); kotak((s * .164, 1.040, .5495), (.018, .012, .005), 0, AMBER, .001, 'sein')

# ---------- headlamp: open bowl with three rows of reflectors; its glass is KACA_ASLI in modif.js ----------
LAMPU = [(0, 1.036), (.052, 1.035), (.0665, 1.021), (.0800, 1.005), (.0785, .978), (.0640, .925), (.0520, .899), (.0255, .8735), (0, .8715)]  # right half of the rim: x, y
ZL = lambda x, y: float(np.interp(y, [.87, .90, .96, 1.01, 1.04], [.653, .650, .637, .619, .604])) - 4.2 * x * x
def lampu():
    P = LAMPU + [(-x, y) for x, y in LAMPU[-2:0:-1]]; c = .958; R = lambda k, d: [(x * k, c + (y - c) * k, ZL(x, y) + d) for x, y in P]
    kulit([R(1.02, -.080), R(1.075, -.022), R(1.075, -.002), R(1.045, .002), R(1.0, .0005), R(.985, -.004), R(.965, -.062)], KILAP, 'rumah_lampu')
    CER = (.62, .63, .65, .14, .7); GEL = (.30, .31, .33, .22, .6)
    lebar = lambda y: float(np.interp(y, [.8715, .8735, .899, .925, .978, 1.005, 1.021, 1.035], [.020, .0255, .052, .064, .0785, .080, .0665, .052]))
    def baris(y0, y1, n, m1, m2, d0, d1):  # a row of small upright mirrors, each a shallow trough
        for i in range(n):
            for s in (1, -1):
                w0, w1 = lebar(y0) * .95, lebar(y1) * .95; a, b = i / n, (i + .92) / n; mk = lambda x0, x1, x2, x3, e: [(s * x0, y0, ZL(x0, y0) - d0 - e), (s * x1, y0, ZL(x1, y0) - d0 - e), (s * x2, y1, ZL(x2, y1) - d1 - e), (s * x3, y1, ZL(x3, y1) - d1 - e)]; V = mk(w0 * a, w0 * b, w1 * b, w1 * a, 0); m_ = [((V[0][j] + V[1][j]) / 2) for j in range(3)]; m2_ = [((V[2][j] + V[3][j]) / 2) for j in range(3)]; m_[2] -= .010; m2_[2] -= .010; V += [m_, m2_]; F = [[0, 4, 5], [0, 5, 3], [4, 1, 2], [4, 2, 5]]
                p = _isi('reflektor', V, F, m1 if i % 2 == 0 else m2); t = p['V'][p['F']]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p['F'] = np.where((q[:, 2] < 0)[:, None], p['F'][:, ::-1], p['F'])
    kulit([R(.962, -.066), R(.962, -.056)], GEL, 'dasar_lampu'); baris(1.003, 1.029, 6, CER, GEL, .010, .016); baris(.946, .986, 5, CER, (.34, .35, .37, .2, .7), .010, .020); baris(.888, .926, 4, (.40, .41, .43, .2, .7), GEL, .008, .016)
    # two bright bars of light across
    for y0, y1, w in ((.988, 1.001, .97), (.929, .943, .96)):
        V = []
        for x_ in np.linspace(-1, 1, 9): V += [[x_ * lebar(y0) * w, y0, ZL(x_ * lebar(y0), y0) - .005], [x_ * lebar(y1) * w, y1, ZL(x_ * lebar(y1), y1) - .005]]
        F = [t for i in range(8) for a in [2 * i] for t in ([a, a + 2, a + 1], [a + 1, a + 2, a + 3])]; p = _isi('garis_lampu', V, F, (.95, .97, 1., .3, 0)); t = p['V'][p['F']]; q = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); p['F'] = np.where((q[:, 2] < 0)[:, None], p['F'][:, ::-1], p['F'])

# ---------- black cowl: from the lamp up to the screen, its sides, the hood over the display ----------
K = dict(a=(.0835, .994, .596), a2=(.066, .925, .628), a3=(.084, 1.012, .587), b=(.056, 1.043, .592), b0=(0, 1.043, .600), b2=(.1235, 1.010, .463), b3=(.0755, .895, .598), c=(.108, 1.046, .548), c0=(0, 1.100, .588), c1=(.070, 1.098, .570), c2=(.104, 1.090, .535), d=(.112, 1.120, .495), e=(.098, 1.150, .500), g=(.128, 1.060, .455), h=(.131, 1.072, .413), h2=(.128, 1.018, .412), k=(.108, 1.146, .457), m=(.100, 1.205, .440), n=(.0665, 1.232, .4115), n0=(0, 1.234, .412), p=(.060, 1.150, .520), p0=(0, 1.146, .532), q=(.120, 1.092, .478))
def kowl():
    o = (0, 1.05, .38)
    lipat(K, ['a a2 b3', 'a b3 b2 c', 'a3 a c', 'b a3 c c1', 'b0 b c1 c0', 'c c2 c1', 'c b2 g q c2', 'c2 q d', 'g b2 h2 h', 'q g h', 'd q h k', 'c1 c2 d e', 'c0 c1 e p p0', 'd k m e', 'e m n p', 'p n n0 p0'], SAMPING, o, utuh=True, b=.0028, tebal=.006, lembut=16, belakang=PLASTIK, nama='kowl')
    kotak((0, 1.058, .606), (.070, .030, .016), 14, PLASTIK, .003, 'dudukan_plat')  # what the front plate is screwed to
    # two clamps with two bolts each that hold the screen
    for s in (1, -1):
        A, B_ = np.array([s * .0495, 1.206, .5235]), np.array([s * .050, 1.157, .5470]); d = (A - B_) / np.linalg.norm(A - B_); n = np.cross([s * 1., 0, 0], d); n = n * np.sign(n[2]); u = np.cross(d, n); P = [(u * a + d * b) for a, b in [(.0105 * np.cos(t), .0105 * np.sin(t) + (np.linalg.norm(A - B_) if t < np.pi else 0)) for t in np.arange(12) * np.pi / 6 + .01]]
        kulit([[B_ + q * k + n * h for q in P] for k, h in ((1, -.022), (1.0, .000), (.93, .003), (.70, .003), (.66, .001))], RANGKA, 'jepit_kaca'); [putar(c + n * .002, n, [(-.002, .0072), (.003, .0068), (.004, .004), (.0025, .003), (.0025, 1e-9)], ALU, 9, 'baut_kaca') for c in (A, B_)]

# ---------- screen: a thin rim; the clear pane itself is KACA_ASLI in modif.js ----------
BW = [(0, 1.088, .597), (.036, 1.090, .592), (.070, 1.098, .576), (.098, 1.118, .546), (.110, 1.150, .521), (.106, 1.180, .5085), (.114, 1.215, .491), (.1275, 1.258, .470), (.1285, 1.285, .4615)]
AT = [(0, 1.345, .4895), (.035, 1.3475, .4840), (.070, 1.3545, .4700), (.100, 1.3580, .4530), (.114, 1.3560, .4440), (.1195, 1.3480, .4430), (.1220, 1.335, .4465), (.1250, 1.315, .4530), (.1283, 1.287, .4612)]
def kaca():
    m = lambda L: [(-x, y, z) for x, y, z in L[:0:-1]] + L; [pipa([(*p, .0019) for p in kurva(m(L), 2)], (.075, .080, .086, .12, .1), 4, 'bibir_kaca') for L in (BW, AT)]

# ---------- instrument: wide display in a six-sided frame, set in a dark hood ----------
def jam():
    n = np.array([0, .36, -.933]); n /= np.linalg.norm(n); o = np.array([0, 1.131, .411]); u, v = np.array([-1., 0, 0]), np.array([0, -n[2], n[1]]); T = lambda a, b, h=0: o + u * a + v * b + n * h
    def muka(P, mt, h, nama='jam'): A = np.array(P, float); F = np.array(X.telinga(A)); p = _isi(nama, [T(a, b, h) for a, b in A], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    L8 = [(-.058, .044), (.058, .044), (.086, .036), (.091, .010), (.082, -.034), (.060, -.046), (-.060, -.046), (-.082, -.034), (-.091, .010), (-.086, .036)]; O = lambda k, h: [T(a * k, b * k, h) for a, b in L8]; kulit([O(.9, -.055), O(1.03, -.020), O(1.03, .004), O(.985, .0055), O(.95, .0010)], PLASTIK, 'jam'); muka([(a * .955, b * .955) for a, b in L8], KILAP, .0014)
    # wall round the dial: hood above, console below
    J = dict(a=(.060, 1.182, .398), a0=(0, 1.184, .397), b=(.094, 1.166, .404), c=(.096, 1.128, .420), d=(.084, 1.094, .428), e=(.060, 1.084, .432), e0=(0, 1.084, .432), n=(.063, 1.228, .413), n0=(0, 1.230, .4135), m=(.097, 1.202, .438), k=(.106, 1.146, .4545), h=(.128, 1.070, .413), g=(.082, 1.020, .395), g0=(0, 1.020, .395)); lipat(J, ['a0 a n n0', 'a b m n', 'b c k m', 'c d h k', 'd e g h', 'e e0 g0 g'], PLASTIK, (0, 1.12, .60), utuh=True, b=.0018, tebal=.004, lapis=False, lembut=16, nama='jam')
    A_ = (.50, .53, .60, .62, 0); muka([(-.046, -.023), (.046, -.023), (.046, .031), (-.046, .031)], RANGKA, .0018); muka([(-.043, -.020), (.043, -.020), (.043, .028), (-.043, .028)], A_, .0024)
    def seg(L_, mt, h=.0030): p = _isi('jarum', [T(a, b, h) for x0, y0, x1, y1 in L_ for a, b in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + q for q in t] for i in range(len(L_)) for t in ((0, 1, 2), (0, 2, 3))], mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    TINTA = (.050, .040, .110, .55, 0); D = lambda x, y, k, s: [q for i, q in enumerate([(x - .005 * k, y + .0095 * k, x + .005 * k, y + .012 * k), (x + .0042 * k, y, x + .0068 * k, y + .0115 * k), (x + .0042 * k, y - .0115 * k, x + .0068 * k, y), (x - .005 * k, y - .012 * k, x + .005 * k, y - .0095 * k), (x - .0068 * k, y - .0115 * k, x - .0042 * k, y), (x - .0068 * k, y, x - .0042 * k, y + .0115 * k), (x - .005 * k, y - .00125 * k, x + .005 * k, y + .00125 * k)]) if s[i] == '1']
    seg(D(-.003, .0015, .95, '1111001') + D(.0135, .0015, .95, '1011011') + D(.0335, -.001, .72, '1101101') + [(-.012 + .0046 * i, .0165, -.0084 + .0046 * i, .0215) for i in range(5)] + [(-.012, .0148, .040, .0156)] + [(-.012 + .0104 * i, .0225, -.0114 + .0104 * i, .0245) for i in range(6)] + D(-.034, -.013, .28, '1101101') + D(-.029, -.013, .28, '1111110') + D(-.024, -.013, .28, '0110000') + [(-.018 + .0055 * i, -.0165, -.0145 + .0055 * i, -.0120) for i in range(6)] + [(.024 + .0042 * i, .0245, .0268 + .0042 * i, .0272) for i in range(4)] + [(-.036, -.004, -.0325, .012), (-.036, .0085, -.022, .012), (-.0245, .0055, -.0215, .015)], TINTA)
    seg([(-.0655, .000, -.0585, .007)], (.09, .09, .095, .5, 0), .0020); seg([(.0585, -.003, .0655, .004)], (.09, .09, .095, .5, 0), .0020); [seg([(-.070, .020 - .008 * i, -.066, .0225 - .008 * i)], c, .0021) for i, c in enumerate(((.02, .28, .05, .5, 0), (.5, .2, .01, .5, 0)))]
    kotak((0, 1.068, .4075), (.040, .010, .003), 21, (.36, .010, .010, .5, 0), .0008, 'jam'); kotak((0, 1.095, .462), (.14, .08, .04), 15, HITAM, .01, 'jam'); kotak((0, .985, .400), (.22, .012, .20), 6, HITAM, .003, 'lantai')  # a dark floor: no daylight between dial and cowl

# ---------- front end ----------
GP = lambda y: .490 - .462 * (y - .7315)  # the fork's middle line
def garpu():
    XG = .1075; L = lambda y, q, s, d=0: (s * XG, y, GP(y) + d, q); ax_ = (0, .908, -.4195)
    for s in (1, -1):
        pipa([L(.960, .0185, s), L(.640, .0185, s)], (.60, .60, .61, .14, .9), 14, 'garpu'); pipa([L(.800, .0215, s), L(.776, .0235, s), L(.768, .0235, s)], KARET, 12, 'garpu'); pipa([L(.662, .0200, s), L(.660, .0265, s), L(.640, .0270, s), L(.625, .0255, s), L(.420, .0250, s), L(.372, .0255, s), L(.330, .0235, s), L(.300, .015, s)], RANGKA, 14, 'garpu')
        putar((s * XG, .960, GP(.960)), ax_, [(0, .0195), (.006, .0195), (.009, .016), (.009, 1e-9)], KROM, 14, 'garpu'); putar((s * XG, .969, GP(.969) - .001), ax_, [(0, .008), (.003, .0075), (.003, 1e-9)], RANGKA, 6, 'garpu')
        kulit([[(s * (XG + a), AD[0] + q * np.sin(t), AD[1] + q * np.cos(t)) for t in np.arange(12) * np.pi / 6] for a, q in ((-.022, .020), (-.014, .026), (.014, .026), (.020, .021))], RANGKA, 'kaki_garpu'); putar((s * (XG + .017), *AD), (s, 0, 0), [(0, .0145), (.006, .0135), (.006, .008), (.001, .007), (.001, 1e-9)], ALU, 10, 'as')
        putar((s * .1405, .5235, .5350), (s, 0, 0), [(-.006, .0265), (.001, .0265), (.0045, .0250), (.005, 1e-9)], (.62, .13, .010, .30, 0), 20, 'mata_kucing'); putar((s * .1385, .5235, .5350), (s, 0, 0), [(-.006, .0290), (.004, .0290), (.004, .0262)], RANGKA, 18, 'mata_kucing'); batang((XG, .530, .565), (.134, .5235, .537), .008, RANGKA, sisi=(s,))
    for y, d, m in ((.935, .036, RANGKA), (.808, .044, RANGKA)): a = GP(y); kulit([[(q[0], y + e, a - .46 * e + q[1]) for q in bulat([(-.136, .020, .02), (-.136, -.022, .02), (-.085, -.030, .012), (-.035, -d, .012), (.035, -d, .012), (.085, -.030, .012), (.136, -.022, .02), (.136, .020, .02), (.098, .030, .012), (.030, .014, .01), (-.030, .014, .01), (-.098, .030, .012)])] for e in (-.014, -.010, .010, .014)], m, 'segitiga')
    pipa([(0, .925, GP(.925) - .035, .027), (0, .800, GP(.800) - .035, .030)], RANGKA, 12, 'kepala'); pipa([(-.090, *AD, .010), (.090, *AD, .010)], BAJA, 8, 'as'); putar((0, .950, GP(.950) - .030), ax_, [(-.01, .020), (.006, .020), (.008, .017), (.008, .006), (.004, .005), (.004, 1e-9)], BAJA, 14, 'kepala')
    # caliper behind the right leg on its bracket, hose
    P = bulat(sis([(1352, 745), (1376, 738), (1394, 750), (1394, 786), (1372, 792), (1350, 782)], .09), .008); lempeng(P, -.044, -.062, RANGKA, .004, 'kaliper'); lempeng(P, -.078, -.110, RANGKA, .007, 'kaliper'); [putar((-.109, *r(1370, v, .11)[1:]), (-1, 0, 0), [(0, .0135), (.005, .0125), (.006, .009), (.006, 1e-9)], MESIN, 12, 'kaliper') for v in (756, 776)]
    lempeng(bulat(sis([(1356, 722), (1384, 716), (1408, 742), (1420, 770), (1400, 778), (1378, 758), (1358, 738)], .10), .006), -.086, -.098, RANGKA, .003, 'kaliper'); baut([(-.099, *r(u, v, .10)[1:]) for u, v in ((1379, 723), (1405, 755))], .0085, ALU, .006); selang([(-.105, *r(1345, 745, .10)[1:]), (-.128, *r(1325, 700, .12)[1:]), (-.130, *r(1310, 630, .12)[1:]), (-.122, *r(1290, 590, .12)[1:]), (-.112, *r(1268, 530, .11)[1:]), (-.085, .76, .39), (-.05, .86, .36)], .0056, KARET, 6)
    # beak over the wheel: flat topped blade, side plates down the fork legs; rear flap behind the wheel
    a_ = lambda u, v, x: r(u, v, x); F = dict(p0=(0, *a_(1384, 507, 0)[1:]), q0=(0, *a_(1430, 512, 0)[1:]), t0=(0, *a_(1500, 520, 0)[1:]), w0=(0, *a_(1560, 535, 0)[1:]), z0=(0, .6420, .9000), z=(.026, .6400, .8950), w=(.058, *a_(1540, 541, .058)[1:]), t=(.070, *a_(1488, 528, .070)[1:]), q=(.075, *a_(1430, 521, .075)[1:]), p=(.080, *a_(1392, 520, .080)[1:]), k=(.090, *a_(1478, 536, .09)[1:]), k1=(.076, *a_(1560, 553, .070)[1:]), k2=(.088, *a_(1512, 562, .085)[1:]), n=(.106, *a_(1424, 583, .106)[1:]), n1=(.100, *a_(1476, 584, .098)[1:]), n2=(.108, *a_(1446, 606, .108)[1:]), n3=(.111, *a_(1424, 600, .111)[1:]))
    lipat(F, ['p0 q0 q p', 'q0 t0 t q', 't0 w0 w t', 'w0 z0 z w', 'p q k n', 'q t k', 't w k1 k', 'w z k1', 'k k1 k2', 'k k2 n1 n', 'n n1 n2 n3'], SAMPING, (0, .56, .66), utuh=True, b=.0028, tebal=.006, lembut=26, nama='spatbor')
    lipat(dict(a=(.100, *a_(1342, 497, .10)[1:]), b=(.095, *a_(1368, 499, .095)[1:]), c=(.088, *a_(1384, 512, .088)[1:]), d=(.113, *a_(1420, 590, .113)[1:]), e=(.117, *a_(1428, 610, .117)[1:]), f=(.119, *a_(1448, 655, .117)[1:]), g=(.130, *a_(1424, 652, .129)[1:]), h=(.129, *a_(1382, 606, .128)[1:]), i=(.123, *a_(1362, 560, .122)[1:]), j=(.112, *a_(1346, 512, .111)[1:]), m=(.126, *a_(1405, 600, .126)[1:])), ['a b j', 'b c d i j', 'i d m h', 'd e m', 'e f g m', 'g h m'], TEKS, (0, .60, .60), b=.0026, tebal=.006, lembut=20, nama='sayap_spatbor'); lipat(dict(a=(.1315, *a_(1389, 609, .131)[1:]), b=(.1305, *a_(1420, 612, .1305)[1:]), c=(.1295, *a_(1440, 648, .1295)[1:]), d=(.1325, *a_(1424, 645, .1325)[1:]), e=(.133, *a_(1398, 620, .133)[1:])), ['a b c d e'], PLASTIK, (0, .6, .6), b=.002, tebal=.003, lapis=False, nama='sayap_spatbor'); cap(r(1409, 623, .1325), (1, 0, 0), [(-.003, .0078), (.003, .0072), (.004, .004), (.002, 1e-9)], ALU, 10, 'baut')
    sabuk(AD, 118, 188, 12, garis([(118, .350), (150, .356), (188, .358)]), garis([(118, .058), (140, .064), (175, .060), (188, .046)]), garis([(118, .05), (150, .055), (188, .022)]), PLASTIK, 'spatbor_belakang')

# ---------- handlebar: grips, switches, cups and levers of the donor on a tapered bar, mirrors ----------
def kemudi():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, KK = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); warna = {105: RANGKA, 111: RANGKA, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}; DX, DY, DZ = -.047, -.1095, -.022  # against the place in gs.py
    for i, k in enumerate(d['k0']):
        s_ = KK == i; u, g = np.unique(F[s_], return_inverse=True); P = V[u]; g = g.reshape(-1, 3)
        if np.ptp(P, axis=0).max() < .009: continue
        _, a, w = np.unique(np.round(P / .0025).astype(int), axis=0, return_index=True, return_inverse=True); g = w.ravel()[g]; g = g[(g[:, 0] != g[:, 1]) & (g[:, 1] != g[:, 2]) & (g[:, 0] != g[:, 2])]; P, u = P[a], a; s = np.sign(P[:, 0].mean()); P = P - [[0, 0, .30]] * np.clip(np.abs(P[:, :1]) - .34, 0, .2) * (P[:, 2:] > .235) if int(k) in (105, 111) else P; P = np.column_stack([P[:, 0] + s * (.021 + DX), P[:, 1] - .0035 + DY, P[:, 2] - (.038 if s > 0 else .046) + DZ]); P[:, 2] = np.where((np.abs(P[:, 0]) > .33) & (P[:, 2] > .17), np.minimum(P[:, 2], np.interp(np.abs(P[:, 0]), [.33, .43], [.292, .172])), P[:, 2]); q = P.max(0) - P.min(0); m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=P, F=g.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    for s in (1, -1):
        g = lambda x, y, z: (s * (x + DX), y + DY, z + DZ); T = kurva([g(.462, 1.2015, .162), g(.335, 1.199, .221), g(.250, 1.190, .258), (s * .128, 1.018, .258), (s * .085, 1.008, .262), (s * .042, 1.007, .263), (0, 1.007, .263)], 3); pipa([(*p, q) for p, q in zip(T, np.linspace(.0112, .0128, len(T)))], RANGKA, 10, 'stang'); pipa([(*g(.340, 1.199, .2185), .0165), (*g(.444, 1.201, .1705), .0165)], KARET, 10, 'gagang'); putar(g(.446, 1.2012, .1695), (s, 0, -.46), [(0, .0160), (.006, .0165), (.014, .0150), (.030, .0125), (.034, .0105), (.034, 1e-9)], RANGKA, 12, 'ujung_stang')
        P2 = lambda y, w: [(s * .040 + a * w, y, .270 - (y - .95) * .30 + b * w * 1.2) for a, b in bulat([(-1, -1), (1, -1), (1, 1), (-1, 1)], .3, 2)]; kulit([P2(.945, .015), P2(.996, .0165)], RANGKA, 'jepit'); [putar((s * .040, 1.0265, z), (0, 1, 0), [(-.004, .0068), (.004, .0062), (.004, .0036), (.001, .0034), (.001, 1e-9)], ALU, 8, 'baut') for z in (.246, .280)]
        if s < 0: kotak((-.226, 1.120, .212), (.020, .012, .014), 0, MERAH, .002, 'saklar')
        # mirror: rubber boot, bent stem, a five-sided head that is widest outside
        pipa([(s * .206, 1.092, .206, .0125), (s * .2065, 1.112, .206, .0120), (s * .207, 1.140, .206, .0095), (s * .207, 1.144, .206, .006)], KARET, 9, 'spion'); selang([(s * .207, 1.136, .206), (s * .208, 1.157, .204), (s * .222, 1.177, .200), (s * .312, 1.244, .180)], .0052, RANGKA, 6, 3)
        c = np.array([s * .368, 1.264, .156]); n = np.array([-s * .20, .05, -1.]); n /= np.linalg.norm(n); H0 = [(.4377, 1.2909, .134), (.3887, 1.3095, .164), (.345, 1.290, .168), (.3015, 1.2585, .178), (.310, 1.232, .176), (.3374, 1.2185, .168), (.3998, 1.2225, .142)]; e = np.array([s, 0, 0]) - n * (np.array([s, 0, 0]) @ n); e /= np.linalg.norm(e); v = np.cross(n, e); v *= np.sign(v[1]); H = bulat([((np.array([s * a, b, z]) - c) @ e, (np.array([s * a, b, z]) - c) @ v, .012) for a, b, z in H0], .012, 4)
        O = lambda k, dn, gx=0, gy=0: [c + e * (a * k + gx) + v * (b * k + gy) + n * dn for a, b in H]; kulit([O(.40, -.036, -.014, -.004), O(.80, -.027, -.004), O(.985, -.009), O(1.0, .0), O(.975, .0045)], PLASTIK, 'spion'); kulit([O(.930, .0), O(.920, .0052)], (.5, .55, .6, .05, 1), 'cermin')
        selang([g(.215, 1.180, .295), (s * .140, 1.030, .330), (s * .078, .975, .370), (s * .045, .900, .350)], .0052, KARET, 4, 3); selang([g(.235, 1.200, .305), (s * .150, 1.050, .345), (s * .092, .985, .385), (s * .05, .890, .360)], .0040, KARET, 4, 3)
    # ignition lock in its collar before the clamp, with the key in it, and the wiring beside it
    putar((0, .990, .338), (0, .96, -.28), [(0, .030), (.014, .029), (.018, .025), (.020, .019), (.018, .0185), (.018, 1e-9)], PLASTIK, 18, 'kunci'); putar((0, 1.008, .333), (0, .96, -.28), [(0, .0165), (.004, .016), (.005, .012), (.005, 1e-9)], BAJA, 14, 'kunci'); kotak((0, 1.020, .330), (.004, .022, .013), -16, BAJA, .0008, 'kunci'); kotak((0, 1.038, .325), (.009, .022, .024), -16, KASAR, .003, 'kunci')
    [selang([(s * .030, .990, .385), (s * .055, .996, .350), (s * .062, .992, .310), (s * .040, .975, .285)], .0055, KARET, 5, 3) for s in (1, -1)]; kotak((0, .993, .372), (.110, .012, .030), 6, PLASTIK, .004, 'kunci')
    # the wide upper clamp with its waist
    P = bulat([(-.062, .228, .012), (-.026, .236, .012), (.026, .236, .012), (.062, .228, .012), (.060, .258, .014), (.040, .264, .01), (.062, .292, .012), (.028, .298, .012), (0, .276, .02), (-.028, .298, .012), (-.062, .292, .012), (-.040, .264, .01), (-.060, .258, .014)], .012); kulit([[(a * k, y, .263 + (b - .263) * k) for a, b in P] for k, y in ((1, 1.004), (1, 1.021), (.95, 1.0255))], RANGKA, 'jepit')

# ---------- hand guards ----------
def pelindung():
    P = dict(a=(.434, 1.080, .1915), b=(.4285, 1.106, .194), c=(.3795, 1.139, .262), d=(.350, 1.139, .286), e=(.268, 1.118, .290), f=(.200, 1.094, .3065), g=(.168, 1.083, .3075), h=(.1665, 1.070, .3065), i=(.205, 1.062, .325), j=(.252, 1.050, .331), k=(.300, 1.047, .316), l=(.4275, 1.062, .194), m=(.340, 1.083, .309), m2=(.262, 1.078, .325), t=(.437, 1.090, .160), t2=(.433, 1.066, .160))
    lipat(P, ['b c m a', 'c d e m', 'e f m2 m', 'f g h i m2', 'a m k l', 'm m2 j k', 'm2 i j', 'b a t', 'a l t2 t'], TEKS, (.30, 1.09, .16), b=.0028, tebal=.006, lembut=26, belakang=KASAR, nama='pelindung')
    pipa2([(.4345, 1.0800, .1905, .0022), (.340, 1.0825, .3095, .0022), (.262, 1.0775, .3255, .0022), (.215, 1.073, .3215, .0014)], HITAM, 4, 'alur'); cap((.196, 1.0835, .3135), (-.30, .25, .92), [(-.004, .0078), (.003, .0074), (.0035, .004), (.001, .0035), (.001, 1e-9)], BAJA, 9, 'baut'); cap((.172, 1.077, .3090), (-.30, .25, .92), [(-.004, .0068), (.003, .0064), (.0035, 1e-9)], BAJA, 9, 'baut'); balok([(.180, 1.078, .300, .009, .008), (.176, 1.082, .262, .010, .008), (.182, 1.086, .236, .012, .010)], RANGKA, 'pelindung'); balok([(.424, 1.078, .180, .007, .012), (.420, 1.090, .146, .009, .013)], RANGKA, 'pelindung')

# ---------- tank: gloss black sides, satin cover on top, grained knee pads ----------
def tangki():
    o = (0, .84, .02); t = dict(t1=(.0725, 1.0085, .0155), t2=(.0530, .900, -.148), k0=(.0825, .876, -.131), k1=(.1215, .9845, -.0025), k2=(.156, .958, .071), s2=(.1805, .933, .137), s3=(.188, .801, .209), kd=(.158, .757, .2185), kc=(.165, .830, .092), kb=(.1262, .8405, -.039), ka=(.103, .741, -.137), q2=(.0915, .848, -.130), q3=(.0905, .787, -.150), n=(.143, .900, -.010), n2=(.176, .885, .120), q0=(.030, .872, -.166))
    lipat(t, ['t1 t2 k0 k1', 't1 k1 k2 s2', 'k0 q2 kb n k1', 'k1 n k2', 'n n2 k2', 'k2 n2 s2', 'n kb kc n2', 'n2 kc kd s3', 'n2 s3 s2', 'q2 q3 ka kb', 't2 q0 q3 q2 k0'], TANGKI, o, b=.0028, tebal=.007, lembut=30, nama='tangki')
    # cover: rows from the middle outwards, a hollow round the cap
    zz = [.276, .225, .172, .120, .070, .030, -.004, -.047, -.090, -.126, -.150, -.166]; ya = garis([(.276, .985), (.225, 1.000), (.172, 1.014), (.120, 1.018), (.070, 1.0205), (.030, 1.0205), (-.004, 1.0135), (-.047, .993), (-.090, .963), (-.126, .934), (-.150, .907), (-.166, .880)]); wt = garis([(.276, .118), (.172, .088), (.036, .064), (.0155, .071), (-.148, .0525), (-.166, .042)]); ys = garis([(.276, .984), (.172, 1.016), (.036, 1.020), (.0155, 1.007), (-.148, .899), (-.166, .871)])
    bidang([[(wt(z) * k, ya(z) * (1 - k ** 3) + ys(z) * k ** 3 - .001 * k - .010 * np.exp(-((z - .105) / .060) ** 2) * (k < .7), z) for z in zz] for k in (0, .34, .66, .88, 1)], 16, 6, SAMPING, o, 'tangki_atas')
    n = np.array([0, .99, .10]); n /= np.linalg.norm(n); c = (0, 1.0085, .105); putar(c, n, [(-.010, .050), (.003, .0495), (.006, .046), (.0062, .037)], ALU, 26, 'tutup_tangki'); putar(c, n, [(.0055, .037), (.0072, .036), (.0074, .014), (.0088, .013), (.0088, 1e-9)], MESIN, 20, 'tutup_tangki'); [putar((.0415 * np.cos(a), 1.0148 - .0415 * np.sin(a) * .10, .1055 + .0415 * np.sin(a)), n, [(0, .0032), (.0012, 1e-9)], BAJA, 5, 'baut') for a in np.arange(5) * 2 * np.pi / 5 + .8]
    lipat(dict(a=(0, .880, -.166), b=(.050, .872, -.163), c=(.092, .790, -.152), d=(.088, .755, -.160), d0=(0, .755, -.170)), ['a b c d d0'], PLASTIK, (0, .85, .10), utuh=True, b=.002, tebal=.005, lapis=False, nama='bantalan')
    pipa2([(.0735, 1.0065, .0135, .0016), (.0535, .8985, -.149, .0016)], HITAM, 4, 'alur')
    k = dict(a=(.106, .7395, -.137), b=(.1275, .8375, -.039), c=(.1685, .827, .092), d=(.1605, .7555, .218), e=(.150, .716, .158), f=(.1200, .660, .0215), g=(.110, .630, -.002), m=(.133, .706, .007), m2=(.163, .752, .183))
    lipat(k, ['a b c m2 m', 'c d m2', 'm m2 d e f', 'a m f g'], TEKS, (0, .76, .0), b=.003, tebal=.008, lembut=14, nama='bantal_lutut')
    # raised pattern on the pad: rows of small three-armed ribs
    A, Bv, C_ = np.array(k['m']), np.array(k['m2']) - np.array(k['m']), np.array(k['b']) - np.array(k['m'])
    N_ = np.cross(Bv, C_); N_ = N_ / np.linalg.norm(N_); N_ = N_ if N_[0] > 0 else -N_; e1 = Bv / np.linalg.norm(Bv); e2 = np.cross(N_, e1); e2 = e2 if e2[1] > 0 else -e2; muka = np.array([k[q] for q in 'abc']); pj = lambda p: ((p - A) @ e1, (p - A) @ e2); XB = .175; OP = np.array([pj(np.array(k[q])) for q in ('a', 'b', 'c', 'm2', 'm')]); I_ = ciut(OP, .012)
    def di(p): return all(np.sign((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) == np.sign((I_[1][0] - I_[0][0]) * (I_.mean(0)[1] - I_[0][1]) - (I_[1][1] - I_[0][1]) * (I_.mean(0)[0] - I_[0][0])) for a, b in zip(I_, np.roll(I_, -1, 0)))
    TT = np.concatenate([q['V'][q['F']] for q in out if q['name'] == 'bantal_lutut']); TT = TT[(TT[:, :, 0] > .05).all(1)]
    def tg(a, b):  # height of the pad over the plane of the pattern
        o_ = A + e1 * a + e2 * b + N_ * .2; e_, f_ = TT[:, 1] - TT[:, 0], TT[:, 2] - TT[:, 0]; h_ = np.cross(-N_, f_); D_ = (e_ * h_).sum(1); D_ = np.where(abs(D_) < 1e-12, 1e-12, D_); g_ = o_ - TT[:, 0]; U_ = (g_ * h_).sum(1) / D_; q_ = np.cross(g_, e_); W_ = q_ @ -N_ / D_; t_ = (f_ * q_).sum(1) / D_; ok = (U_ > -1e-6) & (W_ > -1e-6) & (U_ + W_ < 1 + 1e-6) & (t_ > 0); return .2 - t_[ok].min() if ok.any() else np.nan
    for i in range(-10, 14):
        for j in range(-3, 9):
            p = np.array([i * .0190 + (j % 2) * .0095, j * .0165])
            if not di(p) or p[0] > XB: continue
            for w in (90, 210, 330):
                q = p + .0088 * np.array([np.cos(np.radians(w)), np.sin(np.radians(w))])
                if not di(q): continue
                t_ = np.array([-(q - p)[1], (q - p)[0]]) / .0088 * .0009; W3 = [A + e1 * a + e2 * b + N_ * (tg(a, b) + h) if np.isfinite(tg(a, b)) else None for a, b, h in ((*(p - t_), .0002), (*(q - t_), .0002), (*(q + t_), .0002), (*(p + t_), .0002), (*p, .0016), (*q, .0016))]
                if any(x_ is None for x_ in W3): continue
                for s in (1, -1): F_ = np.array([[0, 1, 5], [0, 5, 4], [4, 5, 2], [4, 2, 3]]); p_ = _isi('pola', np.array(W3) * [s, 1, 1], F_, KASAR); T_ = p_['V'][p_['F']]; nn = np.cross(T_[:, 1] - T_[:, 0], T_[:, 2] - T_[:, 0]); p_['F'] = np.where((nn[:, 0] * s < 0)[:, None], p_['F'][:, ::-1], p_['F'])
    kotak((0, .77, .06), (.18, .20, .20), 0, HITAM, .02, 'rongga'); kotak((0, .70, -.06), (.13, .14, .16), 0, HITAM, .02, 'rongga')
    # side cover below the seat
    C = dict(a=(.119, .722, -.311), b=(.090, .757, -.227), c=(.103, .741, -.139), d=(.109, .630, -.004), e=(.116, .609, -.032), e2=(.122, .606, -.044), f=(.122, .580, -.118), g=(.130, .508, -.196), h=(.1285, .520, -.223), i=(.1395, .630, -.243), j=(.136, .672, -.2625), k=(.128, .660, -.130))
    lipat(C, ['a b k j', 'b c k', 'c d e k', 'e e2 f k', 'f g h i k', 'i j k'], SAMPING, (0, .65, -.12), b=.003, tebal=.007, lembut=24, nama='tutup_samping')

# ---------- seats: rider's, and the raised one behind it ----------
def _jok(T, rk, nama='jok'):
    T = np.array(T, float); T = T[T[:, 0].argsort()]; g = [garis([tuple(q) for q in T[:, [0, i]]]) for i in range(1, 6)]; R = []; zz = np.unique(np.concatenate([T[:, 0], (T[1:, 0] + T[:-1, 0]) / 2]).round(4))
    for z in zz: t, s, b, a, c = (q(z) for q in g); h = s - b; k = [(0, t), (a * .50, t - (t - s) * .12), (a * .82, t - (t - s) * .45), (a, s), (a * .62 + c * .38 + .003, s - .18 * h), (c, b + .20 * h), (c, b + .003), (c * .55, b)]; R.append([(x, y, z) for x, y in k] + [(-x, y, z) for x, y in k[:0:-1]])
    kulit(R, JOK, nama)
def jok():
    y0 = lambda u, v: r(u, v, 0)[1]; z0 = lambda u: r(u, 400, 0)[2]
    # z, top in the middle, top at the side, underside, half width above, half width below
    _jok([(z0(u), y0(u, t), y0(u, s), y0(u, b), a, c) for u, t, s, b, a, c in ((889, 364, 372, 415, .030, .050), (882, 368, 380, 432, .055, .080), (868, 377, 394, 444, .070, .092), (850, 387, 406, 452, .082, .100), (820, 397, 418, 460, .098, .114), (790, 402, 424, 466, .112, .126), (768, 403, 426, 470, .120, .134), (740, 402, 424, 468, .126, .142), (700, 398, 419, 456, .130, .146), (660, 390, 409, 440, .128, .140), (625, 381, 399, 423, .118, .126), (608, 376, 392, 409, .108, .118), (598, 374, 388, 398, .098, .112))], 0)
    _jok([(z0(u), y0(u, t), y0(u, s), y0(u, b), a, c) for u, t, s, b, a, c in ((650, 359, 363, 369, .060, .066), (641, 345, 356, 376, .080, .086), (625, 328, 344, 379, .092, .098), (608, 318, 337, 379, .099, .106), (570, 312, 333, 378, .102, .114), (530, 308, 328, 364, .100, .112), (490, 304, 322, 346, .093, .104), (455, 301, 315, 329, .082, .090), (432, 301, 309, 318, .066, .072), (424, 304, 308, 314, .050, .056))], 0)
    kotak((0, .865, -.66), (.15, .05, .26), 12, HITAM, .02, 'rongga'); kotak((0, .745, -.36), (.17, .06, .30), 12, HITAM, .02, 'rongga')

# ---------- tail: painted side panels, black end with the lamp, plate holder ----------
def ekor():
    o = (0, .78, -.50)
    Y = dict(y1=(.082, .924, -.808), y2=(.137, .824, -.716), y3=(.1215, .796, -.694), y4=(.112, .703, -.507), y5=(.108, .651, -.438), y6=(.127, .645, -.399), y7=(.1285, .5195, -.224), y8=(.141, .628, -.241), y9=(.137, .666, -.259), y10=(.1315, .7325, -.316), ys=(.140, .742, -.352), y11=(.150, .762, -.418), y12=(.123, .805, -.540), y13=(.119, .837, -.566), y14=(.103, .862, -.571), y15=(.119, .874, -.648), y16=(.107, .891, -.715), yc=(.1365, .744, -.527), ym=(.143, .690, -.400), zc=(.121, .872, -.757), yn=(.134, .826, -.620))
    lipat(Y, ['y1 y16 yn zc', 'zc yn y2', 'y16 y15 yn', 'y15 y14 y13 yn', 'yn y13 y12', 'y2 yn y12 yc', 'y2 yc y4 y3', 'yc y6 y5 y4', 'yc y12 y11 ym', 'yc ym y6', 'ym y11 ys', 'ys y10 y9 ym', 'ym y9 y8', 'ym y8 y7 y6'], CAT, o, b=.0028, tebal=.007, lembut=26, nama='ekor')
    Z = dict(y1=(.080, .923, -.810), zc=(.1195, .871, -.759), y2=(.1345, .823, -.718), y3=(.119, .795, -.696), zl=(.112, .8235, -.804), zq=(.070, .826, -.890), LR=(.0625, .851, -.923), z3=(.080, .905, -.930), zt=(0, .9445, -1.030), za=(.036, .941, -1.012), zb=(.074, .9225, -.940), L0=(0, .927, -1.0175), Ln=(.030, .893, -.972), lk=(0, .852, -.968), k0=(0, .930, -.80))
    lipat(Z, ['y1 zc z3 zb', 'zc y2 zl z3', 'y2 y3 zl', 'z3 zl zq LR', 'za zb z3 LR L0', 'zt za L0', 'zt k0 y1 zb za', ('LR zq lk', KASAR)], SAMPING, (0, .87, -.80), utuh=True, b=.0025, tebal=.006, lembut=20, nama='ujung_ekor')
    # lamp: a red wedge with a pale chevron
    lipat(dict(L0=(0, .9245, -1.0215), LR=(.0600, .8535, -.9285), d=(.036, .8505, -.9500), d0=(0, .8545, -.972), m=(0, .888, -1.012), e=(.030, .866, -.968)), ['L0 LR e m', 'LR d e', 'm e d d0'], MERAH, (0, .88, -.85), utuh=True, b=.0016, tebal=.008, lembut=14, nama='lampu_belakang')
    lipat(dict(a=(0, .9130, -1.0215), b=(.0385, .8630, -.9640), c=(.0290, .8600, -.9680), d=(0, .8950, -1.0165)), ['a b c d'], (.52, .13, .12, .14, .1), (0, .88, -.85), utuh=True, b=.0008, tebal=.003, lapis=False, nama='lampu_belakang')
    # holder: a box below the lamp with the arms of the indicators, a wide flap
    H = dict(a0=(0, .846, -.985), a=(.040, .844, -.975), b=(.066, .838, -.925), c=(.086, .822, -.955), d=(.050, .815, -1.002), d0=(0, .815, -1.004), e=(.082, .775, -.958), f=(.050, .765, -.990), f0=(0, .765, -.991), g=(.080, .725, -.935), h=(.052, .705, -.978), h0=(0, .705, -.979), zq=(.074, .815, -.885), z2=(.078, .730, -.905)); lipat(H, ['a0 a d d0', 'a b c d', 'd c e f', 'd0 d f f0', 'e g h f', 'f0 f h h0', 'b zq c', 'c zq z2 g e'], PLASTIK, (0, .78, -.90), utuh=True, b=.0024, tebal=.006, lembut=14, nama='pemegang')
    P = [(.082, .735, -.948, -.968), (.080, .690, -.972, -.990), (.078, .640, -1.000, -1.016), (.074, .600, -1.022, -1.036), (.062, .560, -1.044, -1.058), (.045, .530, -1.078, -1.088), (.030, .512, -1.106, -1.108)]; kulit([[(-w, y, z0), (-w * .55, y, z1), (-.018, y, z1 - .004), (.018, y, z1 - .004), (w * .55, y, z1), (w, y, z0), (w, y + .001, z0 + .007), (0, y + .003, z1 + .012), (-w, y + .001, z0 + .007)] for w, y, z0, z1 in P], TEKS, 'flap')
    lipat(dict(a=(.064, .855, -.900), b=(.070, .800, -.895), c=(.074, .735, -.905), d=(.060, .720, -.880), e=(.058, .800, -.850)), ['a b e', 'b c d e'], KASAR, (0, .78, -.92), b=.002, tebal=.004, nama='pemegang')
    kotak((0, .7615, -.9955), (.078, .034, .010), -8, PLASTIK, .002, 'mata_kucing'); kotak((0, .7615, -1.0015), (.070, .028, .008), -8, (.40, .010, .008, .16, 0), .002, 'mata_kucing')
    for s in (1, -1):
        balok([(.070, .8165, -.952, .010, .012), (.137, .8165, -.946, .008, .010)], PLASTIK, 'sein', (s,)); O = lambda x, k: [(s * x, .8160 + .0180 * k * np.sin(a), -.946 + .0215 * k * np.cos(a)) for a in np.arange(10) * np.pi / 5]
        kulit([O(.130, .60), O(.137, .95), O(.144, 1.0)], PLASTIK, 'sein'); kulit([O(.144, .97), O(.160, .95), O(.180, .72), O(.200, .36), O(.206, .08)], SEIN, 'sein'); kotak((s * .160, .816, -.9665), (.020, .011, .004), 0, AMBER, .001, 'sein')
    # inner mudguard under the seat
    lipat(dict(a=(.110, .790, -.70), b=(.095, .700, -.51), c=(.085, .640, -.40), a0=(0, .800, -.72), b0=(0, .710, -.54), c0=(0, .640, -.42), d=(.075, .815, -.86), d0=(0, .815, -.87)), ['d0 d a a0', 'a0 a b b0', 'b0 b c c0'], KASAR, (0, 1, -.6), utuh=True, b=.002, tebal=.004, nama='bawah_ekor')

# ---------- rack with grab rails, cast in light metal ----------
def rak():
    P = dict(r0=(0, .9720, -1.056), r1=(.068, .9700, -1.034), r2=(.158, .9560, -.955), r3=(.1705, .9510, -.915), r4=(.172, .9530, -.815), i4=(.128, .9640, -.806), i3=(.126, .9650, -.880), i2=(.106, .9690, -.935), i1=(.052, .9760, -.985), i0=(0, .9770, -.998), g1=(.126, .9640, -.850), g0=(0, .9730, -.842), h1=(.126, .9640, -.812), h0=(0, .9720, -.800))
    lipat(P, ['r0 r1 i1 i0', 'r1 r2 i2 i1', 'r2 r3 i3 i2', 'r3 r4 i4 i3'], PERAK, (0, .90, -.92), utuh=True, b=.0035, tebal=.020, lembut=14, belakang=PERAK, nama='rak'); lipat(P, ['i0 i1 i2 i3 g1 g0'], SAMPING, (0, .90, -.92), utuh=True, b=.002, tebal=.012, belakang=PLASTIK, nama='rak_dalam'); [lipat(dict(a=(.040, .9785, z - .012), b=(.086, .9742, z - .012), c=(.086, .9736, z + .012), d=(.040, .9775, z + .012)), ['a b c d'], HITAM, (0, .9, -.9), b=.001, tebal=.002, lapis=False, nama='celah') for z in (-.935, -.890)]
    balok([(.150, .950, -.830, .023, .012), (.151, .930, -.775, .020, .013), (.146, .908, -.722, .015, .013), (.137, .884, -.672, .012, .013), (.129, .872, -.648, .012, .011)], PERAK, 'pegangan'); batang((.128, .872, -.650), (.104, .858, -.655), .010, PERAK)
    for x, z, y in ((.0685, -1.010, .966), (.1365, -.900, .955)): kulit([[(x + a * k, y - d, z + b * k) for a, b in ((-.007, -.006), (.007, -.006), (.007, .006), (-.007, .006))] for d, k in ((0, 1), (.030, .72))], PERAK, 'kait'); kulit([[(-x + a * k, y - d, z + b * k) for a, b in ((-.007, -.006), (.007, -.006), (.007, .006), (-.007, .006))] for d, k in ((0, 1), (.030, .72))], PERAK, 'kait')
    batang((.10, .955, -.86), (.075, .900, -.84), .010, RANGKA)

# ---------- frame: silver cover plate, black tubes, heel plates, foot rests, stands ----------
def rangka():
    F = dict(a=(.121, .606, -.043), b=(.128, .582, -.115), c=(.1455, .5035, -.201), d=(.146, .488, -.192), e=(.143, .412, -.136), f=(.141, .3445, -.130), g=(.133, .322, -.095), h=(.136, .347, -.083), i=(.137, .403, -.084), j=(.138, .4655, -.096), m=(.150, .505, -.108), m2=(.1415, .445, -.102), m3=(.139, .560, -.118))
    lipat(F, ['a b m3', 'a m3 m j', 'm3 b c m', 'c d m2 m', 'm m2 j', 'd e i m2', 'j m2 i', 'e f g h i'], KELABU, (0, .46, -.12), b=.0032, tebal=.010, lembut=12, belakang=RANGKA, nama='pelat_rangka')
    lipat(dict(a=(.1262, .5935, -.052), b=(.1355, .5735, -.103), c=(.1445, .520, -.112), d=(.1395, .474, -.101)), ['a b c d'], (.125, .128, .134, .42, .4), (0, .50, -.12), b=.0012, tebal=.003, lapis=False, nama='pelat_rangka'); cap((.1345, *r(907, 746, .137)[1:]), (1, 0, 0), [(-.004, .0140), (.0065, .0138), (.007, .010), (.004, .009), (.004, 1e-9)], RANGKA, 14, 'poros')
    pipa2([(*r(960, 552, .100), .0135), (*r(1010, 545, .100), .0135), (*r(1090, 500, .095), .0135), (.060, .800, .33, .0150)], RANGKA, 9, 'rangka'); pipa2([(.055, .790, .345, .014), (.060, .62, .300, .014), (.062, .500, .255, .014), (.062, .400, .225, .014), (.075, .355, .180, .0135)], RANGKA, 9, 'rangka'); pipa2([(*r(710, 535, .105), .0105), (*r(676, 598, .118), .0105), (*r(650, 640, .124), .0105)], RANGKA, 8, 'rangka'); pipa2([(*r(812, 578, .100), .0115), (*r(740, 604, .112), .0115), (*r(672, 632, .124), .0115)], RANGKA, 8, 'rangka'); pipa2([(*r(520, 415, .095), .0110), (*r(700, 540, .100), .0120), (*r(845, 625, .108), .0135)], RANGKA, 8, 'rangka')
    P = bulat(sis([(845, 625), (872, 640), (893, 700), (890, 760), (925, 780), (905, 800), (855, 790), (838, 755), (846, 700)], .11), .010); dua(P, .088, .118, RANGKA, .007, 'pelat_ayun'); baut([(s * .119, *r(u, v, .119)[1:]) for s in (1, -1) for u, v in ((869, 712), (868, 743), (852, 700))], .0095, BAJA)
    # heel plates with the pillion hangers
    HP = bulat(sis([(771, 657), (779, 644), (802, 646), (846, 670), (871, 700), (858, 706), (835, 713), (820, 727), (801, 725), (799, 711), (786, 688)], .150), .004); dua(HP, .144, .1535, PERAK, .003, 'pelat_tumit'); dua(bulat(sis([(841, 684), (856, 697), (838, 706), (836, 700)], .1535), .002), .1535, .1545, HITAM, .0004, 'celah', False); dua(bulat(sis([(781, 668), (800, 696), (808, 712), (797, 702)], .1535), .002), .1535, .1545, HITAM, .0004, 'celah', False); [cap((.1535, *r(u, v, .1535)[1:]), (1, 0, 0), [(-.002, .0078), (.0035, .0072), (.004, .0045), (.001, .004), (.001, 1e-9)], RANGKA, 10, 'baut') for u, v in ((830, 677), (825, 707))]; [batang((.115, *r(u, v, .13)[1:]), (.146, *r(u, v, .146)[1:]), .010, RANGKA) for u, v in ((830, 677), (825, 707))]
    X0 = .150; c = r(812, 745, X0)
    for s in (1, -1):
        kotak((s * .150, c[1], c[2]), (.040, .030, .034), 0, RANGKA, .004, 'pijakan'); balok([(.165, c[1], c[2], .012, .008), (.250, c[1] + .002, c[2] - .006, .011, .007)], RANGKA, 'pijakan', (s,)); kotak((s * .214, c[1] + .008, c[2] - .003), (.082, .012, .036), 0, KARET, .003, 'pijakan'); [bilah((s * (.184 + .014 * i), c[1] + .0148, c[2] - .003), (.006, .004, .032), KARET, 'pijakan') for i in range(6)]; pipa([(s * .243, c[1], c[2] - .004, .0048), (s * .243, c[1] - .030, c[2] - .004, .0040)], BAJA, 6, 'pijakan')
    # brake pedal right, gear lever with its rod left, cylinder of the rear brake
    pipa([(-.140, *r(838, 756, .14)[1:], .0085), (-.150, *r(880, 773, .15)[1:], .0068), (-.158, *r(918, 781, .158)[1:], .0062)], RANGKA, 6, 'tuas'); kotak((-.176, *r(926, 780, .17)[1:]), (.050, .008, .028), 0, BAJA, .002, 'tuas'); pipa([(-.112, *r(852, 768, .12)[1:], .010), (-.112, *r(858, 700, .12)[1:], .010)], BAJA, 8, 'tuas')
    pipa([(.140, *l(1100, 762, .14)[1:], .0080), (.150, *l(1060, 770, .15)[1:], .0062), (.156, *l(1022, 776, .156)[1:], .0060)], RANGKA, 6, 'tuas'); pipa([(.156, *l(1024, 777, .16)[1:], .0082), (.196, *l(1020, 777, .17)[1:], .0082)], KARET, 7, 'tuas'); batang((.146, *l(1080, 781, .146)[1:]), (.130, *l(1003, 784, .13)[1:]), .0040, BAJA, sisi=(1,)); cap((.143, *l(1100, 762, .14)[1:]), (1, 0, 0), [(-.02, .0125), (.006, .0125), (.007, .007), (.004, 1e-9)], ALU, 10, 'tuas', (1,))
    # passenger's foot rests, folded up
    a = np.array(r(666, 634, .140)); batang((.116, *r(672, 628, .12)[1:]), tuple(a), .010, RANGKA); cap(tuple(a), (1, 0, 0), [(-.012, .012), (.016, .012), (.017, .008), (.017, 1e-9)], ALU, 10, 'pijakan_belakang'); b_ = np.array(r(635, 584, .160)); balok([(*(a + [.010, .004, 0]), .011, .008), (*((a + b_) / 2 + [.004, 0, 0]), .012, .010), (*b_, .009, .007)], (.30, .305, .31, .38, .6), 'pijakan_belakang'); balok([(*(a * .8 + b_ * .2 + [.021, 0, 0]), .003, .0045), (*(a * .15 + b_ * .85 + [.014, 0, 0]), .003, .0045)], KARET, 'pijakan_belakang')
    # brake fluid bottle on the right, black cover before the rear wheel
    kotak((-.098, *r(706, 594, .1)[1:]), (.036, .048, .042), 0, (.44, .44, .42, .35, 0), .006, 'botol'); kotak((-.098, *r(706, 575, .1)[1:]), (.040, .010, .046), 0, KARET, .003, 'botol')
    pipa([(.100, .262, -.150, .013), (.122, .238, -.200, .0105), (.130, .226, -.360, .0095)], RANGKA, 8, 'standar'); kotak((.134, .222, -.378), (.028, .010, .045), 0, RANGKA, .002, 'standar'); kotak((.098, .268, -.140), (.034, .070, .060), 0, RANGKA, .005, 'standar')

# ---------- engine: oil-cooled single with upright fins, bronze covers ----------
def mesin():
    BLK = (.030, .030, .032, .46, .4); K0 = bulat(sis([(930, 640), (1010, 628), (1060, 640), (1118, 690), (1112, 740), (1068, 785), (950, 786), (925, 750)], .10), .012); lempeng(K0, -.100, .098, BLK, .008, 'karter')
    P = bulat(sis([(932, 652), (962, 632), (1020, 634), (1052, 652), (1092, 668), (1118, 712), (1106, 742), (1066, 778), (956, 781), (934, 742)], .125), .012, 3); lempeng(P, -.098, -.124, PERUNGGU, .007, 'tutup_mesin', False); baut([(-.1235, *r(u, v, .124)[1:]) for u, v in ((933, 664), (932, 708), (938, 742), (953, 775), (979, 776), (1021, 776), (1064, 770), (1104, 745), (1114, 714), (1090, 676), (1053, 661), (972, 632), (1021, 635))], .0066, ALU, .008)
    q = r(992, 690, .13)[1:]; putar((-.122, *q), (-1, 0, 0), [(0, .0775), (.014, .0765), (.022, .072), (.026, .066), (.0265, .040), (.0245, .038), (.0245, 1e-9)], PERUNGGU, 32, 'kopling'); G = PERUNGGU; [lempeng(np.array([(q[1] + a * np.cos(w) - b * np.sin(w), q[0] + a * np.sin(w) + b * np.cos(w)) for a, b in ((.040, -.0028), (.066, -.0036), (.066, .0036), (.040, .0028))]), -.147, -.1510, G, .0006, 'kopling', False) for w in np.radians([20, 62, 104, 146, 188, 230, 272, 314])]
    q = r(1069, 688, .13)[1:]; putar((-.120, *q), (-1, 0, 0), [(0, .036), (.010, .0350), (.014, .032), (.022, .0315), (.026, .029), (.0265, .020), (.0255, 1e-9)], RANGKA, 24, 'saringan'); q = r(1018, 660, .13)[1:]; putar((-.140, *q), (-1, 0, 0), [(0, .016), (.010, .0155), (.012, .012), (.012, 1e-9)], PERUNGGU, 14, 'tutup_oli'); kotak((-.1535, *q), (.008, .008, .026), 30, PERUNGGU, .002, 'tutup_oli'); q = r(956, 754, .13)[1:]; putar((-.123, *q), (-1, 0, 0), [(0, .017), (.006, .0165), (.007, .011), (.004, .010), (.004, 1e-9)], BLK, 14, 'intip')
    w = r(990, 640, .124); w2 = r(990, 702, .124); lempeng([(w[2] - .008, w[1] + .008), (w[2] + .008, w[1] + .008), (w2[2] + .007, w2[1]), (w2[2] - .007, w2[1])], -.140, -.154, PERUNGGU, .004, 'rusuk')
    # left: generator, starter cover, sprocket cover
    P = bulat(sis([(868, 660), (930, 655), (965, 672), (962, 740), (940, 770), (905, 775), (868, 740), (862, 700)], .11, l), .012, 3); lempeng(P, .096, .108, BLK, .006, 'tutup_mesin', False); q = l(916, 706, .12)[1:]; putar((.106, *q), (1, 0, 0), [(0, .068), (.016, .067), (.024, .062), (.027, .054), (.0275, .020), (.0245, .019), (.0245, 1e-9)], PERUNGGU, 30, 'magnet'); putar((.129, *q), (1, 0, 0), [(0, .0175), (.004, .017), (.005, .011), (.002, .010), (.002, 1e-9)], RANGKA, 16, 'magnet'); [lempeng(np.array([(q[1] + a * np.cos(w) - b * np.sin(w), q[0] + a * np.sin(w) + b * np.cos(w)) for a, b in ((.022, -.0030), (.052, -.0045), (.052, .0045), (.022, .0030))]), .1325, .1365, PERUNGGU, .0006, 'magnet', False) for w in np.radians([35, 100, 160, 225, 270, 325])]
    q = l(954, 649, .12)[1:]; putar((.100, *q), (1, 0, 0), [(0, .040), (.016, .039), (.022, .034), (.0235, .024), (.0215, .023), (.0215, 1e-9)], PERUNGGU, 22, 'starter'); [lempeng(np.array([(q[1] + a * np.cos(w) - b * np.sin(w), q[0] + a * np.sin(w) + b * np.cos(w)) for a, b in ((.003, -.0025), (.022, -.003), (.022, .003), (.003, .0025))]), .1200, .1240, PERUNGGU, .0006, 'starter', False) for w in np.radians([90, 210, 330])]; baut([(.110, *l(u, v, .11)[1:]) for u, v in ((863, 663), (863, 686), (865, 718), (891, 754), (922, 772), (953, 752), (967, 710), (966, 675), (926, 638), (971, 622), (993, 652), (842, 702))], .0066, ALU, .008)
    P = bulat(sis([(975, 668), (1012, 652), (1040, 662), (1040, 745), (1012, 748), (985, 728), (972, 702)], .11, l), .012, 3); lempeng(P, .090, .116, PLASTIK, .007, 'tutup_gir', False); lempeng(ciut(P, .016), .115, .119, KASAR, .003, 'tutup_gir', False)
    # cylinder and head: nearly upright, black, with fins; valve cover with a round lid
    a = 9; o = np.array([.505, .108]); d = lambda h, f=0, xx=0: (xx, o[0] + h * np.cos(np.radians(a)) - f * np.sin(np.radians(a)), o[1] + h * np.sin(np.radians(a)) + f * np.cos(np.radians(a)))
    kotak(d(.045), (.126, .11, .118), a, BLK, .010, 'silinder'); [kotak(d(.012 + i * .0135), (.134, .0050, .126), a, BLK, .0015, 'sirip') for i in range(6)]; kotak((-.01, .548, -.004), (.115, .055, .085), 0, MESIN, .008, 'injeksi'); kotak(d(.128), (.142, .070, .128), a, BLK, .010, 'kepala_silinder'); kotak(d(.172), (.150, .026, .134), a, MESIN, .006, 'kepala_silinder'); kotak(d(.200), (.136, .040, .118), a, BLK, .014, 'tutup_klep'); [[putar((s * .070, *d(.180, .004)[1:]), (s, 0, 0), [(0, .034), (.006, .033), (.010, .028), (.010, .018), (.013, .016), (.013, 1e-9)], PERUNGGU if s < 0 else BLK, 20, 'tutup_noken')] for s in (1, -1)]
    baut([(s * .076, *d(.172, f)[1:]) for s in (1, -1) for f in (-.052, .052)], .0062, BAJA); [kotak(d(.128, -.030 + .030 * i, s * .073), (.006, .060, .005), a, BLK, .001, 'sirip') for s in (1, -1) for i in range(3)]
    selang([d(.140, -.06, -.02), d(.145, -.10, -.02), (-.02, .655, -.03)], .024, KARET, 10, 3); kotak((-.03, .655, -.010), (.10, .060, .066), -10, MESIN, .008, 'injeksi'); putar((-.080, .655, -.010), (-1, 0, 0), [(0, .024), (.012, .024), (.016, .018), (.016, 1e-9)], RANGKA, 14, 'injeksi'); pipa([(-.075, .545, -.045, .016), (-.075, .548, .040, .016)], RANGKA, 10, 'starter'); selang([(-.085, .640, .02), (-.100, .600, -.02), (-.100, .560, -.07), (-.090, .52, -.10)], .006, KARET, 6); selang([(-.060, .565, .03), (-.095, .575, .06), (-.098, .545, .10), (-.085, .51, .12)], .005, KARET, 5); selang([(.080, .660, .00), (.105, .610, -.03), (.100, .565, -.05)], .008, KARET, 6)
    pipa([(-.070, .480, .165, .0085), (-.092, .485, .205, .0085), (-.080, .555, .285, .0085)], KARET, 7, 'pipa_oli')
    # oil cooler between the shrouds with a mesh, a small fan housing behind; bracket plates in front of the engine
    a = 14; c = np.array([0, .640, .395]); ey, ez = np.array([0, np.cos(np.radians(a)), np.sin(np.radians(a))]), np.array([0, -np.sin(np.radians(a)), np.cos(np.radians(a))]); tt = lambda x, y, z: c + np.array([x, 0, 0]) + ey * y + ez * z
    kotak(c, (.176, .200, .026), a, (.10, .10, .105, .5, .5), .003, 'radiator'); p = _isi('kisi_radiator', [tt(*q) for q in ((-.082, -.092, .0140), (.082, -.092, .0140), (.082, .092, .0140), (-.082, .092, .0140))], [[0, 1, 2], [0, 2, 3]], (.55, .55, .57, .5, .35), [(.005, .83), (.3, .83), (.3, .54), (.005, .54)]); p['F'] = np.array([[0, 1, 2], [0, 2, 3]]); [kotak(tt(s * .092, 0, .001), (.020, .206, .034), a, (.10, .10, .105, .5, .5), .005, 'radiator') for s in (1, -1)]; selang([tt(.090, -.080, -.01), (.112, .540, .33), (.110, .515, .28), (.090, .50, .20)], .0095, KARET, 7); [putar(np.array(tt(s * .05, -.115, -.02)), (s, 0, 0), [(0, .024), (.02, .024), (.02, 1e-9)], KASAR, 12, 'radiator') for s in (1, -1)]
    P = sis([(1118, 640), (1150, 636), (1160, 660), (1140, 760), (1108, 770), (1122, 730), (1128, 690)], .07); dua(bulat(P, .008), .052, .062, RANGKA, .003, 'braket'); [cap((.0615, *r(u, v, .062)[1:]), (1, 0, 0), [(0, .0105), (.006, .010), (.007, .006), (.003, 1e-9)], BAJA, 9, 'baut') for u, v in ((1130, 676), (1128, 700))]
    # engine guard: black folded plate with two openings on each side and a V-shaped front
    A = dict(a=r(1067, 775, .108), b=r(1080, 762, .110), c=r(1125, 755, .106), d=r(1168, 722, .070), e=r(1178, 738, .052), g=r(1166, 756, .056), h=r(1142, 787, .066), i=r(1098, 812, .072), j=r(1062, 802, .086), m=r(1108, 780, .100)); lipat(A, ['a b c m j', 'c d e g m', 'm g h i', 'j m i'], (.034, .034, .036, .42, .25), (0, .40, .10), b=.0028, tebal=.006, lembut=10, belakang=KASAR, nama='pelat_mesin')
    U = dict(e=A['e'], g=A['g'], h=A['h'], i=A['i'], j=A['j'], e0=(0, A['e'][1] - .004, A['e'][2] + .012), h0=(0, A['h'][1] - .004, A['h'][2] + .010), i0=(0, A['i'][1] - .004, A['i'][2]), j0=(0, A['j'][1] - .006, A['j'][2])); lipat(U, ['e0 e g h h0', 'h0 h i i0', 'i0 i j j0'], (.034, .034, .036, .42, .25), (0, .40, .10), utuh=True, b=.0028, tebal=.006, lembut=24, belakang=KASAR, nama='pelat_mesin')
    for L_, x_ in ((((1084, 775), (1112, 769), (1112, 786), (1094, 796)), (.1050, .1035, .0890, .0885)), (((1120, 768), (1144, 763), (1132, 777), (1120, 780)), (.0955, .0790, .0800, .0900))): lipat({k: r(*p, x + .0022) for k, p, x in zip('abcd', L_, x_)}, ['a b c d'], HITAM, (0, .40, .10), b=.0008, tebal=.002, lapis=False, nama='celah')
    cap(r(1067, 796, .0935), (1, 0, 0), [(-.004, .0088), (.004, .008), (.005, .004), (.003, 1e-9)], ALU, 9, 'baut'); cap(r(1161, 760, .066), (.8, 0, .6), [(-.004, .0068), (.004, .006), (.005, 1e-9)], ALU, 8, 'baut')

# ---------- swingarm, chain, shock absorber, rear mudguard ----------
def lengan():
    for s in (1, -1): L = [(1130, 690, 738, .100), (1180, 696, 738, .104), (1280, 708, 752, .110), (1400, 725, 768, .116), (1480, 740, 784, .118), (1508, 748, 787, .117)]; pita([(*l(u, a, x)[:0:-1], *l(u, b, x)[:0:-1], s * x) for u, a, b, x in L], .026, RANGKA, .005, nama='lengan'); kotak((s * .119, *AB), (.010, .032, .064), 7, BAJA, .003, 'as_belakang'); putar((s * .123, *AB), (s, 0, 0), [(0, .0175), (.008, .0175), (.008, .011), (.014, .010), (.014, 1e-9)], ALU, 6, 'as_belakang')
    lempeng(bulat(sis([(1178, 655), (1330, 650), (1330, 700), (1270, 690), (1240, 712), (1210, 708)], .10, l), .010), .084, .104, KASAR, .004, 'tutup_rantai'); lempeng(bulat([(q[0], q[1]) for q in sis([(690, 665), (800, 645), (815, 700), (720, 702)], .10)], .010), -.080, -.098, KASAR, .004, 'tutup_rantai'); kotak((0, .430, -.300), (.20, .10, .07), 0, RANGKA, .01, 'lengan'); pipa([(-.115, *AB, .011), (.115, *AB, .011)], BAJA, 8, 'as_belakang')
    S0.rantai(((AB[0], AB[1], .092), (.385, -.090, .032), .088)); t = np.arange(76) * 2 * np.pi / 76; ge = [(AB[1] + q * np.cos(a), AB[0] + q * np.sin(a)) for a, q in zip(t, np.tile([.0915, .0965], 38))]; lempeng(np.array(ge), .0855, .0905, (.33, .32, .30, .40, .75), .0005, 'gir')['roda'] = AB; putar((.0905, *AB), (1, 0, 0), [(.0003, .076), (.0008, .075), (.0008, .056), (.0003, .055)], HITAM, 30, 'gir')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5; q = lambda t, b: (AB[1] + t * np.cos(a + b), AB[0] + t * np.sin(a + b)); lempeng(np.array([q(.048, -.17), q(.081, -.10), q(.081, .10), q(.048, .17)]), .0902, .0920, (.33, .32, .30, .40, .75), .0004, 'gir', False)['roda'] = AB; c = q(.048, 0); putar((.0915, c[1], c[0]), (1, 0, 0), [(0, .0075), (.006, .007), (.006, 1e-9)], ALU, 6, 'baut')['roda'] = AB
    putar((.055, *AB), (1, 0, 0), [(0, .040), (.032, .040), (.0365, .054), (.0370, .040), (.044, .028), (.044, 1e-9)], PELEK, 18, 'tromol')['roda'] = AB
    Cg = [l(*p, .112) for p in ((1335, 668), (1335, 712), (1365, 716), (1395, 708), (1440, 738), (1452, 720), (1430, 690), (1400, 678))]; lempeng([(q[2], q[1]) for q in Cg], .096, .114, PLASTIK, .004, 'tutup_rantai')
    sabuk(AB, 22, 76, 11, garis([(22, .344), (55, .350), (76, .366)]), garis([(22, .070), (42, .080), (62, .066), (76, .020)]), garis([(22, .05), (50, .045), (76, .012)]), PLASTIK, 'spatbor_dalam')
    A, B_ = np.array([0, .720, -.225]), np.array([0, .445, -.300]); d = (B_ - A) / np.linalg.norm(B_ - A); q = lambda t, w: (*(A + (B_ - A) * t), w); pipa([q(0, .015), q(.12, .015), q(.13, .034), q(.18, .034), q(.19, .018), q(.62, .018), q(.63, .010), q(.86, .010), q(.87, .036), q(.93, .036), q(.94, .014), q(1, .014)], RANGKA, 10, 'peredam'); u = np.array([1., 0, 0]); v = np.cross(d, u); t = np.linspace(0, 1, 46); pipa([(*(A + (B_ - A) * (.18 + .69 * a) + .041 * (u * np.cos(b) + v * np.sin(b))), .0085) for a, b in zip(t, t * 5 * 2 * np.pi)], PERPUTIH, 5, 'per')
    P = bulat(sis([(507, 668), (520, 652), (548, 655), (560, 678), (548, 700), (520, 698)], .09), .010); lempeng(P, -.056, -.074, RANGKA, .004, 'kaliper'); lempeng(P, -.090, -.114, RANGKA, .006, 'kaliper'); putar((-.113, *r(533, 676, .113)[1:]), (-1, 0, 0), [(0, .015), (.005, .014), (.006, 1e-9)], MESIN, 12, 'kaliper'); lempeng(bulat(sis([(478, 738), (500, 700), (530, 694), (545, 712), (520, 745)], .10), .008), -.094, -.106, RANGKA, .003, 'kaliper'); selang([(-.104, *r(552, 664, .1)[1:]), (-.116, *r(600, 672, .11)[1:]), (-.112, *r(690, 690, .11)[1:]), (-.100, .47, -.28)], .0042, KARET, 4)

# ---------- exhaust: down pipe, chamber under the engine, a folded silencer on the right with two outlets one above the other ----------
def knalpot():
    HP = (.036, .034, .034, .42, .5); P = kurva([(-.030, .600, .175), (-.040, .612, .235), (-.046, .575, .290), (-.048, .500, .300), (-.050, .420, .285), (-.052, .345, .250), (-.055, .285, .190), (-.060, .262, .110), (-.064, .256, .020), (-.064, .254, -.012)], 3); pipa([(*p, .0205) for p in P], HP, 11, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(0, .032), (.010, .032), (.010, .020)], BAJA, 12, 'klem')
    M_ = lambda z, a, b, c, d: [(x, y, z) for x, y in bulat([(-a, c, .02), (a, c, .02), (a, d, .015), (-a, d, .015)], .02, 3)]; kulit([M_(.000, .050, 0, .235, .280), M_(-.030, .092, 0, .222, .290), M_(-.220, .098, 0, .213, .295), M_(-.292, .098, 0, .212, .292), M_(-.318, .088, 0, .232, .285)], HP, 'ruang_knalpot')
    # the silencer: rings of ten corners from the chamber up to the end cap; (z, y) of its middle, half width, half height, middle x, tilt of the ring
    A, E = np.array([-.142, .292, -.262]), np.array([-.2235, .418, -.604]); d = (E - A) / np.linalg.norm(E - A); L_ = np.linalg.norm(E - A); u = np.array([-1., 0, 0]); u -= d * (u @ d); u /= np.linalg.norm(u); v = np.cross(d, u); v *= np.sign(v[1])
    K8 = bulat([(-.80, -.80, .1), (.10, -1.0, .1), (.72, -.72, .1), (1, -.10, .1), (.86, .52, .1), (.42, 1.0, .1), (-.55, 1.0, .1), (-1, .40, .1), (-1, -.40, .1)], .1, 2); O = lambda t, a, b, gu=0, gv=0, k=1, mr=0: [A + d * (t + mr * p[1] * b) + u * (p[0] * a * k + gu) + v * (p[1] * b * k + gv) for p in K8]
    HM = (.027, .027, .029, .50, .15); HK = (.018, .018, .019, .28, .25); kulit([O(-.075, .022, .020, -.02, -.018), O(-.030, .036, .036, -.012, -.010), O(.040, .044, .056, -.004, -.004), O(.130, .050, .074, 0, 0), O(.230, .0535, .088, 0, .001), O(L_ - .062, .0545, .0965, 0, .003, mr=-.22)], HM, 'knalpot')
    kulit([O(L_ - .062, .0560, .0985, 0, .003, mr=-.22), O(L_ - .052, .0580, .1005, 0, .003, mr=-.22), O(L_ - .046, .0580, .1005, 0, .003, mr=-.22), O(L_ - .045, .0555, .0975, 0, .003, mr=-.22)], KILAP, 'cincin_knalpot'); kulit([O(L_ - .050, .0550, .0970, 0, .003, mr=-.22), O(L_ - .010, .0540, .0940, 0, .002, mr=-.18), O(L_ + .018, .0490, .0860, 0, 0, mr=-.12), O(L_ + .024, .0420, .0760, 0, 0, mr=-.12)], HK, 'ujung_knalpot')
    for gu, gv, k in ((.004, .040, 1), (-.004, -.034, .92)):  # two six-sided outlets with a dark mouth
        H = bulat([(-.026, -.012, .004), (-.004, -.027, .004), (.022, -.018, .004), (.026, .010, .004), (.008, .027, .004), (-.020, .020, .004)], .004, 2); h = lambda t, q: [A + d * (L_ + t - .12 * (gv + b * q * k)) + u * (a * q * k + gu) + v * (b * q * k + gv) for a, b in H]
        kulit([h(.010, 1.12), h(.030, 1.12), h(.034, 1.04), h(.033, .90), h(.016, .84)], RANGKA, 'ujung_knalpot'); q = A + d * (L_ + .0175 - .12 * gv) + u * gu + v * gv; putar(q, d, [(0, .0115), (.012, .0115), (.012, .0095), (.001, .0090), (.001, 1e-9)], BAJA, 12, 'ujung_knalpot')
    # folded shield on the outside that runs down to the foot rest, in two flat faces
    e = lambda t, a, b, h_=0: (A + d * t + u * (a + h_) + v * b) * [-1, 1, 1]; s1 = dict(a=e(.250, .046, .070), b=e(.262, .0575, .010), c=e(.150, .054, .000), k=e(.040, .049, -.012), m=e(-.050, .040, -.018), n=e(-.045, .030, .012), o=e(.040, .040, .042), p=e(.140, .042, .066)); lipat({q: tuple(w) for q, w in s1.items()}, ['a b c p', 'p c k o', 'o k m n'], HM, (.10, .35, -.4), b=.0024, tebal=.004, sisi=(-1,), lembut=14, nama='tameng')
    pipa([(-.196, *r(676, 640, .19)[1:], .0085), (-.130, *r(676, 640, .13)[1:], .0085)], RANGKA, 8, 'gantungan_knalpot'); cap((.200, *r(696, 652, .20)[1:]), (1, 0, 0), [(-.05, .012), (.002, .013), (.006, .0125), (.007, .008), (.004, 1e-9)], RANGKA, 12, 'gantungan_knalpot', (-1,)); batang((.190, *r(696, 652, .19)[1:]), (.128, *r(676, 625, .13)[1:]), .009, RANGKA, sisi=(-1,))

# ---------- picture ----------
KUNING, BIRU, ABUCAT, GELAP = (.840, .700, .008), (.012, .022, .190), (.105, .105, .110), (.012, .012, .013)
_p = lambda L, x: [r(u, v, x)[1:] for u, v in L]
LUKIS = [  # the livery: shapes in pixels of the side photograph on the plane |x|, plain blades without words
    (BIRU, _p([(1117, 368), (1132, 392), (1196, 412), (1236, 463), (1247, 432), (1212, 408)], .20)), (ABUCAT, _p([(1176, 432), (1206, 466), (1233, 482), (1236, 473), (1230, 464), (1210, 456)], .205)), (GELAP, _p([(1143, 416), (1152, 446), (1196, 470), (1168, 430)], .20)),
    (BIRU, _p([(609, 431), (614, 439), (667, 472), (661, 456), (650, 445)], .14)), (ABUCAT, _p([(620, 447), (668, 482), (678, 494), (672, 481)], .14))]
def gambar():  # tread, disc, cooler and the tile of all plain parts as in tools/srgt.py; the chart of the paint is drawn here
    lama = G0.gambar(); g = np.random.default_rng(250); lin = lambda im: np.where((q := np.asarray(im, float) / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); G = lin(lama)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar):
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l_, a, s in L: dr.line([(x * 3, y * 3), ((x + l_ * np.cos(a)) * 3, (y + l_ * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    # tread of a tyre for road and gravel: big slanted blocks in four rows with wide grooves between them; repeats every 512 pixels
    im = Image.new('L', (4096, 832), 236); dr = ImageDraw.Draw(im); grs = lambda L, w: [dr.line([((x + o) * 4, y * 4) for x, y in L], fill=30, width=w * 4, joint='curve') for o in range(-512, 1537, 256)]
    grs([(0, 98), (128, 110), (256, 98)], 9); grs([(20, 104), (74, 58), (60, 52)], 17); grs([(148, 104), (202, 150), (188, 156)], 17); grs([(0, 46), (74, 58), (140, 50), (256, 46)], 13); grs([(0, 164), (128, 158), (202, 150), (256, 164)], 13); grs([(150, 52), (196, 0)], 22); grs([(22, 158), (68, 208)], 22); grs([(40, 22), (58, 0)], 9); grs([(168, 186), (186, 208)], 9)
    G[0:208] = lin(im.resize((1024, 208), Image.LANCZOS))[..., None]
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; yy = (YP - (np.arange(h) - 4) / SKALA)[:, None]; zz = ((np.arange(w) - 4) / SKALA + ZP)[None]; warna = np.ones((h, w, 3)) * KUNING; k = 4
    for c, P in LUKIS: im = Image.new('L', (w * k, h * k), 0); ImageDraw.Draw(im).polygon([(((z - ZP) * SKALA + 4) * k, ((YP - y) * SKALA + 4) * k) for y, z in P], fill=255); a = np.asarray(im.resize((w, h), Image.LANCZOS), float)[..., None] / 255; warna = warna * (1 - a) + np.array(c) * a
    d = landai(.74, .52, yy) * (.10 + .05 * bising(h, w, 40) + .04 * bising(h, w, 12)); d = np.clip(d + .10 * np.clip(bising(h, w, 3) - 1.4 + 1.2 * d, 0, 1) * landai(.80, .55, yy), 0, .4)[..., None]; q = np.exp(.016 * bising(h, w, 30) + .010 * bising(h, w, 4)); titik = lambda z, y, sz, sy, k, l_, a, sa, s: [((z + g.normal(0, sz) - ZP) * SKALA, (YP - y - g.normal(0, sy)) * SKALA, l_ * (.3 + g.random()), a + g.normal(0, sa), s * (.35 + .65 * g.random())) for _ in range(k)]
    S = titik(-.35, .72, .10, .04, 50, 20, .5, .5, .42) + titik(.25, .75, .05, .06, 40, 16, 1.0, .5, .36); T = titik(.32, .62, .04, .06, 40, 3, 0, 1.5, .8) + titik(.60, .86, .06, .04, 26, 3, 0, 1.5, .7); s = np.clip(gores(h, w, S, .5) * .4 + gores(h, w, T, .9) * .5, 0, .5)[..., None]
    warna = warna * q[..., None]; warna = warna * (1 - d) + np.array([.150, .120, .088]) * d * .9; warna = warna * (1 - s) + (warna * .45 + .05) * s; G[y0:y1, x0:x1] = np.clip(warna * DASAR / np.array(CAT[:3]), 0, 1)
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together: smoothing as in tools/xmax.py, wear of tools/gs.py ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N_ = L['N'][i] * .2 + np.array([k[j] for j in i]) * .8; L['N'][i] = N_ / np.linalg.norm(N_, axis=1)[:, None]
    Q.CAT, Q.AD, Q.AB, Q.EMAS, Q.SKALA, Q.ZP, Q.YP, Q.gambar = CAT, AD, AB, PELEK, SKALA, ZP, YP, gambar; L, im = Q.aus(L); q = np.abs(L['RM'] - [.42, .65]).max(1) < 2e-3; L['UV'][q] = (L['UV'][q] - [.315, .53]) / [.67, .16] * [686, 164] / NP + np.array([5, 210]) / NP  # the chain has its own place in the picture
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_vstrom', [L], im, size); print('p_vstrom:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])  # points of DUDUK.vstrom.potong in modif.js: one on each part, the corner farthest from all other parts
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f}', k, q)

if __name__ == '__main__': bangun(); simpan()
