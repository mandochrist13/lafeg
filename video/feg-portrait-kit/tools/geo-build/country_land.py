"""Build land for the country frame: OSM coastline land minus sea-connected lagoons/estuaries
(entirely) and sea-connected river/delta water within Z degrees of open water.
Usage: country_land.py <land_raw.pkl> <water.pkl> <out.pkl> [Z]"""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle

land_raw_p, water_p, out_p = sys.argv[1:4]
Z = float(sys.argv[4]) if len(sys.argv) > 4 else 0.12
with open(land_raw_p, 'rb') as f:
    land_raw = pickle.load(f)
with open(water_p, 'rb') as f:
    feats = pickle.load(f)

P = Proj(11.6, -0.8, 130, 1130, 540)
clip = P.frame_lonlat(margin=60)
sea = clip.difference(land_raw)


def is_lagoon(f):
    t = f['tags']
    n = (t.get('name') or '').lower()
    return t.get('water') in ('lagoon', 'estuary') or n.startswith('lagune') or 'estuar' in n


def is_lake(f):
    t = f['tags']
    n = (t.get('name') or '').lower()
    if is_lagoon(f):
        return False
    return t.get('water') in ('lake', 'reservoir', 'oxbow') or n.startswith('lac ') or n.startswith('lake ')


flist = [f for f in feats.values() if not f['geom'].is_empty]
allw = unary_union([f['geom'] for f in flist])
comps = list(getattr(allw, 'geoms', [allw]))
sea_b = sea.buffer(1e-5)
sea_comps = [c for c in comps if c.intersects(sea_b)]
print('water comps', len(comps), 'sea-connected', len(sea_comps))
sc_union = unary_union(sea_comps)
lagoons = [f for f in flist if is_lagoon(f) and f['geom'].intersects(sc_union)]
print('sea-connected lagoons:', [(f['tags'].get('name'), round(km2(f['geom'], -1))) for f in lagoons])
lag_u = unary_union([f['geom'] for f in lagoons])
open_water = unary_union([sea, lag_u])
zone = open_water.buffer(Z, quad_segs=4)
others = [f for f in flist if not is_lagoon(f) and f['geom'].intersects(sc_union)]
sub_others = unary_union([f['geom'] for f in others]).intersection(zone)
subtract = unary_union([lag_u, sub_others])
land = land_raw.difference(subtract)
lakes = [f for f in flist if is_lake(f)]
with open(out_p, 'wb') as fh:
    pickle.dump({'land': land, 'subtract': subtract, 'lakes': lakes, 'sea': sea, 'zone': zone}, fh)
parts = sorted(getattr(land, 'geoms', [land]), key=lambda p: -p.area)
print('land parts', len(parts))
for p in parts[:15]:
    print(' ', round(km2(p, -1), 1), 'km2', tuple(round(v, 3) for v in p.bounds))
