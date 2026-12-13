"""Reconcile the S1 LP basin and lake rows with the approved ledgers; preserve unrelated rows."""
import argparse
import collections
import copy
import csv
import hashlib
import io
import json
from pathlib import Path

from quote_review import apply_quotes, make

ROOT = Path(__file__).resolve().parents[3]
OBL = ROOT / 'ChatGPT/world_model/obligations'
LEDGER = 'v3_new_world/modeling/intermediates/rf1/basin_routing_20261004_v1/basin_routing_final.json'
LABELS = 'v3_new_world/modeling/intermediates/rf1/basin_inventory2_20261004_w1_lp/lp_depression_labels.npz'
PARTITION = 'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'
SOURCES = {127: 'AUTHOR_RULINGS_2026-10-04_R127.md', 128: 'AUTHOR_RULINGS_2026-10-04_R128.md'}
NAMES = {'carrand': 'CARRAND', 'wuran': 'WURAN', 'osul': 'OSUL', 'saral': 'SARAL'}
CSV_COLS = ('obligation_id source_id date sheets place decision values status status_reason carrier '
            'carrier_evidence has_locator source_file source_line').split()


def excerpt(filename, start, end):
    text = (ROOT / filename).read_text(encoding='utf-8')
    a = text.index(start)
    b = text.index(end, a) + len(end)
    return dict(author_verbatim=text[a:b], source_line=text.count('\n', 0, a) + 1, source_file=filename)


QUOTES = {
    'L1': ('L1 drains north', 'the shore.'), 'L2': ('L2 drains to l3', 'not to l4.'),
    'L3': ('L2 drains to l3', 'not to l4.'), 'L4': ('For Lishan l4', 'valley.'),
    'L5': ('L5 drains south', 'the sea.'), 'L6': ('L6 drains to l7', 'the lake.'),
    'L7': ('L6 drains to l7', 'the lake.'), 'P1': ('P1 drains east', 'the lake.'),
    'P2': ('P2 is\n>', 'endorheic.'), 'P4': ('P4 drains north', 'carrand.'),
    'P6': ('P6 flows east', 'the shore.'), 'P7': ('P7 drains south', 'the bay.'),
    'P9': ('P9 drains east', 'the shore.'), 'P11': ('P11 drains north', 'the lake.'),
    'P12': ('P12\n>', 'the shore.'), 'P14': ('P14 drains northeast', 'the shore.')}


def basin_locator(*ids):
    return dict(type='npz_label', path=LABELS, key='labels', values=list(ids))


def route_rows(data_root, rows, names):
    data = (data_root / LEDGER).read_bytes()
    if hashlib.sha256(data).hexdigest() != '288b1928e82e15414092a2aef282f14fe431e1aa1082e559c8f33b593bc3800e':
        raise ValueError('October routing ledger identity changed')
    for continent in ('Lishan', 'Palantine'):
        basins = next(c['basins'] for c in json.loads(data)['continents'].values()
                      if c['sheet'] == 'lp' and c['name'] == continent)
        for code, basin in basins.items():
            ruling = 128 if code in ('L2', 'L3', 'L4') else 127
            parent = rows[f'OBL-R{ruling}-1-{continent}']
            oid = f'OBL-R{ruling}-1-{code}'
            evidence = copy.deepcopy(parent)
            evidence.pop('author_quote_sources', None)
            passage = QUOTES.get(code, ('exempt candidates agreed.', 'exempt candidates agreed.'))
            evidence.update(excerpt(SOURCES[ruling], *passage))
            origin = int(basin['basin_id'])
            loc = basin_locator(origin)
            legs = []
            status = basin['status']
            if status == 'endorheic':
                decision = f'{code} stays closed. Balance inflow and outflow under R117-9.'
            elif status == 'exempt_riftlands':
                decision = f'{code} is one of the five Riftlands basins exempt from the surface-outlet requirement.'
            elif status == 'chain' and len(basin['chain']) > 1:
                receiver = basin['chain'][1]
                receiver_id = int(basins[receiver]['basin_id'])
                loc = basin_locator(origin, receiver_id)
                legs.append(dict(receiver_basin=receiver, receiver_label=receiver_id))
                decision = f'{code} drains to {receiver}.'
            else:
                terminals = ([b['terminal'] for b in basin['terminals']] if status == 'split_two_outlets'
                             else [basin['terminal']])
                locators = [loc]
                receivers = []
                for term in terminals:
                    pt = term['point']
                    y, x = pt['native_y'], pt['native_x']
                    leg = dict(direction=term['compass'], receiver_kind=term['kind'],
                               ledger_point_yx=[y, x], bind_method=term['bind_method'])
                    if code == 'L3':
                        leg['selection'] = 'closest western shore'
                    locators.append(dict(type='bbox', yxyx=[y, x, y + 1, x + 1]))
                    name = {'L7': 'saral', 'P4': 'carrand'}.get(code)
                    if name:
                        leg['named_water_body'] = name
                        locators.append(names[NAMES[name]]['locator'])
                    if 'lake_id' in pt:
                        leg['partition_lake_id'] = pt['lake_id']
                        if not name:
                            locators.append(dict(type='partition_lake', path=PARTITION, lake_ids=[pt['lake_id']]))
                    legs.append(leg)
                    receiver = name.title() if name else 'the ' + term['kind']
                    if code == 'L3':
                        receiver = 'the closest western shore'
                    receivers.append(term['compass'] + ' to ' + receiver)
                loc = dict(type='any_of', locators=locators)
                decision = (f'{code} drains ' + ' and '.join(receivers) + '.')
                if len(legs) > 1:
                    decision += ' The two outlets serve opposite sides of the valley.'
            record = dict(basin=code, label=origin, ledger_status=status, legs=legs)
            if legs:
                record['corridor_status'] = 'unresolved'
                record['coverage'] = 'Source and receiver only. The October arrows are schematic.'
            evidence.update(obligation_id=oid, source_id=f'R{ruling}-1.{code}', place=f'{continent} basin {code}',
                            decision=decision, values=[], status_reason=f'Individual control indexed under {parent["obligation_id"]}.',
                            carrier_evidence='October routing ledger and native label readback. See ROUTING_SOURCES.md.',
                            named_artifacts=[LEDGER, LABELS], locator=loc, routing=record)
            rows[oid] = evidence


def write_registry(doc):
    rows = doc['obligations']
    doc['meta']['counts'] = dict(status=collections.Counter(o['status'] for o in rows),
        carrier=collections.Counter(o['carrier'] for o in rows if o['carrier']),
        with_machine_locator=sum(bool(o['locator']) for o in rows),
        current_by_sheet=collections.Counter(s for o in rows if o['status'] == 'CURRENT' for s in o['sheets']))
    path = OBL / 'REGISTRY.json'
    eol = '\r\n' if b'\r\n' in path.read_bytes() else '\n'
    path.write_bytes(((json.dumps(doc, indent=1, ensure_ascii=False) + '\n').replace('\n', eol)).encode())
    tab = OBL / 'REGISTRY.csv'
    eol = '\r\n' if b'\r\n' in tab.read_bytes() else '\n'
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=CSV_COLS, extrasaction='ignore', lineterminator=eol)
    writer.writeheader()
    for row in rows:
        writer.writerow(dict(row, sheets=' '.join(row['sheets']), values='; '.join(map(str, row['values'])),
                             has_locator=bool(row['locator'])))
    tab.write_bytes(out.getvalue().encode())


def add_reviewed_rules(rows):
    # The independent ten-file check remains a record of the pre-repair snapshot.
    s108 = 'AUTHOR_RULINGS_2026-10-01_R108.md'
    s123 = 'AUTHOR_RULINGS_2026-10-02_R123.md'
    s124 = 'AUTHOR_RULINGS_2026-10-02_R124.md'
    standing = dict(rows['OBL-R117-9'], named_artifacts=[], status_reason=None,
                    amended_by=None, cited_in_governing=[])
    standing.pop('author_quote_sources', None)
    additions = [
        ('R108-1', s108, 'agreed with limit collapse', 'collapse', 'Sea cliffs on the rolled sheets',
         'A sea cliff above the 1,100 m rock limit collapses. R107-7 sets the maximum. R108-1 accepts its application. '
         'The historical coastal pass also treated fjord and lake shores and used a 35 degree talus slope.',
         ['1,100 m sea-cliff maximum']),
        ('R123-1', s123, '1. A', '1. A', 'Mountain interiors under the R121 floor rule',
         'Use the 90th percentile crest height within 40 km. The minimum interior floor rises smoothly from '
         '1,250 m at crest heights of 3,000 m or less to 3,000 m at crest heights of 4,500 m or more. '
         'Apply the R124 extent and the specific exemptions before testing a floor.',
         ['40 km crest radius', '90th percentile', '1,250 to 3,000 m minimum floor']),
        ('R124-1', s124, '.45 mf threshold accepted', 'ela tarem and LP.', 'Authored mountain-interior extent on three sheets',
         'Use mountain share within 30 km to locate the interior. The approved thresholds are 0.45 on Alturasia '
         'and 0.35 on Ela Tarëm and LP. R124-2 exempts one identified Alturasia basin.',
         ['30 km extent radius', 'LP and Ela Tarëm 0.35', 'Alturasia 0.45'])]
    for key, source, a, b, place, decision, values in additions:
        oid = 'OBL-' + key
        rows[oid] = dict(standing, **excerpt(source, a, b))
        date = source.removeprefix('AUTHOR_RULINGS_').split('_', 1)[0]
        rows[oid].update(obligation_id=oid, source_id=key, date=date, place=place, decision=decision,
                         values=values, carrier_evidence='Source-first readback of the standing rule and its scope.')
    rows['OBL-R124-1']['sheets'] = ['lp', 'alturasia', 'ela_tarem']
    area = dict(standing, obligation_id='OBL-R108-2', source_id='R108-2', date='2026-10-01',
                source_file=s108, source_line=23, author_verbatim='agreed', sheets=['world'], locator=None,
                place='Planet-wide land area, including inland lakes',
                decision='Use native per-cell area with inland lakes counted as land. The 1 October measurement '
                         'under that convention was 155.29 million square miles, 28.96% of the planet.',
                values=['1 October measurement: 155.29 million square miles', '28.96%'],
                carrier_evidence='Global accounting convention. The historical dry-only figure uses another definition.')
    rows[area['obligation_id']] = area
    rows['OBL-R108-4']['sheets'] = ['karas_guran', 'kethara', 'kal_torith']
    arisca = rows['OBL-R127-1-Arisca']
    arisca['decision'] = arisca['decision'].replace(
        'A1 and A2 form a balanced endorheic lake country receiving A9, A4 and A3; A8 drains south to the fjords',
        'A9, A4 and A3 feed A1, then A2, then A8, which drains south to the fjords')
    arisca['values'] = ['Arisca keeps zero endorheic basins under R128']
    ushar = rows['OBL-R127-1-KalUshar']
    ushar['decision'] = ushar['decision'].replace(
        'C17 is listed twice (east, then south) -- flagged as ambiguous for geometric resolution.',
        'R128 confirms that C17 drains east and C16 drains south to the shore.')
    fjords = rows['OBL-R121-6']
    for key in ('decision', 'named_artifacts'):
        value = fjords.get(key)
        if isinstance(value, str):
            fjords[key] = value.replace('Ela Tarem Fjord district.png', 'Ela Tarëm Fjord district.png')
        elif isinstance(value, list):
            fjords[key] = [v.replace('Ela Tarem Fjord district.png', 'Ela Tarëm Fjord district.png') for v in value]
    upland = rows['OBL-R94-1']
    upland['decision'] = upland['decision'].replace('D15 class-8 blocks, the full northern-coast fjordland of R31',
                                                   'the confirmed R122 district outline')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_root', type=Path)
    args = parser.parse_args()
    doc = json.loads((OBL / 'REGISTRY.json').read_bytes())
    rows = {r['obligation_id']: r for r in doc['obligations']}
    names = json.loads((OBL / 'CROSSWALK.json').read_bytes())['names']
    route_rows(args.data_root, rows, names)
    rows['OBL-R128-1-Lishan']['locator'] = basin_locator(228, 253, 7525)
    rows['OBL-R127-1-Lishan']['decision'] = (
        'Lishan keeps no endorheic basin. L1 drains NW to shore, L5 SW to sea and L6 through L7 NE to the lake. '
        'R128 amends the earlier L2 and L4 text: L2 drains via L3 west to the closest shore; L4 drains south and west.')
    rows['OBL-R35-4'].update(
        decision='LP-E008 is a D02 interior collision range formed by Lishan descending beneath Palantine. '
                 'R89-1 supplies the corrected slab polarity and front direction.',
        values=['class = D02 collision front'], amended_by='R89-1',
        status_reason='R89-1 explicitly replaces the polarity clause. The LP-E008 collision class remains current.')
    lake = copy.deepcopy(rows['OBL-R117-9'])
    lake.pop('author_quote_sources', None)
    lake.update(excerpt('AUTHOR_RULINGS_2026-09-20_R35.md', 'Phase 4 plates look good, all other', 'variance rules correct?'))
    lake.update(obligation_id='OBL-R35-5', source_id='R35-5', date='2026-09-20',
                place='Large lakes without a drawn outlet, all sheets', values=[], status_reason=None,
                decision='Route an undrawn large-lake outlet by erosion along terrain features toward the nearest reachable coast. '
                         'Use the line variance rules and legal lake ports, retain each water level and respect sealed systems and specific basin rulings.',
                carrier_evidence='Standing drainage method from R35-5. The production route must supply the outlet.')
    rows[lake['obligation_id']] = lake
    rows['OBL-AUTHOR-GAZETTEER-TABLES-mon-alar-identity'].update(
        excerpt('AUTHOR_RULINGS_2026-09-21_R45.md', 'Unledgered-A is Mon Alar', 'Mon Alar'))
    titha = rows['OBL-R45-5']
    titha['decision'] = titha['decision'].replace('one broad shield', 'the principal broad shield')
    titha.update(amended_by='R112-1', status_reason='R112-1 adds an older shield 106 km northeast. '
                 'The original placement, form and height of the principal shield still apply.')
    mouths = rows['OBL-R13-1']
    if 'historical_readback' not in mouths:
        mouths['historical_readback'] = [v for v in mouths['values'] if v.startswith('surviving bodies:')]
    mouths.update(values=['two marine openings at 0 m', 'override mask 67,382 px'],
                  status_reason='The surviving-body measurements describe the September surface. '
                  'The 10 October middle-family approval supplies the design levels for the four named lakes.')
    edge = rows['OBL-ADLOG-OPEN-2-tile-edge-crossings']
    edge.update(status='CLOSED_QUESTION', source_line=785, amended_by='D-9, D-95',
                status_reason='D-95 permits shared tile crossings. D-9 selects twice the 1 km relief target for the network-first plains component.')
    for key, bearings in [('OBL-R89-1', {'LP-R04': 270, 'LP-R05': 270}), ('OBL-R89-1c', {'LP-R03': 90})]:
        rows[key]['ruling_test'] = dict(kind='range_front', front_bearing_deg=bearings)
        rows[key]['locator']['note'] = ('LP range labels identified by position and shape on the authored '
                                       '25 November range-name picture. See OBL-RANGE-NAMES-2026-11-25.')
    parent = rows['OBL-carrand-middle-elevation-approval-v1']
    approval = json.loads((ROOT / parent['source_file']).read_bytes())
    for name, levels in approval['lakes'].items():
        oid = parent['obligation_id'] + '-' + name
        target = levels['design_surface_m']
        rows[oid] = dict(parent, obligation_id=oid, source_id=parent['source_id'] + '.' + name, place=name.title(),
                         decision=f'{name.title()} has a level water surface at the selected design height.',
                         values=[f'{target} m above planet mean sea level'], locator=names[NAMES[name]]['locator'],
                         carrier_evidence='Selected middle-family design level and approved individual bed footprint.',
                         ruling_test=dict(kind='water_level', body_id=name, level_m=target))
    add_reviewed_rules(rows)
    doc['obligations'] = list(rows.values())
    projected = apply_quotes(doc, make())
    for row in projected['obligations']:
        quote = row.get('author_verbatim')
        if quote and quote not in (ROOT / row['source_file']).read_text(encoding='utf-8-sig'):
            raise ValueError('Quote absent from live source: ' + row['obligation_id'])
    write_registry(projected)


if __name__ == '__main__':
    main()
