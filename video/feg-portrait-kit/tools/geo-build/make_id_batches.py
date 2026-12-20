"""From an Overpass 'out tags bb' JSON, write Overpass queries (one per batch) that fetch
geometry of relations/ways whose bbox area >= threshold (sq deg).
Usage: make_id_batches.py <tags.json> <out_prefix> <min_bbox_area> <batch_size>"""
import json
import sys

src, prefix, thr, bs = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
with open(src, encoding='utf-8') as f:
    d = json.load(f)
rels, ways = [], []
for e in d['elements']:
    b = e.get('bounds')
    if not b:
        continue
    a = (b['maxlon'] - b['minlon']) * (b['maxlat'] - b['minlat'])
    t = e.get('tags', {})
    if a >= thr or t.get('water') == 'lagoon':
        (rels if e['type'] == 'relation' else ways).append(e['id'])
items = [('rel', i) for i in rels] + [('way', i) for i in ways]
n = 0
for s in range(0, len(items), bs):
    chunk = items[s:s + bs]
    r = [str(i) for t, i in chunk if t == 'rel']
    w = [str(i) for t, i in chunk if t == 'way']
    parts = []
    if r:
        parts.append('rel(id:%s);' % ','.join(r))
    if w:
        parts.append('way(id:%s);' % ','.join(w))
    q = '[out:json][timeout:300];(%s);out geom;' % ''.join(parts)
    with open('%s_%02d.txt' % (prefix, n), 'w') as f:
        f.write(q)
    n += 1
print('relations', len(rels), 'ways', len(ways), 'batches', n)
