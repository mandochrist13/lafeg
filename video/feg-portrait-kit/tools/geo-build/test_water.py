import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle, glob
files = sys.argv[1:-1]
out = sys.argv[-1]
feats = {}
for fn in files:
    for f in area_features_from_overpass(load_overpass(fn)):
        feats[(f['type'], f['id'])] = f
print('features', len(feats))
rows = []
for k, f in feats.items():
    g = f['geom']
    rows.append((km2(g, -1), k, f['tags'].get('water'), f['tags'].get('name'), f['n_open'], g.geom_type, g.is_valid))
rows.sort(reverse=True)
for r in rows[:60]:
    print(round(r[0], 2), *r[1:])
print('with open rings:', [(r[1], r[4]) for r in rows if r[4]])
with open(out, 'wb') as fh:
    pickle.dump(feats, fh)
