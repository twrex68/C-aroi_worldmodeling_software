"""Draw the audit's random sample of current registry rows. Seed recorded. Read-only."""
import json, random, sys
reg = json.load(open(sys.argv[1], encoding='utf-8'))['obligations']
cur = [r for r in reg if r['status'] == 'CURRENT']
lp = [r for r in cur if 'lp' in r['sheets']]
other = [r for r in cur if 'lp' not in r['sheets']]
rng = random.Random(20261124)
pick = rng.sample(lp, 26) + rng.sample(other, 14)
keys = ('obligation_id', 'source_id', 'date', 'source_file', 'source_line', 'sheets', 'place', 'decision', 'values', 'author_verbatim', 'status_reason', 'carrier', 'carrier_evidence')
json.dump(dict(seed=20261124, lp=26, other=14, rows=[{k: r[k] for k in keys} for r in pick]), open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(pick), [r['obligation_id'] for r in pick])
sup = [r for r in reg if r['status'] == 'SUPERSEDED']
json.dump([{k: r[k] for k in keys} for r in sup], open(sys.argv[3], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('superseded', len(sup))
