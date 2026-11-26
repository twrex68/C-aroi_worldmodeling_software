"""Record the author's picture of 25 November naming the ranges. Run once from obligations/."""
import csv
import io
import json

VERB = 'these are the range names'
PIC = 'records/author_picture_20261125_range_names.png'
REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
RASTER = 'v3_new_world/modeling/intermediates/rf1/ranges_20260918_v3/lp_ranges.npz'
BIND = [(1, 'Num Anasia', 'Shieldwall Mountains', 'rows 1886 to 3512, columns 1614 to 2849'),
        (2, 'Num Ri', 'Ristvan Mountains', 'rows 2108 to 3145, columns 4665 to 6045'),
        (3, 'Kav Oritha', 'Dragontail Mountains', 'rows 2570 to 4185, columns 2173 to 3027'),
        (4, 'Kav Alar', 'Breakmounts', 'rows 2830 to 3843, columns 3833 to 4754'),
        (5, 'Num Ista', 'Southern Breakmounts', 'rows 3779 to 5153, columns 3179 to 3771'),
        (6, 'Kav Lasi', 'Mask Mountains', 'rows 5320 to 6009, columns 3497 to 3957')]
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
table = ''.join('| LP-R%02d | %s | %s | %s |\n' % b for b in BIND)
section = ('''

## Range names, picture of 25 November

The author answered the binding question with a labelled picture, kept at `%s`.

**Author, verbatim (names):** "%s"

**Reading.** The picture labels each range on the world map. Compared with the range raster of the LP sheet (`%s`), the six large ranges match by position and shape:

| Range | High Cëaran name | Common name | Extent on the native grid |
|---|---|---|---|
%s
The candidate of answer 2 is confirmed. LP-R03 is the Kav Oritha, LP-R04 the Kav Alar and LP-R05 the Num Ista. Region LP-8 lies on the western, collision-front side of the Kav Alar and the Num Ista, on the risen sea floor plain. LP-R05 is also LP-E008, the range raised where Lishan goes under Palantine (R35), which agrees.

**Held.** The picture also labels three ranges of the southern land, which are not on the LP sheet: the Kav Ziem (Ice Mountains, already bound to AU-R03), the Num Granshi (Endless Mountains) and a range read as "Kav Casla" (Mistral Mountains). The last two are not bound to range numbers here. The small lettering was read from a reduced picture: "Kav Lasi" and "Kav Casla" are new to the records and their spelling is held until the author confirms it. The Shieldwall and the Endless Mountains are written here in their canon spelling, Num Anasia and Num Granshi.
''' % (PIC, VERB, RASTER, table)).replace('\n', nl)
assert 'Range names, picture of 25 November' not in s
io.open(REC, 'w', encoding='utf-8', newline='').write(s.rstrip('\r\n') + section)
L = next(i for i, x in enumerate(io.open(REC, encoding='utf-8').read().split('\n'), 1) if x.startswith('**Author, verbatim (names):**'))
SRC = 'ChatGPT/world_model/obligations/' + REC

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
by = {r['obligation_id']: r for r in rows}
assert 'OBL-RANGE-NAMES-2026-11-25' not in by
new = {k: None for k in rows[0].keys()}
new.update(obligation_id='OBL-RANGE-NAMES-2026-11-25', source_id='author picture of range names (25 November)', date='2026-11-25',
           source_file=SRC, source_line=L, sheets=['lp'], place='the six large ranges of the LP sheet',
           decision='The ranges carry these names: ' + '; '.join('LP-R%02d is the %s (%s)' % b[:3] for b in BIND) +
                    '. Bound by position and shape from the labelled picture of the author against the range raster.',
           values=['LP-R%02d = %s' % b[:2] for b in BIND], author_verbatim=VERB, status='CURRENT',
           status_reason='Author picture (' + PIC + '). The spelling of "Kav Lasi" was read from small lettering and is held until '
                         'confirmed; the ranges of the southern land in the picture are not bound here.',
           amended_by=None, carrier='STANDING_RULE', carrier_evidence='',
           locator=dict(type='npz_label', path=RASTER, key='range_id', values=[1, 2, 3, 4, 5, 6]),
           named_artifacts=[], cited_in_governing=[])
rows.append(new)
f = by['OBL-FRONT-SEAFLOOR-2026-11-25']
a = ('Candidate binding, to confirm: LP-R05 and LP-R04 are the Kav Alar and the Num Ista, LP-R03 is the Kav Oritha, and LP-8 is '
     'the collision-front side of LP-R05 and LP-R04.')
assert f['decision'].count(a) == 1
f['decision'] = f['decision'].replace(a, 'Binding, confirmed by the labelled picture of 25 November (OBL-RANGE-NAMES-2026-11-25): '
                                         'LP-R04 is the Kav Alar, LP-R05 the Num Ista and LP-R03 the Kav Oritha; LP-8 is on the '
                                         'collision-front side of LP-R04 and LP-R05.')
f['status_reason'] = 'The rule is the author\'s. The range binding was confirmed by the labelled picture of 25 November.'
io.open('REGISTRY.json', 'w', encoding='utf-8', newline='').write(json.dumps(doc, indent=1, ensure_ascii=False).replace('\n', EOL) + EOL)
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
print(len(rows), sum(1 for x in rows if x['status'] == 'CURRENT'), L)
