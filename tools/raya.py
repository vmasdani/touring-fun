# Builds an Indonesian electric scooter of 2022 (jalan-desa/assets/models/p_raya.glb and .jpg, key raya) after the maker's own pictures and photographs from shows. Needs nothing outside the repository.
#
#   python -P tools/raya.py  and then  python -P tools/cat_motor.py raya
#
# Every part is built here, none comes from a model: in metres
# (nose at +z, y = 0 at the road, +x the left side) with the building blocks of tools/xsr.py, srgt.py, zx6r.py and wing.py. The corners come from eight photographs whose cameras were
# fitted together (scale from the wheelbase of the data sheet, 1306 mm); a() turns a pixel of the maker's side picture (2200 x 1520) and a distance from the middle into metres.
# No maker's name is on the bike.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X, satria as S0, srgt as S1, wing as W
from PIL import Image, ImageDraw
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from xsr import out, pipa, putar, kurva, bulat, lempeng, kulit, kotak, baut, garis, arahkan, cakram
from srgt import lipat, balok, RATA
from zx6r import jala
from wing import licin, NORMAL
from satria import derau, landai, _campur, NP, DASAR, PETAK
_isi = X._isi

AD, AB = np.array([.241, .653]), np.array([.250, -.653])  # axles: y, z
CAT = (.011, .150, .52, .35, .30)  # the paint: satin blue. Nothing else has this pair of roughness and metalness
PLASTIK, KASAR, KILAP, RANGKA, MESIN, KARET, JOK = (.024, .024, .0255, .52, 0), (.017, .017, .018, .70, 0), (.012, .012, .013, .16, 0), (.013, .013, .014, .42, .2), (.030, .030, .032, .5, .4), (.012, .012, .012, .9, 0), (.019, .018, .018, .60, 0)
PELEK, ABU, ALU, BAJA, HITAM, KROM = (.014, .014, .015, .42, .1), (.045, .046, .049, .40, .35), (.42, .42, .43, .34, .78), (.27, .27, .28, .42, .75), (.004, .004, .004, .9, 0), (.56, .57, .59, .18, .86)
MERAH, AMBER, NYALA, KACA, LENSA, SUSU, PEGAS = (.50, .010, .007, .16, 0), (.72, .22, .015, .22, 0), (.90, .94, 1.0, .12, 0), (.020, .021, .024, .10, 0), (.13, .135, .145, .12, .2), (.62, .64, .67, .20, 0), (.42, .010, .012, .30, .1)

KAM = [4.55503, .87223, -.05706, -1.55889, -.05685, -.00585, 5022.56107, .01619, 1043.53802, 810.39923]
def _sumbu(): y, q, r = KAM[3:6]; d = np.array([np.sin(y) * np.cos(q), np.sin(q), np.cos(y) * np.cos(q)]); t = np.array([-d[2], 0, d[0]]); t /= np.linalg.norm(t); u = np.cross(t, d); return t * np.cos(r) + u * np.sin(r), u * np.cos(r) - t * np.sin(r), d
_T, _U, _D = _sumbu()
def a(px, py, x): r = _D + _T * (px - KAM[8]) / KAM[6] - _U * (py - KAM[9]) / KAM[6]; return np.array(KAM[:3]) + r * (x - KAM[0]) / r[0]
def titik(**k): return {n: a(*v) if v[0] > 50 else np.array(v, float) for n, v in k.items()}  # (pixel, pixel, x) or metres
def cermin(P, s): return {k: np.array(v) * [s, 1, 1] for k, v in P.items()}

def bangun():
    roda_depan(); roda_belakang(); muka(); lampu(); layar(); stang(); dalam(); spatbor(); garpu(); lantai(); badan(); buntut(); ekor(); jok(); bawah(); lengan(); flap()

# ---------- wheels ----------
def ban(ax, R, RP, w, rw, nama):  # tyre and black rim
    y, z = ax; k = 52; H = R - RP; n = 14; BAN = X.BAN
    prof = [(-rw, RP + .001), (-rw - .005, RP + .007)] + [(-w * b, RP + H * c) for b, c in ((1.02, .42), (1, .66), (.93, .80))]; tap = [(b * w, RP + H * c) for b, c in ((-.93, .80), (-.74, .90), (-.4, .975), (0, 1), (.4, .975), (.74, .90), (.93, .80))]
    ling = lambda L, m, uv=None: (lambda V, F: _isi(nama, V, F, m, uv))([[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L], [t for i in range(k) for j in range(len(L) - 1) for q in [i * len(L) + j] for t in ([q, q + 1, q + len(L)], [q + 1, q + 1 + len(L), q + len(L)])])
    for s in (1, -1): arahkan(ling([(x * s, r) for x, r in prof], BAN), y, z, 0)
    V, F, U = [], [], []; m = len(tap); per = 4; ku = n * per; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - c[0], b[1] - c[1]) for c, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / ku; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += [[.002 + .996 * q / per, .004 + .49 * c] for c in s_]
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for b in [o + q * m + j] for t in ([b, b + 1, b + m], [b + 1, b + 1 + m, b + m])]
    arahkan(_isi(nama, V, F, BAN, U), y, z, 1)
    arahkan(ling([(-rw, RP + .002), (-rw - .001, RP - .006), (-rw + .003, RP - .012), (-rw + .010, RP - .020), (-rw + .016, RP - .026), (0, RP - .032), (rw - .016, RP - .026), (rw - .010, RP - .020), (rw - .003, RP - .012), (rw + .001, RP - .006), (rw, RP + .002)], PELEK), y, z, -1)
def bilah(ax, P, b, c, mat, nama, x=0, muka_=None):  # a spoke along points (radius, degrees): half widths b, half depths c, a machined face on the left
    y, z = ax; Q = np.array([[0, y + r * np.sin(np.radians(q)), z + r * np.cos(np.radians(q))] for r, q in P]); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; R = []
    for p, t, bb, cc in zip(Q, d, b, c): u = np.cross(t, [1., 0, 0]); R.append([p + u * i * bb + np.array([x + j * cc, 0, 0]) for i, j in ((1, .5), (.8, 1), (-.8, 1), (-1, .5), (-1, -.5), (-.8, -1), (.8, -1), (1, -.5))])
    kulit(R, mat, nama)
    if muka_: jala([[r[1] * [1, 1, 1] + [.0006, 0, 0], r[2] + [.0006, 0, 0]] for r in R], muka_, nama, (1, 0, 0), cermin=False)
def roda_depan():
    i0 = len(out); ban(AD, .241, .178, .043, .034, 'roda_depan'); y, z = AD
    putar((-.046, y, z), (1, 0, 0), [(0, 1e-9), (0, .024), (.006, .030), (.024, .034), (.066, .034), (.080, .030), (.088, .024), (.088, 1e-9)], PELEK, 18, 'roda_depan')
    for i in range(5):
        q = -90 + 72 * i; [bilah(AD, [(.028, q + s * 24), (.080, q + s * 15.5), (.166, q + s * 13.5)], (.0110, .0074, .0066), (.024, .017, .0155), PELEK, 'roda_depan') for s in (1, -1)]; bilah(AD, [(.026, q), (.052, q)], (.016, .013), (.022, .018), PELEK, 'roda_depan')
    pipa([(.0, y - .162, z - .006, .0045), (.010, y - .128, z - .004, .0036)], KARET, 6, 'roda_depan')
    cakram(AD, .050, .110, .072, .0042, 40); putar((.043, y, z), (1, 0, 0), [(0, .044), (.006, .042), (.009, .036), (.010, .030), (.010, 1e-9)], PELEK, 20, 'roda_depan')
    for i in range(5): t = i * 2 * np.pi / 5 + .3; bilah(AD, [(.036, np.degrees(t) - 20), (.058, np.degrees(t) - 6), (.080, np.degrees(t))], (.009, .0065, .0075), (.0028, .0028, .0028), BAJA, 'roda_depan', .050); putar(np.array([.053, y + .040 * np.sin(t), z + .040 * np.cos(t)]), (1, 0, 0), [(0, .0058), (.004, .0053), (.004, 1e-9)], BAJA, 6, 'roda_depan')
    for p in out[i0:]: p['roda'] = AD
def roda_belakang():
    i0 = len(out); ban(AB, .250, .178, .053, .042, 'roda_belakang'); y, z = AB
    putar((-.050, y, z), (1, 0, 0), [(0, 1e-9), (0, .028), (.006, .034), (.026, .038), (.074, .038), (.094, .036), (.100, .030), (.100, 1e-9)], PELEK, 20, 'roda_belakang')
    for i in range(5):
        q = 90 + 72 * i; [bilah(AB, [(.030, q + s * 24), (.080, q + s * 15.5), (.166, q + s * 13.5)], (.0115, .0078, .0070), (.027, .021, .019), PELEK, 'roda_belakang') for s in (1, -1)]; bilah(AB, [(.028, q), (.054, q)], (.016, .013), (.025, .021), PELEK, 'roda_belakang')
    cakram(AB, -.056, .096, .066, .0042, 36); putar((-.048, y, z), (-1, 0, 0), [(0, .042), (.006, .040), (.010, .034), (.010, 1e-9)], PELEK, 18, 'roda_belakang')
    for i in range(4): t = i * np.pi / 2 + .4; bilah(AB, [(.034, np.degrees(t) - 12), (.072, np.degrees(t))], (.010, .008), (.0028, .0028), BAJA, 'roda_belakang', -.056); putar(np.array([-.059, y + .038 * np.sin(t), z + .038 * np.cos(t)]), (-1, 0, 0), [(0, .006), (.004, .0055), (.004, 1e-9)], BAJA, 6, 'roda_belakang')
    # the pulley of the toothed belt: ring with a rim on both sides, belt, five arms, damper hub
    putar((.058, y, z), (1, 0, 0), [(0, .118), (0, .134), (.003, .135), (.004, .130), (.024, .130), (.025, .135), (.028, .134), (.028, .118), (.022, .116), (.006, .116), (0, .118)], MESIN, 52, 'roda_belakang'); putar((.064, y, z), (1, 0, 0), [(0, .130), (0, .1345), (.016, .1345), (.016, .130)], KARET, 52, 'roda_belakang')
    putar((.048, y, z), (1, 0, 0), [(0, .040), (.012, .044), (.034, .044), (.040, .036), (.046, .030), (.046, 1e-9)], MESIN, 24, 'roda_belakang')
    for i in range(5): q = 72 * i + 90; bilah(AB, [(.038, q), (.080, q), (.120, q)], (.019, .013, .019), (.012, .010, .010), MESIN, 'roda_belakang', .072); t = np.radians(q + 36); putar(np.array([.088, y + .034 * np.sin(t), z + .034 * np.cos(t)]), (1, 0, 0), [(0, .0065), (.005, .006), (.005, 1e-9)], BAJA, 6, 'roda_belakang')
    for p in out[i0:]: p['roda'] = AB

# ---------- front bodywork ----------
A1 = titik(m0=(0, .949, .388), r0=(.146, .938, .350), r1=(.157, .930, .348), ct=(.172, .933, .330), cl=(.175, .919, .332), m1=(0, .890, .519), bv=(.135, .922, .395), bl=(.149, .906, .400), B=(.087, .836, .562), Bm=(.017, .829, .591), Bc=(0, .826, .598), Bm2=(.013, .799, .605), Bc2=(0, .797, .609), Bo=(.104, .800, .562),
           p1=(.044, .923, .447), p2=(.086, .917, .434), p3=(.099, .894, .462), p4=(.062, .871, .520), i1=(.048, .908, .449), i2=(.084, .902, .440), Nk=(.084, .809, .578), N1=(.066, .783, .619), N2=(.046, .740, .658), N1b=(.083, .764, .604), N2b=(.058, .722, .646), y1=(0, .768, .643), y2=(0, .736, .674), v0=(0, .712, .690), K1=(.041, .708, .684),
           R2=(.151, .797, .580), R3=(.127, .770, .626), bw1=(.114, .752, .648), bw2=(.157, .783, .602), bw3=(.188, .795, .566), Ri=(.171, .824, .550), hu2=(.171, .901, .415), hs1=(.190, .820, .524), hs2=(.179, .872, .432), cu=(.026, .674, .692), c00=(0, .672, .698),
           st=(.184, .908, .331), sl=(.184, .879, .331), b1=(.185, .846, .378), b2=(.192, .806, .447), hl2=(.192, .776, .549), mf=(.193, .729, .567), su=(.198, .732, .467), cm=(.200, .670, .505), sf=(.177, .601, .536), sp=(.134, .632, .620), k1=(.226, .681, .421), k12=(.236, .600, .384), s2=(.238, .524, .359), s3=(.232, .460, .352), s4=(.223, .407, .355), sb=(.170, .336, .412), bf1=(.178, .547, .516), bf2=(.170, .390, .444), so=(.175, .470, .482),
           li=(.044, .686, .675), lb1=(.064, .653, .650), lb2=(.138, .698, .584), lb3=(.172, .755, .546), lo=(.187, .775, .562), k0=(.135, .274, .391), hb=(.124, .217, .329))
def muka():
    P = A1
    licin(P, ['m0 r0 bv p2 p1', 'bv B p4 p3 p2', 'p1 p4 B Bm Bc m1 m0', 'p1 p2 i2 i1', 'p2 p3 p4 i2', 'i1 i2 p4', 'p1 i1 p4', 'B Bm Bm2 Nk', 'Bm Bc Bc2 Bm2', 'r0 r1 bl bv', 'bv bl Bo Nk B', 'r1 ct hu2 bl', 'bl hu2 Ri R2 Bo', 'Bo R2 R3 K1 N2b N1b', 'Nk Bo N1b N1', 'N1 N1b N2b N2', 'N2 N2b K1', 'Bc2 Bm2 Nk N1 y1', 'y1 N1 N2 y2', 'y2 N2 K1 v0', 'v0 K1 cu c00', 'R2 bw2 bw1 K1 R3', 'Ri bw3 bw2 R2', 'Ri hs1 bw3', 'ct cl hs2 hu2', 'hu2 hs2 hs1 Ri'],
          CAT, (0, .60, .35), utuh=True, tekuk='r0-bv-B-Bm-Bc r1-bl-Bo Nk-N1-N2 Bo-N1b-N2b Bm2-Bc2 Nk-Bm2 hu2-Ri-R2-R3-K1 p1-p2-p3-p4-p1 i1-i2-p4 Bc2-y1-y2-v0-c00 Nk-Bo B-Nk', nama='kap', belakang=PLASTIK, lembut=16, R=2.5, h=.045)
    q = lambda x, t, d: (lambda p, n: p + n * d)(np.array([x, .797 - .085 * t, .609 + .081 * t]), np.array([0, .69, .724])); lipat(titik(a=q(0, -.02, -.003), b=q(.036, .02, -.003), c=q(.0085, .80, .009), d=q(0, .88, .010), c2=q(.015, .84, -.006), d2=q(0, 1.0, -.004)), ['a b c d', 'b c2 c', 'c c2 d2 d'], CAT, (0, .60, .55), utuh=True, b=.0012, lapis=False, nama='kap')  # the V blade on the nose
    w = lambda u, v: (P['Bo'] * (1 - u) + P['R2'] * u) * (1 - v) + (P['N1b'] * (1 - u) + P['R3'] * u) * v; n = np.cross(w(1, .5) - w(0, .5), w(.5, 0) - w(.5, 1)); n /= np.linalg.norm(n); n *= np.sign(n[1])
    for u0, v0 in ((.32, .70), (.64, .36)): lipat({k: w(u, v) + n * q_ for k, u, v, q_ in (('a', u0 - .16, v0 + .02, -.002), ('b', u0 + .14, v0 - .36, -.002), ('c', u0 + .20, v0 - .14, .0045), ('d', u0 - .10, v0 + .18, .0045), ('c2', u0 + .21, v0 - .11, -.004), ('d2', u0 - .09, v0 + .21, -.004))}, ['a b c d', 'd c c2 d2', 'a d d2', 'b c2 c'], CAT, (.08, .60, .45), b=.0008, lapis=False, nama='kap')  # two slits
    # bracket of the number plate
    kotak((0, .902, .520), (.115, .003, .022), 30, RANGKA, .001, 'dudukan_pelat'); [(kotak((s * .078, .914, .515), (.045, .003, .020), 30, RANGKA, .001, 'dudukan_pelat'), kotak((s * .056, .908, .518), (.003, .014, .020), 30, RANGKA, .001, 'dudukan_pelat'), putar((s * .043, .876, .512), (0, .87, .5), [(0, .013), (.028, .011), (.028, 1e-9)], KASAR, 10, 'dudukan_pelat'), putar((s * .043, .903, .521), (0, .87, .5), [(0, .006), (.004, .0055), (.004, 1e-9)], BAJA, 8, 'baut')) for s in (1, -1)]
    # side panel and leg shield in one skin; its flank turns out towards the knee
    licin(P, ['st sl b1 b2 hl2', 'hl2 b2 su mf', 'mf su cm sf sp', 'su k1 k12 cm', 'cm k12 s2 bf1 sf', 'bf1 s2 s3 so', 'so s3 s4 bf2', 'bf2 s4 sb'], CAT, (0, .55, .30), nama='perisai', belakang=PLASTIK, tekuk='sf-cm-su', lembut=40, R=1.1)
    # dark strip between the hood and the side panel
    lipat({k: P[k] - np.array([.007, 0, .003]) for k in ('cl', 'hs2', 'hs1', 'bw3', 'lo', 'hl2', 'st')}, ['cl hs2 hs1 bw3 lo hl2 st'], KASAR, (0, .8, .4), b=.002, nama='jalur')
    # black chin under the lamps
    G = titik(cu=P['cu'] - [0, .001, .002], c00=P['c00'] - [0, .001, .002], li=P['li'], lb1=P['lb1'], lb2=P['lb2'], lb3=P['lb3'], lo=P['lo'], sp=P['sp'] - [.004, 0, .004], mf=P['mf'] - [.006, 0, .002], hl2=P['hl2'] - [.006, 0, .002], c1=(.036, .642, .647), c0=(0, .640, .665), d1=(.110, .612, .585), d0=(0, .625, .585), K1=P['K1'] - [0, .002, .003], sf2=(.172, .598, .531))
    lipat(G, ['c00 cu c1 c0', 'cu K1 li lb1 c1', 'lb1 lb2 sp c1', 'lb2 lb3 mf sp', 'lb3 lo hl2 mf', 'c0 c1 d1 d0', 'c1 sp d1', 'sp sf2 d1'], KASAR, (0, .72, .45), utuh=True, b=.0025, nama='dagu')
    for s in (1, -1):
        for q in ((.1815, .547, .508), (.1755, .392, .438)): putar(np.array(q) * [s, 1, 1], (s, 0, .15), [(0, .0062), (.0035, .0055), (.0035, 1e-9)], RANGKA, 8, 'baut')

# ---------- headlamps: two slanted eyes with a light guide along the brow and two lenses each ----------
def _mata(u, v, d=0):  # u from the inner to the outer corner, v from the brow to the lower edge
    A = np.array([A1[k] for k in ('K1', 'bw1', 'bw2', 'lo')]); B = np.array([A1[k] for k in ('li', 'lb1', 'lb2', 'lb3', 'lo')]); f = lambda L, t: np.array([np.interp(u, t, L[:, i]) for i in range(3)]); p = f(A, (0, .50, .82, 1)) * (1 - v) + f(B, (0, .12, .62, .90, 1)) * v; n = np.array([.42 + .3 * u, .22, .85 - .3 * u]); return p + n / np.linalg.norm(n) * d
def lampu():
    U, Vv = np.linspace(0, 1, 13), np.linspace(0, 1, 7); jala([[_mata(u, v, -.003 - .034 * min(1, 6 * u, 5 * (1 - u)) * min(1, 6 * v, 6 * (1 - v))) for u in U] for v in Vv], (.030, .034, .040, .16, .45), 'mangkuk_lampu', (.4, .2, 1))
    for v, b, d, mt in ((.105, .050, -.005, NYALA), (.20, .030, -.011, (.20, .22, .25, .2, .5))): jala([[_mata(u, v + w * b, d - q) for u in np.linspace(.05, .95, 12)] for w, q in ((-1, .006), (-.7, 0), (.7, 0), (1, .006))], mt, 'led', (.4, .2, 1))
    jala([[_mata(u, .93 + w * .035, -.006 - q) for u in np.linspace(.10, .90, 9)] for w, q in ((-1, .005), (-.6, 0), (.6, 0), (1, .005))], (.16, .17, .19, .18, .6), 'reflektor', (.4, .2, 1))
    for s in (1, -1):
        n = np.array([s * .25, .06, .96]); n /= np.linalg.norm(n); e = np.cross([0, 1., 0], n); e /= np.linalg.norm(e); f = np.cross(n, e)
        for u, v, R in ((.33, .62, .0135), (.62, .56, .0125)):  # each a square bowl round a clear lens that is lit from within
            c = _mata(u, v, -.024) * [s, 1, 1]; ot = lambda k, d: [c + (e * x * 1.35 + f * y) * R * k + n * d for x, y in ((1, .45), (.6, 1), (-.6, 1), (-1, .45), (-1, -.45), (-.6, -1), (.6, -1), (1, -.45))]
            kulit([ot(.9, -.006), ot(1.25, .002), ot(1.30, .011), ot(1.18, .012), ot(1.0, .004), ot(.95, .002)], KROM, 'reflektor'); kulit([ot(.92, .000), ot(.90, .009), ot(.66, .0135), ot(.25, .0150)], (.55, .66, .74, .06, .1), 'bohlam'); kulit([ot(.46, .0136), ot(.40, .0156), ot(.15, .0160)], NYALA, 'bohlam')
        L = [_mata(u, 0, -.001) for u in np.linspace(0, 1, 9)] + [_mata(u, 1, -.001) for u in np.linspace(1, 0, 11)]; pipa([(*(p * [s, 1, 1]), .0024) for p in L], KACA, 4, 'tepi_lampu')
    kotak((0, .715, .575), (.17, .07, .10), 0, HITAM, .02, 'rongga'); [kotak((s * .156, .790, .505), (.026, .056, .060), 40, HITAM, .008, 'rongga') for s in (1, -1)]

# ---------- instrument on the handlebar ----------
def layar():
    o = np.array([0, 1.033, .3235]); n = np.array([0, .62, -.785]); n /= np.linalg.norm(n); v = np.array([0, -n[2], n[1]]); Q = lambda x, y, d=0: o + np.array([-x, 0, 0]) + v * y + n * d  # x to the rider's right
    K = [(-.088, .030), (-.072, .042), (-.030, .048), (.030, .048), (.072, .042), (.088, .030), (.099, .002), (.082, -.040), (.066, -.048), (-.066, -.048), (-.082, -.040), (-.099, .002)]; ring = lambda k, d, g=0, l=1.: [Q(x * k * l, y * k + g, d) for x, y in K]
    kulit([ring(.70, -.070, -.004, 1.06), ring(.78, -.066, -.004, 1.06), ring(1.0, -.026), ring(1.03, -.010), ring(1.01, .000), ring(.97, .003)], PLASTIK, 'layar')
    def gores(P, F, mt, d, nm='layar'): p = _isi(nm, [Q(x, y, d) for x, y in P], F, mt); t = p['V'][p['F']]; c = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) @ n; p['F'] = np.where((c < 0)[:, None], p['F'][:, ::-1], p['F'])
    seg = lambda L, mt, d=.0062: gores([q for x0, y0, x1, y1 in L for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [[4 * i + b for b in q] for i in range(len(L)) for q in ((0, 1, 2), (0, 2, 3))], mt, d)
    b = [(-.056, -.028), (.056, -.028), (.058, .034), (-.058, .034)]; kulit([[Q(x * k, (y - .003) * k + .003, d) for x, y in b] for k, d in ((1.06, .000), (1.05, .0045), (1.0, .0050), (.97, .0036))], KASAR, 'layar'); gores(b, [[0, 1, 2], [0, 2, 3]], (.33, .50, .55, .30, 0), .0052)  # pale liquid crystal field
    T_ = (.012, .020, .024, .5, 0); t = .0022
    def angka(x0, y0, w, h, S): G = dict(a=(0, h, w, h + t), b=(w, h / 2, w + t, h + t), c=(w, 0, w + t, h / 2), d=(0, 0, w, t), e=(-t, 0, 0, h / 2), f=(-t, h / 2, 0, h + t), g=(0, h / 2, w, h / 2 + t)); return [(x0 + p[0], y0 + p[1], x0 + p[2], y0 + p[3]) for p in (G[c] for c in S)]  # seven segments
    seg(angka(-.004, .000, .010, .020, 'abcdef') + angka(-.021, .000, .010, .020, 'abcdef'), T_)
    seg([(x, .0245 + .0040 * np.cos(x * 22), x + .0032, .0300 + .0040 * np.cos(x * 22)) for x in np.arange(-.048, .046, .0062)] + [(.014, .000, .023, .0016), (.014, .004, .020, .0056)], T_)  # bars of the power gauge along the top
    seg([(-.052, -.004, -.032, -.0028), (-.052, .010, -.032, .0112), (-.052, -.004, -.0508, .0112), (-.0332, -.004, -.032, .0112)] + [(-.0495 + .0042 * i, -.0012, -.0465 + .0042 * i, .0084) for i in range(3)] + [(.030, .012 - .0045 * i, .050 - .004 * i, .0142 - .0045 * i) for i in range(3)], T_)
    seg([(-.024 + .0072 * i, -.012, -.0195 + .0072 * i, -.0055) for i in range(6)] + [(-.006, -.0195, .008, -.0145)], T_); [seg(angka(.036, -.022, .009, .013, 'abefg'), T_)]
    [gores([(s * .040, -.019), (s * .048, -.0235), (s * .040, -.028)], [[0, 1, 2]], (.02, .22, .05, .5, 0), .0062) for s in (-1,)]
    for s in (1, -1): kulit([[Q(s * .048 + x * k, -.0375 + y * k, d) for x, y in ((-.011, 0), (-.008, .0042), (.008, .0042), (.011, 0), (.008, -.0042), (-.008, -.0042))] for k, d in ((1.1, .002), (1.05, .005), (.85, .0062))], ABU, 'layar')
    for s in (1, -1): pipa([(*Q(s * .034, -.020, -.055), .012), (*Q(s * .034, -.030, -.074), .010)], KASAR, 8, 'layar'); balok([(s * .030, .996, .335, .008, .004), (s * .034, .985, .300, .008, .004), (s * .036, .985, .272, .009, .004)], RANGKA, 'layar')
    for x, r in ((-.012, .0045), (.004, .0055), (.016, .0035)): pipa([(*p, r) for p in kurva([(x, 1.012, .345), (x * 1.5, .985, .325), (x * 2, .955, .315), (x * 2, .915, .325)], 3)], KARET, 5, 'selang')

# ---------- handlebar ----------
def stang():
    sg = np.array([0, .895, -.446])
    for s in (1, -1):
        L = kurva([(0, .985, .258), (s * .060, .985, .258), (s * .092, 1.000, .254), (s * .128, 1.048, .236), (s * .160, 1.071, .222), (s * .205, 1.072, .210)], 4); pipa([(*p, .0110) for p in L], KILAP, 10, 'stang'); pipa([(s * .200, 1.072, .212, .0100), (s * .362, 1.055, .145, .0100)], KARET, 8, 'stang'); A_, B_ = np.array([s * .226, 1.069, .2015]), np.array([s * .358, 1.0555, .1465]); pipa([(*(A_ + (B_ - A_) * t), r) for t, r in [(0, .0195), (.05, .0195), (.07, .0155)] + [(.07 + .021 * i, .0162 + .0012 * (i % 2)) for i in range(1, 41)] + [(.96, .0185), (1., .0180)]], KARET, 12, 'gagang')
        kulit([[np.array([s * x_, y_, z_]) + np.array([0, .42, .91]) * p * b_ + np.array([0, .91, -.42]) * q * h_ for p, q in ((1, .5), (.5, 1), (-.5, 1), (-1, .5), (-1, -.5), (-.5, -1), (.5, -1), (1, -.5))] for x_, y_, z_, b_, h_ in ((.176, 1.064, .278, .008, .006), (.200, 1.056, .286, .010, .005), (.240, 1.043, .280, .009, .005), (.290, 1.035, .262, .0075, .005), (.340, 1.030, .247, .006, .005), (.366, 1.028, .241, .005, .0045))], RANGKA, 'tuas'); putar((s * .362, 1.0285, .242), (s * .92, -.08, -.38), [(-.002, .002), (.002, .0075), (.008, .0095), (.014, .0075), (.018, 1e-9)], RANGKA, 10, 'tuas')
        u = np.array([s * .90, -.09, -.43]); u /= np.linalg.norm(u); e = np.array([s * .361, 1.0555, .1425]); putar(e, u, [(-.004, .0175), (.004, .0178), (.010, .0145), (.012, 1e-9)], KARET, 14, 'ujung_stang')
        # switch block, clamps, bolts
        c = np.array([s * .196, 1.074, .214]); w = np.array([0, .62, -.785]); w -= u * (w @ u); w /= np.linalg.norm(w); v = np.cross(u, w); v *= np.sign(v[1]); O = lambda p, q, d: c + u * p + v * q + w * d
        rg = lambda k, d: [O(p * k, q * k, d) for p, q in ((-.026, -.018), (-.018, -.026), (.018, -.030), (.028, -.018), (.028, .012), (.020, .022), (-.018, .024), (-.026, .014))]
        kulit([rg(.75, -.026), rg(1, -.016), rg(1, .012), rg(.90, .019)], PLASTIK, 'sakelar'); kulit([[O(p * k, q * k - .001, d) for p, q in ((-.016, 0), (-.011, .0065), (.011, .0065), (.016, 0), (.011, -.0065), (-.011, -.0065))] for k, d in ((1.05, .017), (1, .0205), (.85, .0212))], KASAR, 'sakelar'); kotak(O(-.003, -.001, .0225), (.010, .007, .005), 38, ABU, .001, 'sakelar'); kotak(O(.002, .013, .0205), (.013, .008, .007), 38, ABU, .0015, 'sakelar'); [putar(O(p, -.019, .013), w, [(0, .0055), (.006, .005), (.006, 1e-9)], ABU, 8, 'sakelar') for p in (-.010, .008)]
        kotak(O(-.040, 0, .000), (.016, .034, .030), 20, RANGKA, .004, 'sakelar'); [putar(O(-.040, q, .015), w, [(0, .005), (.004, .0045), (.004, 1e-9)], BAJA, 6, 'baut') for q in (-.011, .011)]
        # brake cylinder with its box and its lever pivot
        lipat({k: np.array([s * x_, y, z]) for k, x_, y, z in (('a', .118, 1.116, .292), ('b', .166, 1.115, .272), ('c', .156, 1.118, .238), ('d', .108, 1.119, .258), ('e', .120, 1.080, .285), ('f', .165, 1.078, .266), ('g', .155, 1.080, .234), ('h', .110, 1.082, .252))}, ['a b c d', 'a e f b', 'b f g c', 'c g h d', 'd h e a'], RANGKA, (s * .137, 1.095, .262), b=.003, sisi=(1,), nama='minyak_rem')
        lipat({k: np.array([s * x_, y, z]) for k, x_, y, z in (('a', .122, 1.1185, .286), ('b', .160, 1.1175, .270), ('c', .153, 1.120, .243), ('d', .114, 1.121, .259))}, ['a b c d'], KASAR, (s * .137, 1.09, .262), b=.0015, tebal=.003, sisi=(1,), lapis=False, nama='minyak_rem'); pipa([(s * .180, 1.076, .262, .0095), (s * .100, 1.070, .296, .0095)], RANGKA, 8, 'minyak_rem'); pipa([(s * .100, 1.070, .296, .0070), (s * .088, 1.069, .301, .0070)], KROM, 8, 'baut'); kotak((s * .190, 1.066, .262), (.034, .022, .030), 20, RANGKA, .004, 'minyak_rem')
        pipa([(*p, .0042) for p in kurva([(s * .088, 1.069, .301), (s * .070, 1.030, .312), (s * .058, .975, .322), (s * .046, .930, .322)], 4)], KARET, 5, 'selang'); pipa([(*p, .0036) for p in kurva([(s * .180, 1.046, .222), (s * .150, 1.012, .262), (s * .105, .975, .292), (s * .056, .930, .305)], 4)], KARET, 5, 'selang')
        # mirror: stem with rubber boots, six-cornered head
        putar((s * .222, 1.086, .226), (0, 1, 0), [(0, .0165), (.004, .0165), (.006, .0135), (.030, .0105), (.036, .0080), (.036, 1e-9)], KARET, 10, 'spion'); pipa([(*p, .0050) for p in kurva([(s * .222, 1.115, .226), (s * .224, 1.138, .224), (s * .242, 1.154, .208), (s * .266, 1.171, .180)], 4)], RANGKA, 7, 'spion'); pipa([(s * .258, 1.166, .189, .0070), (s * .278, 1.180, .168, .0110), (s * .292, 1.189, .156, .0125)], KARET, 9, 'spion')
        n = np.array([-s * .22, .02, -1.]); n /= np.linalg.norm(n); e = np.array([s * .955, .295, 0]); e -= n * (e @ n); e /= np.linalg.norm(e); f = np.cross(n, e); f *= np.sign(f[1]); c = np.array([s * .352, 1.212, .128]); G = np.array([(-.078, .004), (-.052, .036), (.030, .041), (.076, .036), (.084, .024), (.060, -.026), (.040, -.040), (-.040, -.036), (-.070, -.014)])
        ot = lambda k, d, g=(0, 0): [c + e * (p * k + g[0]) + f * (q * k + g[1]) + n * d for p, q in G]; kulit([ot(.30, -.040, (-.02, .000)), ot(.72, -.030, (-.006, .000)), ot(.97, -.010), ot(1, -.002), ot(.985, .003)], PLASTIK, 'spion'); kulit([ot(.90, .0005), ot(.89, .0040)], (.5, .55, .6, .05, 1), 'cermin')
        # bar clamp with two bolts on its riser
        kotak((s * .040, .988, .258), (.028, .040, .046), 27, RANGKA, .007, 'stang'); kotak((s * .040, .955, .262), (.032, .046, .042), 27, RANGKA, .006, 'stang'); [putar(np.array([s * .040, 1.006, .249]) + np.array([0, -.446, -.895]) * q, sg, [(0, .0065), (.005, .006), (.005, .0032), (.002, .003), (.002, 1e-9)], BAJA, 10, 'baut') for q in (-.015, .015)]
    pipa([(0, .955, .262, .024), (0, .62, .42, .027)], RANGKA, 10, 'kepala')

# ---------- inside of the leg shield, glove boxes, column cover ----------
def dalam():
    P = A1
    for s in (1, -1):
        # box beside the column: left an open pocket, right the key switch
        B = titik(ct=(.170, .930, .327), st=(.180, .906, .328), sl=(.180, .879, .328), b1=(.182, .848, .374), t0=(.048, .932, .322), t2=(.120, .930, .314), t3=(.160, .918, .300), t4=(.170, .905, .304), u1=(.048, .822, .262), u2=(.118, .815, .258), u3=(.148, .800, .270), u4=(.162, .800, .290), w1=(.048, .752, .322), w2=(.118, .742, .334), w3=(.145, .738, .345), w4=(.180, .770, .425), v4=(.188, .806, .440))
        lipat(cermin(B, s), ['ct st t4 t3', 't3 t4 u4 u3', 't4 st sl b1 u4', 'u1 u2 w2 w1', 'u2 u3 w3 w2', 'u3 u4 w4 w3', 'u4 b1 v4 w4'] + (['t0 t2 u2 u1', 't2 t3 u3 u2'] if s < 0 else []), PLASTIK, (s * .10, .85, .42), b=.004, sisi=(1,), nama='laci', belakang=KASAR)
        if s > 0:  # the pocket: rim and a dark hollow
            O = [(.050, .932, .322), (.119, .930, .314), (.154, .917, .302), (.143, .806, .272), (.116, .819, .260), (.050, .826, .264)]; pipa([(*p, .0045) for p in O + O[:1]], PLASTIK, 6, 'laci'); D = [(.054, .915, .390), (.116, .912, .390), (.142, .900, .380), (.134, .785, .370), (.112, .782, .370), (.054, .782, .370)]; Lb = {**{f'o{i}': p for i, p in enumerate(O)}, **{f'd{i}': p for i, p in enumerate(D)}}
            lipat(Lb, ['d0 d1 d2 d3 d4 d5'] + [f'o{i} o{(i + 1) % 6} d{(i + 1) % 6} d{i}' for i in range(6)], (.007, .007, .0075, .8, 0), (.10, .84, .60), b=.002, sisi=(1,), lapis=False, nama='laci')
        else:
            c = np.array([-.092, .872, .2850]); n = np.array([0, .43, -.90]); putar(c, n, [(-.004, .026), (.003, .025), (.005, .022), (.005, .014), (.009, .013), (.009, 1e-9)], ALU, 20, 'kunci'); kotak(c + [0, .006, -.014], (.004, .018, .016), 0, KROM, .001, 'kunci'); [kotak(c + np.array([.018 * np.sin(q), .0162 * np.cos(q), .0078 * np.cos(q)]) + n * .0058, (.003, .003, .002), 0, HITAM, .0005, 'kunci') for q in (.5, 1.3, 2.4, -.7)]
        # lining behind the shield with the big hollow for the knee
        Y, R = [.800, .765, .735, .690, .630, .560, .490, .420, .370, .345], []
        for y in Y:
            xo = np.interp(y, (.345, .407, .46, .524, .60, .681, .732, .77), (.170, .218, .227, .233, .231, .221, .197, .190)); zo = np.interp(y, (.345, .407, .46, .524, .60, .681, .732, .77), (.395, .350, .347, .354, .379, .416, .455, .455)); xi = np.interp(y, (.345, .45, .77), (.080, .054, .050)); zi = np.interp(y, (.345, .45, .56, .66, .77), (.215, .262, .287, .300, .300)); d = np.interp(y, (.36, .42, .50, .66, .72, .77), (.0, .050, .072, .070, .040, .0)); zt = np.interp(y, (.345, .42, .52, .66, .77), (.285, .305, .325, .345, .345))
            R.append([(s * xi, y, zi)] + [(s * (xi + (xo - xi) * t), y, zi + (zo - zi) * t + (zt - zi - (zo - zi) * .5) * 4 * t * (1 - t) * .4 + d * k) for t, k in ((.10, .0), (.20, .55), (.34, .95), (.52, 1), (.68, .85), (.80, .45), (.88, .0))] + [(s * xo, y, zo - .004), (s * (xo - .002), y, zo + .010)])
        jala(R, PLASTIK, 'dinding', (0, .1, -1), cermin=False)
        for q in ((.186, .705, .392), (.200, .560, .345), (.190, .420, .312)): putar(np.array(q) * [s, 1, 1], (0, .1, -1), [(-.004, .0085), (.003, .008), (.003, .0045), (.001, .004), (.001, 1e-9)], RANGKA, 9, 'baut')
    # column cover: a long smooth hump from the bar clamps down to the floor
    S = [(.952, .262, .258, .046), (.940, .238, .262, .052), (.905, .230, .268, .054), (.860, .232, .272, .054), (.800, .245, .285, .052), (.730, .272, .310, .050), (.660, .287, .320, .049), (.590, .280, .318, .050), (.520, .264, .305, .052), (.450, .244, .285, .056), (.390, .222, .262, .066), (.350, .203, .240, .086), (.338, .196, .232, .096)]; R = []
    for y, z0, z1, w in S: L = [(w, z1 + .03), (w * .99, z1), (w * .86, z0 + (z1 - z0) * .45), (w * .58, z0 + (z1 - z0) * .10), (0, z0)]; R.append([(x, y, z) for x, z in L] + [(-x, y, z) for x, z in L[:-1][::-1]])
    jala(R, PLASTIK, 'kepala', (0, .1, -1), cermin=False); lipat(titik(a=(0, .952, .262), b=(.030, .952, .264), c=(.046, .952, .290), d=(.050, .948, .330), e=(0, .948, .345)), ['a b c d e'], PLASTIK, (0, .8, .3), utuh=True, b=.003, nama='kepala')
    lipat(titik(a=(.026, .945, .236), b=(-.026, .945, .236), c=(-.034, .916, .229), d=(.034, .916, .229)), ['a b c d'], ABU, (0, .93, .3), b=.001, tebal=.003, sisi=(1,), lapis=False, nama='kepala')
    lipat(titik(a=(.024, .820, .2375), b=(-.024, .820, .2375), c=(-.024, .790, .2455), d=(.024, .790, .2455)), ['a b c d'], (.42, .42, .43, .5, 0), (0, .8, .3), b=.0008, tebal=.0015, sisi=(1,), lapis=False, nama='pelat_info'); [kotak((0, y, .2415 - (y - .805) * .265 - .0016), (.036, .0022, .001), 0, (.05, .05, .055, .5, 0), .0003, 'pelat_info') for y in (.814, .809, .804, .799, .795)]
    pipa([(0, .862, .236, .012), (0, .858, .216, .010), (0, .866, .203, .0075), (0, .884, .200, .0055)], KASAR, 8, 'gantungan')
    # wall behind the front wheel and the ceiling under the nose
    V = titik(h0=(0, .220, .322), h1=(.110, .224, .324), k0=(.126, .278, .384), f1=(.150, .336, .400), g1=(.166, .392, .434), g2=(.168, .470, .474), g3=(.175, .547, .507), g4=(.174, .600, .528), g5=(.110, .614, .583), g0=(0, .628, .583), e0=(0, .56, .440), d0=(0, .46, .395), c0=(0, .34, .350), e1=(.080, .56, .440), d1=(.085, .46, .395), c1=(.090, .34, .350))
    lipat(V, ['h0 h1 k0 c1 c0', 'k0 f1 g1 c1', 'c0 c1 d1 d0', 'c1 g1 g2 d1', 'd0 d1 e1 e0', 'd1 g2 g3 g4 e1', 'e0 e1 g5 g0', 'e1 g4 g5'], KASAR, (0, .45, .1), utuh=True, b=.004, nama='dinding_roda'); kotak((0, .72, .475), (.12, .16, .05), 25, HITAM, .02, 'rongga')

# ---------- front mudguard ----------
def spatbor():
    P = titik(t0=(0, .470, .792), t1=(.034, .476, .781), u0=(0, .497, .776), u1=(.038, .500, .768), r0=(0, .540, .672), r1=(.046, .536, .667), q0=(0, .549, .606), q1=(.044, .547, .602), g2=(.073, .462, .640), n1=(.074, .490, .650), g5=(.076, .517, .556), p1=(.060, .546, .580), mt=(.088, .362, .621), mb=(.084, .420, .582))
    licin(P, ['t0 t1 u1 u0', 'u0 u1 r1 r0', 'r0 r1 q1 q0', 'u1 t1 g2 n1', 'u1 n1 r1', 'r1 n1 g5 p1 q1', 'n1 g2 mt mb g5'], CAT, (0, .42, .62), utuh=True, tekuk='u1-r1-q1 u1-n1-g5', nama='spatbor_depan', belakang=KASAR, R=1.5, lembut=30)
    R = []
    for q in np.linspace(104, 168, 9):  # the part behind the fork
        t = np.radians(q); r = .262 + .012 * landai(130, 104, q); w = float(np.interp(q, (104, 130, 160, 168), (.070, .066, .058, .040))); L = [(w * b, r - .055 * c) for b, c in zip((-1, -.96, -.7, 0, .7, .96, 1), (1, .5, .10, 0, .10, .5, 1))]; R.append([(p, AD[0] + g * np.sin(t), AD[1] + g * np.cos(t)) for p, g in L + [(p * .95, g - .004) for p, g in reversed(L)]])
    kulit(R, CAT, 'spatbor_depan')
    for s in (1, -1): putar(np.array([s * .0885, .407, .607]), (s, 0, 0), [(-.004, .0075), (.004, .007), (.004, 1e-9)], RANGKA, 8, 'baut')

def garpu():
    y, z = AD; d = np.array([0, .895, -.446])
    for s in (1, -1):
        p = np.array([s * .083, y + .004, z - .008]); q = lambda t, r: (*(p + d * t), r); pipa([q(-.020, .013), q(.010, .0185), q(.10, .0195), q(.24, .0205), q(.262, .0235), q(.292, .0240), q(.300, .019)], RANGKA, 14, 'garpu'); pipa([q(.295, .0148), q(.46, .0148)], KROM, 12, 'garpu')
        kotak(p + d * -.004, (.030, .040, .040), 27, RANGKA, .006, 'garpu'); putar(p + [s * .015, -.004, 0], (s, 0, 0), [(0, .012), (.003, .0115), (.003, .0085), (.010, .008), (.010, 1e-9)], BAJA, 8, 'baut')
    pipa([(-.10, y, z, .008), (.10, y, z, .008)], BAJA, 8, 'as'); p = np.array([0, y, z - .008]) + d * .45; kotak(p, (.22, .034, .056), 27, RANGKA, .008, 'garpu'); pipa([(*(p - d * .02), .024), (*(p + d * .12), .024)], RANGKA, 10, 'garpu')
    # caliper on the left behind the leg
    kotak((.066, .275, .555), (.034, .092, .040), 24, MESIN, .007, 'kaliper'); kotak((.060, .300, .578), (.020, .060, .036), 24, RANGKA, .004, 'kaliper'); [putar((.083, *c), (1, 0, 0), [(0, .014), (.006, .013), (.008, .009), (.008, 1e-9)], MESIN, 14, 'kaliper') for c in ((.293, .550), (.258, .562))]; baut([(.083, .322, .545)], .006); baut([(.083, .237, .575)], .006)
    pipa([(*p, .0040) for p in kurva([(.086, .322, .548), (.094, .356, .520), (.096, .43, .480), (.082, .56, .440)], 4)], KARET, 5, 'selang'); pipa([(.086, .350, .522, .0055), (.092, .385, .505, .0055)], ALU, 6, 'selang')

# ---------- floor, side panels, folded pegs ----------
def lantai():
    F = titik(x0=(0, .334, .245), x1=(.150, .334, .315), f1=(.170, .334, .345), f12=(.214, .338, .150), f2=(.226, .342, -.040), y1=(.150, .346, -.020), y2=(.130, .346, .012), y0=(0, .346, .012)); lipat(F, ['x0 x1 f1 f12 f2 y1 y2 y0'], KASAR, (0, .2, .1), utuh=True, b=.003, nama='lantai')
    for s in (1, -1):
        for i in range(7): z = .215 - .029 * i; A_, B_ = np.array([s * .068, .3365, z + .012]), np.array([s * .180, .3375, z - .016]); kulit([[p + np.array([0, h, d]) for d, h in ((.007, 0), (.004, .0045), (-.004, .0045), (-.007, 0))] for p in (A_ + (B_ - A_) * .0, A_ + (B_ - A_) * .5, B_)], PLASTIK, 'karet_kaki')
        for i in range(3): [putar(np.array([s * (.192 + .006 * i), .3385, .285 - .030 * j - .012 * i]), (0, 1, 0), [(0, .0065), (.0045, .0050), (.0045, 1e-9)], PLASTIK, 7, 'karet_kaki') for j in range(3)]
        pipa([(*p, .0045) for p in ((s * .172, .337, .342), (s * .215, .341, .150), (s * .228, .345, -.040))], PLASTIK, 5, 'lantai')
        P = cermin(titik(sb=(.168, .338, .410), k0=(.135, .274, .391), hb=(.124, .217, .329), f1=(.174, .322, .345), f12=(.218, .336, .150), f2=(.231, .344, -.040), f25=(.231, .372, -.092), f3=(.226, .419, -.128), f4=(.216, .424, -.250), e1=(.150, .208, .150), k3=(.168, .211, -.105), k4=(.178, .240, -.110), k6=(.188, .226, -.180), k5=(.196, .330, -.235), m=(.200, .276, .150), m2=(.212, .285, -.060)), s)
        licin(P, ['sb k0 m f12 f1', 'k0 hb e1 m', 'm e1 k3 m2', 'm m2 f2 f12', 'k3 k4 m2', 'm2 k4 k6 k5 f25 f2', 'f25 k5 f4 f3'], PLASTIK, (0, .35, .05), sisi=(1,), nama='panel_bawah', tekuk='k0-m-m2', R=1.4, lembut=30)
        # hollow with the folded peg
        lipat(cermin(titik(f3=(.224, .420, -.128), f4=(.214, .426, -.250), i4=(.180, .428, -.250), i3=(.180, .424, -.110), g3=(.224, .380, -.100)), s), ['f3 f4 i4 i3'], PLASTIK, (0, .3, -.18), b=.002, sisi=(1,), nama='pijakan'); balok([(.217, .392, -.150, .010, .013), (.220, .395, -.180, .011, .010), (.214, .398, -.245, .012, .008), (.204, .401, -.300, .010, .006)], ALU, 'injakan', (s,)); kotak((s * .212, .388, -.146), (.024, .030, .030), 0, BAJA, .004, 'injakan'); putar(np.array([s * .224, .388, -.146]), (s, 0, 0), [(0, .007), (.004, .006), (.004, 1e-9)], RANGKA, 8, 'baut')
        for q in ((.235, .372, -.075), (.187, .315, .120)): putar(np.array(q) * [s, 1, 1] - [s * .003, 0, 0], (s, 0, 0), [(0, .006), (.004, .0055), (.004, 1e-9)], RANGKA, 8, 'baut')
    B = titik(a0=(0, .214, .328), a=(.124, .216, .328), b=(.150, .207, .150), b0=(0, .203, .150), c=(.168, .210, -.105), c0=(0, .205, -.105), d=(.186, .225, -.180), d0=(0, .225, -.180), e=(.186, .330, -.236), e0=(0, .330, -.236)); lipat(B, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'd0 d e e0'], KASAR, (0, .30, .05), utuh=True, b=.004, nama='baterai'); [kotak((x, .203, .03), (.010, .010, .24), 1, RANGKA, .002, 'baterai') for x in (-.08, -.03, .03, .08)]

# ---------- body under the seat ----------
T1 = titik(fr=(.159, .650, -.063), q0=(.196, .634, -.110), q1=(.212, .613, -.154), q15=(.218, .585, -.205), q2=(.216, .549, -.243), q25=(.208, .480, -.212), q3=(.202, .411, -.178), q4=(.209, .421, -.255), l0=(.206, .490, -.312), l1=(.190, .547, -.355), l2=(.180, .611, -.403), l3=(.133, .715, -.600), l4=(.110, .754, -.670), tb=(.069, .803, -.754), tl=(.057, .847, -.758), u1=(.158, .696, -.230), u2=(.153, .752, -.405), u3=(.137, .810, -.572), u4=(.104, .836, -.668),
           g1=(1215, 815, .207), g1e=(1520, 705, .190), g2=(1318, 900, .216), g2e=(1555, 765, .200), h2=(.150, .800, -.640), h1=(.182, .698, -.310))
def badan():
    P = titik(a0=(0, .632, .022), A2=(.112, .630, .008), A2b=(.154, .642, -.045), a3=(0, .560, .018), A5=(.118, .545, .008), c0=(0, .345, .040), A3=(.122, .345, .028), fr=T1['fr'] - [.004, 0, 0], m1=(.186, .600, -.110), m2=(.194, .520, -.088), m3=(.172, .345, -.018), q1=T1['q1'] - [.008, 0, -.004], q2=T1['q2'] - [.010, 0, -.006], q3=T1['q3'] - [.010, 0, -.004], f3=(.205, .345, -.080), q0=T1['q0'] - [.006, 0, -.002], q15=T1['q15'] - [.010, 0, -.005], q25=T1['q25'] - [.010, 0, -.005])
    licin(P, ['a0 A2 A5 a3', 'a3 A5 A3 c0', 'A2 A2b m1 A5', 'A2b fr q0 q1 m1', 'A5 m1 m2', 'A5 m2 m3 A3', 'm1 q1 q15 q2 m2', 'm2 q2 q25 q3', 'm2 q3 f3 m3'], PLASTIK, (0, .50, -.35), utuh=True, tekuk='m1-m2-m3', nama='badan', lembut=70, R=1.0, belakang=KASAR)
    for s in (1, -1):  # ribs along the edge to the painted panel
        E = kurva([T1[k] for k in ('q0', 'q1', 'q15', 'q2', 'q25', 'q3')], 4)[2:-1]
        for p in E: q = p * [s, 1, 1]; kotak(q + [-s * .004, 0, .008], (.007, .0045, .020), 0, KASAR, .0012, 'rusuk')
    kotak((0, .560, .0235), (.036, .036, .010), 0, KASAR, .003, 'stopkontak'); putar((0, .558, .028), (0, 0, 1), [(0, .015), (.010, .014), (.014, .011), (.014, 1e-9)], KASAR, 14, 'stopkontak'); kotak((.006, .553, .044), (.026, .007, .006), 0, KASAR, .002, 'stopkontak'); lipat(dict(a=(-.011, .588, .0262), b=(.011, .588, .0262), c=(0, .608, .0262)), ['a b c'], (.68, .46, .02, .5, 0), (0, .59, 0), b=.0006, tebal=.0012, sisi=(1,), lapis=False, nama='stopkontak'); kotak((0, .597, .0270), (.0022, .008, .0006), 0, HITAM, .0002, 'stopkontak')
    for s in (1, -1): kotak((s * .034, .626, .022), (.010, .018, .008), 0, HITAM, .001, 'kait_jok')
    kotak((0, .50, -.20), (.24, .22, .22), 0, HITAM, .02, 'rongga')

# ---------- tail ----------
def buntut():
    P = dict(T1); im = np.array([-.012, 0, 0]); P['i1'] = P['g1e'] + im + [0, -.004, .006]; P['i2'] = P['g2e'] + im + [0, .004, .006]
    licin(P, ['fr q0 g1 h1 u1', 'u1 h1 u2', 'q0 q1 q15 q2 g1', 'q2 g2 i2 i1 g1', 'g1 i1 g1e', 'g1 g1e h1', 'q2 q25 q3 q4 l0 g2', 'g2 l0 l1 l2 g2e', 'g2 g2e i2', 'i1 i2 g2e g1e', 'u2 h1 g1e h2 u3', 'g1e g2e l2 l3 h2', 'u3 h2 u4', 'h2 l3 l4 u4', 'u4 l4 tb tl'], CAT, (.05, .62, -.40), tekuk='g1-i1 q2-g1 g1-h1 g2-i2 g1-g1e g2-g2e g1e-i1-i2-g2e', nama='buntut', belakang=PLASTIK, R=.9, lembut=50)
    lipat(titik(u3=T1['u3'], u4=T1['u4'], tl=T1['tl'], t0=(0, .856, -.772), v0=(0, .846, -.668), w0=(0, .820, -.560)), ['w0 u3 u4 v0', 'v0 u4 tl t0'], CAT, (0, .7, -.6), utuh=True, b=.003, nama='tutup_buntut')
    # honeycomb of the vent in the recess
    A = T1['g1e'] * .52 + T1['q2'] * .0 + T1['g1'] * .48; m = (P['i1'] * .60 + P['g1'] * .40) * .5 + (P['i2'] * .60 + P['g2'] * .40) * .5; e = P['i1'] - P['g1']; e /= np.linalg.norm(e); n = np.cross(e, P['i2'] - P['i1']); n *= np.sign(n[0]); n /= np.linalg.norm(n); f = np.cross(n, e); f *= np.sign(f[1])
    for s in (1, -1):
        S_ = np.array([s, 1, 1]); lipat({k: (m + e * x + f * y + n * .0015) * S_ for k, x, y in (('a', -.016, -.030), ('b', .014, -.034), ('c', .018, .030), ('d', -.012, .032))}, ['a b c d'], KASAR, (0, .6, -.3), b=.0015, tebal=.003, sisi=(1,), lapis=False, nama='kisi')
        for i in range(4):
            for j in range(7): x, y = -.0105 + .0075 * i + .0008 * (j - 3), -.026 + .0082 * j + .0041 * (i % 2); putar((m + e * x + f * y + n * .0030) * S_, n * S_, [(0, .0037), (.0012, .0034), (.0008, .0026), (.0008, 1e-9)], HITAM, 6, 'kisi')
    # black side under the painted panel, up to the tail lamp
    Q = titik(q4=(.202, .423, -.256), l0=(.200, .490, -.310), l1=(.184, .549, -.353), l2=(.174, .613, -.400), l3=(.128, .717, -.598), l4=(.105, .756, -.668), tb=(.065, .805, -.752), m1=(.166, .545, -.375), m2=(.155, .600, -.435), m3=(.108, .690, -.632), m4=(.086, .730, -.700), m5=(.050, .775, -.765), k1=(.120, .545, -.370), k2=(.110, .600, -.460), k3=(.075, .690, -.630), k4=(.055, .735, -.710), k5=(0, .780, -.765), kk4=(0, .735, -.710), kk3=(0, .690, -.630), tb0=(0, .805, -.768))
    lipat(Q, ['q4 l0 m1', 'l0 l1 l2 m2 m1', 'l2 l3 m3 m2', 'l3 l4 m4 m3', 'l4 tb m5 m4', 'm1 m2 k2 k1', 'm2 m3 k3 k2', 'm3 m4 k4 k3', 'm4 m5 k5 kk4 k4', 'k3 k4 kk4 kk3', 'tb tb0 k5 m5'], PLASTIK, (0, .75, -.40), utuh=True, b=.003, nama='bawah_ekor')
    for s in (1, -1):
        for q in ((.146, .650, -.520), (.171, .585, -.405), (.110, .722, -.648)): putar(np.array(q) * [s, 1, 1], (s, -.35, 0), [(-.004, .0075), (.0035, .007), (.0035, .004), (.0015, .0035), (.0015, 1e-9)], RANGKA, 9, 'baut')
    lipat(titik(a=(.118, .650, -.480), b=(.140, .610, -.400), c=(.140, .590, -.300), d=(.075, .690, -.630), a0=(0, .650, -.480), b0=(0, .620, -.400), c0=(0, .600, -.300), d0=(0, .690, -.630)), ['c0 c b b0', 'b0 b a a0', 'a0 a d d0'], KASAR, (0, .80, -.30), utuh=True, b=.003, nama='bawah_ekor')

def ekor():
    # tail lamp: two red windows either side of a painted bar
    for s in (1, -1):
        P = titik(a=(.057, .847, -.758), b=(.008, .857, -.782), c=(.007, .806, -.785), d=(.040, .793, -.768), e=(.069, .803, -.754)); P['m'] = np.mean([P[k] for k in 'abcd'], 0) + [0, 0, -.006]
        lipat(cermin(P, s), ['a b m', 'b c m', 'c d m', 'd e a m'], (.42, .010, .012, .12, 0), (0, .82, -.70), b=.0025, tebal=.004, sisi=(1,), nama='lampu_belakang', lapis=False)
        lipat(cermin(titik(a=(.040, .846, -.7705), b=(.012, .851, -.7835), c=(.012, .840, -.7885), d=(.044, .834, -.7755)), s), ['a b c d'], (.80, .045, .03, .2, 0), (0, .84, -.70), b=.001, tebal=.003, sisi=(1,), lapis=False, nama='lampu_belakang'); lipat(cermin(titik(a=(.050, .826, -.7705), b=(.014, .818, -.7910), c=(.014, .811, -.7895), d=(.042, .802, -.7765)), s), ['a b c d'], (.80, .045, .03, .2, 0), (0, .82, -.70), b=.001, tebal=.003, sisi=(1,), lapis=False, nama='lampu_belakang')
        # grab arm: a flat black horn that rises beside the seat and leans in behind it
        R = []
        for x, y, z, w, h, c in ((.142, .800, -.545, .010, .012, .2), (.146, .812, -.590, .013, .024, .3), (.142, .836, -.640, .015, .022, .5), (.126, .862, -.690, .017, .015, .7), (.100, .886, -.728, .018, .010, .8), (.074, .902, -.752, .016, .008, .8), (.056, .910, -.766, .010, .006, .8)): t = np.array([0, np.cos(c), np.sin(c)]); u = np.array([1., 0, 0]) * np.cos(c * .9) + np.array([0, .6, -.8]) * np.sin(c * .9); R.append([(np.array([x, y, z]) + u * p * w + np.array([-.25 * np.sin(c), np.cos(c * .7), .35]) * q * h) * [s, 1, 1] for p, q in ((1, .4), (.5, 1), (-.5, 1), (-1, .4), (-1, -.4), (-.5, -1), (.5, -1), (1, -.4))])
        kulit(R, PLASTIK, 'behel')
    kotak((0, .829, -.774), (.0155, .054, .020), 24, CAT, .002, 'tutup_buntut'); kotak((0, .782, -.770), (.050, .030, .012), 0, KASAR, .003, 'kunci'); putar((0, .782, -.776), (0, 0, -1), [(0, .009), (.004, .008), (.004, 1e-9)], BAJA, 12, 'kunci')

# ---------- seat ----------
def jok():
    At = [(1010, 770), (1035, 705), (1080, 655), (1140, 641), (1200, 633), (1250, 623), (1300, 610), (1350, 595), (1400, 578), (1440, 565), (1475, 556), (1530, 545), (1600, 533), (1660, 523), (1710, 516), (1750, 515), (1772, 522)]; W0 = [.036, .070, .104, .128, .130, .130, .127, .122, .114, .110, .112, .116, .116, .110, .100, .082, .050]; W1 = [.056, .100, .138, .166, .170, .172, .170, .166, .160, .156, .154, .150, .143, .133, .118, .094, .060]; R = []; T = []
    for (px, py), w0, w1 in zip(At, W0, W1): z, y0 = a(px, py, 0)[[2, 1]]; z = min(z, .040); yb = float(np.interp(z, (-.80, -.668, -.572, -.405, -.230, -.063, -.02, .025, .05), (.838, .832, .806, .748, .692, .648, .632, .638, .655))); T.append((z, y0, w0, max(yb + .014, y0 - .052 if z < -.45 else y0 - .070), w1, yb, w1 * (.94 if z < -.5 else .985)))
    for z, y0, w0, y1, w1, y2, w2 in T: H = [(w2 * .95, y2), (w2, y2 + .004), (w1, y1 - .004 if y1 - y2 > .02 else y1), (w0 + (w1 - w0) * .74, y1 + (y0 - y1) * .55), (w0 * .86, y0 - .0075), (w0 * .46, y0 - .0012)]; R.append([(x, y, z) for x, y in H] + [(0, y0, z)] + [(-x, y, z) for x, y in reversed(H)])
    kulit([[(x * .60, .655 + (y - .655) * .5, .046) for x, y, z in R[0]]] + R + [[(x * .6, .850 + (y - .850) * .5, T[-1][0] - .010) for x, y, z in R[-1]]], JOK, 'jok')
    for s in (1, -1): pipa([(s * (w1 + .0004), (y1 - .004 if y1 - y2 > .02 else y1), z, .0016) for z, y0, w0, y1, w1, y2, w2 in T[1:-1]], (.045, .044, .044, .7, 0), 3, 'jahitan')

# ---------- motor, stands, swingarm, covers, shock ----------
def bawah():
    putar((-.085, .315, -.255), (1, 0, 0), [(0, 1e-9), (0, .060), (.008, .074), (.030, .080), (.130, .080), (.152, .074), (.160, .050), (.160, 1e-9)], MESIN, 28, 'motor')  # the motor sits in front of the swingarm pivot
    for i in range(18): t = i * np.pi / 9; kotak((-.005, .315 + .082 * np.sin(t), -.255 + .082 * np.cos(t)), (.090, .010, .010), 0, MESIN, .002, 'motor')
    putar((.075, .315, -.255), (1, 0, 0), [(0, .026), (.020, .026), (.020, 1e-9)], BAJA, 18, 'motor'); kotak((0, .40, -.30), (.17, .06, .11), 10, RANGKA, .010, 'motor'); [pipa([(*p, .0065) for p in kurva([(x, .37, -.28), (x * 1.3, .43, -.33), (x, .50, -.33), (x * .6, .56, -.30)], 3)], (.62, .13, .01, .5, 0), 6, 'selang') for x in (-.03, .0)]
    for s in (1, -1): balok([(.120, .330, -.170, .012, .030), (.128, .325, -.262, .012, .034), (.128, .300, -.300, .010, .028)], RANGKA, 'rangka', (s,)); balok([(.095, .47, -.24, .012, .014), (.092, .60, -.44, .012, .014), (.070, .70, -.62, .012, .012)], RANGKA, 'rangka', (s,)); putar((s * .136, .318, -.262), (s, 0, 0), [(0, .024), (.006, .023), (.006, .013), (.014, .012), (.014, 1e-9)], BAJA, 12, 'baut'); kotak((s * .150, .268, -.250), (.018, .050, .046), 0, RANGKA, .004, 'rangka'); baut([(.160, .262, -.250)], .008)
    # side stand and centre stand, folded, with their spring
    pipa([(.150, .246, -.215, .012), (.158, .238, -.245, .0105), (.166, .210, -.420, .0090), (.168, .204, -.470, .0085)], RANGKA, 8, 'standar'); kotak((.176, .202, -.476), (.040, .012, .040), 0, RANGKA, .002, 'standar'); pipa([(.170, .206, -.440, .006), (.186, .236, -.452, .005)], RANGKA, 6, 'standar'); n = 60; pipa([(.166 + .0065 * np.cos(i * .9), .252 - .035 * i / n + .0065 * np.sin(i * .9), -.225 - .10 * i / n, .0018) for i in range(n + 1)], KROM, 4, 'standar')
    for s in (1, -1): pipa([(s * .090, .215, -.215, .012), (s * .098, .176, -.330, .011), (s * .112, .172, -.440, .010)], RANGKA, 7, 'standar_tengah'); kotak((s * .118, .172, -.446), (.036, .012, .030), 0, RANGKA, .002, 'standar_tengah')
    pipa([(-.095, .180, -.320, .009), (.095, .180, -.320, .009)], RANGKA, 7, 'standar_tengah'); pipa([(.130, .222, .0, .012), (.150, .220, .0, .012)], BAJA, 8, 'baut')

def lengan():
    y, z = AB
    for s in (1, -1):
        kulit([[(s * (x + p * .016), y_ + q * .027, z_ + q * .004) for p, q in ((1, .84), (.8, 1), (-.8, 1), (-1, .84), (-1, -.84), (-.8, -1), (.8, -1), (1, -.84))] for x, y_, z_ in ((.118, .318, -.262), (.120, .300, -.420), (.120, .272, -.600), (.120, .260, -.712))], PLASTIK, 'lengan'); kotak((s * .120, .2595, -.716), (.036, .056, .008), 0, RANGKA, .003, 'lengan'); kotak((s * .1385, y + .006, z), (.006, .044, .050), -4, RANGKA, .002, 'lengan'); putar(np.array([s * .140, y + .004, z]), (s, 0, 0), [(0, .017), (.004, .016), (.004, .012), (.013, .011), (.013, 1e-9)], BAJA, 6, 'as'); pipa([(s * .112, .262, -.700, .005), (s * .112, .258, -.738, .005)], BAJA, 6, 'as')
    pipa([(-.12, .312, -.300, .022), (.12, .312, -.300, .022)], RANGKA, 10, 'lengan'); pipa([(-.12, .295, -.390, .018), (.12, .295, -.390, .018)], RANGKA, 10, 'lengan'); pipa([(-.13, y, z, .008), (.13, y, z, .008)], BAJA, 8, 'as')
    # upper cover: over the arm on both sides and over the tyre, with a fin that ends behind the shock
    P = titik(he=(.128, .384, -.372), hf=(.121, .442, -.392), hf2=(.096, .470, -.400), hg=(.124, .426, -.545), hd=(.124, .378, -.690), hd2=(.126, .318, -.664), hb=(.133, .322, -.500), hc=(.132, .338, -.372), n1=(.126, .400, -.540), t1=(.050, .492, -.440), t0=(0, .498, -.445), s1=(.060, .540, -.580), s0=(0, .566, -.642), r1=(.058, .520, -.622), r0=(0, .545, -.655), w1=(.080, .470, -.600), hg2=(.100, .438, -.600), f0=(0, .470, -.392))
    P['hg3'] = np.array([.114, .434, -.706]); K_ = dict(hd=(.122, .372, -.612), hd2=(.126, .318, -.600), hg3=(.112, .425, -.602), hg=(.122, .430, -.520), hg2=(.098, .440, -.560), hb=(.133, .325, -.460), n1=(.128, .395, -.480))  # on the right the cover ends before the caliper
    P.update({k + 'r': np.array(K_.get(k, v)) * [-1, 1, 1] for k, v in list(P.items()) if abs(v[0]) > 1e-6}); M = ['hc he n1 hb', 'hb n1 hd hd2', 'he hf hg n1', 'n1 hg hg3 hd', 'hf hf2 hg', 'hf2 w1 hg2 hg', 'hf2 t1 s1 w1', 't1 t0 s0 s1', 's1 s0 r0 r1', 'w1 s1 r1', 'hf2 f0 t0 t1', 'hg hg2 hg3']; kn = lambda f: ' '.join(k + 'r' if k + 'r' in P else k for k in f.split()[::-1]); tk = 'he-n1-hd hf-hg hf2-w1 t1-s1 s1-s0'
    licin(P, M + [kn(f) for f in M], PLASTIK, (0, .36, -.52), sisi=(1,), tekuk=tk + ' ' + ' '.join('-'.join(k + 'r' if k + 'r' in P else k for k in e.split('-')) for e in tk.split()), nama='penutup', R=1.2, lembut=34)
    Q = titik(a=(.134, .268, -.415), b=(.134, .246, -.560), c=(.130, .240, -.640), d=(.128, .180, -.625), e=(.124, .110, -.600), f=(.122, .116, -.560), g=(.128, .170, -.440), h=(.132, .222, -.395), m=(.146, .200, -.560), i1=(.085, .100, -.590), i2=(.085, .112, -.545), i3=(.085, .165, -.430)); lipat(cermin(Q, 1), ['a b m g h', 'b c d m', 'd e f m', 'f g m', 'e i1 i2 f', 'f i2 i3 g'], PLASTIK, (.09, .19, -.52), b=.003, sisi=(1,), nama='penutup')
    Q2 = titik(a=(.132, .268, -.400), b=(.132, .246, -.560), c=(.128, .215, -.570), d=(.120, .130, -.600), e=(.118, .128, -.560), g=(.126, .180, -.430), m=(.140, .200, -.520)); lipat(cermin(Q2, -1), ['a b m g', 'b c d m', 'd e m', 'e g m'], PLASTIK, (-.09, .19, -.50), b=.003, sisi=(1,), nama='penutup')
    for q in ((.133, .331, -.562), (.139, .233, -.560), (.137, .240, -.440)): [putar(np.array(q) * [s, 1, 1] - [s * .002, 0, 0], (s, 0, 0), [(0, .0085), (.004, .008), (.004, .0045), (.002, .004), (.002, 1e-9)], RANGKA, 9, 'baut') for s in (1, -1)]
    kotak((.1372, .289, -.500), (.0008, .026, .085), 0, (.40, .40, .41, .5, 0), .0002, 'pelat_info'); [kotak((.1378, .289 + .0058 * i, -.500), (.0006, .0012, .078), 0, (.05, .05, .055, .5, 0), .0002, 'pelat_info') for i in (-1.5, -.5, .5, 1.5)]
    # shock absorber in the middle, red spring
    A_, B_ = np.array([-.010, .590, -.335]), np.array([-.010, .392, -.378]); d = (B_ - A_) / np.linalg.norm(B_ - A_); L = np.linalg.norm(B_ - A_); q = lambda t, r: (*(A_ + d * t), r); pipa([q(-.03, .016), q(.012, .016)], RANGKA, 10, 'peredam'); pipa([q(0, .016), q(L - .03, .016)], KROM, 10, 'peredam'); pipa([q(.004, .029), q(.012, .029)], RANGKA, 14, 'peredam'); pipa([q(L - .040, .029), q(L - .030, .029)], BAJA, 14, 'peredam'); pipa([q(L - .034, .017), q(L + .03, .017)], RANGKA, 10, 'peredam')
    u = np.cross(d, [1., 0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u); n = 6 * 12; pipa([(*(A_ + d * (.014 + (L - .056) * i / n) + (u * np.cos(i * 2 * np.pi / 12) + v * np.sin(i * 2 * np.pi / 12)) * .0270), .0058) for i in range(n + 1)], PEGAS, 6, 'pegas'); kotak((-.010, .385, -.382), (.060, .040, .030), 0, RANGKA, .005, 'peredam')
    # rear caliper on the right with its hose; the belt and its little wheel on the left
    kotak((-.068, .352, -.612), (.040, .062, .070), 35, MESIN, .007, 'kaliper'); [putar((-.088, *c), (-1, 0, 0), [(0, .013), (.007, .012), (.009, .008), (.009, 1e-9)], MESIN, 12, 'kaliper') for c in ((.362, -.598), (.342, -.630))]; pipa([(*p, .0040) for p in kurva([(-.086, .375, -.590), (-.100, .400, -.540), (-.104, .37, -.42), (-.10, .36, -.30)], 4)], KARET, 5, 'selang')
    for s_ in (1, -1): balok([(.072, .315 + s_ * .028, -.255, .009, .0022), (.072, .250 + s_ * .134, -.653, .009, .0022)], KARET, 'sabuk', (1,))

# ---------- inner mudguard, plate carrier, indicators ----------
def flap():
    y, z = AB; R = []
    for q in np.linspace(38, 78, 7):  # inner mudguard, angle from straight ahead over the top
        t = np.radians(q); r, w = .262, .062; L = [(w * b, r - .050 * c) for b, c in zip((-1, -.96, -.6, 0, .6, .96, 1), (1, .3, .05, 0, .05, .3, 1))]; R.append([(p, y + g * np.sin(t), z + g * np.cos(t)) for p, g in L + [(p * .95, g - .004) for p, g in reversed(L)]])
    kulit(R, KASAR, 'spatbor_belakang')
    P = titik(a=(.052, .775, -.755), b=(.060, .768, -.840), c=(.068, .745, -.885), d=(.094, .700, -.905), e=(.096, .683, -.925), f=(.055, .667, -.935), g=(.050, .600, -.962), h=(.052, .555, -.978), i=(.046, .520, -.985), j=(.020, .474, -.990), a0=(0, .778, -.758), b0=(0, .772, -.845), c0=(0, .744, -.895), d0=(0, .704, -.928), f0=(0, .668, -.945), g0=(0, .600, -.972), h0=(0, .552, -.990), j0=(0, .470, -.992))
    licin(P, ['a0 a b b0', 'b0 b c c0', 'c0 c d d0', 'd0 d e f f0', 'f0 f g g0', 'g0 g h h0', 'h0 h i j j0'], PLASTIK, (0, .62, -.72), utuh=True, tekuk='b0-b c0-c d0-d f0-f h0-h', nama='flap', b=.003, tebal=.010, R=1.6, lembut=30)
    for s in (1, -1):
        lipat(cermin(titik(b=(.062, .764, -.838), c=(.070, .743, -.883), d=(.094, .698, -.903), m=(.110, .720, -.850), n=(.096, .688, -.800), a=(.066, .758, -.770)), s), ['a b c m n', 'c d m', 'd m n'], PLASTIK, (0, .70, -.80), b=.003, sisi=(1,), nama='flap'); [kotak((s * .044, .6865, -.9405), (.024, .007, .004), 40, HITAM, .001, 'flap')]
        # indicator on a short stalk
        pipa([(s * .064, .750, -.862, .013), (s * .082, .750, -.864, .012), (s * .086, .750, -.864, .009), (s * .102, .750, -.866, .009)], KASAR, 10, 'sein_belakang'); kulit([[(s * x, .750 + p * h, -.867 + q * w) for p, q in ((1, .5), (.6, 1), (-.6, 1), (-1, .5), (-1, -.7), (-.7, -1), (.7, -1), (1, -.7))] for x, w, h in ((.096, .014, .007), (.104, .018, .011), (.156, .017, .010), (.170, .010, .005))], PLASTIK, 'sein_belakang'); lipat({k: np.array(v_) * [s, 1, 1] for k, v_ in dict(a=(.106, .756, -.8900), b=(.160, .755, -.8890), c=(.160, .746, -.8890), d=(.106, .745, -.8900)).items()}, ['a b c d'], (.60, .46, .30, .18, 0), (s * .13, .75, -.85), b=.0015, tebal=.004, sisi=(1,), lapis=False, nama='sein_belakang')
    putar((0, .728, -.905), (0, .50, -.86), [(0, .030), (.008, .028), (.012, .020), (.012, 1e-9)], KASAR, 14, 'lampu_pelat'); kotak((0, .742, -.914), (.036, .006, .006), 30, SUSU, .001, 'lampu_pelat'); kotak((0, .560, -.9905), (.062, .038, .006), 12, RANGKA, .002, 'mata_kucing'); kotak((0, .560, -.9950), (.054, .030, .004), 12, MERAH, .001, 'mata_kucing')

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
    papan = (np.abs(x) > .165) & (y < .60) & (y > .24) & (z > -.35) & (z < .60) & (N[:, 1] > .4); campur(papan & plastik, .15 + .25 * n1, (.060, .056, .049), .80); campur(papan & ini(KARET), .5, (.050, .047, .042), .6)
    q = np.exp(-((z + .32) / .12) ** 2 - (x / .11) ** 2) * landai(.2, .8, atas); campur(jok_, .6 * q, (.036, .035, .034), .46); campur(ini(KARET) & (np.abs(x) > .24) & (y > 1.0), .35, (.030, .029, .028), .65)
    campur(ban & tapak, .70, (.042, .040, .037), .97); campur(ban & ~tapak, .12 * kotor, (.040, .036, .031)); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); campur(pelek, .12 * kotor, (.060, .050, .038), .75, .05); campur((gelap | plastik) & (rr < .19), .16 * kotor * (.4 + atas), (.085, .070, .052), .75, .1)
    td = bawah * kotor * (.03 + .09 * atas); td = np.where(cat, landai(.48, .18, y) * kotor * .16, td); td = np.where((z < -.80) & (y > .16) & (N[:, 1] < .3) & plastik, .20 * kotor * landai(.60, .3, y), td); campur((cat | plastik | gelap | logam | kilap) & (rr > .23), td, DEBU, .8, 0)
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
    lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_raya', [L], im, size); print('p_raya:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))

if __name__ == '__main__': bangun(); simpan()
