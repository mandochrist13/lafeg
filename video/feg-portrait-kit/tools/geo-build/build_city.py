"""Build libreville.json (city-scale frame).
Usage: build_city.py <dl-osm-city> <workdir> <out_json> [lon0 lat0 k]"""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle

DC, W, OUT = sys.argv[1:4]
lon0, lat0, k = (float(v) for v in sys.argv[4:7]) if len(sys.argv) > 6 else (9.47, 0.385, 4000.0)
P = Proj(lon0, lat0, k, 960.0, 540.0)
M = 60
FRAME_M = P.frame_lonlat(margin=M)
FRAME_PX = box(-M, -M, 1920 + M, 1080 + M)
SIMPL_LAND = 0.4
SIMPL_ROAD = 0.5
MIN_ISLAND_PX2 = 12.0      # ~0.9 ha at k=4000
MIN_HOLE_PX2 = 12.0
M2_PER_PX2 = (111320.0 / k) ** 2

# ------------------------------------------------------------ land from coastline
coast = load_overpass(DC + '/coastline_city.json')
chains = merge_chains(ways_from_overpass(coast))
land_raw, faces, votes, und = land_from_coastline(chains, FRAME_M)
print('coast chains', len(chains), 'faces', len(faces), 'land faces', sum(1 for v in votes if v > 0), 'undecided', len(und))

# ------------------------------------------------------------ water to subtract
feats = area_features_from_overpass(load_overpass(DC + '/city_water.json'))
sub, used = [], []
for f in feats:
    t = f['tags']
    g = f['geom']
    if g.is_empty or not g.intersects(FRAME_M):
        continue
    a_m2 = km2(g, lat0) * 1e6
    w = t.get('water')
    tidal = t.get('tidal') == 'yes'
    keep = False
    if w in ('lagoon', 'river', 'estuary', 'canal', 'oxbow') or t.get('waterway') in ('riverbank', 'river'):
        keep = a_m2 >= 2000
    elif w in ('lake', 'reservoir') or (w is None):
        keep = a_m2 >= 15000
    elif w == 'basin' and tidal:
        keep = a_m2 >= 2000
    if keep:
        sub.append(g)
        used.append((f['type'], f['id'], t.get('name'), w, round(a_m2)))
print('water features subtracted:', len(used))
for u in sorted(used, key=lambda r: -r[-1])[:40]:
    print('  ', u)
water = unary_union(sub)
land = land_raw.difference(water).intersection(FRAME_M)

# ------------------------------------------------------------ project + simplify land
land_px = shapely.make_valid(P.geom(land).simplify(SIMPL_LAND / k * 0 + SIMPL_LAND, preserve_topology=True)) if False else None
land_px = P.geom(land)
land_px = shapely.make_valid(land_px.simplify(SIMPL_LAND, preserve_topology=True))


def clean_polys(g, min_area, min_hole):
    polys = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type == 'MultiPolygon':
            polys.extend(clean_polys(p, min_area, min_hole).geoms)
            continue
        if p.geom_type != 'Polygon' or p.area < min_area:
            continue
        holes = [h for h in p.interiors if Polygon(h).area >= min_hole]
        polys.append(Polygon(p.exterior.coords, [h.coords for h in holes]))
    return MultiPolygon(polys) if polys else MultiPolygon()


land_px = clean_polys(land_px.intersection(FRAME_PX), MIN_ISLAND_PX2, MIN_HOLE_PX2)
print('land parts', len(land_px.geoms), 'area px2', round(land_px.area))

with open(W + '/city_build.pkl', 'wb') as f:
    pickle.dump({'land_px': land_px, 'land': land, 'water': water, 'P': (lon0, lat0, k)}, f)

# ------------------------------------------------------------ roads
roads_d = load_overpass(DC + '/city_roads.json')
CLASSES = {
    'motorway_trunk_primary': ('motorway', 'motorway_link', 'trunk', 'trunk_link', 'primary', 'primary_link'),
    'secondary': ('secondary', 'secondary_link'),
    'tertiary': ('tertiary',),
}
lines_by = {c: [] for c in CLASSES}
seafront_ways = []
for e in roads_d['elements']:
    if e['type'] != 'way' or not e.get('geometry'):
        continue
    h = e['tags'].get('highway')
    cs = [(p['lon'], p['lat']) for p in e['geometry']]
    if len(cs) < 2:
        continue
    for c, hs in CLASSES.items():
        if h in hs:
            lines_by[c].append(LineString(cs))
    nm = (e['tags'].get('name') or '').replace('\u2019', "'")
    if nm == "Boulevard de l'Indépendance":
        seafront_ways.append((e['id'], cs))


def lines_px(lines, tol):
    if not lines:
        return MultiLineString()
    merged = linemerge(unary_union(lines))
    g = P.geom(merged).intersection(FRAME_PX)
    g = g.simplify(tol, preserve_topology=False)
    parts = [l for l in getattr(g, 'geoms', [g]) if l.geom_type == 'LineString' and l.length >= 1.0]
    return MultiLineString(parts)


roads_px = {c: lines_px(v, SIMPL_ROAD) for c, v in lines_by.items()}
for c, g in roads_px.items():
    print('roads', c, 'ways', len(lines_by[c]), 'polylines', len(g.geoms), 'length px', round(g.length))

# seafront: two one-way carriageways -> centreline (midpoints), oriented south -> north
sf = linemerge(MultiLineString([cs for _, cs in seafront_ways]))
sf_parts = sorted(getattr(sf, 'geoms', [sf]), key=lambda l: -l.length)
print('seafront ways', len(seafront_ways), 'merged parts', [(round(l.length * 111320), tuple(round(v, 5) for v in l.coords[0]), tuple(round(v, 5) for v in l.coords[-1])) for l in sf_parts])
A, B = sf_parts[0], sf_parts[1] if len(sf_parts) > 1 else None
if B is None:
    # both carriageways joined into one U-shaped line: split it at its southernmost vertex
    cs = list(A.coords)
    i_s = min(range(len(cs)), key=lambda i: cs[i][1])
    h1, h2 = LineString(cs[:i_s + 1]), LineString(cs[i_s:])
    print('seafront U split at', cs[i_s], 'halves m', round(h1.length * 111320), round(h2.length * 111320))
    A, B = h1, h2
if A.coords[0][1] > A.coords[-1][1]:
    A = LineString(list(A.coords)[::-1])
if B is not None:
    n = max(20, int(A.length * 111320 / 10))
    mids = []
    for i in range(n + 1):
        pa = A.interpolate(i / n, normalized=True)
        pb = B.interpolate(B.project(pa))
        mids.append(((pa.x + pb.x) / 2, (pa.y + pb.y) / 2))
    centre = LineString(mids)
    print('carriageway separation m: max %.1f' % (max(A.interpolate(i / n, normalized=True).distance(B) for i in range(n + 1)) * 111320))
else:
    centre = A
centre_px = P.geom(centre).simplify(0.3, preserve_topology=False)
mid = centre.interpolate(0.5, normalized=True)
print('seafront length m', round(centre.length * 111320), 'midpoint', round(mid.y, 7), round(mid.x, 7))

# ------------------------------------------------------------ airport
air_d = load_overpass(DC + '/city_airport.json')
runway = None
aerodrome = None
for e in air_d['elements']:
    t = e.get('tags', {})
    if e['type'] == 'way' and t.get('aeroway') == 'runway' and t.get('ref') == '16/34':
        runway = (e['id'], t, LineString([(p['lon'], p['lat']) for p in e['geometry']]))
    if e['type'] == 'relation' and t.get('aeroway') == 'aerodrome':
        aerodrome = [f for f in area_features_from_overpass({'elements': [e]})][0]
    if e['type'] == 'way' and t.get('aeroway') == 'runway' and t.get('ref') != '16/34':
        print('other runway way', e['id'], t, [(p['lat'], p['lon']) for p in e['geometry']])
print('runway', runway[0], runway[1], 'length m', round(runway[2].length * 111320))
print('aerodrome', aerodrome['id'] if aerodrome else None, aerodrome['geom'].geom_type if aerodrome else None)

# ------------------------------------------------------------ places
places_src = {
    'Acaé': (0.3475877, 9.4741724, 'OSM node 5115327802 place=suburb'),
    'Camp de Gaulle': (0.4419446, 9.4272549, 'OSM way 255656351 landuse=military (Nominatim centroid)'),
    'Owendo': (0.3208235, 9.4952738, 'OSM node 1253870271 place=city'),
    'Libreville centre': (0.4086518, 9.4418849, 'OSM node 27565068 place=city (capital)'),
    "Boulevard de l'Indépendance (milieu)": (round(mid.y, 7), round(mid.x, 7), 'midpoint of the boulevard centreline computed from OSM ways'),
}
places = {}
for nm, (la, lo, src) in places_src.items():
    x, y = P.xy(lo, la)
    places[nm] = {'lon': lo, 'lat': la, 'x': round(x, 1), 'y': round(y, 1), 'source': src}
extra_places = {
    'Centre-Ville (quartier)': (0.3909759, 9.4443372, 'OSM node 1832438129 place=suburb "Centre-Ville"'),
    'Pointe Denis': (0.329185, 9.365424, 'OSM node 2583534323 place=village'),
    "Port d'Owendo": (0.286791, 9.50474, 'OSM node 4986614998 place=locality'),
    'Île Coniquet': (0.268153, 9.550137, 'OSM way 146676804 place=island (centre of bbox)'),
}
for nm, (la, lo, src) in extra_places.items():
    x, y = P.xy(lo, la)
    places[nm] = {'lon': lo, 'lat': la, 'x': round(x, 1), 'y': round(y, 1), 'source': src}
cand = {}
la, lo = 0.4375535, 9.4172156
x, y = P.xy(lo, la)
cand['CESE (bâtiment OSM) — siège probable du CESEC, NON confirmé'] = {
    'lon': lo, 'lat': la, 'x': round(x, 1), 'y': round(y, 1),
    'source': 'OSM way 1138338679: name="Conseil Économique, Social et Environnemental", short_name=CESE, 155 Impasse Henri Joachim Odouma, quartier Tahiti (1er arr.)',
    'confidence': 'unverified: no OSM or Nominatim object is named CESEC (searched CESEC and the spelled-out name). This building is tagged CESE in OSM; nothing in the data says the CESEC sits there. Use only after confirming.'}

for nm, c in places.items():
    pt = Point(c['x'], c['y'])
    print('place', nm, (c['x'], c['y']), 'on land' if land_px.contains(pt) else 'NOT ON LAND (%.1f px)' % land_px.distance(pt))

# ------------------------------------------------------------ output
def pd(g):
    """Snap to the 0.1 px grid; for areas, drop the sub-threshold slivers/holes that snapping can create."""
    g = shapely.set_precision(g, 0.1)
    if g.geom_type in ('Polygon', 'MultiPolygon', 'GeometryCollection'):
        polys = [p for p in shapely.get_parts(g) if p.geom_type == 'Polygon']
        return poly_d(clean_polys(MultiPolygon(polys), MIN_ISLAND_PX2, MIN_HOLE_PX2))
    return line_d(g)


out = {
    'meta': {
        'frame': {'width': 1920, 'height': 1080, 'margin_px': M},
        'units': 'SVG user units = px at 1x; coordinates rounded to 0.1 px',
        'fill_rule': 'outer rings clockwise, holes counter-clockwise (works with nonzero or evenodd)',
        'simplification_px': {'land': SIMPL_LAND, 'roads': SIMPL_ROAD},
        'sources': 'OpenStreetMap (coastline, natural=water, highway, aeroway, place) via Overpass API. See SOURCES.md.',
        'credit': '© les contributeurs d\u2019OpenStreetMap',
        'note_estuary': 'In OSM the coastline closes the Komo estuary between Libreville and Pointe Denis; the inner estuary (relation "Gabon Estuary", water=lagoon) and other mapped water areas were subtracted so the whole estuary reads as water.',
        'note_water': 'Subtracted from land: OSM water areas tagged lagoon/river/canal (>= 0.2 ha), lakes/reservoirs/untyped water (>= 1.5 ha), tidal basins. Ponds, pools and non-tidal basins are ignored. Islands and holes < 12 px2 (~0.9 ha) dropped.',
    },
    'proj': P.block(),
    'land': pd(land_px),
    'roads': {c: pd(g) for c, g in roads_px.items()},
    'roads_note': 'motorway_trunk_primary = OSM highway motorway/trunk/primary (+ links); secondary = secondary (+ links); tertiary = optional extra context. Dual carriageways appear as two close lines.',
    'seafront': pd(centre_px),
    'seafront_note': "Boulevard de l'Indépendance (OSM name), centreline between its two one-way carriageways, oriented south -> north.",
    'airport': {
        'runway_16_34': pd(P.geom(runway[2])),
        'runway_width_px': round(45.0 / 111320.0 * k, 2),
        'aerodrome_area': pd(clean_polys(shapely.make_valid(P.geom(aerodrome['geom']).simplify(0.5, preserve_topology=True)), 1, 1)) if aerodrome else '',
    },
    'places': places,
    'candidates_unconfirmed': cand,
}
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
import os
print('wrote', OUT, os.path.getsize(OUT), 'bytes; land', len(out['land']), 'roads', {c: len(v) for c, v in out['roads'].items()})
