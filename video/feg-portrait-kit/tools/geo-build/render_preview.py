"""Write an HTML/SVG preview page for gabon.json or libreville.json.
Usage: render_preview.py <json> <out.html> [zoom lon lat]  (zoom around lon/lat)"""
import json
import sys
from html import escape

src, out = sys.argv[1], sys.argv[2]
zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
with open(src, encoding='utf-8') as f:
    d = json.load(f)
P = d['proj']


def xy(lon, lat):
    return P['x0'] + (lon - P['lon0']) * P['k'], P['y0'] - (lat - P['lat0']) * P['k']


if zoom != 1.0:
    cx, cy = xy(float(sys.argv[4]), float(sys.argv[5]))
    w, h = 1920 / zoom, 1080 / zoom
    vb = '%.2f %.2f %.2f %.2f' % (cx - w / 2, cy - h / 2, w, h)
else:
    vb = '0 0 1920 1080'
s = 1.0 / zoom  # constant on-screen stroke / label size
LAND, SEA, RIVER = '#efdcc2', '#5e7b80', '#7f9ea3'
parts = []
A = parts.append
A('<rect x="-5000" y="-5000" width="12000" height="12000" fill="%s"/>' % SEA)
if 'gabon' in d:
    for nm, p in d['neighbors'].items():
        A('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (p, LAND))
        # light veil so Gabon stands out in the check render
        A('<path d="%s" fill="#000" fill-opacity="0.06" fill-rule="evenodd"/>' % p)
    A('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (d['gabon'], LAND))
    for nm, p in d.get('lakes', {}).items():
        A('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (p, RIVER))
    for nm, p in d['rivers'].items():
        A('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>' % (p, RIVER, 2.0 * s))
    for nm, p in d.get('borders', {}).items():
        g = nm.startswith('Gabon')
        A('<path d="%s" fill="none" stroke="%s" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>'
          % (p, '#8c7457' if g else '#a8937a', (1.3 if g else 0.8) * s))
    pts = d['cities']
else:
    A('<path d="%s" fill="%s" fill-rule="evenodd"/>' % (d['land'], LAND))
    ap = d.get('airport', {})
    if ap.get('aerodrome_area'):
        A('<path d="%s" fill="#000" fill-opacity="0.07" fill-rule="evenodd"/>' % ap['aerodrome_area'])
    if ap.get('runway_16_34'):
        A('<path d="%s" fill="none" stroke="#8d8173" stroke-width="%.2f" stroke-linecap="butt"/>' % (ap['runway_16_34'], max(ap.get('runway_width_px', 2) * 2.5, 4.0)))
    for cls, wd in (('tertiary', 1.2), ('secondary', 2.0), ('motorway_trunk_primary', 3.2)):
        p = d['roads'].get(cls)
        if p:
            A('<path d="%s" fill="none" stroke="#ffffff" stroke-opacity="0.5" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>' % (p, wd * s))
    if d.get('seafront'):
        A('<path d="%s" fill="none" stroke="#ffffff" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>' % (d['seafront'], 5 * s))
        A('<path d="%s" fill="none" stroke="#e0a030" stroke-width="%.2f" stroke-linejoin="round" stroke-linecap="round"/>' % (d['seafront'], 3 * s))
    pts = dict(d['places'])
    for nm, c in d.get('candidates_unconfirmed', {}).items():
        pts['? ' + nm.split(' (')[0] + ' (non confirmé)'] = c
placed = []  # label boxes in user units, to avoid overlaps in the check render


def free(bx):
    return all(bx[2] < q[0] or bx[0] > q[2] or bx[3] < q[1] or bx[1] > q[3] for q in placed)


for nm, c in pts.items():
    unconf = nm.startswith('? ')
    A('<circle cx="%.1f" cy="%.1f" r="%.2f" fill="%s" stroke="#fff" stroke-width="%.2f"/>' % (c['x'], c['y'], 5 * s, '#999' if unconf else '#d22', 1.5 * s))
    fs = 17 * s
    tw = 0.6 * fs * len(nm)
    cands = [(8, 5, 'start'), (8, 21, 'start'), (8, -11, 'start'), (-8, 5, 'end'), (-8, 21, 'end'), (-8, -11, 'end')]
    for dx, dy, anchor in cands:
        tx, ty = c['x'] + dx * s, c['y'] + dy * s
        x0 = tx if anchor == 'start' else tx - tw
        bx = (x0, ty - fs, x0 + tw, ty + 0.25 * fs)
        if free(bx):
            break
    else:
        dx, dy, anchor = cands[0]
        tx, ty = c['x'] + dx * s, c['y'] + dy * s
        x0 = tx
        bx = (x0, ty - fs, x0 + tw, ty + 0.25 * fs)
    placed.append(bx)
    A('<text x="%.1f" y="%.1f" text-anchor="%s" font-size="%.1f" font-family="DejaVu Sans, Arial" fill="#222" stroke="#fff" stroke-width="%.2f" paint-order="stroke">%s</text>'
      % (tx, ty, anchor, fs, 3.5 * s, escape(nm)))
cr = d['meta'].get('credit', '')
A('<text x="1906" y="1068" text-anchor="end" font-size="13" font-family="DejaVu Sans, Arial" fill="#fff" fill-opacity="0.85" transform="">%s</text>' % escape(cr) if zoom == 1.0 else '')
html = '''<!doctype html><html><head><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:%s;overflow:hidden}</style></head>
<body><svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="%s">%s</svg></body></html>''' % (SEA, vb, ''.join(parts))
with open(out, 'w', encoding='utf-8') as f:
    f.write(html)
print('wrote', out)
