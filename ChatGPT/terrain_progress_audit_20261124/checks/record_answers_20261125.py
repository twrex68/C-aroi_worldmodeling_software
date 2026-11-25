"""Record the author's answers of 25 November on range aprons and small plateaus. Run once from obligations/."""
import csv
import io
import json

REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
assert 'Answers of 25 November' not in s
section = '''

## Answers of 25 November to the conflicts the audit surfaced

The audit of 24 November found that two questions put to the author on 23 November as open had been answered on 2 October (R121-2, R121-3), with different answers. Both pairs were put back.

**Author, verbatim:** "1. ranges get modest apron. 2. split 604% dissected the rest guarded. 3. provide context here, what is being asked"

### Range fronts

**Reading.** Ranges get a modest foothill apron where they meet the plain, as ruled on 2 October (R121-2). The answer of 23 November stands beside it for the front itself: collision, Andean and alpine fronts sharp; eroded, upland and volcanic fronts graded. A sharp front rises sharply above a modest apron.

### Small plateaus

**Reading, one figure to confirm.** Small plateaus are split: a share dissect and the rest keep the guard of 2 October (R121-3: the seam ramp takes at most about 40% of a plateau's local width). The share was typed "604%". It is read as 60% dissected and 40% guarded. The figure is held as a candidate until the author confirms it. Plateaus with stated heights keep them, as before.

### The 28 October core rule

Context was requested and given; no answer yet.
'''.replace('\n', nl)
io.open(REC, 'w', encoding='utf-8', newline='').write(s.rstrip('\r\n') + section)
lines = io.open(REC, encoding='utf-8').read().split('\n')
L = next(i for i, x in enumerate(lines, 1) if x.startswith('**Author, verbatim:** "1. ranges get modest apron'))
VERB = '1. ranges get modest apron. 2. split 604% dissected the rest guarded. 3. provide context here, what is being asked'
SRC = 'ChatGPT/world_model/obligations/' + REC

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
by = {r['obligation_id']: r for r in rows}
WHOLE_LP = dict(type='bbox', yxyx=[0, 0, 7572, 8192])

a = by['OBL-R121-2a']
a.update(status='CURRENT', carrier='STANDING_RULE', locator=WHOLE_LP,
         decision='Range fronts get a modest foothill apron where a range meets the plain. The front itself is sharp for collision, '
                  'Andean and alpine ranges and graded for eroded, upland and volcanic ranges (author, 23 November).',
         status_reason='Confirmed by the author on 25 November ("ranges get modest apron") after the audit put the 2 October and '
                       '23 November answers side by side. Both stand: the apron, and the front by mountain type.',
         carrier_evidence='row added by the 24 November audit; confirmed 25 November, ' + SRC + ':%d' % L)
old = by['OBL-R121-3']
old.update(status='SUPERSEDED', carrier=None,
           status_reason='replaced by OBL-ADQ138-2026-11-25 (author, 25 November: a split, part dissected and the rest guarded). '
                         'A general rule replaced by the author\'s later answer to the same question.')
assert 'OBL-ADQ138-2026-11-25' not in by
new = {k: None for k in rows[0].keys()}
new.update(obligation_id='OBL-ADQ138-2026-11-25', source_id='ADQ-138 (25 November)', date='2026-11-25', source_file=SRC, source_line=L,
           sheets=list(a['sheets']), place='small plateaus under the seam rule, all sheets',
           decision='Small plateaus are split. A share may dissect where rivers undercut them; the rest keep the plateau-core guard '
                    '(the seam ramp takes at most about 40% of a plateau\'s local width, R121-3). The share is read as 60% dissected '
                    'and 40% guarded. Plateaus with stated heights keep them.',
           values=['60% dissected (reading of "604%", to confirm)', '40% guarded', 'guard: ramp at most about 40% of local width'],
           author_verbatim=VERB, status='CURRENT',
           status_reason='The figure was typed "604%". Read as 60%; held as a candidate until the author confirms it.',
           carrier='STANDING_RULE', carrier_evidence='', locator=WHOLE_LP)
if 'cited_in_governing' in new:
    new['cited_in_governing'] = []
rows.append(new)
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
print(len(rows), sum(1 for r in rows if r['status'] == 'CURRENT'), L)
