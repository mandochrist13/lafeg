"""Quick PIL render of pickled shapely layers for eyeballing.
Usage: quickview.py out.png minlon minlat maxlon maxlat widthpx layer1.pkl:color[:kind] ...
kind: fill (default) | line | outline. A pickle may hold a geometry, a list of geometries,
or a dict {key: feature-dict-with-'geom' or geometry}."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
import pickle
from PIL import Image, ImageDraw
from shapely.geometry import box

out = sys.argv[1]
minlon, minlat, maxlon, maxlat = map(float, sys.argv[2:6])
W = int(sys.argv[6])
k = W / (maxlon - minlon)
H = int(round((maxlat - minlat) * k))
img = Image.new('RGB', (W, H), '#5e7b80')
dr = ImageDraw.Draw(img)
bb = box(minlon, minlat, maxlon, maxlat)


def P(c):
    return [((x - minlon) * k, (maxlat - y) * k) for x, y in c]


def geoms_of(obj):
    if isinstance(obj, dict):
        for v in obj.values():
            yield from geoms_of(v.get('geom') if isinstance(v, dict) else v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from geoms_of(v)
    elif obj is not None:
        yield obj


for spec in sys.argv[7:]:
    parts = spec.split(':')
    path, color = parts[0], parts[1]
    kind = parts[2] if len(parts) > 2 else 'fill'
    with open(path, 'rb') as f:
        obj = pickle.load(f)
    for g in geoms_of(obj):
        if g.is_empty or not g.intersects(bb):
            continue
        g = g.intersection(bb.buffer((maxlon - minlon) * 0.01))
        for p in getattr(g, 'geoms', [g]):
            if p.geom_type == 'Polygon':
                if kind == 'fill':
                    dr.polygon(P(p.exterior.coords), fill=color)
                    for h in p.interiors:
                        dr.polygon(P(h.coords), fill='#5e7b80')
                else:
                    dr.line(P(p.exterior.coords), fill=color, width=1)
                    for h in p.interiors:
                        dr.line(P(h.coords), fill=color, width=1)
            elif p.geom_type == 'LineString':
                dr.line(P(p.coords), fill=color, width=2)
            elif p.geom_type == 'Point':
                x, y = P([(p.x, p.y)])[0]
                dr.ellipse([x - 3, y - 3, x + 3, y + 3], fill=color)
img.save(out)
print(out, W, H)
