"""Checks the generated street network. Prints PASS or FAIL per rule; the exit code is 1 when something fails.

    python tools/kota_cek.py --data .work/jakarta/jalan-desa/src/gunung/kota_data.js [--utama .work/jakarta/utama.json]

--utama: samples of the main road read from the EDITED game (kota_dump.py --port ...); without it the comparison of the main road is reported as FAIL.
"""
import argparse, json, math, os, re, sys
from shapely.geometry import LineString, Polygon, Point, box
from shapely.strtree import STRtree
HERE = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument('--data', required=True); ap.add_argument('--utama'); ap.add_argument('--ref', default=os.path.join(HERE, 'kota_utama.json'))
A = ap.parse_args(); T = open(A.data, encoding='utf-8').read(); U = json.load(open(A.ref)); bad = 0
get = lambda n: json.loads(re.search(r'\b%s = (\[.*?\])(?=;\n|, [A-Z]+ = )' % n, T, re.S).group(1).replace('\n', ''))
HW, NAMES, RES, ENDS, N, E, B, L = (get(n) for n in ('HWS', 'NAMES', 'RESERVED', 'ENDS', 'NODES', 'EDGES', 'BLOCKS', 'LOOPS')); N = [(N[i], N[i + 1]) for i in range(0, len(N), 2)]; CANAL = (3889, 4031); MW = 11.8


def say(ok, name, info=''):
    global bad; bad += not ok; print(('PASS  ' if ok else 'FAIL  ') + name + ('   ' + str(info) if info != '' else ''))


P = [[N[e[0]]] + [(e[5 + i], e[6 + i]) for i in range(0, len(e) - 5, 2)] + [N[e[1]]] for e in E]; G = [LineString(p) for p in P]; hw = [MW if e[4] else HW[e[2]] for e in E]; main = [i for i, e in enumerate(E) if e[4]]; st = [i for i, e in enumerate(E) if not e[4]]
adj = {i: [] for i in range(len(N))}
for i, e in enumerate(E): adj[e[0]].append(i); adj[e[1]].append(i)
# 1 reachable
seen = {E[main[0]][0]}; Q = list(seen)
while Q:
    for i in adj[Q.pop()]:
        for m in E[i][:2]:
            if m not in seen: seen.add(m); Q.append(m)
say(len(seen) == len(N), 'every street can be reached from the main road', f'{len(seen)} of {len(N)} nodes, {len(st)} streets')
# 2 dead ends
d1 = [n for n in adj if len(adj[n]) == 1]; edge = lambda p: abs(p[0]) > 1360 or p[1] < 2165
say(all(n in ENDS and edge(N[n]) for n in d1), 'no dead ends except those marked at the edge of the map', [N[n] for n in d1])
dp = [p[i] for p in P for i in range(1, len(p)) if math.dist(p[i], p[i - 1]) < 0.1]; say(not dp, 'no doubled points along a street', dp[:4] or '')
# 3 angles
def out(i, n, far=7):
    p = P[i] if E[i][0] == n else P[i][::-1]; q = p[1]
    for q in p[1:]:
        if math.dist(q, p[0]) > far: break
    return math.atan2(q[1] - p[0][1], q[0] - p[0][0])
w = (180, None)
for n, S in adj.items():
    for a in range(len(S)):
        for b in range(a):
            if E[S[a]][4] and E[S[b]][4]: continue
            d = out(S[a], n) - out(S[b], n); d = math.degrees(abs(math.atan2(math.sin(d), math.cos(d)))); w = min(w, (d, N[n]))
say(w[0] >= 45, 'no junction sharper than 45 degrees', f'sharpest {w[0]:.1f} at {w[1]}')
# 4 spacing
J = [n for n in adj if len(adj[n]) >= 3]; s = min((G[i].length, i) for i in range(len(E)) if E[i][0] in J and E[i][1] in J); tr = STRtree([Point(N[n]) for n in J]); c = min((math.dist(N[J[a]], N[J[b]]), N[J[a]]) for a in range(len(J)) for b in tr.query(Point(N[J[a]]).buffer(60)) if a != b)
say(s[0] >= 30 and c[0] >= 30, 'junctions at least 30 m apart', f'shortest piece {s[0]:.1f} m at {P[s[1]][0]}, nearest pair {c[0]:.1f} m at {c[1]}')
# 5 crossings without a junction
tr = STRtree(G); X = []
for i in range(len(G)):
    for j in tr.query(G[i]):
        if j > i:
            x = G[i].intersection(G[j])
            for p in getattr(x, 'geoms', [x]):
                if not p.is_empty and min(math.dist(p.centroid.coords[0], N[n]) for n in set(E[i][:2]) | set(E[j][:2])) > 0.8: X.append(p.centroid.coords[0])
say(not X, 'streets only meet at junctions', X[:4] or '')
near = []
for i in st:
    for j in tr.query(G[i].buffer(26)):
        if j != i and not set(E[i][:2]) & set(E[j][:2]):
            d = G[i].distance(G[j]) - hw[i] - hw[j]
            if d < 14: near.append((round(d, 1), G[i].centroid.coords[0]))
say(not near, 'at least 14 m of land between streets that do not meet', near[:3] or '')
# 6 blocks
def ring(b):
    R = []
    for q in b[1:]: p = P[q >> 1]; R += (p[::-1] if q & 1 else p)[:-1]
    return R
small = []; worst = 1e9
for b in B:
    g = Polygon(ring(b)); land = g
    for q in b[1:]: land = land.difference(G[q >> 1].buffer(hw[q >> 1] + 3))
    lo, hi = 0, 200
    for _ in range(12):
        m = (lo + hi) / 2
        if land.buffer(-m).is_empty: hi = m
        else: lo = m
    worst = min(worst, lo); small += [(round(lo, 1), g.centroid.coords[0])] if lo < 7 else []
say(not small and all(Polygon(ring(b)).is_valid for b in B), 'every block holds a building (inner circle of 7 m or more behind the pavements)', f'{len(B)} blocks, smallest {worst:.1f} m {small[:3] or ""}')
# 7 plots
lots = [(q[0], box(q[1] - q[3] / 2, q[2] - q[4] / 2, q[1] + q[3] / 2, q[2] + q[4] / 2)) for q in U['lots'] if q[0] != 'hi'] + [('mall', box(*(lambda m: (m['x'] - m['w'] / 2, m['z'] - m['l'] / 2, m['x'] + m['w'] / 2, m['z'] + m['l'] / 2))(U['mall'])))] + [('taman monas', box(556, 3254, 694, 3406))]
hit = [(n, G[i].centroid.coords[0]) for n, q in lots for i in st if G[i].distance(q) < hw[i] + 0.5]; say(not hit, 'no street through a landmark, the mall or the Monas park', f'{len(lots)} plots {hit[:4] or ""}')
hit = [r[0] for r in RES for i in st if G[i].distance(box(r[1] - r[3] / 2, r[2] - r[4] / 2, r[1] + r[3] / 2, r[2] + r[4] / 2)) < hw[i]]; say(not hit, 'no street through a reserved plot', f'{len(RES)} plots {hit}')
isl = Point(0, 3600).buffer(21); say(all(not G[i].intersects(isl) or 3600 in (N[E[i][0]][1], N[E[i][1]][1]) for i in st), 'the roundabout island is only touched by its own arms')
# 8 ramps
WY = [w for w in U['ways'] if w['id'] != 'lingkar']; lone = [w['id'] for w in WY for p in [(w['x'][0], w['z'][0]), (w['x'][-1], w['z'][-1])] if not (w['id'].startswith('lengan') and math.dist(p, (0, 3240)) < 60) and not (w['id'].startswith('putar') and math.dist(p, (360, 2880)) < 60) and min(G[i].distance(Point(p)) for i in st) > 0.6]
say(not lone, 'every interchange ramp ends on the centre line of a street', lone or f'{len(WY)} ramps')
foul = []; ok_id = {'layang': (360, 2880), 'putar1': (360, 2880), 'putar-1': (360, 2880), 'bawah1': (-360, 2880), 'bawah2': (-540, 3240)}
for w in WY:
    g = LineString(list(zip(w['x'], w['z']))); c = ok_id.get(w['id'])
    for i in st:
        if G[i].distance(g) < hw[i] + w['hw'] + 6:
            along = G[i].intersection(g.buffer(1.5)).length > 0.6 * min(G[i].length, 60) or G[i].distance(Point(w['x'][0], w['z'][0])) < 1 or G[i].distance(Point(w['x'][-1], w['z'][-1])) < 1 or G[i].distance(Point(0, 3240)) < 1
            if not along and not (c and G[i].distance(Point(c)) < 1): foul.append((w['id'], G[i].centroid.coords[0]))
say(not foul, 'no other street runs into a ramp or trench', foul[:4] or '')
# 9 canal
can = box(-1400, CANAL[0], 1400, CANAL[1]); say(all(not G[i].buffer(hw[i]).intersects(can) for i in st) and sum(G[i].intersects(can) for i in main) >= 2, 'the canal is crossed only by the two bridges of the main road')
# 10 fly-overs of the main road
MG = LineString([p for i in main for p in P[i][:-1]] + [P[main[-1]][-1]]); lift = {}
Xm, Zm, Lm = U['X'], U['Z'], U['LIFT']; miss = []
for i in st:
    for n in E[i][:2]:
        if any(E[k][4] for k in adj[n]):
            k = min((q for q in range(U['M']) if Zm[q] > 2140), key=lambda q: (Xm[q] - N[n][0]) ** 2 + (Zm[q] - N[n][1]) ** 2)
            if (0.22 < Lm[k] < 5.6) or abs(U['Y'][k] - Lm[k] - 5) > 0.3: miss.append((N[n], round(Lm[k], 2)))
say(not miss, 'streets meet the main road at street level or pass well below a flyover', miss[:4] or '')
# 11 places
far = [(p['id'], round(d, 1)) for p in U['places'] for d in [min(G[i].distance(Point(p['x'], p['z'])) - hw[i] for i in range(len(E)))] if d > -0.8]; say(not far, 'every city place to jump to is on asphalt', far or [p['id'] for p in U['places']])
# 12 loops
err = []
for l in L:
    for q, r in zip(l[1:], (l[2:] + l[1:2]) if l[0] == 0 else l[2:]):
        if E[q >> 1][0 if q & 1 else 1] != E[r >> 1][1 if r & 1 else 0] or q >> 1 == r >> 1: err.append(l[0])
used = [q for l in L for q in l[1:]]; say(not err and len(used) == len(set(used)) and not any(E[q >> 1][4] or E[q >> 1][2] == 2 for q in used) and sorted(l[0] for l in L if l[0]) == [1, 2, 3], 'vehicle loops are closed, follow streets, and share no lane', f'{len(L)} loops, {sum(G[q >> 1].length for q in used) / 1000:.1f} km')
# 13 the main road itself
if A.utama:
    V = json.load(open(A.utama)); diff = [k for k in 'XZYHW' if V[k] != U[k]] + (['LIFT'] if V['LIFT'] != U['LIFT'] else []) + (['other regions'] if V['all'] != U['all'] else []); say(not diff and V['M'] == U['M'], 'main road samples X Y Z H W LIFT identical to the original, and those of all other regions', diff or f"{V['M']} samples, hashes {V['all']}")
else: say(False, 'main road samples identical to the original', 'not checked: give --utama')
print('RESULT', 'ALL PASS' if not bad else f'{bad} FAILED'); sys.exit(bool(bad))
