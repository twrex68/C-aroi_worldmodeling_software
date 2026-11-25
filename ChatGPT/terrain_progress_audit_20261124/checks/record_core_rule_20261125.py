"""Record the author's answer of 25 November on the core-dominance rule. Run once from obligations/."""
import csv
import io
import json

VERB = 'keep the original cores dominant, shoulders can rise close, but there should still be a peak where it was drawn.'
REC = 'records/AUTHOR_ANSWERS_2026-11-23.md'
s = io.open(REC, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in s else '\n'
a = 'Context was requested and given; no answer yet.'
assert s.count(a) == 1
b = ('Context was requested and given.' + nl + nl + '**Author, verbatim:** "' + VERB + '"' + nl + nl +
     '**Reading.** The rule of 28 October stays and is sharpened. A lone mountain has its peak where it was drawn, and that core '
     'is the dominant summit. Shoulders may rise close to it in height. They do not overtop it and do not replace it.')
io.open(REC, 'w', encoding='utf-8', newline='').write(s.replace(a, b))
L = next(i for i, x in enumerate(io.open(REC, encoding='utf-8').read().split('\n'), 1) if x.startswith('**Author, verbatim:** "keep the original cores'))

raw = io.open('REGISTRY.json', encoding='utf-8', newline='').read()
EOL = '\r\n' if '\r\n' in raw else '\n'
doc = json.loads(raw)
rows = doc['obligations']
r = next(x for x in rows if x['obligation_id'] == 'OBL-R151-core-dominance')
r.update(status='CURRENT', carrier='STANDING_RULE', locator=dict(type='bbox', yxyx=[0, 0, 7572, 8192]), date='2026-11-25',
         source_file='ChatGPT/world_model/obligations/' + REC, source_line=L, author_verbatim=VERB,
         decision='A lone mountain keeps its original drawn core dominant: there is a peak where it was drawn, and it is the highest '
                  'point of the mountain. Shoulders may rise close to it and do not overtop it. First stated on 28 October (R151, '
                  '"Keep original cores dominant"); independently evidenced massifs and the planetary cap are preserved.',
         values=['peak at the drawn core', 'shoulders close to, not above, the core'],
         status_reason='Kept and sharpened by the author on 25 November after the audit asked whether it went with the rejected rebuild.',
         carrier_evidence='row added by the 24 November audit; confirmed 25 November. First source: AUTHOR_RULINGS_2026-10-28_R151.md:15')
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
print(sum(1 for x in rows if x['status'] == 'CURRENT'), sum(1 for x in rows if x['status'] == 'UNCLEAR'), L)
