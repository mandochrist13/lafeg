import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle

coast = sys.argv[1]
out = sys.argv[2]
d = load_overpass(coast)
ways = ways_from_overpass(d)
chains = merge_chains(ways)
print('chains', len(chains), 'closed', sum(1 for c in chains if c[1]))
for coords, closed in chains:
    if not closed:
        print('open chain', len(coords), coords[0], coords[-1])
P = Proj(11.6, -0.8, 130, 1130, 540)
clip = P.frame_lonlat(margin=60)
print('clip', clip.bounds)
land, faces, votes, und = land_from_coastline(chains, clip)
print('faces', len(faces), 'land faces', sum(1 for v in votes if v > 0), 'undecided', len(und))
print('land type', land.geom_type, 'n parts', len(getattr(land, 'geoms', [land])))
areas = sorted([(p.area, p.bounds) for p in getattr(land, 'geoms', [land])], reverse=True)
for a, b in areas[:12]:
    print(round(a, 5), tuple(round(v, 3) for v in b))
with open(out, 'wb') as f:
    pickle.dump(land, f)
