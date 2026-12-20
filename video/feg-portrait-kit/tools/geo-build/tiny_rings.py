"""List closed subpaths with tiny area in polygon layers of a map JSON.
Usage: tiny_rings.py <json> <min_area_px2>"""
import json, sys
d = json.load(open(sys.argv[1], encoding='utf-8'))
amin = float(sys.argv[2])


def rings(p):
    for sp in p.split('M')[1:]:
        if not sp.endswith('Z'):
            continue
        pts = [tuple(map(float, t.split())) for t in sp[:-1].split('L')]
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2
        yield len(pts), a, pts[0]


def walk(o, path=''):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from walk(v, path + '.' + k)
    elif isinstance(o, str) and o.startswith('M') and 'Z' in o:
        yield path, o


tot = 0
for key, p in walk(d):
    small = [(n, round(a, 2), s) for n, a, s in rings(p) if abs(a) < amin]
    allr = sum(1 for _ in rings(p))
    if small:
        tot += len(small)
        print(key, 'rings', allr, 'tiny', len(small), small[:6])
print('total tiny', tot)
