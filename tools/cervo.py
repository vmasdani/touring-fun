# Builds the Alva Cervo, an electric maxi scooter of 2023 on, as it is sold in 2026 with black wheels (jalan-desa/assets/models/p_cervo.glb and .jpg) after the maker's own pictures.
# Needs nothing outside the repository.
#
#   python -P tools/cervo.py  and then  python -P tools/cat_motor.py cervo        (--miring: what touches the road first; --daftar: the triangles per part)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md; tools/srgt_donor.npz) and moved to their new places: grips, switches, brake fluid cups and levers.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, tools/srgt.py and tools/omo.py. The corner points were
# solved from the maker's turntable set of eight pictures (2031 x 1632, cameras fitted together, axles at z = +-0.6715, errors of 1 to 8 pixels, 0.92 pixels a millimetre).
# No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as S1, omo as M
from PIL import Image
from srgt import lipat as _lipat, balok, RATA
from omo import sabuk, PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, ABU, ALU, BAJA, HITAM, MERAH, AMBER, NYALA, BENING
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram
_isi = X._isi

AD, AB = np.array([.266, .6715]), np.array([.276, -.6715])  # axles: y, z
CAT = (.70, .715, .73, .30, .055)  # the paint: white. Nothing else has this pair of roughness and metalness
PELEK = (.013, .013, .014, .34, .2); BIRU = (.040, .046, .056, .16, .05); KACA = (.012, .014, .017, .10, 0); JOK = (.036, .036, .038, .74, 0); KROM = (.50, .51, .53, .18, .9); TERANG = (.56, .585, .63, .16, .1); LAMPU = (.13, .14, .155, .16, .4)
S1.PELEK = PELEK; M.AD, M.AB, M.CAT, M.PELEK, M.SKALA, M.ZP, M.YP = AD, AB, CAT, PELEK, 500, -.70, 1.0  # the functions of omo.py read these: wear and the chart of the paint (pixels per metre, its upper left corner)

def lipat(P, L, *a, lembut=24, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curve (from tools/xmax.py)
    P = {q: np.array(v, float) for q, v in P.items()}; lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T = np.array([v * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
def tempel(P, mt, o, nama='tempel', t=.002, sisi=(1, -1), b=.0008): lipat({c: q for c, q in zip('abcdefgh', P)}, [' '.join('abcdefgh'[:len(P)])], mt, o, b=b, tebal=t, lapis=False, sisi=sisi, nama=nama)  # one thin face laid on a panel
def petak(A, B, C, D): A, B, C, D = (np.array(q, float) for q in (A, B, C, D)); return lambda u, v, n=0: (lambda p, m: p + m / np.linalg.norm(m) * n)((A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v, np.cross(B - A, D - A))  # a point on a four-cornered face, n metres off it

def bangun():
    S1.roda(AD, .266, .186, .055, .043, 'roda_depan', 90); S1.roda(AB, .276, .186, .070, .055, 'roda_belakang', 90)
    for (y, z), nm in ((AD, 'roda_depan'), (AB, 'roda_belakang')):
        for i in range(5):
            a = np.radians(90 + 72 * i); q = lambda t, r_: np.array([0, y + r_ * np.sin(t), z + r_ * np.cos(t)]); K = [(q(a, .030), .021, .017), (q(a, .092), .0165, .016), (q(a + .16, .128), .0125, .0145), (q(a + .37, .170), .0145, .0125)]; D = np.gradient(np.array([k[0] for k in K]), axis=0)
            kulit([[c + np.cross(d / np.linalg.norm(d), [1., 0, 0]) * u * b + np.array([v * h, 0, 0]) for u, v in ((1, .3), (.6, 1), (-.6, 1), (-1, .3), (-1, -.3), (-.6, -1), (.6, -1), (1, -.3))] for (c, b, h), d in zip(K, D)], PELEK, nm)['roda'] = np.array([y, z])
    sayap(); dagu(); hidung(); lampu(); kaca(); layar(); stang(); perisai(); terowongan(); pijakan(); badan(); jok(); ekor(); perut(); depan(); lengan(); belakang()

T = dict(c1=(.199, .738, .536), c2=(.229, .647, .410), w2=(.226, .676, .406), w1=(.243, .827, .311), c3=(.203, .858, .224), c4=(.194, .930, .240), c5=(.159, .983, .301), c6=(.160, .937, .435), L1=(.160, .912, .456), L8=(.167, .791, .549), L6=(.165, .737, .574), c8=(.183, .710, .582),
         q1=(.193, .907, .421), q3=(.200, .763, .542), q4=(.209, .751, .514), q5=(.230, .783, .400), h2=(.124, .677, .621), h2b=(.131, .663, .616), h3=(.015, .654, .662), h4=(.019, .678, .676), c9=(.213, .549, .511), i1=(.197, .649, .554), i2=(.207, .647, .535), i3=(.227, .563, .476), i4=(.213, .557, .509),
         w3=(.254, .590, .345), t1=(.240, .593, .328), c16=(.217, .496, .447), st1=(.284, .416, .358), st2=(.281, .379, .346), c15=(.283, .274, .241), t6=(.198, .392, .319), c13=(.194, .331, .254), sj1=(.178, .288, .237), sj2=(.177, .301, -.044), st3=(.218, .290, -.118),
         k1=(.121, .966, .458), k2=(.106, 1.026, .410), k4=(.137, .950, .448), L2=(.119, .885, .471), L3=(.065, .750, .630), L4=(.085, .733, .631), L5=(.018, .688, .668), v1=(0, .875, .564), v2=(0, .790, .618), v4=(0, .677, .676))
T = {k: np.array(v) for k, v in T.items()}
def P_(nama_, **k): d = {q: T[q] for q in nama_.split()}; d.update({q: np.array(v, float) for q, v in k.items()}); return d
geser = lambda q, *d: T[q] + np.array(d)

# ---------- the painted front panel with its hollow field, the black wedge below it ----------
def sayap():
    P = P_('c1 c2 w2 w1 c3 c4 c5 c6 L1 L8 L6 c8 q1 q3 q4 q5', r1=geser('q1', -.015, -.009, -.004), r3=geser('q3', -.014, .006, -.016), m=(.216, .905, .330), n=(.231, .842, .345))
    lipat(P, ['c5 c4 m q1 c6', 'c6 q1 q3 c1 c8 L6 L8 L1', 'q1 m r1', 'q1 r1 r3 q3', 'r1 m n', 'm c4 c3 w1 n', 'r1 n q5 q4 r3', 'n w1 q5', 'q3 r3 q4', 'q3 q4 q5 c1', 'q5 w1 w2 c2 c1'], CAT, (0, .74, .38), b=.0035, tebal=.008, lembut=20, nama='sayap')
    W = P_('c1 c2 w3 c8 i2 i3 t1', m=(.226, .660, .455)); lipat(W, ['c8 c1 m i2', 'c1 c2 m', 'm c2 w3 i3 i2', 'c2 t1 w3'], KILAP, (0, .62, .40), b=.003, lembut=30, nama='baji')
    lipat(P_('i3 w3 t1 c16 t6 st1 i4', d=(.212, .470, .335)), ['i3 w3 d c16 i4', 'w3 t1 t6 d', 'd t6 st1 c16'], PLASTIK, (0, .50, .45), b=.003, nama='sisi_kaki')
    I = P_('i1 i2 i3 i4'); f = petak(I['i1'], I['i2'], I['i3'], I['i4']); lipat(I, ['i1 i2 i3 i4'], BENING, (0, .6, .40), b=.002, tebal=.008, nama='sein')  # turn signal: a long clear strip with bright lines
    for u0, u1, v0, v1 in ((.16, .30, .10, .92), (.70, .84, .10, .92), (.30, .70, .84, .92)): tempel([f(u0, v0, -.0025), f(u1, v0, -.0025), f(u1, v1, -.0025), f(u0, v1, -.0025)], (.62, .64, .68, .2, .3), (0, .6, .4), 'sein', .0015)
    tempel([f(.40, .16, -.0025), f(.60, .16, -.0025), f(.60, .78, -.0025), f(.40, .78, -.0025)], (.55, .22, .03, .2, 0), (0, .6, .4), 'sein', .0015)

# ---------- chin: the lip under the lamps and the wedge that runs down to the turn signal ----------
def dagu():
    P = P_('c8 h2 h2b h3 h4 c9 i1 i4 L6', a=(.161, .729, .581), m=(.168, .652, .592), h3b=(.013, .645, .652), a2=(.021, .683, .655)); P['h4'] = P['h4'] + [0, .005, 0]; P['L6'] = P['L6'] + [.002, -.012, -.002]
    lipat(P, ['h4 a L6 c8 h2 h3', 'h3 h2 h2b h3b', 'h2 c8 h2b', 'c8 i1 i4 c9 m', 'c8 m h2b', 'h2b m c9'], CAT, (0, .70, .45), b=.003, tebal=.007, lembut=16, nama='dagu')
    lipat(P_('h2b h3 c9 c16', h3b=(.013, .645, .650), b0=(0, .658, .50), b=(.10, .648, .50), c=(.150, .50, .44)), ['h3b h2b b b0', 'h2b c9 c b', 'c9 c16 c'], KASAR, (0, .75, .55), utuh=False, b=.002, tebal=.004, nama='rongga_dagu')

# ---------- black nose: cap, the V under the screen, the grooves, the spine ----------
def hidung():
    o = (0, .78, .35)
    P = P_('k1 k2 k4 c5 c6 L1 L2', s=(.032, .957, .496), s0=(0, .945, .507), v1=(0, .875, .564), a=(.110, .944, .455), v=(0, .852, .556), c5b=(.155, .981, .303), hc=(.112, .985, .335)); P['c6'] = P['c6'] + [-.002, .001, .002]
    lipat({k: P[k] for k in ('k2', 'c5b', 'c6', 'k4', 'k1', 's', 's0', 'v1', 'hc')}, ['k2 hc c5b c6 k4 k1', 'k2 k1 s', 'k1 v1 s0 s'], BIRU, o, utuh=True, b=.0025, lembut=10, nama='topi')
    lipat(P_('k1 v1 k4 c6 L1 L2', a=(.110, .944, .452), v=(0, .852, .553)), ['k1 a v v1', 'k4 c6 L1', 'k1 k4 L1 L2 a'], KILAP, o, utuh=True, b=.002, lembut=10, nama='topi_bawah')
    tempel([petak(T['k4'], T['c6'], T['c5'], T['k2'])(u, v, .0015) for u, v in ((.05, .06), (.72, .06), (.93, .68), (.70, .62))], KILAP, o, 'topi', .0012)
    m = dict(a=(.110, .943, .451), v=(0, .852, .552), L2=T['L2'], L3=T['L3'], L4=T['L4'], L5=T['L5'], m2=(.022, .764, .645), m3=(.014, .682, .676), n1=(.082, .900, .478), v3=(0, .764, .650), v4=(0, .679, .679), p=(.016, .772, .638), v2=(0, .800, .606))
    lipat(m, ['a L2 L3 m2 n1', 'm2 L3 L4 L5 m3', ('m2 m3 v4 v3', BIRU), ('a n1 v2 v', KILAP), ('n1 m2 p v2', HITAM), ('p m2 v3', KILAP), ('v2 p v3', KILAP)], KILAP, o, utuh=True, b=.002, lembut=14, nama='hidung')
    for (a, b, c, d), mt in (((.078, .897, .492), (.060, .874, .510), (.008, .778, .645), (.018, .775, .651)), BIRU), (((.050, .871, .526), (.030, .853, .546), (.003, .803, .621), (.005, .789, .636)), BIRU): tempel([a, b, c, d], mt, o, 'rusuk_hidung', .006, b=.0015)  # raised ribs of the V
    lipat(dict(a=(.013, .694, .678), b=(.012, .675, .676), a0=(0, .694, .681), b0=(0, .673, .679), c=(.012, .668, .655), c0=(0, .667, .655)), ['a b b0 a0', 'b c c0 b0'], KASAR, o, utuh=True, b=.002, nama='ujung_hidung')
    kotak((0, .84, .42), (.13, .12, .04), 28, HITAM, .01, 'rongga')

# ---------- headlamps: a bowl behind a white frame, five lens blocks in it ----------
def lampu():
    o = (0, .80, .40); A = {k: T[k] for k in ('L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L8')}; dl = np.array([-.008, -.006, -.018])
    A.update(j1=np.array((.145, .902, .465)), j8=np.array((.132, .789, .573)), j7=np.array((.114, .751, .612)), j4=np.array((.088, .737, .629)))
    lipat({k: A[k] for k in ('L1', 'L8', 'L6', 'L5', 'j1', 'j8', 'j7', 'L4')}, ['L1 j1 j8 L8', 'L8 j8 j7 L6', 'L6 j7 L4 L5'], TERANG, o, b=.0022, tebal=.006, lembut=20, nama='alis_lampu')
    B = {k + 'd': A[k] + dl for k in ('j1', 'j8', 'j7', 'L4', 'L3', 'L2')}; C = {k: A[k] for k in ('j1', 'j8', 'j7', 'L4', 'L3', 'L2')}; g = np.mean([*C.values()], 0) + [.0, .05, .25]
    R = ['j1', 'j8', 'j7', 'L4', 'L3', 'L2']; q = dict(C, **B)
    for a, b in zip(R, R[1:] + R[:1]): dinding(q[a], q[b], q[b + 'd'], q[a + 'd'], g, LAMPU)
    lantai = petak(q['L2d'], q['j1d'], q['j7d'], q['L3d']); dinding(q['L2d'], q['j1d'], q['j8d'], q['L3d'], g, LAMPU); dinding(q['L3d'], q['j8d'], q['j7d'], q['L4d'], g, LAMPU)
    e = np.array([-.004, -.004, -.016]); dinding(A['L3'] + e, A['j7'] + e, A['L6'] + e, A['L5'] + e, g, HITAM); dinding(A['L6'] + e, A['L5'] + e, np.array([.014, .672, .664]), np.array([.160, .715, .572]), g, HITAM)
    n = np.cross(q['j1d'] - q['L2d'], q['L3d'] - q['L2d']); n /= np.linalg.norm(n); n *= np.sign(n[2])
    for i in range(5):
        v0, v1 = .10 + .165 * i, .10 + .165 * i + .125; K = [lantai(u, v) for u, v in ((.16, v0), (.84, v0 + .012), (.84, v1 + .012), (.16, v1))]; c = np.mean(K, 0)
        for s in (1, -1):
            r = [np.array([p - n * .002 for p in K]), np.array([p + n * .002 for p in K]), np.array([c + (p - c) * .84 + n * .0045 for p in K])]; kulit([a * [s, 1, 1] for a in r], (.19, .20, .225, .08, .4), 'lensa'); kulit([np.array([c + (p - c) * [k, .22, .22] + n * h for p in K]) * [s, 1, 1] for k, h in ((.50, .003), (.46, .0062))], (.62, .65, .70, .12, 0), 'led')
def dinding(a, b, c, d, g, mt, sisi=(1, -1), nama='mangkuk'):  # one face of a hollow, turned towards the point g in front of it
    for s in sisi:
        V = np.array([a, b, c, d]) * [s, 1, 1]; F = np.array([[0, 1, 2], [0, 2, 3]]); n = np.cross(V[1] - V[0], V[2] - V[0]) + np.cross(V[2] - V[0], V[3] - V[0]); p = _isi(nama, V, F, mt); p['F'] = F if n @ (np.array(g) * [s, 1, 1] - V.mean(0)) > 0 else F[:, ::-1]

# ---------- small dark screen with its bracket ----------
def kaca():
    o = (0, 1.0, .25)
    lipat(dict(a0=(0, 1.131, .394), a=(.058, 1.131, .391), h=(.084, 1.141, .376), g=(.091, 1.118, .381), e=(.108, 1.064, .389), d=(.084, 1.018, .425), b=(.028, .966, .496), b0=(0, .952, .507), m=(.046, 1.055, .440), m0=(0, 1.050, .446)), ['a0 a m m0', 'm0 m b b0', 'a h g e m', 'm e d b'], KACA, o, utuh=True, b=.0018, tebal=.005, lembut=8, nama='kaca')
    P = dict(a=(.056, 1.072, .441), b=(.060, 1.064, .446), c=(.056, 1.050, .456), a0=(0, 1.074, .444), c0=(0, 1.050, .459)); lipat(P, ['a0 a b c c0'], KASAR, o, utuh=True, b=.0015, tebal=.003, nama='dudukan')
    for s in (1, -1): putar((s * .034, 1.061, .4535), (0, .55, .83), [(0, .0065), (.003, .006), (.004, .004), (.002, .0035), (.002, 1e-9)], KROM, 10, 'baut'); pipa([(s * x, y, z, .0035) for x, y, z in ((.040, 1.052, .457), (.040, 1.038, .474), (.062, 1.040, .474), (.062, 1.055, .456))], KASAR, 5, 'dudukan')
    putar((0, .985, .488), (0, .55, .83), [(0, .0065), (.003, .006), (.004, .004), (.002, .0035), (.002, 1e-9)], KROM, 10, 'baut')
    kotak((0, 1.020, .425), (.10, .10, .010), 28, KASAR, .003, 'dudukan')

# ---------- colour display: a round rev counter, battery bars at both sides, red fields below ----------
def layar():
    a, b = np.array([0, 1.108, .378]), np.array([0, 1.026, .330]); v = (a - b) / np.linalg.norm(a - b); n = np.cross([1., 0, 0], v); n *= -np.sign(n[2]); o = (a + b) / 2; h = np.linalg.norm(a - b) / 2; w = .083; Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d
    R = lambda sx, sy, d: [Q(p, q, d) for p, q in ((-w * sx, -h * sy + .008), (-w * sx, h * sy - .008), (-w * sx + .008, h * sy), (w * sx - .008, h * sy), (w * sx, h * sy - .008), (w * sx, -h * sy + .008), (w * sx - .008, -h * sy), (-w * sx + .008, -h * sy))]
    kulit([R(.75, .70, -.030), R(.97, .95, -.020), R(1, 1, -.003), R(.985, .98, 0), R(.95, .91, 0), R(.945, .90, -.0015)], PLASTIK, 'layar'); kotak(o - n * .036 - [0, .020, 0], (.11, .07, .03), 30, KASAR, .005, 'layar')
    def gores(P, F, mt, d): p = _isi('layar', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    seg = lambda L, mt, d=.0004: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + a for a in q] for i in range(len(L)) for q in ((0, 1, 2), (0, 2, 3))], mt, d)
    m = lambda *c: (*c, .6, 0); W, H = w * .90, h * .84; seg([(-W, -H, W, H)], m(.006, .008, .012), -.0008)
    busur = lambda r0, r1, a0, a1, k, mt, d=.0004, cx=0, cy=.004: (lambda t: gores([(cx + r * np.cos(q), cy + r * np.sin(q)) for q in t for r in (r0, r1)], [f for i in range(k) for f in ([2 * i, 2 * i + 1, 2 * i + 2], [2 * i + 1, 2 * i + 3, 2 * i + 2])], mt, d))(np.radians(np.linspace(a0, a1, k + 1)))
    busur(.0285, .0300, 225, -45, 20, m(.55, .58, .62)); busur(.0235, .0275, 225, 118, 9, m(.60, .05, .03)); busur(.0235, .0275, 112, -45, 13, m(.05, .055, .065))
    for i in range(10): q = np.radians(225 - 30 * i); c, s = np.cos(q), np.sin(q); p = np.array([c, s]); t = np.array([-s, c]) * .0005; gores([p * .0215 + t + [0, .004], p * .0245 + t + [0, .004], p * .0245 - t + [0, .004], p * .0215 - t + [0, .004]], [[0, 1, 2], [0, 2, 3]], m(.75, .78, .8), .0008)
    PUTIH = m(.85, .88, .90); t = .0014; dig = lambda x0, y0, S, k=.0070: [(x0 + a * k, y0 + b * k, x0 + c * k + (t if a == c else 0), y0 + d * k + (t if b == d else 0)) for a, b, c, d in S]; NOL = [(0, 0, 1, 0), (0, 2, 1, 2), (0, 0, 0, 2), (1, 0, 1, 2)]
    seg(dig(-.0105, -.003, NOL) + dig(.0025, -.003, NOL), PUTIH); seg([(-.006, -.0085, .006, -.0070)], m(.4, .42, .45))
    for s in (1, -1): seg([(s * .058 - .0045, -.014 + .0072 * i, s * .058 + .0045, -.0085 + .0072 * i) for i in range(6)], m(.03, .42, .46)); seg([(s * .058 - .005, .0305, s * .058 + .005, .0322)], PUTIH); seg([(s * .056 - .015, -.032, s * .056 + .015, -.019)], m(.48, .035, .025)); seg([(s * .056 - .010, -.0275, s * .056 + .006, -.0255)], PUTIH, .0008)
    seg([(-.016, -.030, .016, -.0285), (-.013, -.0245, .013, -.0225)], m(.62, .62, .60)); seg([(-.070, .031, -.064, .0345), (.064, .031, .070, .0345)], m(.05, .5, .15))

# ---------- bare tube handlebar on its clamp ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: ALU, 111: ALU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    az, ay = np.radians(-14.5), np.radians(5.); G0, G1 = np.array([.247, 1.0465, .193]), np.array([.232, 1.0455, .163])
    def pindah(P, s, az=az): q = (P - G0 * [s, 1, 1]) * [s, 1, 1]; q = np.column_stack([q[:, 0] * np.cos(az) - q[:, 1] * np.sin(az), q[:, 0] * np.sin(az) + q[:, 1] * np.cos(az), q[:, 2]]); q = np.column_stack([q[:, 0] * np.cos(ay) + q[:, 2] * np.sin(ay), q[:, 1], -q[:, 0] * np.sin(ay) + q[:, 2] * np.cos(ay)]) if ay else q; return (q + G1) * [s, 1, 1]
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); q = P.max(0) - P.min(0); cawan = abs(P[:, 0]).mean() < .205 and P[:, 1].mean() > 1.05; pusat = np.array([s * .165, 1.075, .20]); P = pusat + (P - pusat) * .84 if cawan else P; m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); out.append(dict(name='kemudi', V=pindah(P, s, np.radians(-2.) if cawan else az), F=f.reshape(-1, 3), mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    g = lambda s, x, y=1.0475, z=0: tuple(pindah(np.array([[s * x, y, .193 - (x - .247) * .45 + z]]), s)[0])
    for s in (1, -1):
        pipa([(*g(s, .235), .0112), (*g(s, .345), .0112)], RANGKA, 9, 'stang'); a, b = np.array(g(s, .332)), np.array(g(s, .380)); putar(a, b - a, [(0, .0172), (.036, .0172), (.043, .013), (.043, 1e-9)], KARET, 10, 'ujung_stang'); pipa([(*g(s, .247), .0165), (*g(s, .338), .0165)], KARET, 10, 'gagang')
        L = kurva([(s * .02, .994, .243), (s * .052, .995, .243), (s * .088, 1.022, .238), (s * .118, 1.050, .226), (s * .165, 1.056, .198), g(s, .240)], 3); pipa([(*p, .0125) for p in L], RANGKA, 9, 'stang')
        # mirrors: bent stems, six-cornered heads that point outwards
        pipa([(s * .199, 1.075, .243, .0125), (s * .199, 1.106, .243, .0105), (s * .199, 1.112, .243, .0075)], KARET, 10, 'spion'); selang([(s * .199, 1.108, .243), (s * .202, 1.142, .238), (s * .226, 1.170, .228), (s * .300, 1.203, .198)], .0056, RANGKA, 7, 3)
        c = np.array([s * .366, 1.226, .180]); m = np.array([-s * .16, .03, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); B = bulat([(.078, .014, .008), (.058, .037, .010), (-.006, .046, .012), (-.070, .000, .012), (-.066, -.026, .010), (-.004, -.045, .012), (.046, -.024, .014)], .012, 2); O = lambda k, dn, g_=0: [c + e * (a * k + g_) + v * b * k + m * dn for a, b in B]
        kulit([O(.34, -.036, -.010), O(.70, -.029, -.005), O(.93, -.013), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .165, 1.045, .235), (s * .120, 1.020, .275), (s * .070, .995, .310), (s * .04, .960, .330)], .0055, KARET, 5); selang([(s * .180, 1.040, .240), (s * .140, 1.005, .275), (s * .085, .980, .300), (s * .05, .95, .32)], .0042, KARET, 5)
        kotak((s * .034, .992, .243), (.022, .034, .036), -20, RANGKA, .004, 'jepit'); kotak((s * .030, .969, .246), (.026, .030, .036), -20, RANGKA, .004, 'jepit'); [putar((s * .034, 1.0065, .238 + z), (0, .94, -.34), [(-.002, .0052), (.004, .0045), (.004, 1e-9)], KROM, 6, 'baut') for z in (-.011, .011)]
    kotak((s * .205, 1.074, .163), (.020, .016, .012), -20, (.42, .02, .015, .4, 0), .003, 'sakelar'); kotak((-.214, 1.030, .150), (.026, .012, .012), -20, (.012, .06, .32, .4, 0), .003, 'sakelar')  # the red kill switch and the blue boost button
    kotak((0, 1.000, .243), (.090, .010, .022), -20, RANGKA, .003, 'jepit')
    n = np.array([0, .94, -.34]); putar((0, .940, .262), n, [(-.02, .060), (.006, .066), (.010, .064), (.010, .036), (.016, .030), (.024, .026), (.024, 1e-9)], ABU, 26, 'pelat_kemudi'); [putar(np.array([.054 * np.sin(q), .940, .262]) + np.array([0, -.34, -.94]) * .054 * np.cos(q) * -1 + n * .010, n, [(0, .0045), (.0025, .004), (.0025, 1e-9)], KROM, 6, 'baut') for q in np.arange(8) * np.pi / 4 + .39]

# ---------- leg shield seen by the rider ----------
def perisai():
    P = P_('c3 c4 c5 w1 w2', g2=(.135, .914, .214), g3=(.180, .846, .220), g4=(.114, .794, .199), gb=(.092, .672, .226), z0=(0, .918, .206), y0=(0, .790, .186), b0=(0, .668, .222), gr1=(.193, .842, .244), gr2=(.172, .740, .280), gr3=(.170, .640, .322), hc=(.112, .980, .322), h0=(0, .952, .300), h1=(0, .966, .355), hd=(.090, .990, .350)); P['c5'] = P['c5'] - [.004, .003, 0]; P['c3'] = P['c3'] - [.006, 0, 0]; P['c4'] = P['c4'] - [.005, .002, 0]; P['w1'] = P['w1'] - [.010, 0, 0]; P['w2'] = P['w2'] - [.008, 0, 0]
    lipat(P, ['z0 g2 g4 y0', ('g2 g3 g4', KASAR), ('c4 c3 g3 g2', KASAR), 'y0 g4 gb b0', ('g3 gr1 gr2 g4', HITAM), ('g4 gr2 gr3 gb', HITAM), 'c3 w1 w2 gr3 gr2 gr1', 'c3 gr1 g3', 'c5 c4 g2 hc', 'hc g2 z0 h0', ('c5 hc hd', KASAR), ('hc h0 h1 hd', KASAR)], PLASTIK, (0, .80, .45), utuh=True, b=.0035, lembut=20, nama='perisai')
    f = petak((0, .918, .206), (.135, .914, .214), (.114, .794, .199), (0, .790, .186))
    # recess with the round starter knob on the right, a small hook in the middle
    F = lambda x, y, n=0: (lambda q: np.array([x, q[1], q[2] - n]))(f(abs(x) / .125, y)); s0 = [F(-.030, .16, .008), F(-.104, .16, .008), F(-.108, .34, .008), F(-.098, .56, .008), F(-.036, .56, .008), F(-.028, .44, .008)]; lipat({c: q for c, q in zip('abcdef', s0)}, ['a b c d e f'], HITAM, (0, .85, .35), b=.002, tebal=.008, lapis=False, sisi=(1,), nama='kunci')
    c = F(-.054, .34, .009); putar(c, (0, .1, -1), [(0, .021), (.006, .020), (.007, .016), (.005, .0155), (.005, 1e-9)], ABU, 18, 'kunci'); putar(c + [0, 0, -.005], (0, .1, -1), [(0, .013), (.008, .012), (.009, .010), (.009, 1e-9)], KASAR, 14, 'kunci'); kotak(c + [0, .001, -.0155], (.004, .020, .006), 4, PLASTIK, .001, 'kunci'); kotak(F(-.086, .38, .011), (.014, .022, .008), 4, KASAR, .002, 'kunci')
    pipa([(0, .742, .198, .006), (0, .738, .176, .006), (0, .712, .170, .006), (0, .705, .182, .005)], PLASTIK, 6, 'gantungan'); kotak((0, .735, .205), (.045, .060, .006), 4, HITAM, .002, 'gantungan')
    for s in (1, -1): putar((s * .2115, .765, .325), (s, .1, -.35), [(-.01, .009), (.003, .009), (.0035, .005), (.0005, .0045), (.0005, 1e-9)], KASAR, 8, 'baut')
    lipat(dict(a=(.105, .955, .268), b=(.060, .952, .262), c=(.060, .945, .246), d=(.108, .944, .246)), ['a b c d'], KASAR, (0, .8, .3), b=.0015, tebal=.004, lapis=False, nama='kisi')

# ---------- floor tunnel that holds the batteries ----------
def terowongan():
    P = P_('c2 t1 t6 w2', t2=(.166, .588, .245), t3=(.157, .545, .200), t3b=(.148, .557, .187), t4=(.158, .574, .023), t4b=(.148, .584, .020), t5=(.159, .612, .228), gr3=(.168, .640, .321), gc=(0, .655, .285), t50=(0, .616, .225), tt1=(0, .560, .187), tt2=(0, .590, .020), t7=(.177, .398, .298), t8=(.176, .467, -.049), t9=(.170, .507, -.080), x4=(.158, .60, -.11), x4b=(.148, .612, -.115), tt3=(0, .614, -.115)); P['c2'] = P['c2'] - [.004, .002, 0]; P['w2'] = P['w2'] - [.010, 0, 0]
    lipat(P, ['w2 gr3 t5 t2 t1 c2', 'gr3 gc t50 t5', 't5 t50 tt1 t3b', 't2 t5 t3b t3', ('t3b tt1 tt2 t4b', PLASTIK), 't3 t3b t4b t4', ('t1 t2 t7 t6', PLASTIK), ('t2 t3 t8 t7', PLASTIK), ('t3 t4 t9 t8', PLASTIK), ('t4b tt2 tt3 x4b', PLASTIK), 't4 t4b x4b x4', ('t4 x4 t9', PLASTIK)], KASAR, (0, .42, .12), utuh=True, b=.004, lembut=22, nama='terowongan')
    f = petak((-.118, .5635, .168), (.118, .5635, .168), (.118, .5905, -.020), (-.118, .5905, -.020)); tempel([f(u, v, -.004) for u, v in ((.04, 0), (.96, 0), (1, .06), (1, .94), (.96, 1), (.04, 1), (0, .94), (0, .06))], KASAR, (0, .3, .1), 'tutup_baterai', .004, (1,), .002)
    for x in (.30, .50, .70): tempel([f(x + a, b, -.006) for a, b in ((-.05, .10), (.05, .10), (.05, .125), (-.05, .125))], HITAM, (0, .3, .1), 'tutup_baterai', .001, (1,))
    for v in (.30, .42, .54, .66, .78, .90): tempel([f(a, v + b, -.0065) for a, b in ((.10, 0), (.90, 0), (.90, .022), (.10, .022))], PLASTIK, (0, .3, .1), 'tutup_baterai', .002, (1,))
    for s in (1, -1):
        for y, z, x in ((.575, .305, .222), (.462, .302, .200)): putar((s * x, y, z), (s, 0, -.55), [(-.01, .010), (.002, .010), (.002, .006), (-.002, .0055), (-.002, 1e-9)], HITAM, 8, 'baut')

# ---------- foot guards and boards ----------
def pijakan():
    P = P_('c16 st1 st2 c15 t6 c13 sj1 sj2 st3', b2=(.262, .281, -.030)); o = (.17, .20, .20); D = np.array([-.008, -.020, .006]); P.update({k + 'u': P[k] + D for k in ('st1', 'st2', 'c15', 'b2', 'st3')}); P.update(d0=np.array((.150, .44, .400)), d1=np.array((.150, .345, .360)), d2=np.array((.150, .245, .235)), d3=np.array((.150, .262, -.030)), d4=np.array((.150, .270, -.110)))
    lipat(P, ['c16 st1 t6', 'st1 st2 c13 t6', 'st2 c15 sj1 c13', 'c15 b2 sj2 sj1', 'b2 st3 sj2', ('st1 st1u st2u st2', ABU), ('st2 st2u c15u c15', ABU), ('c15 c15u b2u b2', ABU), ('b2 b2u st3u st3', ABU), ('c16 st1u st1', ABU), 'c16 d0 d1 st1u', 'st1u d1 st2u', 'st2u d1 d2 c15u', 'c15u d2 d3 b2u', 'b2u d3 d4 st3u'], PLASTIK, o, b=.0025, tebal=.004, lembut=12, nama='pijakan')
    f = petak(T['st2'], T['c13'], T['sj1'], T['c15'])
    for i in range(4): u = .14 + .20 * i; tempel([f(u, .12, .0022), f(u + .10, .12, .0022), f(u + .10, .92, .0022), f(u, .92, .0022)], KARET, o, 'karet_kaki', .003)
    g = petak(T['c15'], T['sj1'], T['sj2'], (.262, .281, -.030))
    for i in range(4): u = .14 + .20 * i; tempel([g(u, .06, -.0022), g(u + .10, .06, -.0022), g(u + .10, .92, -.0022), g(u, .92, -.0022)], KARET, o, 'karet_kaki', .003)

# ---------- lower body: black side, white sill, tail panel ----------
def badan():
    o = (0, .48, -.20); A = P_('t6 c13', t8=(.180, .467, -.049), u1=(.187, .497, -.079), um=(.183, .578, -.147), u2=(.178, .632, -.207), u4=(.205, .516, -.169), c10=(.166, .650, -.327), c11=(.208, .610, -.363), c12=(.208, .514, -.330), s1=(.186, .376, -.052), s0=(.188, .352, .100), n0=(.196, .435, -.180))
    lipat(A, ['t6 t8 s1 s0 c13', 't8 u1 u4 n0 s1', 'u4 c11 c12 n0', ('u1 um u2 c11 u4', BIRU), ('u2 c10 c11', HITAM)], KILAP, o, b=.0025, lembut=14, nama='sisi_hitam')
    pipa([(.2085 * 1, .553, -.338, .0014), (.2065, .487, -.215, .0014), (.194, .415, -.080, .0014), (.192, .378, .06, .0014), (.198, .356, .24, .0014)], ABU, 4, 'garis'); pipa([(-.2085, .553, -.338, .0014), (-.2065, .487, -.215, .0014), (-.194, .415, -.080, .0014), (-.192, .378, .06, .0014), (-.198, .356, .24, .0014)], ABU, 4, 'garis')
    B = P_('c13 sj1 sj2', s0=A['s0'], s1=A['s1'], n0=A['n0'], c12=A['c12'], c11=A['c11'], c10=A['c10'], e5=(.168, .686, -.455), e6=(.150, .716, -.655), kr=(.211, .645, -.581), c20=(.138, .692, -.678), e4=(.180, .651, -.622), e3=(.185, .549, -.542), e2=(.192, .482, -.459), e1=(.180, .377, -.248), c14=(.165, .305, -.209), n1=(.188, .393, -.143), n2=(.210, .474, -.274), n3=(.204, .428, -.270), n4=(.178, .354, -.166), a1=(.187, .316, .213), a2=(.186, .341, .042), a2b=(.184, .335, .006), a4=(.178, .289, .205))
    lipat(B, ['c10 e5 e6 kr c11', 'e6 c20 e4 kr', 'c11 kr e4 e3 c12', 'c12 e3 e2 n2', 'n2 e2 e1 n3', 'n3 e1 c14 n4', 's1 n0 n2 n1', 'n0 c12 n2', 's1 n1 n4 sj2', 'n4 c14 sj2', 's0 s1 sj2 a2b a2', 'c13 s0 a2 a1', 'c13 a1 a4 sj1'], CAT, o, b=.003, tebal=.007, lembut=11, nama='bodi')
    lipat(dict(a=B['a1'] - [.006, 0, 0], b=B['a2'] - [.006, 0, 0], c=B['a2b'] - [.006, 0, 0], d=B['sj2'] - [.004, 0, 0], e=B['a4'] - [.004, 0, 0]), ['a b c d e'], KASAR, o, b=.002, tebal=.004, lapis=False, nama='sisipan'); q = petak(B['a4'], B['sj2'], B['a2b'], B['a1']); tempel([q(.06, .30, .004), q(.90, .34, .004), q(.86, .46, .004), q(.06, .44, .004)], ABU, o, 'sisipan', .004)
    lipat({k: B[k] - [.009, 0, 0] for k in ('n1', 'n2', 'n3', 'n4')}, ['n1 n2 n3 n4'], HITAM, o, b=.002, tebal=.004, lapis=False, nama='celah'); q = petak(B['n1'], B['n2'], B['n3'], B['n4']); tempel([q(.18, .16, -.002), q(.97, .10, -.002), q(.97, .34, -.002), q(.22, .52, -.002)], PLASTIK, o, 'celah', .004); tempel([q(.30, .62, -.004), q(.97, .50, -.004), q(.97, .84, -.004), q(.30, .90, -.004)], PLASTIK, o, 'celah', .004)
    # dark inside of the tail and its floor over the wheel
    I = {k: B[k] - [.010, .002, 0] for k in ('c20', 'e4', 'e3', 'e2', 'e1', 'c14')}; I.update(t0=np.array((0, .690, -.755)), t=np.array((.100, .688, -.735)), f0=np.array((0, .640, -.715)), f=np.array((.110, .640, -.690)), r0=np.array((0, .575, -.600)), r=np.array((.130, .570, -.580)), q0=np.array((0, .560, -.430)), q=np.array((.135, .520, -.430)), p0=np.array((0, .40, -.360)), p=np.array((.140, .38, -.340)))
    lipat(I, ['t0 t f f0', 't c20 e4 f', 'f0 f r r0', 'f e4 e3 r', 'r0 r q q0', 'r e3 e2 q', 'q0 q p p0', 'q e2 e1 p'], KASAR, (0, .80, -.40), utuh=True, b=.003, lembut=14, nama='kolong_ekor')
    kotak((0, .52, -.24), (.26, .20, .26), 0, HITAM, .02, 'rongga'); kotak((0, .62, -.42), (.24, .10, .30), 0, HITAM, .02, 'rongga'); kotak((0, .40, .05), (.27, .24, .50), 0, HITAM, .02, 'rongga')

# ---------- seat: a skin through measured cross-sections; its front legs reach down beside the tunnel ----------
def jok():
    C = [(-.100, .782), (-.128, .790), (-.185, .788), (-.262, .780), (-.330, .784), (-.385, .803), (-.425, .808), (-.520, .805), (-.620, .805), (-.680, .814), (-.722, .821), (-.748, .806), (-.757, .770)]
    S = [(.080, .756, -.106), (.088, .762, -.135), (.098, .763, -.185), (.106, .762, -.262), (.113, .764, -.330), (.121, .776, -.388), (.125, .780, -.425), (.128, .779, -.520), (.128, .778, -.620), (.125, .784, -.680), (.116, .786, -.716), (.100, .778, -.738), (.090, .760, -.746)]
    G = [(.131, .636, -.052), (.146, .640, -.090), (.156, .650, -.140), (.155, .690, -.230), (.156, .708, -.320), (.155, .720, -.385), (.153, .727, -.425), (.150, .737, -.520), (.146, .748, -.620), (.140, .756, -.680), (.128, .760, -.716), (.108, .757, -.740), (.092, .745, -.750)]
    B = [(.180, .487, .086), (.187, .494, .024), (.189, .508, -.030), (.187, .590, -.150), (.180, .645, -.225), (.167, .669, -.330), (.164, .681, -.400), (.159, .701, -.500), (.150, .723, -.600), (.140, .736, -.675), (.126, .741, -.715), (.106, .741, -.742), (.090, .735, -.752)]
    B2 = [(x - .010, y - .006, z) for x, y, z in B]; baris = []
    for c, s, g, b, b2 in zip(C, S, G, B, B2):
        k = np.array([0, c[1], c[0]]); s_ = np.array(s); h = k * .45 + s_ * .55; h[1] = c[1] * .80 + s[1] * .20 + .0015; L = [h * [-1, 1, 1], k, h, s_, np.array(g), np.array(b)]; K = kurva(L, 3)[3:]; baris.append(np.vstack([K, b2]))
    R = np.array(baris); R = np.stack([kurva(R[:, j], 2) for j in range(R.shape[1])], 1); n, m = R.shape[:2]
    for s in (1, -1):
        V = (R * [s, 1, 1]).reshape(-1, 3); F = np.array([t for i in range(n - 1) for j in range(m - 1) for a in [i * m + j] for t in ([a, a + 1, a + m], [a + 1, a + m + 1, a + m])]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p = _isi('jok', V, F, JOK); p['F'] = F if (w * (q.mean(1) - [0, .60, -.35])).sum() > 0 else F[:, ::-1]
    U = R[-1][:, :3]; V = np.array([[0, .742, -.748]] + [q for q in U if q[1] > .737] + [(.09, .737, -.748)]); N = len(V); V = np.vstack([V, V[1:] * [-1, 1, 1]]); F = np.array([[0, i, i + 1] for i in range(1, N - 1)] + [[0, N + i, N + i - 1] for i in range(1, N - 1)]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); _isi('jok', V, F, JOK)['F'] = F if w[:, 2].sum() < 0 else F[:, ::-1]
    # seams: across the front of the raised rear part and along its edge
    j0 = 9; L = [R[i, j0] for i in range(11, n - 4)]
    for s in (1, -1): pipa([(*(p * [s, 1, 1] + [0, .0004, 0]), .0014) for p in L], (.075, .073, .07, .6, 0), 3, 'jahitan')
    pipa([(*(R[11, j] * [s, 1, 1] + [0, .0004, 0]), .0014) for s, J in ((1, range(m - 3, 0, -1)), (-1, range(0, m - 2))) for j in J], (.075, .073, .07, .6, 0), 3, 'jahitan')
    # front: rounded cushion end above, open black bin below, inner sides of the legs
    U = R[0]; atas = [p for p in U if p[1] > .722]; ujung = np.array([.0965, .722, -.0985]); V = [np.array([0, .722, -.108])] + [p + [0, 0, .001] for p in atas] + [ujung]; V = np.array(V); N = len(V); V = np.vstack([V, V[1:] * [-1, 1, 1]]); F = [[0, i, i + 1] for i in range(1, N - 1)] + [[0, N + i, N + i - 1] for i in range(1, N - 1)]; p = _isi('jok_depan', V, F, KASAR); q = V[np.array(F)]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p['F'] = np.array(F) if w[:, 2].sum() > 0 else np.array(F)[:, ::-1]
    g = (0, .70, .40); D = [np.array(q) for q in ((.0965, .722, -.128), (.118, .650, -.118), (.140, .580, -.100))]; dinding(np.array([0, .722, -.128]), D[0], D[1], np.array([0, .650, -.128]), g, KASAR, nama='laci'); dinding(np.array([0, .650, -.128]), D[1], D[2], np.array([0, .580, -.128]), g, HITAM, nama='laci'); dinding(np.array([0, .722, -.128]), D[0], ujung, np.array([0, .722, -.105]), (0, .5, -.1), HITAM, nama='laci')
    E = [p for p in U if p[1] <= .735][:-1]
    for a, b in zip(E, E[1:]):
        for_ = lambda p: np.array([p[0] - .012, max(p[1], .56), -.125 + .25 * (.722 - p[1]) * 0]); dinding(a, b, for_(b), for_(a), (0, .65, .05), HITAM, nama='laci')
    lipat(dict(a=(.176, .652, -.230), b=(.166, .668, -.330), c=(.160, .688, -.455), d=(.165, .660, -.327), e=(.176, .632, -.210)), ['a b d e', 'b c d'], HITAM, (0, .62, -.3), b=.001, tebal=.004, lapis=False, nama='alas_jok')

# ---------- tail lamp and grab rails ----------
def ekor():
    o = (0, .72, -.55); L = dict(a=(.148, .710, -.668), b=(.095, .734, -.776), c=(.057, .714, -.782), d=(.125, .684, -.694), e=(.054, .702, -.768), t0=(0, .728, -.792), t=(.060, .729, -.790), u0=(0, .710, -.786), f=(.050, .712, -.785)); L = {k: np.array(v) for k, v in L.items()}
    lipat({k: L[k] for k in 'abcde'}, ['a b c', 'a c e d'], (.20, .006, .006, .12, .1), o, b=.0015, tebal=.004, lembut=6, nama='lampu_belakang'); lipat({k: L[k] for k in ('t0', 't', 'u0', 'f')}, ['t0 t f u0'], (.30, .008, .008, .14, 0), o, utuh=True, b=.0015, tebal=.004, nama='lampu_belakang')
    lipat(dict(b=L['b'], c=L['c'], t=(.060, .729, -.789), f=L['f']), ['b t f c'], (.30, .008, .008, .14, 0), o, b=.0012, tebal=.004, lapis=False, nama='lampu_belakang')
    f = petak(L['a'], L['b'], L['c'], L['d'])
    for u0, u1, v0, v1 in ((.10, .52, .30, .42), (.20, .60, .62, .72)): tempel([f(u0, v0, .003), f(u1, v0, .003), f(u1, v1, .003), f(u0, v1, .003)], (.62, .02, .015, .2, 0), o, 'lampu_belakang', .003)
    lipat(dict(a0=(0, .744, -.770), a=(.085, .742, -.765), b=(.098, .737, -.776), b0=(0, .732, -.796), c=(.150, .714, -.664), d=(.142, .735, -.660)), ['a0 a b b0', 'a d c b'], PLASTIK, (0, .70, -.60), utuh=True, b=.002, lembut=10, nama='bibir_ekor'); lipat(dict(a=(.125, .682, -.690), b=(.054, .700, -.766), c=(0, .708, -.784), d=(0, .686, -.752), e=(.098, .684, -.730)), ['a b e', 'b c d e'], KASAR, (0, .80, -.60), utuh=True, b=.0015, tebal=.004, nama='bibir_ekor')
    R = dict(a=(.170, .690, -.450), b=(.225, .683, -.474), c=(.226, .672, -.480), d=(.172, .672, -.458), e=(.192, .730, -.592), f=(.168, .741, -.592), g=(.140, .747, -.760), h=(.122, .749, -.735), i=(.190, .717, -.588), j=(.140, .738, -.758), k=(.150, .722, -.545), l=(.158, .706, -.552)); lipat(R, ['a k f e b', 'k h f', 'f h g e', 'b e i c', 'e g j i', 'a b c d', 'c i l d'], ABU, (.165, .690, -.60), b=.0025, tebal=.006, lembut=14, nama='behel')

# ---------- battery box under the floor, side stand ----------
def perut():
    P = {k: np.array(v) for k, v in dict(a=(.155, .322, .383), b=(.128, .164, .374), c=(.142, .176, -.120), d=(.152, .300, -.205), a1=(.168, .47, .44), a2=(.120, .600, .520), a10=(0, .47, .42), a20=(0, .60, .505)).items()}
    P.update({k + '0': P[k] * [0, 1, 1] for k in ('a', 'b', 'c', 'd')}); lipat(P, ['a b c d', 'a a0 b0 b', 'b b0 c0 c', 'c c0 d0 d', 'a1 a10 a0 a', 'a2 a20 a10 a1'], KASAR, (0, .30, .05), utuh=True, b=.006, lembut=14, nama='perut')
    for x in (.045, .095): lipat(dict(a=(x, .168, .384), b=(x + .012, .168, .384), c=(x + .014, .315, .392), d=(x - .002, .315, .392)), ['a b c d'], PLASTIK, (0, .25, .2), b=.002, tebal=.004, lapis=False, nama='perut')
    putar((.128, .200, -.020), (1, 0, 0), [(-.01, .024), (.030, .022), (.034, .014), (.042, .012), (.042, 1e-9)], RANGKA, 14, 'standar'); pipa([(.158, .198, -.020, .010), (.166, .192, -.09, .009), (.164, .188, -.190, .009)], ABU, 8, 'standar'); kotak((.166, .182, -.200), (.030, .010, .045), 0, RANGKA, .003, 'standar'); selang([(.166, .212, -.03), (.170, .206, -.08), (.170, .197, -.13)], .005, BAJA, 5)
    for s in (1, -1): kotak((s * .150, .235, -.185), (.024, .060, .030), 0, RANGKA, .004, 'step'); pipa([(s * .163, .262, -.185, .009), (s * .163, .262, -.120, .009)], KARET, 8, 'step')  # folded pillion pegs
    lempeng(bulat([(-.13, .30), (-.22, .33), (-.29, .30), (-.27, .245), (-.16, .215)], .012), -.135, .135, RANGKA, .005, 'dudukan_lengan')

# ---------- fork, disc, mudguard ----------
def depan():
    y, z = AD; u = np.array([0, .281, -.131]); u /= np.linalg.norm(u)
    for s in (1, -1):
        A = np.array([s * .098, y - .012, z + .004]); q = lambda t, dx=0, dz=0: A + u * t + [s * dx, 0, dz]; pipa([(*q(0), .0215), (*q(.03), .0235), (*q(.30), .0225), (*q(.312), .0265), (*q(.332), .0265), (*q(.336), .021)], KILAP, 14, 'garpu'); pipa([(*q(.33), .0165), (*q(.52), .0165)], KROM, 14, 'garpu'); kotak(q(.004), (.040, .050, .050), 0, RANGKA, .008, 'garpu')
        lipat({k: np.array([s * x, yy, zz]) for k, x, yy, zz in (('a', .080, .502, .726), ('b', .082, .531, .600), ('c', .088, .462, .690), ('d', .088, .312, .700), ('e', .086, .308, .728))}, ['a b c d e'], PLASTIK, (0, .42, .69), b=.003, tebal=.006, sisi=(1,), nama='garpu'); baut([(s * .092, .470, .640)], .006, BAJA)
    pipa([(-.118, y, z, .009), (.118, y, z, .009)], BAJA, 8, 'as'); putar((.118, y, z), (1, 0, 0), [(-.004, .015), (.006, .014), (.006, .008), (.010, .007), (.010, 1e-9)], KROM, 12, 'as'); putar((-.118, y, z), (-1, 0, 0), [(-.004, .015), (.006, .014), (.006, .008), (.010, .007), (.010, 1e-9)], KROM, 12, 'as')
    cakram(AD, .064, .130, .094, .0045, 40)
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (z + r_ * np.cos(a + b), y + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(.100, -.13), q(.100, .13), q(.026, .5)]), .030, .0605, PELEK, .002, 'dudukan_cakram')['roda'] = AD; c = q(.092, 0); putar((.0645, c[1], c[0]), (1, 0, 0), [(0, .007), (.004, .0062), (.004, 1e-9)], KROM, 6, 'baut')['roda'] = AD
    lempeng(bulat([(z - .085, y + .075), (z - .150, y + .080), (z - .172, y + .020), (z - .160, y - .035), (z - .100, y - .032), (z - .088, y + .02)], .014), .070, .100, MESIN, .006, 'kaliper'); lempeng(bulat([(z - .02, y + .02), (z - .10, y + .085), (z - .13, y + .06), (z - .10, y - .04), (z - .03, y - .02)], .01), .084, .096, RANGKA, .003, 'kaliper'); baut([(.101, y + .055, z - .125), (.101, y - .015, z - .130)], .008, KROM); selang([(.092, y + .08, z - .14), (.098, y + .16, z - .165), (.105, y + .25, z - .20), (.08, y + .36, z - .24)], .0045, KARET, 5)
    P = {k: np.array(v) for k, v in dict(a0=(0, .487, .868), a=(.060, .488, .852), as_=(.078, .470, .822), b0=(0, .566, .752), b=(.066, .562, .746), bs=(.080, .490, .722), c0=(0, .578, .645), c=(.064, .570, .643), cs=(.079, .528, .612), d0=(0, .566, .555), d=(.056, .558, .550)).items()}
    lipat(P, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'a as_ bs b', 'b bs cs c', 'c cs d'], CAT, (0, .42, .69), utuh=True, b=.010, tebal=.005, lembut=48, nama='spatbor_depan')
    lipat({k: np.array(v) for k, v in dict(a=(.0795, .489, .721), b=(.0785, .527, .612), c=(.060, .545, .560), d=(.084, .500, .575), e=(.086, .452, .700)).items()}, ['a b d e', 'b c d'], BIRU, (0, .45, .65), b=.002, tebal=.005, nama='spatbor_depan'); sabuk(AD, 62, 100, 5, garis([(62, .283), (100, .283)]), garis([(62, .060), (100, .066)]), garis([(62, .03), (100, .03)]), KASAR, 'spatbor_depan')
    pipa([(0, .60, .50, .030), (0, .92, .33, .030)], RANGKA, 10, 'kepala'); kotak((0, .640, .500), (.24, .030, .070), 25, RANGKA, .006, 'segitiga')

# ---------- drive arm on the left: belt case, pulley cover, spring unit; the motor ahead of the wheel ----------
def lengan():
    y, z = AB; L = [(-.226, .285), (-.232, .330), (-.300, .372), (-.380, .384), (-.460, .384), (-.600, .352), (-.700, .350), (-.752, .300), (-.752, .235), (-.690, .178), (-.610, .186), (-.537, .202), (-.395, .232), (-.262, .250)]
    lempeng(bulat(L, .014, 2), .084, .150, MESIN, .006, 'karter'); lempeng(bulat([(a * .985 - .006, b) for a, b in L], .018, 3), .148, .186, KILAP, .012, 'karter')
    putar((.182, y - .010, z - .006), (1, 0, 0), [(-.02, .096), (.004, .094), (.010, .088), (.011, .080), (.006, .077), (.006, .070), (.012, .067), (.016, .050), (.017, 1e-9)], KILAP, 36, 'tutup_puli'); putar((.1885, y - .010, z - .006), (1, 0, 0), [(0, .0795), (.0008, .0793), (.0008, .0777), (0, .0775)], ABU, 36, 'tutup_puli'); kotak((.1995, y - .012, z - .006), (.002, .003, .085), 0, ABU, .0006, 'tutup_puli')
    q = lambda a, b, c: tempel([a, b, c], (.28, .29, .31, .25, .4), (0, .28, -.4), 'garis_karter', .004, (1,)); q((.1885, .318, -.304), (.1885, .277, -.430), (.1885, .251, -.433)); q((.1885, .277, -.430), (.1885, .274, -.565), (.1885, .251, -.433)); tempel([(.1885, .392, -.330), (.1885, .378, -.440), (.1885, .373, -.440)], ABU, (0, .3, -.4), 'garis_karter', .003, (1,))
    baut([(.187, .256, -.330), (.187, .232, -.465), (.187, .372, -.500), (.187, .350, -.600)], .006, KROM)
    # spring unit: coils round a dark rod, a bright toothed collar, the body, its bolt on a lug of the arm
    A, B = np.array([.152, .590, -.360]), np.array([.158, .394, -.603]); d = B - A; l = np.linalg.norm(d); d /= l; e = np.cross(d, [1., 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); p = lambda t, r=0, a=0: A + d * t + (e * np.cos(a) + f * np.sin(a)) * r
    n = 42; pipa([(*p(.045 + .135 * i / n, .027, i * 2 * np.pi / 9), .0052) for i in range(n + 1)], KILAP, 6, 'pegas'); pipa([(*p(0), .016), (*p(.19), .016)], RANGKA, 9, 'peredam'); putar(p(.182), d, [(0, .020), (0, .036), (.004, .037), (.010, .037), (.012, .031), (.020, .030), (.021, .022)], KROM, 20, 'peredam'); [kotak(p(.189, .038, a), (.007, .007, .007), 40, KROM, .001, 'peredam') for a in np.arange(10) * np.pi / 5]
    pipa([(*p(.20), .021), (*p(.272), .021), (*p(.280), .015), (*p(l), .013)], ABU, 14, 'peredam'); putar(B - [.020, 0, 0], (1, 0, 0), [(0, .017), (.036, .017), (.038, .012), (.044, .011), (.044, 1e-9)], KROM, 12, 'peredam')
    for x in (.128, .172): lempeng(bulat([(-.545, .372), (-.592, .416), (-.622, .410), (-.690, .345), (-.600, .335)], .008), x, x + .006, RANGKA, .002, 'lug')
    selang([(.10, .36, -.42), (.105, .40, -.52), (.10, .405, -.66), (.095, .37, -.76)], .006, KARET, 6)
    # motor: a round case between arm and frame, open on the right with the hole of its pulley
    c = np.array([-.03, .339, -.298]); putar(c, (-1, 0, 0), [(-.13, .080), (-.12, .094), (.060, .094), (.072, .088), (.076, .070), (.076, .030), (.066, .028), (.064, 1e-9)], MESIN, 30, 'motor'); putar(c + [-.0765, 0, 0], (-1, 0, 0), [(0, .062), (.002, .061), (.002, .058), (0, .057)], ABU, 24, 'motor'); baut([(-.107, c[1] + .081 * np.sin(q), c[2] + .081 * np.cos(q)) for q in np.arange(6) * np.pi / 3 + .3], .006, BAJA)
    for i in range(9): q = np.pi * .15 + i * np.pi * .085; kotak((-.02, c[1] + .097 * np.sin(q), c[2] + .097 * np.cos(q)), (.12, .010, .004), 90 - np.degrees(q) + 90, RANGKA, .001, 'motor')

# ---------- behind the wheel: disc, caliper, short mudguard on two struts, plate, turn signals ----------
def belakang():
    y, z = AB; cakram(AB, .076, .110, .076, .0045, 36); lempeng(bulat([(z - .070, y + .075), (z - .125, y + .060), (z - .140, y - .010), (z - .115, y - .050), (z - .078, y - .030)], .012), .080, .112, MESIN, .005, 'kaliper'); baut([(.113, y + .045, z - .108), (.113, y - .020, z - .108)], .007, KROM)
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (z + r_ * np.cos(a + b), y + r_ * np.sin(a + b)); lempeng(np.array([q(.026, -.5), q(.082, -.15), q(.082, .15), q(.026, .5)]), .030, .0725, PELEK, .002, 'dudukan_cakram')['roda'] = AB
    pipa([(-.06, y, z, .011), (.10, y, z, .011)], BAJA, 8, 'as'); putar((-.036, y, z), (-1, 0, 0), [(0, .046), (.012, .044), (.014, .026), (.018, .024), (.018, 1e-9)], PELEK, 20, 'naf')['roda'] = AB; putar((-.052, y, z), (-1, 0, 0), [(0, .021), (.004, .021), (.006, .015), (.018, .014), (.019, .008), (.015, .007), (.015, 1e-9)], KROM, 12, 'as'); [putar((-.047, y + .034 * np.sin(a), z + .034 * np.cos(a)), (-1, 0, 0), [(0, .0065), (.007, .006), (.007, 1e-9)], KROM, 6, 'baut').update(roda=AB) for a in np.arange(5) * 2 * np.pi / 5 + np.pi / 2]
    lempeng(bulat([(-.740, .395), (-.700, .350), (-.735, .270), (-.782, .272), (-.800, .335), (-.812, .378), (-.900, .428), (-.900, .458), (-.795, .422), (-.775, .432), (-.850, .488), (-.820, .500), (-.752, .452)], .008), .118, .132, ABU, .003, 'penyangga'); baut([(.133, .351, -.746), (.133, .289, -.775)], .008, KROM); lipat(dict(a=(.130, .458, -.900), b=(.130, .428, -.900), c=(.080, .432, -.925), d=(.080, .462, -.925), e=(.118, .428, -.895), f=(.118, .458, -.895)), ['a b c d', 'd c e f', 'a d f', 'b e c'], ABU, (.11, .444, -.906), b=.002, lapis=False, sisi=(1,), nama='penyangga')
    P = {k: np.array(v) for k, v in dict(a0=(0, .548, -.750), a=(.055, .535, -.755), a1=(.090, .490, -.775), b0=(0, .545, -.800), b=(.050, .530, -.808), b1=(.088, .478, -.835), c0=(0, .515, -.880), c=(.044, .508, -.880), c1=(.108, .478, -.885), c2=(.108, .425, -.890), d0=(0, .505, -.930), d=(.050, .498, -.930), d1=(.106, .474, -.925), d2=(.106, .418, -.925), e0=(0, .498, -.985), e=(.030, .494, -.985), e2=(.030, .474, -.985), e20=(0, .472, -.985), f=(.050, .440, -.935), f0=(0, .440, -.940)).items()}
    lipat(P, ['a0 a b b0', 'a a1 b1 b', 'b0 b c c0', 'b b1 c1 c', 'b1 c2 c1', 'c0 c d d0', 'c c1 d1 d', 'c1 c2 d2 d1', 'd0 d e e0', 'd e2 e', 'd d1 d2 f', 'd f e2', 'f f0 e20 e2'], PLASTIK, (0, .42, -.80), utuh=True, b=.003, tebal=.005, lembut=24, nama='spatbor_belakang'); kulit([[(x * k, .485 + h * k, -.984 - d) for x, h in ((-.024, 0), (-.018, .009), (.018, .009), (.024, 0), (.018, -.009), (-.018, -.009))] for k, d in ((1, 0), (1, .010), (.9, .013))], MERAH, 'mata_kucing')
    m = dict(a=(.050, .470, -.921), b=(.086, .393, -.951), c=(.038, .280, -.984), a0=(0, .472, -.922), c0=(0, .278, -.985)); lipat(m, ['a0 a b c c0'], PLASTIK, (0, .38, -.80), utuh=True, b=.003, tebal=.006, nama='pelat'); lipat({k: np.array(v) + [0, 0, .005] for k, v in m.items()}, ['a0 a b c c0'], KASAR, (0, .38, -1.2), utuh=True, b=.003, tebal=.002, lapis=False, nama='pelat')
    for s in (1, -1):
        pipa([(s * .100, .463, -.905, .009), (s * .125, .468, -.892, .008)], KASAR, 7, 'sein'); R = lambda k, d: [(s * (.156 + a * k), .470 + b * k, -.888 - d) for a, b in ((-.036, 0), (-.027, .015), (.027, .015), (.038, .003), (.034, -.006), (.024, -.015), (-.027, -.015))]; kulit([R(.7, -.022), R(1, -.014), R(1, .004), R(.92, .006)], PLASTIK, 'sein'); kulit([R(.86, .004), R(.84, .0085), R(.70, .010)], (.42, .44, .47, .12, .2), 'sein'); [kotak((s * (.138 + .012 * i), .470, -.8985), (.006, .012, .003), 0, (.62, .42, .16, .2, 0), .0008, 'sein') for i in range(4)]

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    L, im = M.aus(L) if '--polos' not in sys.argv else (L, Image.new('RGB', (8, 8), 'white'))
    if '--miring' in sys.argv: o = [(round(float(np.arctan((p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min())), 3), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:12])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_cervo', [L], im, size); print('p_cervo:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
