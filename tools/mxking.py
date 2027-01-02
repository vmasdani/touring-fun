# Builds the "King 150" (jalan-desa/assets/models/p_mxking.glb and .jpg). Its base is "Yamaha Exciter 150 2019" by PhamDucDuy (CC BY 4.0, see CREDITS.md), read from downloads/kendaraan/mxking
# (not in git: download it again if it is missing) and brought to the same metres as in the first conversion, so that seat, grips, pegs and axles stay where the rider's fits expect them.
#
#   python -P tools/mxking.py  and then  python -P tools/cat_motor.py mxking          (--daftar: triangles per part, --potong: corners of the silencer's parts for modif.js, --miring: what touches the road first)
#
# Kept from the file: body panels (curved ones divided once along their own roundness, bulatkan() of iron.py), handlebar cover, grips, levers, seat, mudguards, spokes, calipers, silencer. They are thinned part by part,
# not all in one go. All else is built here after photographs: tyres, rims, hubs, discs, chain, sprockets, swing arm, engine, header, radiator, lamps, indicators, dial, shock absorber, foot rests, pedals, stand, hoses, bolts.
# The file's picture is only a chart of plain colours; this one is drawn here, with graphics of our own on the panels. No maker's name is on the bike. tools/mxking_asal.glb is the model as it was until 2027-01-02:
# seven other builders take small parts out of it by number (DONOR in tools/cat_motor.py). In metres, nose at +z, y = 0 at the road, +x the left side. A finish is (r, g, b in linear light, roughness, metalness).
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kendaraan as kd, xsr as X
from xsr import out, pipa, putar, kurva, selang, bulat, lempeng, kulit, kotak, cincin, garis, arahkan, ciut
from satria import derau, landai, _campur, rantai, lembar
from iron import bulatkan
_isi = X._isi

SUMBER = next((d for d in (os.path.join(kd.ROOT, *u, 'downloads', 'kendaraan', 'mxking') for u in ((), ('..', '..'))) if os.path.isdir(d)), None)  # the second place: from a worktree in .work
AD, AB = np.array([.28697, .70053]), np.array([.30421, -.61695])  # axles: y, z
CAT = (.72, .006, .008, .30, .25)  # the paint. Nothing else has this pair of roughness and metalness, tools/cat/mxking.json asks for it. halus() rounds both to tenths before it joins corners: the black beside it must round to another tenth, or it turns into paint in places
HITAMCAT, PLASTIK, PLASTIK2, RANGKA = (.012, .0125, .014, .36, .2), (.016, .0162, .017, .62, 0), (.020, .020, .021, .74, 0), (.019, .019, .020, .42, .2)
PELEK, KALIPER, LIS = (.72, .006, .008, .36, .25), (.60, .008, .008, .40, .30), (.78, .78, .80, .40, 0)  # wheels, calipers, the thin line on the rims
MESIN, MESIN2, KNALPOT, KARET, JOK, BAN = (.028, .028, .030, .46, .35), (.044, .044, .047, .40, .4), (.019, .0185, .0185, .56, .35), (.012, .012, .012, .9, 0), (.020, .0195, .0195, .68, 0), (.032, .032, .032, .9, 0)
ALU, BAJA, KROM, GELAP, KILAP = (.40, .40, .41, .34, .8), (.30, .30, .31, .40, .75), (.58, .59, .61, .18, .88), (.004, .004, .004, .9, 0), (.012, .012, .013, .18, 0)
AMBER, MERAH, BENING = (.78, .27, .03, .13, 0), (.42, .008, .008, .13, 0), (.62, .64, .66, .10, .2)

# ---------- the picture's places ----------
NP, DASAR = 1024, .25  # its size, neutral brightness (linear) of the worn tiles
PETAK = dict(tapak=(0, 0, 1024, 120), dinding=(0, 124, 640, 176), rantai=(0, 180, 640, 236), cakram=(0, 240, 320, 344), posisi=(324, 240, 480, 344), ekor=(484, 240, 640, 344), lampu=(644, 124, 816, 344), jam=(820, 124, 1020, 228), sein=(820, 232, 1020, 344),
             cat=(0, 348, 892, 752), depan=(896, 348, 1024, 660), putih=(896, 664, 1024, 752), jok=(0, 756, 440, 866), kenalpot=(0, 870, 440, 1024), umum=(444, 756, 1024, 1024))
SC, ZP, YP = 560, -.835, .925  # the side chart of the panels: pixels per metre, upper left corner
PUTIH = X.PUTIH
def di(n, u, v): x0, y0, x1, y1 = PETAK[n]; return np.column_stack([x0 + 2 + np.asarray(u, float) * (x1 - x0 - 4), y0 + 2 + np.asarray(v, float) * (y1 - y0 - 4)]) / NP
def dua(f): [f(s) for s in (1, -1)]
def baut(L, r, mat=BAJA, h=.004, seg=6): [putar((x, y, z), (np.sign(x), 0, 0), [(-.0005, r), (h, r * .88), (h, 1e-9)], mat, seg, 'baut') for x, y, z in L]
def hadap(p, n):  # an open patch: its faces look along n
    T = p['V'][p['F']]
    if (np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) @ np.array(n, float)).sum() < 0: p['F'] = p['F'][:, ::-1]
    return p

# ---------- parts of the file ----------
FILE = []
def baca():
    P, m = kd.read(SUMBER); kd.turn(P, '-z'); P = kd.exciter(P, m); kd.tidy(P, None, 1); a = np.vstack([p['V'][np.unique(p['F'])] for p in P if len(p['F'])]); lo, hi = a.min(0), a.max(0); k = 1.975 / (hi[2] - lo[2]); off = np.array([(lo[0] + hi[0]) / 2, 0, (lo[2] + hi[2]) / 2])  # as build() of kendaraan.py does it
    FILE.extend(dict(V=(p['V'] - off) * k, F=p['F'], nama=m[p['mat']]['name']) for p in P); assert FILE[0]['nama'] == 'Plane.001_181818' and FILE[48]['nama'] == 'Torus.002_f01800' and len(FILE) >= 81, 'the file is not the one these numbers were read from'
def satu(I, mats):  # several parts of the file as one: corners, triangles, and the finish of each triangle
    V, F, G = [], [], []; n = 0
    for i, m in zip(I, mats): V.append(FILE[i]['V']); F.append(FILE[i]['F'] + n); G.append(np.tile(m, (len(FILE[i]['F']), 1))); n += len(FILE[i]['V'])
    return np.vstack(V), np.vstack(F), np.vstack(G).astype(float)
def tipis(V, F, G, want):  # thin() of kendaraan.py on one part
    n = len(F); C = F.ravel(); g = np.repeat(G, 3, 0); L = kd.thin(dict(V=V[C], N=np.zeros((3 * n, 3)) + [0, 1e-9, 0], UV=np.zeros((3 * n, 2)), C=np.column_stack([g[:, :3], np.ones(3 * n)]), RM=g[:, 3:], WH=np.zeros((3 * n, 2)), F=np.arange(3 * n).reshape(-1, 3)), want); f = L['F']; q = np.column_stack([L['C'][:, :3], L['RM']])[f].mean(1); M = np.unique(G, axis=0); return L['V'], f, M[np.abs(q[:, None] - M[None]).sum(2).argmin(1)]  # thinning mixes finishes where two meet: back to the nearest true one
def belah(V, F, G):  # cuts what reaches over the middle plane in two: charts that are read by |x| need an edge there
    V = np.where(np.abs(V) < 4e-4, 0, V) * [1, 0, 0] + V * [0, 1, 1]; s = np.sign(V[F][:, :, 0]); m = (s.min(1) < 0) & (s.max(1) > 0); N, FF, GG = list(V), [], []; n = len(V); at = {}
    def tengah(a, b):
        k = (min(a, b), max(a, b))
        if k not in at: t = V[k[0], 0] / (V[k[0], 0] - V[k[1], 0]); at[k] = len(N); N.append(V[k[0]] + (V[k[1]] - V[k[0]]) * t)
        return at[k]
    for f, g in zip(F[m], G[m]):
        L = []
        for i in range(3):
            a, b = f[i], f[(i + 1) % 3]; L.append((a, np.sign(V[a, 0])))
            if V[a, 0] * V[b, 0] < 0: L.append((tengah(a, b), 0))
        for t in (1, -1): q = [a for a, w in L if w * t >= 0]; FF += [[q[0], q[i], q[i + 1]] for i in range(1, len(q) - 1)]; GG += [g] * (len(q) - 2)
    return (np.array(N), np.vstack([F[~m], FF]), np.vstack([G[~m], GG])) if m.any() else (V, F, G)
def ambil(I, mats, nama, bulatan=0, want=None, lembut=42, roda=None, uv=None, buang=None, arah=None, akhir=None):  # parts I of the file with their finishes; bulatan: crease in degrees for dividing it once; uv(middle, normal, corners, finish) gives picture places per triangle
    V, F, G = satu(I, mats)
    if buang is not None: k = ~buang(V[F].mean(1)); F, G = F[k], G[k]
    if want: V, F, G = tipis(V, F, G, want)
    if bulatan: V, F = bulatkan(V, F, bulatan); G = np.tile(G, (4, 1))
    if akhir: V, F, G = tipis(V, F, G, akhir)  # dividing makes four of every triangle, also of flat ones: those go again
    if uv and nama != 'knalpot': V, F, G = belah(V, F, G)
    T = V[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); k = l > 1e-10; T, n, G = T[k], n[k] / l[k][:, None], G[k]; b = n @ np.array(arah, float) < 0 if arah is not None else np.zeros(len(T), bool); T[b] = T[b][:, ::-1]; n[b] *= -1; U = np.tile(PUTIH, (len(T), 3, 1)).astype(float)
    if uv: U, G = uv(T, n, U, G)
    out.append(dict(name=nama, V=T.reshape(-1, 3), F=np.arange(3 * len(T)).reshape(-1, 3), mat=np.repeat(G, 3, 0), UV=U.reshape(-1, 2), roda=roda, lembut=lembut)); return out[-1]
def kena(o, d, L=('bodi', 'ekor', 'tameng', 'knalpot')):  # where a ray first meets the named parts, and the normal there
    o, d = np.array(o, float), np.array(d, float) / np.linalg.norm(d); best = (9, None, None)
    for p in out:
        if p['name'] not in L: continue
        T = p['V'][p['F']]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; h = np.cross(d, e2); a = (e1 * h).sum(1); a = np.where(np.abs(a) < 1e-14, 1e-14, a); s = o - T[:, 0]; u = (s * h).sum(1) / a; q = np.cross(s, e1); v = (q @ d) / a; t = (e2 * q).sum(1) / a; ok = (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-6)
        if ok.any(): i = np.where(ok)[0][np.argmin(t[ok])]; n = np.cross(e1[i], e2[i]); n /= np.linalg.norm(n); best = min(best, (t[i], tuple(o + d * t[i]), tuple(n if n @ d < 0 else -n)), key=lambda w: w[0])
    return best[1:]
def sekrup(y, z, s, r=.0062, mat=BAJA, L=('bodi', 'ekor')):  # a screw that sits on the panel seen from the side
    p, n = kena((s * .6, y, z), (-s, 0, 0), L)
    if p: putar(p, n, [(-.001, r * 1.35), (.0008, r * 1.3), (.0010, r), (.0032, r * .9), (.0034, r * .45), (.0016, r * .4), (.0016, 1e-9)], mat, 8, 'baut')

# ---------- wheels ----------
def lingkar(nama, L, mat, y, z, seg, uv=None, n=1, ax=None):  # a turned skin with picture places: L = (x, r), uv(u round the wheel 0..1 per repeat, v along L)
    V, F, U = [], [], []; m = len(L); per = seg // n; s = np.r_[0, np.cumsum([np.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(L, L[1:])])]; s /= s[-1]
    for i in range(n):
        o = len(V)
        for q in range(per + 1): t = (i * per + q) * 2 * np.pi / seg; V += [[x, y + r * np.sin(t), z + r * np.cos(t)] for x, r in L]; U += list(uv(np.full(m, q / per), s)) if uv else [PUTIH] * m
        F += [t for q in range(per) for j in range(m - 1) for a in [o + q * m + j] for t in ([a, a + 1, a + m], [a + 1, a + 1 + m, a + m])]
    p = _isi(nama, V, F, mat, U); p['roda'] = ax; p['lembut'] = 50; return p
def roda():
    for ax, R, w, rp, rin, nama, I in ((AD, .2870, .0470, .2265, .1885, 'roda_depan', (49, 50, 51)), (AB, .3042, .0600, .2385, .1990, 'roda_belakang', (52, 53, 54))):
        y, z = ax; H = R - rp; seg = 48; k = w - .0095
        for s in (1, -1):  # walls: bead, a rib that guards the rim, the belly, a step, the shoulder; fine ribs and marks are in the picture
            p = lingkar(nama, [(s * a * w, rp + b * H) for a, b in ((.80, -.03), (.885, .05), (.975, .30), (1, .50), (.965, .70), (.90, .80))], BAN, y, z, seg, lambda u, v: di('dinding', u, 1 - v), 4, ax); arahkan(p, y, z, 0)
        p = lingkar(nama, [(a * w, rp + b * H) for a, b in ((-.90, .80), (-.72, .893), (-.46, .962), (-.20, .994), (0, 1), (.20, .994), (.46, .962), (.72, .893), (.90, .80))], BAN, y, z, seg, lambda u, v: di('tapak', u, v), 6, ax); arahkan(p, y, z, 1)
        for s in (1, -1):  # rim: flange, the thin light line, the wall that runs in to the well
            for L, mat in (([(k + .0005, rp + .002), (k + .0015, rp - .0035), (k - .0015, rp - .0070)], PELEK), ([(k - .0015, rp - .0070), (k - .0032, rp - .0100)], LIS), ([(k - .0032, rp - .0100), (k - .0075, rp - .0140), (k * .55, rin + .0100), (k * .36, rin + .0015), (0, rin)], PELEK)): p = lingkar(nama, [(s * a, b) for a, b in L], mat, y, z, seg, None, 1, ax); arahkan(p, y, z, -1)
        ambil(I, [PELEK] * 3, nama, want=1600, lembut=40, roda=ax)
    for i in (11, 12): ambil([i], [MESIN2], 'roda_depan', roda=AD)
    for i in (29, 32): ambil([i], [MESIN2], 'roda_belakang', roda=AB)
    putar((-.040, *AD), (1, 0, 0), [(0, .020), (0, .030), (.010, .0315), (.016, .0265), (.064, .0265), (.070, .0315), (.080, .030), (.080, .020)], MESIN2, 20, 'roda_depan')['roda'] = AD
    putar((-.042, *AB), (1, 0, 0), [(0, .020), (0, .041), (.008, .042), (.014, .035), (.060, .035), (.068, .046), (.084, .046), (.084, .020)], MESIN2, 20, 'roda_belakang')['roda'] = AB
    # discs: holes and wavy slots are in the picture, one fifth of the ring to a tile; five arms carry each
    for ax, x, R, r in ((AD, -.0315, .1235, .0735), (AB, -.0315, .1235, .0735)):
        y, z = ax; n = 50; V, F, U = [], [], []; P = lambda q, t, xx: [xx, y + q * np.sin(t), z + q * np.cos(t)]
        for i in range(n):
            t0, t1 = i * 2 * np.pi / n, (i + 1) * 2 * np.pi / n; u0, u1 = (i % 10) / 10, (i % 10 + 1) / 10; W = lambda u, v: [tuple(q) for q in di('cakram', u, v)]
            for Q, T in (([P(r, t0, x), P(R, t0, x), P(R, t1, x), P(r, t1, x)], W([u0, u0, u1, u1], [1, 0, 0, 1])), ([P(r, t1, x - .0045), P(R, t1, x - .0045), P(R, t0, x - .0045), P(r, t0, x - .0045)], W([u1, u1, u0, u0], [1, 0, 0, 1])), ([P(R, t0, x), P(R, t0, x - .0045), P(R, t1, x - .0045), P(R, t1, x)], [PUTIH] * 4)): o = len(V); V += Q; U += T; F += [[o, o + 1, o + 2], [o, o + 2, o + 3]]
        p = _isi('cakram', V, F, (.46, .46, .47, .28, .85), U); p['roda'] = ax; p['lembut'] = 20; xx = x - .0022
        for i in range(5):
            a = np.radians(90 + 72 * i); q = lambda r_, b: (z + r_ * np.cos(a + b), y + r_ * np.sin(a + b)); lempeng(np.array([q(.030, -.55), q(.060, -.26), q(.084, -.115), q(.089, 0), q(.084, .115), q(.060, .26), q(.030, .55)]), xx + .004, xx - .0052, MESIN, .0012, 'dudukan', False)['roda'] = ax
            c = q(.0825, 0); putar((xx - .0052, c[1], c[0]), (-1, 0, 0), [(0, .0066), (.0030, .0060), (.0016, 1e-9)], KROM, 7, 'dudukan')['roda'] = ax
    # calipers and brake hose of the file, their bolts built
    for I, y0, z0 in (((59, 60, 61, 62, 63), .330, .581), ((67, 68, 69, 70, 71), .346, -.735)): ambil(I, [KALIPER, BAJA, BAJA, BAJA, BAJA], 'kaliper', want=900, lembut=38)
    lempeng(bulat([(.532, .405), (.566, .405), (.606, .352), (.640, .318), (.648, .296), (.628, .286), (.604, .312), (.566, .330), (.545, .352)], .006), -.0515, -.0585, MESIN, .0015, 'kaliper'); baut([(-.0585, .392, .552), (-.0585, .331, .612)], .0068, KROM)
    lempeng(bulat([(-.700, .292), (-.706, .330), (-.722, .372), (-.748, .378), (-.758, .340), (-.742, .296), (-.720, .282)], .006), -.0505, -.0570, MESIN, .0015, 'kaliper')
    ambil([66], [KARET], 'selang', want=300)

# ---------- fork ----------
GZ = lambda y: .8240 - .4795 * y  # the middle of the fork tubes, x = 0.0734
def garpu():
    L = lambda y, r, s: (s * .0734, y, GZ(y), r)
    def f(s):
        pipa([L(.700, .0108, s), L(.535, .0108, s)], KROM, 14, 'garpu'); pipa([L(.558, .0125, s), L(.556, .0168, s), L(.548, .0182, s), L(.541, .0182, s), L(.538, .0165, s)], KARET, 14, 'garpu'); pipa([L(.540, .0178, s), L(.420, .0178, s), L(.404, .0172, s)], KALIPER, 14, 'kaki_garpu'); pipa([L(.408, .0170, s), L(.405, .0186, s), L(.396, .0186, s), L(.392, .0168, s), L(.325, .0160, s), L(.300, .0150, s), L(.268, .0125, s), L(.262, .008, s)], RANGKA, 14, 'kaki_garpu')
        lempeng(bulat([(AD[1] - .020, .318), (AD[1] - .030, .285), (AD[1] - .016, .262), (AD[1] + .010, .262), (AD[1] + .022, .285), (AD[1] + .004, .322)], .008), s * .0600, s * .0905, RANGKA, .004, 'kaki_garpu'); putar((s * .0905, *AD), (s, 0, 0), [(0, .0140), (.003, .0140), (.004, .0115), (.010, .0108), (.011, .0065), (.0085, .006), (.0085, 1e-9)], KROM, 12)
        lempeng(bulat([(GZ(.46) + .010, .470), (GZ(.46) + .030, .462), (GZ(.43) + .030, .430), (GZ(.43) + .008, .425)], .005), s * .060, s * .078, RANGKA, .002, 'garpu'); pipa([(s * .062, *AD, .0085), (s * .030, *AD, .0085)], BAJA, 8, 'as')
    dua(f)
    for y, h, d in ((.690, .026, .020), (.800, .020, .028)): a = GZ(y); kulit([[(q[0], y + e, a - .4795 * e + q[1]) for q in bulat([(-.094, .017, .012), (-.094, -.020, .016), (-.045, -d - .018, .015), (.045, -d - .018, .015), (.094, -.020, .016), (.094, .017, .012), (.05, .022, .01), (-.05, .022, .01)])] for e in (-h / 2, h / 2)], MESIN, 'segitiga')
    pipa([(0, .70, GZ(.70) - .035, .024), (0, .90, GZ(.90) - .035, .022)], RANGKA, 12, 'kepala')
    putar((-.0925, .470, GZ(.47) + .002), (-1, 0, .15), [(0, .020), (.005, .020), (.0065, .018)], PLASTIK, 16, 'reflektor'); putar((-.0925, .470, GZ(.47) + .002), (-1, 0, .15), [(.005, .0185), (.0075, .0165), (.008, 1e-9)], AMBER, 16, 'reflektor'); pipa([(-.075, .470, GZ(.47), .006), (-.0925, .470, GZ(.47) + .002, .006)], RANGKA, 6, 'reflektor')

# ---------- panels, seat, handlebar ----------
def petak_cat(P): return np.stack([(P[..., 2] - ZP) * SC + 3, (YP - P[..., 1]) * SC + PETAK['cat'][1] + 2], -1) / NP
def petak_depan(P): return np.stack([PETAK['depan'][0] + 2 + np.abs(P[..., 0]) * 620, PETAK['depan'][1] + 18 + ((P[..., 2] - .435) * .7071 + (.920 - P[..., 1]) * .7071) * 620], -1) / NP
def peta_bodi(T, n, U, G):  # side faces read the side chart, the nose's face the chart from the front; what looks elsewhere keeps its plain finish. In the charts the colour lies in the picture
    c = T.mean(1); luar = np.sign(n[:, 0]) * np.sign(c[:, 0]); samping = (luar * np.abs(n[:, 0]) > .30) & (np.abs(c[:, 0]) > .02); hidung = (c[:, 2] > .40) & (c[:, 1] > .68) & (n[:, 1] * .7 + n[:, 2] * .7 > .45) & (np.abs(T[:, :, 0]).max(1) < .197)
    hidung &= ~(samping & (np.abs(n[:, 0]) > .80)); samping &= ~hidung; G = G.copy()
    for m, f in ((samping, petak_cat), (hidung, petak_depan)): U[m] = f(T[m]); G[m, :3] = 1
    for m, nm in ((samping, 'cat'), (hidung, 'depan')): assert not m.any() or ((U[m] * NP > PETAK[nm][:2]).all() and (U[m] * NP < PETAK[nm][2:]).all()), ('outside the chart ' + nm, (U[m] * NP).min((0, 1)), (U[m] * NP).max((0, 1)))
    return U, G
def peta_merah(nm, k=4):  # which places of a chart are paint: every triangle drawn there, the outermost last; what no triangle covers takes the nearest
    x0, y0, x1, y1 = PETAK[nm]; A = Image.new('L', ((x1 - x0) * k, (y1 - y0) * k), 0); d = ImageDraw.Draw(A); Q = []
    for U, r, T in WARNA: c = U.mean(1) * NP; m = (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1); e = np.abs(T[:, :, 0]).mean(1) if nm == 'cat' else T[:, :, 1:].mean(1).sum(1); Q += list(zip(e[m], r[m], (U[m] * NP - [x0, y0]) * k))
    for _, r, p in sorted(Q, key=lambda q: q[0]): d.polygon([tuple(a) for a in p], fill=255 if r else 90)
    a = np.asarray(A); return a[tuple(ndimage.distance_transform_edt(a == 0, return_distances=False, return_indices=True))] > 180
def luruskan():  # a black triangle that lies under a red one in the chart, or the other way round, keeps its plain finish: under a chosen colour it would show the old red
    for nm in ('cat', 'depan'):
        x0, y0, x1, y1 = PETAK[nm]; A = peta_merah(nm)
        for p in out:
            if p['name'] not in ('bodi', 'ekor'): continue
            U = p['UV'].reshape(-1, 3, 2) * NP; c = U.mean(1); merah = np.abs(p['mat'][::3, 3] - CAT[3]) < 1e-6; m = (p['mat'][::3, 0] == 1) & (c[:, 0] > x0) & (c[:, 0] < x1) & (c[:, 1] > y0) & (c[:, 1] < y1); salah = np.zeros(len(c))
            for w in ((1, 1, 1), (6, 1, 1), (1, 6, 1), (1, 1, 6), (1, 4, 4), (4, 1, 4), (4, 4, 1)): q = ((U * (np.array(w) / sum(w))[None, :, None]).sum(1) - [x0, y0]) * 4; q = np.clip(q.astype(int), 0, [A.shape[1] - 1, A.shape[0] - 1]); salah += (A[q[:, 1], q[:, 0]] != merah)
            b = np.repeat(m & (salah >= 2), 3); p['UV'][b] = PUTIH; k = np.repeat(merah, 3); p['mat'][b & k, :3] = CAT[:3]; p['mat'][b & ~k, :3] = HITAMCAT[:3]
def bodi():
    WARNA.clear()
    def f(T, n, U, G): merah = G[:, 0] > .3; U, G = peta_bodi(T, n, U, G); k = G[:, 0] == 1; WARNA.append((U[k], merah[k], T[k])); return U, G
    ambil([0, 1, 2], [HITAMCAT, PLASTIK, CAT], 'bodi', 32, lembut=36, uv=f, akhir=3350); ambil([6, 7], [HITAMCAT, CAT], 'ekor', 32, lembut=36, uv=f, akhir=1560, buang=lambda c: (c[:, 2] < -.700) & (c[:, 1] < .7945) & (np.abs(c[:, 0]) < .093)); ambil([5], [KILAP], 'behel', 40, lembut=34)
    luruskan(); ambil([3], [PLASTIK2], 'tameng', want=820, lembut=34); ambil([16], [CAT], 'spatbor', want=1550, lembut=50); ambil([24, 25], [PLASTIK2, PLASTIK], 'spatbor_belakang', lembut=30)
    ambil([8], [JOK], 'jok', want=1150, lembut=50, uv=lambda T, n, U, G: (np.stack([(T[..., 2] + .730) / .772, ((np.abs(T[..., 0]) + 1.05 * np.maximum(JT(T[..., 2]) - T[..., 1], 0)) / .245)], -1).clip(0, 1) * [PETAK['jok'][2] - PETAK['jok'][0] - 4, PETAK['jok'][3] - PETAK['jok'][1] - 4] / NP + np.array([PETAK['jok'][0] + 2, PETAK['jok'][1] + 2]) / NP, np.column_stack([np.ones((len(G), 3)), G[:, 3:]])))
    # handlebar cover with the light line round it, its dark lid, and the grips with their switches; the levers of the file have 39,000 triangles
    ambil([13, 14, 15], [PLASTIK, KILAP, CAT], 'kepala', want=1420, lembut=34); ambil([33], [KARET], 'gagang', want=1350, lembut=46); ambil([34, 36], [GELAP, (.5, .5, .5, .45, 0)], 'sakelar'); ambil([35], [(.55, .02, .012, .45, 0)], 'sakelar'); ambil([55, 56], [RANGKA] * 2, 'sakelar'); ambil([57], [(.30, .30, .31, .36, .7)], 'tuas', want=560, lembut=60); ambil([75], [BAJA], 'sakelar')
    dua(lambda s: putar((s * .3385, 1.0335 - .0055, .3335), (s, -.02, -.10), [(-.012, .0172), (.006, .0172), (.011, .0135), (.0115, .006), (.009, .0055), (.009, 1e-9)], ALU, 14, 'gagang'))
    kotak((-.150, 1.071, .366), (.050, .026, .036), 4, MESIN, .005, 'minyak_rem'); kotak((-.150, 1.086, .366), (.054, .006, .040), 4, KILAP, .002, 'minyak_rem'); [putar((-.150 + q, 1.089, .366), (0, 1, 0), [(0, .0032), (.0016, .003), (.0016, 1e-9)], BAJA, 6, 'baut') for q in (-.018, .018)]; putar((-.1755, 1.071, .366), (-1, 0, 0), [(0, .008), (.0015, .0075), (.0015, 1e-9)], (.35, .33, .26, .2, 0), 10, 'minyak_rem')
    selang([(-.140, 1.060, .385), (-.095, 1.02, .402), (-.060, .93, .40), (-.055, .80, .415), (-.062, .68, .455), (-.060, .585, .452)], .0044, KARET, 6, 4)
JT = garis([(-.74, .886), (-.72, .892), (-.68, .896), (-.62, .893), (-.52, .884), (-.46, .876), (-.40, .862), (-.36, .843), (-.32, .833), (-.28, .8195), (-.24, .8145), (-.16, .811), (-.08, .807), (-.04, .805), (0, .790), (.04, .745)])
WARNA = []

def lampu():
    # headlamp: the file's pane, divided and pushed back to a bowl; the picture has its depth, the clear pane with its rim stays in front of it only as a bright edge
    def pane(T, n, U, G): x0, y0, x1, y1 = PETAK['lampu']; return np.stack([x0 + 4 + np.abs(T[..., 0]) * 1450, y0 + 6 + (1.0700 - T[..., 1]) * 1620], -1) / NP, np.column_stack([np.ones((len(G), 3)), G[:, 3:]])
    ambil([44], [(1, 1, 1, .09, 0)], 'lampu', 45, lembut=60, uv=pane, buang=lambda c: c[:, 2] < .40, arah=(0, .2, 1)); ambil([76], [GELAP], 'lampu')
    def posisi(T, n, U, G): x0, y0, x1, y1 = PETAK['posisi']; return np.stack([x0 + 3 + (np.abs(T[..., 0]) - .026) * 1130, y0 + 3 + (.781 - T[..., 1]) * 1060], -1) / NP, np.column_stack([np.ones((len(G), 3)), G[:, 3:]])
    ambil([45], [(1, 1, 1, .09, 0)], 'lampu', 45, lembut=60, uv=posisi, arah=(0, .2, 1)); ambil([77], [GELAP], 'lampu')
    def sein(T, n, U, G): x0, y0, x1, y1 = PETAK['sein']; return np.stack([x0 + 4 + (T[..., 2] - .511) * 1140, y0 + 5 + (.678 - T[..., 1]) * 1400], -1) / NP, np.column_stack([np.ones((len(G), 3)), G[:, 3:]])
    ambil([4], [(1, 1, 1, .09, 0)], 'sein', 45, lembut=60, uv=sein); ambil([78], [GELAP], 'sein')
    # tail lamp: a red keel between the two ends of the tail, its lower lip black
    B = np.array([[(0, .872, -.821), (.016, .8655, -.812), (.034, .855, -.792), (.055, .842, -.766), (.070, .832, -.744)], [(0, .850, -.832), (.016, .846, -.822), (.034, .838, -.798), (.053, .827, -.768), (.068, .820, -.744)], [(0, .822, -.826), (.014, .820, -.815), (.030, .816, -.790), (.048, .810, -.762), (.062, .806, -.740)], [(0, .803, -.806), (.012, .802, -.796), (.026, .800, -.776), (.042, .797, -.754), (.056, .795, -.736)]])
    G = np.concatenate([(B * [-1, 1, 1])[:, :0:-1], B], 1); p = lembar(G, (1, 1, 1, .12, 0), .004, 'lampu_belakang', GELAP, luar=(0, .83, -.70)); n = G.shape[0] * G.shape[1]; q = p['V'][:n]; p['UV'] = p['UV'].copy().astype(float); p['UV'][:n] = di('ekor', .5 + q[:, 0] / .146, (.874 - q[:, 1]) / .084); p['lembut'] = 34
    kulit([[(x, y, z) for x, y in ((-w, .776), (w, .776), (w * 1.05, .801), (-w * 1.05, .801))] for z, w in ((-.806, .010), (-.776, .034), (-.742, .056), (-.690, .066))], PLASTIK, 'lampu_belakang')
    # indicators behind: a stalk of rubber, a bullet with a clear glass and an amber bulb in it
    def f(s):
        pipa([(s * .012, .778, -.728, .0085), (s * .058, .776, -.731, .0075), (s * .066, .776, -.733, .0095)], KARET, 8, 'sein'); R = lambda d, w, h, t=0: [(s * (.066 + d), .776 + b + t, -.736 + a) for a, b in cincin(w, h, 10, 2.3)]
        kulit([R(-.004, .009, .009), R(.006, .0175, .0150), R(.022, .0200, .0165), R(.030, .0195, .0160)], PLASTIK, 'sein'); kulit([R(.0295, .0185, .0150), R(.036, .0180, .0145), R(.050, .0135, .0105), R(.061, .0045, .0035)], AMBER, 'sein')
    dua(f); kotak((0, .773, -.728), (.040, .022, .036), 0, PLASTIK, .004, 'sein'); kotak((0, .5045, -.9585), (.072, .024, .006), -22, PLASTIK, .002, 'reflektor'); kotak((0, .5045, -.9615), (.064, .018, .006), -22, MERAH, .002, 'reflektor')
    # dial: the screen of the file's pod, its figures in the picture
    V, F, _ = satu([73, 74], [GELAP, GELAP]); o = V[F].mean((0, 1)); P = np.array([(x, y, z) for x, y, z in ((-.058, 1.0565, .3035), (.058, 1.0565, .3035), (.053, 1.0935, .3505), (-.053, 1.0935, .3505))]); ambil([73, 74], [GELAP] * 2, 'jam')
    n_ = np.cross(P[1] - P[0], P[3] - P[0]); n_ /= np.linalg.norm(n_); n_ *= np.sign(n_[1]); hadap(_isi('jam', P + n_ * .0022, [[0, 1, 2], [0, 2, 3]], (1, 1, 1, .5, 0), di('jam', [1, 0, .03, .97], [1, 1, 0, 0])), n_)

# ---------- engine ----------
def mesin():
    lempeng(bulat([(-.120, .400), (-.090, .440), (.060, .452), (.150, .430), (.205, .365), (.225, .290), (.190, .225), (.060, .196), (-.090, .205), (-.135, .270)], .02), -.088, .088, MESIN, .010, 'karter')
    for y, z in ((.226, -.06), (.222, .0), (.222, .06), (.226, .12)): lempeng([(z - .004, .190), (z + .004, .190), (z + .004, .232), (z - .004, .232)], -.070, .070, MESIN, .001, 'karter')  # fins of the sump
    P = bulat([(-.086, .345), (-.062, .400), (-.020, .436), (.058, .447), (.136, .432), (.186, .394), (.226, .330), (.232, .285), (.190, .252), (.130, .238), (.050, .232), (-.048, .240), (-.084, .290)], .022, 4); Q = ciut(P, .0085)
    def sisi(s):
        lempeng(P, s * .084, s * .1010, MESIN, .005, 'tutup_mesin', False); lempeng(ciut(P, .017), s * .0995, s * .1065, MESIN, .005, 'tutup_mesin', False); baut([(s * .1005, y, z) for z, y in Q[2::5]], .0058, KROM if s < 0 else BAJA, .006)
        c = (s * .1040, .345, .030)  # the big round cover: a step, a slope, a raised lid with a groove round it
        putar(c, (s, 0, 0), [(0, .0810), (.0060, .0805), (.0085, .0780), (.0090, .0745), (.0180, .0715), (.0215, .0680), (.0225, .0480), (.0205, .0460), (.0205, .0440), (.0240, .0420), (.0255, .0300), (.0260, 1e-9)], MESIN2, 24, 'kopling')
        for a in np.radians((-70, 20, 68, 116, 200)): u = np.array([np.cos(a), np.sin(a)]); w = np.array([-u[1], u[0]]); q = [(c[2] + u[0] * r + w[0] * t, c[1] + u[1] * r + w[1] * t) for r, t in ((.0500, -.0032), (.0680, -.0040), (.0680, .0040), (.0500, .0032))]; lempeng(q, s * .1240, s * .1278, MESIN, .0012, 'kopling', False)
        baut([(s * .1100, .345 + .0845 * np.sin(a), .030 + .0845 * np.cos(a)) for a in np.radians((35, 100, 165, 230, 292))], .0062, MESIN, .006)
    dua(sisi)
    # right: oil filter, pump cover, water pump with its hose; left: sprocket cover, starter, neutral switch
    putar((-.1030, .297, .152), (-1, 0, 0), [(0, .0350), (.0070, .0345), (.0110, .0310), (.0115, .0240), (.0090, .0225), (.0090, .0150), (.0120, .0130), (.0125, 1e-9)], MESIN2, 24, 'saringan'); baut([(-.1085, .297 + .034 * np.sin(a), .152 + .034 * np.cos(a)) for a in np.radians((60, 180, 300))], .0060, KROM, .006)
    putar((-.1030, .268, -.030), (-1, 0, 0), [(0, .0240), (.0060, .0235), (.0095, .0200), (.0095, 1e-9)], MESIN2, 18, 'saringan'); putar((-.1120, .268, -.030), (-1, 0, 0), [(0, .0100), (.0055, .0095), (.0055, 1e-9)], KROM, 6, 'baut')
    putar((-.1000, .396, .150), (-1, .35, .2), [(0, .0260), (.0100, .0250), (.0160, .0200), (.0170, .0100), (.0260, .0100), (.0265, .0070)], MESIN2, 18, 'pompa'); selang([(-.124, .404, .155), (-.128, .440, .185), (-.110, .490, .215), (-.085, .530, .262)], .0100, KARET, 8, 4); [putar((-.1265, .425, .170), (0, .7, .6), [(-.004, .0118), (.004, .0118)], BAJA, 10, 'klem')]
    lempeng(bulat([(-.170, .330), (-.150, .392), (-.095, .402), (-.066, .36), (-.066, .285), (-.090, .248), (-.145, .255), (-.172, .29)], .02, 4), .076, .1010, MESIN, .006, 'tutup_gir', False); lempeng(bulat([(-.158, .325), (-.140, .372), (-.100, .380), (-.080, .35), (-.080, .295), (-.100, .268), (-.138, .273), (-.158, .30)], .014, 3), .0995, .1045, MESIN2, .003, 'tutup_gir', False); baut([(.1010, .388, -.120), (.1010, .264, -.118), (.1010, .31, -.164)], .0062, BAJA, .006)
    pipa([(.030, .452, .060, .024), (.078, .452, .060, .024), (.080, .452, .060, .018)], MESIN2, 16, 'starter'); pipa([(.080, .452, .060, .006), (.090, .455, .058, .006), (.090, .475, .020, .005), (.070, .50, -.03, .005)], KARET, 6, 'starter')
    # cylinder and head lean far forward; spark plug with its cap and lead, intake behind
    a = 62; c_, s_ = np.cos(np.radians(a)), np.sin(np.radians(a)); d = lambda h, f=0, x=0: (x, .395 + h * c_ - f * s_, .105 + h * s_ + f * c_); kotak(d(.045), (.118, .110, .118), a, MESIN, .006, 'silinder'); [kotak(d(.010 + i * .0130), (.136, .0042, .134), a, MESIN2, .001, 'sirip') for i in range(7)]; kotak(d(.128), (.140, .066, .130), a, MESIN2, .008, 'kepala_silinder'); kotak(d(.172), (.128, .030, .118), a, MESIN, .010, 'tutup_klep')
    baut([(s * .070, *d(.128, f)[1:]) for s in (1, -1) for f in (-.045, 0, .045)], .0066, BAJA, .005); putar(d(.128, .01, .069), (1, 0, 0), [(0, .030), (.008, .029), (.011, .024), (.011, 1e-9)], MESIN, 18, 'kepala_silinder'); pipa([(*d(.14, .02, -.068), .0085), (*d(.145, .03, -.092), .0085), (*d(.150, .06, -.094), .007)], KARET, 8, 'busi'); selang([d(.150, .06, -.094), (-.090, .535, .16), (-.060, .58, .10)], .0042, KARET, 5)
    for s in (1, -1): kotak((s * .066, .470, .150), (.050, .100, .150), 30, GELAP, .01, 'kolong')  # dark ducts behind the window in the panel
    putar((0, .520, .045), (0, .25, -1), [(-.050, .020), (0, .021), (.004, .028), (.046, .028), (.050, .022), (.090, .024)], KARET, 12, 'injektor'); kotak((.0, .530, .0), (.060, .05, .05), 0, MESIN2, .006, 'injektor')
    # header: black, from the head under the engine to the silencer, which comes from the file
    P = kurva([(-.030, .390, .262), (-.040, .330, .272), (-.050, .262, .248), (-.066, .218, .190), (-.088, .206, .110), (-.110, .213, .020), (-.128, .231, -.062), (-.137, .240, -.110)], 4); pipa([(*q, .0155) for q in P], KNALPOT, 12, 'pipa_knalpot'); putar(P[0], P[1] - P[0], [(0, .027), (.008, .027), (.009, .016)], BAJA, 12, 'pipa_knalpot'); putar(P[-5], P[-4] - P[-6], [(-.008, .0165), (-.007, .0195), (.007, .0195), (.008, .0165)], BAJA, 12, 'klem')
def mata():  # radiator between the fork legs, its fan and hoses, horn. It keeps 9 cm from the tyre: what is nearer bends with the handlebar (setir.js)
    c = np.array([0, .508, .331]); a = 0; ex, ey, ez = np.array([1., 0, 0]), np.array([0, np.cos(np.radians(a)), -np.sin(np.radians(a))]), np.array([0, np.sin(np.radians(a)), np.cos(np.radians(a))]); t = lambda x, y, z: c + ex * x + ey * y + ez * z
    kotak(c, (.168, .150, .024), -a, (.05, .05, .052, .5, .5), .002, 'radiator'); [kotak(t(0, -.064 + i * .016, .0125), (.150, .0034, .005), -a, (.20, .20, .21, .42, .6), .0005, 'radiator') for i in range(9)]; [kotak(t(s * .083, 0, 0), (.018, .160, .034), -a, MESIN, .004, 'radiator') for s in (1, -1)]; kotak(t(0, .080, 0), (.184, .012, .034), -a, MESIN, .003, 'radiator'); kotak(t(0, -.080, 0), (.184, .012, .034), -a, MESIN, .003, 'radiator')
    putar(t(0, 0, -.012), -ez, [(0, .062), (.020, .060), (.024, .024), (.032, .022), (.032, 1e-9)], PLASTIK, 18, 'radiator'); selang([t(.080, -.065, -.01), (.088, .40, .34), (.080, .385, .27)], .0095, KARET, 8); putar((0, .622, .512), (0, -.15, 1), [(-.018, .016), (-.010, .030), (.010, .031), (.014, .026), (.011, .022), (.011, 1e-9)], RANGKA, 18, 'klakson')

# ---------- swing arm, chain, rests, pedals, stand, shock absorber ----------
def rangka():
    def f(s):
        X.pita([(-.145, .372, -.150, .312, s * .098), (-.22, .368, -.22, .310, s * .1015), (-.42, .350, -.42, .298, s * .1030), (-.690, .334, -.690, .282, s * .1030)], .019, RANGKA, .0045, nama='lengan'); kotak((s * .1015, .308, -.694), (.022, .056, .012), 0, ALU, .003, 'lengan'); pipa([(s * .102, .308, -.694, .0045), (s * .102, .308, -.722, .0045)], BAJA, 6, 'lengan'); putar((s * .102, .308, -.706), (0, 0, -1), [(0, .0075), (.006, .0075), (.006, .0045)], BAJA, 6, 'lengan')
        lempeng(bulat([(AB[1] - .030, AB[0] - .010), (AB[1] + .026, AB[0] - .010), (AB[1] + .026, AB[0] + .010), (AB[1] - .030, AB[0] + .010)], .007), s * .1025, s * .1050, GELAP, .0006, 'lengan', False); putar((s * .1035, *AB), (s, 0, 0), [(0, .0160), (.0030, .0160), (.0035, .0120), (.0110, .0115), (.0120, .0070), (.0095, .0065), (.0095, 1e-9)], KROM, 6 if s < 0 else 12, 'lengan'); [lempeng([(AB[1] + q, AB[0] + .0135), (AB[1] + q + .0012, AB[0] + .0135), (AB[1] + q + .0012, AB[0] + .0185), (AB[1] + q, AB[0] + .0185)], s * .1025, s * .1040, LIS, .0002, 'lengan', False) for q in (-.022, -.013, -.004, .005, .014, .023)]  # the adjusting marks
        putar((s * .0985, .342, -.166), (s, 0, 0), [(0, .0200), (.0060, .0200), (.0068, .0130), (.0130, .0125), (.0130, 1e-9)], BAJA, 12, 'lengan')
        # frame plate behind the engine, and the bracket of the file for the passenger's rest: black here, with two bolts, the rest itself, folded out
        lempeng(bulat([(-.235, .455), (-.150, .468), (-.100, .420), (-.118, .340), (-.140, .262), (-.172, .238), (-.208, .252), (-.200, .320), (-.222, .390)], .014), s * .078, s * .0925, RANGKA, .004, 'rangka')
        kotak((s * .1900, .384, -.345), (.016, .024, .026), 0, RANGKA, .004, 'pijakan_belakang'); pipa([(s * .196, .387, -.345, .0085), (s * .206, .387, -.345, .0085)], ALU, 8, 'pijakan_belakang'); pipa([(s * .206, .387, -.345, .0100), (s * .208, .387, -.345, .0125), (s * .224, .387, -.345, .0125), (s * .225, .387, -.345, .0112), (s * .230, .387, -.345, .0112), (s * .231, .387, -.345, .0125), (s * .250, .387, -.345, .0125), (s * .252, .387, -.345, .0095)], KARET, 8, 'pijakan_belakang')
        # the rider's rest: a clevis, a bright neck, the rubber with its ribs; its end stays at x = 0.245
        kotak((s * .1120, .276, -.030), (.030, .034, .040), 0, MESIN2, .005, 'pijakan'); pipa([(s * .118, .281, -.030, .0110), (s * .140, .281, -.030, .0105), (s * .160, .281, -.030, .0095)], ALU, 10, 'pijakan'); L = [(s * .158, .281, -.030, .0110), (s * .1605, .281, -.030, .0145)]
        for i in range(4): x = .168 + i * .0195; L += [(s * x, .281, -.030, .0145), (s * (x + .0020), .281, -.030, .0125), (s * (x + .0050), .281, -.030, .0125), (s * (x + .0070), .281, -.030, .0145)]
        pipa(L + [(s * .2435, .281, -.030, .0140), (s * .2450, .281, -.030, .0110)], KARET, 8, 'pijakan'); pipa([(s * .231, .268, -.030, .0045), (s * .231, .257, -.030, .0035)], BAJA, 6, 'pijakan')
    dua(f); ambil([37], [RANGKA], 'pijakan_belakang', lembut=30); pipa([(-.095, .342, -.166, .013), (.095, .342, -.166, .013)], RANGKA, 10, 'lengan'); pipa([(-.100, *AB, .0085), (.100, *AB, .0085)], BAJA, 8, 'as'); kotak((0, .326, -.262), (.180, .046, .040), 0, RANGKA, .005, 'lengan'); kotak((0, .262, -.030), (.190, .016, .030), 0, MESIN2, .003, 'pijakan')
    for z, y in ((-.158, .476), (-.212, .462)): dua(lambda s, z=z, y=y: sekrup(y, z, s, .0075, KROM, ('pijakan_belakang', 'ekor')))
    # chain and sprockets, left; the picture has the links
    i0 = len(out); rantai(((AB[0], AB[1], .078), (.335, -.118, .031), .0665), .0072); p = out[i0]; u, v = p['UV'].T; p['UV'] = di('rantai', (u - .32) / .66, np.where(v < .61, (v - .54) / .06 * .5, .5 + (v - .62) / .06 * .5)); p['lembut'] = 30
    putar((.0630, *AB), (1, 0, 0), [(0, .058), (0, .0765), (.0060, .0765), (.0060, .058)], BAJA, 30, 'gir')['roda'] = AB; putar((.0480, *AB), (1, 0, 0), [(0, .044), (.0150, .060), (.0175, .060), (.0195, .040), (.0195, .026)], MESIN2, 20, 'gir')['roda'] = AB
    for i in range(5): a = i * 2 * np.pi / 5; putar((.0655, AB[0] + .050 * np.sin(a), AB[1] + .050 * np.cos(a)), (1, 0, 0), [(0, .0075), (.0055, .0070), (.0055, 1e-9)], KROM, 6, 'gir')['roda'] = AB
    lempeng(bulat([(-.640, .398), (-.600, .412), (-.480, .410), (-.330, .402), (-.230, .402), (-.230, .386), (-.330, .384), (-.480, .392), (-.600, .392), (-.640, .380)], .005), .052, .0805, PLASTIK, .003, 'tutup_rantai'); baut([(.0805, .400, -.30), (.0805, .404, -.54)], .0055)
    # shock absorber between the arm and the frame, the inner mudguard, the fluid bottle with its hose
    A, B = np.array([0, .545, -.255]), np.array([0, .345, -.290]); d = (B - A) / np.linalg.norm(B - A); u = np.array([1., 0, 0]); v = np.cross(d, u); pipa([(*A, .016), (*(A + (B - A) * .48), .016), (*(A + (B - A) * .50), .0075), (*B, .0075)], MESIN2, 10, 'sokbreker'); t = np.linspace(0, 1, 42); pipa([(*(A + (B - A) * (.14 + .72 * q) + .031 * (u * np.cos(q * 41) + v * np.sin(q * 41))), .0054) for q in t], (.50, .010, .010, .36, .3), 5, 'per'); [putar(A + (B - A) * q, d, [(-.003, .012), (-.003, .036), (.003, .036), (.003, .012)], BAJA, 16, 'sokbreker') for q in (.11, .89)]
    R = []
    for a in np.radians(np.linspace(78, 8, 12)): q = np.degrees(a); r = np.interp(q, [8, 40, 78], [.325, .322, .318]); w = .068 * np.interp(q, [8, 20, 62, 78], [.85, 1, 1, .8]); t = np.linspace(-1, 1, 7); L = [(w * b, r - .034 * abs(b) ** 3) for b in t]; R.append([(c, AB[0] + e * np.sin(a), AB[1] + e * np.cos(a)) for c, e in L + [(c * .95, e - .004) for c, e in reversed(L)]])
    kulit(R, PLASTIK, 'spatbor_dalam'); putar((-.098, .452, -.330), (0, 1, .05), [(0, .0005), (0, .0140), (.030, .0150), (.031, .0175), (.041, .0175), (.044, .0140), (.044, 1e-9)], (.48, .47, .42, .30, 0), 14, 'minyak_rem'); putar((-.098, .482, -.3285), (0, 1, .05), [(0, .0180), (.0120, .0178), (.0140, .0140), (.0140, 1e-9)], KARET, 14, 'minyak_rem'); selang([(-.098, .452, -.330), (-.098, .42, -.318), (-.092, .36, -.235)], .0036, KARET); selang([(-.060, .380, -.735), (-.080, .402, -.690), (-.090, .366, -.55), (-.090, .362, -.36), (-.092, .340, -.235)], .0036, KARET)
    kulit([[(x, y, z) for x, y in ((-w, b), (w, b), (w, b + .022), (-w, b + .022))] for z, b, w in ((-.05, .596, .070), (-.20, .628, .092), (-.36, .675, .100), (-.50, .728, .092), (-.62, .772, .078), (-.700, .792, .066))], PLASTIK, 'kolong'); kotak((0, .560, -.10), (.150, .120, .200), 20, GELAP, .01, 'kolong'); kotak((0, .500, -.215), (.150, .060, .100), 12, MESIN, .008, 'kolong')
    # brake pedal: a bent flat bar in bare metal; shift lever, both with worn pads; the side stand folded back with its spring, a foot of the centre stand
    P = [(-.072, .250), (-.050, .210), (-.005, .190), (.060, .186), (.088, .204), (.104, .240), (.110, .268)]; q = kurva(P, 3); w = np.interp(np.arange(len(q)), [0, 9, 14, 18], [.0085, .0085, .0100, .0080]); e = np.gradient(q, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; e = np.column_stack([-e[:, 1], e[:, 0]]) * w[:, None]; xx = np.interp(np.arange(len(q)), [0, 7, 18], [.118, .136, .150]); kulit([[(-x + h, *(c + t * n)[::-1]) for h, t in ((-.0035, -1), (-.0035, 1), (.0035, 1), (.0035, -1))] for x, c, n in zip(xx, q, e)], ALU, 'pedal'); kotak((-.158, .272, .111), (.044, .009, .026), 6, ALU, .002, 'pedal'); [kotak((-.158, .2775, .111 + k), (.040, .0025, .003), 6, BAJA, .0005, 'pedal') for k in (-.008, 0, .008)]
    pipa([(.108, .262, -.052, .0095), (.124, .262, -.052, .0095)], BAJA, 10, 'pedal'); pipa([(.120, .262, -.052, .0060), (.128, .254, -.005, .0055), (.134, .250, .045, .0055), (.136, .254, .078, .0055)], ALU, 8, 'pedal'); pipa([(.134, .254, .078, .0075), (.178, .255, .080, .0075)], KARET, 8, 'pedal')
    pipa([(.082, .222, -.096, .0120), (.108, .206, -.130, .0105), (.116, .200, -.330, .0090)], RANGKA, 10, 'standar'); kotak((.120, .197, -.345), (.030, .009, .042), 0, RANGKA, .003, 'standar'); kotak((.088, .226, -.090), (.028, .040, .044), 0, RANGKA, .004, 'standar'); t = np.linspace(0, 1, 26); pipa([(.118 + .006 * np.cos(q * 44), .224 + .006 * np.sin(q * 44) - .012 * q, -.085 - .090 * q, .0016) for q in t], BAJA, 4, 'standar')
    for s in (1, -1): pipa([(s * .060, .212, -.145, .0100), (s * .074, .186, -.24, .0090), (s * .078, .190, -.315, .0090)], RANGKA, 8, 'standar')
    kotak((0, .212, -.140), (.150, .026, .030), 0, RANGKA, .004, 'standar')

# ---------- silencer of the file, with what it lacks ----------
def knalpot():
    a, b = ARAH
    def peta(T, n, U, G): d = (b - a) / np.linalg.norm(b - a); u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u); u *= -np.sign(u[0]); v = np.cross(u, d); v *= np.sign(v[1]); q = T - a; w = np.arctan2((q @ v), (q @ u)); m = np.round(w.mean(1, keepdims=True) * 0); w = np.where(np.ptp(w, axis=1, keepdims=True) > 3, np.where(w < 0, w + 2 * np.pi, w), w); x0, y0, x1, y1 = PETAK['kenalpot']; return np.stack([x0 + 4 + (q @ d + .03).clip(0, .72) / .72 * (x1 - x0 - 8), y0 + 4 + ((w + np.pi) / (2 * np.pi)).clip(0, 1) * (y1 - y0 - 8)], -1) / NP, G
    ambil([20], [KNALPOT], 'knalpot', want=1000, lembut=40, uv=peta); ambil([23], [(.42, .42, .43, .36, .75)], 'ujung_knalpot', lembut=34)
    d = (b - a) / np.linalg.norm(b - a); c = np.array([-.196, .478, -.800]); putar(c, d, [(.012, .050), (.013, .033), (.040, .0325), (.041, .0295), (.006, .0290), (.006, 1e-9)], np.array([(*KNALPOT,)] * 5 * 16 + [GELAP] * 16), 16, 'ujung_knalpot')
    for y, z in ((.415, -.640), (.322, -.415), (.372, -.530)):  # three screws in round hollows, and a slot
        p, n = kena((-.6, y, z), (1, 0, 0), ('knalpot',)); n = np.array(n); putar(p, n, [(.0004, .0120), (.0022, .0108), (-.0002, .0085), (-.0002, .0056), (-.0002, .0054), (.0028, .0048), (.0028, 1e-9)], np.array([KNALPOT] * 4 * 9 + [KROM] * 3 * 9), 9, 'sekrup_knalpot')
    lempeng(bulat([(-.470, .470), (-.415, .452), (-.395, .425), (-.410, .405), (-.465, .440)], .008), -.108, -.116, RANGKA, .002, 'gantungan')
ARAH = np.array([-.158, .238, -.180]), np.array([-.194, .466, -.800])

def rincian():  # screws on the panels where the photographs show them, key and hooks at the inner shield
    for s in (1, -1): [sekrup(y, z, s, r) for y, z, r in ((.590, .318, .0075), (.245, .215, .0075), (.640, .060, .0060), (.560, -.045, .0060))]
    p, n = kena((-.045, .93, .12), (0, -.25, 1), ('tameng',)) or (None, None)
    if p: putar(p, n, [(-.002, .0165), (.004, .0160), (.0055, .0125), (.0035, .0110), (.0035, 1e-9)], RANGKA, 16, 'kunci'); putar(np.array(p) + np.array(n) * .0036, n, [(0, .0085), (.0012, .0080), (.0012, 1e-9)], BAJA, 12, 'kunci')

def bangun(): baca(); roda(); garpu(); bodi(); lampu(); mesin(); mata(); rangka(); knalpot(); rincian()

def susun():
    r = None; V, N, UV, C, RM, WH, F, B = [], [], [], [], [], [], [], []; n = 0
    for i, p in enumerate(out):
        k = len(p['V']); G = np.tile(p['mat'], (k, 1)).astype(float) if isinstance(p['mat'], tuple) else np.asarray(p['mat'], float); T = p['V'][p['F']]; f = p['F'][np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-10]
        L = kd.halus(dict(V=np.asarray(p['V'], float), N=np.zeros((k, 3)), UV=np.asarray(p['UV'], float), C=np.column_stack([G[:, :3], np.ones(k)]), RM=G[:, 3:5], WH=np.tile(p['roda'] if p['roda'] is not None else (0., 0.), (k, 1)), F=f), p.get('lembut', 42)); k = len(L['V'])
        for a, b in ((V, 'V'), (N, 'N'), (UV, 'UV'), (C, 'C'), (RM, 'RM'), (WH, 'WH')): a.append(L[b])
        F.append(L['F'] + n); B.append(np.full(k, i)); n += k
    V, N, UV, C, RM, WH, F = (np.vstack(a) for a in (V, N, UV, C, RM, WH, F)); return dict(V=V, N=N, UV=UV, C=C, RM=RM, WH=WH, F=F.astype(int)), np.concatenate(B)

# ---------- wear, in the corner colours ----------
def aus(L):
    V, N, F, C, RM = L['V'], L['N'], L['F'], L['C'].copy(), L['RM']; x, y, z = V.T; B = np.column_stack([C[:, :3], RM]).copy(); W = C[:, :3].copy(); K, M = RM[:, 0].copy(), RM[:, 1].copy(); polos = np.abs(L['UV'] - PUTIH).max(1) < 1e-6
    ini = lambda *ms: np.any([np.abs(B - np.array(m)).max(1) < 2e-3 for m in ms], axis=0); campur = lambda s, t, c, k=None, m=None: _campur(W, K, M, s, t, c, k, m); n1, n2, n3 = derau(V, .070), derau(V, .022), derau(V + 3, .009); kotor = np.clip(.35 + .9 * n1 + .5 * (n2 - .5), 0, 1.2); DEBU = np.array([.120, .102, .078]); atas = np.clip(N[:, 1], 0, 1); bawah = landai(.55, .17, y)
    _, w = np.unique(np.column_stack([np.round(V * 2000), np.round(B * 200)]).astype(int), axis=0, return_inverse=True); w = w.ravel(); E = np.vstack([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); n = w.max() + 1; _, kw = connected_components(coo_matrix((np.ones(len(E)), (w[E[:, 0]], w[E[:, 1]])), (n, n)), directed=False); kep = kw[w]
    Nw = np.zeros((n, 3)); np.add.at(Nw, w, N); Nw /= np.maximum(np.linalg.norm(Nw, axis=1), 1e-9)[:, None]; Vw = np.zeros((n, 3)); Vw[w] = V; a, b = np.r_[w[E[:, 0]], w[E[:, 1]]], np.r_[w[E[:, 1]], w[E[:, 0]]]; d = Vw[b] - Vw[a]; s = (d * Nw[a]).sum(1) / np.maximum(np.linalg.norm(d, axis=1), 1e-6); lek = (np.bincount(a, s, n) / np.maximum(np.bincount(a, minlength=n), 1))[w]  # above 0 in hollows, below 0 on edges
    cat, hitam, plastik, mesin, logam, karet = ini(CAT), ini(HITAMCAT, KILAP), ini(PLASTIK, PLASTIK2), ini(MESIN, MESIN2, RANGKA), ini(ALU, BAJA, (.30, .30, .31, .36, .7), (.42, .42, .43, .36, .75)), ini(KARET); pipa_, ban, pelek, krom = ini(KNALPOT), ini(BAN), ini(PELEK), ini(KROM); rr = np.where(z > 0, np.hypot(y - AD[0], z - AD[1]), np.hypot(y - AB[0], z - AB[1])); roda_ = L['WH'][:, 0] > 0; peta = ~polos & np.all(B[:, :3] > .99, 1); tapak = ban & (L['UV'][:, 1] < PETAK['tapak'][3] / NP)
    campur(plastik & polos, .25 + .35 * n1 * atas, (.030, .030, .030), .80); campur((plastik | hitam) & polos, landai(.03, .25, -lek) * (.10 + .40 * n2), (.060, .059, .057), .5); campur(mesin, .10 + .25 * n1, (.042, .041, .040), .56); campur(mesin & ~roda_, landai(.03, .22, -lek) * landai(.3, .75, n2) * .55, (.120, .118, .115), .42, .5)
    campur(pipa_, landai(.02, .20, z) * (.20 + .40 * n2), (.075, .042, .026), .65, .3); campur(pipa_, landai(.05, .25, -lek) * landai(.4, .7, n2) * .4, (.085, .08, .076), .42, .5); campur(pipa_ & (z < -.18), np.exp(-((z + .30) / .09) ** 2) * (.15 + .35 * n1), (.034, .032, .031), .42)
    campur(logam, .20 + .35 * n1, (.20, .195, .185), .50, .6); campur(ini(BAJA) & (n3 > .62), .5, (.16, .075, .035), .8, .2); campur(krom, .10 + .2 * n1 * bawah, (.36, .34, .31), .28); campur(ini((.42, .42, .43, .36, .75)), landai(-.80, -.86, z) * .55, (.05, .045, .04), .8, .2)
    campur(ban & ~tapak, .35 * kotor, (.040, .037, .033)); campur(tapak, .55, (.058, .054, .049), .97); campur(pelek, .26 * kotor * (.45 + .55 * landai(.09, .19, rr)) * np.where(z > 0, 1, .75), (.10, .055, .040), .62, .15); campur(karet & (np.abs(x) > .17) & (y > .9), .25 + .5 * landai(.24, .32, np.abs(x)), (.036, .035, .034), .6); campur(karet & (np.abs(x) > .15) & (y < .45), .6, (.050, .046, .041), .75)
    campur((hitam | plastik | mesin | logam) & polos & ~roda_, bawah * kotor * (.09 + .24 * atas), DEBU, .85, .05); campur((plastik | mesin) & (z < -.45) & (y > .3) & (N[:, 2] > .2), .45 * kotor, DEBU, .9, 0); campur(mesin & (x > .035) & (z < -.08) & (y > .2) & (y < .45), landai(.4, .75, n2) * .55, (.010, .008, .006), .34, .1)
    # the paint keeps its roughness and metalness: the colour menu knows it by them
    U = L['UV'].copy(); U[polos] = di('putih', .5, .5)[0]; umum = polos & (hitam | plastik | mesin | logam | karet | pipa_ | cat | pelek | ini(KALIPER, GELAP)); P = V[F]; fn = np.abs(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])); besar = np.array([np.bincount(kep[F[:, 0]], fn[:, i], kep.max() + 1) for i in range(3)]).argmax(0); g = np.random.default_rng(150); urut = np.argsort(kep, kind='stable'); batas = np.flatnonzero(np.r_[True, np.diff(kep[urut]) > 0, True]); x0, y0, x1, y1 = PETAK['umum']
    for i in range(len(batas) - 1):
        q = urut[batas[i]:batas[i + 1]]; q = q[umum[q]]
        if not len(q): continue
        A = V[q]; k = besar[kep[q[0]]]; s = np.column_stack([(A[:, 2] + .35 * A[:, 0], -A[:, 1] + .35 * A[:, 0]), (A[:, 2] + .35 * A[:, 1], A[:, 0] + .35 * A[:, 1]), (A[:, 0] + .35 * A[:, 2], -A[:, 1] + .35 * A[:, 2])][k]); s -= s.min(0); h = np.maximum(s.max(0), 1e-4); m = min(900, (x1 - x0 - 8) / h[0], (y1 - y0 - 8) / h[1]); U[q] = (s * m + [x0 + 4, y0 + 4] + g.random(2) * ([x1 - x0 - 8, y1 - y0 - 8] - h * m)) / NP
    kena_ = umum | (pipa_ & ~polos); W[kena_] /= DASAR; C[:, :3] = W; return {**L, 'UV': U, 'C': C, 'RM': np.column_stack([K, M])}

# ---------- the picture: every random number comes from one seed ----------
def gambar():
    n = NP; G = np.ones((n, n, 3)); g = np.random.default_rng(150); lin = lambda im: np.where((q := np.asarray(im, float)[..., :3] / 255) <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); srgb = lambda c: tuple(int(round(255 * (q * 12.92 if q <= .0031308 else 1.055 * q ** (1 / 2.4) - .055))) for q in c[:3])
    def bising(h, w, s): a = np.asarray(Image.fromarray(g.random((h // s + 3, w // s + 3)).astype(np.float32)).resize((w + 2 * s, h + 2 * s), Image.BICUBIC))[s:s + h, s:s + w]; return (a - a.mean()) / a.std()
    def gores(h, w, L, lebar=1.):  # scratches: (x, y, length, angle, strength) in pixels
        im = Image.new('F', (w * 3, h * 3), 0); dr = ImageDraw.Draw(im)
        for x, y, l, a, s in L: dr.line([(x * 3, y * 3), ((x + l * np.cos(a)) * 3, (y + l * np.sin(a)) * 3)], fill=float(s), width=max(1, int(round(3 * lebar))))
        return np.asarray(im.resize((w, h), Image.BOX))
    def kanvas(nm, k=4, c=(0, 0, 0)): x0, y0, x1, y1 = PETAK[nm]; im = Image.new('RGB', ((x1 - x0) * k, (y1 - y0) * k), c); return im, ImageDraw.Draw(im), im.width, im.height
    def taruh(nm, im): x0, y0, x1, y1 = PETAK[nm]; G[y0:y1, x0:x1] = lin(im.resize((x1 - x0, y1 - y0), Image.LANCZOS))
    # tread: long curved grooves that run back from the middle to both shoulders, short cuts between
    im, d, W, H = kanvas('tapak', 4, (232, 232, 232)); t = (66, 66, 66)
    for i in range(-1, 5):
        for s, o in ((1, 0), (-1, W / 8)):
            X0 = i * W / 4 + o; Y = lambda v: H / 2 + s * v * H / 2; q = lambda L, b: d.line([tuple(p) for p in kurva([(X0 + W * u, Y(v)) for u, v in L], 5)], fill=t, width=int(W * b), joint='curve'); q([(-.05, .02), (0, .14), (.060, .30), (.085, .62), (.078, 1)], .0105); q([(.070, .05), (.105, .16), (.150, .42), (.160, .66)], .008); q([(.135, .62), (.142, .80), (.138, 1)], .008)
    taruh('tapak', im)
    # sidewall: fine rings, a ribbed belt, a band of raised bars; no words
    x0, y0, x1, y1 = PETAK['dinding']; h, w = y1 - y0, x1 - x0; v = np.linspace(0, 1, h)[:, None]; u = np.linspace(0, 1, w)[None]; r = .80 + .05 * bising(h, w, 9) + np.where(np.abs(v - .22) < .02, .35, 0) + np.where(np.abs(v - .80) < .022, -.3, 0) + np.where(np.abs(v - .90) < .02, .25, 0); r = r + (np.abs(v - .50) < .13) * (((u * 4) % 1 < .42) * .18 + ((u * 4) % 1 < .42) * ((u * 120) % 1 < .5) * .18); r = r + (np.abs(v - .10) < .05) * ((u * 90) % 1 < .5) * -.18; G[y0:y1, x0:x1] = np.clip(r, .2, 1.3)[..., None] * .78
    # chain: outer plates and inner plates by turns, a shining pin in each
    im, d, W, H = kanvas('rantai', 4, (30, 28, 26)); m = 24
    for j in (0, 1):
        for i in range(m + 1):
            X0, Y = i * W / m, H * (.25 + .5 * j); c = (176, 168, 150) if i % 2 else (126, 120, 108); d.rounded_rectangle((X0 - W / m * .62, Y - H * .17, X0 + W / m * .62, Y + H * .17), int(H * .15), fill=c, outline=(44, 40, 36), width=5)
        for i in range(m + 1):
            for b in (-.33, .33): X0 = (i + b) * W / m; d.ellipse((X0 - 15, Y - 15, X0 + 15, Y + 15), fill=(226, 222, 210), outline=(56, 50, 44), width=4)
    taruh('rantai', im)
    # disc: one fifth of the ring, v = 0 at its edge: round holes in slanted rows and wavy slots along the inside
    im, d, W, H = kanvas('cakram', 4, (236, 236, 236)); [d.line([(0, y), (W, y)], fill=(222 + int(g.random() * 30),) * 3, width=2) for y in range(0, H, 5)]
    for i in range(10):
        for v, e in ((.16, 0), (.38, .022), (.60, .044)): X0 = (i + .25) * W / 10 + e * W; r = W * .0145; d.ellipse((X0 - r, v * H - r * 1.35, X0 + r, v * H + r * 1.35), fill=(20, 20, 20), outline=(150, 150, 150), width=4)
    for i in range(-1, 5): d.line([tuple(p) for p in kurva([((i + .15) * W / 4, .97 * H), ((i + .40) * W / 4, .86 * H), ((i + .72) * W / 4, .84 * H), ((i + .95) * W / 4, .76 * H)], 5)], fill=(22, 22, 22), width=int(H * .060), joint='curve')
    d.rectangle((0, 0, W, H * .035), fill=(150, 150, 150)); taruh('cakram', im)
    # panels: first each triangle in its own colour, then drawings of our own over them, each only on paint or only on black
    def panel(nm, lukis, k=4):
        x0, y0, x1, y1 = PETAK[nm]; merah = peta_merah(nm, k); im = np.where(merah[..., None], srgb(CAT), srgb(HITAMCAT)).astype(np.uint8); ims = []
        for cat in (1, 0): I = Image.fromarray(im.copy()); lukis(ImageDraw.Draw(I), cat, k); ims.append(np.asarray(I))
        J = np.where(merah[..., None], ims[0], ims[1]); tepi = ndimage.binary_dilation(merah, iterations=6) & ~ndimage.binary_erosion(merah, iterations=5); J = np.where(tepi[..., None], 6, J).astype(np.uint8); return lin(Image.fromarray(J).resize((x1 - x0, y1 - y0), Image.LANCZOS))
    def segitiga(d, P, a, k, warna, g=g):  # a field of triangles in quiet greys, like folded foil
        B = Image.new('L', d.im.size, 0); ImageDraw.Draw(B).polygon([tuple(p) for p in P], fill=255); I = Image.new('RGB', d.im.size); e = ImageDraw.Draw(I); (x0, y0), (x1, y1) = np.min(P, 0), np.max(P, 0); nx, ny = int((x1 - x0) / a) + 2, int((y1 - y0) / a) + 2; X_, Y_ = np.meshgrid(np.arange(nx + 1) * a + x0 - a / 2, np.arange(ny + 1) * a + y0 - a / 2); X_ = X_ + g.normal(0, .24, X_.shape) * a; Y_ = Y_ + g.normal(0, .24, Y_.shape) * a; lo, hi = warna
        for i in range(ny):
            for j in range(nx):
                q = [(X_[i + a_, j + b_], Y_[i + a_, j + b_]) for a_, b_ in ((0, 0), (0, 1), (1, 1), (1, 0))]; f = g.random() < .5
                for t in (((0, 1, 2), (0, 2, 3)) if f else ((0, 1, 3), (1, 2, 3))): c = int(lo + (hi - lo) * g.random() ** 1.6); e.polygon([q[o] for o in t], fill=(c, c, int(c * 1.03)))
        for q in range(int(x0 - (y1 - y0)), int(x1), max(3, int(k * 1.9))): e.line([(q, y1), (q + (y1 - y0), y0)], fill=(8, 8, 9), width=max(1, k // 3))  # a fine weave over it
        return I, B
    PUT, ABU, KLB = (232, 233, 236), (120, 122, 126), (20, 20, 22)
    def tempel(d, P, a, k, w): I, B = segitiga(d, P, a, k, w); d._image.paste(I, (0, 0), B)
    def sisi(d, cat, k):
        q = lambda P: [((3 + (z - ZP) * SC) * k, (2 + (YP - y) * SC) * k) for z, y in P]; gar = lambda P, c, b: d.line(q(P), fill=c, width=int(b * SC * k), joint='curve')
        if cat:
            E = [(-.745, .8445), (-.60, .8165), (-.45, .7795), (-.31, .7330), (-.19, .6760), (-.05, .6025), (.055, .5440)]; D_ = [(.030, .5440), (-.08, .5900), (-.20, .6420), (-.33, .6880), (-.47, .7330), (-.60, .7800)]  # the dark wedge along the tail
            tempel(d, q(E + D_), .030 * SC * k, k, (34, 104)); gar([(z, y + .0050) for z, y in E], PUT, .0042); gar([(z, y - .0045) for z, y in D_], ABU, .0022); gar([(z, y - .0105) for z, y in D_[:4]], (250, 196, 60), .0020)
            for i, b in enumerate((.018, .012, .007)): z = -.055 - i * .034; d.polygon(q([(z, .612 - .47 * (z + .055) + .006), (z + b, .612 - .47 * (z + b + .055) + .006), (z + b - .040, .568 - .47 * (z + b + .055) + .006), (z - .040, .568 - .47 * (z + .055) + .006)]), fill=PUT)
            gar([(-.352, .6000), (-.20, .5900), (-.06, .5560), (.085, .5060)], KLB, .0036); gar([(-.352, .5972), (-.20, .5872), (-.06, .5532), (.085, .5032)], (240, 92, 84), .0012)  # the joint of the centre panel
            gar([(-.045, .4890), (.035, .5030)], KLB, .0040); gar([(-.105, .4250), (-.02, .4620), (.06, .4890)], (150, 12, 16), .0030)
            tempel(d, q([(.215, .6500), (.300, .6500), (.235, .5350), (.150, .5350)]), .026 * SC * k, k, (34, 104))
            for z, b in ((.145, .010), (.313, .017), (.342, .007)): d.polygon(q([(z, .650), (z + b, .650), (z + b - .065, .535), (z - .065, .535)]), fill=PUT)
            gar([(.44, .7180), (.53, .7330), (.61, .7200), (.69, .6950)], PUT, .0028); gar([(.50, .6700), (.60, .6830), (.69, .7000)], KLB, .0024); gar([(.43, .8880), (.55, .8340), (.64, .7860)], (150, 12, 16), .0030)
            tempel(d, q([(.250, .400), (.400, .358), (.400, .300), (.285, .318)]), .024 * SC * k, k, (34, 100)); gar([(.262, .3930), (.40, .3530)], PUT, .0036); gar([(.285, .3130), (.40, .2950)], (250, 196, 60), .0022); gar([(.20, .2700), (.39, .2700)], (150, 12, 16), .0026)
        else:
            tempel(d, q([(.10, .53), (.44, .655), (.60, .62), (.60, .58), (.37, .44), (.39, .33), (.24, .33), (.24, .45)]), .036 * SC * k, k, (26, 68)); gar([(.115, .5090), (.28, .5790), (.44, .6330)], PUT, .0034); gar([(.135, .5040), (.29, .5680), (.45, .6220)], ABU, .0016); gar([(.262, .360), (.262, .430), (.145, .496)], (10, 10, 11), .0040); gar([(.372, .340), (.366, .440), (.47, .520), (.57, .600)], (66, 67, 70), .0024)
            for z in (.300, .322, .344): d.polygon(q([(z, .470), (z + .010, .4730), (z - .012, .395), (z - .022, .392)]), fill=(9, 9, 10)); gar([(z + .0115, .4730), (z - .0105, .395)], (60, 61, 64), .0016)  # air slots
            tempel(d, q([(.44, .86), (.62, .79), (.66, .72), (.50, .76)]), .030 * SC * k, k, (26, 68)); tempel(d, q([(.24, .69), (.43, .745), (.50, .665), (.30, .69)]), .026 * SC * k, k, (26, 64))
    def muka_(d, cat, k):
        q = lambda P: [((2 + a * 620) * k, (18 + b * 620) * k) for a, b in P]; gar = lambda P, c, b: d.line(q(P), fill=c, width=int(b * 620 * k), joint='curve')
        if cat: gar([(.098, .03), (.090, .12), (.072, .22), (.046, .325)], (150, 12, 16), .0032); gar([(.099, .09), (.096, .12), (.078, .22), (.050, .330)], PUT, .0030); gar([(0, .212), (.045, .158), (.062, .128)], PUT, .0016)
        else: tempel(d, q([(0, .06), (.080, .05), (.072, .20), (.030, .36), (0, .36)]), .030 * 620 * k, k, (26, 72)); gar([(0, .040), (.062, .030), (.084, .006)], (8, 8, 9), .0036); gar([(0, .045), (.064, .035)], (72, 73, 76), .0014); gar([(0, .235), (.030, .200)], (8, 8, 9), .004)
    for nm, f in (('cat', sisi), ('depan', muka_)):
        x0, y0, x1, y1 = PETAK[nm]; a = panel(nm, f); h, w = y1 - y0, x1 - x0; r = np.exp(.030 * bising(h, w, 30) + .022 * bising(h, w, 4)); yy = (YP - (np.arange(h) - 2) / SC)[:, None] * np.ones((1, w)); f_ = (landai(.52, .20, yy) * (.20 + .08 * bising(h, w, 40) + .06 * bising(h, w, 12)) if nm == 'cat' else np.zeros((h, w))); f_ = np.clip(f_ + .22 * np.clip(bising(h, w, 3) - 1.3, 0, 1) * landai(.66, .25, yy) * (nm == 'cat'), 0, .6)
        s = gores(h, w, [(g.random() * w, g.random() * h, 3 + 14 * g.random() ** 2, g.normal(-.3, .6), .10 * g.random()) for _ in range(150 if nm == 'cat' else 22)], .5); f_ = f_[..., None]; G[y0:y1, x0:x1] = np.clip(a * r[..., None] * (1 - f_) + np.array([.125, .088, .064]) * f_ + s[..., None], 0, 1)
    # seat: grain, a darker rear half, double seams along its edge and across the step
    x0, y0, x1, y1 = PETAK['jok']; h, w = y1 - y0, x1 - x0; z = np.linspace(-.730, .042, w)[None]; v = np.linspace(0, .245, h)[:, None]; L_ = np.array(JOK[:3]); r = np.exp(.16 * bising(h, w, 2) + .10 * bising(h, w, 26)) * np.where(z < -.385, .82, 1); q = np.exp(-((z + .17) / .11) ** 2 - (v / .09) ** 2); im, d, W_, H_ = kanvas('jok', 4); p = lambda P: [((z_ + .730) / .772 * W_, v_ / .245 * H_) for z_, v_ in P]
    for P in ([(-.70, .066), (-.55, .094), (-.40, .102), (-.25, .104), (-.12, .092), (-.02, .066)], [(-.372, 0), (-.378, .05), (-.392, .102), (-.43, .200)], [(-.386, 0), (-.392, .05), (-.406, .098)]): d.line([tuple(a) for a in p(kurva(P, 6))], fill=(255, 0, 0), width=10, joint='curve'); [d.line(p([a, b]), fill=(0, 255, 0), width=5) for a, b in list(zip(*(lambda K: (K[:-1], K[1:]))([tuple(c) for c in (kurva(P, 14) + [0, .0042])])))[::2]]
    j = np.asarray(im.resize((w, h), Image.LANCZOS), float) / 255; G[y0:y1, x0:x1] = ((L_ * r[..., None] * (1 + .9 * q[..., None])) * (1 - .75 * j[..., :1]) + j[..., 1:2] * .11).clip(0, 1)
    # silencer: brushed dull black, a seam along it, blued at the front end, scuffs of the boot
    x0, y0, x1, y1 = PETAK['kenalpot']; h, w = y1 - y0, x1 - x0; u = np.linspace(0, 1, w)[None]; v = np.linspace(0, 1, h)[:, None]; r = np.exp(.06 * bising(h, w, 20) + .07 * bising(h, w, 3)); r = r + .9 * gores(h, w, [(g.random() * w, g.random() * h, 8 + 40 * g.random(), g.normal(0, .12), .5 * g.random()) for _ in range(90)], .5); r = r * np.where(np.abs(u - .36) < .004, .35, 1) * np.where(np.abs(u - .368) < .003, 1.7, 1) * np.where(np.abs(u - .93) < .004, .4, 1); p = (landai(.20, .02, u) * .6)[..., None]; G[y0:y1, x0:x1] = DASAR * np.clip(r[..., None] * (1 + p * np.array([.9, .25, .05])), .2, 3)
    # headlamp, half of it: a dark bowl, the flat-sided middle lens with a bright frame, a faceted reflector with its bulb beside it
    im, d, W, H = kanvas('lampu', 4, (16, 17, 19)); q = lambda P: [((4 + a * 1450) * 4, (6 + (1.07 - b) * 1620) * 4) for a, b in P]
    for i in range(30): f = i / 30; c = int(38 + 150 * f ** 1.5); d.polygon(q([(.064 + (a - .064) * (1 - f * .9), 1.018 + (b - 1.018) * (1 - f * .9)) for a, b in ((.038, 1.046), (.100, 1.056), (.100, 1.030), (.086, .996), (.046, .978))]), fill=(c, c, int(c * 1.05)))
    [d.line(q([(.064, 1.018), (.064 + .05 * np.cos(a), 1.018 + .05 * np.sin(a))]), fill=(54, 56, 60), width=5) for a in np.linspace(0, 2 * np.pi, 19)]; d.ellipse([*q([(.054, 1.027)])[0], *q([(.074, 1.009)])[0]], fill=(216, 220, 226), outline=(70, 72, 76), width=8); d.ellipse([*q([(.059, 1.0225)])[0], *q([(.069, 1.0135)])[0]], fill=(255, 250, 232))
    d.line(q([(.036, 1.050), (.103, 1.060), (.103, 1.028), (.088, .992), (.044, .972), (.030, .990), (.036, 1.050)]), fill=(8, 8, 9), width=26, joint='curve'); d.polygon(q([(0, 1.022), (.022, 1.022), (.032, 1.000), (.020, .972), (0, .962)]), fill=(150, 154, 160)); d.polygon(q([(0, 1.014), (.018, 1.014), (.026, .999), (.016, .978), (0, .970)]), fill=(46, 49, 54)); d.ellipse([*q([(-.012, 1.006)])[0], *q([(.012, .984)])[0]], fill=(120, 126, 134), outline=(76, 80, 86), width=10); d.line(q([(0, 1.057), (.109, 1.066)]), fill=(96, 98, 102), width=8); taruh('lampu', im)
    # position lamps: a row of cells in a smoked glass, a light rod along the top
    im, d, W, H = kanvas('posisi', 4, (34, 36, 40)); q = lambda P: [((3 + (a - .026) * 1130) * 4, (3 + (.781 - b) * 1060) * 4) for a, b in P]
    for i in range(11): a = .034 + i * .0108; o = .7005 + i * .0062; d.polygon(q([(a, o + .004 + i * .0011), (a + .0088, o + .010 + i * .0012), (a + .0088, o - .006 + i * .0004), (a, o - .008 + i * .0004)]), fill=(104, 108, 114)); d.polygon(q([(a + .002, o + .003), (a + .0065, o + .006), (a + .0065, o - .002), (a + .002, o - .004)]), fill=(206, 212, 218))
    d.line(q([(.028, .694), (.045, .7085), (.079, .7285), (.124, .7575), (.152, .7755)]), fill=(238, 242, 246), width=12, joint='curve'); taruh('posisi', im)
    # front indicators: a clear glass with fine ribs, an amber bulb behind it
    im, d, W, H = kanvas('sein', 4, (146, 148, 150)); [d.line([(x, 0), (x - H * .4, H)], fill=(184, 186, 189) if i % 2 else (112, 114, 118), width=7) for i, x in enumerate(range(0, int(W * 1.5), 26))]; I = Image.new('L', im.size, 0); ImageDraw.Draw(I).ellipse((W * .30, H * .22, W * .66, H * .82), fill=170); im.paste((190, 92, 22), (0, 0), I.filter(ImageFilter.GaussianBlur(22))); d.ellipse((W * .42, H * .40, W * .53, H * .62), fill=(214, 140, 60)); taruh('sein', im)
    # tail lamp: cells in deep red, the brake lamp in the middle, a lighter rim
    im, d, W, H = kanvas('ekor', 4, (118, 8, 12)); [d.line([(0, y), (W, y)], fill=(86, 4, 8), width=6) for y in range(0, H, 34)]; [d.line([(x, 0), (x, H)], fill=(146, 14, 18), width=5) for x in range(0, W, 44)]; d.polygon([(W * .36, H * .10), (W * .64, H * .10), (W * .60, H * .78), (W * .40, H * .78)], fill=(186, 18, 20)); [d.ellipse((W * (.41 + .06 * i) - 9, H * (.24 + .15 * j) - 9, W * (.41 + .06 * i) + 9, H * (.24 + .15 * j) + 9), fill=(250, 96, 84)) for i in range(4) for j in range(4)]; d.line([(0, H * .30), (W * .34, H * .02)], fill=(222, 60, 54), width=12); d.line([(W, H * .30), (W * .66, H * .02)], fill=(222, 60, 54), width=12); d.rectangle((0, H * .90, W, H), fill=(40, 4, 6)); taruh('ekor', im)
    # dial: one wide liquid crystal screen: speed in large figures, a bar of revolutions that grows over it, fuel cells, small lamps on both sides
    im, d, W, H = kanvas('jam', 5, (9, 10, 11)); d.rounded_rectangle((W * .11, H * .10, W * .89, H * .90), 50, fill=(148, 166, 160), outline=(40, 44, 46), width=10); K_ = (22, 28, 28); F_ = lambda s: ImageFont.load_default(s)
    for i in range(16): t = i / 15; d.polygon([(W * (.16 + .68 * t), H * (.34 - .14 * t)), (W * (.19 + .68 * t), H * (.335 - .14 * t)), (W * (.19 + .68 * t), H * .40), (W * (.16 + .68 * t), H * .40)], fill=K_ if i < 5 else (118, 134, 130))
    d.text((W * .50, H * .62), '0', font=F_(200), fill=K_, anchor='mm'); d.text((W * .25, H * .62), 'N', font=F_(130), fill=K_, anchor='mm'); [d.rectangle((W * (.68 + .034 * i), H * (.70 - .02 * i), W * (.70 + .034 * i), H * .80), fill=K_ if i < 4 else (118, 134, 130)) for i in range(5)]; [d.line([(W * .14, H * .46), (W * .86, H * .46)], fill=(100, 116, 112), width=5)]
    for X0, Y0, c in ((.055, .26, (40, 190, 80)), (.055, .50, (230, 140, 20)), (.055, .74, (40, 90, 220)), (.945, .26, (40, 190, 80)), (.945, .50, (220, 30, 24)), (.945, .74, (230, 140, 20))): d.ellipse((W * X0 - 18, H * Y0 - 18, W * X0 + 18, H * Y0 + 18), fill=tuple(int(q * .55) for q in c))
    taruh('jam', im)
    # the tile of all plain parts: blotches, specks, short scratches
    x0, y0, x1, y1 = PETAK['umum']; h, w = y1 - y0, x1 - x0; r = np.exp(.10 * bising(h, w, 26) + .08 * bising(h, w, 9) + .07 * bising(h, w, 3)); r *= 1 - .30 * np.clip(bising(h, w, 5) - 1.6, 0, 1); r += .6 * np.clip(bising(h, w, 3) - 2.2, 0, 1) + gores(h, w, [(g.random() * w, g.random() * h, 5 + 22 * g.random() ** 2, g.normal(0, .5), .2 + .7 * g.random()) for _ in range(260)], .5); G[y0:y1, x0:x1] = DASAR * np.clip(r, .3, 3)[..., None] * np.array([1.02, 1, .97])
    x0, y0, x1, y1 = PETAK['putih']; G[y0:y1, x0:x1] = 1; G = np.clip(G, 0, 1); return Image.fromarray(np.round(255 * np.where(G <= .0031308, G * 12.92, 1.055 * G ** (1 / 2.4) - .055)).astype(np.uint8))

def simpan():
    L, B = susun(); L = aus(L); im = gambar(); lo, hi = L['V'].min(0), L['V'].max(0); size = dict(w=round(float(hi[0] - lo[0]), 2), h=round(float(hi[1]), 2), l=round(float(hi[2] - lo[2]), 2)); kd.save('p_mxking', [L], im, size); print('p_mxking:', size, len(L['F']), 'triangles,', len(L['V']), 'corners; lowest', round(float(lo[1]), 4), 'z', round(float(lo[2]), 3), round(float(hi[2]), 3)); im.save(os.path.join(kd.ROOT, '.work', 'mxking_gambar.png')) if '--gambar' in sys.argv else None
    if '--daftar' in sys.argv: [print(f"  {k:18s}", sum(len(p['F']) for p in out if p['name'] == k)) for k in sorted({p['name'] for p in out})]
    if '--potong' in sys.argv:
        for p in out:
            if p['name'] in ('knalpot', 'ujung_knalpot', 'sekrup_knalpot', 'pipa_knalpot', 'klem'): V = p['V']; i = V[:, 2].argmin(); print(' ', p['name'], len(p['F']), V[i].round(3).tolist(), 'z', V[:, 2].min().round(3), V[:, 2].max().round(3))
    if '--miring' in sys.argv:  # a part at x, y meets the road at atan((y - y of the tyre's edge) / ...): the wheel rolls over its round tread
        for s in (1, -1):
            best = []
            for p in out:
                if 'roda' in p['name']: continue
                V = p['V'][p['V'][:, 0] * s > .03]
                if len(V): a = np.degrees(np.arctan2(V[:, 1], V[:, 0] * s)); i = a.argmin(); best.append((round(float(a[i]), 1), p['name'], V[i].round(3).tolist()))
            print('left' if s > 0 else 'right', sorted(best, key=lambda q: q[0])[:6])
    return L, im

if __name__ == '__main__': bangun(); simpan()
