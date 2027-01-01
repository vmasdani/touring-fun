# Builds the "Max-Tor 09" (jalan-desa/assets/models/p_naked.glb) from tools/naked_asal.glb, the model "Three Cylinder Naked Street Bike" by Jamie Hamel-Smith (CC BY 4.0) as the
# game had it until 2027-01-01: its round headlamp is taken off and an angular one built in code after a photograph, and it gets its own colours. Needs nothing outside the repository.
#
#   python -P tools/naked.py  and then  python -P tools/cat_motor.py naked
#
# tools/naked_asal.glb stays as it is: about ten other builders take small parts out of it by number (DONOR in tools/cat_motor.py). The picture p_naked.jpg is plain white and is not written.
# The places were solved from the photograph (front right, the camera fitted to axles, tyres, fork clamps and bar ends; errors 1 to 8 pixels of 600): a corner and its mirror image
# give half width, height and depth. Metres, nose at +z, y = 0 at the road, +x the left side. The hidden back of the lamp is a guess.
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import xsr as X
from cat_motor import Motor, tulis, MOD

# ---------- colours: (r, g, b in linear light, roughness, metalness) ----------
CAT = (.40, .41, .425, .36, 0)  # the paint: a light cool grey. Nothing else has this roughness, tools/cat/naked.json asks for it
BIRU = (.010, .28, .74, .30, 0)  # both wheels, and the stripe on the tank
GARPU = (.022, .022, .024, .34, .5)  # the fork tubes with their caps, the parts of the front calipers and the carriers of the front discs: gold in the original
KEDOK, DALAM, BRAKET, KACA, CERMIN, TUDUNG, BOHLAM = (.020, .020, .022, .46, 0), (.008, .008, .009, .7, 0), (.016, .016, .017, .5, .2), (.16, .17, .18, .12, .3), (.80, .82, .85, .16, .8), (.30, .31, .33, .3, .7), (.93, .94, .96, .1, .6)
SEIN, SEIN2, BAUT = (.80, .36, .07, .18, 0), (.86, .70, .50, .14, 0), (.36, .36, .37, .35, .8)
LAMPU = [36, 39, 47, 60, 118, 187, 130, 134, 233, 235, 256, 301, 308, 310, 462, 501, 508, 619, 653, 667, 726, 734, 740, 741, 747, 752, 903, 944, 1008, 1083, 1087, 1096, 1109, 1110, 1117, 1118, 1124, 1129, 1134]  # round lamp, its ring and bolts, old indicators, and a lump of cables that stood in front of the new plate
RATA = {'kedok', 'reflektor', 'braket'}  # flat faces, a fold is a fold

def cincin(T, W, M, B, at, bt):  # a ring of ten corners from four on the left side (x, y, z) and the depth of the two in the middle
    k = lambda p: (-p[0], p[1], p[2]); return [(0, T[1], at), T, W, M, B, (0, B[1], bt), k(B), k(M), k(W), k(T)]
def sambung(A, B, mat, nama):  # a band of quads between two rings
    n = len(A); return X._isi(nama, list(A) + list(B), [t for i in range(n) for j in [(i + 1) % n] for t in ([i, j, i + n], [j, j + n, i + n])], mat)

def lampu():
    L = cincin((.097, .917, .532), (.117, .884, .536), (.088, .840, .569), (.045, .796, .598), .542, .604)  # edge of the lens
    bibir = cincin((.101, .923, .533), (.124, .8835, .537), (.0935, .8355, .573), (.0475, .789, .604), .544, .610); lipat = cincin((.104, .929, .527), (.131, .882, .530), (.0975, .831, .568), (.049, .778, .6015), .538, .608)
    sisi = cincin((.101, .948, .497), (.141, .922, .449), (.116, .832, .494), (.055, .773, .556), .503, .560); blk = cincin((.085, .940, .470), (.118, .915, .432), (.095, .842, .470), (.045, .785, .530), .470, .530)
    for A, B in ((bibir, lipat), (lipat, sisi), (sisi, blk)): sambung(A, B, KEDOK, 'kedok')
    c = np.mean(blk, 0) - [0, 0, .01]; X._isi('kedok', blk + [c], [[i, (i + 1) % 10, 10] for i in range(10)], DALAM); dlm = [(x, y, z - .005) for x, y, z in L]; sambung(bibir, dlm, DALAM, 'kedok')
    # the lens: a darker clear rim, then the bright reflector in facets that deepens toward the bulb. Nothing in a bike's model is transparent, so the glass itself is left out
    P = np.array(dlm); E = np.vstack([[p, (p + q) / 2] for p, q in zip(P, np.roll(P, -1, 0))]); m = np.array([0, .866, .553]); n = len(E); a = (np.arange(n) % 2)
    ring = lambda f, d, g=0: E * [f, f, 1] + [0, m[1] * (1 - f), 0] - np.column_stack([np.zeros(n), np.zeros(n), (E[:, 2] - m[2]) * (1 - f) + d + g * a])
    R = [ring(1, 0), ring(.86, .005), ring(.80, .018), ring(.52, .026, .0045), ring(.24, .034, -.003)]
    sambung(R[0], R[1], KACA, 'reflektor'); sambung(R[1], R[2], TUDUNG, 'reflektor'); [X._isi('reflektor', list(R[q]) + list(R[q + 1]), [t for i in range(n) for j in [(i + 1) % n] for t in (([i, j, i + n], [j, j + n, i + n]) if i % 2 else ([i, j, j + n], [i, j + n, i + n]))], CERMIN) for q in (2, 3)]  # every other fold runs the other way, or the facets turn like a fan
    q = R[4].mean(0); X._isi('reflektor', list(R[4]) + [q], [[i, (i + 1) % n, n] for i in range(n)], CERMIN); X.putar(tuple(q), (0, 0, 1), [(0, .019), (.026, .0175), (.029, .015), (.029, .0125)], TUDUNG, 12, 'tudung'); X.putar(tuple(q), (0, 0, 1), [(.027, .0125), (.030, .008), (.031, 1e-9)], BOHLAM, 12, 'tudung')
    for s in (1, -1): X.putar((s * .131, .868, .500), (s, 0, .25), [(-.004, .0065), (.004, .0055), (.004, 1e-9)], BAUT, 6, 'baut')

def braket():  # the plate over the lamp that carries the indicators, its two rails and bolts; the original stays at the fork are kept
    n = np.array([0, .059, .056]) / .0813; a, b = np.array([.074, .944, .503]), np.array([.080, .986, .459]); k = np.array([-1, 1, 1]); V = [a, a * k, b * k, b]; V = V + [v - n * .006 for v in V]
    X._isi('braket', V, [[0, 1, 2], [0, 2, 3], [4, 6, 5], [4, 7, 6]] + [t for i in range(4) for j in [(i + 1) % 4] for t in ([i, i + 4, j], [j, i + 4, j + 4])], BRAKET)
    for s in (1, -1):
        e = np.array([s, 1, 1]); q = np.array([s * .006, 0, 0]); A, B = a * e, b * e; V = [A - q, A + q, B + q, B - q]; V = [v + n * .007 for v in V] + [v - n * .008 for v in V]
        X._isi('braket', V, [[0, 1, 2], [0, 2, 3]] + [t for i in range(4) for j in [(i + 1) % 4] for t in ([i, i + 4, j], [j, i + 4, j + 4])], KEDOK); X.putar(tuple((A * .6 + B * .4) * [.72, 1, 1]), tuple(n), [(0, .006), (.004, .005), (.004, 1e-9)], BAUT, 6, 'baut')
    for s in (1, -1):  # indicators: a stalk of rubber that widens, a clear lens with the amber bulb behind it
        c = (s * .070, .958, .474); X.putar(c, (s, 0, 0), [(0, .0115), (.050, .0125), (.072, .0185), (.088, .0215), (.094, .0215), (.094, .019)], BRAKET, 10, 'sein'); X.putar(c, (s, 0, 0), [(.093, .0200), (.106, .0200)], SEIN2, 10, 'sein'); X.putar(c, (s, 0, 0), [(.106, .0200), (.121, .0170)], SEIN, 10, 'sein'); X.putar(c, (s, 0, 0), [(.121, .0170), (.133, .0105), (.138, 1e-9)], SEIN2, 10, 'sein')

def garis(m):  # the stripe: every triangle of the side of the tank cut to the stripe's outline as seen from the side, 1.5 mm proud, with the tank's own shading
    Nm = m.A[m.p['attributes']['NORMAL']].astype(float); kc = lambda a, b: a[0] * b[1] - a[1] * b[0]
    for s in (1, -1):
        for P in STRIP:
            P = np.array(P, float); P = P if kc(P[1] - P[0], P[2] - P[0]) > 0 else P[::-1]; V, F, N = [], [], []
            for t in m.F[(m.komp == 2) & (m.bahan == 15) & m.ada & (m.cen[:, 0] * s > .05)]:
                Q = m.V[t]; c = [np.array([q[2], q[1], q[0], *n]) for q, n in zip(Q, Nm[t])]  # z, y, x and the normal
                for a, b in zip(P, np.roll(P, -1, 0)):
                    d = [kc(b - a, q[:2] - a) for q in c]; r = []
                    for i in range(len(c)):
                        k = (i + 1) % len(c)
                        if d[i] >= 0: r.append(c[i])
                        if d[i] * d[k] < 0: r.append(c[i] + (c[k] - c[i]) * d[i] / (d[i] - d[k]))
                    c = r
                    if len(c) < 3: break
                if len(c) < 3: continue
                o = len(V); n = [q[3:] / np.linalg.norm(q[3:]) for q in c]; V += [[q[2] + e[0] * .0015, q[1] + e[1] * .0015, q[0] + e[2] * .0015] for q, e in zip(c, n)]; N += n; G = [[o, o + i, o + i + 1] for i in range(1, len(c) - 1)]; A = np.array([V[i] for i in G[0]]); F += G if np.cross(A[1] - A[0], A[2] - A[0]) @ n[0] > 0 else [g[::-1] for g in G]
            X.out.append(dict(name='garis', V=np.array(V), F=np.array(F), N=np.array(N), mat=BIRU, UV=np.full((len(V), 2), .5), roda=None))
STRIP = [[(.262, .905), (.215, .838), (.190, .838), (.237, .905)], [(.215, .838), (.03, .838), (.03, .831), (.210, .831)]]  # corners (z, y) of the slash and of the thin line: convex

def bangun():
    m = Motor('naked'); j, A, p = m.j, m.A, m.p; at = p['attributes']; C, RM = A[at['COLOR_0']], A[at['TEXCOORD_1']]; n0 = int(m.ada.sum())
    def warna(sel, mat): u = np.unique(m.F[sel & m.ada]); C[u, :3] = mat[:3]; RM[u] = mat[3:]
    abu = (m.bahan == 15); warna(abu, CAT); warna(np.isin(m.komp, (3, 4)), BIRU); warna(np.isin(m.komp, (20, 21)) & np.isin(m.bahan, (19, 29)) | (np.isin(m.komp, (24, 26)) | m.roda) & (m.bahan == 19), GARPU)
    buang = np.isin(m.komp, LAMPU); z = m.cen[buang & m.ada]; assert z[:, 2].min() > .47 and z[:, 1].min() > .78 and 700 < len(z) < 1100, 'tools/naked_asal.glb is not the file these numbers were read from'
    lampu(); braket(); garis(m); V, N, M, F = [m.V], [A[at['NORMAL']]], [], [m.F[~buang & m.ada]]; n = len(m.V); D = []
    for q in X.out:
        T = q['V'][q['F']]; L = dict(V=q['V'], UV=q['UV'], C=np.tile((*q['mat'][:3], 1), (len(q['V']), 1)), RM=np.tile(q['mat'][3:], (len(q['V']), 1)), WH=np.zeros((len(q['V']), 2)), F=q['F'])
        if q['name'] in RATA: k = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); k /= np.linalg.norm(k, axis=1)[:, None]; i = q['F'].ravel(); L = dict(V=q['V'][i], N=np.repeat(k, 3, 0), F=np.arange(len(i)).reshape(-1, 3))
        elif 'N' in q: L = dict(V=q['V'], N=q['N'], F=q['F'])
        else: L = X.halus(L)
        k = len(L['V']); V.append(L['V']); N.append(L['N']); F.append(L['F'] + n); M += [q['mat']] * k; n += k
    M = np.array(M); k = len(M); baru = {'POSITION': np.vstack(V), 'NORMAL': np.vstack(N), 'TEXCOORD_0': np.vstack([A[at['TEXCOORD_0']], np.full((k, 2), .5)]), 'COLOR_0': np.vstack([C, np.column_stack([M[:, :3], np.ones(k)])]), 'TEXCOORD_1': np.vstack([RM, M[:, 3:]]), '_WHEEL': np.vstack([A[at['_WHEEL']], np.zeros((k, 2))])}
    F = np.vstack(F); u, i = np.unique(F, return_inverse=True)  # corners that no triangle uses any more go
    for a, d in baru.items(): A[at[a]] = d[u].astype(np.float32)
    F = i.reshape(-1, 3); A[p['indices']] = F.reshape(-1); tulis(os.path.join(MOD, 'p_naked.glb'), j, A); W = baru['POSITION'][u]
    print('p_naked:', len(F), 'triangles (before', n0, '), head off', int((buang & m.ada).sum()), 'on', sum(len(q['F']) for q in X.out), ';', len(u), 'corners;', 'size', np.round(W.min(0), 3).tolist(), np.round(W.max(0), 3).tolist())
if __name__ == '__main__': bangun()
