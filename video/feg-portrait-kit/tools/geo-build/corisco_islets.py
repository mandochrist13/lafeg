"""List island polygons in Corisco Bay from the build pickle (raw OSM land, lon/lat) and whether drawn.
Usage: corisco_islets.py <workdir>"""
import sys, pickle
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
W = sys.argv[1]
d = pickle.load(open(W + '/country_build.pkl', 'rb'))
land, countries = d['land'], d['countries']
P = Proj(11.6, -0.8, 130.0, 1130.0, 540.0)
bx = box(9.15, 0.6, 9.75, 1.15)
parts = [p for p in getattr(land, 'geoms', [land]) if p.intersects(bx)]
parts.sort(key=lambda p: -p.area)
for p in parts[:40]:
    c = p.representative_point()
    a_km2 = p.area * 111.32 ** 2
    if a_km2 > 5000:
        continue
    pt = Point(P.xy(c.x, c.y))
    who = [k for k, g in countries.items() if g.contains(pt)]
    print('%.4f %.4f  %.3f km2  %.2f px2  drawn_in=%s' % (c.x, c.y, a_km2, a_km2 / (111.32 / 130) ** 2, who))
