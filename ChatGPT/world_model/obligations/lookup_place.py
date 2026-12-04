"""What has the author ruled about this place? (LP sheet, read-only)

Usage: python lookup_place.py <project root> <place>
  <place> is a name from the crosswalk (LP-E008, LP-R05, LP-7, P4, "Carrand Sea", LP-ISL-010, falls, ...)
  or a review block: "16/25" (the full native block, including its adjoining terrain),
  or a coordinate: "61.15N 72.34E" or native pixels "4022,3546".
Prints every current obligation that touches the place, the author's words where recorded,
and whether the control surface carries it. Always exits 0: this is a lookup, not a gate.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registry_lib import Registry, parse_place  # noqa: E402


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    root, place = sys.argv[1], ' '.join(sys.argv[2:])
    reg = Registry(root)
    try:
        spec, how = parse_place(reg, place)
    except KeyError as e:
        print(str(e).strip("'\""))
        return
    r = reg.check(spec)
    print('Place: %s  [%s]' % (place, how))
    print('%d current rulings touch it. %d are not carried by the control surface. '
          '%d LP rulings have no locator and were not tested.' % (r['overlapping'], len(r['blocking']), r['untested_without_locator']))
    if r['unresolved_route_corridors']:
        print('%d LP basin route records have unmapped corridors. Their origin and receiver locators leave the intervening ground untested.'
              % len(r['unresolved_route_corridors']))
    label = {'BLOCK': 'NOT CARRIED', 'part': 'in base, in part', 'rule': 'standing rule', 'ok': 'in base', 'ACCEPTED': 'accepted'}
    for h in r['hits']:
        print('\n[%s] %s  (%s, %s)  covers %.1f%% of the place' % (label[h['flag']], h['source_id'], h['date'], h['carrier'],
                                                                 100 * h['share_of_region']))
        print('  ' + str(h['decision'])[:420])
        if h['values']:
            print('  values: ' + '; '.join(map(str, h['values']))[:300])
        if h['author_quote_sources']:
            for passage in h['author_quote_sources']:
                print('  author: "%s" (%s line %s)' % (passage['text'], passage['source_file'], passage['source_line']))
        elif h['author_verbatim']:
            print('  author: "' + h['author_verbatim'] + '"')
        if h['carrier_evidence']:
            print('  state: ' + str(h['carrier_evidence'])[:300])
        print('  source: %s line %s' % (h['source_file'], h['source_line']))
    for rule in sorted(r['unlocated_standing_rules'], key=lambda row: row['date']):
        print('\n[Standing instruction, no mapped footprint] %s (%s)' % (rule['obligation_id'], rule['date']))
        print('  ' + rule['decision'])
        if rule['author_verbatim']:
            print('  author: ' + rule['author_verbatim'])
        print('  source: %s line %s' % (rule['source_file'], rule['source_line']))


if __name__ == '__main__':
    main()
