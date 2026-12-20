import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle
W = sys.argv[1]
land_raw = pickle.load(open(W + '/land_country_raw.pkl', 'rb'))
feats = pickle.load(open(W + '/water_country.pkl', 'rb'))
P = Proj(11.6, -0.8, 130.0, 1130.0, 540.0)
FRAME_M = P.frame_lonlat(margin=60)
sea = FRAME_M.difference(land_raw)
sea_b = sea.buffer(1e-5)
def is_lagoon(f):
    t = f['tags']; n = (t.get('name') or '').lower()
    return t.get('water') in ('lagoon', 'estuary') or n.startswith('lagune') or 'estuar' in n
def is_lake(f):
    t = f['tags']; n = (t.get('name') or '').lower()
    if is_lagoon(f): return False
    return t.get('water') in ('lake', 'reservoir', 'oxbow') or n.startswith('lac ') or n.startswith('lake ')
flist = [f for f in feats.values() if not f['geom'].is_empty]
lag = unary_union([f['geom'] for f in flist if is_lagoon(f)])
openw = unary_union([sea, lag]).buffer(1e-5)
rows = []
for f in flist:
    if is_lagoon(f) or is_lake(f):
        continue
    g = f['geom']
    if not g.intersects(openw):
        continue
    w2 = g.buffer(-0.0023, quad_segs=2)
    rows.append((round(km2(g, -0.8), 1), f['id'], f['tags'].get('name'), f['tags'].get('water'), 'touch-sea' if g.intersects(sea_b) else 'touch-lagoon',
                 'wide-part-km2=%.1f' % km2(w2.buffer(0.0023, quad_segs=2), -0.8), tuple(round(v, 2) for v in g.bounds)))
rows.sort(reverse=True)
for r in rows: print(*r)
