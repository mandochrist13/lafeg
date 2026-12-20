"""Inspect Natural Earth GeoJSON files for features intersecting a bbox.
Usage: python3 -I inspect_ne.py <geojson> <minlon> <minlat> <maxlon> <maxlat> [prop1,prop2,...]
"""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
import json
from shapely.geometry import shape, box

path = sys.argv[1]
bb = box(*map(float, sys.argv[2:6]))
props = sys.argv[6].split(',') if len(sys.argv) > 6 else None
with open(path, encoding='utf-8') as f:
    data = json.load(f)
print('features total', len(data['features']))
for i, ft in enumerate(data['features']):
    g = ft.get('geometry')
    if not g:
        continue
    geom = shape(g)
    if not geom.intersects(bb):
        continue
    p = ft['properties']
    if props:
        info = {k: p.get(k) for k in props}
    else:
        info = {k: v for k, v in p.items() if v not in (None, '', -99) and not k.startswith('name_') and not k.startswith('NAME_')}
    inter = geom.intersection(bb)
    print(i, g['type'], 'npts=%d' % (len(geom.exterior.coords) if g['type'] == 'Polygon' else sum(len(getattr(x, 'exterior', x).coords) for x in getattr(geom, 'geoms', [geom]))),
          'bounds=%s' % (tuple(round(v, 3) for v in geom.bounds),), 'inter_bounds=%s' % (tuple(round(v, 3) for v in inter.bounds),), info)
