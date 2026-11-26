"""Check a planned or saved LP region against the registry of authored obligations (read-only).

Exit code 1 when the region overlaps a current obligation that the control surface does not carry.
Exit code 0 otherwise. Obligations without a machine locator are counted, not tested.

Usage:
  python check_region.py <project root> lp bbox <y0> <x0> <y1> <x1> [--accept OBL-id ...]
  python check_region.py <project root> lp instance <LP-E0xx> [--accept OBL-id ...]
Coordinates are native LP sheet pixels (7572 by 8192), y1 and x1 exclusive.
--accept names obligations the caller has dealt with another way; each must be justified in the run record.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_lib import Registry  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    root, sheet, form = sys.argv[1], sys.argv[2], sys.argv[3]
    assert sheet == 'lp', 'version 1 has machine locators for LP only'
    rest = sys.argv[4:]
    if form == 'bbox':
        spec, rest = dict(bbox=rest[:4]), rest[4:]
    elif form == 'instance':
        spec, rest = dict(instance=rest[0]), rest[1:]
    else:
        raise SystemExit('unknown region form')
    accept = rest[1:] if rest and rest[0] == '--accept' else []
    r = Registry(root).check(spec, accept)
    print('Region: LP %s, %d native cells' % (r['region'], r['cells']))
    print('Obligations overlapping the region: %d (%d not carried by the control surface)' % (r['overlapping'], len(r['blocking'])))
    for h in r['hits']:
        print('  %-8s %-46s %-16s %5.1f%% of region  %s' % (h['flag'], h['obligation_id'][:46], h['carrier'],
                                                           100 * h['share_of_region'], str(h['decision'])[:90]))
    print('LP obligations with no machine locator yet (not tested): %d' % r['untested_without_locator'])
    if r['unresolved_route_corridors']:
        print('%d LP basin route records have unmapped corridors. Their origin and receiver locators leave the intervening ground untested.'
              % len(r['unresolved_route_corridors']))
    print(json.dumps({k: v for k, v in r.items() if k != 'hits'}))
    sys.exit(0 if r['passed'] else 1)


if __name__ == '__main__':
    main()
