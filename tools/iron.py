# Builds the "Besi 883" (jalan-desa/assets/models/p_iron.glb and .jpg): a small air-cooled V-twin cruiser. Its base is "Harley Davidson Iron 883 2018" by e-restrepo1114 (CC BY 4.0,
# https://sketchfab.com/3d-models/harley-davidson-iron-883-2018-94c9d48a23a1407190e973001da63e50), read from downloads/kendaraan/iron883 (not in git: download it again if it is missing).
#
#   python -P tools/iron.py  and then  python -P tools/cat_motor.py iron          (--daftar: triangles per part, --potong: corners of the exhaust for modif.js, --miring: what touches the road first)
#
# Kept from the file: tank, frame, side covers, swing arm, shock absorbers, crankcase, air filter, clamps, fork legs with the front mudguard, rims, pulley, handlebar, grips, switches, levers, mirrors, lamp shell,
# instrument housing and cables. They have few triangles, so the curved ones are divided once along their own roundness (bulatkan()). All else is built here after photographs: tyres, brake discs, rear mudguard,
# tail lamp, plate holder, indicators, seat, cylinders with fins, rocker covers and push rods, exhaust, fork tubes and gaiters, headlamp, dial, belt, foot rests, pedals, side stand. No maker's name is on the bike.
# In metres, nose at +z, y = 0 at the road, +x the left side. A finish is (r, g, b in linear light, roughness, metalness).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X
from xsr import out, _isi, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, cincin, garis, arahkan
from satria import derau, landai, _campur

SUMBER = next((d for d in (os.path.join(kd.ROOT, *u, 'downloads', 'kendaraan', 'iron883') for u in ((), ('..', '..'))) if os.path.isdir(d)), None)  # the second place: from a worktree in .work
K = .23525; AD, AB = np.array([.3253, .7575]), np.array([.3253, -.7575]); R0 = .3253  # scale of the file, axles (y, z), radius of the tyres
CAT = (.040, .040, .042, .47, .33)  # the paint: matt black, a little lighter than the frame. Nothing else has this pair of roughness and metalness, tools/cat/iron.json asks for it
HITAM, RANGKA, MESIN, SIRIP, KNALPOT = (.013, .013, .014, .34, .25), (.012, .012, .013, .38, .2), (.017, .017, .018, .52, .35), (.021, .021, .022, .5, .45), (.022, .021, .021, .5, .5)
KARET, JOK, BAN, PLASTIK = (.013, .013, .013, .88, 0), (.0175, .017, .0168, .58, 0), (.027, .027, .027, .9, 0), (.015, .015, .016, .62, 0)
KROM, BAJA, ALU, GELAP, AMBER, MERAH, CERMIN = (.60, .61, .63, .13, .92), (.34, .34, .35, .36, .8), (.44, .44, .45, .30, .82), (.004, .004, .004, .9, 0), (.80, .27, .02, .13, 0), (.42, .008, .008, .13, 0), (.5, .55, .6, .05, 1)
NP, DASAR = 1024, .25  # picture size, neutral brightness (linear) of the worn tiles
PETAK = dict(tapak=(0, 0, 1024, 176), cakram=(0, 184, 320, 340), lampu=(330, 184, 590, 444), jam=(600, 184, 860, 444), putih=(872, 184, 1024, 444), cat=(0, 452, 1024, 760), umum=(0, 768, 1024, 1024))
PUTIH = X.PUTIH
di = lambda n, u, v: np.column_stack([PETAK[n][0] + 3 + np.asarray(u) * (PETAK[n][2] - PETAK[n][0] - 6), PETAK[n][1] + 3 + np.asarray(v) * (PETAK[n][3] - PETAK[n][1] - 6)]) / NP
def dua(f): [f(s) for s in (1, -1)]
def baut(L, r, mat=KROM, h=.004): [putar((x, y, z), (np.sign(x), 0, 0), [(-.001, r), (h, r * .85), (h, 1e-9)], mat, 6, 'baut') for x, y, z in L]
def hadap(p, n):  # an open patch: its faces look along n
    T = p['V'][p['F']]
    if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ np.array(n, float)).sum() < 0: p['F'] = p['F'][:, ::-1]
    return p

# ---------- parts of the file ----------
FILE = []
def baca():
    P, _ = kd.read(SUMBER); kd.turn(P, '-z')
    for p in P: V = p['V'] * K + [0, 2.85026 * K, .06 * K]; FILE.append(dict(V=V, F=p['F'], lab=kd.pieces(V, p['F'], .0002)))
def bulatkan(V, F, crease):  # divides every triangle in four; the new corners lie on the curve that the normals of the old ones describe (point-normal triangles), so outlines get rounder
    n = len(V); L = kd.halus(dict(V=V, N=np.zeros_like(V), UV=np.zeros((n, 2)), C=np.ones((n, 4)), RM=np.zeros((n, 2)), WH=np.zeros((n, 2)), F=F), crease); V, N, F = L['V'], L['N'], L['F']
    _, w = np.unique(np.round(V / .0004).astype(int), axis=0, return_inverse=True); w = w.ravel(); W = np.zeros((w.max() + 1, 3)); W[w] = V
    a = F[:, [0, 1, 2]].ravel(); b = F[:, [1, 2, 0]].ravel(); d = V[b] - V[a]; M = (V[a] + V[b]) / 2 - ((d * N[a]).sum(1)[:, None] * N[a] - (d * N[b]).sum(1)[:, None] * N[b]) / 8
    e = np.sort(np.column_stack([w[a], w[b]]), 1); _, k = np.unique(e, axis=0, return_inverse=True); k = k.ravel(); m = k.max() + 1; Q = np.column_stack([np.bincount(k, M[:, i], m) for i in range(3)]) / np.bincount(k, minlength=m)[:, None]  # one middle for all faces at an edge: no cracks
    k = k.reshape(-1, 3) + len(W); c = w[F]; return np.vstack([W, Q]), np.vstack([np.column_stack(t) for t in ((c[:, 0], k[:, 0], k[:, 2]), (k[:, 0], c[:, 1], k[:, 1]), (k[:, 2], k[:, 1], c[:, 2]), (k[:, 0], k[:, 1], k[:, 2]))])
def ambil(i, mat, j=None, halus=0, crease=48, roda=None, nama=None, geser=None, buang=None):  # part i of the file, or its pieces j; buang(middle of the triangle): which triangles are left out
    p = FILE[i]; F = p['F'] if j is None else p['F'][np.isin(p['lab'][p['F'][:, 0]], j)]
    if buang: F = F[~buang(p['V'][F].mean(1))]
    u, f = np.unique(F, return_inverse=True); V, F = p['V'][u].copy(), f.reshape(-1, 3)
    if geser: V = geser(V)
    for _ in range(halus): V, F = bulatkan(V, F, crease)
    out.append(dict(name=nama or f'berkas{i}', V=V, F=F, mat=mat, UV=np.tile(PUTIH, (len(V), 1)), roda=roda)); return out[-1]

# ---------- wheels ----------
def ban(ax, w, rp, n, nama):  # w: half the width, rp: radius at the rim; n: how often the tread goes round
    y, z = ax; k = 56; H = R0 - rp; prof = [(-w * .35, rp - .002), (-w * .80, rp - .003), (-w * .86, rp + .004), (-w * .98, rp + .38 * H), (-w, rp + .55 * H), (-w * .955, rp + .73 * H)]; tap = [(a * w, rp + b * H) for a, b in ((-.955, .73), (-.80, .865), (-.56, .945), (-.28, .985), (0, 1), (.28, .985), (.56, .945), (.80, .865), (.955, .73))]
    for s in (1, -1):
        L = [(x * s, r) for x, r in prof]; m = len(L); V = [[x, y + r * np.sin(t), z + r * np.cos(t)] for t in np.arange(k + 1) * 2 * np.pi / k for x, r in L]; p = _isi(nama, V, [q for i in range(k) for j in range(m - 1) for a in [i * m + j] for q in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])], BAN); arahkan(p, y, z, 0); p['roda'] = ax
    V, F, U = [], [], []; m = len(tap); per = k // n; s_ = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(tap, tap[1:])])]); s_ /= s_[-1]
    for i in range(n):
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / k; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in tap]; U += list(di('tapak', np.full(m, q / per), s_))
        o = i * (per + 1) * m; F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    p = _isi(nama, V, F, (.036, .036, .035, .9, 0), U); arahkan(p, y, z, 1); p['roda'] = ax
def cakram(ax, x, R, r, tebal=.0045, n=44):  # a brake disc; its holes are in the picture, four segments to a tile
    V, F, U = [], [], []; p = lambda q, t, xx: [xx, ax[0] + q * np.sin(t), ax[1] + q * np.cos(t)]; W = lambda u, v: list(di('cakram', u, v))
    for i in range(n):
        t0, t1 = i * 2 * np.pi / n, (i + 1) * 2 * np.pi / n; u0, u1 = (i % 4) / 4, (i % 4 + 1) / 4
        for Q, T in (([p(r, t0, x), p(R, t0, x), p(R, t1, x), p(r, t1, x)], W([u0, u0, u1, u1], [1, 0, 0, 1])), ([p(r, t1, x - tebal), p(R, t1, x - tebal), p(R, t0, x - tebal), p(r, t0, x - tebal)], W([u1, u1, u0, u0], [1, 0, 0, 1])), ([p(R, t0, x), p(R, t0, x - tebal), p(R, t1, x - tebal), p(R, t1, x)], [PUTIH] * 4), ([p(r, t1, x), p(r, t1, x - tebal), p(r, t0, x - tebal), p(r, t0, x)], [PUTIH] * 4)): o = len(V); V += Q; U += T; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
    _isi('cakram', V, F, (.42, .42, .43, .3, .85), U)['roda'] = ax
def roda():
    ban(AD, .0525, .2475, 7, 'ban_depan'); ban(AB, .0765, .2145, 7, 'ban_belakang'); ambil(14, HITAM, roda=AD, nama='pelek_depan'); ambil(42, KROM, roda=AD, nama='pelek_depan'); ambil(8, HITAM, [2], roda=AB, nama='pelek_belakang')
    for i in range(9): a = np.radians(90 + i * 40); q = np.array([np.sin(a), np.cos(a)]); dua(lambda s: putar((s * .0475, AB[0] + q[0] * .197, AB[1] + q[1] * .197), (s * .9, q[0] * .35, q[1] * .35), [(-.004, .0085), (.004, .0075), (.006, .004), (.006, 1e-9)], KROM, 6, 'pelek_belakang')); [p.update(roda=AB) for p in out[-2:]]
    cakram(AD, .0585, .146, .108); cakram(AB, .0935, .128, .088); i0 = len(out)
    for ax, x, r in ((AD, .056, .112), (AB, .091, .092)):  # dark carriers of the discs
        putar((x, *ax), (1, 0, 0), [(-.022, .036), (-.004, .05), (.003, .05), (.004, .03)], RANGKA, 20, 'dudukan')['roda'] = ax
        for i in range(5): a = i * 2 * np.pi / 5 + .3; q = [(p * np.cos(a + b) + ax[1], p * np.sin(a + b) + ax[0]) for p, b in ((.042, -.30), (r, -.13), (r, .13), (.042, .30))]; lempeng(q, x - .003, x + .003, RANGKA, .001, 'dudukan')['roda'] = ax; putar((x + .003, ax[0] + (r - .008) * np.sin(a), ax[1] + (r - .008) * np.cos(a)), (1, 0, 0), [(0, .007), (.004, .006), (.004, 1e-9)], KROM, 6, 'dudukan')['roda'] = ax
    putar((-.03, *AD), (-1, 0, 0), [(0, .03), (.03, .03), (.035, .024), (.035, 1e-9)], RANGKA, 16, 'dudukan')['roda'] = AD
    # belt drive on the right: pulley of the file, the belt as a band, its front end under the cover
    ambil(49, MESIN, roda=AB, nama='gir'); a0, r0, a1, r1 = AB, .154, np.array([.312, -.185]), .046; t = np.linspace(-np.pi / 2, np.pi / 2, 15); P = [(a0[0] + r0 * np.sin(q), a0[1] - r0 * np.cos(q)) for q in t] + [(a1[0] + r1 * np.sin(q), a1[1] + r1 * np.cos(q)) for q in t[::-2]]; P = np.array(P); c = P.mean(0); I = P + (c - P) / np.linalg.norm(P - c, axis=1)[:, None] * .005; m = len(P)
    kulit([[(x, *q) for q in Q] for Q, x in ((I, -.0885), (P, -.0885), (P, -.0665), (I, -.0665), (I, -.0885))], KARET, 'sabuk'); p = out[-1]; p['F'] = p['F'][:-2 * m]  # an open ring, without the lids of kulit()
    ambil(8, HITAM, [1, 0, 3], nama='tutup_sabuk'); ambil(9, KROM, nama='as')

# ---------- fork, handlebar, lamps ----------
GZ = lambda y: .5402 - .597 * (y - .697)  # the middle of the fork tubes
def depan():
    ambil(15, HITAM, [1, 2], 1, nama='segitiga'); ambil(15, HITAM, [0], nama='kaki_garpu', buang=sayap); ambil(15, CAT, [0], 1, nama='spatbor_depan', buang=lambda c: ~sayap(c)); ambil(18, AMBER, nama='reflektor'); ambil(39, MESIN, nama='pendingin'); ambil(15, RANGKA, [3], nama='pipa_rangka')
    G = lambda y, r, s: (s * .09, y, GZ(y), r)
    def f(s):
        pipa([G(.955, .017, s), G(.95, .0205, s), G(.62, .0205, s)], KROM, 14, 'garpu'); L = []
        for i in range(8): y = .757 - i * .0158; L += [G(y, .0262, s), G(y - .0045, .0325, s), G(y - .0100, .0325, s)]
        pipa(L + [G(.6300, .0262, s)], KARET, 12, 'karet_garpu'); pipa([G(.768, .024, s), G(.766, .029, s), G(.756, .029, s)], RANGKA, 12, 'garpu')
        # indicator: a bullet with an amber glass
        c = np.array([s * .15, .985, .40]); R = lambda d, r: [c + [r * np.cos(a), r * np.sin(a), d] for a in np.arange(14) * 2 * np.pi / 14]; kulit([R(-.030, .004), R(-.024, .015), (R(-.010, .0245)), R(.004, .0275), R(.012, .0275)], HITAM, 'sein'); kulit([R(.011, .0262), R(.016, .0255), R(.022, .019), R(.0245, .008)], AMBER, 'sein')
        pipa([(s * .125, .985, .39, .008), (s * .09, .972, .372, .008)], HITAM, 8, 'sein')
    dua(f)
    ambil(12, RANGKA, halus=1, nama='rangka'); ambil(11, (.09, .09, .09, .6, .3), nama='rangka')
    ambil(22, KARET, [0, 8], 1, nama='gagang'); ambil(22, PLASTIK, [1, 7], 1, nama='sakelar'); ambil(22, KARET, [2, 5], nama='selang'); ambil(22, HITAM, [4], nama='dudukan_stang'); ambil(23, RANGKA, halus=1, nama='stang'); ambil(25, HITAM, [0, 3], 1, nama='tuas'); ambil(25, BAJA, [1, 2], nama='selang'); ambil(44, MESIN, nama='kaliper'); ambil(45, KARET, nama='selang'); ambil(20, KROM, nama='baut')
    pipa([(x, .974 + (.028 if abs(x) > .06 else .0), .372, .0128) for x in (-.05, 0, .05)], RANGKA, 10, 'stang')
    dua(lambda s: (kotak((s * .247, 1.052, .335), (.045, .012, .040), 0, HITAM, .003, 'sakelar'), kotak((s * .222, 1.032, .287), (.014, .010, .006), 0, (.30, .02, .015, .4, 0) if s < 0 else (.4, .4, .4, .4, 0), .002, 'sakelar'), kotak((s * .222, 1.018, .284), (.018, .008, .006), 0, (.25, .25, .25, .4, 0), .002, 'sakelar')))
    ambil(27, HITAM, halus=1, nama='spion'); ambil(26, CERMIN, nama='cermin', geser=lambda V: V + [0, 0, -.0012])
    # headlamp: the shell of the file, a bright rim, and a glass face from the picture that is domed a little
    ambil(47, HITAM, halus=1, nama='lampu', buang=lambda c: c[:, 2] > .4985); ambil(48, CAT, halus=1, nama='lampu_atas')
    o, ax = np.array([0, .9245, .497]), np.array([0, -.02, 1.]); ax /= np.linalg.norm(ax); putar(o, ax, [(-.03, .085), (.004, .0885), (.012, .0885), (.017, .085), (.017, .081), (.010, .0795)], KROM, 28, 'lampu'); v = np.cross(ax, [1., 0, 0]); v *= np.sign(v[1]); V, U, F = [o + ax * .021], [(.5, .5)], []; n = 28
    for r, d in ((.032, .0195), (.060, .0155), (.0805, .0105)): V += [o + ax * d + np.array([1., 0, 0]) * r * np.cos(t) + v * r * np.sin(t) for t in np.arange(n) * 2 * np.pi / n]; U += [(.5 - .5 * r / .0805 * np.cos(t), .5 - .5 * r / .0805 * np.sin(t)) for t in np.arange(n) * 2 * np.pi / n]
    F += [[0, 1 + (i + 1) % n, 1 + i] for i in range(n)] + [q for j in range(2) for i in range(n) for a, b in [(1 + j * n + i, 1 + j * n + (i + 1) % n)] for q in ([a, b, a + n], [b, b + n, a + n])]; U = np.array(U); hadap(_isi('kaca_lampu', V, F, (1, 1, 1, .06, 0), di('lampu', U[:, 0], U[:, 1])), ax)
    # instrument: the housing of the file, a rim and the dial
    ambil(41, HITAM, halus=1, nama='jam'); o = np.array([0, 1.0745, .3895]); n_ = np.array([0, .335, -.942]); n_ /= np.linalg.norm(n_); putar(o, n_, [(-.006, .0525), (.004, .0525), (.0065, .050), (.0065, .0465), (.002, .0455)], HITAM, 26, 'jam'); v = np.cross(n_, [1., 0, 0]); v *= np.sign(v[1]); T = np.arange(26) * 2 * np.pi / 26; V = [o + n_ * .0028] + [o + n_ * .0028 + np.array([1., 0, 0]) * .0462 * np.cos(t) + v * .0462 * np.sin(t) for t in T]; hadap(_isi('muka_jam', V, [[0, 1 + i, 1 + (i + 1) % 26] for i in range(26)], (1, 1, 1, .22, 0), di('jam', np.r_[.5, .5 - .5 * np.cos(T)], np.r_[.5, .5 - .5 * np.sin(T)])), n_)
def sayap(c):  # which triangles of the fork part are the front mudguard: round the wheel, between the legs
    r = np.hypot(c[:, 1] - AD[0], c[:, 2] - AD[1]); return (np.abs(c[:, 0]) < .0705) & (r > .318) & (r < .40)

# ---------- tank, seat, tail ----------
def dudukan(c): return ((c[:, 1] < .7505 + .126 * c[:, 2]) & (c[:, 2] > -.02)) | ((c[:, 2] > .247 + .5 * (c[:, 1] - .80)) & (c[:, 1] < .872))  # which triangles of the tank part are its brackets under and in front of it: black, not paint
def badan():
    ambil(19, CAT, halus=1, crease=70, nama='tangki', buang=dudukan); ambil(19, HITAM, nama='dudukan_tangki', buang=lambda c: ~dudukan(c)); o = np.array([0, .9885, .135]); ax = np.array([0, .972, -.235]); putar(o, ax, [(-.01, .033), (.006, .033), (.010, .030), (.0125, .022), (.013, 1e-9)], KROM, 24, 'tutup_tangki')
    ambil(3, HITAM, [1, 2], 0, 40, nama='tutup_samping'); ambil(4, KROM, nama='baut')
    # seat: a low saddle for one; five folds across its front, a raised rim behind
    top = garis([(-.655, .690), (-.645, .722), (-.625, .752), (-.60, .768), (-.575, .772), (-.54, .757), (-.50, .728), (-.45, .710), (-.41, .710), (-.36, .724), (-.30, .752), (-.24, .778), (-.205, .789), (-.188, .780), (-.180, .755)]); bot = garis([(-.655, .682), (-.60, .650), (-.54, .632), (-.45, .625), (-.38, .626), (-.28, .642), (-.18, .662)]); wid = garis([(-.655, .092), (-.64, .112), (-.60, .131), (-.55, .139), (-.48, .137), (-.42, .125), (-.35, .100), (-.28, .080), (-.21, .068), (-.18, .060)])
    lipat = [-.225, -.268, -.311, -.354, -.397]; zz = sorted(set(np.round(np.r_[np.linspace(-.655, -.60, 6), np.linspace(-.60, -.41, 12), np.linspace(-.41, -.18, 9), [q + d for q in lipat for d in (-.012, -.005, 0, .005, .012)]], 4))); a = np.radians([-150, -90, -30, -8, 8, 24, 40, 58, 76, 90, 104, 122, 140, 156, 172, 188]); R = []; lumat = lambda f, z: np.mean([f(z + d) for d in np.linspace(-.012, .012, 5)]) if -.63 < z < -.2 else f(z)
    for z in zz:
        t, b, w = lumat(top, z), lumat(bot, z), lumat(wid, z); c = b + .46 * (t - b); al = max(np.exp(-((z - q) / .0052) ** 2) for q in lipat) * .0062; cs, sn = np.cos(a), np.sin(a); y = np.where(sn > 0, c + (t - c) * np.abs(sn) ** (2 / 2.7), c - (c - b) * np.abs(sn) ** .6); x = w * np.sign(cs) * np.abs(cs) ** (2 / 2.7)
        cekung = .016 * np.exp(-((z + .455) / .10) ** 2); y = y + cekung * ((x / w) ** 2 - .55) * (sn > .3) - al * np.clip(sn * 1.7 - .3, 0, 1) - .0065 * np.exp(-((z + .485 + .06 * (np.abs(x) / w) ** 2) / .0065) ** 2) * (sn > .15); R.append(np.column_stack([x, y, np.full(len(a), z)]))
    kulit(R, JOK, 'jok')
    # rear mudguard: round over the tyre, short, its skirt runs out towards the tip
    R = []; t = np.radians(np.linspace(-90, 90, 15))
    for d in np.linspace(137, 52, 26):
        q = np.radians(d); r = np.interp(d, [52, 80, 100, 137], [.412, .400, .390, .381]); w = .1135 * np.interp(d, [52, 120, 133, 137], [1, 1, .97, .93]); D = np.interp(d, [52, 95, 118, 130, 137], [.135, .125, .100, .070, .045]); e = np.abs(np.sin(t)) ; luar = [(w * np.sign(np.sin(p)) * abs(np.sin(p)) ** .80, r - D * (1 - abs(np.cos(p)) ** .62)) for p in t]; R.append([(x, AB[0] + g * np.sin(q), AB[1] + g * np.cos(q)) for x, g in luar + [(x * .965, g - .0045) for x, g in luar[::-1]]])
    kulit(R, CAT, 'spatbor_belakang')
    for x, d in ((.0, 100), (.0, 112)): q = np.radians(d); r = .3885; putar((x, AB[0] + r * np.sin(q), AB[1] + r * np.cos(q)), (0, np.sin(q), np.cos(q)), [(-.002, .007), (.003, .006), (.004, 1e-9)], KROM, 8, 'baut')
    # tail lamp under the tip: a black tub, a bright rim, a red glass with ribs over a darker ground
    q = np.radians(134); c = np.array([0, AB[0] + .362 * np.sin(q), AB[1] + .362 * np.cos(q)]); ax = np.array([0, -.10, -1.]); ax /= np.linalg.norm(ax); v = np.array([0, 1., -.10]); v /= np.linalg.norm(v)
    ring = lambda w, h, d: [c + np.array([1., 0, 0]) * a + v * b + ax * d for a, b in cincin(w, h, 20, 3.4)]
    kulit([ring(.040, .012, -.030), ring(.056, .020, -.012), ring(.060, .0225, .012), ring(.0605, .0225, .020), ring(.057, .0195, .0215)], HITAM, 'lampu_belakang'); kulit([ring(.0555, .0185, .018), ring(.0555, .0185, .026), ring(.052, .0155, .0305), ring(.040, .009, .032)], MERAH, 'lampu_belakang')
    for i in range(-4, 5): kotak(c + [i * .0112, 0, 0] + ax * .0305, (.0018, .024 if abs(i) < 4 else .016, .004), 0, (.20, .003, .003, .3, 0), .0006, 'lampu_belakang')
    kotak(c + ax * .0325, (.030, .010, .003), 0, (.75, .10, .08, .10, .2), .001, 'lampu_belakang')
    # plate holder: two small arms and a plate behind the wheel
    dua(lambda s: pipa([(s * .035, .575, -1.005, .006), (s * .035, .548, -1.055, .006), (s * .035, .515, -1.083, .006)], HITAM, 6, 'dudukan_plat')); lempeng([(-1.124, .420), (-1.085, .533), (-1.080, .532), (-1.119, .419)], -.09, .09, HITAM, .001, 'dudukan_plat')
    def f(s):  # indicators: bullets on short arms, a red reflector on the strut
        c = np.array([s * .176, .609, -.905]); R = lambda d, r: [c + [r * np.cos(a), r * np.sin(a), -d] for a in np.arange(14) * 2 * np.pi / 14]; kulit([R(-.044, .003), R(-.036, .011), (R(-.018, .0205)), R(.0, .0255), R(.010, .0262)], HITAM, 'sein'); kulit([R(.009, .0248), R(.014, .024), R(.020, .017), R(.0225, .007)], MERAH, 'sein'); pipa([(s * .135, .609, -.885, .0085), (s * .158, .609, -.90, .0085)], HITAM, 8, 'sein')
        lempeng(bulat([(-.90, .600), (-.893, .620), (-.62, .628), (-.50, .622), (-.50, .598), (-.62, .592)], .006), s * .112, s * .1235, HITAM, .002, 'penyangga'); lempeng(bulat([(-.800, .601), (-.800, .616), (-.690, .618), (-.690, .603)], .003), s * .1235, s * .1262, MERAH, .001, 'reflektor'); baut([(s * .1235, y, z) for y, z in ((.609, -.86), (.612, -.65), (.610, -.53))], .008, KROM)
    dua(f)

# ---------- engine ----------
def mesin():
    ambil(37, MESIN, crease=40, nama='karter'); ambil(35, KROM, [j for j in range(40) if j in (5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17) or j >= 30], nama='baut'); ambil(34, MESIN, [2], nama='karter'); ambil(36, RANGKA, nama='selang')
    ambil(34, HITAM, [0], 1, nama='filter'); ambil(35, KROM, [4], nama='filter'); putar((-.108, .580, .077), (-1, 0, 0), [(-.03, .070), (-.028, .100), (.0, .100)], MESIN, 28, 'filter')
    for i, y in enumerate((-.052, -.036, -.020, .020, .036, .052)): w = np.sqrt(.074 ** 2 - y * y); lempeng(bulat([(.077 - w, .580 + y - .0045), (.077 + w, .580 + y - .0045), (.077 + w, .580 + y + .0045), (.077 - w, .580 + y + .0045)], .004), -.158, -.1665, HITAM, .002, 'filter', False)
    putar((-.111, .580, .077), (1, 0, 0), [(0, .100), (.001, 1e-9)], MESIN, 28, 'filter'); putar((-.149, .580, .077), (-1, 0, 0), [(0, .080), (.001, 1e-9)], GELAP, 24, 'filter'); putar((-.158, .580, .077), (-1, 0, 0), [(0, .011), (.007, .010), (.008, 1e-9)], KROM, 12, 'filter')
    O = np.array([.075, .299])
    for a in (-1, 1):  # a = -1: the rear cylinder; both lean 22.5 degrees away from the middle
        sd = a * 22.5; t = np.radians(sd); d = lambda h, f=0, x=0: (x, O[1] + h * np.cos(t) - f * np.sin(t), O[0] + h * np.sin(t) + f * np.cos(t)); k = lambda h, s, mat, b=.003, nama='silinder', f=0, x=0: kotak(d(h, f, x), s, sd, mat, b, nama)
        k(.225, (.096, .20, .098), MESIN); [k(.150 + i * .0142, (.126 - .0012 * abs(i - 5), .0046, .121 - .001 * abs(i - 5)), SIRIP, .0011, 'sirip') for i in range(11)]
        k(.318, (.112, .032, .112), MESIN); [k(.311 + i * .0125, (.132, .0046, .140), SIRIP, .0011, 'sirip') for i in range(3)]
        k(.352, (.136, .018, .196), KROM, .004, 'kepala_silinder'); k(.375, (.132, .032, .190), HITAM, .006, 'tutup_klep'); k(.396, (.118, .022, .168), HITAM, .008, 'tutup_klep'); k(.405, (.030, .012, .120), HITAM, .004, 'tutup_klep')
        baut([(s * .066, *d(.375, f)[1:]) for s in (1, -1) for f in (-.075, 0, .075)], .0062, KROM, .003); baut([(.056, *d(.33, f)[1:]) for f in (-.035, .035)], .007, BAJA, .006)
        for f0, f1 in ((-.034, -.030), (.030, .034)):  # push rods in chrome tubes, on the right side only
            e, g = d(.115, f0 * .8, -.078), d(.342, f1, -.070); u = lambda q, r: (*(np.array(e) + (np.array(g) - np.array(e)) * q), r); pipa([u(0, .0145), u(.10, .0145), u(.105, .0100), u(.52, .0100), u(.525, .0118), u(.60, .0118), u(.605, .0100), u(.93, .0100), u(.935, .0135), u(1, .0135)], KROM, 10, 'batang_klep')
        kotak((-.082, *d(.112)[1:]), (.036, .020, .082), sd, KROM, .003, 'batang_klep'); pipa([(*d(.33, 0, .060), .008), (*d(.335, 0, .082), .008), (*d(.36, a * .02, .092), .006), (.05, .69, .078 + a * .04, .0045)], KARET, 8, 'kabel_busi'); putar(d(.33, 0, .056), (1, 0, 0), [(0, .013), (.010, .013), (.012, .009)], BAJA, 6, 'kabel_busi')
    putar((-.02, .565, .075), (-1, 0, 0), [(0, .032), (.05, .032), (.055, .045), (.075, .045)], MESIN, 16, 'karburator'); kotak((.012, .568, .075), (.075, .060, .058), 0, MESIN, .006, 'karburator')
    # right: the timing cover; left: the round chrome cover, the small inspection lid
    putar((-.118, .3215, .069), (-1, 0, 0), [(0, .0385), (.005, .0385), (.008, .035), (.008, .024), (.0055, .022), (.0055, 1e-9)], ALU, 26, 'tutup_mesin'); baut([(-.1262, .3215 + .029 * np.sin(q), .069 + .029 * np.cos(q)) for q in np.arange(5) * 1.2566], .004, BAJA, .002)
    putar((.097, .266, -.1415), (1, 0, 0), [(0, .092), (.010, .091), (.015, .087), (.018, .078), (.020, .055), (.021, 1e-9)], KROM, 36, 'tutup_mesin'); baut([(.1155, .266 + .080 * np.sin(q), -.1415 + .080 * np.cos(q)) for q in np.arange(6) * np.pi / 3 + .3], .0052, BAJA, .003); lempeng(bulat([(.045, .305), (.045, .332), (.105, .332), (.105, .305)], .008), .092, .1015, KROM, .002, 'tutup_mesin')
    # foot rests, brake pedal on the right, gear lever on the left
    def f(s):
        z, y = .045, .292; lempeng(bulat([(z - .035, y - .025), (z - .03, y + .02), (z + .03, y + .018), (z + .045, y - .03)], .012), s * .098, s * .150, RANGKA, .005, 'pijakan'); pipa([(s * .145, y, z, .011), (s * .175, y, z, .012), (s * .177, y, z, .0165), (s * .282, y + .004, z, .0165), (s * .288, y + .004, z, .012)], KARET, 10, 'pijakan'); [putar((s * x, y + .002, z), (s, 0, 0), [(-.002, .0175), (.002, .0175)], HITAM, 10, 'pijakan') for x in (.195, .215, .235, .255)]
        L = [(s * .152, y - .02, z + .02), (s * .158, y - .035, z + .07), (s * .162, y + (-.012 if s < 0 else .008), z + .145), (s * .165, y + (.002 if s < 0 else .018), z + .175)]; pipa([(*q, .0068) for q in L], HITAM, 8, 'pedal'); kotak((s * .185, L[-1][1] + .006, L[-1][2] + .002), (.055, .012, .036 if s < 0 else .016), 0, KARET if s < 0 else KARET, .004, 'pedal')
    dua(f)
    pipa([(.10, .165, -.10, .012), (.125, .150, -.16, .011), (.138, .142, -.33, .0095), (.146, .144, -.36, .0095)], RANGKA, 8, 'standar')  # side stand, folded back
    putar((.066, .478, .075), (1, 0, 0), [(0, .044), (.012, .046), (.022, .040), (.028, .026), (.029, 1e-9)], HITAM, 24, 'klakson'); putar((.092, .478, .075), (1, 0, 0), [(0, .020), (.005, .018), (.006, 1e-9)], KROM, 16, 'klakson'); kotak((.05, .478, .075), (.04, .02, .05), 0, RANGKA, .003, 'klakson')

# ---------- exhaust: two short silencers on the right ----------
def knalpot():
    A = kurva([(-.02, .570, -.080), (-.070, .562, -.122), (-.118, .525, -.146), (-.146, .465, -.168), (-.162, .395, -.206), (-.172, .325, -.268), (-.182, .275, -.340), (-.190, .254, -.420)], 4); pipa([(*q, .0215) for q in A], KNALPOT, 12, 'pipa_knalpot')
    B = kurva([(-.02, .575, .250), (-.066, .565, .286), (-.106, .530, .312), (-.130, .465, .332), (-.140, .385, .341), (-.143, .300, .330), (-.146, .228, .275), (-.150, .200, .190), (-.153, .197, .090)], 4); pipa([(*q, .0215) for q in B], KNALPOT, 12, 'pipa_knalpot')
    for P in (A, B): d = P[1] - P[0]; putar(P[2], d, [(-.006, .030), (.006, .030), (.007, .022)], BAJA, 12, 'pipa_knalpot')
    for P, L in ((A, (9, 11, 13, 15)), (B, (10, 12, 14, 16, 18))):  # the holes of the heat shields
        for i in L: d = P[i + 1] - P[i - 1]; d /= np.linalg.norm(d); n = np.array([-1., .0, .25]); n -= d * (n @ d); n /= np.linalg.norm(n); putar(P[i] + n * .0212, n, [(.0008, .0062), (.0008, 1e-9)], GELAP, 9, 'pipa_knalpot')
    for a, b, r, T in (((-.190, .254, -.400), (-.205, .238, -.985), .0465, (.105, .50, .585)), ((-.153, .197, .110), (-.158, .184, -.430), .0475, (.095, .45, .54))):
        a, b = np.array(a), np.array(b); l = np.linalg.norm(b - a); d = (b - a) / l; q = lambda t, r_: (*(a + d * t), r_); p = pipa([q(-.008, .026), q(.018, .026), q(.022, .0245), q(T[0] - .006, r - .0022), q(T[0], r), q(T[1], r), q(T[1] + .004, r - .003), q(l - .004, .0335), q(l, .0325), q(l, .0275), q(l - .05, .0265)], KNALPOT, 20, 'knalpot'); p['F'] = p['F']; p['lepas'] = 1
        p = putar(a + d * (l - .045), d, [(0, .0272), (.001, 1e-9)], GELAP, 16, 'knalpot'); p['lepas'] = 1; p = putar(a + d * (T[0] + .14), d, [(-.007, r + .0005), (-.006, r + .0022), (.006, r + .0022), (.007, r + .0005)], RANGKA, 20, 'knalpot'); p['lepas'] = 1
    pipa([(-.11, .165, .18, .008), (-.118, .150, .05, .008), (-.118, .150, -.25, .008), (-.13, .205, -.36, .008)], RANGKA, 6, 'dudukan_knalpot'); kotak((-.160, .275, -.62), (.012, .06, .03), 0, RANGKA, .002, 'dudukan_knalpot')
def belakang(): ambil(2, RANGKA, nama='lengan'); ambil(29, RANGKA, nama='sokbreker'); ambil(30, BAJA, nama='sokbreker'); ambil(28, HITAM, nama='per')

# ---------- wear: broad wear in the corner colours, fine wear in two tiles of the picture ----------
def aus(L):
    F0 = L['F']; P = L['V'][F0]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); s = fn / np.maximum(fn.max(1), 1e-12)[:, None]; b0 = np.column_stack([L['C'][:, :3], L['RM']]); besar = np.abs(b0[F0[:, 0]] - np.array(CAT)).max(1) < 2e-3
    sb = np.where(besar & (s[:, 0] > .5), 0, np.where(besar & (s[:, 1] >= s[:, 2]), 1, np.where(besar, 2, 3)))  # the paint: the axis along which a face looks at its tile is chosen per face, the corners are split there; other parts take one axis per piece
    t = np.repeat(sb, 3); _, i, j = np.unique(np.column_stack([F0.ravel(), t]), axis=0, return_index=True, return_inverse=True); L = {k: a if k == 'F' else a[F0.ravel()[i]] for k, a in L.items()}; F = L['F'] = j.reshape(-1, 3); sb = t[i]
    V, N, C, RM = L['V'], L['N'], L['C'].copy(), L['RM']; x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); Q, M = RM[:, 0].copy(), RM[:, 1].copy(); polos = np.abs(L['UV'] - PUTIH).max(1) < 1e-6
    ini = lambda *ms: np.any([np.abs(B - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, Q, M, s, t, c, k, m); n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.105, .092, .074]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.52, .16, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]  # above 0 in hollows, below 0 on edges
    cat, hitam, mesin, sirip, pipa_, krom, logam, karet, jok, ban_ = ini(CAT), ini(HITAM, PLASTIK), ini(MESIN, RANGKA), ini(SIRIP), ini(KNALPOT), ini(KROM), ini(BAJA, ALU), ini(KARET), ini(JOK), ini(BAN); tapak = ~polos & (L['UV'][:, 1] < PETAK['tapak'][3] / NP); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); roda_ = L['WH'][:, 0] > 0
    campur(hitam & ~roda_, landai(.03, .25, -lek) * (.10 + .45 * n2), (.055, .054, .052), .45); campur(mesin, .15 + .25 * n1, (.024, .0235, .023), .58); campur(mesin | sirip, landai(.03, .22, -lek) * landai(.35, .75, n2) * .55, (.075, .074, .072), .42, .5); campur(sirip, .25 * kotor * atas, DEBU * .6, .8, .1)
    # exhaust: the bends by the cylinders bronzed and blued by the heat under the black, the rest dull with road dirt; a rubbed patch where the boot touches
    panas = landai(.40, .58, y); campur(pipa_, panas * (.22 + .35 * n2), (.060, .036, .022), .55, .45); campur(pipa_, np.exp(-((y - .44) / .05) ** 2) * (.2 + .4 * n1), (.030, .026, .040), .42, .5); campur(pipa_, landai(.32, .14, y) * .20 * kotor, DEBU, .75, .2); campur(pipa_, landai(.05, .25, -lek) * landai(.45, .75, n2) * .5, (.10, .095, .09), .42, .5)
    campur(krom, .10 + .22 * n1 * bawah, (.36, .34, .31), .30); campur(krom, landai(.02, .22, lek) * .5 * bawah, (.10, .085, .065), .6, .4); campur(logam, .25 + .35 * n1, (.18, .175, .165), .55, .6)
    q = np.exp(-((z + .43) / .10) ** 2 - (x / .10) ** 2) * landai(.2, .8, atas); campur(jok, np.clip(.8 * q, 0, 1), (.040, .038, .036), .40); campur(jok, landai(.25, .02, atas) * .3 * n1, (.036, .032, .027), .75); campur(jok, landai(.03, .2, lek) * .5, (.008, .008, .008), .8); campur(karet & (np.abs(x) > .15), .5, (.036, .035, .033), .62)
    campur(ban_, .30 * kotor, (.036, .034, .031)); campur(tapak, .65, (.058, .054, .049), .97); campur(roda_ & ini(HITAM), .30 * kotor * (.5 + .5 * landai(.09, .2, rr)), (.050, .043, .035), .7, .15)
    td = bawah * kotor * (.11 + .22 * atas); td = np.where(cat, 0, td); campur((hitam | mesin | sirip | logam) & ~roda_, td, DEBU, .85, .05); campur((z < -.7) & (y > .45) & (N[:, 1] < -.2) & (hitam | cat), .4 * kotor, DEBU * .8, None, None)
    # the paint keeps its roughness and metalness (the colour menu knows it by them); it only gets its place in the picture
    U = L['UV'].copy(); U[polos] = di('putih', .5, .5)[0]; umum = polos & (hitam | mesin | sirip | pipa_ | jok | karet | ban_ | logam); P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(883); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True])
    for i in range(len(batas) - 1):
        for t in range(4):
            q = urut[batas[i]:batas[i + 1]]; q = q[(umum | cat)[q] & (sb[q] == t)]
            if not len(q): continue
            A = V[q]; k = t if t < 3 else besar[kep[q[0]]]; lap = cat[q[0]]; x0, y0, x1, y1 = PETAK['cat' if lap else 'umum']; f = 0 if lap else .35; s = np.column_stack([(A[:, 2] + f * A[:, 0], -A[:, 1] + f * A[:, 0]), (A[:, 2] + f * A[:, 1], A[:, 0] + f * A[:, 1]), (A[:, 0] + f * A[:, 2], -A[:, 1] + f * A[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena = umum | (cat & polos); W[kena] /= DASAR; C[:, :3] = W; print('wear: corners in the tiles', int(kena.sum()), 'of', len(V)); return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([Q, M])}

def gambar():  # every random number comes from one seed
    n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(1957); lin = lambda im: np.where((q := np.asarray(im, float)[..., :3] / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4)
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar=1.):  # scratches: (x, y, length, angle, strength) in pixels
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    def kanvas(nm, k=4): x0, y0, x1, y1 = PETAK[nm]; im = Image.new('RGB', ((x1 - x0) * k, (y1 - y0) * k), (0, 0, 0)); return im, ImageDraw.Draw(im), im.width, im.height
    def taruh(nm, im): x0, y0, x1, y1 = PETAK[nm]; G[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))
    # tread: long slanted grooves from both shoulders, two repeats on the tile
    im, d, W, H = kanvas('tapak'); d.rectangle((0, 0, W, H), fill=(228, 228, 228)); t = (62, 62, 62)
    for i in range(-1, 5):
        for s, o in ((1, 0), (-1, W / 8)):
            Y = lambda v: H / 2 + s * v * H / 2; x = i * W / 4 + o; d.line([(x, Y(.10)), (x + W * .035, Y(.42)), (x + W * .055, Y(.72)), (x + W * .060, Y(1.0))], fill=t, width=int(W * .0105), joint='curve'); d.line([(x + W * .125, Y(.30)), (x + W * .150, Y(.55)), (x + W * .160, Y(.80)), (x + W * .162, Y(.98))], fill=t, width=int(W * .008), joint='curve'); d.line([(x - W * .012, Y(-.06)), (x + W * .012, Y(.18))], fill=t, width=int(W * .008))
    taruh('tapak', im); im, d, W, H = kanvas('cakram'); d.rectangle((0, 0, W, H), fill=(235, 235, 235))
    for u, v in ((.125, .22), (.125, .75), (.375, .48), (.625, .22), (.625, .75), (.875, .48), (.25, .85), (.75, .85), (.25, .12), (.75, .12)): r = W * .024; d.ellipse((u * W - r, v * H - r * 1.25, u * W + r, v * H + r * 1.25), fill=(20, 20, 20))
    for i in range(26): v = g.random() * H; d.line([(0, v), (W, v)], fill=(205, 205, 205), width=3)
    taruh('cakram', im)
    # headlamp: a bowl with flutes, the bulb with its cap, darker towards the bottom; the bright line of the glass at the edge
    x0, y0, x1, y1 = PETAK['lampu']; h = y1 - y0; q = (np.arange(h) - h / 2 + .5) / (h / 2 - 3); xx, yy = np.meshgrid(q, -q); r = np.hypot(xx, yy); a = np.arctan2(yy, xx); T = .20 + .16 * landai(-.8, .8, yy) + .10 * np.cos(xx * 34) * landai(.25, .5, r) * landai(.98, .8, r) + .10 * np.cos(a * 16) * landai(.55, .25, r); T += .32 * np.exp(-((r - .74) / .10) ** 2) * (.5 + .5 * np.cos(a * 2 + .4)) + .20 * landai(.5, .95, yy); T *= 1 - .55 * np.exp(-((r - .27) / .035) ** 2); T = np.where(r < .23, .34 + .45 * landai(.23, .02, np.hypot(xx - .05, yy - .07)), T); T = np.where((np.abs(yy + .02) < .022) & (r < .6) & (r > .23), T * .5, T); T *= 1 - .75 * landai(.93, .985, r) * landai(1.02, .985, r); T = np.where(r > .985, .75, T); G[y0:y1, x0:x1] = np.clip(T, .02, 1)[..., None] * np.array([.97, 1, 1.04])
    # dial: black, white figures to 200 km/h, a red needle at rest, a small window for the distance, three warning lamps
    im, d, W, H = kanvas('jam'); d.rectangle((0, 0, W, H), fill=(9, 10, 12)); c = W / 2; ft = lambda k: ImageFont.load_default(int(W * k)); T = lambda a, r: (c + r * W * np.sin(np.radians(a)), c - r * W * np.cos(np.radians(a))); s = lambda v: -128 + v * 1.28; put = (232, 232, 224)
    def tulis(x, y, t, f, w=put): b = d.textbbox((0, 0), t, font=f); d.text((x - (b[0] + b[2]) / 2, y - (b[1] + b[3]) / 2), t, font=f, fill=w, stroke_width=2, stroke_fill=w)
    d.ellipse((c * .035, c * .035, W - c * .035, W - c * .035), outline=(120, 122, 126), width=int(W * .006))
    for v in range(0, 201, 5): d.line([T(s(v), .465), T(s(v), .400 if v % 20 == 0 else .43)], fill=put, width=int(W * (.013 if v % 20 == 0 else .006)))
    for v in range(0, 201, 20): tulis(*T(s(v), .325), str(v), ft(.078 if v < 100 else .066))
    tulis(c, c - .115 * W, 'km/h', ft(.058)); d.rectangle((c - .13 * W, c + .115 * W, c + .13 * W, c + .205 * W), fill=(118, 128, 112)); tulis(c, c + .160 * W, '018830', ft(.066), (16, 18, 16)); d.line([T(s(0) + 180, .06), T(s(0), .40)], fill=(226, 58, 30), width=int(W * .017)); d.ellipse((c - .045 * W, c - .045 * W, c + .045 * W, c + .045 * W), fill=(34, 35, 38)); [d.ellipse((c + q * W - .015 * W, c + .31 * W, c + q * W + .015 * W, c + .34 * W), fill=w) for q, w in ((-.07, (30, 120, 60)), (0, (40, 70, 140)), (.07, (140, 60, 20)))]
    taruh('jam', im)
    # tile of all other parts: soft blotches, specks, short scratches
    x0, y0, x1, y1 = PETAK['umum']; h, w = y1 - y0, x1 - x0; r = np.exp(.09 * bising(h, w, 26) + .08 * bising(h, w, 9) + .06 * bising(h, w, 3)); r *= 1 - .35 * np.clip(bising(h, w, 5) - 1.5, 0, 1); r += .7 * np.clip(bising(h, w, 3) - 2.0, 0, 1); r += gores(h, w, [(g.random() * w, g.random() * h, 5 + 26 * g.random() ** 2, g.normal(0, .5), .4 + 1.0 * g.random()) for _ in range(300)], .6); G[y0:y1, x0:x1] = DASAR * np.clip(r, .3, 3)[..., None] * np.array([1.03, 1, .95])
    # tile of the paint: even, a breath of dust, fine light scratches and a few chips
    x0, y0, x1, y1 = PETAK['cat']; h, w = y1 - y0, x1 - x0; r = np.exp(.05 * bising(h, w, 60) + .03 * bising(h, w, 14) + .02 * bising(h, w, 3)); r += gores(h, w, [(g.random() * w, g.random() * h, 6 + 34 * g.random() ** 2, g.normal(0, .4), .25 + .7 * g.random()) for _ in range(120)], .5) + 1.3 * np.clip(bising(h, w, 4) - 3.0, 0, 1); G[y0:y1, x0:x1] = DASAR * np.clip(r, .4, 3)[..., None] * np.array([1.02, 1, .97])
    G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

# ---------- together ----------
def bangun(): baca(); roda(); depan(); badan(); mesin(); knalpot(); belakang()
def susun():  # all parts as one mesh
    V, UV, C, RM, WH, F = [], [], [], [], [], []; n = 0
    for p in out: k = len(p['V']); G = np.tile(p['mat'], (k, 1)); V.append(p['V']); UV.append(p['UV']); C.append(np.column_stack([G[:, :3], np.ones(k)])); RM.append(G[:, 3:5]); WH.append(np.tile(p['roda'] if p['roda'] is not None else (0, 0), (k, 1))); F.append(p['F'] + n); n += k
    V, UV, C, RM, WH, F = (np.vstack(a).astype(float) for a in (V, UV, C, RM, WH, F)); F = F.astype(int); T = V[F]; F = F[np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]; return aus(X.halus(dict(V=V, UV=UV, C=C, RM=RM, WH=WH, F=F)))
def simpan():
    L = susun(); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2), front=1); kd.save('p_iron', [L], gambar(), size); print('p_iron:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3))
    if '--daftar' in sys.argv:
        for k in sorted({p['name'] for p in out}): print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k))
    if '--potong' in sys.argv: S = [p for p in out if p.get('lepas')]; O = np.vstack([p['V'] for p in out if not p.get('lepas')]); print('potong:', [[*(round(float(v), 3) for v in p['V'][np.argmax([((O - q) ** 2).sum(1).min() for q in p['V']])]), 0] for p in S])  # one corner of each part of the silencers, the farthest from all other parts
    if '--miring' in sys.argv:
        for a, k, q in sorted((float(np.min(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))), p['name'], tuple(p['V'][np.argmin(p['V'][:, 1] / np.maximum(np.abs(p['V'][:, 0]), 1e-6))].round(3))) for p in out if p['roda'] is None)[:12]: print(f'  {a:.3f} = {np.arctan(a):.3f} rad', k, q)

if __name__ == '__main__': bangun(); simpan()
