import json, sys, re
rows = json.load(open('REGISTRY.json', encoding='utf-8'))['obligations']
pat = re.compile(sys.argv[1])
for r in rows:
    if pat.search(r['source_id']) or pat.search(r['obligation_id']):
        print(r['obligation_id'], '|', r['status'], '|', r['carrier'], '|', r['sheets'], '|', r['decision'][:150])
