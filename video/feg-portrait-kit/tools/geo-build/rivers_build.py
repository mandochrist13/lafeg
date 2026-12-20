"""Build river polylines from OSM waterway relations (+ extra named ways).
Usage: rivers_build.py <rivers_geom.json> <komo_ways.json> <out.pkl>"""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle

rel_d = load_overpass(sys.argv[1])
komo_d = load_overpass(sys.argv[2])
out = {}
for e in rel_d['elements']:
    name = e['tags'].get('name')
    main, side = [], []
    for m in e['members']:
        if m['type'] != 'way' or not m.get('geometry'):
            continue
        cs = [(p['lon'], p['lat']) for p in m['geometry'] if p]
        (side if m['role'] == 'side_stream' else main).append((m['ref'], m['role'], cs))
    ml = linemerge(MultiLineString([c for _, _, c in main]))
    parts = list(getattr(ml, 'geoms', [ml]))
    print(name, 'main ways', len(main), '-> merged parts', len(parts), [round(p.length, 3) for p in parts])
    for p in parts:
        print('   part start', tuple(round(v, 4) for v in p.coords[0]), 'end', tuple(round(v, 4) for v in p.coords[-1]))
    sl = linemerge(MultiLineString([c for _, _, c in side])) if side else None
    out[name] = {'main': ml, 'side': sl, 'roles': [(r, rl, len(c)) for r, rl, c in main]}

# Komo: extra named ways not in relation
rel_way_ids = set()
for e in rel_d['elements']:
    if e['tags'].get('name') == 'Komo':
        rel_way_ids |= {m['ref'] for m in e['members'] if m['type'] == 'way'}
extra = []
for e in komo_d['elements']:
    if e['type'] == 'way' and e['id'] not in rel_way_ids:
        cs = [(p['lon'], p['lat']) for p in e['geometry']]
        extra.append((e['id'], e['tags'].get('name'), cs))
        print('Komo extra way', e['id'], e['tags'].get('name'), tuple(round(v, 3) for v in LineString(cs).bounds))
out['Komo_extra'] = extra

lamb = Point(10.2236482, -0.6942603)
pg = Point(8.7787919, -0.7151966)
og = out['Ogooué']['main']
print('Ogooue main dist to Lambarene (km):', round(og.distance(lamb) * 111.32, 2))
print('Ogooue main dist to Port-Gentil (km):', round(og.distance(pg) * 111.32, 2))
with open(sys.argv[3], 'wb') as f:
    pickle.dump(out, f)
