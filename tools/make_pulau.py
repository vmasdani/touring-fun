"""Dev-only: makes the coastline data of the world map (jalan-desa/src/gunung/pulau.js) from OpenStreetMap.

    python -I tools/make_pulau.py --raw downloads/peta/sumatra --out .work/peta/pulau.js

--raw is a folder: the box (Sabang to Lombok, with the coasts of Malaya and Kalimantan) is fetched from the Overpass API in
tiles (natural=coastline), one file per tile, and a tile that is already there is not fetched again. The ways are cut at the
box, stitched into rings (OSM keeps the land on the left; a coast that leaves the box is closed along its border), specks are
dropped, and each ring is simplified with Douglas-Peucker in map pixels (the projection of dunia.js), so the detail is even on
the screen. Data (c) OpenStreetMap contributors, ODbL 1.0.
"""
import argparse, json, os, site, sys, time, urllib.parse, urllib.request
sys.path.append(site.getusersitepackages())  # -I leaves out the user packages, where numpy is
import numpy as np

S, W, N, E = -9.8, 93.0, 6.9, 119.2  # the box; the picture of dunia.js lies inside it
NX, NY = 6, 2  # tiles
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
K = 60  # pixels per degree in dunia.js, both ways


def tiles():
    for i in range(NX):
        for j in range(NY): yield f'{i}{j}', (S + (N - S) * j / NY, W + (E - W) * i / NX, S + (N - S) * (j + 1) / NY, W + (E - W) * (i + 1) / NX)


def fetch(folder):
    os.makedirs(folder, exist_ok=True)
    for name, b in tiles():
        p = os.path.join(folder, f'coast_{name}.json')
        if os.path.exists(p): continue
        q = '[out:json][timeout:300][maxsize:1073741824];way["natural"="coastline"](%.3f,%.3f,%.3f,%.3f);out geom qt;' % b
        for k in range(8):
            h = HOSTS[k % len(HOSTS)]
            try:
                r = urllib.request.Request(h, urllib.parse.urlencode({'data': q}).encode(), {'User-Agent': 'coastline-fetch/1.0'})
                d = urllib.request.urlopen(r, timeout=330).read(); n = len(json.loads(d)['elements']); open(p, 'wb').write(d); print('tile', name, n, 'ways', len(d) >> 10, 'kB', flush=True); break
            except Exception as e: print('tile', name, h, e, file=sys.stderr, flush=True); time.sleep(20 + 20 * k)
        else: sys.exit('no Overpass server answered for tile ' + name)
        time.sleep(6)


def load(folder):
    ways = {}
    for name, _ in tiles():
        for w in json.load(open(os.path.join(folder, f'coast_{name}.json'), encoding='utf-8'))['elements']:
            if w['type'] == 'way' and w['id'] not in ways: ways[w['id']] = (w['nodes'], [(g['lon'], g['lat']) for g in w['geometry']])
    return list(ways.values())


def stitch(ways):
    """joins ways end to start; returns (closed rings, open lines)"""
    start = {w[0][0]: i for i, w in enumerate(ways)}; ends = {w[0][-1] for w in ways}; used = set(); closed, opened = [], []
    order = sorted(range(len(ways)), key=lambda i: ways[i][0][0] in ends)  # lines that nothing leads to come first
    for i in order:
        if i in used: continue
        ids, pts, j = [], [], i
        while j is not None and j not in used:
            used.add(j); k = 1 if ids else 0; ids += ways[j][0][k:]; pts += ways[j][1][k:]; j = start.get(ids[-1])
        (closed if ids[0] == ids[-1] else opened).append(np.array(pts))
    return closed, opened


def inside(p): return (p[:, 0] > W) & (p[:, 0] < E) & (p[:, 1] > S) & (p[:, 1] < N)


def cut(p, ring):
    """the parts of a line inside the box, each from border to border (the crossing points are added)"""
    m = inside(p)
    if m.all(): return [p], ring
    if not m.any(): return [], False
    if ring:  # start outside, so that no part runs over the seam
        k = int(np.argmin(m)); p = np.vstack([p[k:-1], p[:k + 1]]); m = inside(p)
    def edge(a, b):  # point where a (inside) to b (outside) leaves the box
        t = 1.0
        for ax, lo, hi in ((0, W, E), (1, S, N)):
            d = b[ax] - a[ax]
            if d > 0 and b[ax] > hi: t = min(t, (hi - a[ax]) / d)
            if d < 0 and b[ax] < lo: t = min(t, (lo - a[ax]) / d)
        return a + (b - a) * t
    out, cur = [], []
    for i in range(len(p)):
        if m[i]:
            if not cur and i > 0: cur.append(edge(p[i], p[i - 1]))
            cur.append(p[i])
            if i + 1 < len(p) and not m[i + 1]: cur.append(edge(p[i], p[i + 1])); out.append(np.array(cur)); cur = []
    if cur: out.append(np.array(cur))
    return out, False


def along(q):
    """position of a border point, counter-clockwise from the south-west corner (the way the border of clipped land runs)"""
    x, y = q; d = [abs(y - S), abs(x - E), abs(y - N), abs(x - W)]; k = int(np.argmin(d))
    return [x - W, (E - W) + y - S, (E - W) + (N - S) + E - x, 2 * (E - W) + (N - S) + N - y][k]


def corners(a, b):
    """the corners of the box passed on the way from border position a to b, counter-clockwise"""
    L = 2 * (E - W) + 2 * (N - S); c = [(E - W, (E, S)), (E - W + N - S, (E, N)), (2 * (E - W) + N - S, (W, N)), (L, (W, S))]; out = []
    if b <= a: b += L
    for k in range(8):
        t, q = c[k % 4]; t += L * (k // 4)
        if a < t < b: out.append(q)
    return out


def close(parts):
    """open parts that end on the border: joined into rings along the border, land on the left"""
    parts = [p for p in parts if len(p) > 1]; T = [(along(p[0]), i) for i, p in enumerate(parts)]; T.sort(); used = set(); rings = []
    for i0 in range(len(parts)):
        if i0 in used: continue
        pts, i = [], i0
        while i not in used:
            used.add(i); pts += list(parts[i]); a = along(parts[i][-1])
            nxt = next((t for t in T if t[0] > a), T[0]); pts += corners(a, nxt[0]); i = nxt[1]
        rings.append(np.array(pts))
    return rings


def area(p):
    x, y = p[:, 0] * K, p[:, 1] * K; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def dp(p, tol):
    q = p * K; keep = np.zeros(len(q), bool); keep[[0, -1]] = True; todo = [(0, len(q) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        s, d = q[a + 1:b] - q[a], q[b] - q[a]; L = d @ d; t = np.clip(s @ d / L, 0, 1) if L else np.zeros(len(s)); e = np.hypot(*(s - t[:, None] * d).T); k = int(e.argmax())
        if e[k] > tol: k += a + 1; keep[k] = True; todo += [(a, k), (k, b)]
    return p[keep]


def ring(p, tol):
    k = int(np.hypot(*((p - p[0]) * K).T).argmax()); return np.vstack([dp(p[:k + 1], tol), dp(p[k:], tol)[1:]])[:-1]


def jauh(p):
    """far land, drawn darker and without areas: Malaya, Kalimantan, Sumbawa and what lies beyond them"""
    x, y = (p.min(0) + p.max(0)) / 2
    return (x > 108.2 and y > -4.7) or (x > 116.75 and y < -7.9) or x > 117.3 or (99.5 < x <= 104.3 and y > 1.1 + (104.0 - x) * 0.967) or (x > 104.3 and y > 0.6)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--raw', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--tol', type=float, default=0.7, help='tolerance in map pixels (the map is 1600 wide)'); ap.add_argument('--min', type=float, default=5, help='smallest island in square map pixels')
    a = ap.parse_args(); fetch(a.raw); ways = load(a.raw)
    closed, opened = stitch(ways); print(len(ways), 'ways,', len(closed), 'closed rings,', len(opened), 'open lines')
    rings, parts = [], []
    for p, r in [(p, True) for p in closed] + [(p, False) for p in opened]:
        c, whole = cut(p, r)
        if whole: rings.append(c[0])
        else: parts += c
    print(len(rings), 'rings inside,', len(parts), 'parts to the border'); rings += close(parts)
    land, far = [], []
    for p in rings:
        A = area(p)
        if A >= a.min: (far if jauh(p) else land).append((A, p))
    out = []
    for name, L in (('DARAT', land), ('JAUH', far)):
        L.sort(key=lambda t: -t[0]); rows = []; n = 0
        for A, p in L:
            q = ring(p, a.tol)
            if len(q) < 3: continue
            n += len(q); c = p.mean(0)
            if A > 150: print(f'{name} {A:9.0f} px2 {len(p):7d} -> {len(q):4d}  {c.round(2)}')
            v = np.round(q * 1000).astype(int); d = np.vstack([v[:1], np.diff(v, axis=0)]); rows.append('[' + ','.join(map(str, d.ravel())) + ']')
        out.append((name, rows, n))
    txt = '// Coastline of Sumatra, Java, Madura, Bali, Lombok and the islands around them, with Malaya and Kalimantan. Made by tools/make_pulau.py, do not edit by hand.\n// Data © OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright). Each ring: longitude, latitude in 1/1000 degree, first point absolute, then steps.\n'
    txt += "const open = (a) => { const p = []; let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) p.push((x += a[i]) / 1000, (y += a[i + 1]) / 1000); return p; };\n"
    for (name, rows, n), note in zip(out, ('islands of the game and their neighbours, largest first', 'Malaya, Kalimantan, Sumbawa and others at the edge, drawn darker')): txt += f'// {note}\nexport const {name} = [\n' + ',\n'.join(rows) + '\n].map(open);\n'
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); open(a.out, 'w', encoding='utf-8', newline='\n').write(txt); print([(n, len(r), k) for n, r, k in out], len(txt.encode()), 'bytes')


if __name__ == '__main__': main()
