"""Registry of authored obligations by place, version 1 (23 November 2026). Proposal, read-only build.

Input: the 314 geography decisions extracted in the full-history audit, plus the author's answers of
23 November. Output: REGISTRY.json / REGISTRY.csv / REGISTRY.md beside this script.

Usage: python build_registry.py <project root>
"""
import collections
import csv
import json
import os
import re
import sys

ROOT = sys.argv[1]
HERE = os.path.dirname(os.path.abspath(__file__))
MERGED = os.path.join(ROOT, 'ChatGPT', 'terrain_progress_audit_20261123', 'full_history', 'MERGED.json')
BASE_CUTOFF = '2026-10-01'  # every sheet's geography base was built on or before this date

# ---- curated dispositions (each is a reading by the auditor; the source rulings are cited per row) ----
SUPERSEDED = {
    'R11-3': 'R12-1', 'R15-6': 'R16-2', 'R31-A2-3': 'R31-A4-3', 'R74-4': 'R77-1',
    'R77-1': 'R138-1.1 (the yellow box; auditor reading, R138 does not name R77)', 'R87-3': 'R89-1',
    'R128-2': 'R130-1', 'R130-2': 'R133-1', 'R132-1': 'R133-1',
    'R137-1.1': 'R138-1.1 (falls site moved to the yellow box; the channel identity stands)',
    'R100-2-LP-3': 'R103-1', 'saral-width-depth-direction-v1': 'saral-width-depth-direction-v2',
    'saral-width-depth-direction-v2': 'saral-width-depth-direction-v3',
    'saral-main-sections-approval-v1': 'saral-width-amendment-approval-v1 (widths and depths)',
    'carrand-break-island-direction-v1': 'carrand-break-islands-approval-v1',
    'saral-bank-variation-approval-v1': 'saral_bank_variation_approval_v2',
}
WITHDRAWN_WITH_REBUILD = {'R151-14', 'R151-17', 'R151-18', 'AUTHOR_DECISION_QUEUE-lone225-exception'}
PILOT_ONLY = {'D-57': 'author, 23 November: pilot only', 'D-75': 'authored for the Corprey pilot crossing'}
DUPLICATE = {'LEP-1109-target-map-palan-sea': 'AUTHOR_DECISION_QUEUE-2026-11-09-target-map',
             'LP_CANDIDATE_FIRST_HANDOFF-2026-11-09-target-map-palan-sea': 'AUTHOR_DECISION_QUEUE-2026-11-09-target-map'}
CLOSED_TODAY = {'ADQ-7': 'closed 23 November (answered by R45, R107, R111, R112, R115, R116)'}
NOT_CEAROI = re.compile(r'reference|footprint|Nebraska|Kansas|Georgia|C[oó]rdoba|Guadalete|Uruguay|fine pilot|pilot cut|'
                        r'analytical cut|source window|A1 reference', re.I)
NOT_BASE = {  # dated on or before the cutoff but known absent from the 1 October geography base
    'R89-1': 'front direction is not on the class raster; the November join pilot built a front on the east face of LP-E008, '
             'which the author confirmed on 23 November is the hinterland side',
    'R116-4': 'the class raster still seals both fjords (evidence/mb22: zero fjord cells reach the ocean)',
}
SHEETS = [('Polnaria', 'polnaria'), ('Kethara', 'kethara'), ('Karas Guran', 'karas_guran'), ('Kal Torith', 'kal_torith'),
          ('Kal Ushar', 'kal_ushar'), ('Ela Tar', 'ela_tarem'), ('Altur', 'alturasia'), ('Altru', 'alturasia'),
          ('Sironia', 'sironia'), ('Maris', 'maris'), ('Arisca', 'arisca_ulthwain'), ('Ulthwain', 'arisca_ulthwain'),
          ('Titha', 'farhold_group'), ('Farhold', 'farhold_group'), ('W-ISL', 'farhold_group'), ('Mon Alar', 'farhold_group'),
          ('Minith', 'world'), ('Sea Wall', 'world'), ('Northern Sill', 'world'), ('trench', 'world'), ('B3', 'world'),
          ('B10', 'world'), ('B5', 'world'), ('B7', 'world'), ('polar', 'world'), ('ridge', 'world'),
          ('LP', 'lp'), ('Lishan', 'lp'), ('Palantine', 'lp'), ('Carrand', 'lp'), ('Saral', 'lp'), ('Riftlands', 'lp'),
          ('Wuran', 'lp'), ('Osul', 'lp'), ('Corprey', 'lp'), ('Libera', 'lp'), ('Kunis', 'lp'), ('Palan', 'lp')]

RF1 = 'v3_new_world/modeling/intermediates/rf1/'
PART = RF1 + 'partition_20260924_v17d_lp/lp_partition.npz'
FD = dict(type='npz_mask', path=RF1 + 'fjord_districts_20261002_v1/fjord_districts.npz', key='lp',
          note="the author's red outline, rasterized (R122-1)")
RAISE = dict(type='npy_crop', path='Review/overlays and ai output/S13_compositions/r138_raise_mask_native.npy',
             origin_yx=[1150, 2088], note="the author's red circle, rasterized (R138-1.4)")
LAKE1 = dict(type='partition_lake', path=PART, lake_ids=[1], note='Carrand, Wuran and Osul are one connected body on the class raster')
LAKE3 = dict(type='partition_lake', path=PART, lake_ids=[3], note='Lake Saral')
LAKES = dict(type='partition_lake', path=PART, lake_ids=[1, 3], note='the four-lake system')
FALLS = dict(type='bbox', yxyx=[1543, 4585, 1597, 4626], note='the yellow box (R138-1.1)')
FJORD_CLS = dict(type='partition_class', path=PART, classes=[1], note='drawn fjord water')
RIFT = dict(type='partition_class', path=PART, classes=[10], note='Riftlands class')
LOCATORS = {  # LP rows with a machine locator today
    'R138-1.1': FALLS, 'R138-1.2': FALLS, 'R139-1.2': FALLS, 'R139-1.3': FALLS,
    'carrand-falls-geography-approval-v1': FALLS, 'carrand-falls-fronts-approval-v1': FALLS,
    'carrand-break-islands-approval-v1': FALLS,
    'R138-1.4': RAISE, 'carrand-middle-elevation-approval-v1': LAKES, 'carrand-named-lake-beds-approval-v1': LAKES,
    'carrand-osul-shore-approval-v1': LAKE1, 'carrand-intermediate-basins-approval-v1': LAKE1,
    'carrand-channel-bed-selection-v1': LAKE1, 'carrand-broad-flow-approval-v1': LAKE1,
    'R15-2': LAKE1, 'R11-1': LAKE1, 'R12-3': RAISE, 'R94-1': FD, 'R103-1': FD,
    'R121-6': FD, 'R122-1': FD, 'R125-1': FD, 'R135-2': FD, 'R136-1.1': FD, 'R137-2': FD, 'R142-1.2': FD,
    'R31-A3-1': FD, 'R13-1': FJORD_CLS, 'R116-4': FJORD_CLS, 'R117-6': FJORD_CLS,
    'R135-3': dict(type='bboxes', yxyx_list=[[926, 1765, 980, 1813], [260, 6337, 366, 6433]], note='clear-sea boxes A and B'),
    'R35-1': RIFT, 'R78-2': RIFT, 'R80-1': RIFT, 'R80-2': RIFT, 'R80-3': RIFT, 'R27-2': RIFT, 'R16-2': RIFT,
    'D-57': dict(type='bbox', yxyx=[4048, 3734, 4113, 3764], note='the attempt 26 pilot window'),
}
sys.path.insert(0, HERE)
from locators_round2 import LOCATORS2, NOT_LP  # noqa: E402

LOCATORS.update(LOCATORS2)
from verification_lp import V as VERDICTS  # noqa: E402
EVIDENCE = {  # auditor's fresh tests on the 1 October LP base
    'carrand-middle-elevation-approval-v1': 'base has Carrand system at 84.5 m and Saral at 287.4 m; ruled 645 / 605 / 550 / 1,045 m',
    'R138-1.4': 'raise mask staged, not applied; it covers 90% of the lake-rich lowland class and 52% of the lowland class',
    'R138-1.1': 'base has land to 1,923 m beside open ocean inside the box; no falls, strip not removed',
    'R122-1': 'LP district is 8.04 M km2 on the instance map; the fjord class holds 3.05 M km2 of it',
    'R125-1': '3.43 M km2 classed as plain lies inside the district; not raised to fjord upland',
    'R116-4': 'both fjords still sealed on the class raster',
}


def sheet_of(text):
    hits = []
    for key, s in SHEETS:
        if key in text and s not in hits:
            hits.append(s)
    return hits or ['unassigned']


def main():
    rows = [r for r in json.load(open(MERGED, encoding='utf-8'))['rows'] if r['kind'] == 'geography']
    out = []
    for r in rows:
        rid = str(r['id'])
        date = str(r.get('date') or '')
        text = ' '.join(str(r.get(k) or '') for k in ('place', 'decision'))
        artifacts = [str(a) for a in (r.get('artifacts') or [])]
        if rid in DUPLICATE:
            status, why = 'DUPLICATE', 'same decision as ' + DUPLICATE[rid]
        elif rid in WITHDRAWN_WITH_REBUILD:
            status, why = 'WITHDRAWN', 'went with the late-October LP rebuild (author, 23 November: whole rebuild rejected)'
        elif rid in SUPERSEDED:
            status, why = 'SUPERSEDED', 'replaced by ' + SUPERSEDED[rid]
        elif rid in PILOT_ONLY:
            status, why = 'PILOT_ONLY', PILOT_ONLY[rid]
        elif rid in CLOSED_TODAY:
            status, why = 'CLOSED_QUESTION', CLOSED_TODAY[rid]
        elif rid.startswith('ADLOG-OPEN') or (rid.startswith('ADQ-') and r.get('open_question')):
            status, why = 'OPEN_QUESTION', 'not a decision yet: ' + str(r.get('open_question'))[:160]
        elif r['batch'].startswith('B11') and NOT_CEAROI.search(text) and 'target map' not in text.lower():
            status, why = 'NOT_WORLD_GEOGRAPHY', 'Earth reference source or pilot extent, not a feature of the world'
        else:
            status, why = 'CURRENT', None
        carrier = evidence = None
        if status == 'CURRENT':
            if rid in NOT_BASE:
                carrier, evidence = 'NOT_CARRIED', NOT_BASE[rid]
            elif rid.startswith(('carrand', 'saral')):
                carrier = 'DESIGN_PAYLOAD'
            elif date and date <= BASE_CUTOFF:
                carrier = 'BASE_UNVERIFIED'
            elif '2026-10-02' <= date <= '2026-10-08':
                staged = any(k in ' '.join(artifacts) for k in ('control_', 'fjord_districts', 'raise_mask', 'basin_routing', '-b1'))
                carrier = 'STAGED_CONTROL' if staged or rid in LOCATORS else 'RULING_ONLY'
            elif date >= '2026-11-13':
                carrier = 'CURRENT_TRACK'
            else:
                carrier = 'RULING_ONLY'
            evidence = EVIDENCE.get(rid, evidence)
            if rid in EVIDENCE and carrier == 'BASE_UNVERIFIED':
                carrier = 'NOT_CARRIED'
        if status == 'CURRENT' and rid in VERDICTS:
            verdict, note = VERDICTS[rid]
            if verdict in ('OPEN_QUESTION', 'NOT_AN_OBLIGATION', 'RELEASE_CHECKLIST', 'UNCLEAR'):
                status, why, carrier, evidence = verdict, note, None, None
            else:
                carrier, evidence = verdict, note
        if rid == 'R89-1':
            carrier = 'STAGED_CONTROL'
            evidence = ('rf1/range_types_ruled_20260925_v4 lists LP-R04 and LP-R05 with front bearing 270 (west). The November join pilot did not load it '
                        'and built a front on the east face of LP-E008, which the author confirmed on 23 November is the hinterland')
        amended = r.get('superseded_by_stated') if status == 'CURRENT' else None
        out.append(dict(
            obligation_id='OBL-' + re.sub(r'[^A-Za-z0-9]+', '-', rid).strip('-'),
            source_id=rid, date=date, source_file=r.get('source_file'), source_line=r.get('source_line'),
            sheets=[x for x in sheet_of(text) if not (x == 'lp' and rid in NOT_LP)] or ['unassigned'], place=r.get('place'), decision=r.get('decision'), values=r.get('values') or [],
            author_verbatim=r.get('author_verbatim'), status=status, status_reason=why, amended_by=amended,
            carrier=carrier, carrier_evidence=evidence, locator=LOCATORS.get(rid),
            named_artifacts=artifacts, cited_in_governing=r.get('cited_in_governing') or []))
    out.sort(key=lambda o: (o['sheets'][0], o['date'], o['source_id']))
    meta = dict(
        schema='authored-obligations-registry-v1', built='2026-11-23', binding_authority=False,
        base_rule="Author, 23 November: the 1 October sheet candidates are the base for geography only "
                  "(coasts, ranges, lakes, channels, classes). Heights and relief are rebuilt. Authored numbers remain controls.",
        carrier_meanings=dict(
            BASE_UNVERIFIED='dated on or before 1 October; expected in the geography base; no cell-level check yet',
            NOT_CARRIED='tested on the 1 October base and absent',
            STAGED_CONTROL='a control or mask file exists; no current code loads it',
            DESIGN_PAYLOAD='an approved design file exists; no terrain carries it',
            RULING_ONLY='exists only as text in a ruling or record',
            CURRENT_TRACK='made inside the November LP work',
            VERIFIED_IN_BASE='tested on the 1 October class rasters and present',
            VERIFIED_PARTLY='the class or feature is present; one stated aspect is absent or untested',
            STANDING_RULE='a rule on rebuilt heights, not a place on the base; belongs on the standing-rules list',
            HYDROLOGY_LAYER='exists only in the September hydrology on the old geography'),
        counts=dict(status=collections.Counter(o['status'] for o in out),
                    carrier=collections.Counter(o['carrier'] for o in out if o['carrier']),
                    with_machine_locator=sum(1 for o in out if o['locator']),
                    current_by_sheet=collections.Counter(s for o in out if o['status'] == 'CURRENT' for s in o['sheets'])))
    json.dump(dict(meta=meta, obligations=out), open(os.path.join(HERE, 'REGISTRY.json'), 'w', encoding='utf-8'),
              indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, 'REGISTRY.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['obligation_id', 'source_id', 'date', 'sheets', 'place', 'decision', 'values', 'status', 'status_reason',
                    'carrier', 'carrier_evidence', 'has_locator', 'source_file', 'source_line'])
        for o in out:
            w.writerow([o['obligation_id'], o['source_id'], o['date'], ' '.join(o['sheets']), o['place'], o['decision'],
                        '; '.join(map(str, o['values'])), o['status'], o['status_reason'], o['carrier'], o['carrier_evidence'],
                        bool(o['locator']), o['source_file'], o['source_line']])
    print(json.dumps(meta['counts'], indent=1, default=dict))


if __name__ == '__main__':
    main()
