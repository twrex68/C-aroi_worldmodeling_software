"""Record the author's confirmation of the spelling Kav Lasi. Run once from obligations/."""
import csv
import io
import json

VERB = 'Kav Lasi is correct'
REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
assert 'verbatim (Kav Lasi)' not in s
section = ('''

**Author, verbatim (Kav Lasi):** "%s"

**Reading.** The Mask Mountains are the Kav Lasi. No spelling of the picture is held any longer.
''' % VERB).replace('\n', nl)
io.open(REC, 'w', encoding='utf-8', newline='').write(s.rstrip('\r\n') + section)
L = next(i for i, x in enumerate(io.open(REC, encoding='utf-8').read().split('\n'), 1) if x.startswith('**Author, verbatim (Kav Lasi):**'))

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
r = next(x for x in rows if x['obligation_id'] == 'OBL-RANGE-NAMES-2026-11-25')
a = 'The spelling of "Kav Lasi" was read from small lettering and is held until confirmed; the'
assert r['status_reason'].count(a) == 1
r['status_reason'] = r['status_reason'].replace(a, 'The spelling Kav Lasi was confirmed by the author on 25 November (record line %d). The' % L)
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
