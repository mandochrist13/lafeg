"""Shared helpers: OSM coastline assembly, projection, SVG path output.
Imported by my own scripts (tools dir inserted on sys.path explicitly)."""
import sys
sys.path.insert(0, '/tmp/claude-0/s/484716051818/scratchpad/geo-work/pylib')
import json
import math
from collections import defaultdict

import shapely
from shapely.geometry import (LineString, MultiLineString, MultiPolygon, Point,
                              Polygon, box, shape, mapping)
from shapely.ops import unary_union, polygonize, linemerge
from shapely.strtree import STRtree


# ---------------------------------------------------------------- loading
def load_overpass(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def ways_from_overpass(d):
    out = []
    for e in d['elements']:
        if e['type'] != 'way' or 'geometry' not in e:
            continue
        coords = [(p['lon'], p['lat']) for p in e['geometry'] if p is not None]
        out.append({'id': e['id'], 'nodes': e['nodes'], 'coords': coords, 'tags': e.get('tags', {})})
    return out


def merge_chains(ways):
    """Merge directed ways sharing end nodes into chains. Returns list of (coords, closed)."""
    ways = [w for w in ways if len(w['nodes']) >= 2]
    by_start = defaultdict(list)
    for i, w in enumerate(ways):
        by_start[w['nodes'][0]].append(i)
    used = [False] * len(ways)
    # chains: start from ways whose start node is not any way's end (true chain starts)
    ends = defaultdict(int)
    for w in ways:
        ends[w['nodes'][-1]] += 1
    chains = []

    def follow(i):
        nodes = list(ways[i]['nodes'])
        coords = list(ways[i]['coords'])
        used[i] = True
        while True:
            nxt = [j for j in by_start.get(nodes[-1], []) if not used[j]]
            if not nxt or nodes[-1] == nodes[0]:
                break
            j = nxt[0]
            used[j] = True
            nodes.extend(ways[j]['nodes'][1:])
            coords.extend(ways[j]['coords'][1:])
        return nodes, coords

    order = sorted(range(len(ways)), key=lambda i: (ends.get(ways[i]['nodes'][0], 0) > 0, i))
    for i in order:
        if used[i]:
            continue
        nodes, coords = follow(i)
        chains.append((coords, nodes[0] == nodes[-1]))
    return chains


# ---------------------------------------------------------------- land from coastline
def _left_offset_points(coords, eps, max_samples=6):
    """Yield (left_point, right_point) for a few segments of a directed line."""
    n = len(coords) - 1
    if n < 1:
        return
    step = max(1, n // max_samples)
    for s in range(0, n, step):
        (x1, y1), (x2, y2) = coords[s], coords[s + 1]
        dx, dy = x2 - x1, y2 - y1
        L = math.hypot(dx, dy)
        if L == 0:
            continue
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        nx, ny = -dy / L, dx / L  # left normal (y up)
        e = min(eps, L * 0.25)
        yield Point(mx + nx * e, my + ny * e), Point(mx - nx * e, my - ny * e)


def land_from_coastline(chains, clip, eps=2e-6):
    """Build land polygons inside `clip` (shapely box) from directed coastline chains
    (land on the left, OSM convention). Uses polygonize + left/right voting."""
    lines = []
    pieces = []  # directed pieces inside clip (for voting)
    for coords, closed in chains:
        if len(coords) < 2:
            continue
        ls = LineString(coords)
        if not ls.intersects(clip):
            continue
        inter = ls.intersection(clip)
        geoms = getattr(inter, 'geoms', [inter])
        for g in geoms:
            if g.geom_type == 'LineString' and len(g.coords) >= 2:
                lines.append(g)
                pieces.append(list(g.coords))
    lines.append(clip.exterior)
    noded = unary_union(lines)
    faces = list(polygonize(noded))
    tree = STRtree(faces)
    votes = [0] * len(faces)
    for coords in pieces:
        # intersection may reverse direction? shapely keeps orientation of the input line.
        for lp, rp in _left_offset_points(coords, eps):
            for idx in tree.query(lp, predicate='within'):
                votes[idx] += 1
            for idx in tree.query(rp, predicate='within'):
                votes[idx] -= 1
    land = [f for f, v in zip(faces, votes) if v > 0]
    undecided = [f for f, v in zip(faces, votes) if v == 0]
    return unary_union(land), faces, votes, undecided


# ---------------------------------------------------------------- projection / svg
class Proj:
    def __init__(self, lon0, lat0, k, x0, y0):
        self.lon0, self.lat0, self.k, self.x0, self.y0 = lon0, lat0, k, x0, y0

    def xy(self, lon, lat):
        return (self.x0 + (lon - self.lon0) * self.k, self.y0 - (lat - self.lat0) * self.k)

    def lonlat(self, x, y):
        return (self.lon0 + (x - self.x0) / self.k, self.lat0 - (y - self.y0) / self.k)

    def geom(self, g):
        return shapely.transform(g, lambda a: _proj_arr(a, self))

    def block(self, w=1920, h=1080):
        west, north = self.lonlat(0, 0)
        east, south = self.lonlat(w, h)
        return {'lon0': self.lon0, 'lat0': self.lat0, 'k': self.k, 'x0': self.x0, 'y0': self.y0,
                'formula': 'x = x0 + (lon - lon0) * k ; y = y0 - (lat - lat0) * k  (plate carree, k in px per degree)',
                'inverse': 'lon = lon0 + (x - x0) / k ; lat = lat0 - (y - y0) / k',
                'frame_lonlat': {'west': round(west, 5), 'south': round(south, 5), 'east': round(east, 5), 'north': round(north, 5)}}

    def frame_lonlat(self, w=1920, h=1080, margin=0):
        lon_a, lat_a = self.lonlat(-margin, h + margin)
        lon_b, lat_b = self.lonlat(w + margin, -margin)
        return box(lon_a, lat_a, lon_b, lat_b)


def _proj_arr(a, p):
    import numpy as np
    out = np.empty_like(a)
    out[:, 0] = p.x0 + (a[:, 0] - p.lon0) * p.k
    out[:, 1] = p.y0 - (a[:, 1] - p.lat0) * p.k
    return out


def fmt(v):
    s = '%.1f' % v
    if s == '-0.0':
        s = '0.0'
    if s.endswith('.0'):
        s = s[:-2]
    return s


def ring_d(coords, close=True):
    pts = list(coords)
    if close and len(pts) > 1 and pts[0] == pts[-1]:
        pts = pts[:-1]
    out = []
    prev = None
    for x, y in pts:
        sx, sy = fmt(x), fmt(y)
        if (sx, sy) == prev:
            continue
        prev = (sx, sy)
        out.append(sx + ' ' + sy)
    if close and len(out) < 3:
        return ''
    if not close and len(out) < 2:
        return ''
    return 'M' + 'L'.join(out) + ('Z' if close else '')


def oriented_polys(g):
    """Return polygons with exterior CW and holes CCW in SCREEN coordinates (y down).
    In screen coords, shapely's signed area > 0 means CCW in a y-up frame == CW on screen."""
    polys = [g] if g.geom_type == 'Polygon' else [p for p in getattr(g, 'geoms', []) if p.geom_type == 'Polygon']
    return [shapely.geometry.polygon.orient(p, sign=1.0) for p in polys]


def poly_d(g):
    parts = []
    for p in oriented_polys(g):
        d = ring_d(p.exterior.coords)
        if not d:
            continue
        parts.append(d)
        for h in p.interiors:
            dh = ring_d(h.coords)
            if dh:
                parts.append(dh)
    return ''.join(parts)


def line_d(g):
    lines = [g] if g.geom_type == 'LineString' else [l for l in getattr(g, 'geoms', []) if l.geom_type == 'LineString']
    return ''.join(filter(None, (ring_d(l.coords, close=False) for l in lines)))


def round_geom(g, nd=1):
    return shapely.set_precision(g, 10 ** -nd)


# ---------------------------------------------------------------- multipolygons
def _rings_from_lines(lines):
    """Merge line pieces (lists of (x,y)) into closed rings; returns (rings, n_open)."""
    if not lines:
        return [], 0
    merged = linemerge(MultiLineString([l for l in lines if len(l) >= 2]))
    geoms = getattr(merged, 'geoms', [merged])
    rings, n_open = [], 0
    for g in geoms:
        cs = list(g.coords)
        if len(cs) >= 4 and cs[0] == cs[-1]:
            rings.append(cs)
        else:
            n_open += 1
    return rings, n_open


def area_features_from_overpass(d):
    """Return list of dict(type,id,tags,geom,n_open) for closed ways and multipolygon relations."""
    out = []
    for e in d['elements']:
        tags = e.get('tags', {})
        if e['type'] == 'way':
            g = e.get('geometry')
            if not g or e['nodes'][0] != e['nodes'][-1] or len(g) < 4:
                continue
            poly = Polygon([(p['lon'], p['lat']) for p in g])
            if not poly.is_valid:
                poly = poly.buffer(0)
            out.append({'type': 'way', 'id': e['id'], 'tags': tags, 'geom': poly, 'n_open': 0})
        elif e['type'] == 'relation':
            outers, inners = [], []
            for m in e.get('members', []):
                if m.get('type') != 'way' or not m.get('geometry'):
                    continue
                cs = [(p['lon'], p['lat']) for p in m['geometry'] if p is not None]
                (inners if m.get('role') == 'inner' else outers).append(cs)
            orings, no1 = _rings_from_lines(outers)
            irings, no2 = _rings_from_lines(inners)
            op = unary_union([Polygon(r).buffer(0) for r in orings]) if orings else Polygon()
            ip = unary_union([Polygon(r).buffer(0) for r in irings]) if irings else Polygon()
            geom = op.difference(ip) if not ip.is_empty else op
            out.append({'type': 'relation', 'id': e['id'], 'tags': tags, 'geom': geom, 'n_open': no1 + no2})
    return out


def km2(g, lat=0.0):
    """Approximate area in km^2 for lon/lat geometry near latitude `lat`."""
    return g.area * (111.32 ** 2) * math.cos(math.radians(lat))
