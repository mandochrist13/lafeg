"""Validate path strings in the output JSON: numeric sanity, ranges, ring orientation."""
import json
import re
import sys

NUM = re.compile(r'-?\d+(?:\.\d+)?')


def subpaths(d):
    out = []
    for m in re.finditer(r'M([^MZ]*)(Z?)', d):
        nums = [float(v) for v in NUM.findall(m.group(1))]
        pts = list(zip(nums[0::2], nums[1::2]))
        out.append((pts, m.group(2) == 'Z'))
    return out


def shoelace(pts):
    a = 0.0
    for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
        a += x1 * y2 - x2 * y1
    return a / 2


def check(name, d, closed_expected):
    if not d:
        print('  EMPTY', name)
        return
    if 'nan' in d.lower() or 'inf' in d.lower():
        print('  BAD NUMBER in', name)
    sps = subpaths(d)
    xs = [x for pts, _ in sps for x, _ in pts]
    ys = [y for pts, _ in sps for _, y in pts]
    pos = sum(1 for pts, c in sps if c and shoelace(pts) > 0)
    neg = sum(1 for pts, c in sps if c and shoelace(pts) < 0)
    nverts = sum(len(p) for p, _ in sps)
    print('  %-40s subpaths=%4d verts=%6d x=[%.1f,%.1f] y=[%.1f,%.1f] cw=%d ccw=%d chars=%d' % (
        name[:40], len(sps), nverts, min(xs), max(xs), min(ys), max(ys), pos, neg, len(d)))
    if closed_expected is not None:
        bad = sum(1 for _, c in sps if c != closed_expected)
        if bad:
            print('    !! %d subpaths with unexpected closure' % bad)


for fn in sys.argv[1:]:
    with open(fn, encoding='utf-8') as f:
        J = json.load(f)
    print(fn, 'keys:', list(J))
    for key, val in J.items():
        if isinstance(val, str) and val.startswith('M'):
            check(key, val, None if key in ('seafront',) else True)
        elif isinstance(val, dict):
            for k2, v2 in val.items():
                if isinstance(v2, str) and v2.startswith('M'):
                    closed = False if key in ('rivers', 'roads', 'borders') or k2.startswith('runway') else True
                    check(key + '.' + k2, v2, closed)
