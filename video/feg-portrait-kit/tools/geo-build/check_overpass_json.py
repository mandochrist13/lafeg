"""Exit 0 if the file is a valid Overpass JSON response without error remark."""
import json
import sys

try:
    with open(sys.argv[1], encoding='utf-8') as f:
        d = json.load(f)
except Exception as e:  # noqa: BLE001
    print('  invalid json:', str(e)[:100])
    sys.exit(1)
rem = d.get('remark')
if rem and ('error' in rem.lower() or 'timed out' in rem.lower()):
    print('  remark:', rem[:200])
    sys.exit(1)
if 'elements' not in d:
    sys.exit(1)
print('  elements:', len(d['elements']), 'base:', d.get('osm3s', {}).get('timestamp_osm_base'))
sys.exit(0)
