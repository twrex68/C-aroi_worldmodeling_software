"""Record the author's spelling answer of 25 November. Run once from obligations/."""
import csv
import io
import json

VERB = 'Kav Caslia is the correct spelling, Num Granshi and Num Anasia are also the correctr ones.'
REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
assert 'Spellings, 25 November' not in s
section = ('''

### Spellings, 25 November

**Author, verbatim (spellings):** "%s"

**Reading.** The Mistral Mountains are the Kav Caslia; the reading "Kav Casla" above was wrong. Num Granshi (Endless Mountains) and Num Anasia (Shieldwall Mountains) are confirmed. The author did not speak to "Kav Lasi" (Mask Mountains); that spelling stays held.
''' % VERB).replace('\n', nl)
io.open(REC, 'w', encoding='utf-8', newline='').write(s.rstrip('\r\n') + section)
L = next(i for i, x in enumerate(io.open(REC, encoding='utf-8').read().split('\n'), 1) if x.startswith('**Author, verbatim (spellings):**'))

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
r = next(x for x in rows if x['obligation_id'] == 'OBL-RANGE-NAMES-2026-11-25')
r['status_reason'] = ('Author picture (records/author_picture_20261125_range_names.png). Spellings Num Anasia and Num Granshi '
                      'confirmed by the author on 25 November, and the Mistral Mountains given as Kav Caslia (record line %d). '
                      'The spelling of "Kav Lasi" was read from small lettering and is held until confirmed; the ranges of the '
                      'southern land in the picture are not bound here.' % L)
r['values'] = r['values'] + ['Mistral Mountains = Kav Caslia (southern land, not bound to a range number)',
                             'Endless Mountains = Num Granshi (southern land, not bound to a range number)']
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
print(len(rows), L)
