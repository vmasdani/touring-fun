# Builds a small electric scooter made in Semarang (2021 on, the version with the long carrier and the steel discs) (jalan-desa/assets/models/p_volta.glb and .jpg) after the maker's own pictures.
# Needs nothing outside the repository.
#
#   python -P tools/volta.py  and then  python -P tools/cat_motor.py volta        (--miring: what touches the road first; --daftar: the triangles per part)
#
# Taken from the "X-ADV 2019" of joaobernardo31235 (CC BY 4.0, see CREDITS.md; tools/srgt_donor.npz) and moved to their new places: grips, switches and levers.
# All else is built here in metres (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, srgt.py, omo.py and wing.py. The corner points were solved from
# eight studio pictures and road photographs whose cameras were fitted together (axles at z = +-0.675, 90/90-12 tyres, errors of 1 to 5 pixels at 2 mm a pixel). No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, srgt as S1, omo as M, wing as W
from PIL import Image
from srgt import lipat as _lipat, balok, RATA
from wing import licin, NORMAL
from omo import PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, ABU, ALU, BAJA, HITAM, MERAH, AMBER, NYALA
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, baut, garis, cakram
_isi = X._isi

AD, AB = np.array([.2335, .675]), np.array([.2335, -.675])  # axles: y, z
CAT = (.315, .312, .302, .30, .24)  # the paint: metallic grey. Nothing else has this pair of roughness and metalness
PELEK = (.013, .013, .014, .34, .2); JOK = (.030, .030, .031, .70, 0); KROM = (.50, .51, .53, .18, .9); CAWAN = (.40, .41, .43, .15, .75); LENSA = (.20, .21, .22, .10, .35); TERANG = (.62, .64, .66, .14, .2)
MERAHC = (.40, .012, .010, .30, .25); LAMPU_B = (.34, .012, .008, .13, 0); PIJAK = (.030, .030, .031, .80, 0); BILAH = (.50, .51, .53, .30, .7)
PLASTIK = (.024, .024, .025, .60, 0)  # darker than the plastic of omo.py: in the shade of the leg shield that one turned light grey
S1.PELEK = PELEK; M.AD, M.AB, M.CAT, M.PELEK, M.SKALA, M.ZP, M.YP = AD, AB, CAT, PELEK, 438, -.90, 1.155  # the functions of omo.py read these: wear and the chart of the paint (pixels per metre, its upper left corner)

def lipat(P, L, *a, lembut=24, **k):  # as in srgt.py, but folds of less than `lembut` degrees are shaded as one curve (from tools/xmax.py)
    P = {q: np.array(v, float) for q, v in P.items()}; lama = set(RATA); _lipat(P, L, *a, **k); D = [q for q in RATA if q not in lama]
    if not D or not lembut: return
    T_ = np.array([v * [s, 1, 1] for v in P.values() for s in (1, -1)]); Q = np.array(D) / 1e5; i = np.linalg.norm(Q[:, None] - T_[None], axis=2).argmin(1); n = np.array([RATA[q] for q in D]); c = np.cos(np.radians(lembut))
    for j, q in enumerate(D): m = n[(i == i[j]) & (n @ n[j] > c)]; m = np.unique(m.round(5), axis=0).sum(0); RATA[q] = m / np.linalg.norm(m)
def tempel(P, mt, o, nama='tempel', t=.002, sisi=(1, -1), b=.0008): lipat({c: q for c, q in zip('abcdefgh', P)}, [' '.join('abcdefgh'[:len(P)])], mt, o, b=b, tebal=t, lapis=False, sisi=sisi, nama=nama)  # one thin face laid on a panel
def petak(A, B, C, D): A, B, C, D = (np.array(q, float) for q in (A, B, C, D)); return lambda u, v, n=0: (lambda p, m: p + m / np.linalg.norm(m) * n)((A * (1 - u) + B * u) * (1 - v) + (D * (1 - u) + C * u) * v, np.cross(B - A, D - A))  # a point on a four-cornered face, n metres off it
def dinding(a, b, c, d, g, mt, sisi=(1, -1), nama='mangkuk'):  # one face of a hollow, turned towards the point g in front of it
    for s in sisi:
        V = np.array([a, b, c, d], float) * [s, 1, 1]; n = np.cross(V[1] - V[0], V[2] - V[0]) + np.cross(V[2] - V[0], V[3] - V[0]); F = np.array([[0, 1, 2], [0, 2, 3]]); p = _isi(nama, V, F, mt); p['F'] = F if n @ (np.array(g) * [s, 1, 1] - V.mean(0)) > 0 else F[:, ::-1]

# corners of the body, half of it: solved from the pictures
T = dict(upT=(.187, .899, .336), e1=(.128, .870, .446), e2=(.117, .832, .528), e3=(.108, .800, .583), hlT=(.110, .775, .607), hlB=(.080, .646, .683), up3=(.201, .803, .407), um=(.190, .693, .553), sl=(.143, .681, .637), k1=(.121, .714, .650), k2=(.176, .775, .485),
         shTip=(.122, .610, .698), shTop=(.216, .704, .455), shF=(.222, .581, .462), sho=(.206, .416, .467), shLow=(.139, .242, .468), sh3=(.181, .414, .516), sh1=(.203, .583, .556), sh2=(.166, .592, .628),
         ks0=(.198, .402, .458), ks1=(.211, .354, .395), ksm=(.214, .362, .217), ks2=(.216, .390, .003), ks3=(.216, .428, -.197), ks4=(.206, .450, -.372), kl1=(.197, .272, .267), kl2=(.204, .318, -.002), kl3=(.207, .360, -.182), kr=(.198, .418, -.353),
         bn0=(0, .928, .410), bn1=(.137, .901, .291), sc1=(.059, .858, .438), sc0=(0, .815, .546), lip=(0, .863, .548), hlt0=(0, .744, .665), hlb0=(0, .619, .716), beak0=(0, .574, .709), bk1=(.108, .600, .693), bk2=(.050, .583, .708),
         frt=(.112, .450, -.084), up1=(.130, .522, -.140), up2=(.145, .576, -.185), up3s=(.152, .623, -.243), sd1=(.168, .648, -.318), sd2=(.152, .696, -.331), sd3=(.150, .742, -.453), sd4=(.112, .768, -.707), cr1=(.186, .540, -.188), cr2=(.213, .639, -.346), cr3=(.202, .712, -.561), cr4=(.116, .788, -.832),
         pk1=(.212, .494, -.178), pk=(.219, .534, -.287), pk3=(.213, .508, -.376), bc=(.193, .489, -.441), bc2=(.192, .560, -.531), bl1=(.183, .634, -.616), bl2=(.165, .660, -.671), bl3=(.138, .691, -.728), tip=(.070, .803, -.861), tip0=(0, .806, -.898), nk=(.080, .701, -.800), rk=(.088, .679, -.834), rl=(.088, .657, -.828), lb=(.150, .659, -.725),
         ut1=(.118, .632, -.759), ut2=(.112, .590, -.749), ut3=(.128, .534, -.685), ut4=(.150, .555, -.604), ut5=(.168, .511, -.502), trf=(.146, .451, -.079), tr1=(.152, .424, -.007), tr3=(.214, .445, -.190), tr4=(.202, .456, -.387),
         kn0=(0, .860, .271), kn1=(0, .745, .331), kn2=(0, .737, .318), kn3=(0, .633, .346), kn4=(0, .587, .369), kn5=(0, .367, .322), hs2=(.100, .637, .418), hs4=(.108, .372, .339), hs5=(.135, .370, .405), gb1=(.172, .796, .402), gb2=(.110, .744, .336))
T = {k: np.array(v) for k, v in T.items()}
def P_(nama_, **k): d = {q: T[q] for q in nama_.split()}; d.update({q: np.array(v, float) for q, v in k.items()}); return d
geser = lambda q, *d: T[q] + np.array(d)

def bangun():
    lama, S1.kulit = S1.kulit, lambda *a, **k: None  # the tyre and rim of srgt.py without its spokes
    S1.roda(AD, .2335, .155, .044, .034, 'roda_depan', 90); S1.roda(AB, .2335, .155, .046, .036, 'roda_belakang', 90); S1.kulit = lama
    roda_depan(); roda_belakang(); kap(); lampu(); sayap(); batok(); jam(); stang(); perisai(); lantai(); kotak_jok(); badan(); ekor(); jok(); behel(); depan(); lengan(); belakang()

# ---------- wheels: fourteen thin spokes in front, the motor in the hub behind ----------
def roda_depan():
    y, z = AD
    for i in range(14):
        a = i * 2 * np.pi / 14 + .1; q = lambda r: np.array([0, y + r * np.sin(a), z + r * np.cos(a)]); t = np.array([0, np.cos(a), -np.sin(a)])
        kulit([[q(r) + t * u * b + np.array([v * h, 0, 0]) for u, v in ((1, .5), (.3, 1), (-.3, 1), (-1, .5), (-1, -.5), (-.3, -1), (.3, -1), (1, -.5))] for r, b, h in ((.030, .0070, .024), (.085, .0050, .014), (.144, .0062, .016))], PELEK, 'roda_depan')['roda'] = AD
    for s in (1, -1): cakram(AD, s * .052, .110, .078, .004, 36); cincin_cakram(AD, s * .050, .030, .084, s); lubang(AD, .0545 if s > 0 else -.0565, s)
def cincin_cakram(ax, x, r0, r1, s):  # the carrier of a disc: a ring on five arms with its bolts
    for i in range(5): a = i * 2 * np.pi / 5 + .3; q = lambda r_, b: (ax[1] + r_ * np.cos(a + b), ax[0] + r_ * np.sin(a + b)); lempeng(np.array([q(r0 - .006, -.5), q(r1, -.16), q(r1, .16), q(r0 - .006, .5)]), s * .026, x, PELEK, .002, 'dudukan_cakram')['roda'] = ax; c = q(r1 - .008, 0); putar((x + s * .002, c[1], c[0]), (s, 0, 0), [(0, .0065), (.004, .0058), (.004, 1e-9)], KROM, 6, 'baut')['roda'] = ax
def lubang(ax, x, s):  # the holes of a disc: small dark faces
    P, F = [], []
    for i in range(30): a = i * np.pi / 15; r = (.086, .094, .102)[i % 3]; c = np.array([x, ax[0] + r * np.sin(a), ax[1] + r * np.cos(a)]); n = len(P); P += [c + [0, .0030 * np.sin(q * s), .0030 * np.cos(q * s)] for q in -np.arange(6) * np.pi / 3]; F += [[n, n + j, n + j + 1] for j in range(1, 5)]
    _isi('cakram', np.array(P), np.array(F), HITAM)['roda'] = ax
def roda_belakang():
    y, z = AB; H = (.018, .018, .019, .42, .3)
    putar((-.036, y, z), (1, 0, 0), [(0, 1e-9), (0, .060), (.003, .064), (.003, .100), (0, .106), (.002, .138), (.010, .147), (.062, .147), (.070, .138), (.072, .106), (.069, .100), (.069, .064), (.072, .060), (.072, 1e-9)], H, 40, 'roda_belakang')['roda'] = AB
    for s, x in ((1, .037), (-1, -.0375)):
        for i in range(16):  # bright cooling blades and the bolts of the cover
            a = (i + .5) * np.pi / 8; q = lambda r, b: np.array([s * x, y + r * np.sin(a + b), z + r * np.cos(a + b)])
            if s > 0 or i % 2: p = [q(.135, -.055), q(.135, .040), q(.090, .000), q(.090, -.022)]; tempel(p, BILAH, (0, y, z), 'bilah_motor', .003, (1,), .0008); [out[-1].update(roda=AB)]
            c = q(.141, .16); putar(c - [s * .003, 0, 0], (s, 0, 0), [(0, .0042), (.004, .0036), (.004, 1e-9)], KROM, 6, 'baut')['roda'] = AB
    cakram(AB, -.056, .110, .078, .004, 36); cincin_cakram(AB, -.054, .040, .084, -1); lubang(AB, -.0605, -1)

# ---------- front cowl: bonnet with its raised middle and the scoop below it, side panels, chin ----------
def kap():
    o = (0, .72, .35)
    licin(P_('upT e1 e2 e3 hlT hlB up3 um sl k1 k2 shTip'), ['upT up3 k2 e1', 'e1 k2 e2', 'e2 k2 k1 e3', 'e3 k1 hlT', 'hlT k1 hlB', 'k1 k2 um sl hlB', 'k2 up3 um', 'sl um shTip'], CAT, (0, .74, .40), nama='samping_muka', tekuk='', R=.7, h=.042)
    B = P_('bn0 bn1 sc1 sc0 lip hlt0 hlT e1 e2 e3', upT=geser('upT', -.004, 0, -.004)); B['m1'] = np.array([.050, .776, .610])
    for k in ('e1', 'e2', 'e3'): B[k] = B[k] + [-.0035, .001, .001]
    B['hlT'] = B['hlT'] + [-.003, .003, 0]; B['hlt0'] = B['hlt0'] + [0, .003, 0]; B['sc1b'] = B['sc1'] + [.003, -.012, .004]; B['bn1b'] = B['bn1'] + [.004, -.010, .010]
    licin(B, ['bn0 bn1 sc1 lip'], CAT, o, utuh=True, nama='kap_atas', R=.6, b=.003)
    licin(B, ['bn1b upT e1 sc1b', 'sc1b e1 e2', 'sc1b e2 e3 m1 sc0', 'sc0 m1 hlt0', 'm1 e3 hlT hlt0'], CAT, o, utuh=True, nama='kap', R=.8)
    G = dict(lip=B['lip'] - [0, .002, .003], sc1=B['sc1'] - [0, .002, .002], sc1b=B['sc1b'] - [0, .001, 0], sc0=B['sc0'], m=np.array([0, .824, .478]), bn1=B['bn1'] - [0, .002, 0], bn1b=B['bn1b'])  # the dark scoop
    dinding(G['lip'], G['sc1'], G['m'], G['m'], (0, .80, .9), HITAM, nama='corong'); dinding(G['sc0'], G['sc1b'], G['sc1'], G['m'], (0, .95, .6), HITAM, nama='corong'); dinding(B['bn1'], B['bn1b'], B['sc1b'], B['sc1'], (.3, .95, .45), KASAR, nama='corong')
    lipat(P_('up3 um shTop', a=geser('shTip', -.012, -.004, -.02), b=(.190, .690, .420)) | {'up3': geser('up3', -.012, 0, 0), 'um': geser('um', -.012, 0, 0), 'shTop': geser('shTop', -.010, -.004, 0)}, ['up3 um a b', 'up3 b shTop'], KASAR, (0, .70, .45), b=.002, tebal=.003, nama='lorong')
    # chin under the lamp with two position lamps
    D = P_('hlB sl shTip bk1 bk2 beak0 hlb0'); D['hlB'] = D['hlB'] + [0, -.002, .002]; D['hlb0'] = D['hlb0'] + [0, -.002, .002]; D['sl'] = D['sl'] + [.002, 0, .002]; D['shTip'] = D['shTip'] + [-.004, -.006, .003]
    lipat(D, ['hlb0 hlB bk2 beak0', 'hlB bk1 bk2', 'hlB sl shTip bk1'], KILAP, o, utuh=True, b=.003, tebal=.006, lembut=30, nama='dagu')
    f = petak(D['hlb0'] * .78 + D['hlB'] * .22, D['hlB'] * .72 + D['sl'] * .28, D['bk1'] * .92 + D['shTip'] * .08, D['bk2'] * .85 + D['beak0'] * .15)
    tempel([f(.16, .28, -.003), f(.93, .16, -.003), f(.84, .66, -.003), f(.30, .80, -.003)], LENSA, o, 'lampu_kecil', .004)
    for i in range(5): u = .24 + .125 * i; tempel([f(u, .36 - .02 * i, -.0045), f(u + .07, .34 - .02 * i, -.0045), f(u + .06, .62, -.0045), f(u + .015, .66, -.0045)], TERANG, o, 'lampu_kecil', .0015, b=.0004)
    # black throat behind the fork
    K = P_('shTip sh2 sh1 sh3 shLow bk1 bk2 beak0', a=(.140, .560, .54), b=(.140, .420, .44), c=(.115, .255, .425), a0=(0, .600, .52), b0=(0, .420, .42), c0=(0, .255, .415), d0=(0, .585, .640), d=(.10, .590, .620))
    for k in ('shTip', 'sh2', 'sh1', 'sh3', 'shLow'): K[k] = K[k] + [-.007, -.001, -.004]
    lipat(K, ['beak0 bk2 bk1 d d0', 'bk1 shTip sh2 d', 'd0 d a a0', 'd sh2 sh1 a', 'sh1 sh3 b a', 'sh3 shLow c b', 'a b b0 a0', 'b c c0 b0'], KASAR, (0, .30, 1.1), utuh=True, b=.002, tebal=.004, lembut=30, nama='lorong')

# ---------- headlamp: a bowl with one bulb behind a wide clear glass (the glass is KACA_ASLI in modif.js) ----------
def lampu():
    A = [T[k] * [s, 1, 1] for s, k in ((1, 'hlt0'), (1, 'hlT'), (1, 'hlB'), (1, 'hlb0'), (-1, 'hlB'), (-1, 'hlT'))]; g = (0, .72, 1.2); o = (0, .70, .5)
    R0 = []  # points along the rim, four to an edge
    for a, b in zip(A, A[1:] + A[:1]): R0 += [a * (1 - t) + b * t for t in (0, .25, .5, .75)]
    R0 = np.array(R0) - [0, 0, .003]; c = np.array([0, .695, .652]); R1 = c + (R0 - c) * [.96, .95, .95] + [0, 0, -.014]
    a = np.array([np.arctan2(p[1] - c[1], p[0]) for p in R1]); ling = lambda r, dz: np.array([[r * 1.12 * np.cos(t), c[1] + r * np.sin(t), c[2] + dz] for t in a])
    L = [R0, R1, R1 * .62 + ling(.066, -.030) * .38 - [0, 0, .016], ling(.044, -.056), ling(.017, -.068)]; mt = [KILAP, CAWAN, CAWAN, CAWAN]
    for (P, Q), m in zip(zip(L, L[1:]), mt):
        n = len(P); V = np.vstack([P, Q]); F = np.array([t for i in range(n) for t in ([i, (i + 1) % n, n + i], [(i + 1) % n, n + (i + 1) % n, n + i])]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p = _isi('mangkuk', V, F, m); p['F'] = F if (w * (np.array(g) - q.mean(1))).sum() > 0 else F[:, ::-1]
    putar(c + [0, 0, -.069], (0, 0, 1), [(0, .019), (.010, .017), (.012, .010), (.030, .0095), (.038, .006), (.040, 1e-9)], KROM, 14, 'bohlam'); putar(c + [0, 0, -.045], (0, 0, 1), [(0, .0100), (.018, .0100), (.026, .006), (.028, 1e-9)], NYALA, 12, 'bohlam')
    for s in (1, -1):  # ribs of the reflector and the bright corner pieces
        for i in range(4): x = .030 + .013 * i; kotak((s * x, .655 - .002 * i, c[2] - .030 + .004 * i), (.0022, .050 - .006 * i, .006), -14, TERANG, .0006, 'rusuk_lampu')
        q = petak(T['hlT'], T['hlt0'] * .35 + T['hlT'] * .65, T['hlB'] * .3 + T['hlb0'] * .1 + T['hlT'] * .6, T['hlB'] * .55 + T['hlT'] * .45); tempel([(q(u, v) + [0, 0, -.018]) * [s, 1, 1] for u, v in ((.12, .10), (.85, .14), (.55, .92), (.12, .95))], LENSA, o, 'rusuk_lampu', .003, (1,))

# ---------- leg shield wings and floor skirts ----------
def sayap():
    licin(P_('shTip um shTop shF sho shLow sh3 sh1 sh2'), ['shTip um shTop shF sh1 sh2', 'sh1 shF sho sh3', 'sh3 sho shLow'], CAT, (0, .55, .35), nama='sayap', R=.55, h=.040, tekuk='')
    licin(P_('ks0 ks1 ksm ks2 ks3 ks4 kl1 kl2 kl3 kr shLow sho', s0=geser('shLow', .004, .002, -.004), s1=geser('sho', .001, 0, -.004)), ['s1 ks0 ks1 kl1 s0', 'ks1 ksm ks2 kl2 kl1', 'ks2 ks3 kl3 kl2', 'ks3 ks4 kr kl3'], CAT, (0, .36, .1), nama='ambang', R=.8, h=.05, tekuk='')
    P = P_('kl1 kl2 kl3 kr', s0=geser('shLow', -.004, .001, -.006), a=(.112, .216, .400), b=(.112, .204, .115), c=(.112, .256, .063), d=(.112, .296, -.123), e=(.120, .400, -.330)); P.update({k + '0': P[k] * [0, 1, 1] for k in 'abcde'})
    lipat(P, ['s0 kl1 b a', 'kl1 kl2 c b', 'kl2 kl3 d c', 'kl3 kr e d', 'a b b0 a0', 'b c c0 b0', 'c d d0 c0', 'd e e0 d0'], KASAR, (0, .40, .1), utuh=True, b=.003, lembut=22, nama='perut')
    lempeng(bulat([(-.228, .345), (-.225, .222), (-.180, .206), (.060, .184), (.105, .186), (.110, .262), (.0, .310), (-.12, .345)], .008), -.105, .105, RANGKA, .006, 'kotak_baterai'); [kotak((s * .106, .240, z), (.004, .085, .010), 0, KASAR, .001, 'kotak_baterai') for s in (1, -1) for z in (-.17, -.09, -.01, .06)]

# ---------- handlebar cover: visor, turn signals, grille, the black rear half ----------
H = {k: np.array(v) for k, v in dict(h0=(0, 1.146, .347), hR=(.128, 1.111, .314), hS=(.215, 1.107, .276), hB=(.214, 1.056, .278), go=(.198, 1.041, .343), hb1=(.210, 1.008, .300), hb2=(.104, .976, .345), v0=(0, 1.014, .461), gr1=(.050, 1.028, .435), laB=(.069, .984, .434), laT=(.191, 1.074, .351), la2=(.128, 1.060, .398), laC=(.162, 1.002, .389), ch0=(0, .976, .454), ch1=(.040, .980, .448),
     n1=(.070, .938, .355), n0=(0, .948, .384), m1=(.068, .898, .345), m0=(0, .902, .372), r1=(.072, .940, .285), r2=(.070, .885, .290)).items()}
def batok():
    o = (0, 1.03, .30); P = dict(H)
    licin({k: P[k] for k in ('h0', 'hR', 'hS', 'hB', 'go', 'laT', 'la2', 'gr1', 'v0', 'hb1', 'laC', 'hb2', 'laB', 'ch1', 'ch0')}, ['h0 hR gr1 v0', 'hR la2 laB gr1', 'hR hS laT la2', 'hS hB go laT', 'laT go laC', 'go hb1 laC', 'laC hb1 hb2 laB', 'laB hb2 ch0 ch1'], CAT, o, utuh=True, nama='batok', tekuk='hR-gr1 hR-la2', R=.6, h=.030, tebal=.005)
    licin({k: P[k] for k in ('hb1', 'hb2', 'ch0', 'n0', 'n1', 'm0', 'm1', 'r1', 'r2')}, ['ch0 hb2 n1 n0', 'hb2 hb1 r1 n1', 'n0 n1 m1 m0', 'n1 r1 r2 m1'], CAT, (0, .98, .25), utuh=True, nama='leher', tekuk='', R=.5, h=.030, tebal=.004)
    # grille
    a = dict(v0=P['v0'], g1=P['gr1'], ch1=P['ch1'], ch0=P['ch0'], w=P['laB']); d = np.array([0, 0, -.020]); q = lambda k: a[k] + d
    dinding(a['v0'], a['g1'], q('g1'), q('v0'), (0, .90, .5), HITAM, nama='kisi'); dinding(a['g1'], a['w'], q('w'), q('g1'), (0, 1., .6), HITAM, nama='kisi'); dinding(a['ch0'], a['ch1'], q('ch1'), q('ch0'), (0, 1.1, .5), CAT, nama='kisi'); dinding(a['ch1'], a['w'], q('w'), q('ch1'), (0, 1.1, .5), CAT, nama='kisi'); dinding(q('v0'), q('g1'), q('w'), q('ch1'), (0, 1., 1.), HITAM, nama='kisi'); dinding(q('v0'), q('ch1'), q('ch0'), q('v0'), (0, 1., 1.), HITAM, nama='kisi')
    f = petak(a['v0'] * [0, 1, 1], a['g1'], a['w'] * .55 + a['ch1'] * .45, a['ch0'])
    for i in range(3): v = .22 + .26 * i; [pipa([(*(f(0, v) * [s, 1, 1] + [0, 0, -.006]), .0016), (*(f(.92, v) * [s, 1, 1] + [0, 0, -.006]), .0016)], PLASTIK, 4, 'kisi') for s in (1, -1)]
    for i in range(5): u = .1 + .2 * i; [pipa([(*(f(u, .05) * [s, 1, 1] + [0, 0, -.005]), .0014), (*(f(u + .06, .95) * [s, 1, 1] + [0, 0, -.005]), .0014)], PLASTIK, 4, 'kisi') for s in (1, -1)]
    # turn signals: a hollow behind the panel, a bright reflector, clear ribs, amber bulb
    K = ['laT', 'la2', 'laB', 'laC']; c = np.mean([P[k] for k in K], 0); g = c + [.10, .02, .30]; n = np.array([.55, .10, .83]); n /= np.linalg.norm(n); D = {k: P[k] * .90 + c * .10 - n * .016 for k in K}
    for x, y in zip(K, K[1:] + K[:1]): dinding(P[x], P[y], D[y], D[x], g, KILAP, nama='sein')
    dinding(D['laT'], D['la2'], D['laB'], D['laC'], g, CAWAN, nama='sein'); f = petak(D['laT'], D['la2'], D['laB'], D['laC']); mm = lambda L, mt, h: tempel([f(u, v) + n * h for u, v in L], mt, o, 'sein', .003, b=.0005)
    for i in range(5): v = .56 + .075 * i; mm([(.12, v), (.88, v), (.86, v + .045), (.14, v + .045)], TERANG, .005)
    for i in range(4): u = .14 + .20 * i; mm([(u, .16), (u + .13, .16), (u + .13, .48), (u, .48)], CAWAN, .005 + .001 * (i % 2))
    putar(f(.45, .34) + n * .004, n, [(0, .009), (.004, .008), (.008, .004), (.009, 1e-9)], (.62, .22, .03, .2, 0), 10, 'sein')

def dial(): return np.array([0, 1.148, .338]), np.array([0, 1.032, .190])  # top and lower end of the dial's plane
def jam():
    a, b = dial(); v = (a - b) / np.linalg.norm(a - b); l = np.linalg.norm(a - b); n = np.cross([1., 0, 0], v); n *= np.sign(n[1]); Q = lambda x, y, d=0: a + np.array([-x, 0, 0]) - v * y + n * d; o = np.array([0, .99, .36])
    # painted bezel round the dark glass, both six-cornered and deeper than wide
    L = l; B = dict(a0=Q(0, 0), a=Q(-.132, .052), b=Q(-.050, L * .915), b0=Q(0, L)); I = dict(i0=Q(0, .022, -.001), i=Q(-.077, .057, -.001), k=Q(-.036, L * .80, -.001), k0=Q(0, L * .865, -.001))
    lipat({**B, **I}, ['a0 a i i0', 'a b k i', 'b b0 k0 k'], CAT, o, utuh=True, b=.002, tebal=.005, lembut=20, nama='bingkai_jam')
    J = {k: v_ - n * .006 for k, v_ in I.items()}; o2 = o
    for x, y in (('i0', 'i'), ('i', 'k'), ('k', 'k0')): dinding(I[x], I[y], J[y], J[x], Q(0, L * .45, .1), CAT, nama='bingkai_jam')
    lipat({k: v_ + [np.sign(v_[0]) * .001, 0, 0] for k, v_ in J.items()}, ['i0 i k k0'], (.010, .011, .013, .16, 0), o2, utuh=True, b=.001, tebal=.003, nama='jam')
    def gores(P, F, mt, d=-.0050): p = _isi('jam', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    seg = lambda S, mt: gores([q for x0, y0, x1, y1 in S for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + a_ for a_ in q] for i in range(len(S)) for q in ((0, 1, 2), (0, 2, 3))], mt)
    HIJAU, JINGGA, PUTIH = (.05, .62, .36, .6, 0), (.75, .20, .13, .6, 0), (.62, .66, .66, .6, 0); t = .0024; y0 = .069
    def nol(x0, y, w, h, t): return [(x0, y, x0 + w, y + t), (x0, y + h - t, x0 + w, y + h), (x0, y + t * 1.3, x0 + t, y + h / 2 - t * .3), (x0 + w - t, y + t * 1.3, x0 + w, y + h / 2 - t * .3), (x0, y + h / 2 + t * .3, x0 + t, y + h - t * 1.3), (x0 + w - t, y + h / 2 + t * .3, x0 + w, y + h - t * 1.3)]
    seg(nol(-.009, y0 - .010, .012, .021, t) + nol(.007, y0 - .010, .012, .021, t), HIJAU)
    for s in (1, -1):  # arrows of dots
        for dx, dy in ((0, 0), (-.0045, .0055), (-.0045, -.0055), (-.009, .011), (-.009, -.011)): x, y = s * (.045 + dx), y0 + dy * .8; gores([(x + .0019 * np.cos(q), y + .0019 * np.sin(q)) for q in np.arange(8) * np.pi / 4], [[0, i, i + 1] for i in range(1, 7)], HIJAU)
    x, y = -.027, y0 + .021; seg([(x - .0065, y - .009, x - .0055, y + .009), (x + .0055, y - .009, x + .0065, y + .009), (x - .0065, y - .009, x + .0065, y - .008), (x - .0065, y + .008, x + .0065, y + .009), (x - .002, y - .0108, x + .002, y - .009)], JINGGA); seg([(x - .004, y - .006 + .0036 * i, x + .004, y - .0040 + .0036 * i) for i in range(4)], HIJAU)
    for i in range(5): seg(nol(-.002 + .0072 * i, y0 + .019, .0052, .0095, .0008), JINGGA)
    seg([(-.018, y0 - .010, -.0125, y0 - .0068)], JINGGA); seg([(.021, y0 + .0085, .027, y0 + .0100)], HIJAU)
    # the black rear half of the cover, open to the switches at both ends
    P = dict(a=B['a'], b=B['b'], b0=B['b0'], hR=H['hR'] + [0, -.004, -.006], hS=H['hS'] + [-.002, -.002, -.004], t1=(.196, 1.098, .232), t2=(.192, 1.026, .236), hb1=H['hb1'] + [-.003, 0, -.004], hB=H['hB'] + [-.004, -.004, -.004], d=(.098, .985, .230), n=(.068, .930, .232), n0=(0, .926, .224), m=(.066, .878, .264), m0=(0, .874, .257), r1=H['r1'] + [-.001, 0, -.002], r2=H['r2'] + [-.001, 0, -.002], c=(.110, 1.050, .222)); P = {k: np.array(q, float) for k, q in P.items()}
    P['b'] = P['b'] - n * .003; P['b0'] = P['b0'] - n * .003; P['a'] = P['a'] - n * .003
    licin(P, ['hR hS t1 a', 'a t1 c', 'a c b', 't1 t2 d c', 'c d b', 'd n n0 b0 b', 'n m m0 n0', 'd r1 r2 m n', 't2 hb1 r1 d'], PLASTIK, (0, 1.0, .33), utuh=True, nama='dasbor', R=.5, h=.034, tebal=.004)
    kotak((0, 1.055, .315), (.12, .04, .03), 40, HITAM, .01, 'rongga'); kotak((0, .92, .305), (.10, .09, .05), 10, HITAM, .01, 'rongga')

# ---------- handlebar, switches, mirrors ----------
def stang():
    d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'srgt_donor.npz')); V, F, K = d['V'].astype(float), d['F'].astype(int), d['K'].astype(int); k0 = d['k0']; warna = {105: ABU, 111: ABU, 315: KARET, 68: KARET, 55: RANGKA, 56: RANGKA, 36: PLASTIK, 52: PLASTIK}
    az, ay = np.radians(-7.), np.radians(-8.); G0, G1 = np.array([.247, 1.0465, .193]), np.array([.226, 1.052, .252])
    def pindah(P, s): q = (P - G0 * [s, 1, 1]) * [s, 1, 1]; q = np.column_stack([q[:, 0] * np.cos(az) - q[:, 1] * np.sin(az), q[:, 0] * np.sin(az) + q[:, 1] * np.cos(az), q[:, 2]]); q = np.column_stack([q[:, 0] * np.cos(ay) + q[:, 2] * np.sin(ay), q[:, 1], -q[:, 0] * np.sin(ay) + q[:, 2] * np.cos(ay)]); return (q + G1) * [s, 1, 1]
    for i, k in enumerate(k0):
        s_ = K == i; u, f = np.unique(F[s_], return_inverse=True); P = V[u]; s = np.sign(P[:, 0].mean()); P = np.column_stack([P[:, 0] - s * .079, P[:, 1] - .156, P[:, 2] - (.060 if s > 0 else .068)]); q = P.max(0) - P.min(0)
        if abs(P[:, 0]).mean() < .205 and P[:, 1].mean() > 1.05: continue  # the brake fluid cups lie under the cover here
        m = warna.get(int(k)) or (KARET if q[0] > .09 else MESIN if q.max() > .03 else KASAR if q.max() > .012 else BAJA); V_ = pindah(P, s); f = f.reshape(-1, 3); f = f[np.abs(V_[f].mean(1)[:, 0]) > .15]  # the inner ends of the levers would come through the dial
        if len(f): out.append(dict(name='kemudi', V=V_, F=f, mat=m, UV=np.tile(X.PUTIH, (len(u), 1)), roda=None))
    g = lambda s, x, y=1.0475, z=0: tuple(pindah(np.array([[s * x, y, .193 - (x - .247) * .45 + z]]), s)[0])
    for s in (1, -1):
        pipa([(s * .06, 1.045, .295, .0112), (*g(s, .235), .0112), (*g(s, .345), .0112)], RANGKA, 9, 'stang'); a, b = np.array(g(s, .334)), np.array(g(s, .372)); putar(a, b - a, [(0, .0165), (.004, .0172), (.024, .0172), (.030, .0150), (.0305, .0100), (.027, .0085), (.027, 1e-9)], ALU, 14, 'ujung_stang'); pipa([(*g(s, .247), .0165), (*g(s, .336), .0165)], KARET, 10, 'gagang')
        # mirrors: short upright, bent stem, a six-cornered head that points outwards and up
        pipa([(s * .190, 1.092, .262, .0135), (s * .190, 1.106, .262, .0115), (s * .190, 1.128, .262, .0085)], KARET, 10, 'spion'); selang([(s * .190, 1.120, .262), (s * .194, 1.136, .261), (s * .226, 1.166, .262), (s * .275, 1.205, .264)], .0056, RANGKA, 7, 3)
        c = np.array([s * .308, 1.236, .258]); m = np.array([-s * .16, .03, -1.]); m /= np.linalg.norm(m); e = np.array([s, 0, 0]) - m * s * m[0]; e /= np.linalg.norm(e); v = np.cross(m, e); v *= np.sign(v[1]); R = bulat([(.086, .040), (.080, .010), (.046, -.022), (-.012, -.050), (-.052, -.042), (-.082, -.016), (-.082, .010), (-.044, .036), (.050, .050)], .007, 2); O = lambda k, dn, g_=0: [c + e * (a_ * k + g_) + v * b_ * k + m * dn for a_, b_ in R]
        kulit([O(.34, -.034, -.010), O(.72, -.028, -.005), O(.94, -.013), O(1, -.002), O(.985, .003)], PLASTIK, 'spion'); kulit([O(.93, -.001), O(.925, .0042)], (.5, .55, .6, .05, 1), 'cermin')
        selang([(s * .175, 1.040, .285), (s * .120, .985, .300), (s * .060, .900, .310), (s * .040, .85, .33)], .0045, KARET, 5)
        kotak((s * .212, 1.021, .238), (.024, .030, .024), 10, PLASTIK, .003, 'sakelar'); kotak((s * .212, 1.016, .2245), (.012, .010, .008), 10, AMBER if s < 0 else (.30, .31, .32, .4, 0), .002, 'sakelar')
        kotak((s * .1955, 1.062, .230), (.036, .058, .014), 18, KASAR, .004, 'sakelar'); [kotak((s * .197, 1.076 - .022 * i, .2215 - .007 * i), (.022, .017, .006), 18, KILAP, .002, 'sakelar') for i in (0, 1)]

# ---------- the rider's side of the leg shield: open box, the hump with its fold, side walls ----------
def perisai():
    P = P_('up3 shTop shF sho kn2 kn3 kn4 kn5 hs2 hs4 hs5 gb1 gb2 ks0', upT=geser('upT', -.004, -.002, -.004), w0=(0, .716, .385), w1=(.095, .725, .398), w2=(.166, .770, .425), t0=(0, .892, .335), t2=(.150, .886, .330))
    for k in ('shTop', 'shF', 'sho', 'up3', 'gb1', 'ks0'): P[k] = P[k] - [.004, 0, .004]
    o = (0, .60, .60)
    lipat(P, [('t0 t2 w2 w1 w0', HITAM), ('t2 upT up3 gb1 w2', KASAR), ('w0 w1 gb2 kn2', HITAM), ('w1 w2 gb1 gb2', HITAM), 'kn2 gb2 hs2 kn3', 'kn3 hs2 kn4', 'gb2 gb1 up3 shTop hs2', 'kn4 hs2 hs4 kn5', 'hs2 shTop shF sho ks0 hs5 hs4'], PLASTIK, o, utuh=True, b=.0035, tebal=.004, lembut=16, nama='pelapis')
    lipat(dict(a0=(0, .862, .271), a=(.064, .855, .284), b0=(0, .742, .3165), b=(.080, .748, .342), t0=(0, .868, .350), t=(.064, .862, .360), d=(.092, .752, .410)), ['a0 a b b0', 'a t d b', 't0 t a a0'], KASAR, (0, .80, .40), utuh=True, b=.004, tebal=.004, lembut=16, nama='pelapis')  # the middle column with the ignition
    for s in (-1,): lipat({k: (v + [0, 0, -.004]) * [s, 1, 1] for k, v in dict(a=np.array([.022, .545, .3625]), b=np.array([.040, .545, .3685]), c=np.array([.040, .440, .3440]), d=np.array([.022, .440, .3380])).items()}, ['a b c d'], KASAR, o, b=.001, tebal=.002, lapis=False, sisi=(1,), nama='pelapis')
    putar((-.095, .842, .268), (0, .35, -1), [(-.05, .030), (0, .030), (.003, .026), (.003, .015), (.001, .013), (.001, 1e-9)], KASAR, 18, 'kunci'); putar((-.095, .8435, .2650), (0, .35, -1), [(0, .0145), (.005, .0140), (.006, .009), (.003, .008), (.003, 1e-9)], KROM, 16, 'kunci'); putar((-.062, .872, .264), (0, .35, -1), [(-.03, .019), (0, .019), (.003, .017), (.003, .012), (.005, .011), (.005, 1e-9)], (.55, .13, .03, .3, 0), 14, 'kunci')
    kotak((-.080, .840, .30), (.085, .11, .045), 18, KASAR, .012, 'kunci'); pipa([(0, .70, .42, .026), (0, .95, .30, .026)], RANGKA, 10, 'kepala')
    lipat({k: np.array(v) for k, v in dict(a=(.028, .7355, .305), b=(.028, .700, .3075), c=(.014, .688, .300), a0=(0, .7355, .303), b0=(0, .698, .306), c0=(0, .688, .298)).items()}, ['a0 a b b0'], KASAR, (0, .7, .5), utuh=True, b=.002, tebal=.004, nama='gantungan')
    pipa([(0, .715, .312, .005), (0, .712, .288, .005), (0, .722, .280, .004)], ABU, 6, 'gantungan')

# ---------- floor with its rubber ribs ----------
def lantai():
    P = P_('kn5 hs4 hs5 ks0 ks1 ksm ks2 ks3 frt tr1', b0=(0, .412, -.012), b1=(.120, .412, -.020)); P.update({k: P[k] - [.005, .001, 0] for k in ('ks0', 'ks1', 'ksm', 'ks2', 'ks3')}); P['m0'] = np.array([0, .372, .215]); P['m1'] = np.array([.13, .372, .215])
    lipat(P, ['kn5 hs4 hs5 m1 m0', 'hs5 ks0 ks1 ksm m1', 'm0 m1 b1 b0', 'm1 ksm ks2 tr1 b1', 'tr1 ks2 ks3'], PIJAK, (0, .20, .1), utuh=True, b=.002, tebal=.004, lembut=20, nama='lantai')
    for s in (1, -1):
        for i in range(15):
            z = .345 - .0235 * i; y = np.interp(z, (-.01, .003, .217, .395), (.4035, .3935, .3705, .3685)); x0, x1 = (.010, .185) if z < .31 else (.118, .185); K = np.linspace(x0, x1, 4)
            for a, b, w in zip(K, K[1:], (.006, -.006, .006)): kotak((s * (a + b) / 2, y + .001, z), (b - a - .010, .0032, .0125), 0, KARET, .0010, 'karet_kaki')

# ---------- black box under the seat ----------
def kotak_jok():
    P = P_('frt up1 up2 up3s sd1 sd2 tr1 trf', a0=(0, .660, -.108), a=(.104, .660, -.118), b0=(0, .566, -.078), b=(.112, .566, -.088), c0=(0, .477, -.052), c=(.118, .477, -.062), d0=(0, .405, -.012), d=(.122, .405, -.022)); P.update({k: P[k] - [.003, 0, 0] for k in ('frt', 'up1', 'up2', 'up3s', 'sd1', 'sd2')})
    lipat(P, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'a sd2 sd1 up3s b', 'b up3s up2 up1 c', 'c up1 frt trf tr1 d'], PLASTIK, (0, .55, -.35), utuh=True, b=.004, tebal=.004, lembut=20, nama='kotak_jok')
    f = petak((-.08, .470, -.055), (.08, .470, -.055), (.08, .412, -.020), (-.08, .412, -.020))
    for i in range(3):  # three black chevrons low on the front
        y = .490 - .024 * i; z = np.interp(y, (.405, .477, .566), (-.012, -.052, -.078)) + .004
        for s in (1, -1): balok([(0, y - .022, z + .010, .006, .004), (s * .062, y, z + .001, .006, .004)], KILAP, 'sirip', (1,))
    putar((0, .600, -.086), (0, .1, 1), [(0, .015), (.006, .015), (.008, .012), (.008, .009), (.004, .008), (.004, 1e-9)], KASAR, 14, 'kunci'); kotak((0, .588, -.077), (.030, .010, .010), 10, KASAR, .003, 'kunci')
    lipat(dict(p1=T['up1'], p2=T['up2'], p3=T['up3s'], p4=T['sd1'], p0=T['frt'], v1=(.146, .664, -.255), v2=(.138, .628, -.180), v3=(.128, .575, -.128), v4=(.121, .505, -.080), v5=(.121, .444, -.050)), ['p4 v1 v2 p3', 'p3 v2 v3 p2', 'p2 v3 v4 p1', 'p1 v4 v5 p0'], KILAP, (0, .55, -.35), b=.003, tebal=.008, lembut=30, nama='bilah')  # the gloss black blade along the panel
    kotak((0, .60, -.42), (.24, .14, .40), 0, HITAM, .02, 'rongga'); kotak((0, .47, -.27), (.24, .14, .30), 0, HITAM, .02, 'rongga'); kotak((0, .685, -.25), (.18, .06, .20), 0, KASAR, .01, 'alas_jok'); kotak((0, .72, -.55), (.17, .06, .26), -14, KASAR, .01, 'alas_jok')

# ---------- tail panels, the dark ledge under them ----------
def badan():
    o = (0, .55, -.40)
    licin(P_('frt up1 up2 up3s sd1 sd2 sd3 sd4 cr1 cr2 cr3 cr4 pk1 pk pk3 bc bc2 bl1 bl2 bl3 tip'), ['frt up1 up2 cr1', 'up2 up3s sd1 cr2 cr1', 'sd1 sd2 sd3 cr3 cr2', 'sd3 sd4 cr4 cr3', 'sd4 tip cr4', 'frt cr1 pk1', 'cr1 cr2 pk pk1', 'cr2 cr3 bc2 bc pk3 pk', 'cr3 cr4 bl3 bl2 bl1 bc2', 'cr4 tip bl3'], CAT, o, nama='badan', R=.75, h=.048, tekuk='cr1-cr2-cr3-cr4', pegas=6000)
    P = P_('trf pk1 pk pk3 bc tr1 tr3 tr4 ks3 ks4 ks2 kr', q=(.224, .486, -.200), q2=(.224, .492, -.300), bcb=(.188, .470, -.440)); P.update({k: P[k] - [.003, .001, 0] for k in ('ks2', 'ks3', 'ks4', 'kr')})
    for k in ('trf', 'pk1', 'pk', 'pk3', 'bc'): P[k] = P[k] + [.001, -.003, 0]
    licin(P, ['trf pk1 q tr3 tr1', 'pk1 pk q2 q', 'pk pk3 bc tr4 q2', 'q q2 tr4 tr3', 'tr1 tr3 ks3 ks2', 'tr3 tr4 ks4 ks3', 'bc bcb tr4', 'tr4 bcb kr ks4'], PLASTIK, (0, .47, -.22), nama='langkan', R=.5, h=.05, tekuk='pk1-q q-tr3 q2-tr4 q-q2'); baut([(.2045, .474, -.404), (.2125, .424, -.335)], .006, KROM); baut([(-.2045, .474, -.404), (-.2125, .424, -.335)], .006, KROM)
    lipat(P_('bl2 bl1 bc2 bc ut5 ut4 ut3 ut2 ut1 rl lb', ut10=(0, .625, -.772), ut20=(0, .585, -.762), rl0=(0, .650, -.850), ut30=(0, .534, -.690), ut40=(0, .560, -.610)), ['lb bl2 bl1 bc2 ut4 ut3 ut2 ut1', 'bc2 bc ut5 ut4', 'lb ut1 rl', 'rl ut1 ut10 rl0', 'ut1 ut2 ut20 ut10', 'ut2 ut3 ut30 ut20', 'ut3 ut4 ut40 ut30'], PLASTIK, (0, .66, -.62), utuh=True, b=.003, tebal=.004, lembut=20, nama='bawah_ekor')

# ---------- tail lamp between two clear side lenses, small deck above it ----------
def ekor():
    o = (0, .72, -.55); A = P_('tip tip0 nk rk rl lb bl2 bl3', nk0=(0, .698, -.822), rk0=(0, .676, -.858), rl0=(0, .652, -.852)); A['tip'] = A['tip'] + [0, -.004, -.002]; A['tip0'] = A['tip0'] + [0, -.004, 0]
    lipat(A, ['tip tip0 nk0 nk', 'nk nk0 rk0 rk', 'rk rk0 rl0 rl'], LAMPU_B, o, utuh=True, b=.002, tebal=.006, lembut=20, nama='lampu_belakang'); lipat(A, ['tip nk bl3', 'bl3 nk lb bl2', 'nk rk rl lb'], LENSA, o, b=.002, tebal=.006, lembut=12, nama='sein_belakang')
    f = petak(A['tip'] * .92 + A['tip0'] * .08, A['tip0'] * [0, 1, 1], A['nk0'], A['nk'])
    for i in range(6): v = .16 + .125 * i; [tempel([f(u0, v, -.0015) * [s, 1, 1], f(1, v, -.0015) * [s, 1, 1], f(1, v + .07, -.0015) * [s, 1, 1], f(u0 + .02, v + .07, -.0015) * [s, 1, 1]], (.55, .022, .014, .16, 0), o, 'lampu_belakang', .0015, (1,), .0004) for s in (1, -1) for u0 in (.20,)]
    f = petak(A['tip'] * .7 + A['bl3'] * .3, A['tip'] * .7 + A['nk'] * .3, A['nk'], A['bl3'] * .45 + A['lb'] * .55)
    for i in range(5): v = .22 + .15 * i; tempel([f(.14, v, -.0015), f(.86, v, -.0015), f(.86, v + .08, -.0015), f(.14, v + .08, -.0015)], TERANG, o, 'sein_belakang', .0015, b=.0004)
    f = petak(A['bl3'], A['nk'], A['rl'], A['lb']); tempel([f(.18, .42, -.0015), f(.86, .50, -.0015), f(.80, .74, -.0015), f(.24, .66, -.0015)], TERANG, o, 'sein_belakang', .0015, b=.0006)
    lipat(P_('sd4 tip tip0 sd3', a0=(0, .776, -.700), b0=(0, .742, -.45)), ['sd4 tip tip0 a0', 'sd3 sd4 a0 b0'], CAT, (0, .6, -.7), utuh=True, b=.002, tebal=.004, nama='dek')
    kotak((0, .610, -.774), (.064, .024, .008), 8, MERAH, .002, 'mata_kucing')

# ---------- seat ----------
def jok():
    C = [(-.040, .690), (-.060, .748), (-.108, .796), (-.200, .803), (-.300, .813), (-.380, .828), (-.456, .846), (-.540, .861), (-.620, .876), (-.685, .889), (-.712, .876), (-.722, .846)]
    S = [(.070, .690, -.042), (.078, .744, -.062), (.086, .786, -.108), (.100, .792, -.200), (.112, .801, -.300), (.116, .816, -.380), (.115, .834, -.456), (.110, .850, -.540), (.102, .865, -.620), (.090, .876, -.680), (.082, .864, -.706), (.080, .842, -.716)]
    G = [(.112, .682, -.048), (.118, .706, -.070), (.128, .722, -.118), (.140, .728, -.205), (.149, .738, -.300), (.151, .754, -.380), (.149, .774, -.456), (.144, .796, -.540), (.134, .818, -.620), (.118, .838, -.676), (.106, .842, -.698), (.100, .834, -.706)]
    B = [(.108, .664, -.044), (.122, .661, -.070), (.132, .658, -.120), (.142, .664, -.205), (.148, .679, -.300), (.149, .705, -.380), (.146, .738, -.456), (.141, .766, -.540), (.131, .794, -.620), (.116, .820, -.672), (.105, .829, -.692), (.099, .828, -.700)]
    baris = []
    for c, s, g, b in zip(C, S, G, B): k = np.array([0, c[1], c[0]]); s_ = np.array(s); h = k * .45 + s_ * .55; h[1] = c[1] * .80 + s[1] * .20 + .0015; L = [h * [-1, 1, 1], k, h, s_, np.array(g), np.array(b)]; K = kurva(L, 3)[3:]; baris.append(np.vstack([K, np.array(b) - [.022, .004, 0]]))
    R = np.array(baris); R = np.stack([kurva(R[:, j], 2) for j in range(R.shape[1])], 1); n, m = R.shape[:2]
    for s in (1, -1): V = (R * [s, 1, 1]).reshape(-1, 3); F = np.array([t for i in range(n - 1) for j in range(m - 1) for a in [i * m + j] for t in ([a, a + 1, a + m], [a + 1, a + m + 1, a + m])]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); p = _isi('jok', V, F, JOK); p['F'] = F if (w * (q.mean(1) - [0, .60, -.35])).sum() > 0 else F[:, ::-1]
    for U, sz in ((R[0], 1), (R[-1], -1)):  # closed ends
        V = np.array([[0, U[-1][1], U[0][2]]] + list(U)); N = len(V); V = np.vstack([V, V[1:] * [-1, 1, 1]]); F = np.array([[0, i, i + 1] for i in range(1, N - 1)] + [[0, N + i, N + i - 1] for i in range(1, N - 1)]); q = V[F]; w = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); _isi('jok', V, F, JOK)['F'] = F if w[:, 2].sum() * sz > 0 else F[:, ::-1]
    BENANG = (.090, .088, .085, .6, 0); i0 = 11
    for s in (1, -1): pipa([(*(R[i0, j] * [s, 1, 1] + [0, .0004, 0]), .0014) for j in range(0, m - 2)], BENANG, 3, 'jahitan'); pipa([(*(R[i, 9] * [s, 1, 1] + [0, .0004, 0]), .0014) for i in range(i0, n - 3)], BENANG, 3, 'jahitan')

# ---------- carrier: a flat blade on each side, joined behind the seat ----------
def behel():
    balok([(.196, .751, -.462, .006, .004), (.196, .764, -.500, .010, .012), (.191, .786, -.564, .012, .017), (.176, .806, -.667, .012, .021), (.140, .833, -.800, .012, .017), (.100, .845, -.930, .012, .011), (.080, .848, -.978, .012, .008)], PLASTIK, 'behel')
    for z, y, x, l in ((-.974, .849, .092, .016), (-.915, .8455, .106, .030)): lempeng([(z - l, y - .007), (z + l, y - .006), (z + l, y + .004), (z - l, y + .005)], -x, x, PLASTIK, .002, 'behel')  # the wide one carries the top box: main.js measures its height at z -.94
    for s in (1, -1): pipa([(s * .158, .738, -.566, .010), (s * .186, .778, -.566, .010)], RANGKA, 8, 'behel'); putar((s * .174, .736, -.571), (s, 0, 0), [(-.02, .011), (.010, .011), (.014, .008), (.014, 1e-9)], KROM, 10, 'baut'); pipa([(s * .115, .770, -.720, .009), (s * .150, .815, -.725, .009)], RANGKA, 7, 'behel')

# ---------- fork with its outer reservoirs, calipers, mudguard ----------
def depan():
    y, z = AD; K = np.array([.083, .207, .735]); u = np.array([0, .261, -.156]); u /= np.linalg.norm(u); v = np.array([0, .156, .261]); v /= np.linalg.norm(v)
    for s in (1, -1):
        q = lambda t, dx=0, dv=0: (K + u * t + v * dv + [dx, 0, 0]) * [s, 1, 1]; P = lambda *L, mt=KILAP, dx=0, dv=0, k=14, nama='garpu': pipa([(*q(t, dx, dv), r) for t, r in L], mt, k, nama)
        P((-.012, .016), (-.004, .019), (.105, .019), (.110, .021)); P((.066, .0195), (.100, .0195), mt=RANGKA); P((.110, .0215), (.142, .0215), mt=MERAHC); P((.142, .0170), (.168, .0170), mt=KASAR); P((.168, .0215), (.194, .0215), mt=MERAHC); P((.194, .0165), (.215, .0165), mt=KASAR); P((.024, .0205), (.050, .0212), (.056, .0170), mt=(.42, .43, .45, .32, .6)); P((.215, .021), (.222, .0235), (.255, .0235), (.262, .019), mt=MERAHC); P((.26, .0135), (.46, .0135), mt=KROM)
        for i in range(4): t = .262 + .012 * i; P((t, .017), (t + .006, .021), (t + .012, .017), mt=KARET, k=10)  # rubber gaiter
        putar(q(0, .020), (s, 0, 0), [(0, .014), (.010, .013), (.012, .008), (.018, .008), (.020, .015), (.026, .016), (.030, .013), (.031, .006), (.029, 1e-9)], MERAHC, 14, 'garpu')
        kotak(q(.030, 0, .022), (.028, .050, .040), 31, RANGKA, .005, 'garpu'); P((.050, .0155), (.054, .0165), (.120, .0165), (.124, .0145), mt=MERAHC, dx=.006, dv=.042); P((.030, .012), (.050, .0145), mt=RANGKA, dx=.006, dv=.042); putar(q(.034, .018, .042), (s, 0, 0), [(0, .008), (.008, .008), (.010, .005), (.010, 1e-9)], MERAHC, 10, 'garpu')
        lempeng(bulat([(z + .062, y - .040), (z + .040, y - .046), (z - .020, y - .026), (z - .030, y + .012), (z - .100, y + .058), (z - .112, y + .092), (z - .078, y + .098), (z + .012, y + .060), (z + .066, y + .010)], .010), s * .062, s * .078, RANGKA, .004, 'garpu')
        lempeng(bulat([(z - .070, y + .072), (z - .118, y + .092), (z - .150, y + .055), (z - .150, y - .012), (z - .108, y - .040), (z - .078, y - .022), (z - .084, y + .022)], .012), s * .040, s * .070, MESIN, .005, 'kaliper'); baut([(s * .080, y + .070, z - .092), (s * .080, y + .025, z - .030)], .007, KROM); baut([(s * .071, y + .050, z - .128), (s * .071, y - .012, z - .124)], .006, KROM)
        selang([(s * .062, y + .085, z - .125), (s * .085, y + .150, z - .150), (s * .088, y + .240, z - .165), (s * .060, y + .330, z - .200)], .0045, KARET, 5)
        putar((s * .078, y, z), (s, 0, 0), [(0, .013), (.007, .012), (.007, .008), (.012, .007), (.012, 1e-9)], KROM, 10, 'as')
    pipa([(-.085, y, z, .009), (.085, y, z, .009)], BAJA, 8, 'as'); kotak((0, .605, .500), (.20, .030, .060), 25, RANGKA, .006, 'segitiga')
    P = {k: np.array(v) for k, v in dict(a0=(0, .331, .906), a=(.044, .342, .896), a1=(.080, .372, .820), b0=(0, .434, .834), b=(.050, .443, .826), b1=(.102, .405, .754), c0=(0, .474, .728), c=(.046, .492, .722), c1=(.104, .440, .690), d0=(0, .478, .650), d=(.054, .500, .632), d1=(.088, .466, .620), e1=(.063, .424, .606), f1=(.063, .322, .664), g1=(.063, .286, .714), h1=(.063, .372, .755), u1=(.063, .440, .690)).items()}
    licin(P, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'a a1 b1 b', 'b b1 c1 c', 'c c1 d1 d'], CAT, (0, .30, .69), utuh=True, nama='spatbor_depan', R=.5, h=.032, tebal=.004, tekuk='c-b-a')
    lipat(P, ['u1 h1 g1 f1 e1'], CAT, (0, .35, .69), b=.002, tebal=.004, nama='spatbor_depan'); dinding(P['a1'], P['b1'], P['h1'], P['h1'], (.05, .1, .9), CAT, nama='spatbor_depan'); dinding(P['b1'], P['c1'], P['u1'], P['h1'], (.09, .1, .7), CAT, nama='spatbor_depan'); dinding(P['c1'], P['d1'], P['e1'], P['u1'], (.09, .1, .65), CAT, nama='spatbor_depan')
    baut([(s * .064, *p) for s in (1, -1) for p in ((.364, .671), (.322, .693))], .006, KROM)
    M.sabuk(AD, 20, 62, 6, garis([(20, .258), (62, .262)]), garis([(20, .040), (62, .056)]), garis([(20, .02), (62, .035)]), KASAR, 'spatbor_dalam')

# ---------- swing arm covers on both sides, shock absorbers, stand ----------
def lengan():
    y, z = AB; L = [(-.762, .263), (-.703, .313), (-.592, .327), (-.470, .325), (-.390, .358), (-.330, .322), (-.318, .262), (-.400, .240), (-.483, .229), (-.630, .200), (-.710, .208), (-.752, .232)]
    for s in (1, -1):
        lempeng(bulat(L, .022, 2), s * .118, s * .160, PLASTIK, .010, 'tutup_lengan'); lempeng(bulat([(a * .93 - .040, (b - .262) * .72 + .262) for a, b in L], .022, 2), s * .158, s * .174, PLASTIK, .012, 'tutup_lengan'); baut([(s * .172, .275, -.426), (s * .176, .273, -.574)], .008, KROM)
        kotak((s * .092, .262, -.50), (.030, .044, .40), 0, RANGKA, .006, 'lengan'); putar((s * .100, y, z), (s, 0, 0), [(-.05, .016), (.004, .016), (.004, .011), (.014, .010), (.014, 1e-9)], KROM, 10, 'as')
        A, B = np.array([s * .124, .515, -.508]), np.array([s * .126, .330, -.576]); d = B - A; l = np.linalg.norm(d); d /= l; e = np.cross(d, [1., 0, 0]); e /= np.linalg.norm(e); f = np.cross(d, e); p = lambda t, r=0, a=0: A + d * t + (e * np.cos(a) + f * np.sin(a)) * r
        n = 40; pipa([(*p(.050 + .110 * i / n, .021, i * 2 * np.pi / 7), .0042) for i in range(n + 1)], KILAP, 5, 'pegas'); pipa([(*p(-.010), .012), (*p(.004), .0215), (*p(.046), .0225), (*p(.050), .0255), (*p(.054), .0255)], ABU, 14, 'peredam'); pipa([(*p(.05), .0125), (*p(.17), .0125)], RANGKA, 9, 'peredam'); pipa([(*p(.158), .0255), (*p(.163), .0255), (*p(.166), .015), (*p(l), .013)], RANGKA, 14, 'peredam')
        balok([(s * .150, .420, -.440, .010, .010), (s * .165, .414, -.415, .012, .010), (s * .183, .398, -.375, .012, .009), (s * .192, .390, -.352, .012, .008)], ALU, 'step', (1,)); kotak((s * .140, .425, -.440), (.030, .036, .036), 0, RANGKA, .005, 'step')
    kotak((0, .330, -.33), (.17, .10, .17), 0, RANGKA, .010, 'lengan'); lempeng(bulat([(-.30, .42), (-.44, .50), (-.52, .52), (-.54, .49), (-.46, .44), (-.36, .36), (-.31, .34)], .012), -.112, .112, RANGKA, .005, 'rangka')
    # disc brake of the rear wheel
    lempeng(bulat([(z + .070, y + .060), (z + .122, y + .052), (z + .130, y - .004), (z + .100, y - .026), (z + .078, y + .008)], .010), -.046, -.082, MESIN, .005, 'kaliper'); baut([(-.083, y + .036, z + .106), (-.083, y + .002, z + .112)], .006, KROM)
    # both stands folded up
    for s in (1, -1): pipa([(s * .085, .222, -.250, .011), (s * .095, .200, -.300, .010), (s * .105, .172, -.430, .010), (s * .112, .162, -.470, .009)], RANGKA, 7, 'standar'); kotak((s * .112, .158, -.478), (.028, .012, .040), 0, RANGKA, .003, 'standar')
    pipa([(-.09, .222, -.250, .012), (.09, .222, -.250, .012)], RANGKA, 8, 'standar'); selang([(.120, .175, -.450), (.142, .180, -.470), (.150, .186, -.500)], .006, RANGKA, 6)
    kotak((.118, .238, .110), (.022, .040, .040), 0, RANGKA, .004, 'standar'); pipa([(.128, .238, .112, .010), (.136, .226, .0, .009), (.136, .216, -.160, .009)], RANGKA, 7, 'standar'); kotak((.140, .212, -.170), (.030, .009, .040), 0, RANGKA, .003, 'standar'); selang([(.134, .232, .0), (.150, .242, -.03), (.150, .236, -.07), (.137, .224, -.09)], .004, RANGKA, 5)

# ---------- behind the wheel: inner mudguard, long tail piece with the plate, round reflectors ----------
def belakang():
    M.sabuk(AB, 28, 118, 11, garis([(28, .258), (80, .262), (118, .262)]), garis([(28, .062), (70, .068), (118, .060)]), garis([(28, .03), (118, .025)]), KASAR, 'spatbor_dalam')
    P = {k: np.array(v) for k, v in dict(a0=(0, .585, -.758), a=(.086, .580, -.752), b0=(0, .540, -.838), b=(.030, .545, -.822), b1=(.094, .536, -.800), c1=(.100, .500, -.735), m0=(0, .440, -.922), m=(.026, .442, -.910), m1=(.086, .440, -.890), n1=(.088, .405, -.862), t0=(0, .318, -.997), t=(.022, .326, -.992), t1=(.052, .356, -.974), u1=(.054, .330, -.962)).items()}
    lipat(P, ['a0 a b1 b b0', 'a c1 b1', 'b0 b m m0', 'b b1 m1 m', 'b1 c1 n1 m1', 'm0 m t t0', 'm m1 t1 t', 'm1 n1 u1 t1', 't1 u1 t'], PLASTIK, (0, .40, -.70), utuh=True, b=.003, tebal=.005, lembut=14, nama='spatbor_belakang')
    kotak((0, .548, -.832), (.130, .012, .026), 0, RANGKA, .003, 'dudukan_pelat'); kotak((0, .500, -.862), (.060, .070, .006), -26, KASAR, .002, 'dudukan_pelat')
    for s in (1, -1): putar((s * .096, .540, -.766), (s, 0, 0), [(0, .028), (.010, .0285), (.013, .0265)], PLASTIK, 20, 'mata_kucing'); putar((s * .108, .540, -.766), (s, 0, 0), [(0, .0262), (.002, .0255), (.0035, .012), (.004, 1e-9)], (.62, .19, .02, .25, 0), 20, 'mata_kucing')

# ---------- together ----------
def simpan():
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)) if isinstance(p['mat'], tuple) else p['mat']; V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); assert np.isfinite(V).all(); Q = V[F]; F = F[np.linalg.norm(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]), axis=1) > 1e-10]; L = X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F))
    k = [RATA.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = np.array([j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .7]); N = L['N'][i] * .15 + np.array([k[j] for j in i]) * .85; L['N'][i] = N / np.linalg.norm(N, axis=1)[:, None]  # a face shades as one plane although its corners do not lie in one exactly
    k = [NORMAL.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = [j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .75]; L['N'][i] = np.array([k[j] for j in i])  # the curved panels
    L, im = M.aus(L) if '--polos' not in sys.argv else (L, Image.new('RGB', (8, 8), 'white'))
    if '--miring' in sys.argv: o = [(round(float(np.arctan((p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min())), 3), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:12])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_volta', [L], im, size); print('p_volta:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
