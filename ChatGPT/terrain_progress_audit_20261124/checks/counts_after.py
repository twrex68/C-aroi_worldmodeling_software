import json, collections
rows = json.load(open('world_model/obligations/REGISTRY.json', encoding='utf-8'))['obligations']
cur = [r for r in rows if r['status'] == 'CURRENT']
print(len(rows), len(cur), collections.Counter(r['status'] for r in rows))
print('other', collections.Counter(r['carrier'] for r in cur if 'lp' not in r['sheets']), sum(1 for r in cur if 'lp' not in r['sheets']))
