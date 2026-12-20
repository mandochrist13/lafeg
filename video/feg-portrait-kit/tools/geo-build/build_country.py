"""Build gabon.json (country-scale frame).
Usage: build_country.py <workdir> <dl-osm-country> <dl-ne> <out_json>"""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/tools')
from geo_lib import *  # noqa
import pickle
import numpy as np

W, DO, DNE, OUT = sys.argv[1:5]
P = Proj(11.6, -0.8, 130.0, 1130.0, 540.0)
FRAME_M = P.frame_lonlat(margin=60)          # lon/lat box of frame + 60 px margin
FRAME_PX = box(-60, -60, 1980, 1140)
SIMPL = 0.2                                   # px tolerance at 1x (finer than 0.6 so a 3.5x zoom stays smooth)
MIN_ISLAND_PX2 = 0.5
MIN_HOLE_PX2 = 1.0
Z = 0.12                                      # deg: delta/river channels kept as water within this distance of open water
Z_WIDE = 0.45                                 # deg: wide (>~0.5 km) sea-connected water kept within this distance
WIDE_R = 0.0023                               # deg (~256 m): opening radius defining 'wide' water (> ~0.5 km)
OPEN_R = 0.0012                               # deg (~130 m): opening radius to drop sub-260 m channels
MANDJI_HALF = 0.00135                         # deg (~150 m): half-width of the cut along Mandji's inland edge

with open(W + '/land_country_raw.pkl', 'rb') as f:
    land_raw = pickle.load(f)
with open(W + '/water_country.pkl', 'rb') as f:
    feats = pickle.load(f)
with open(W + '/mandji.pkl', 'rb') as f:
    mandji = pickle.load(f)
with open(W + '/rivers.pkl', 'rb') as f:
    rivers = pickle.load(f)
cities_d = load_overpass(DO + '/cities.json')
with open(DNE + '/ne_10m_admin_0_countries.geojson', encoding='utf-8') as f:
    ne = json.load(f)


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


# ------------------------------------------------------------ 1. land minus sea-connected water
sea = FRAME_M.difference(land_raw)
flist = [f for f in feats.values() if not f['geom'].is_empty]
allw = unary_union([f['geom'] for f in flist])
comps = list(getattr(allw, 'geoms', [allw]))
sea_b = sea.buffer(1e-5)
sc_union = unary_union([c for c in comps if c.intersects(sea_b)])
lagoons = [f for f in flist if is_lagoon(f) and f['geom'].intersects(sc_union)]
lag_u = unary_union([f['geom'] for f in lagoons])
open_w = unary_union([sea, lag_u])
zone = open_w.buffer(Z, quad_segs=4)
zone_wide = open_w.buffer(Z_WIDE, quad_segs=4)
chan = [f for f in flist if not is_lagoon(f) and not is_lake(f) and f['geom'].intersects(sc_union)]
chan_all = unary_union([f['geom'] for f in chan])
chan_wide = chan_all.buffer(-WIDE_R, quad_segs=4).buffer(WIDE_R, quad_segs=4)
subtract = unary_union([lag_u, chan_all.intersection(zone), chan_wide.intersection(zone_wide)])
subtract = subtract.buffer(-OPEN_R, quad_segs=4).buffer(OPEN_R, quad_segs=4)  # drop very narrow creeks
# keep only water pieces still connected to the sea / lagoons (no isolated holes)
ow_b = open_w.buffer(2e-5)
subtract = unary_union([p for p in getattr(subtract, 'geoms', [subtract]) if p.intersects(ow_b)])
land = land_raw.difference(subtract)
# Mandji: OSM island relation 11095342; cut a narrow channel along its inland edge
inland_edge = mandji.boundary.intersection(land.buffer(-2e-5))
cut = inland_edge.buffer(MANDJI_HALF, quad_segs=4)
land = land.difference(cut)
print('lagoons subtracted:', sorted({f['tags'].get('name') for f in lagoons}))
print('channels (non-lagoon, non-lake) features used:', len(chan))
print('mandji inland edge length km:', round(inland_edge.length * 111.32, 1))

# ------------------------------------------------------------ 2. NE zones (+ voronoi seaward)
CODES = {'GAB': 'Gabon', 'GNQ': 'Guinée équatoriale', 'CMR': 'Cameroun', 'COG': 'Congo',
         'CAF': 'République centrafricaine', 'COD': 'RD Congo', 'AGO': 'Angola (Cabinda)',
         'STP': 'Sao Tomé-et-Principe', 'NGA': 'Nigeria'}
NE = {}
for ft in ne['features']:
    a = ft['properties']['ADM0_A3']
    if a in CODES:
        g = shape(ft['geometry'])
        if g.intersects(FRAME_M.buffer(1.0)):
            NE[a] = g
ne_union = unary_union(list(NE.values()))
pts, owner = [], []
for a, g in NE.items():
    coast = g.boundary.intersection(ne_union.boundary.buffer(1e-7)).intersection(FRAME_M.buffer(1.5))
    for ln in getattr(coast, 'geoms', [coast]):
        if ln.geom_type != 'LineString' or ln.length == 0:
            continue
        n = max(2, int(ln.length / 0.01))
        for i in range(n + 1):
            p = ln.interpolate(i / n, normalized=True)
            pts.append(p)
            owner.append(a)
seen, pts2, owner2 = set(), [], []
for p, o in zip(pts, owner):
    key = (round(p.x, 6), round(p.y, 6))
    if key in seen:
        continue
    seen.add(key)
    pts2.append(Point(key))
    owner2.append(o)
pts, owner = pts2, owner2
print('voronoi seed points', len(pts))
vor = shapely.voronoi_polygons(shapely.MultiPoint(pts), extend_to=FRAME_M.buffer(3.0), ordered=True)
cells = list(vor.geoms)
zones = {}
for a in NE:
    mine = [c for c, o in zip(cells, owner) if o == a]
    seaward = unary_union(mine).difference(ne_union) if mine else Polygon()
    zones[a] = unary_union([NE[a], seaward]).intersection(FRAME_M.buffer(0.2))

# ------------------------------------------------------------ 3. project + simplify land, partition
land_c = land.intersection(FRAME_M)
land_px = P.geom(land_c)
land_px = land_px.simplify(SIMPL, preserve_topology=True)
land_px = shapely.make_valid(land_px)
zones_px = {a: shapely.make_valid(P.geom(z)) for a, z in zones.items()}


def clean_polys(g, min_area=MIN_ISLAND_PX2, min_hole=MIN_HOLE_PX2):
    polys = []
    for p in getattr(g, 'geoms', [g]):
        if p.geom_type != 'Polygon' or p.area < min_area:
            continue
        holes = [h for h in p.interiors if Polygon(h).area >= min_hole]
        polys.append(Polygon(p.exterior.coords, [h.coords for h in holes]))
    return MultiPolygon(polys) if polys else MultiPolygon()


countries = {}
for a, z in zones_px.items():
    g = land_px.intersection(z)
    g = shapely.get_parts(g)
    g = unary_union([x for x in g if x.geom_type in ('Polygon', 'MultiPolygon')])
    g = clean_polys(g.intersection(FRAME_PX))
    if not g.is_empty:
        countries[a] = g
# Sovereignty overrides for islands the nearest-coast rule gets wrong, checked with OSM
# admin_level=2 boundaries (Overpass is_in): Corisco and Elobey Grande -> Equatorial Guinea.
# The Muni-estuary island (~4.5 km2) is cut by the Natural Earth line; OSM puts all of it in GQ
# (is_in checked at 4 points on the island), so it goes to GNQ as well.
OVERRIDES = [((9.3213, 0.9182), 'GNQ', 'Corisco'), ((9.5053, 0.9866), 'GNQ', 'Elobey Grande'),
             ((9.77073, 1.05708), 'GNQ', 'Muni estuary island')]
for (lon, lat), dest, nm in OVERRIDES:
    pt = Point(P.xy(lon, lat))
    for a in list(countries):
        parts = list(countries[a].geoms)
        hit = [p for p in parts if p.contains(pt)]
        if hit and a != dest:
            countries[a] = MultiPolygon([p for p in parts if p not in hit])
            merged = unary_union(list(countries[dest].geoms) + hit)   # fuse with any sliver already in dest
            countries[dest] = MultiPolygon([g for g in shapely.get_parts(merged) if g.geom_type == 'Polygon'])
            print('override:', nm, a, '->', dest)
for a, g in countries.items():
    print(a, 'parts', len(g.geoms), 'area px2', round(g.area))

# island assignment report: islands (non-largest parts) near other countries
report = []
for a, g in countries.items():
    parts = sorted(g.geoms, key=lambda p: -p.area)
    for p in parts[1:]:
        c = p.representative_point()
        lon, lat = P.lonlat(c.x, c.y)
        d_other = min((NE[b].distance(Point(lon, lat)) for b in NE if b != a), default=9)
        d_own = NE[a].distance(Point(lon, lat))
        if d_other < d_own + 0.3:
            report.append((a, round(lon, 4), round(lat, 4), round(p.area, 1), round(d_own * 111, 1), round(d_other * 111, 1)))
print('islands near another country (code, lon, lat, area_px2, km to own NE, km to other NE):')
for r in report:
    print('  ', r)

with open(W + '/country_build.pkl', 'wb') as f:
    pickle.dump({'countries': countries, 'land_px': land_px, 'zones_px': zones_px, 'land': land,
                 'subtract': subtract, 'lag': [f['tags'].get('name') for f in lagoons]}, f)
print('saved')

# ------------------------------------------------------------ 4. rivers, lakes, estuary, cities
def river_px(line):
    g = P.geom(line).intersection(FRAME_PX)
    g = g.simplify(SIMPL, preserve_topology=False)
    return g


og = rivers['Ogooué']['main']
ng_parts = sorted(getattr(rivers['Ngounié']['main'], 'geoms', [rivers['Ngounié']['main']]), key=lambda l: -l.length)
ng = ng_parts[0]
komo_rel = rivers['Komo']['main']
komo_extra = [LineString(cs) for wid, nm, cs in rivers['Komo_extra'] if wid in (654931845, 654931837)]
komo = linemerge(MultiLineString([komo_rel] + komo_extra))
print('komo merged type', komo.geom_type, 'start', komo.coords[0] if komo.geom_type == 'LineString' else None)
src_to_mouth = {}
for nm, ln, mouth in (('Ogooué', og, (8.943, -0.7275)), ('Ngounié', ng, (10.286, -0.612)), ('Komo', komo, (9.8763, 0.1693))):
    if ln.geom_type != 'LineString':
        ln = linemerge(ln)
    a, b = Point(ln.coords[0]), Point(ln.coords[-1])
    if a.distance(Point(mouth)) < b.distance(Point(mouth)):
        ln = LineString(list(ln.coords)[::-1])
    src_to_mouth[nm] = ln
    print('river', nm, 'source', tuple(round(v, 4) for v in ln.coords[0]), 'mouth', tuple(round(v, 4) for v in ln.coords[-1]),
          'length km ~', round(ln.length * 111.32))

LAMB = (10.2236482, -0.6942603)
lake_box = box(8.07, -1.88, 12.37, 0.49)   # the 3.5x zoom window around Lambarene
lakes = []
for f in flist:
    if not is_lake(f) or not f['tags'].get('name'):
        continue
    if not f['geom'].intersects(lake_box) or km2(f['geom'], -0.8) < 3.0:
        continue
    lakes.append(f)
lakes.sort(key=lambda f: -f['geom'].area)
print('lakes:', [(f['tags']['name'], round(km2(f['geom'], -0.8), 1)) for f in lakes])

est = [f for f in flist if f['id'] == 10646744][0]['geom']

out = {
    'meta': {
        'frame': {'width': 1920, 'height': 1080, 'margin_px_for_neighbors': 60},
        'units': 'SVG user units = px at 1x; coordinates rounded to 0.1 px',
        'fill_rule': 'outer rings clockwise, holes counter-clockwise (works with nonzero or evenodd)',
        'simplification_px': SIMPL,
        'min_island_px2': MIN_ISLAND_PX2,
        'sources': 'Land & water: OpenStreetMap (coastline, natural=water) via Overpass API; country borders: Natural Earth 10m admin-0 v5.x; rivers: OpenStreetMap waterway relations; cities: OpenStreetMap place nodes. See SOURCES.md.',
        'credit': '© les contributeurs d\u2019OpenStreetMap · Natural Earth',
    },
    'proj': P.block(),
}


def polys_only(g):
    out = []
    for p in shapely.get_parts(g):
        if p.geom_type == 'Polygon':
            out.append(p)
        elif p.geom_type in ('MultiPolygon', 'GeometryCollection'):
            out.extend(polys_only(p))
    return out


def path_of(g, min_area=MIN_ISLAND_PX2, min_hole=MIN_HOLE_PX2):
    """Snap to the 0.1 px grid, then drop the sub-threshold slivers/holes that snapping can create."""
    g = shapely.set_precision(g, 0.1)
    if g.geom_type in ('Polygon', 'MultiPolygon', 'GeometryCollection'):
        return poly_d(clean_polys(MultiPolygon(polys_only(g)), min_area, min_hole))
    return line_d(g)


out['gabon'] = path_of(countries['GAB'])
gb = countries['GAB'].bounds
out['gabon_bbox_px'] = [round(v, 1) for v in gb]
out['gabon_note'] = ('OSM coastline; sea-connected lagoons and estuaries (Komo/Gabon Estuary, Nkomi, Fernan Vaz, Iguéla, Ndougou, Mbanio...) '
                     'and Ogooué-delta channels near the coast are water. Île Mandji (Port-Gentil) is its own subpath: it is separated from '
                     'the delta only by narrow mangrove creeks, so a ~300 m channel was cut along the inland edge of the OSM island outline '
                     '(relation 11095342) to keep it readable as an island. Lakes are NOT holes in this path (see lakes).')
# neighbours: split GNQ into mainland region vs. Bioko / Annobon
gnq = countries.get('GNQ')
gnq_main, bioko, annobon = [], [], []
for p in gnq.geoms:
    lon, lat = P.lonlat(p.representative_point().x, p.representative_point().y)
    if lat > 3.0:
        bioko.append(p)
    elif lat < -1.0:
        annobon.append(p)
    else:
        gnq_main.append(p)
nb = {}
nb['Guinée équatoriale'] = path_of(MultiPolygon(gnq_main))
for code in ('CMR', 'COG', 'CAF', 'COD', 'AGO', 'STP', 'NGA'):
    if code in countries:
        nb[CODES[code]] = path_of(countries[code])
if bioko:
    nb['Guinée équatoriale – Bioko'] = path_of(MultiPolygon(bioko))
if annobon:
    nb['Guinée équatoriale – Annobón'] = path_of(MultiPolygon(annobon))
out['neighbors'] = nb
out['neighbors_note'] = ('Guinée équatoriale = Río Muni mainland + Corisco + Elobey Grande; Bioko and Annobón are separate keys. '
                         'Island sovereignty checked against OSM admin_level=2 boundaries (is_in): Corisco, Elobey Grande and the island '
                         'in the Muni estuary (~9.77E 1.06N, merged into the GQ mainland shape) are GQ; Île Mandji is GA. '
                         'République centrafricaine, RD Congo, Angola (Cabinda) and Sao Tomé-et-Principe are also land inside the frame. '
                         'Borders: Natural Earth 10m; coastlines: OSM.')
# land borders as open polylines: the part of country A's outline lying on country B's outline
# (both fills come from the same land layer cut by the same zone edges, so they coincide exactly)
INNER_PX = box(-59.9, -59.9, 1979.9, 1139.9)   # drop bits running along the frame clip edge
BORDER_ORDER = ['GAB', 'GNQ', 'CMR', 'COG', 'CAF', 'COD', 'AGO']
borders = {}
for i, a in enumerate(BORDER_ORDER):
    for b in BORDER_ORDER[i + 1:]:
        if a not in countries or b not in countries:
            continue
        ln = countries[a].boundary.intersection(countries[b].buffer(0.05)).intersection(INNER_PX)
        segs = [g for g in shapely.get_parts(ln) if g.geom_type == 'LineString' and g.length > 0]
        if not segs:
            continue
        m = shapely.line_merge(MultiLineString(segs))
        m = [g for g in shapely.get_parts(m) if g.length >= 1.0]
        if not m:
            continue
        nm_a = 'Gabon' if a == 'GAB' else CODES[a]
        borders[nm_a + ' / ' + CODES[b]] = MultiLineString(m) if len(m) > 1 else m[0]
        print('border', nm_a, '/', CODES[b], 'pieces', len(m), 'length px', round(sum(g.length for g in m), 1))
out['borders'] = {k: path_of(v) for k, v in borders.items()}
out['borders_note'] = ('Land borders as open polylines (Natural Earth 10m line, clipped to land and to the frame + 60 px). '
                       'They sit exactly on the shared edges of the gabon / neighbors fills. Stroke these for borders instead of '
                       'stroking the gabon path, which would also outline every lagoon, creek and island. A border line stops '
                       'where it crosses water (e.g. Muni estuary on the Gabon / Guinée équatoriale border).')
all_land = unary_union(list(countries.values()))
out['land_all'] = path_of(clean_polys(all_land, MIN_ISLAND_PX2, MIN_HOLE_PX2))
out['land_all_note'] = 'Union of gabon + all neighbours (same coastline vertices), handy as a single silhouette for a shadow layer.'
out['rivers'] = {nm: path_of(river_px(ln)) for nm, ln in src_to_mouth.items()}
out['rivers_note'] = 'Polylines run source -> mouth (Ngounie ends at its confluence with the Ogooue). Komo line stops at the head of the estuary; the estuary itself is water in the land layer and is also given as komo_estuary.'
out['komo_estuary'] = path_of(P.geom(est).simplify(SIMPL, preserve_topology=True))
out['lakes'] = {f['tags']['name']: path_of(clean_polys(shapely.make_valid(P.geom(f['geom']).simplify(SIMPL, preserve_topology=True)), 0.5, 1.0)) for f in lakes}
cities = {}
for e in cities_d['elements']:
    nm = e['tags']['name']
    x, y = P.xy(e['lon'], e['lat'])
    cities[nm] = {'lon': round(e['lon'], 6), 'lat': round(e['lat'], 6), 'x': round(x, 1), 'y': round(y, 1), 'osm_node': e['id']}
order = ['Libreville', 'Owendo', 'Lambaréné', 'Port-Gentil', 'Franceville', 'Oyem', 'Makokou', 'Mouila', 'Tchibanga', 'Koulamoutou']
out['cities'] = {k: cities[k] for k in order}
# sanity: each city inside Gabon land?
gab = countries['GAB']
for k in order:
    c = out['cities'][k]
    pt = Point(c['x'], c['y'])
    print('city', k, 'in gabon land' if gab.contains(pt) else 'NOT IN LAND (dist %.1f px)' % gab.distance(pt))
with open(OUT, 'w', encoding='utf-8') as f:
    json.dump(out, f, ensure_ascii=False, separators=(',', ':'))
import os
print('wrote', OUT, os.path.getsize(OUT), 'bytes')
for k in ('gabon',):
    print(k, len(out[k]))
print('neighbors', {k: len(v) for k, v in nb.items()})
print('rivers', {k: len(v) for k, v in out['rivers'].items()}, 'lakes', len(out['lakes']), 'estuary', len(out['komo_estuary']))
