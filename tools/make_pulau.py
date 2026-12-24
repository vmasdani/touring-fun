"""Dev-only: makes the coastline data of the world map (jalan-desa/src/gunung/pulau.js) from OpenStreetMap.

    python -I tools/make_pulau.py --raw downloads/peta/coast.json --out .work/peta/jalan-desa/src/gunung/pulau.js

If --raw does not exist it is downloaded from the Overpass API (natural=coastline, 18 MB). The ways are stitched into closed
rings (OSM keeps the land on the left), specks are dropped, and each ring is simplified with Douglas-Peucker in map pixels
(the projection of dunia.js), so the detail is even on the screen. Sumatra and Sumbawa leave the box: their open ends are
closed far outside the picture. Data (c) OpenStreetMap contributors, ODbL 1.0.
"""
import argparse, json, os, site, sys, urllib.parse, urllib.request
sys.path.append(site.getusersitepackages())  # -I leaves out the user packages, where numpy is
import numpy as np

QUERY = '[out:json][timeout:170];way["natural"="coastline"](-9.4,104.0,-5.3,118.2);out geom qt;'
HOSTS = ['https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter']
KX, KY = 129, 228  # pixels per degree in dunia.js
WEST, EAST = 104.3, 117.5  # open coasts are cut here, outside the picture


def fetch(path):
    for h in HOSTS:
        try:
            r = urllib.request.Request(h, urllib.parse.urlencode({'data': QUERY}).encode(), {'User-Agent': 'coastline-fetch/1.0'})
            b = urllib.request.urlopen(r, timeout=180).read(); json.loads(b); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); open(path, 'wb').write(b); return
        except Exception as e: print(h, e, file=sys.stderr)
    sys.exit('no Overpass server answered')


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


def area(p):
    x, y = p[:, 0] * KX, p[:, 1] * KY; return abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def dp(p, tol):
    q = p * [KX, KY]; keep = np.zeros(len(q), bool); keep[[0, -1]] = True; todo = [(0, len(q) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2: continue
        s, d = q[a + 1:b] - q[a], q[b] - q[a]; L = d @ d; t = np.clip(s @ d / L, 0, 1) if L else np.zeros(len(s)); e = np.hypot(*(s - t[:, None] * d).T); k = int(e.argmax())
        if e[k] > tol: k += a + 1; keep[k] = True; todo += [(a, k), (k, b)]
    return p[keep]


def ring(p, tol):
    k = int(np.hypot(*((p - p[0]) * [KX, KY]).T).argmax()); return np.vstack([dp(p[:k + 1], tol), dp(p[k:], tol)[1:]])[:-1]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--raw', required=True); ap.add_argument('--out', required=True)
    ap.add_argument('--tol', type=float, default=1.0, help='tolerance in map pixels (the map is 1600 wide)'); ap.add_argument('--min', type=float, default=45, help='smallest island in square map pixels')
    a = ap.parse_args()
    if not os.path.exists(a.raw): fetch(a.raw)
    ways = [(w['nodes'], [(g['lon'], g['lat']) for g in w['geometry']]) for w in json.load(open(a.raw, encoding='utf-8'))['elements'] if w['type'] == 'way']
    closed, opened = stitch(ways); print(len(ways), 'ways,', len(closed), 'closed rings,', len(opened), 'open lines')
    for p in opened: print('  open', p[0].round(3), '->', p[-1].round(3), len(p))
    land, far = [], []
    for p in closed:
        c = (p.min(0) + p.max(0)) / 2; A = area(p)
        if A < a.min or not (104.6 < c[0] < 117.6 and -9.5 < c[1] < -5.5): continue
        if p.min(0)[0] > EAST: continue  # beyond the edge of the picture
        (far if c[0] > 116.75 or c[0] < 105.6 and c[1] > -5.96 else land).append((A, p))  # far: Sumatra's side of the Sunda Strait, and Sumbawa
    for p in opened:
        if len(p) < 500: continue
        e, s = p[-1], p[0]; p = np.vstack([p, [[e[0], -4.5], [103, -4.5], [103, s[1]]] if p[:, 0].mean() < 107 else [[119, e[1]], [119, s[1]]]]); p[:, 0] = np.clip(p[:, 0], WEST, EAST); far.append((area(p), p)) if area(p) > a.min else None
    out = []
    for name, L in (('DARAT', land), ('JAUH', far)):
        L.sort(key=lambda t: -t[0]); rows = []; n = 0
        for A, p in L:
            q = ring(p, a.tol)
            if len(q) < 3: continue
            n += len(q); c = p.mean(0); print(f'{name} {A:9.0f} px2 {len(p):7d} -> {len(q):4d}  {c.round(2)}')
            v = np.round(q * 1000).astype(int); d = np.vstack([v[:1], np.diff(v, axis=0)]); rows.append('[' + ','.join(map(str, d.ravel())) + ']')
        out.append((name, rows, n))
    txt = '// Coastline of Java, Madura, Bali, Lombok and the islands around them. Made by tools/make_pulau.py, do not edit by hand.\n// Data © OpenStreetMap contributors, ODbL 1.0 (openstreetmap.org/copyright). Each ring: longitude, latitude in 1/1000 degree, first point absolute, then steps.\n'
    txt += "const open = (a) => { const p = []; let x = 0, y = 0; for (let i = 0; i < a.length; i += 2) p.push((x += a[i]) / 1000, (y += a[i + 1]) / 1000); return p; };\n"
    for (name, rows, n), note in zip(out, ('islands of the game and their neighbours, largest first', 'Sumatra, Sumbawa and others at the edge, drawn darker')): txt += f'// {note}\nexport const {name} = [\n' + ',\n'.join(rows) + '\n].map(open);\n'
    open(a.out, 'w', encoding='utf-8', newline='\n').write(txt); print([(n, len(r), k) for n, r, k in out], len(txt.encode()), 'bytes')


if __name__ == '__main__': main()
