"""Interior sample points (lon/lat) of the drawn GAB island at the Muni estuary.
Usage: muni_samples.py <workdir>"""
import sys, pickle
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
d = pickle.load(open(sys.argv[1] + '/country_build.pkl', 'rb'))
P = Proj(11.6, -0.8, 130.0, 1130.0, 540.0)
tgt = Point(P.xy(9.77073, 1.05708))
isl = [p for p in d['countries']['GAB'].geoms if p.contains(tgt)][0]
inner = isl.buffer(-0.4)
x0, y0, x1, y1 = inner.bounds
pts = []
n = 9
for i in range(n):
    for j in range(n):
        q = Point(x0 + (x1 - x0) * (i + 0.5) / n, y0 + (y1 - y0) * (j + 0.5) / n)
        if inner.contains(q):
            pts.append(q)
# pick extreme ones: north, south, east, west + centre
sel = {'N': min(pts, key=lambda q: q.y), 'S': max(pts, key=lambda q: q.y), 'E': max(pts, key=lambda q: q.x), 'W': min(pts, key=lambda q: q.x)}
for k, q in sel.items():
    lon, lat = P.lonlat(q.x, q.y)
    print(k, round(lat, 5), round(lon, 5))
