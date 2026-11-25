"""Phase C: the LP carry-over list. One line per current LP row that no input carries. Read-only on the registry."""
import collections
import io
import json
import os
import re
import sys

OBL = sys.argv[1]
rows = json.load(open(os.path.join(OBL, 'REGISTRY.json'), encoding='utf-8'))['obligations']
UNCARRIED = ('STAGED_CONTROL', 'DESIGN_PAYLOAD', 'RULING_ONLY', 'NOT_CARRIED', 'HYDROLOGY_LAYER')
lp = [r for r in rows if r['status'] == 'CURRENT' and 'lp' in r['sheets'] and r['carrier'] in UNCARRIED]

STEPS = [
    ('S5 Lake country operator', r'carrand|saral|R138|R139|R12-3',
     'Controls of the lake-country operator: four surfaces, plain rule, raise mask, connector, falls, beds',
     'Lake surfaces within 3%; plain at surface plus 35 m; falls drop about 400 m in five steps inside the box; no retaining strip'),
    ('S6 Fjord district operator', r'R94-1|R103-1|R121-6|R122-1|R125-1|R135|R137-2|R142|R121-4',
     'Fjord district mask and drawn strokes (control_LPF-b1) as inputs of the D15 operator; R94 upland profile',
     'Upland profile by position along the district; every drawn stroke reaches the coast; district extent equals the mask'),
    ('S6 Marine and final shore', r'R13-1|R116-4|R117-6|R15-3|R42-1|lpcr18-10|target-map|R114-6',
     'Province registry and authored marine controls: R13 mouths and 170 m sill, Minith throat, sea boundaries, seam coast',
     'Both R13 fjords connect to the ocean; sill at 170 m; Minith throat section; sea polygons after final shore'),
    ('S3 Bindings: rough-country regions', r'R100-2-LP|R101-1-LP|R103-2|R103-3|R101-3a',
     'Region label raster bound in class dispatch; each region names its form and tilt',
     'Each region label resolves to its ruled kind; mid-mountain islands carry rough interiors'),
    ('S5 Mountain operators: type and front side', r'R89-1|R90-4a|R43-1|west-front|R22-2|R22-3|R17-1|no-enclosed-basin|R41-2|R42-2',
     'Range type and front azimuth per range from the ruled table; lone tiers; volcanic register',
     'Steep side on the ruled azimuth for each range; no enclosed basin at the marked points; tier caps'),
    ('S4 Drainage routing controls', r'R127|R128|R97|R80-|R104-4|R117-9',
     'Basin routing ledger as a control of the drainage constructor; closed valleys kept as ruled; super river by hydrology',
     'Each routed basin reaches its named receiver; P2 closed; one super river by mouth discharge'),
    ('S3 Bindings: boundaries and classes', r'R126-1|TCS-4|lpcr18-6',
     'Continent split line and fjord category definitions in the binding table',
     'Split line equals the author\'s line; each D15 instance carries E1, E2 or E3'),
]


def step(r):
    for name, pat, how, test in STEPS:
        if re.search(pat, r['obligation_id']):
            return name, how, test
    return 'UNPLACED: put to the author', '', ''


out, by = [], collections.defaultdict(list)
for r in lp:
    s, how, test = step(r)
    e = dict(obligation_id=r['obligation_id'], date=r['date'], place=r['place'], carrier=r['carrier'], decision=r['decision'],
             has_locator=bool(r['locator']), step=s, enters_through=how, ruling_test=test, source='%s:%s' % (r['source_file'], r['source_line']))
    out.append(e)
    by[s].append(e)
here = os.path.dirname(os.path.abspath(__file__))
json.dump(out, open(os.path.join(here, '..', 'CARRY_OVER_LP.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
md = ['# LP carry-over list, 24 November 2026', '',
      'Every current ruling on the Lishan and Palantine sheet that no input of the current track carries: %d rows. '
      'Generated from the registry by `checks/carry_over_lp.py`. The step assignment is the auditing session\'s proposal; '
      'the integrator confirms or moves each line, and rows that cannot be placed go to the author.' % len(out), '',
      '| Step | Rows | Enters through | Ruling test on the output |', '|---|---:|---|---|']
for name, pat, how, test in STEPS:
    md.append('| %s | %d | %s | %s |' % (name, len(by[name]), how, test))
if by['UNPLACED: put to the author']:
    md.append('| Unplaced | %d | | |' % len(by['UNPLACED: put to the author']))
md.append('')
for s in [x[0] for x in STEPS] + ['UNPLACED: put to the author']:
    if not by[s]:
        continue
    md += ['## %s' % s, '', '| Row | Date | Carrier | Place | Decision |', '|---|---|---|---|---|']
    for e in sorted(by[s], key=lambda e: (e['date'], e['obligation_id'])):
        d = e['decision'].replace('|', '/').replace('\n', ' ')
        md.append('| %s%s | %s | %s | %s | %s |' % (e['obligation_id'], '' if e['has_locator'] else ' (no locator)', e['date'], e['carrier'],
                                                e['place'].replace('|', '/')[:60], d[:230] + ('...' if len(d) > 230 else '')))
    md.append('')
text = '\n'.join(md)
assert chr(0x2014) not in text
io.open(os.path.join(here, '..', 'CARRY_OVER_LP.md'), 'w', encoding='utf-8', newline='\n').write(text)
print(len(out), {k: len(v) for k, v in by.items()})
