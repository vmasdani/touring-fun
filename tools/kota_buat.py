"""Makes the street network of Jakarta and PIK ONCE and writes it as data: jalan-desa/src/gunung/kota_data.js.
The game only reads that file, so the city is the same on every start.

    python tools/kota_buat.py --out .work/jakarta/jalan-desa/src/gunung/kota_data.js [--png map.png] [--seed 1945]
    python tools/kota_cek.py  --data .work/jakarta/jalan-desa/src/gunung/kota_data.js      # must print PASS on every line

HOW TO RESERVE LAND (a plaza, a bridge approach, a parking court ...): add a line to RESERVED below, [name, x, z, width along x,
length along z], then run the two commands above. No generated street enters the plot (plus a margin of 3 m of pavement), it shows up
as `RESERVED` in the data, and city.js puts no building and no tree on it (function `reserved`). A street you want at a fixed place goes
into skeleton(): R.road([[x, z], ...], class, name). Classes: 0 avenue with a median, 1 street, 2 alley. If the checker complains about a block
that became too small, move the plot a few metres or try another --seed. Coordinates: +z is north, +x is WEST (the map is drawn mirrored).

The avenues echo the real city as far as the fixed landmarks allow; the names are those of real streets. Input: tools/kota_utama.json (samples
of the main road, see kota_dump.py), which also holds the interchange ramps and the landmark plots.
"""
import argparse, json, math, os, random
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import split as cutpoly
from shapely.prepared import prep

HERE = os.path.dirname(os.path.abspath(__file__))
COURTS = [('klasik 1', -58, 50), ('modern 1', 396, 478), ('modern 2', -236, -132), ('klasik 2', -496, -388)]  # [name, x of the entrance, x of the exit]: lanes in front of shop rows, also read by pik.js
RESERVED = [  # [name, x, z, width along x, length along z]
    # Pantjoran (see pik.js): the paved lane 'Jl. Pantjoran' passes between these plots
    ['pantjoran barat', 206, 4164, 40, 196], ['pagoda', 176.5, 4123, 19, 50], ['pantjoran timur', 138, 4132, 16, 132], ['pantjoran depan', 163, 4229, 27, 66], ['pantjoran sudut', 151.5, 4172, 11, 44], ['pantjoran selatan', 181.5, 4090, 9, 18],
    # shop rows with a parking court: a strip for the houses and an island between their lane and the boulevard
] + [q for n, a, b in COURTS for q in ([f'{n} toko', (a + b) / 2, 4217.5, b - a + 30, 33], [f'{n} parkir', (a + b) / 2, 4251.5, b - a - 12, 20])] + [
    # skyline at the western bridge
    ['menara kaca', 862, 4164, 190, 186], ['menara huni', 598, 4164, 184, 186],
]
HW = [7.6, 5.0, 2.9]            # half widths: avenue, street, alley
WALK = 3.0
XMIN, XMAX, SOUTH = -1368, 1368, 2150
CANAL = (3889, 4031)
OUT_W, OUT_E = 1292, -1292      # perimeter streets
MIN_GAP = [44, 36, 32]          # smallest distance between junctions along a street, by class of the new street
MAIN_GAP = 70

ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--png'); ap.add_argument('--seed', type=int, default=1946)
ap.add_argument('--utama', default=os.path.join(HERE, 'kota_utama.json'))
A = ap.parse_args(); rnd = random.Random(A.seed); U = json.load(open(A.utama))
MW = 11.8                       # main road: half width with its shoulders


def length(P): return sum(math.dist(P[i], P[i + 1]) for i in range(len(P) - 1))


def cut(P, t):  # splits a polyline at distance t
    s = 0
    for i in range(len(P) - 1):
        l = math.dist(P[i], P[i + 1])
        if s + l >= t:
            f = (t - s) / l; p = (P[i][0] + (P[i + 1][0] - P[i][0]) * f, P[i][1] + (P[i + 1][1] - P[i][1]) * f)
            return P[:i + 1] + ([p] if f > 1e-6 else []), [p] + (P[i + 1:] if f < 1 - 1e-6 else P[i + 2:])
        s += l
    return P, [P[-1]]


def spline(Q, step=9):  # Catmull-Rom through the points
    if len(Q) < 3: return [tuple(q) for q in Q]
    P = []; E = [(2 * Q[0][0] - Q[1][0], 2 * Q[0][1] - Q[1][1])] + list(Q) + [(2 * Q[-1][0] - Q[-2][0], 2 * Q[-1][1] - Q[-2][1])]
    for i in range(1, len(E) - 2):
        a, b, c, d = E[i - 1:i + 3]; n = max(1, round(math.dist(b, c) / step)); straight = abs((c[0] - b[0]) * (b[1] - a[1]) - (c[1] - b[1]) * (b[0] - a[0])) + abs((d[0] - c[0]) * (c[1] - b[1]) - (d[1] - c[1]) * (c[0] - b[0])) < 1e-6
        if straight: n = 1
        for j in range(n):
            t = j / n; P.append(tuple(0.5 * (2 * b[k] + t * (c[k] - a[k] + t * (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k] + t * (3 * (b[k] - c[k]) + d[k] - a[k])))) for k in (0, 1)))
    P.append(tuple(Q[-1])); return P


class Net:
    def __init__(self): self.N = []; self.E = {}; self.k = 0; self.adj = {}; self.names = []

    def node(self, p, tol=0.6):
        for i, q in enumerate(self.N):
            if math.dist(p, q) < tol: return i
        self.N.append((p[0], p[1])); self.adj[len(self.N) - 1] = set(); return len(self.N) - 1

    def edge(self, P, cls, name=0, main=False, fixed=False):
        a, b = self.node(P[0]), self.node(P[-1]); P = [self.N[a]] + list(P[1:-1]) + [self.N[b]]; k = self.k; self.k += 1
        self.E[k] = dict(a=a, b=b, P=P, cls=cls, name=name, main=main, fixed=fixed, L=length(P)); self.adj[a].add(k); self.adj[b].add(k); return k

    def split(self, k, t):
        e = self.E[k]
        if t < 0.6: return e['a']
        if t > e['L'] - 0.6: return e['b']
        P, Q = cut(e['P'], t); n = self.node(P[-1]); self.adj[e['a']].discard(k); self.adj[e['b']].discard(k); del self.E[k]
        for R in (P, Q): self.edge(R, e['cls'], e['name'], e['main'], e['fixed'])
        return n

    def at(self, p):  # the node at p, cutting an edge that passes there
        for i, q in enumerate(self.N):
            if math.dist(p, q) < 0.6: return i
        for k, e in list(self.E.items()):
            g = LineString(e['P'])
            if g.distance(Point(p)) < 0.6: return self.split(k, g.project(Point(p)))
        return self.node(p)

    def road(self, Q, cls, name='', curve=True, fixed=True):  # adds a line and joins it to everything it crosses
        if name and name not in self.names: self.names.append(name)
        def snap(p):  # an end that nearly touches a line is put on it
            D = [(LineString(e['P']).distance(Point(p)), k) for k, e in self.E.items()]; d, k = min(D) if D else (99, 0)
            if not 0.01 < d < 14: return p
            g = LineString(self.E[k]['P']); v = g.interpolate(g.project(Point(p))); return (v.x, v.y)
        Q = [snap(Q[0])] + list(Q[1:-1]) + [snap(Q[-1])]; P = spline(Q) if curve else [tuple(q) for q in Q]; g = LineString(P); T = {0.0, g.length}
        self.at(P[0]); self.at(P[-1]); hits = []
        for k, e in list(self.E.items()):
            x = g.intersection(LineString(e['P']))
            for p in ([x] if x.geom_type == 'Point' else getattr(x, 'geoms', [])):
                if p.geom_type == 'Point': hits.append((p.x, p.y))
        for q in self.N:
            if g.distance(Point(q)) < 0.6: hits.append(q)
        for p in hits: self.at(p); T.add(g.project(Point(p)))
        T = sorted(T); S = [T[0]]
        for t in T[1:]:
            if t - S[-1] > 1: S.append(t)
        S[-1] = g.length; rest = P; s = 0
        for t in S[1:]:
            a, rest = cut(rest, t - s); s = t; a = [self.N[self.at(a[0])]] + a[1:-1] + [self.N[self.at(a[-1])]]; self.edge(a, cls, self.names.index(name) + 1 if name else 0, False, fixed)

    def out(self, k, n):  # direction of edge k leaving node n
        e = self.E[k]; P = e['P'] if e['a'] == n else e['P'][::-1]; q = P[1]
        for p in P[1:]:
            q = p
            if math.dist(p, P[0]) > 7: break
        return math.atan2(q[1] - P[0][1], q[0] - P[0][0])

    def faces(self):
        nxt = {}
        for n, L in self.adj.items():
            S = sorted(L, key=lambda k: math.atan2(*(lambda P: (P[1][1] - P[0][1], P[1][0] - P[0][0]))(self.E[k]['P'] if self.E[k]['a'] == n else self.E[k]['P'][::-1])))
            for i, k in enumerate(S): nxt[(k, n)] = S[i - 1]  # arriving at n by k: leave by the next one clockwise
        seen = set(); F = []
        for k, e in self.E.items():
            for s in (e['a'], e['b']):
                if (k, s) in seen: continue
                L = []; q = (k, s)
                while q not in seen:
                    seen.add(q); L.append(q); f = self.E[q[0]]; t = f['b'] if f['a'] == q[1] else f['a']; q = (nxt[(q[0], t)], t)
                P = []
                for k2, s2 in L: f = self.E[k2]; P += (f['P'] if f['a'] == s2 else f['P'][::-1])[:-1]
                if len(P) > 2 and sum(P[i - 1][0] * P[i][1] - P[i][0] * P[i - 1][1] for i in range(len(P))) > 0: F.append((L, P))
        return F


R = Net()
# ---------- the main road, from its real samples ----------
idx = [i for i in range(U['M']) if U['Z'][i] > SOUTH + 6]; assert idx[-1] - idx[0] == len(idx) - 1
MP = [(U['X'][i], U['Z'][i]) for i in idx]; ML = [U['LIFT'][i] for i in idx]; MH = [U['H'][i] for i in idx]
R.names.append(''); R.edge(MP[::3] + ([MP[-1]] if (len(MP) - 1) % 3 else []), 0, 1, True, True)
mainG = LineString(MP); OPEN = []  # stretches of the main road where a street may join
for j in range(20, len(MP) - 20):
    z = MP[j][1]; bend = abs(math.atan2(math.sin(MH[j + 12] - MH[j - 12]), math.cos(MH[j + 12] - MH[j - 12])))
    OPEN.append((mainG.project(Point(MP[j])), abs(U['Y'][idx[j]] - 5) < 0.2 and max(ML[j - 8:j + 9]) < 0.03 and bend < 0.05 and not CANAL[0] - 22 < z < CANAL[1] + 22 and not 3462 < z < 3558 and z > SOUTH + 60))
SHUT = {round(u) + d for u, o in OPEN if not o for d in range(-9, 10)}
near_main = lambda x, z: min(MP, key=lambda p: (p[0] - x) ** 2 + (p[1] - z) ** 2)


# ---------- fixed avenues and streets ----------
def skeleton():
    sw = near_main(-882.4, 2357.6); nw, ne = near_main(-879.5, 4254.5), near_main(699.5, 4254.5)
    r = R.road
    # perimeter, a little uneven
    r([(XMIN, 2340), (OUT_E, 2340), (-1000, 2340), (-945, 2341), (-918, 2347), sw], 0, 'Jl. TB Simatupang')
    # the main road still comes down from the hills at the south-east corner (14 m at z = 2236, level only from x = -320 on), so the avenue swings round that corner and ends on Jl. Metro Pondok Indah, 90 m from the main road
    r([(-360, 2430), (-306, 2426), (-240, 2410), (-180, 2380), (-126, 2346), (-62, 2340), (720, 2340), (OUT_W, 2340), (XMAX, 2340)], 0, 'Jl. TB Simatupang')
    r([near_main(-404, 2340), (-406, 2300), (-436, 2250), (-520, 2224), (-800, 2232), (-1050, 2222), (-1240, 2230), (-1284, 2262), (OUT_E, 2340)], 1, 'Jl. Raya Cilandak KKO')
    r([(-62, 2340), (-60, 2300), (-30, 2252), (40, 2230), (200, 2222), (460, 2234), near_main(720, 2230)], 1, 'Jl. RS Fatmawati Raya'); r([near_main(720, 2230), (900, 2224), (1230, 2232), (1284, 2262), (OUT_W, 2340)], 1, 'Jl. RS Fatmawati Raya')
    r([(OUT_E, 2340), (-1296, 2600), (-1282, 2880), (-1298, 3240), (-1284, 3600), (-1290, 3780), (-1262, 3846), (-1200, 3860), near_main(-900, 3858)], 1, 'Jl. Jenderal Ahmad Yani')
    r([(OUT_W, 2340), (1284, 2620), (1300, 2880), (1286, 3240), (1298, 3600), (1290, 3790), (1262, 3848), (1200, 3860), near_main(720, 3858)], 1, 'Jl. Letjen S. Parman')
    r([near_main(-900, 3858), (-700, 3852), (-420, 3862), (-150, 3852), (0, 3856), (240, 3862), (500, 3852), near_main(720, 3858)], 1, 'Jl. Mangga Dua Raya')
    # the axis: Semanggi, along the stadium, Bundaran HI
    r([(360, 2340), (360, 2700)], 0, 'Jl. Jenderal Sudirman'); r([(360, 2700), (360, 3062)], 1, 'Jl. Jenderal Sudirman')
    r([(360, 3062), (356, 3110), (324, 3180), (282, 3240), (228, 3308), (193, 3365), (180.5, 3426), (176, 3490), (160, 3548), (118, 3584), (60, 3597), (0, 3600)], 0, 'Jl. MH Thamrin')
    # cross avenue at Semanggi, level crossing under the flyover, on the lid of the underpass
    r([(-900, 2880), (-540, 2880), (0, 2880), (360, 2880), (720, 2880)], 0, 'Jl. Gatot Subroto'); r([(OUT_E, 2880), (-1100, 2894), (-1000, 2884), (-940, 2880), (-900, 2880)], 0, 'Jl. Gatot Subroto'); r([(720, 2880), (800, 2880), (980, 2868), (1140, 2874), (1300, 2880)], 0, 'Jl. Gatot Subroto')
    # through the ring interchange and the underpass in the east
    r([(-900, 3240), (-540, 3240), (0, 3240), (282, 3240)], 1, 'Jl. Mampang Prapatan'); r([(OUT_E - 6, 3240), (-1150, 3228), (-980, 3240), (-900, 3240)], 1, 'Jl. Mampang Prapatan')
    r([(60, 2340), (58, 2400), (30, 2560), (4, 2700), (0, 2780)], 1, 'Jl. Kemang Raya'); r([(0, 2780), (0, 3240)], 1, 'Jl. Kemang Raya', False); r([(0, 3240), (0, 3600)], 1, 'Jl. Teuku Cik Ditiro', False); r([(0, 3600), (0, 3720)], 1, 'Jl. Hayam Wuruk', False); r([(0, 3720), (-6, 3790), (0, 3856)], 1, 'Jl. Hayam Wuruk')
    r([(-360, 2340), (-360, 2430), (-360, 3040)], 1, 'Jl. Metro Pondok Indah', False); r([(-360, 3040), (-352, 3140), (-360, 3240)], 1, 'Jl. Metro Pondok Indah')
    r([(-540, 2880), (-540, 3300)], 1, 'Jl. Radio Dalam Raya', False)
    # four avenues around Monas (the main road is the fourth), the northern one leads past the stadium to the axis
    r([(282, 3240), (720, 3240)], 0, 'Jl. Medan Merdeka Selatan'); r([(535, 3240), (535, 3426)], 0, 'Jl. Medan Merdeka Timur', False); r([(180.5, 3426), (535, 3426), (720, 3426)], 0, 'Jl. Medan Merdeka Utara', False)
    r([(720, 3240), (800, 3242), (1000, 3262), (1180, 3250), (1286, 3240)], 1, 'Jl. Tomang Raya')
    # east of the roundabout, and a few slanting and curved streets
    r([(0, 3600), (-60, 3600), (-190, 3606), (-420, 3618), (-640, 3606), near_main(-900, 3622)], 1, 'Jl. Imam Bonjol')
    r([near_main(-650, 2340), (-632, 2390), (-560, 2510), (-440, 2640), (-388, 2676), (-360, 2684)], 1, 'Jl. Panglima Polim')
    r([near_main(720, 2580), (770, 2586), (880, 2650), (1010, 2790), (1068, 2870.8)], 1, 'Jl. Palmerah Barat'); r([(1068, 2870.8), (1120, 2960), (1190, 3080), (1240, 3120), (1291, 3130)], 1, 'Jl. Palmerah Barat')
    r([near_main(-900, 2660), (-950, 2664), (-1040, 2720), (-1120, 2820), (-1150, 2891)], 1, 'Jl. HR Rasuna Said')
    r([(-540, 3300), (-520, 3380), (-440, 3480), (-330, 3560), (-300, 3612)], 1, 'Jl. Cikini Raya')
    # PIK: a planned district, straight boulevards
    r([nw, (-912, 4269), (-945, 4275), (-1200, 4275), (OUT_E, 4275)], 0, 'Jl. Marina Indah', True); r([ne, (732, 4269), (765, 4275), (1100, 4275), (OUT_W, 4275)], 0, 'Jl. Marina Indah', True)
    r([(OUT_E, 4275), (OUT_E, 4060)], 1, '', False); r([(OUT_W, 4275), (OUT_W, 4060)], 1, 'Jl. Pantai Indah Barat', False)
    r([(OUT_E, 4060), near_main(-900, 4060)], 1, 'Jl. Pantai Indah Selatan', False); r([near_main(-900, 4060), near_main(720, 4060)], 1, 'Jl. Pantai Indah Selatan', False); r([near_main(720, 4060), (OUT_W, 4060)], 1, 'Jl. Pantai Indah Selatan', False)
    for x in (-540, -90, 360): r([(x, 4060), near_main(x, 4275)], 0, 'Jl. Pantai Indah Utara', False)
    r([near_main(180, 4275), (180, 4196), (175, 4172), (161, 4148), (157, 4125), (160, 4100), (171, 4078), (180, 4060)], 2, 'Jl. Pantjoran')
    for _, a, b in COURTS: r([near_main(a, 4275), (a, 4243), (a + 5, 4238), (b - 5, 4238), (b, 4243), near_main(b, 4275)], 2, '', False)


skeleton()
# ---------- keep-out plots ----------
LOTS = [(q[1] - q[3] / 2, q[2] - q[4] / 2, q[1] + q[3] / 2, q[2] + q[4] / 2) for q in U['lots']]; m = U['mall']
PLOTS = [box(*q) for q in LOTS] + [box(m['x'] - m['w'] / 2 - 5, m['z'] - m['l'] / 2 - 6, m['x'] + m['w'] / 2 + 6, m['z'] + m['l'] / 2), Point(0, 3600).buffer(48), Point(0, 3240).buffer(66), box(326, 2846, 394, 2914).buffer(32), box(554, 3252, 696, 3408)]
PLOTS += [box(q[1] - q[3] / 2, q[2] - q[4] / 2, q[1] + q[3] / 2, q[2] + q[4] / 2) for q in RESERVED]
WAYG = [LineString(list(zip(w['x'], w['z']))).buffer(w['hw'] + 14, cap_style=1) for w in U['ways'] if w['id'] != 'lingkar']
KEEP = [prep(g) for g in PLOTS]; WAYP = [prep(g) for g in WAYG]


def blocked(g, hw):  # may a new street run along g?
    b = g.buffer(hw + WALK, cap_style=2); return any(k.intersects(b) for k in KEEP) or any(k.intersects(g) for k in WAYP)


def target(x, z):  # wished block size in square metres
    if z > CANAL[1]: return 15500
    if z > 3625: return 7600                                     # old town near the canal
    if 60 < x < 1010 and 2420 < z < 3620: return 17000           # towers along the axis
    return 12500 + 12000 * abs(math.sin(x / 310 + 1.3) * math.cos(z / 270))


def ang(a): return abs(math.atan2(math.sin(a), math.cos(a)))


done = set()
def subdivide(F):
    L, P = F; poly = Polygon(P); area = poly.area; c = poly.representative_point(); x, z = poly.centroid.x, poly.centroid.y; pik = z > CANAL[1]; kota = 3625 < z < CANAL[0]; T = target(x, z)
    if CANAL[0] - 10 < c.y < CANAL[1] + 10 or area < T * 1.25: return False
    if area < T * 2.6 and not kota and not pik and rnd.random() < 0.13: return False  # a few blocks stay large
    cls = 1 if area > 60000 or pik else 2 if kota and rnd.random() < 0.72 or (not kota and area < 34000 and rnd.random() < 0.55) else 1
    S = [(k, s, R.E[k]) for k, s in L]; wt = [e['L'] ** 1.6 for _, _, e in S]; best = None; core = poly.buffer(-1.0)
    for _ in range(90):
        k, s, e = rnd.choices(S, wt)[0]; gap = MAIN_GAP if e['main'] else MIN_GAP[cls]
        if e['L'] < 2 * gap or (e['main'] and cls == 2): continue
        t = e['L'] * min(0.8, max(0.2, rnd.gauss(0.5, 0.15))) if not pik else round(e['L'] / 2 * rnd.choice([1, 1, 2 / 3, 4 / 3])); g = LineString(e['P'])
        if t < gap or e['L'] - t < gap: continue
        p = g.interpolate(t); q = g.interpolate(t + 1); r = g.interpolate(t - 1); h = math.atan2(q.y - r.y, q.x - r.x) + (math.pi / 2 if s == e['a'] else -math.pi / 2) + (0 if pik else rnd.gauss(0, 0.17 if kota else 0.12))
        ray = LineString([(p.x + math.cos(h) * 2, p.y + math.sin(h) * 2), (p.x + math.cos(h) * 1500, p.y + math.sin(h) * 1500)]); H = None
        for k2, _, e2 in S:
            if k2 == k: continue
            x2 = ray.intersection(LineString(e2['P']))
            for w in ([x2] if x2.geom_type == 'Point' else getattr(x2, 'geoms', [])):
                if w.geom_type == 'Point' and (H is None or w.distance(p) < H[0]): H = (w.distance(p), k2, e2, w)
        if not H or H[0] < 46: continue
        d, k2, e2, w = H; g2 = LineString(e2['P']); t2 = g2.project(w); gap2 = MAIN_GAP if e2['main'] else MIN_GAP[cls]
        if e2['main'] and cls == 2: continue
        snap = 0 if t2 < 24 else e2['L'] if e2['L'] - t2 < 24 else None  # continue straight across an existing junction
        if snap is not None and not e2['main'] and not kota: t2 = snap; w = g2.interpolate(t2)
        elif t2 < gap2 or e2['L'] - t2 < gap2: continue
        if any(M['main'] and round(mainG.project(q)) in SHUT for M, q in ((e, p), (e2, w))): continue
        A0, B = (p.x, p.y), (w.x, w.y); l = math.dist(A0, B); sag = 0 if pik else rnd.choice([0, 0, rnd.uniform(-0.1, 0.1)]) * l
        Q = [A0, B] if abs(sag) < 2.5 else spline([A0, ((A0[0] + B[0]) / 2 - (B[1] - A0[1]) / l * sag, (A0[1] + B[1]) / 2 + (B[0] - A0[0]) / l * sag), B]); n = LineString(Q)
        if blocked(n, HW[cls]) or not n.intersection(core).length > n.length - 6: continue
        dirs = [math.atan2(Q[1][1] - A0[1], Q[1][0] - A0[0]), math.atan2(Q[-2][1] - B[1], Q[-2][0] - B[0])]
        q, r = g.interpolate(t + 4), g.interpolate(t - 4); a1 = math.atan2(q.y - r.y, q.x - r.x); ok = min(ang(dirs[0] - a1), ang(dirs[0] - a1 - math.pi)) > 0.99
        if snap is not None and not e2['main'] and not kota: nn = e2['a'] if t2 == 0 else e2['b']; ok = ok and len(R.adj[nn]) < 4 and all(ang(R.out(j, nn) - dirs[1]) > 0.99 for j in R.adj[nn]) and not any(R.E[j]['main'] for j in R.adj[nn])
        else: q, r = g2.interpolate(t2 + 4), g2.interpolate(t2 - 4); a2 = math.atan2(q.y - r.y, q.x - r.x); ok = ok and min(ang(dirs[1] - a2), ang(dirs[1] - a2 - math.pi)) > 0.99
        if not ok: continue
        ex = LineString([(A0[0] - math.cos(dirs[0]) * 1.2, A0[1] - math.sin(dirs[0]) * 1.2)] + [tuple(v) for v in Q] + [(B[0] - math.cos(dirs[1]) * 1.2, B[1] - math.sin(dirs[1]) * 1.2)]); G = [v for v in cutpoly(poly, ex).geoms if v.area > 30]
        if len(G) != 2 or any(v.buffer(-23 if kota else -26).is_empty for v in G) or min(v.area for v in G) < T * (0.42 if kota else 0.5): continue
        sc = min(v.area for v in G) / area + 0.25 * rnd.random() - 0.35 * sum(v.length ** 2 / v.area / 16 - 1 for v in G) / 2 - (0.12 if snap is not None else 0)
        if best is None or sc > best[0]: best = (sc, k, t, k2, t2, Q)
    if not best: return False
    _, k, t, k2, t2, Q = best; a = R.split(k, t); b = R.split(k2, t2); R.edge([R.N[a]] + [tuple(v) for v in Q[1:-1]] + [R.N[b]], cls); return True


while True:
    n = 0
    for F in R.faces():
        if not all(k in R.E for k, _ in F[0]): continue  # a neighbour changed one of its sides: next round
        g = Polygon(F[1]); key = (round(g.area), round(g.centroid.x), round(g.centroid.y))
        if key in done: continue
        if subdivide(F): n += 1
        else: done.add(key)
    if not n: break

# names of the main road, by place
for e in R.E.values():
    if not e['main']: continue
    x, z = LineString(e['P']).interpolate(0.5, normalized=True).coords[0]; n = '' if z < 2330 else 'Jl. Pantai Indah Kapuk' if z > 3990 else 'Jl. Pangeran Antasari' if x < -880 else 'Jl. TB Simatupang' if x < 700 else 'Jl. Asia Afrika' if z < 2880 else 'Jl. Abdul Muis' if z < 3240 else 'Jl. Medan Merdeka Barat' if z < 3426 else 'Jl. Gajah Mada'
    if n not in R.names: R.names.append(n)
    e['name'] = R.names.index(n) + 1
# ---------- blocks ----------
plots = [Polygon(p.exterior) for p in PLOTS]; B = []
KIND = dict(landmark=0, menara=1, ruko=2, kampung=3, taman=4, tua=5, pik=6, kanal=7)
faces = R.faces()
for L, P in faces:
    g = Polygon(P); c = g.representative_point(); x, z = g.centroid.x, g.centroid.y; u = rnd.random(); cover = sum(g.intersection(p).area for p in plots) / g.area; tower = max(math.exp(-((x - 720) / 190) ** 2), 0.8 * math.exp(-((x - 330) / 170) ** 2) * (2400 < z < 3700), 0.35 * math.exp(-((x + 900) / 130) ** 2), 0.4 * math.exp(-((z - 2880) / 130) ** 2))
    k = 'kanal' if CANAL[0] < z < CANAL[1] else 'pik' if z >= CANAL[1] else 'landmark' if cover > 0.42 else 'tua' if z > 3625 and u > tower * 0.9 else 'menara' if u < tower else 'taman' if u > 0.965 and g.area < 24000 else 'ruko' if u < tower + 0.3 or g.area < 8500 else 'kampung'
    B.append((KIND[k], L, g))

# ---------- vehicle loops ---------- closed tours over avenues and streets; no direction of a street is used twice
def tours(want=16):
    G = {n: [] for n in R.adj}
    for k, e in R.E.items():
        if e['cls'] < 2 and not e['main']: G[e['a']].append((k, e['b'])); G[e['b']].append((k, e['a']))
    onmain = {n for k, e in R.E.items() if e['main'] for n in (e['a'], e['b'])}; island = {R.node((0, 3240)), R.node((0, 3600))}; lid = {R.node((360, 2880)), R.node((-360, 2880)), R.node((-540, 3240))}; used = set()  # at the fly-over and the underpasses only straight on; T = []
    import heapq
    def path(a, b, ban, used2, back=None):  # shortest way that never turns back or bends sharply
        Q = [(0, a, back, [])]; seen = set()
        while Q:
            d, n, last, W = heapq.heappop(Q)
            if (n, last) in seen: continue
            seen.add((n, last))
            if n == b and W: return W
            for k, m in G[n]:
                if k == last or (k, n) in used2 or (m in ban and m != b) or (last is not None and ang(R.out(k, n) - R.out(last, n)) < (2.6 if n in lid else 0.95)): continue
                heapq.heappush(Q, (d + R.E[k]['L'] * (0.8 if R.E[k]['cls'] == 0 else 1), m, k, W + [(k, n)]))
    N = [n for n in G if len(G[n]) > 2 and n not in onmain and n not in island and n not in lid]
    return N, path, used, onmain, island, G


# two long tours over the ring and the roundabout: here only the part outside the interchanges, arus.js adds the arcs
def add_nodes():
    q = lambda lo, hi, z: next((n for n, p in enumerate(R.N) if abs(p[0]) < 1 and lo < p[1] < hi), None) or R.at((0, z)); return q(3000, 3062, 3046), q(3655, 3740, 3690)


def loops():
    a, b = add_nodes(); faces2 = R.faces(); N, path, used, onmain, island, G = tours(); ban = onmain | island; out = []
    q = [n for n in N if -480 < R.N[n][0] < -250 and abs(R.N[n][1] - 3240) > 60]
    for s, e, lab in ((b, a, 'timur'), (a, b, 'barat')):
        used2 = set(used); W = path(s, e, ban, used2)
        if not W: print('no ring tour', lab); continue
        used.update(W); out.append([1 if lab == 'timur' else 2, W])
    c, e = R.node((360, 2880)), R.node((360, 2700)); used2 = set(used)  # the tour over the loop ramp: from below the flyover back to its southern foot
    used2 |= {(k, c) for k in R.adj[c] if abs(R.E[k]['P'][0][0] - R.E[k]['P'][-1][0]) < 5}; W = path(c, e, ban, used2, next(k for k in R.adj[c] if max(p[0] for p in R.E[k]['P']) > 370))
    if W: used.update(W); out.append([3, W])
    tries = 0
    while len(out) < 26 and tries < 4000:
        tries += 1; n0 = rnd.choice(N); near = [n for n in N if 170 < math.dist(R.N[n], R.N[n0]) < 480 and (R.N[n][1] > CANAL[1]) == (R.N[n0][1] > CANAL[1])]
        if len(near) < 3: continue
        c = rnd.sample(near, 2); used2 = set(used); W = []; ok = True; last = None
        for p, q in ((n0, c[0]), (c[0], c[1]), (c[1], n0)):
            V = path(p, q, ban, used2, last)
            if not V: ok = False; break
            W += V; used2.update(V); last = V[-1][0]
        if not ok or ang(R.out(W[0][0], n0) - R.out(W[-1][0], n0)) < 0.95 or W[0][0] == W[-1][0]: continue
        l = sum(R.E[k]['L'] for k, _ in W); K = [k for k, _ in W]
        if not 700 < l < 2600 or len(set(K)) < len(K): continue
        used.update(W); out.append([0, W])
    return out


LP = loops()
# ---------- output ----------
f = lambda v: ('%.1f' % v).rstrip('0').rstrip('.').replace('-0', '0') if abs(v) < 0.05 else ('%.1f' % v).rstrip('0').rstrip('.')
ids = {k: i for i, k in enumerate(R.E)}; dirs = lambda W: [ids[k] * 2 + (0 if R.E[k]['a'] == n else 1) for k, n in W]
faces = R.faces(); geo = [(k, g) for k, _, g in B]; BL = []
for L, P in faces:  # the kinds were chosen before the last nodes were added
    c = Polygon(P).representative_point(); k = next((k for k, g in geo if g.contains(c)), 3); BL.append((k, dirs(L)))
deg = {n: len(s) for n, s in R.adj.items()}; ends = [n for n, d in deg.items() if d == 1]
os.makedirs(os.path.dirname(os.path.abspath(A.out)), exist_ok=True)
with open(A.out, 'w', newline='\n') as o:
    o.write('// Streets of Jakarta and PIK. WRITTEN BY tools/kota_buat.py (seed %d), do not edit by hand: change the generator and run it again.\n' % A.seed)
    o.write('// NODES x, z in turn. EDGES [node a, node b, class, name, main road?, inner points x, z ...]. BLOCKS [kind, edges around it: edge * 2 + (1 when walked from b to a)].\n// LOOPS [kind, the same kind of list]: tours for vehicles; kind 0 is closed, 1 to 3 are closed by the interchange arcs in arus.js. ENDS: nodes at the edge of the map, open on purpose.\n')
    o.write('export const HWS = %s, NAMES = %s, RESERVED = %s, COURTS = %s, ENDS = %s;\n' % (json.dumps(HW), json.dumps(R.names), json.dumps(RESERVED), json.dumps(COURTS), json.dumps(ends)))
    o.write('export const NODES = [%s];\n' % ','.join(f(v) for n in R.N for v in n))
    for e in R.E.values():  # no doubled points: they have no direction
        Q = [e['P'][0]]
        for q in e['P'][1:-1]:
            if math.dist(q, Q[-1]) > 0.5 and math.dist(q, e['P'][-1]) > 0.5: Q.append(q)
        e['P'] = Q + [e['P'][-1]]
    o.write('export const EDGES = [\n%s\n];\n' % ',\n'.join('[' + ','.join([str(e['a']), str(e['b']), str(e['cls']), str(e['name']), '1' if e['main'] else '0'] + [f(v) for p in e['P'][1:-1] for v in p]) + ']' for e in R.E.values()))
    o.write('export const BLOCKS = [\n%s\n];\n' % ',\n'.join(json.dumps([k] + L).replace(' ', '') for k, L in BL))
    o.write('export const LOOPS = [\n%s\n];\n' % ',\n'.join(json.dumps([k] + dirs(W)).replace(' ', '') for k, W in LP))
tot = lambda c: sum(e['L'] for e in R.E.values() if e['cls'] == c and not e['main']) / 1000
from collections import Counter
print('nodes', len(R.N), 'edges', len(R.E), 'blocks', len(BL), Counter({v: k for k, v in KIND.items()}[k] for k, _ in BL), 'km avenue %.1f street %.1f alley %.1f' % (tot(0), tot(1), tot(2)), 'loops', len(LP), 'km %.1f' % (sum(R.E[k]['L'] for _, W in LP for k, _ in W) / 1000), 'open ends', len(ends), 'bytes', os.path.getsize(A.out))
if A.png:
    from PIL import Image, ImageDraw
    s = 0.7; w, h = int((XMAX - XMIN) * s), int((4330 - 2140) * s); im = Image.new('RGB', (w, h), '#8a8c86'); d = ImageDraw.Draw(im); px = lambda p: ((XMAX - p[0]) * s, (4330 - p[1]) * s)
    col = ['#9a9a90', '#7f94b8', '#c9a27a', '#b8705a', '#6fa85a', '#a0607a', '#d8c8a0', '#4a86a8']
    for (k, _), (L, P) in zip(BL, faces): d.polygon([px(p) for p in P], fill=col[k])
    for p in PLOTS: d.polygon([px(q) for q in p.exterior.coords], outline='#000')
    for e in sorted(R.E.values(), key=lambda e: (-e['cls'], e['main'])): d.line([px(p) for p in e['P']], fill='#222' if e['main'] else ['#fff', '#ddd', '#ffe9a0'][e['cls']], width=int((2 * MW if e['main'] else 2 * HW[e['cls']]) * s))
    for i, (k, W) in enumerate(LP):
        for q, n in W: d.line([px(p) for p in R.E[q]['P']], fill=['#d00', '#06c', '#090', '#c0c', '#f70', '#0aa'][i % 6], width=2)
    im.save(A.png)
