import json
d = json.load(open('../../terrain_progress_audit_20261124/checks/SAMPLE_40_RESULT.json', encoding='utf-8'))
reg = {r['obligation_id']: r for r in json.load(open('REGISTRY.json', encoding='utf-8'))['obligations']}
for r in d['rows']:
    if r['grade'] != 'OK' and r['obligation_id'] in ('OBL-R89-1', 'OBL-R89-1c', 'OBL-R114-6', 'OBL-R127-1-Palantine', 'OBL-R31-A2-1', 'OBL-R31-A1-1'):
        print(r['obligation_id'], '\n  NOTE:', r['notes'][:900], '\n  ROW VERBATIM:', repr(reg[r['obligation_id']]['author_verbatim'][:400]))
print(json.dumps(reg['OBL-R8-1'], ensure_ascii=False)[:1500])
