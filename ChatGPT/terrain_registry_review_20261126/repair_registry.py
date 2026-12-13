"""Apply the November 26 source review to S1 and project its current LP inventory."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / 'terrain_registry_review_20261125'
sys.path.insert(0, str(PRIOR / 'checks'))
from record_lp_routes import OBL, PARTITION, write_registry

RF1 = 'v3_new_world/modeling/intermediates/rf1/'
GAZ = RF1 + 'island_gazetteer_authored_v4.json'
INV = RF1 + 'island_inventory_20261001_v3/inventory.json'
GEO = RF1 + 'districts_20260920_v7/lp_districts'
ICE = RF1 + 'glacial_overlay_20260920_v1/'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def clause(ident, date, place, decision, values, sheets, loc, source=None, quote=None):
    filename = f'AUTHOR_RULINGS_{date}_{source or ident.split("-")[0]}.md'
    lines = (ROOT / filename).read_text(encoding='utf-8-sig').splitlines()
    line = next(i for i, v in enumerate(lines, 1) if v.startswith('## ' + ident + ' '))
    row = dict(obligation_id='OBL-' + ident, source_id=ident, date=date, source_file=filename,
               source_line=line, sheets=sheets, place=place, decision=decision, values=values,
               author_verbatim=quote, status='CURRENT', status_reason=None, amended_by=None,
               carrier='STANDING_RULE', carrier_evidence='Standing conditional instruction; evaluate on relevant production features.',
               locator=loc, named_artifacts=[], cited_in_governing=[])
    if quote:
        line = next(i for i, v in enumerate(lines, 1) if quote in v)
        row['author_quote_sources'] = [dict(source_file=filename, source_line=line,
                                            column=lines[line - 1].index(quote) + 1, text=quote)]
    return row


def repair(data_root):
    doc = read(OBL / 'REGISTRY.json')
    rows = {r['obligation_id']: r for r in doc['obligations']}
    names = read(OBL / 'CROSSWALK.json')['names']
    sheets = rows['OBL-R35-5']['sheets']
    whole = dict(type='bbox', yxyx=[0, 0, 7572, 8192])
    for ident, date, place, decision, values in [
        ('R12-2', '2026-09-18', 'Freshwater lakes and their surrounding plain rings, all sheets',
         'Set lake stage 35 m below the mean plain elevation in the ring of land around that body. '
         'R13 marine openings use sea stage. R123-2 governs raised-interior lakes. The four named LP lakes '
         'retain their selected middle-family stages and corresponding surrounding plain means.',
         ['lake stage = surrounding plain-ring mean minus 35 m']),
        ('R19-1', '2026-09-19', 'Hills, rough country and badlands, all sheets',
         'Vary hills, rough country and badlands randomly about their local elevation mean. '
         'R19-2 supersedes the earlier 1,680 m hill cap or assignment. Mountain anchors and tapers remain in force.',
         ['hills +/-100 m', 'rough country +/-150 m', 'badlands +/-200 m']),
        ('R23-1', '2026-09-19', 'Rounded authored magnitudes, all sheets',
         'Allow reproducible natural variation up to 3% either side of a rounded authored magnitude unless '
         'explicitly ruled tighter. Preserve specific exact controls, including the 0 m marine stage, and registered measurement ranges.',
         ['default variance +/-3%']),
        ('R23-2', '2026-09-19', 'Selected non-mountain continental interiors',
         'Some continental interiors receive elevated base plains between 800 and 1,500 m before erosion. '
         'Their local terrain and lakes ride the base. Extent is an implementation choice reviewed on renders. '
         'Apply more specific authored geography and heights where they exist.',
         ['selected interior base 800 to 1,500 m before erosion']),
        ('R23-3', '2026-09-19', 'Eligible continental cliff coasts',
         'Distribute cliff arcs randomly along 3 to 5% of each ordinary continental coastline, with drops '
         'of 100 to 300 m to sea. Exclude coast adjacent to fjords, channel mouths and lake seals. '
         'R96 replaces the shares for islands and three named continental coasts. R107-7 governs the world islands.',
         ['ordinary continental cliff share 3 to 5%', 'ordinary drop 100 to 300 m']),
    ]:
        rows['OBL-' + ident] = clause(ident, date, place, decision, values, sheets, whole)
    q = 'with islands up the cliff factor on coasts to 20%, for karis guran and kethara, give them 10% cliffs'
    cliffs = clause('R96', '2026-09-25', 'Island coasts and the continental coasts of Karas Guran, Kethara and Kal Ushar',
                    'Use 20% cliff coast on islands of every sheet, 10% on the continental coasts of Karas Guran and '
                    'Kethara, and 15% on Kal Ushar. R23-3 supplies the ordinary drops and exclusions. Under R107-7 '
                    'the world islands place cliffs on windward (east) headlands. Titha has a 450 to 650 m southern '
                    'plateau-edge cliff. The 1,100 m rock-strength maximum applies to every sheet.',
                    ['island 20%', 'Karas Guran 10%', 'Kethara 10%', 'Kal Ushar 15%'], sheets, whole, 'R95_R97', q)
    q2 = 'for kal ushar, give it 15%'
    lines = (ROOT / cliffs['source_file']).read_text(encoding='utf8').splitlines()
    idx = next(i for i, v in enumerate(lines) if q2 in v)
    cliffs['author_quote_sources'].append(dict(source_file=cliffs['source_file'], source_line=idx + 1,
                                              column=lines[idx].index(q2) + 1, text=q2))
    rows['OBL-R96'] = cliffs

    districts = read(data_root / (GEO + '.json'))
    d13 = [int(r['district_instance_id'].split('E')[-1]) for r in districts['instances'] if r['class_id'] == 'D13']
    ice_loc = dict(type='cold_district_blocks', path=GEO + '.npz', block_px=districts['block_px'],
                   values=d13, abs_lat_gt=55)
    ice = clause('R33-1', '2026-09-20', 'Cold LP D13 lake districts including LP-E037 and LP-E038',
                 'Count the designated cold blocks of LP-E038 first (v1 E035). Add stable-seeded connected chunks of '
                 'cold LP-E037 (v6 E036) to approach 50% of total cold D13 area as closely as possible. Use absolute '
                 'latitude greater than 55 degrees. The locator covers the eligible denominator, including unselected ground.',
                 ['target closest to 50% of cold lake-district area', 'absolute latitude >55 degrees'],
                 ['lp'], ice_loc, quote='ADQ17 option c accepted, as well as fix on ADQ18 proceed.')
    ice.update(carrier='STAGED_CONTROL', carrier_evidence='The archived v1 LP overlay selects 4 of 9 E037 chunks '
               'and reports 50.67% of the cold area. Production consumption remains unverified.',
               named_artifacts=[GEO + '.json', GEO + '.npz', ICE + 'glacial_overlay_v1.json', ICE + 'lp_glacial.npz'])
    rows[ice['obligation_id']] = ice

    gaz = read(data_root / GAZ)['islands']
    eversummer = [r['id'] for r in gaz if r['group'] == 'Eversummer Islands']
    members = {s: sorted(i for i in eversummer if i.startswith(s.upper() + '-'))
               for s in ('arisca_ulthwain', 'lp')}
    if [len(set(ids)) for ids in members.values()] != [44, 40] or len(eversummer) != 84:
        raise ValueError('Eversummer member list disagrees with R108-3')
    name = clause('R108-3', '2026-10-01', 'Eversummer Islands across LP and Arisca-Ulthwain',
                  'Use the name Eversummer Islands for all 84 recorded group members. The R41 and round-1 '
                  'spelling Eversummser Islands remains a historical alias.',
                  ['44 Arisca-Ulthwain members', '40 LP members'], list(members), names['EVERSUMMER ISLANDS']['locator'],
                  quote='Eversummer is correct')
    name.update(carrier='STAGED_CONTROL', carrier_evidence='Gazetteer v4 records all member IDs. '
                'LP native dry footprints use inventory v3. Production identity consumption remains unverified.',
                members_by_sheet=members, named_artifacts=[GAZ, INV])
    rows[name['obligation_id']] = name
    for field in ('place', 'decision'):
        rows['OBL-R41-3'][field] = rows['OBL-R41-3'][field].replace('Eversummser', 'Eversummer')
    rows['OBL-R41-3'].update(amended_by='R108-3', status_reason='R108-3 corrects the group spelling. The two terrain characters remain current.')
    fain = names['ISLES OF FAIN']['locator']
    farhold = names['FARHOLD ISLANDS']['locator']
    rows['OBL-R44-2']['locator'] = names['LP-ISL-097']['locator']
    rows['OBL-ISLAND-GROUPS-2026-11-25']['locator'] = dict(type='any_of', locators=[farhold, fain])
    world = sorted(r['id'] for r in gaz if r['group'] == 'Farhold Islands' and r['id'].startswith('W-'))
    if world != [f'W-ISL-{n:02d}' for n in range(1, 7)] or len(farhold['islands']) != 15:
        raise ValueError('Farhold identifiers disagree with R44, R45 and the November 25 correction')
    outline = RF1 + 'world_island_outline_20261001_v2_farhold_group/outline.npz'
    rows['OBL-R123-3'].update(sheets=['farhold_group', 'lp'], place='Farhold group, world and LP members',
        locator=farhold, members_by_sheet=dict(lp=[m['id'] for m in farhold['islands']], farhold_group=world),
        carrier_evidence='The floor exemption remains a ruling. The group identity uses the November 25 correction '
        'moving LP-ISL-097 to the Isles of Fain. W-ISL-04 is the southern lobe of W-ISL-03 under R107-1.',
        other_sheet_geography=dict(farhold_group=dict(path=outline, outline_keys=['island_pre', 'island_post'],
                                                     south_lobe_keys=['lobe_pre', 'lobe_post'])),
        named_artifacts=[GAZ, INV, outline])
    rows['OBL-R121-2b']['decision'] = rows['OBL-R121-2b']['decision'].split(' R123-2 governs')[0] + (
        ' R123-2 governs authored lakes inside raised interiors, subject to later specific stages. '
        'R123-3 exempts the Farhold Islands and R124-2 exempts the marked Alturasia basin.')
    lake_candidates = [dict(type='partition_class', path=PARTITION, classes=[2])]
    lake_candidates.extend(names[k]['locator'] for k in ('CARRAND', 'WURAN', 'OSUL', 'SARAL'))
    rows['OBL-R123-2'].update(sheets=[s for s in sheets if s != 'farhold_group'],
        place='Maris lakes 1, 4 and 6 and other authored lakes inside raised mountain interiors',
        locator=dict(type='any_of', locators=lake_candidates),
        carrier_evidence='The LP locator conservatively includes mapped freshwater and the four later approved bed footprints. '
        'Only lakes inside an actually raised interior qualify. Test the R124 extent and exemptions, '
        'including Farhold. Respect the selected named stages and refer a conflicting fit to the author.')
    doc['obligations'] = list(rows.values())
    doc['meta']['last_source_review'] = '2026-11-26'
    write_registry(doc)
    return rows


def carry_over(rows):
    prior_path = PRIOR / 'CARRY_OVER_LP.json'
    doc = read(prior_path)
    prior = {r['obligation_id']: r for r in doc['rows']}
    additions = {
        'OBL-R33-1': ('S5 Lake country operator', 'Verify the designated cold blocks, deterministic connected selection and closest weighted share.'),
        'OBL-R108-3': ('S3 Bindings: boundaries and classes', 'Reconcile all 84 Eversummer IDs and their production names with gazetteer v4.'),
        'OBL-R123-2': ('S5 Lake country operator', 'Identify authored lakes in actually raised interiors; check specific stages and the R12 ring-mean offset.'),
        'OBL-R123-3': ('S5 Mountain operators: type and front side', 'Verify the interior-floor operator exempts all 15 LP Farhold members and the six world identifiers, with W-ISL-04 a lobe.'),
    }
    uncarried = {'STAGED_CONTROL', 'RULING_ONLY', 'NOT_CARRIED', 'DESIGN_PAYLOAD', 'HYDROLOGY_LAYER'}
    eligible = {k for k, r in rows.items() if r['status'] == 'CURRENT' and 'lp' in r['sheets'] and r['carrier'] in uncarried}
    if eligible != set(prior) | set(additions):
        raise ValueError('reconcile current and prior LP inventory: ' + str(eligible ^ (set(prior) | set(additions))))
    entries = []
    for k in sorted(eligible):
        row = rows[k]
        entry = dict(prior.get(k, {}))
        entry.update({f: row[f] for f in ('obligation_id', 'place', 'date', 'carrier', 'source_file', 'source_line')})
        entry.update(has_locator=bool(row['locator']), registry_test=row.get('ruling_test'))
        if k in additions:
            entry['step'], entry['proposed_output_test'] = additions[k]
        entries.append(entry)
    doc.update(registry_sha256=digest(OBL / 'REGISTRY.json'), prior_inventory_sha256=digest(prior_path),
               prior_rows_retained=len(prior), uncarried_lp_rows=len(entries), rows=entries)
    (HERE / 'CARRY_OVER_LP.json').write_text(json.dumps(doc, indent=2, ensure_ascii=False) + '\n', encoding='utf8')
    counts = Counter(e['step'] for e in entries)
    md = ['# LP carry-over inventory, 26 November 2026', '',
          f'The current registry has **{len(entries)} uncarried LP obligations**. All {len(prior)} prior stage assignments '
          'are retained. Four additions cover the cold glacial overlay, Eversummer membership, raised-interior lakes '
          'and the Farhold floor exemption. [Individual assignments and tests](CARRY_OVER_LP.json)', '',
          '| Proposed stage | Rows |', '|---|---:|']
    md += [f'| {s.replace(":", ",")} | {n} |' for s, n in sorted(counts.items())]
    md += ['', 'The 15 unresolved basin corridors, 16 route legs and four named design levels retain their prior controls. '
           '[November 25 routing and lake inventory](../terrain_registry_review_20261125/CARRY_OVER_LP.md)', '']
    (HERE / 'CARRY_OVER_LP.md').write_text('\n'.join(md), encoding='utf8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data_root', type=Path)
    carry_over(repair(parser.parse_args().data_root))
