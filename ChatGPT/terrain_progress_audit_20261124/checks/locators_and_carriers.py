"""Audit A1: locator geometry for every LP row, and existence and consumers of staged files. Read-only."""
import json, os, re, sys, subprocess
import numpy as np
WT, ROOT = sys.argv[1], sys.argv[2]
OBL = os.path.join(WT, 'ChatGPT', 'world_model', 'obligations')
sys.path.insert(0, OBL)
from registry_lib import Registry, LAT0, DLAT, LON0, DLON
reg = Registry(ROOT)
rows = [r for r in reg.rows if r['status'] == 'CURRENT' and 'lp' in r['sheets']]
out = []
for r in rows:
    e = dict(id=r['obligation_id'], carrier=r['carrier'], place=r['place'][:70], loc=(r['locator'] or {}).get('type'))
    if r['locator']:
        try:
            m = reg.locator_mask(r['locator'])
            ys, xs = np.nonzero(m)
            e.update(cells=int(m.sum()), bbox=[int(ys.min()), int(xs.min()), int(ys.max()) + 1, int(xs.max()) + 1] if len(ys) else None,
                     lat=round(LAT0 - DLAT * float(ys.mean()), 2) if len(ys) else None, lon=round(LON0 + DLON * float(xs.mean()), 2) if len(ys) else None,
                     share_of_sheet=round(float(m.mean()), 4))
        except Exception as ex:
            e['error'] = type(ex).__name__ + ': ' + str(ex)[:100]
    # files named in the locator and the carrier evidence
    text = json.dumps(r['locator']) + ' ' + (r['carrier_evidence'] or '')
    files = sorted(set(re.findall(r'[A-Za-z0-9_\-./ +]+\.(?:npz|npy|json|png|csv)', text)))
    e['files'] = [dict(path=f.strip(), exists=os.path.exists(os.path.join(ROOT, f.strip()))) for f in files]
    out.append(e)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'LOCATORS_LP.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
for e in out:
    print('%-44s %-16s %-16s cells=%-9s lat=%-6s lon=%-6s bbox=%s %s | %s' % (e['id'][:44], e['carrier'], e['loc'], e.get('cells'), e.get('lat'), e.get('lon'), e.get('bbox'), e.get('error', ''), e['place']))
miss = [(e['id'], f['path']) for e in out for f in e['files'] if not f['exists']]
print('FILES NAMED BUT NOT FOUND:', len(miss))
for m in miss: print('  ', m)
