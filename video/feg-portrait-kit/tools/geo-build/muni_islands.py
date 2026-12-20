"""Representative points of drawn GAB/GNQ island parts near the Muni estuary.
Usage: muni_islands.py <workdir>"""
import sys, pickle
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
d = pickle.load(open(sys.argv[1] + '/country_build.pkl', 'rb'))
P = Proj(11.6, -0.8, 130.0, 1130.0, 540.0)
for a in ('GAB', 'GNQ'):
    parts = sorted(d['countries'][a].geoms, key=lambda p: -p.area)
    for p in parts[1:]:
        c = p.representative_point()
        lon, lat = P.lonlat(c.x, c.y)
        if 9.55 < lon < 10.0 and 0.9 < lat < 1.2:
            print(a, round(lon, 5), round(lat, 5), 'area px2 %.1f' % p.area, 'bounds lonlat', [round(v, 4) for v in (P.lonlat(p.bounds[0], p.bounds[3]) + P.lonlat(p.bounds[2], p.bounds[1]))])
