# Builds an Indonesian electric scooter of 2022 (jalan-desa/assets/models/p_foxr.glb and .jpg, key foxr) after the maker's own pictures and a seller's walkaround. Needs nothing outside the repository.
#
#   python -P tools/foxr.py  and then  python -P tools/cat_motor.py foxr
#
# Taken from p_ola.glb, the electric scooter of the game (CC BY 4.0, see CREDITS.md), and moved to their new places: grips and levers. All else is built here in metres
# (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, srgt.py, zx6r.py and wing.py. The corners come from seven photographs whose cameras were
# fitted together (scale from the 13 inch rims, axles at z = +-0.682); a() turns a pixel of the maker's side picture (enlarged to 2000 x 1200) and a distance from the middle into metres.
# No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as S1, wing as W
from cat_motor import Motor
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial.transform import Rotation
from xsr import out, pipa, putar, kurva, bulat, lempeng, kulit, kotak, baut, garis, arahkan, cakram, donor
from srgt import lipat, balok, RATA
from zx6r import jala
from wing import licin, NORMAL
from satria import derau, landai, _campur, NP, DASAR, PETAK
_isi = X._isi

AD, AB = np.array([.242, .682]), np.array([.243, -.682])  # axles: y, z
CAT = (.52, .010, .012, .36, .28)  # the paint: satin red. Nothing else has this pair of roughness and metalness
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = (.021, .021, .022, .50, 0), (.016, .016, .0165, .70, 0), (.012, .012, .013, .16, 0), (.013, .013, .014, .42, .2), (.024, .024, .026, .5, .4), (.012, .012, .012, .9, 0), (.019, .018, .018, .60, 0)
PELEK, ABU, ALU, BAJA, HITAM, KROM = (.014, .014, .015, .42, .1), (.045, .046, .049, .40, .35), (.42, .42, .43, .34, .78), (.27, .27, .28, .42, .75), (.004, .004, .004, .9, 0), (.56, .57, .59, .18, .86)
MERAH, AMBER, NYALA, KACA, LENSA, SUSU = (.50, .010, .007, .16, 0), (.72, .22, .015, .22, 0), (.90, .94, 1.0, .12, 0), (.020, .021, .024, .10, 0), (.13, .135, .145, .12, .2), (.62, .64, .67, .20, 0)
LED_M = (.88, .10, .05, .2, 0)

KAM = np.array([-2.251166266611237, .09357785562260758, 2.2638288246379985, .03148918701497619, .7940232691767883, 2.721707190056295, 7.753043301804178, 913.3925188659016, 388.78487715022624]); _R = Rotation.from_rotvec(KAM[:3]).as_matrix(); _E = -_R.T @ KAM[3:6]
def a(px, py, x): d = _R.T @ [(px - KAM[7]) / np.exp(KAM[6]), (py - KAM[8]) / np.exp(KAM[6]), 1]; return _E + d * (x - _E[0]) / d[0]
def titik(**k): return {n: a(*v) if v[0] > 50 else np.array(v, float) for n, v in k.items()}  # (pixel, pixel, x) or metres
def cermin(P, s): return {k: np.array(v) * [s, 1, 1] for k, v in P.items()}

def bangun():
    roda_depan(); roda_belakang(); muka(); lampu(); kaca(); kokpit(); stang(); dalam(); spatbor(); garpu(); lantai(); buntut(); ekor(); jok(); bawah(); lengan(); flap()

# ---------- wheels ----------
def ban(ax, R, RP, w, rw, nama):  # tyre, rim with a polished lip, black well
    y, z = ax; k = 52; H = R - RP; n = 14; BAN = X.BAN
    prof = [(-rw, RP + .001), (-rw - .005, RP + .007)] + [(-w * b, RP + H * c) for b, c in ((1.02, .42), (1, .66), (.93, .80))]; tap = [(b * w, RP + H * c) for b, c in ((-.93, .80), (-.74, .90), (-.4, .975), (0, 1), (.4, .975), (.74, .90), (.93, .80))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for q in [i * len(L) + j] for t in ([q, q + 1, q + len(L)], [q + 1, q + 1 + len(L), q + len(L)])])
    for s in (1, -1): arahkan(ling([(x * s, r) for x, r in prof], BAN), y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - c[0], b[1] - c[1]) for c, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for b in [o + q * m + j] for t in ([b, b + 1, b + m], [b + 1, b + 1 + m, b + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    for s in (1, -1): arahkan(ling([(s * rw, RP + .002), (s * (rw + .001), RP - .005), (s * (rw - .003), RP - .012)], KROM), y, z, 0)  # the polished lip
    arahkan(ling([(-rw + .003, RP - .012), (-rw + .010, RP - .020), (-rw + .016, RP - .026), (0, RP - .032), (rw - .016, RP - .026), (rw - .010, RP - .020), (rw - .003, RP - .012)], PELEK), y, z, -1)
def bilah(ax, P, b, c, mat, nama, x=0, muka_=None):  # a spoke along points (radius, degrees): half widths b, half depths c, a machined face on the left
    y, z = ax; Q = np.array([[0, y + r * np.sin(np.radians(q)), z + r * np.cos(np.radians(q))] for r, q in P]); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; R = []
    for p, t, bb, cc in zip(Q, d, b, c): u = np.cross(t, [1., 0, 0]); R.append([p + u * i * bb + np.array([x + j * cc, 0, 0]) for i, j in ((1, .5), (.8, 1), (-.8, 1), (-1, .5), (-1, -.5), (-.8, -1), (.8, -1), (1, -.5))])
    kulit(R, mat, nama)
    if muka_: jala([[r[1] * [1, 1, 1] + [.0006, 0, 0], r[2] + [.0006, 0, 0]] for r in R], muka_, nama, (1, 0, 0), cermin=False)
def roda_depan():
    i0 = len(out); ban(AD, .242, .180, .055, .043, 'roda_depan'); y, z = AD
    putar((-.045, y, z), (1, 0, 0), [(0, 1e-9), (0, .030), (.008, .036), (.030, .040), (.070, .040), (.082, .034), (.090, .030), (.090, 1e-9)], PELEK, 18, 'roda_depan'); putar((.043, y, z), (1, 0, 0), [(0, .029), (.012, .027), (.014, .020), (.014, 1e-9)], ALU, 18, 'roda_depan')
    for i in range(5):
        q = -90 + 72 * i; f = .012
        bilah(AD, [(.032, q + 16), (.075, q + 11), (.168, q + 13.5)], (.0125, .0110, .0092), (.026, .022, .020), PELEK, 'roda_depan', f, ALU)
        bilah(AD, [(.032, q - 16), (.085, q - 5), (.168, q - 2.8)], (.0105, .0075, .0062), (.026, .022, .020), PELEK, 'roda_depan', f, ALU)
        bilah(AD, [(.060, q - 13), (.100, q - 11.5), (.168, q - 8.6)], (.0060, .0070, .0058), (.025, .022, .020), PELEK, 'roda_depan', f, ALU)
        bilah(AD, [(.088, q - 14), (.122, q - 19), (.168, q - 22.5)], (.0060, .0082, .0092), (.021, .021, .020), PELEK, 'roda_depan', f, ALU)
    pipa([(.035, y + .150, z - .062, .0032), (.050, y + .143, z - .060, .0032)], KARET, 6, 'roda_depan')
    cakram(AD, -.060, .108, .081, .0042, 40); putar((-.052, y, z), (-1, 0, 0), [(0, .060), (.006, .058), (.009, .050), (.010, .040), (.010, 1e-9)], PELEK, 20, 'roda_depan')
    for i in range(5): t = i * 2 * np.pi / 5 + .3; c = np.array([-.060, y + .070 * np.sin(t), z + .070 * np.cos(t)]); kotak(c, (.006, .024, .030), 0, PELEK, .002, 'roda_depan'); putar(c - [.003, 0, 0], (-1, 0, 0), [(0, .006), (.004, .0055), (.004, 1e-9)], BAJA, 6, 'roda_depan')
    for p in out[i0:]: p['roda'] = AD
def roda_belakang():
    i0 = len(out); ban(AB, .243, .180, .065, .050, 'roda_belakang'); y, z = AB
    putar((-.052, y, z), (1, 0, 0), [(0, 1e-9), (0, .045), (-.006, .050), (-.006, .078), (.006, .100), (.020, .106), (.084, .106), (.098, .100), (.110, .078), (.110, .050), (.104, .045), (.104, 1e-9)], PELEK, 36, 'roda_belakang')  # the hub motor
    for s in (1, -1):
        for r in (.060, .086): putar((s * .054, y, z), (s, 0, 0), [(0, r + .003), (.0035, r + .002), (.0035, r - .002), (0, r - .003)], MESIN, 30, 'roda_belakang')
    for i in range(12):
        q = 30 * i + 6; bilah(AB, [(.096, q), (.156, q)], (.0165, .0215), (.026, .024), PELEK, 'roda_belakang')
        for s in (1, -1): t = np.radians(q + 15); putar((s * .0405, y + .1420 * np.sin(t), z + .1420 * np.cos(t)), (s, 0, 0), [(0, .0042), (.0025, .0038), (.0025, 1e-9)], ALU, 6, 'roda_belakang')
    cakram(AB, -.062, .095, .070, .0042, 36); putar((-.056, y, z), (-1, 0, 0), [(0, .072), (.010, .070), (.012, .045), (.022, .040), (.022, 1e-9)], RANGKA, 20, 'roda_belakang')
    for p in out[i0:]: p['roda'] = AB

# ---------- front bodywork ----------
A1 = titik(n1=(.212, .960, .275), U1=(.160, .957, .382), U2=(.135, .926, .497), U3=(.104, .889, .585), U4=(.060, .863, .637), H0=(0, .852, .656), H1=(0, .797, .716), h3=(0, .729, .776), K1=(.180, .931, .378), K2=(.162, .889, .495), K3=(.149, .846, .568),
     h1=(.178, .827, .562), L1=(.152, .808, .614), L2=(.115, .776, .672), L3=(.076, .750, .722), L4=(.040, .735, .756), l1=(.174, .785, .573), l2=(.162, .734, .606), l3=(.139, .694, .643), l4=(.116, .667, .677), l5=(.075, .650, .716), h0=(0, .658, .747),
     G1=(.212, .899, .333), G2=(.211, .822, .420), G3=(.207, .765, .474), n2=(.203, .741, .490), r1=(.176, .710, .580), s2=(.099, .620, .716), n3=(.236, .769, .346), n3b=(.240, .738, .340), n3c=(.236, .712, .357), n4=(.222, .581, .457), n4b=(.216, .560, .454), g1=(.194, .455, .378), g2=(.192, .380, .318), g3=(.198, .356, .293), g4=(.212, .355, .196), g5=(.226, .366, .063), b2=(.222, .366, -.058),
     n5=(.172, .532, .552), n6=(.150, .620, .682), n7=(.200, .636, .568), n7b=(.198, .614, .556), n7c=(.190, .562, .549), e1=(.168, .473, .507), e2=(.155, .388, .447), e3=(.124, .306, .400), b1=(.090, .237, .388), b1b=(.102, .238, .362), b3=(.118, .257, .271), b4=(.150, .297, .155), b5=(.180, .331, .044))
A1.update(q0=np.array([0, .636, .768]), q1=np.array([.066, .620, .725]), q2=np.array([0, .628, .690]), q3=np.array([.075, .612, .672]), q4=np.array([.120, .606, .640]))
def muka():
    P = A1
    licin(P, ['H0 U4 L1 L2 H1', 'H1 L2 L3 L4 h3', 'U4 U3 K3 h1 L1', 'U3 U2 K2 K3', 'U2 U1 K1 K2', 'U1 n1 K1', 'K1 n1 G1 G2 K2', 'K2 G2 h1 K3', 'h1 G2 G3 l1', 'G3 n2 r1 l2 l1', 'l2 r1 l4 l3'], CAT, (0, .55, .2), utuh=True, tekuk='K1-K2-K3-h1', nama='kap', belakang=PLASTIK, lembut=55, R=1.1)
    P2 = {k: v + {'n2': np.array([.005, 0, 0]), 'r1': np.array([.007, -.002, 0]), 'l4': np.array([.006, -.003, .002])}.get(k, 0) for k, v in P.items()}  # the shield stands a step proud of the cowl
    licin(P2, ['n2 n3 n3b n3c n4 n7b n7 r1', 'r1 n7 n6 s2 l4', 'n4 n4b g1 e1 n5 n7c n7b', 'g1 g2 e2 e1', 'g2 g3 b1b b1 e3 e2', 'g3 g4 b4 b3 b1b', 'g4 g5 b5 b4', 'g5 b2 b5'], CAT, (0, .50, .1), nama='perisai', belakang=PLASTIK, alur='g3-b1b', lembut=55, R=.8)
    licin(P, ['h0 l5 l4 s2 q1 q0', 'q0 q1 q3 q2', 'q1 s2 q4 q3'], CAT, (0, .70, .6), utuh=True, tekuk='q0-q1-s2', nama='dagu', belakang=PLASTIK, R=1.5)
    # black edge that lines the opening and the shield
    for s in (1, -1):
        L = [P[k] for k in ('n1', 'G1', 'G2', 'G3', 'n2')]; pipa([(*(p * [s, 1, 1] + [-s * .008, -.004, -.006]), .0065) for p in L], KASAR, 5, 'tepi'); L = [P2[k] for k in ('n3', 'n3b', 'n3c', 'n4', 'n4b', 'g1', 'g2', 'g3')]; pipa([(*(p * [s, 1, 1] + [-s * .010, 0, -.007]), .0080) for p in L], KASAR, 5, 'tepi')
        for q in ((655, 857, .118), (688, 795, .190), (948, 770, .223)): p = a(*q) * [s, 1, 1]; putar(p - [s * .001, 0, 0], (s, 0, 0), [(0, .0062), (.0035, .0055), (.0035, 1e-9)], BAJA, 8, 'baut')
        # indicator: dark bowl, two milky light guides, a clear rim
        I = cermin(dict(n5=P['n5'], n6=P['n6'], n7=P['n7'], n7b=P['n7b'], n7c=P['n7c']), s); m = np.mean(list(I.values()), 0); D = {k: v + (m - v) * .10 + np.array([-s * .010, 0, -.008]) for k, v in I.items()}
        lipat({**{k: m + (v - m) * .985 for k, v in I.items()}, **{k + 'd': v for k, v in D.items()}, 'm': m - np.array([s * .022, 0, .020])}, ['n6 n7 n7d n6d', 'n7 n7b n7bd n7d', 'n7b n7c n7cd n7bd', 'n7c n5 n5d n7cd', 'n5 n6 n6d n5d'], LENSA, (s * .3, .60, .75), b=.0015, tebal=.002, sisi=(1,), lapis=False, nama='sein')
        lipat({**D, 'm': m - np.array([s * .016, 0, .014])}, ['n6 n7 m', 'n7 n7b m', 'n7b n7c m', 'n7c n5 m', 'n5 n6 m'], (.24, .25, .27, .14, .4), (0, .55, .4), b=.001, tebal=.002, sisi=(1,), lapis=False, nama='sein')
        g = lambda u, v: D['n6'] * u + D['n5'] * v + D['n7'] * (1 - u - v) + np.array([s * .004, 0, .006])
        for q in ([(.03, .06), (.02, .26), (.12, .42), (.03, .90), (.13, .84), (.34, .46), (.22, .08)], [(.29, .08), (.37, .30), (.44, .36), (.80, .09), (.72, .04)]): lipat({c: g(*w_) for c, w_ in zip('abcdefg', q)}, [' '.join('abcdefg'[:len(q)])], SUSU, (0, .55, .4), b=.0015, tebal=.004, sisi=(1,), lapis=False, nama='sein')

# ---------- headlamps: one block right across the nose; the clear sheet over it is KACA_ASLI in modif.js ----------
def tepi_lampu(u):  # upper and lower edge of the glass at share u of the way from the outer corner to the middle
    A = np.array([A1[k] for k in ('h1', 'L1', 'L2', 'L3', 'L4', 'h3')]); B = np.array([A1[k] for k in ('h1', 'l1', 'l2', 'l3', 'l4', 'l5', 'h0')]); r = []
    for L, t in ((A, (0, .20, .45, .70, .87, 1)), (B, (0, .10, .28, .45, .60, .80, 1))): r.append(np.array([np.interp(u, t, L[:, i]) for i in range(3)]))
    return r
def lampu():
    def q(u, v, d=0): A, B = tepi_lampu(u); p = A * (1 - v) + B * v; n = np.array([.50 * (1 - u), .30, .90 - .3 * (1 - u)]); return p + n / np.linalg.norm(n) * d
    U, Vv = np.linspace(0, 1, 15), np.linspace(0, 1, 7); dlm = lambda u, v: -.030 * min(1, 5 * min(u, 1) * 1.0) * min(1, 6 * v) * min(1, 6 * (1 - v))
    jala([[q(u, v, dlm(u, v)) for u in U] for v in Vv], (.060, .085, .105, .14, .45), 'mangkuk_lampu', (.3, .3, 1))
    def pita(P, b, d, mt, nama='led'):  # a strip along (u, v) points, half width b in v or u
        P = np.array(P, float); K = np.vstack([P[:1], P, P[-1:]]); R = []
        for i, p in enumerate(P):
            t = K[i + 2] - K[i]; t = t * [.27, .10]; t /= np.linalg.norm(t); n = np.array([-t[1] / .27, t[0] / .10]); R.append([q(*np.clip(p + n * b * w, .012, .988), d_) for w, d_ in ((-1, d - .006), (-.8, d), (.8, d), (1, d - .006))])
        jala(R, mt, nama, (.3, .3, 1))
    pita([(.10, .17), (.30, .14), (.50, .13), (.70, .13), (.82, .16), (.875, .27), (.885, .45), (.85, .68), (.78, .84), (.66, .88), (.52, .88), (.40, .87)], .0092, -.005, NYALA)
    pita([(.38, .89), (.28, .88), (.16, .80), (.08, .60)], .0050, -.008, (.40, .46, .52, .2, .3))
    pita([(.17, .36), (.34, .32), (.54, .32), (.70, .34), (.745, .46), (.71, .62)], .0034, -.012, (.30, .40, .46, .2, .3))
    for s in (1, -1):  # reflector and bulb, the divider in front of it
        c = q(.52, .60, -.024) * [s, 1, 1]; n = np.array([s * .36, .10, .93]); n /= np.linalg.norm(n); putar(c, n, [(.016, .024), (.010, .021), (.003, .012), (0, .006), (0, 1e-9)], KROM, 8, 'reflektor'); putar(c, n, [(0, .0065), (.010, .006), (.013, .003), (.013, 1e-9)], NYALA, 8, 'bohlam')
        c = q(.32, .54, -.024) * [s, 1, 1]; putar(c, n, [(.012, .017), (.006, .014), (.001, .008), (.001, 1e-9)], (.30, .36, .40, .15, .7), 8, 'reflektor')
        pipa([(*(q(.36, .22, -.010) * [s, 1, 1]), .0016), (*(q(.62, .74, -.012) * [s, 1, 1]), .0016)], KROM, 4, 'reflektor')
    jala([[q(u, v, -.004) for u in np.linspace(.90, 1, 4)] for v in np.linspace(.02, .98, 6)], KACA, 'lampu', (0, .2, 1))  # the black field between them
    for A in (0, 1): pipa([(*(tepi_lampu(u)[A] * [1, 1, 1] - [0, .001, .003]), .0028) for u in np.linspace(0, 1, 12)], KACA, 4, 'tepi_lampu'); pipa([(*(tepi_lampu(u)[A] * [-1, 1, 1] - [0, .001, .003]), .0028) for u in np.linspace(0, 1, 12)], KACA, 4, 'tepi_lampu')
    kotak((0, .70, .60), (.20, .10, .12), 0, HITAM, .02, 'rongga')

# ---------- tall smoked screen, black cowl under it ----------
LAYAR = [  # middle (y, z), edge (y, z), half width; from the foot to the top
    ((.846, .694), (.842, .678), .045), ((.880, .671), (.874, .632), .094), ((.918, .644), (.910, .590), .124), ((.964, .614), (.956, .537), .147), ((1.009, .585), (.998, .478), .150), ((1.050, .555), (1.032, .438), .146), ((1.088, .526), (1.064, .407), .143), ((1.125, .496), (1.098, .391), .150), ((1.159, .466), (1.126, .385), .151), ((1.186, .438), (1.160, .391), .124), ((1.206, .418), (1.188, .403), .070)]
def kaca():
    R, D = [], []
    for (y0, z0), (y1, z1), w in LAYAR: t = np.array([0, .18, .36, .52, .64, .70, .85, 1.]); p = np.column_stack([w * np.interp(t, [0, .70, 1], [0, .80, 1]), y0 + (y1 - y0) * np.interp(t, [0, .36, .70, 1], [0, .10, .42, 1]), z0 + (z1 - z0) * np.interp(t, [0, .36, .70, 1], [0, .08, .38, 1])]); R.append(p); D.append(p * [.985, 1, 1] - [0, .002, .0045])
    jala(R, KILAP, 'kaca', (0, .4, 1)); jala(D, (.010, .010, .011, .22, 0), 'kaca', (0, -.4, -1))
    e = [r[-1] for r in R] + [r for r in R[-1][::-1][1:]]; f = [r[-1] for r in D] + [r for r in D[-1][::-1][1:]]; jala([e, f], KILAP, 'kaca', (1, .3, 0)); jala([R[0], D[0]], KILAP, 'kaca', (0, -1, 0))
    P = titik(H0=(0, .848, .652), U4=(.062, .858, .633), U3=(.105, .884, .582), U2=(.136, .921, .495), U1=(.161, .952, .380), Un=(.196, .958, .300), f0=(0, .950, .575), f1=(.066, .945, .545), f2=(.108, .950, .490), f3=(.126, .967, .425), a0=(0, 1.092, .405), a1=(.060, 1.088, .400), a2=(.108, 1.060, .390), a3=(.122, 1.008, .384), a4=(.134, .972, .368), a5=(.150, .957, .310))
    lipat(P, ['H0 U4 f1 f0', 'U4 U3 f2 f1', 'U3 U2 f3 f2', 'U2 U1 a4 f3', 'U1 Un a5 a4', 'f0 f1 a1 a0', 'f1 f2 a2 a1', 'f2 f3 a3 a2', 'f3 a4 a3'], KILAP, (0, .80, .40), utuh=True, b=.003, nama='corong', belakang=KASAR)
    for s in (1, -1): pipa([(s * .10, .962, .520, .006), (s * .118, .972, .520, .006)], RANGKA, 6, 'dudukan_kaca'); putar(np.array([s * .147, .966, .345]), (0, 1, 0), [(0, .0055), (.003, .005), (.003, 1e-9)], RANGKA, 8, 'baut')
    kotak((0, .885, .640), (.06, .05, .05), 40, KILAP, .006, 'dudukan_kaca')

# ---------- instrument, inner cowl ----------
def kokpit():
    o = np.array([0, 1.000, .388]); n = np.array([0, .50, -.866]); v = np.array([0, .866, .50]); Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d  # x to the rider's right
    K = [(-.112, -.050), (-.100, -.004), (-.066, .040), (-.030, .052), (.030, .052), (.066, .040), (.100, -.004), (.112, -.050), (.100, -.058), (-.100, -.058)]
    ring = lambda k, d, g=0: [Q(x * k, (y + .003) * k - .003, d) for x, y in K]
    kulit([ring(.9, -.030), ring(1.06, -.012), ring(1.06, .002), ring(1.0, .005), ring(.97, .001), ring(.96, .0005)], KILAP, 'layar')
    def gores(P, F, mt, d): p = _isi('layar', [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    seg = lambda L, mt, d=.0030: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + b for b in q] for i in range(len(L)) for q in ((0, 1, 2), (0, 2, 3))], mt, d)
    gores([(-.044, .036), (-.047, .010), (-.034, -.016), (-.030, -.034), (.030, -.034), (.034, -.016), (.047, .010), (.044, .036)], [[0, i, i + 1] for i in range(1, 7)], (.012, .115, .30, .35, 0), .0022)  # blue liquid crystal field
    P_ = (.62, .82, .95, .5, 0); t = .0020
    def angka(x0, y0, w, h, S):  # seven segments
        G = dict(a=(0, h, w, h + t), b=(w, h / 2, w + t, h + t), c=(w, 0, w + t, h / 2), d=(0, 0, w, t), e=(-t, 0, 0, h / 2), f=(-t, h / 2, 0, h + t), g=(0, h / 2, w, h / 2 + t)); return [(x0 + p[0], y0 + p[1], x0 + p[2], y0 + p[3]) for p in (G[c] for c in S)]
    seg(angka(-.012, .006, .0095, .022, 'abcdef') + angka(.004, .006, .0095, .022, 'abcdef'), P_)
    seg([(.020, .007, .029, .009), (-.040, .024, -.023, .0252), (-.040, .030, -.023, .0312), (-.040, .024, -.0388, .0312), (-.0242, .024, -.023, .0312)] + [(-.0375 + .0033 * i, .0258, -.0353 + .0033 * i, .0294) for i in range(4)] + [(-.038, .014, -.034, .016), (-.032, .012, -.026, .0185), (-.030, -.006, .031, -.0052)] + [(-.022 + .0075 * i, -.017, -.0175 + .0075 * i, -.011) for i in range(2)] + [(.006 + .0052 * i, -.017, .0095 + .0052 * i, -.0105) for i in range(4)], P_)
    seg([(-.080, .006, -.071, .008), (-.080, .010, -.071, .012), (-.069, .005, -.066, .013)], (.06, .16, .95, .4, 0)); seg([(.058, -.018, .066, -.010)], (.08, .20, .95, .4, 0)); seg([(.0605, -.0155, .0635, -.0125)], (.7, .8, .95, .4, 0))
    seg([(-.092 + .009 * i, -.034, -.0865 + .009 * i, -.031) for i in range(4)] + [(.062 + .009 * i, -.034, .0675 + .009 * i, -.031) for i in range(4)], (.10, .10, .11, .5, 0), .0018)
    # black panels behind the dial and in the opening of the cowl, down to the pockets
    P = titik(a4=(.134, .968, .366), a5=(.150, .953, .308), n1=(.203, .950, .272), d0=(0, .950, .345), d1=(.108, .952, .345), G1=(.203, .895, .328), G2=(.202, .818, .414), n2=(.194, .741, .480), n3=(.226, .769, .340), p1=(.150, .915, .262), p2=(.150, .830, .262), p3=(.205, .770, .318), c0=(0, .925, .275), c1=(.085, .925, .268), c2=(.085, .838, .262), c3=(0, .838, .262), l1=(.140, .756, .262), l0=(0, .748, .250), k1=(.075, .748, .250))
    lipat(P, ['a4 a5 d1', 'a5 n1 G1 p1', 'a5 p1 c1 d1', 'd0 d1 c1 c0', 'p1 G1 G2 p2', 'G2 n2 n3 p3 p2', 'c1 p1 p2 c2', 'c0 c1 c2 c3'], PLASTIK, (0, .80, .55), utuh=True, b=.0035, nama='pelapis')
    # glove pockets: a dark hollow under a lip on both sides of the column
    for s in (1, -1):
        lipat(cermin(titik(a=(.085, .838, .264), b=(.150, .830, .264), c=(.205, .770, .320), d=(.205, .765, .318), e=(.150, .770, .300), f=(.085, .775, .300)), s), ['a b e f', 'b c d e'], HITAM, (s * .1, .8, .5), b=.002, sisi=(1,), lapis=False, nama='laci'); lipat(cermin(titik(l1=(.146, .758, .258), l2=(.206, .752, .316), l3=(.226, .769, .340), k1=(.075, .750, .250), i1=(.075, .775, .305), i2=(.150, .772, .305), i3=(.212, .775, .345)), s), ['k1 l1 i2 i1', 'l1 l2 l3 i3 i2'], PLASTIK, (s * .1, .6, .4), b=.003, sisi=(1,), nama='laci')
    lipat(titik(a0=(0, .842, .264), a=(.088, .842, .264), b=(.088, .772, .302), b0=(0, .772, .302), c=(.088, .742, .252), c0=(0, .742, .252)), ['a0 a b b0', 'b0 b c c0'], KASAR, (0, .75, .5), utuh=True, b=.002, lapis=False, nama='laci')
    putar((-.118, .885, .262), (0, .15, -1), [(0, .027), (.004, .026), (.006, .023), (.006, .012), (.009, .011), (.009, 1e-9)], ALU, 20, 'kunci'); kotak((-.118, .886, .250), (.004, .017, .010), 0, KROM, .001, 'kunci'); [kotak((-.118 + .017 * np.sin(q), .885 + .017 * np.cos(q), .2545), (.003, .003, .002), 0, HITAM, .0005, 'kunci') for q in (.5, 1.3, 2.4, -.7)]
    # cover of the steering column with its hook, the icon plate left without words
    C = titik(t0=(0, 1.024, .292), t1=(.030, 1.021, .290), t2=(.047, 1.004, .284), u0=(0, .998, .206), u1=(.034, .994, .208), u2=(.050, .976, .216), w0=(0, .916, .216), w1=(.034, .914, .220), w2=(.046, .912, .232), b2=(.050, .950, .300), b1=(.046, .912, .300))
    licin(C, ['t0 t1 u1 u0', 't1 t2 u2 u1', 'u0 u1 w1 w0', 'u1 u2 w2 w1', 't2 b2 b1 w2 u2'], PLASTIK, (0, .95, .30), utuh=True, tekuk='u0-u1-u2 t1-u1-w1', nama='kepala', R=1.2)
    D = titik(w0=(0, .917, .226), w1=(.044, .914, .232), x0=(0, .840, .235), x1=(.047, .838, .240), y0=(0, .800, .254), y1=(.042, .800, .258), z1=(.055, .915, .300), z2=(.058, .838, .300)); lipat(D, ['w0 w1 x1 x0', 'x0 x1 y1 y0', 'w1 z1 z2 x1', 'x1 z2 y1'], PLASTIK, (0, .87, .32), utuh=True, b=.004, nama='kepala')
    lipat(titik(a=(.028, .905, .2262), b=(-.028, .905, .2262), c=(-.029, .876, .2295), d=(.029, .876, .2295)), ['a b c d'], (.035, .036, .040, .35, 0), (0, .88, .3), b=.001, tebal=.002, sisi=(1,), lapis=False, nama='pelat_ikon'); [kotak((x, y, .2262 + (.905 - y) * .11), (.013, .006, .002), 0, (.20, .21, .23, .5, 0), .0008, 'pelat_ikon') for x in (-.018, 0, .018) for y in (.898, .884)]
    pipa([(0, .855, .236, .009), (0, .850, .212, .008), (0, .862, .198, .0065), (0, .880, .196, .005)], KASAR, 7, 'gantungan')

# ---------- handlebar ----------
def stang():
    m = Motor('ola'); K = lambda *b: np.isin(m.komp, b) & m.ada
    for s, g, tu in ((1, 37, 55), (-1, 38, 54)):
        L = kurva([(s * .030, .965, .272), (s * .075, .968, .262), (s * .125, 1.005, .222), (s * .172, 1.048, .172), (s * .215, 1.054, .145)], 4); pipa([(*p, .0112) for p in L], KROM, 10, 'stang'); pipa([(s * .21, 1.054, .147, .0100), (s * .372, 1.037, .080, .0100)], KARET, 8, 'stang')
        d_ = np.array([s * .050, -.0205, -.186]); donor(m, K(g), d_, nama='gagang', mat=KARET); donor(m, K(tu), d_ + [0, .004, .006], nama='tuas', mat=RANGKA); e = np.array([s * .372, 1.0375, .0765]); putar(e, (s * .90, -.09, -.43), [(-.004, .0150), (.002, .0160), (.018, .0160), (.021, .0125), (.021, 1e-9)], KROM, 14, 'ujung_stang')
        # switch block, clamps, bolts
        c = np.array([s * .205, 1.056, .150]); u = np.array([s * .90, -.09, -.43]); u /= np.linalg.norm(u); w = np.array([0, .72, -.69]); w -= u * (w @ u); w /= np.linalg.norm(w); v = np.cross(u, w); v *= np.sign(v[1]); O = lambda p, q, d: c + u * p + v * q + w * d
        rg = lambda k, d: [O(p * k, q * k, d) for p, q in ((-.030, -.020), (-.020, -.028), (.022, -.028), (.034, -.018), (.034, .012), (.026, .024), (-.022, .026), (-.030, .016))]
        kulit([rg(.75, -.030), rg(1, -.018), rg(1, .012), rg(.92, .018)], PLASTIK, 'sakelar'); [kotak(O(p, q, .0185), (.015, .008, .005), 45, mt, .0012, 'sakelar') for p, q, mt in ((-.014, .012, KASAR), (.010, .013, KASAR), (-.012, -.001, ABU), (.012, -.002, KASAR), (.000, -.015, KASAR))]; kotak(O(.014, .013, .0215), (.007, .002, .001), 45, SUSU, .0003, 'sakelar')
        kotak(O(-.044, 0, -.002), (.020, .034, .030), 20, RANGKA, .004, 'sakelar'); [putar(O(-.044, q, .013), w, [(0, .005), (.004, .0045), (.004, 1e-9)], BAJA, 6, 'baut') for q in (-.010, .010)]
        # brake cylinder with its box
        lipat({k: np.array([s * x_, y, z]) for k, x_, y, z in (('a', .128, 1.111, .236), ('b', .188, 1.110, .212), ('c', .176, 1.110, .170), ('d', .116, 1.111, .194), ('e', .130, 1.072, .234), ('f', .186, 1.070, .212), ('g', .175, 1.070, .172), ('h', .119, 1.072, .194))}, ['a b c d', 'a e f b', 'b f g c', 'c g h d', 'd h e a'], RANGKA, (s * .152, 1.085, .204), b=.003, sisi=(1,), nama='minyak_rem')
        [putar(np.array([s * x_, 1.111, z]), (0, 1, 0), [(0, .0035), (.0015, .003), (.0015, 1e-9)], BAJA, 6, 'baut') for x_, z in ((.140, .206), (.166, .198))]; pipa([(s * .190, 1.064, .190, .0095), (s * .118, 1.062, .222, .0095)], RANGKA, 8, 'minyak_rem'); pipa([(s * .118, 1.062, .222, .0075), (s * .102, 1.060, .229, .0075)], KROM, 8, 'baut')
        pipa([(*p, .0040) for p in kurva([(s * .102, 1.058, .229), (s * .088, 1.030, .262), (s * .070, .985, .300), (s * .055, .930, .330)], 4)], KARET, 5, 'selang'); pipa([(*p, .0034) for p in kurva([(s * .180, 1.032, .168), (s * .135, .998, .222), (s * .090, .968, .275), (s * .05, .93, .32)], 4)], KARET, 5, 'selang')
        # mirror: bent stem with rubber boots, six-cornered head
        putar((s * .226, 1.072, .172), (0, 1, 0), [(0, .0120), (.022, .0115), (.034, .0085), (.034, 1e-9)], KARET, 10, 'spion'); pipa([(*p, .0050) for p in kurva([(s * .226, 1.10, .172), (s * .227, 1.128, .170), (s * .246, 1.156, .162), (s * .272, 1.182, .150)], 4)], RANGKA, 7, 'spion'); pipa([(s * .262, 1.171, .155, .0070), (s * .284, 1.194, .145, .0110), (s * .296, 1.206, .140, .0125)], KARET, 9, 'spion')
        n = np.array([-s * .22, .02, -1.]); n /= np.linalg.norm(n); e = np.array([s * .775, .632, 0]); e -= n * (e @ n); e /= np.linalg.norm(e); f = np.cross(n, e); f *= np.sign(f[1]); c = np.array([s * .352, 1.250, .120]); G = np.array([(-.074, .012), (-.058, .036), (.010, .046), (.066, .030), (.084, -.004), (.050, -.040), (-.020, -.042), (-.066, -.016)])
        ot = lambda k, d, g=(0, 0): [c + e * (p * k + g[0]) + f * (q * k + g[1]) + n * d for p, q in G]; kulit([ot(.16, -.040, (-.02, .004)), ot(.62, -.030, (-.008, .002)), ot(.95, -.010), ot(1, -.002), ot(.985, .003)], PLASTIK, 'spion'); kulit([ot(.90, .0005), ot(.89, .0040)], (.5, .55, .6, .05, 1), 'cermin')
    pipa([(-.05, .966, .268, .0135), (.05, .966, .268, .0135)], RANGKA, 9, 'stang'); pipa([(0, .93, .315, .026), (0, .56, .505, .026)], RANGKA, 10, 'kepala')

# ---------- inside of the leg shield ----------
def dalam():
    P = titik(n3=(.228, .765, .338), n3c=(.227, .712, .350), n4=(.212, .581, .448), n4b=(.207, .560, .446), g1=(.186, .456, .371), g2=(.184, .384, .312), g3=(.190, .366, .288), u1=(.140, .757, .262), u0=(.070, .748, .250), u00=(0, .748, .250), v1=(.105, .640, .312), v0=(0, .640, .305), w1=(.100, .530, .296), w0=(0, .530, .290), x1=(.100, .376, .247), x0=(0, .376, .247), y1=(.205, .752, .316))
    lipat(P, ['u00 u0 u1 v1 v0', 'v0 v1 w1 w0', 'w0 w1 x1 x0', 'n3 n3c v1 u1 y1', 'n3c n4 v1', 'n4 n4b w1 v1', 'n4b g1 w1', 'g1 g2 g3 x1 w1'], KASAR, (0, .55, .60), utuh=True, b=.005, nama='dinding')
    for s in (1, -1): kotak((s * .050, .60, .3035), (.010, .15, .006), -4, KASAR, .002, 'dinding'); [putar(a(*q) * [s, 1, 1] - np.array([s * .012, 0, .010]), (-s * .7, .1, -.7), [(0, .006), (.004, .005), (.004, 1e-9)], BAJA, 7, 'baut') for q in ((612, 448, .236), (640, 742, .195))]
    # wall behind the front wheel and the ceiling under the nose
    V = titik(b1=(.082, .234, .378), e3=(.115, .306, .388), e2=(.146, .388, .435), e1=(.158, .473, .494), n5=(.160, .532, .538), n7=(.185, .600, .545), b0=(0, .215, .330), d3=(0, .306, .352), d2=(0, .400, .390), d1=(0, .500, .440), d0=(0, .600, .490), q4=(.120, .610, .632), q3=(.075, .616, .665), q2=(0, .630, .680))
    lipat(V, ['b0 b1 e3 d3', 'd3 e3 e2 d2', 'd2 e2 e1 d1', 'd1 e1 n5 n7 d0', 'd0 n7 q4 q3 q2'], KASAR, (0, .45, .1), utuh=True, b=.004, nama='dinding_roda')
    kotak((0, .62, .40), (.26, .20, .10), 0, HITAM, .02, 'rongga')

# ---------- front mudguard ----------
def spatbor():
    def busur(q0, q1, n, rr, ww, dd, mat, nama, x0=0):  # angle from straight ahead, radius, half width, depth of the side
        R = []
        for q in np.linspace(q0, q1, n):
            t = np.radians(q); r, w, e = float(rr(q)), float(ww(q)), float(dd(q)); L = [(w * b, r - e * c) for b, c in zip((-1, -.98, -.80, -.42, 0, .42, .80, .98, 1), (1, .55, .16, .035, 0, .035, .16, .55, 1))]; R.append([(p, AD[0] + g * np.sin(t), AD[1] + g * np.cos(t)) for p, g in L + [(p * .95, g - .004) for p, g in reversed(L)]])
        kulit(R, mat, nama)
    busur(43, 111, 15, garis([(43, .257), (55, .262), (77, .270), (90, .281), (100, .297), (111, .312)]), garis([(43, .024), (47, .042), (54, .060), (65, .076), (80, .092), (95, .104), (111, .112)]), garis([(43, .010), (50, .024), (65, .048), (80, .072), (95, .090), (111, .100)]), CAT, 'spatbor_depan')
    busur(112, 158, 8, garis([(112, .275), (135, .268), (158, .264)]), garis([(112, .070), (150, .068), (158, .050)]), garis([(112, .045), (158, .03)]), CAT, 'spatbor_depan'); busur(156, 172, 4, garis([(156, .266), (172, .267)]), garis([(156, .055), (172, .048)]), garis([(156, .02), (172, .02)]), KASAR, 'spatbor_depan')
    P = titik(a=(300, 703, .124), b=(345, 672, .121), c=(408, 664, .122), d=(415, 690, .125), e=(396, 742, .127), f=(338, 814, .124), g=(328, 814, .123), h=(317, 790, .123), i=(326, 742, .125)); licin(P, ['a b c d e i', 'i e f g h'], CAT, (.06, .42, .65), nama='sayap_spatbor', R=.6, belakang=PLASTIK)
    for s in (1, -1):
        for q in ((387, 715, .129), (361, 752, .129)): p = a(*q) * [s, 1, 1]; putar(p, (s, 0, 0), [(0, .0125), (.003, .012), (.003, .0072), (.009, .0065), (.009, 1e-9)], RANGKA, 12, 'baut')
        lipat(cermin(titik(a=(302, 704, .1285), b=(360, 710, .1285), c=(345, 740, .1285), d=(318, 726, .1285)), s), ['a b c d'], RANGKA, (0, .4, .7), b=.0015, tebal=.004, sisi=(1,), nama='dudukan_pelat')
        pipa([(*p, .0052) for p in kurva([(s * .128, .432, .705), (s * .126, .444, .770), (s * .104, .455, .838), (s * .084, .478, .848), (s * .078, .560, .838)], 4)], RANGKA, 7, 'dudukan_pelat')  # the bar that carries the plate
    kotak((0, .560, .834), (.175, .020, .006), 18, RANGKA, .0015, 'dudukan_pelat')

def garpu():
    y, z = AD; d = np.array([0, .206, -.107]); d /= np.linalg.norm(d)
    for s in (1, -1):
        p = np.array([s * .082, y, z]); q = lambda t, r: (*(p + d * t), r); pipa([q(-.012, .017), q(.02, .021), q(.17, .0215), q(.205, .0225)], RANGKA, 12, 'garpu'); pipa([q(.200, .0255), q(.228, .0255), q(.236, .020)], KASAR, 12, 'garpu'); pipa([q(.23, .0150), q(.43, .0150)], KROM, 12, 'garpu')
        kotak(p + d * .004, (.034, .040, .046), 27, RANGKA, .006, 'garpu'); putar(p + [s * .017, 0, 0], (s, 0, 0), [(0, .013), (.003, .0125), (.003, .009), (.010, .008), (.010, 1e-9)], BAJA, 8, 'baut'); kotak(p + d * .40, (.052, .040, .055), 27, RANGKA, .006, 'garpu'); [putar(p + d * .40 + [0, .006 - .02 * i, .030], (0, 0, 1), [(0, .0062), (.005, .0055), (.005, 1e-9)], BAJA, 6, 'baut') for i in (0, 1)]
    pipa([(-.10, y, z, .009), (.10, y, z, .009)], BAJA, 8, 'as'); kotak((0, *(np.array([0, y, z]) + d * .40)[1:]), (.16, .034, .060), 27, RANGKA, .008, 'garpu')
    kotak((-.070, .262, .575), (.036, .088, .046), 20, MESIN, .007, 'kaliper'); kotak((-.066, .30, .598), (.020, .050, .030), 20, RANGKA, .004, 'kaliper'); baut([(-.089, .286, .582), (-.089, .236, .572)], .0065); baut([(-.088, .262, .610)], .006)  # caliper on the right, behind the leg
    pipa([(-.112, .395, .560, .0045), (-.112, .368, .566, .0045), (-.100, .340, .585, .0045)], ALU, 6, 'selang'); pipa([(*p, .0038) for p in kurva([(-.088, .305, .565), (-.105, .345, .525), (-.112, .430, .515), (-.085, .56, .49)], 4)], KARET, 5, 'selang')

# ---------- floor, foot rests of the passenger, side panels ----------
def lantai():
    F = titik(x0=(0, .376, .250), x1=(.100, .376, .250), g3=(.188, .374, .288), g4=(.204, .371, .196), g5=(.218, .373, .063), b2=(.215, .378, -.058), c1=(.126, .384, -.075), c0=(0, .384, -.050), c2=(.100, .380, .015))
    lipat(F, ['x0 x1 g3 g4 g5 b2 c1 c2 c0'], KASAR, (0, .2, .1), utuh=True, b=.003, nama='lantai')
    for s in (1, -1):  # ribs and the raised pattern
        for i in range(9): z = .235 - .031 * i; lipat(cermin(titik(a=(.035, .3790, z), b=(.180 + .002 * i, .3775, z + .010), c=(.180 + .002 * i, .3775, z + .001), d=(.035, .3790, z - .008)), s), ['a b c d'], KARET, (0, .2, .1), b=.001, tebal=.002, sisi=(1,), lapis=False, nama='karet_kaki')
        # hollow with the folded peg
        B = cermin(titik(t1=(.140, .428, -.082), f1=(.174, .480, -.234), f2=(.208, .520, -.344), f4=(.232, .550, -.380), gd=(.243, .496, -.348), ge=(.246, .452, -.285), gf=(.240, .410, -.200), b2=(.224, .368, -.058), c1=(.126, .384, -.070), m1=(.176, .452, -.250), m2=(.176, .424, -.170)), s)
        lipat(B, ['t1 f1 m1 m2 c1', 'f1 f2 f4 gd m1', 'm1 gd ge m2', 'm2 ge gf b2 c1'], PLASTIK, (0, .40, -.2), b=.003, sisi=(1,), nama='pijakan'); [lipat(cermin(titik(a=(.160 + .006 * i, .449 + .004 * i, -.170 - .020 * i), b=(.1665 + .006 * i, .466 + .004 * i, -.176 - .020 * i), c=(.1665 + .006 * i, .463 + .004 * i, -.184 - .020 * i), d=(.160 + .006 * i, .446 + .004 * i, -.178 - .020 * i)), s), ['a b c d'], KARET, (0, .4, -.2), b=.0008, tebal=.0015, sisi=(1,), lapis=False, nama='pijakan') for i in range(4)]
        balok([(.226, .408, -.128, .010, .014), (.234, .418, -.158, .013, .012), (.240, .430, -.190, .014, .010), (.246, .447, -.244, .010, .006)], ALU, 'injakan', (s,)); kotak((s * .218, .405, -.120), (.030, .034, .020), 0, BAJA, .003, 'injakan')
        # gloss arm: from the tail over the hollow down to the front
        G = cermin(titik(t5=(.250, .590, -.566), gb=(.246, .555, -.384), gd=(.249, .496, -.346), ge=(.251, .452, -.283), gf=(.245, .412, -.200), b2=(.227, .366, -.060), b5=(.185, .330, .044), b4=(.155, .297, .150), gh=(.150, .276, .200), gk=(.168, .315, -.040), gj=(.224, .358, -.192), gi=(.240, .442, -.402), ga=(.254, .508, -.496)), s)
        licin(G, ['t5 gb gi ga', 'gb gd ge gj gi', 'ge gf b2 gk gj', 'b2 b5 b4 gh gk'], KILAP, (0, .44, -.2), sisi=(1,), nama='lengan_bodi', tekuk='gb-gi', R=.7)
        N = cermin(titik(gj=(.219, .356, -.194), gk=(.163, .313, -.040), gh=(.145, .274, .200), b3=(.113, .256, .271), b1b=(.097, .237, .362), h1=(.050, .197, .362), h2=(.110, .196, .180), h3=(.130, .200, .080), h4=(.150, .186, -.060), h5=(.178, .246, -.090), h6=(.205, .322, -.206)), s)
        licin(N, ['gj gk h5 h6', 'gk gh h2 h3 h4 h5', 'gh b3 b1b h1 h2'], PLASTIK, (0, .35, 0), sisi=(1,), nama='panel_bawah', R=.8)

# ---------- tail ----------
def buntut():
    P = titik(t1=(.140, .431, -.086), t1a=(.150, .495, -.138), t1b=(.160, .566, -.202), t1c=(.163, .626, -.306), t1d=(.148, .668, -.330), T1=(.142, .694, -.445), T2=(.128, .722, -.600), T4=(.122, .751, -.800), t2=(.189, .733, -.793), R2=(.184, .682, -.437), R3=(.196, .710, -.565),
              M1=(.171, .512, -.188), M2=(.211, .592, -.386), M3=(.230, .632, -.558), M4=(.194, .690, -.757), f1=(.178, .486, -.234), f2=(.213, .524, -.346), f4=(.240, .555, -.382), t5=(.246, .590, -.564), t5b=(.198, .563, -.590), t6=(.186, .601, -.668), t3=(.181, .663, -.754))
    K = kurva([P[k] for k in ('t1', 't1a', 't1b', 't1c')], 3); P.update({f'z{i}': K[i] for i in (1, 2, 4, 5, 7, 8)})
    licin(P, ['t1c t1d T1 R2', 'R2 T1 T2 R3', 'R3 T2 T4 t2', 't1 z1 z2 t1a M1 f1', 't1a z4 z5 t1b M1', 't1b z7 z8 t1c R2 M2 M1', 'M2 R2 R3 M3', 'M3 R3 t2 M4', 'f1 M1 M2 f4 f2', 'f4 M2 M3 t5', 't5 M3 M4 t3', 't5 t3 t6 t5b'], CAT, (.05, .60, -.45), tekuk='t5-t3', nama='buntut', belakang=PLASTIK, R=.9, lembut=50)
    lipat(titik(T2=(.128, .720, -.600), T4=(.122, .749, -.798), a0=(0, .768, -.830), b0=(0, .752, -.600)), ['b0 T2 T4 a0'], CAT, (0, .6, -.6), utuh=True, b=.003, nama='tutup_buntut')
    for s in (1, -1): p = a(1254, 632, .243) * [s, 1, 1]; putar(p, (s, 0, 0), [(0, .006), (.003, .0055), (.003, 1e-9)], BAJA, 8, 'baut'); kotak((s * .152, .665, -.296), (.006, .026, .009), 0, RANGKA, .001, 'kait_jok')

def ekor():
    # lamp: a band of light right across, clear lenses under it, wrapped round the tail
    S = [(0, .741, .724, .694, .670, -.908), (.030, .741, .722, .693, .669, -.903), (.045, .744, .725, .692, .668, -.899), (.090, .7445, .726, .688, .665, -.884), (.130, .742, .725, .685, .664, -.862), (.160, .739, .722, .683, .663, -.832), (.186, .734, .718, .682, .663, -.782)]  # x, four heights, z of the upper edge
    zz = lambda y, z: z + (.745 - y) * .32; p_ = lambda x, v, d=0: np.array([x, np.interp(v, [0, 1], [np.interp(x, [q[0] for q in S], [q[k] for q in S]) for k in (2, 3)]), 0]) + [0, 0, zz(.70, np.interp(x, [q[0] for q in S], [q[-1] for q in S])) + d]
    for i, L_, mt, d in ((0, S, LED_M, -.002), (1, S[:3], KACA, .001), (1, S[2:], LENSA, .012), (2, S, KACA, 0)): jala([[(x, L[j], zz(L[j], z) + d) for x, *L, z in L_] for j in (i, i + 1)], mt, 'lampu_belakang', (0, .1, -1))
    jala([[(x * .97, L[0] + .001, z + q) for x, *L, z in S] for q in (0, .055)], KACA, 'lampu_belakang', (0, 1, 0))
    for s in (1, -1):
        for k in (0, 1, 2): pipa([(s * x, L[k], zz(L[k], z), (.0028, .0016, .0020)[k]) for x, *L, z in S], KACA, 4, 'lampu_belakang')
        for x, mt, R_ in ((.142, (.72, .34, .08, .2, .3), .0125), (.080, (.42, .16, .15, .2, .4), .0105), (.108, (.42, .16, .15, .2, .4), .0105)): c = p_(x, .5, .009) * [s, 1, 1]; n = (s * (x - .05) * 6, 0, -1); putar(c, n, [(.007, R_), (.003, R_ * .8), (.001, R_ * .4), (.001, 1e-9)], KROM, 10, 'sein_belakang'); putar(c, n, [(0, .0055), (.006, .005), (.008, .0025), (.008, 1e-9)], mt, 8, 'sein_belakang')
        pipa([(*(p_(.047, 0, -.001) * [s, 1, 1]), .002), (*(p_(.060, 1, -.001) * [s, 1, 1]), .002)], KACA, 4, 'lampu_belakang')
    # black tail end under it
    P = titik(c0=(0, .666, -.878), c1=(.090, .662, -.858), c2=(.150, .661, -.810), t3=(.180, .661, -.756), t6=(.184, .600, -.666), t5b=(.186, .562, -.590), d0=(0, .636, -.872), d1=(.085, .630, -.852), d2=(.140, .624, -.800), e0=(0, .590, -.812), e1=(.095, .586, -.795), e2=(.122, .560, -.640), e3=(0, .560, -.640))
    lipat(P, ['c0 c1 d1 d0', 'c1 c2 d2 d1', 'c2 t3 t6 d2', 'd0 d1 e1 e0', 'd1 d2 e1', 'd2 t6 t5b e2 e1', 'e0 e1 e2 e3'], PLASTIK, (0, .68, -.65), utuh=True, b=.004, nama='bawah_ekor')
    # grab rail: a red strap that rises beside the seat and closes behind it, black underneath
    O = [(.150, .690, -.462), (.166, .733, -.510), (.180, .770, -.562), (.172, .795, -.690), (.150, .818, -.800), (.118, .836, -.876), (.060, .848, -.912), (0, .852, -.922)]; B = [(.156, .672, -.474), (.176, .700, -.534), (.190, .742, -.592), (.180, .778, -.700), (.156, .803, -.806), (.122, .822, -.882), (.062, .835, -.920), (0, .839, -.930)]; D = [(.128, .690, -.462), (.140, .735, -.512), (.148, .776, -.566), (.138, .801, -.686), (.118, .824, -.784), (.090, .840, -.846), (.046, .851, -.876), (0, .855, -.884)]
    h = lambda L: kurva(L, 2); jala([h(D), h(O)], CAT, 'behel', (0, 1, 0)); jala([h(O), h(B)], CAT, 'behel', (.6, .1, -.8)); jala([h(D), [(x * .97, y - .030, z) for x, y, z in h(D)]], PLASTIK, 'behel', (-1, 0, .3)); U = [(x * .72, y - .034 - .02 * (i < 6), z + .060) for i, (x, y, z) in enumerate(h(B))]; jala([h(B), U], PLASTIK, 'behel', (0, -1, -.2)); jala([U, [(x * .62, .768 if z > -.70 else .776, max(z + .10, -.70)) for x, y, z in U]], KASAR, 'behel', (0, -1, 0))
    for s in (1, -1): kotak((s * .150, .676, -.452), (.020, .030, .040), 0, CAT, .004, 'behel')

# ---------- seat ----------
def jok():
    T = [(-.004, .690, .100, .640, .118, .604, .108), (-.028, .738, .112, .688, .136, .606, .118), (-.070, .772, .118, .716, .150, .617, .124), (-.130, .783, .118, .724, .157, .630, .130), (-.205, .774, .116, .720, .160, .646, .132), (-.280, .766, .112, .722, .160, .664, .134), (-.360, .776, .108, .734, .156, .680, .134), (-.430, .794, .104, .748, .150, .694, .134), (-.480, .815, .102, .764, .146, .705, .132), (-.560, .824, .098, .778, .140, .726, .128), (-.650, .835, .088, .793, .128, .756, .116), (-.715, .841, .068, .806, .102, .780, .090), (-.742, .820, .040, .806, .066, .792, .060)]
    R = []
    for z, y0, w0, y1, w1, y2, w2 in T: H = [(w2 * .96, y2), (w2, y2 + .006), (w1 * .985, y1 - .018), (w1, y1), (w0 + (w1 - w0) * .55, y1 + (y0 - y1) * .72), (w0 * .80, y0 - .004), (w0 * .40, y0)]; R.append([(x, y, z) for x, y in H] + [(0, y0 + .0005, z)] + [(-x, y, z) for x, y in reversed(H)])
    kulit([[(x * .55, .5 * (y + .645), .006) for x, y, z in R[0]]] + R + [[(x * .5, .806 + (y - .806) * .5, -.750) for x, y, z in R[-1]]], JOK, 'jok')
    for s in (1, -1): pipa([(s * (w0 + (w1 - w0) * .60), y1 + (y0 - y1) * .66 + .0015, z, .0016) for z, y0, w0, y1, w1, y2, w2 in T[1:-1]], (.045, .044, .044, .7, 0), 3, 'jahitan')
    lipat(titik(a=(.112, .608, -.030), b=(.124, .666, -.300), c=(.110, .742, -.620), a0=(0, .608, -.030), b0=(0, .666, -.300), c0=(0, .742, -.620)), ['a0 a b b0', 'b0 b c c0'], KASAR, (0, .9, -.3), utuh=True, b=.002, nama='alas_jok')
    # black body under the seat: a hump between the feet, side panels up to the red tail
    P = titik(a0=(0, .596, -.058), a1=(.092, .594, -.060), b0=(0, .520, -.045), b1=(.098, .515, -.050), c0=(0, .384, .012), c1=(.102, .383, .008), d1=(.112, .624, -.150), d2=(.120, .660, -.300), e1=(.137, .600, -.225), t1c=(.158, .628, -.300), t1d=(.140, .668, -.326), t1b=(.153, .566, -.198), t1a=(.143, .495, -.134), t1=(.133, .431, -.082), k1=(.122, .384, -.072), m1=(.118, .490, -.085))
    lipat(P, ['a0 a1 b1 b0', 'b0 b1 c1 c0', 'a1 d1 e1 m1 b1', 'd1 d2 t1d t1c e1', 'e1 t1c t1b', 'm1 e1 t1b t1a', 'b1 m1 k1 c1', 'm1 t1a t1 k1'], PLASTIK, (0, .55, -.30), utuh=True, b=.005, nama='badan')
    for s in (1, -1):  # the tread between the feet
        for i in range(8): y = .402 + .014 * i; z = -.002 - .43 * (y - .384); lipat(cermin(titik(a=(.1045, y, z - .004), b=(.1105, y + .006, z - .030), c=(.1105, y + .001, z - .030), d=(.1045, y - .005, z - .004)), s), ['a b c d'], KARET, (0, y, z), b=.0008, tebal=.0015, sisi=(1,), lapis=False, nama='badan')
    kotak((.0, .556, -.043), (.034, .034, .016), -10, KASAR, .003, 'stopkontak'); kotak((-.055, .545, -.045), (.020, .024, .002), -10, (.62, .42, .02, .5, 0), .0004, 'stopkontak'); kotak((0, .55, -.32), (.20, .13, .32), 0, HITAM, .02, 'rongga')

# ---------- battery floor, stands, swingarm, covers, shocks ----------
def bawah():
    P = titik(a=(.050, .196, .358), a0=(0, .196, .358), b=(.095, .176, .185), b0=(0, .176, .185), c=(.105, .168, -.060), c0=(0, .168, -.060), d=(.100, .196, -.300), d0=(0, .196, -.300), e=(.100, .355, -.300), e0=(0, .355, -.300), f=(.105, .300, .200), g=(.060, .250, .360), h=(.105, .355, -.05)); lipat(P, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'd0 d e e0', 'a g f b', 'b f h c', 'c h e d'], KASAR, (0, .27, -.05), utuh=True, b=.005, nama='baterai')
    for x in (-.066, -.022, .022, .066): kotak((x, .169, .02), (.010, .010, .40), 2, RANGKA, .002, 'baterai')
    for z in (.10, -.12): kotak((0, .167, z), (.20, .012, .024), 0, RANGKA, .003, 'baterai')
    for s in (1, -1): pipa([(s * .118, .232, .10, .013), (s * .125, .222, -.12, .013), (s * .125, .232, -.31, .013)], RANGKA, 8, 'rangka')
    pipa([(-.135, .215, -.215, .012), (.135, .215, -.215, .012)], RANGKA, 9, 'rangka'); [putar((s * .135, .215, -.215), (s, 0, 0), [(0, .014), (.006, .013), (.006, .007), (.010, 1e-9)], BAJA, 8, 'baut') for s in (1, -1)]
    # side stand, folded; centre stand, folded
    pipa([(.138, .245, .070, .011), (.150, .236, .030, .0100), (.158, .230, -.170, .0085)], RANGKA, 8, 'standar'); kotak((.162, .228, -.180), (.026, .010, .034), 0, RANGKA, .002, 'standar'); kotak((.128, .245, .075), (.03, .036, .036), 0, RANGKA, .004, 'standar'); putar((.146, .247, .070), (1, 0, 0), [(0, .010), (.006, .009), (.006, 1e-9)], BAJA, 6, 'baut')
    for s in (1, -1): pipa([(s * .075, .185, -.240, .011), (s * .085, .168, -.340, .011), (s * .105, .162, -.420, .010)], RANGKA, 7, 'standar_tengah')
    pipa([(-.10, .165, -.355, .009), (.10, .165, -.355, .009)], RANGKA, 7, 'standar_tengah')

def lengan():
    y, z = AB
    for s in (1, -1):
        balok([(.098, .250, -.250, .016, .026), (.102, .246, -.420, .014, .026), (.098, .244, -.640, .013, .024), (.096, .243, -.700, .013, .026)], RANGKA, 'lengan', (s,)); putar((s * .106, y, z), (s, 0, 0), [(0, .020), (.010, .018), (.010, .011), (.018, .010), (.018, 1e-9)], BAJA, 10, 'as')
        P = titik(a=(.176, .272, -.236), b=(.176, .246, -.236), c=(.182, .215, -.305), d=(.200, .194, -.522), e=(.212, .182, -.752), f=(.204, .352, -.672), g=(.196, .358, -.650), h=(.186, .355, -.405), i=(.180, .346, -.326), m=(.206, .262, -.512), n=(.208, .341, -.668), k=(.196, .300, -.300), o=(.150, .182, -.752), p=(.150, .352, -.672), q=(.140, .272, -.240), r=(.145, .345, -.330), j=(.140, .216, -.305))
        P['m2'] = P['m'] - [.010, 0, .006]; P['k'] = np.array([.190, .306, -.330])
        lipat(cermin(P, s), ['a k i', 'k m n f g h i', 'a b c k', 'c d m k', 'd e m', 'm2 e f n', 'm m2 n', 'm e m2', 'e o p f', 'i r q a', 'c j o e d', 'f p r i h g'], PLASTIK, (s * .13, .27, -.5), b=.0025, sisi=(1,), nama='penutup', lapis=False)
        for q in ((1270, 852, .197), (1445, 862, .204)): p = a(*q) * [s, 1, 1]; putar(p - [s * .004, 0, 0], (s, 0, 0), [(0, .0085), (.005, .008), (.005, .005), (.009, .0045), (.009, 1e-9)], BAJA, 8, 'baut')
        # shock absorber
        A_, B_ = np.array([s * .122, .560, -.655]), np.array([s * .132, .262, -.764]); d = (B_ - A_) / np.linalg.norm(B_ - A_); L = np.linalg.norm(B_ - A_); q = lambda t, r: (*(A_ + d * t), r); pipa([q(-.01, .016), q(.035, .016)], RANGKA, 10, 'peredam'); pipa([q(.02, .0135), q(L - .06, .0135)], RANGKA, 9, 'peredam'); pipa([q(.032, .027), q(.040, .027)], RANGKA, 12, 'peredam'); pipa([q(L - .062, .027), q(L - .052, .027)], RANGKA, 12, 'peredam'); pipa([q(L - .055, .015), q(L - .004, .015)], BAJA, 9, 'peredam')
        u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); n = 12 * 8; pipa([(*(A_ + d * (.040 + (L - .102) * i / n) + (u * np.cos(i * 2 * np.pi / 8) + v * np.sin(i * 2 * np.pi / 8)) * .0225), .0040) for i in range(n + 1)], KILAP, 4, 'pegas'); putar(B_ + [s * .010, 0, 0], (s, 0, 0), [(0, .014), (.004, .013), (.004, .009), (.011, .008), (.011, 1e-9)], BAJA, 8, 'baut')
        kotak((s * .112, .258, -.735), (.022, .050, .062), 20, RANGKA, .004, 'lengan')
    # rear caliper on the right, its hose; motor cable on the left
    kotak((-.074, .312, -.628), (.034, .052, .060), 35, MESIN, .007, 'kaliper'); baut([(-.092, .322, -.618), (-.092, .300, -.640)], .006); pipa([(*p, .0040) for p in kurva([(-.090, .335, -.640), (-.100, .372, -.620), (-.102, .368, -.560), (-.100, .34, -.42), (-.09, .33, -.29)], 4)], KARET, 5, 'selang'); pipa([(-.090, .330, -.642, .006), (-.096, .352, -.640, .006)], ALU, 6, 'selang')
    pipa([(*p, .0075) for p in kurva([(.095, .250, -.66), (.096, .300, -.60), (.090, .310, -.45), (.080, .32, -.30)], 4)], KARET, 6, 'selang'); pipa([(*p, .0055) for p in kurva([(.100, .390, -.292), (.108, .372, -.322), (.100, .350, -.352)], 3)], (.62, .12, .01, .5, 0), 6, 'selang')

# ---------- mudguards at the rear ----------
def flap():
    y, z = AB; R = []
    for q in np.linspace(172, 72, 13):  # inner mudguard round the wheel, angle from straight behind over the top
        t = np.radians(180 - q); r, w = .262, float(np.interp(q, [72, 100, 172], [.066, .078, .080])); L = [(w * b, r - .055 * c) for b, c in zip((-1, -.96, -.6, 0, .6, .96, 1), (1, .3, .05, 0, .05, .3, 1))]; R.append([(p, y + g * np.sin(t), z + g * np.cos(t)) for p, g in L + [(p * .95, g - .004) for p, g in reversed(L)]])
    kulit(R, KASAR, 'spatbor_belakang')
    # the long flap: a channel with a ridge, from under the tail down behind the wheel
    S = [(.590, -.800, .070, .030), (.545, -.868, .072, .045), (.490, -.893, .066, .055), (.420, -.908, .062, .060), (.340, -.935, .064, .066), (.300, -.962, .067, .056), (.262, -.998, .062, .034), (.240, -1.020, .050, .008)]; R = []
    for yy, zz, w, e in S: L = [(-w, e), (-w * .97, e * .30), (-w * .62, .004), (0, -.004), (w * .62, .004), (w * .97, e * .30), (w, e)]; R.append([(x, yy - q * .30, zz + q) for x, q in L] + [(x * .94, yy - q * .30 - .001, zz + q + .005) for x, q in reversed(L)])
    kulit(R, PLASTIK, 'flap')
    lipat(titik(a=(.135, .580, -.700), b=(.140, .545, -.770), c=(.085, .505, -.850), d=(.078, .560, -.860), e=(.090, .590, -.800)), ['a b c d e'], PLASTIK, (0, .55, -.6), b=.003, tebal=.008, nama='dudukan_flap')
    for s in (1, -1): c = a(1602, 592, .150) * [s, 1, 1]; putar(c - [s * .012, 0, 0], (s, 0, -.12), [(0, .029), (.008, .029), (.010, .027)], RANGKA, 20, 'mata_kucing'); putar(c - [s * .002, 0, 0], (s, 0, -.12), [(0, .0265), (.0025, .025), (.0032, 1e-9)], AMBER, 20, 'mata_kucing'); [lipat({k: c + np.array([s * .0020, np.sin(t + w_) * r, np.cos(t + w_) * r]) for k, r, w_ in (('a', .004, -.4), ('b', .024, -.05), ('c', .024, .05), ('d', .004, .4))}, ['a b c d'], (.90, .42, .06, .25, 0), (0, c[1], c[2]), b=.0004, tebal=.0006, sisi=(1,), lapis=False, nama='mata_kucing') for t in np.arange(6) * np.pi / 3]
    kotak((0, .572, -.872), (.070, .030, .016), 15, RANGKA, .003, 'mata_kucing'); kotak((0, .572, -.881), (.062, .023, .004), 15, MERAH, .001, 'mata_kucing'); kotak((0, .505, -.908), (.150, .030, .014), 22, RANGKA, .003, 'dudukan_pelat')

# ---------- light wear: a new bike that has seen a few dusty roads ----------
SKALA, ZP, YP = 438, -.945, .985  # pixels per metre and upper left corner (z, y) of the chart of the paint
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
    k = [NORMAL.get(tuple(q)) for q in np.round(L['V'] * 1e5).astype(int)]; i = [j for j, q in enumerate(k) if q is not None and q @ L['N'][j] > .75]; L['N'][i] = np.array([k[j] for j in i])
    if '--polos' not in sys.argv: L, im = aus(L)
    else: im = Image.new('RGB', (8, 8), 'white')
    if '--miring' in sys.argv:  # what touches the road first when the bike leans
        o = [(float((p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6)).min()), p['name']) for p in out if p['roda'] is None and not p['name'].startswith('roda')]; print(sorted(o)[:12])
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_foxr', [L], im, size); print('p_foxr:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
