"""Audit of 24 November, Phase B: add rulings the independent check found missing, and correct inexact quotes.

Run once from ChatGPT/world_model/obligations/. Rewrites REGISTRY.json and REGISTRY.csv, keeping their line endings.
Every added row was read at its source line by the auditing session; quotes are copied from the source file by this
script (so they are character exact) wherever a quote is given as a (file, line range, start, end) cut.
"""
import csv
import io
import json
import os
import re

ROOT = os.path.abspath(os.path.join('..', '..', '..'))
raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
by_id = {r['obligation_id']: r for r in rows}
KEYS = list(rows[0].keys())
WHOLE_LP = dict(type='bbox', yxyx=[0, 0, 7572, 8192])
ALL = ['lp', 'alturasia', 'arisca_ulthwain', 'ela_tarem', 'farhold_group', 'kal_torith', 'kal_ushar', 'karas_guran', 'kethara',
       'maris', 'polnaria', 'sironia']


def lines(path):
    return io.open(os.path.join(ROOT, path), encoding='utf-8').read().split('\n')


def quote(path, first, last, start, end):
    """The author's words between two markers on source lines first..last (1-based), with quote marks and wraps removed."""
    text = ' '.join(re.sub(r'^>\s?', '', x).strip() for x in lines(path)[first - 1:last])
    text = text.replace('*"', '').replace('"*', '')
    a = text.index(start)
    b = text.index(end, a) + len(end)
    return text[a:b]


def add(oid, source_id, date, path, line, sheets, place, decision, values, verbatim, carrier, status='CURRENT', reason='',
        evidence='', locator=None):
    assert oid not in by_id, oid
    assert lines(path)[line - 1].strip(), (path, line)
    r = {k: None for k in KEYS}
    r.update(obligation_id=oid, source_id=source_id, date=date, source_file=path, source_line=line, sheets=sheets, place=place,
             decision=decision, values=values, author_verbatim=verbatim, status=status, status_reason=reason,
             carrier=carrier if status == 'CURRENT' else None, carrier_evidence=evidence, locator=locator)
    if 'cited_in_governing' in r:
        r['cited_in_governing'] = []
    rows.append(r)
    by_id[oid] = r


R100, R117, R121, R127, R139, R151, R25 = ('AUTHOR_RULINGS_2026-09-26_R100.md', 'AUTHOR_RULINGS_2026-10-02_R117.md',
                                           'AUTHOR_RULINGS_2026-10-02_R121.md', 'AUTHOR_RULINGS_2026-10-04_R127.md',
                                           'AUTHOR_RULINGS_2026-10-06_R139.md', 'AUTHOR_RULINGS_2026-10-28_R151.md',
                                           'AUTHOR_RULINGS_2026-09-19_R25.md')
ADDED = 'row added by the 24 November audit; the independent check found the ruling had no row'

add('OBL-R25-4', 'R25-4', '2026-09-19', R25, 29, ALL, 'all drainage channels, all sheets',
    'A drawn channel path gives the general direction only. The carved path follows a natural river or canyon structure with '
    'S-curves and bends, honouring the drawn endpoints, the drawn general course and the authored connections.', [],
    quote(R25, 30, 33, 'should twist more', 'associated curves and bends.'), 'STANDING_RULE', evidence=ADDED, locator=WHOLE_LP)
add('OBL-R100-1', 'R100-1', '2026-09-26', R100, 23, ['ela_tarem'], 'Ela Tarem northern plains canyon systems (R99); every later canyon or plateau system',
    'The two R99 canyon systems on Ela Tarem are accepted. Their outer edges must blend into the surrounding terrain even where '
    'the system is a dramatic regional change. The steep walls inside a canyon or at a caprock scarp are intentional and stay.', [],
    '', 'BASE_UNVERIFIED', evidence=ADDED + '. The source gives the decision in the integrator\'s words, not as a quotation.')
add('OBL-R100-2-general', 'R100-2', '2026-09-26', R100, 39, ALL, 'lone-cluster uplands and rough-country regions, all sheets',
    'Lone-cluster uplands fade gradually into the surrounding plains. Where they meet another cluster or a range they join into '
    'connected uplands. Each described rough area receives one to three interesting feature systems scaled to its size.',
    ['1 to 3 feature systems per rough area'], '', 'STANDING_RULE', evidence=ADDED, locator=WHOLE_LP)
add('OBL-R100-3', 'R100-3', '2026-09-26', R100, 112, ALL, 'islands without their own ruled heights, all sheets',
    'Island plateau contract. An island\'s highest plateau point scales with island size. 3,000 m is the maximum interior plateau '
    'height and the majority of large islands have a 2,000 m maximum plateau. A few seeded high hills or promontories stand above '
    'the plateau and are not new mountains. Plateau interiors together cover 30 to 60% of the island and may be separate blocks. '
    'Cliffs, canyons, buttes and mesas are included. The island mix is 10% busy, 40% medium and 50% low in additional features, '
    'with larger islands preferred for busy character. Authored islands with their own heights keep them.',
    ['3,000 m maximum plateau', '2,000 m maximum for the majority of large islands', '30 to 60% plateau cover', '10/40/50 busy/medium/low'],
    '', 'STANDING_RULE', evidence=ADDED + '. R104-7 later leaves a seeded 20 to 25% of eligible islands at lower detail and lower relief.',
    locator=WHOLE_LP)
add('OBL-R100-4', 'R100-4', '2026-09-26', R100, 152, ALL, 'every drawn pass, all sheets',
    'Passes have terrain detail and stay large and passable: a broad saddle with connected approaches. The authored route width, '
    'the crest elevation and the R15-8 passability limits are preserved, and at least one continuous usable route must be proven '
    'to survive the detail. R117-7 later makes passes raised high plains.', [],
    'Passes must have terrain detail while remaining large and passable.', 'STANDING_RULE', evidence=ADDED, locator=WHOLE_LP)
add('OBL-R117-9', 'R117-9', '2026-10-02', R117, 140, ALL, 'every closed mountain basin over 1,000 km2, all sheets',
    'Every closed mountain basin over 1,000 km2 gets an outlet valley graded through the range toward a plain or the shore. At most '
    'one large basin per continent may stay endorheic, with inflow and outflow balanced so that no excessive salt lake forms. The '
    'author routed the basins one by one in R127, R128 and R130; specific acceptances such as R104-4 survive this rule (author, 24 November).',
    ['1,000 km2', 'at most 1 endorheic basin per continent'],
    quote(R117, 142, 144, 'ADQ-109 as built', 'excessive salt lakes.'), 'STANDING_RULE', evidence=ADDED, locator=WHOLE_LP)
add('OBL-R121-1', 'R121-1', '2026-10-02', R121, 5, ALL, 'which sheets carry fjord districts',
    'Fjord districts exist on LP, Arisca-Ulthwain, Kal Torith, Ela Tarem, Maris, Sironia and Kethara. Polnaria, Kal Ushar, '
    'Karas Guran and Alturasia have none.', [],
    quote(R121, 7, 8, 'ADQ 191 confirm scope', 'Altrueasia have none.'), 'STANDING_RULE', evidence=ADDED,
    locator=None)
add('OBL-R121-2a', 'R121-2', '2026-10-02', R121, 35, ALL, 'range fronts, all sheets',
    'Range fronts get a modest foothill apron where a range meets the plain.', [],
    quote(R121, 31, 31, 'ADQ 137 a', 'ADQ 137 a'), None, status='UNCLEAR',
    reason='Two general answers of the author to the same question (ADQ-137) differ. 2 October: option (a), a foothill apron on '
           'range fronts. 23 November, when the advisory session re-asked the question as if it were open: fronts by mountain '
           'type, collision, Andean and alpine sharp, eroded, upland and volcanic graded. Put to the author; not resolved by the '
           'registry. ' + ADDED)
add('OBL-R121-2b', 'R121-2', '2026-10-02', R121, 37, ALL, 'valleys and basins inside mountains, all sheets',
    'Mountain interiors are raised. Valleys and basins inside mountains are raised plains with some hill character, with floors no '
    'lower than about 1,000 to 1,500 m, and in the larger, higher ranges no lower than about 2,500 to 3,500 m. It is a minimum, not '
    'a flattening. Exit valleys descend continuously to the foothills. Exempt: the Riftlands, the Sil craters, the fjord districts '
    'and authored water levels. A conflict with an authored lake level comes back to the author with a plate.',
    ['floors not below 1,000 to 1,500 m', 'not below 2,500 to 3,500 m in larger, higher ranges'],
    quote(R121, 31, 33, 'also the interior of mountains', '2500-3500m.'), 'STANDING_RULE', evidence=ADDED, locator=WHOLE_LP)
add('OBL-R121-3', 'R121-3', '2026-10-02', R121, 56, ALL, 'small plateaus under the seam rule, all sheets',
    'Plateau-core guard: the seam ramp may take at most about 40% of a plateau\'s local width; the rest of that edge stays sharp '
    'within the R106-2 limit of 15%.', ['40% of local width'],
    quote(R121, 58, 58, 'ADQ138 a', 'ADQ138 a'), None, status='UNCLEAR',
    reason='Two general answers of the author to the same question (ADQ-138) differ. 2 October: option (a), a plateau-core guard. '
           '23 November, when the advisory session re-asked the question as if it were open: let small plateaus dissect, no core '
           'guard. Put to the author; not resolved by the registry. ' + ADDED)
add('OBL-R127-1-Polnaria', 'R127-1', '2026-10-04', R127, 73, ['polnaria'], 'Polnaria basins',
    'Basin routing on Polnaria is likely moot: it is the south polar continent with an ice cap. No outlet work is prescribed.', [],
    quote(R127, 73, 73, 'Polnaria', 'ice cap.'), 'STANDING_RULE', evidence=ADDED)
add('OBL-R139-1-1', 'R139-1.1', '2026-10-06', R139, 13, ['lp'], 'LP, falls site and the four-lake raise',
    'The R138 schematic is accepted: the falls site at the registered yellow box, the total drop of about 400 m to sea level, the '
    'four-lake raise extent (the rasterized red-circle interior) and both measured deltas, Carrand +415.5 m and Saral +212.6 m, to '
    'the floor of at least 500 m.', ['about 400 m drop', 'Carrand +415.5 m', 'Saral +212.6 m', 'floor at least 500 m'],
    quote(R139, 8, 8, 'schematic accepted.', 'schematic accepted.'), 'STAGED_CONTROL',
    evidence=ADDED + '. Raise mask: Review/overlays and ai output/S13_compositions/r138_raise_mask_native.npy. No current code loads it.',
    locator=by_id['OBL-R138-1-4']['locator'])
add('OBL-R151-height-tolerance', 'R151 (29 October clarification)', '2026-10-29', R151, 51, ['lp'], 'LP mountains above 2,000 m',
    'A summit height within 100 m of its datum is acceptable on mountains above 2,000 m. A shoulder is not a defect unless it makes '
    'an artificial-looking structure or impedes prescribed geography or hydrology.', ['under 100 m on mountains over 2,000 m'],
    quote(R151, 51, 51, 'The heights are within', 'geography or hydrogy.'), 'STANDING_RULE',
    evidence=ADDED + '. Kept as a standing rule when the late-October rebuild was rejected (author answers, 23 November, U2).',
    locator=WHOLE_LP)
add('OBL-R151-core-dominance', 'R151', '2026-10-28', R151, 17, ['lp'], 'LP lone mountains with a high shoulder',
    'The original authored lone core is the priority where an apparently high shoulder has no independent source massif. A high '
    'local ceiling at a footprint edge is not an instruction to build a new summit there. Independently evidenced massifs and the '
    'planetary cap are preserved.', [],
    quote(R151, 15, 15, 'Keep original cores dominant', 'Keep original cores dominant'), None, status='UNCLEAR',
    reason='Stated during the late-October LP rebuild, which the author rejected whole on 23 November. It reads as a rule about '
           'terrain and not about that surface, but it was not among the four rules shown to the author as kept. Put to the '
           'author. ' + ADDED)

# Quotes corrected to the source, character for character.
by_id['OBL-R127-1-Palantine']['author_verbatim'] = quote(R127, 63, 65, 'exempt candidates agreed.', 'P9 drains east to the shore.')
by_id['OBL-R127-1-Palantine']['decision'] = (
    'Palantine\'s five Riftlands basins are agreed exempt from the routing requirement. Routes as the author gave them: P6 east to '
    'the shore; P11 north and east to the lake; P2 endorheic (the kept closed basin); P4 north to the Carrand; P7 south and east to '
    'the bay; P14 north-east to the shore; P12 east to the shore; P1 east into the lake; P9 east to the shore.')
R89 = 'AUTHOR_RULINGS_2026-09-24_R89.md'
src89 = ' '.join(re.sub(r'^>\s?', '', x).strip() for x in lines(R89))
for oid, old in (('OBL-R89-1', by_id['OBL-R89-1']['author_verbatim']), ('OBL-R89-1c', by_id['OBL-R89-1c']['author_verbatim'])):
    i = src89.lower().find(old.lower())
    if i >= 0:
        fixed = src89[i:i + len(old)]
        if oid == 'OBL-R89-1' and src89[i - 7:i] == 'ADQ-91 ':
            fixed = 'ADQ-91 ' + fixed
        by_id[oid]['author_verbatim'] = fixed
v = by_id['OBL-R114-6']['author_verbatim']
by_id['OBL-R114-6']['author_verbatim'] = v.replace('fixing is accepted. ... Fix larens', 'fixing is accepted ... Fix larens')
note = by_id['OBL-R31-A2-1'].get('status_reason') or ''
by_id['OBL-R31-A2-1']['status_reason'] = (note + ' Audit, 24 November: the quotation held in this row supports a different clause of '
                                          'the same addendum (Karas Guran E20) than the decision the row states; read the source.').strip()
note = by_id['OBL-R31-A1-1'].get('status_reason') or ''
by_id['OBL-R31-A1-1']['status_reason'] = (note + ' Audit, 24 November: a later addendum in the same file (round 3) moves the rift '
                                          'designation of the triangle to Karas Guran; the shape stands, the "rift system" wording does not.').strip()

for r in rows:
    for k in ('decision', 'place', 'status_reason', 'carrier_evidence', 'author_verbatim'):
        assert chr(0x2014) not in (r.get(k) or ''), (r['obligation_id'], k)
doc['meta']['audit_2026_11_24'] = ('14 rows added and 7 corrected after an independent check of six ruling files and a 40-row sample. '
                                   'Of 84 geography decisions in the files checked, 16 had no row and 7 were recorded in part. '
                                   'The registry is known to be incomplete for sheet-wide rules.')
out = json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', EOL) + (EOL if raw.endswith(('\n', '\r\n')) else '')
io.open('REGISTRY.json', 'w', encoding='utf-8', newline='').write(out)
craw = io.open('REGISTRY.csv', encoding='utf-8', newline='').read()
buf = io.StringIO()
w = csv.writer(buf, lineterminator='\r\n' if '\r\n' in craw else '\n')
w.writerow(['obligation_id', 'source_id', 'date', 'sheets', 'place', 'decision', 'values', 'status', 'status_reason',
            'carrier', 'carrier_evidence', 'has_locator', 'source_file', 'source_line'])
for o in rows:
    w.writerow([o['obligation_id'], o['source_id'], o['date'], ' '.join(o['sheets']), o['place'], o['decision'],
                '; '.join(map(str, o['values'])), o['status'], o['status_reason'], o['carrier'], o['carrier_evidence'],
                bool(o['locator']), o['source_file'], o['source_line']])
io.open('REGISTRY.csv', 'w', encoding='utf-8', newline='').write(buf.getvalue())
import collections
cur = [r for r in rows if r['status'] == 'CURRENT']
print(len(rows), len(cur), collections.Counter(r['carrier'] for r in cur if 'lp' in r['sheets']))
for oid in ('OBL-R25-4', 'OBL-R117-9', 'OBL-R121-2b', 'OBL-R121-1', 'OBL-R127-1-Polnaria', 'OBL-R151-height-tolerance', 'OBL-R89-1', 'OBL-R89-1c'):
    print(oid, '|', by_id[oid]['author_verbatim'][:230])
