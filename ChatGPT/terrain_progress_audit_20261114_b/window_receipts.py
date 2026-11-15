"""Audit 2026-11-14 b (window 2026-11-14T22:22:11Z to 2026-11-15T06:45:00Z): owner receipts in the window, grouped by evidence folder.
Window membership by result-file mtime (receipts carry no timestamp): DERIVED, not measured order.
Run from the project root: python window_receipts.py OUT.json"""
import json, os, datetime, collections, sys, re
L = 'ChatGPT/world_model/evidence/LP_R04_20261025/repair25_approved_cycle_20261101.json'
d = json.load(open(L, encoding='utf-8-sig'))
own = d['owner_receipts'] if 'owner_receipts' in d else d['owners']
cut = datetime.datetime(2026, 11, 14, 22, 22, 11, tzinfo=datetime.timezone.utc)
end = datetime.datetime(2026, 11, 15, 6, 45, 0, tzinfo=datetime.timezone.utc)
def grp(p):
    q = p.replace(chr(92), '/')
    m = re.search(r'/evidence/([^/]+)/', q)
    g = m.group(1) if m else 'unknown'
    if g == 'LP_R04_20261025':
        m2 = re.search(r'/LP_R04_20261025/([^/]+)', q); g = 'LP_R04/' + (m2.group(1) if m2 else '?')
        g = re.sub(r'_(r\d+_)?owner\.result\.json$', '', g)
    return g
rows=[]; tot=collections.Counter(); cnt=collections.Counter(); st=collections.Counter(); missing=0
for o in own:
    p=o.get('result')
    if not p or not os.path.exists(p): missing+=1; continue
    t=datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc)
    if t<cut or t>=end: continue
    g=grp(p); s=float(o.get('seconds') or 0); tot[g]+=s; cnt[g]+=1; st[str(o.get('state'))]+=1
    rows.append(dict(result=p, mtime_utc=t.isoformat(), seconds=s, state=o.get('state'), group=g))
out=dict(window_start_utc=cut.isoformat(), window_end_utc=end.isoformat(), owners_in_ledger=len(own), receipts_missing_result_file=missing,
 receipts=len(rows), seconds=round(sum(tot.values()),3), states=dict(st),
 by_group={k:dict(receipts=cnt[k],seconds=round(v,3)) for k,v in sorted(tot.items(), key=lambda kv:-kv[1])},
 ledger_scalars={k:d[k] for k in d if not isinstance(d[k], (list,dict))},
 rows=sorted(rows,key=lambda r:r['mtime_utc']))
json.dump(out, open(sys.argv[1],'w',encoding='utf-8'), indent=1)
print(json.dumps({k:v for k,v in out.items() if k!='rows'}, indent=1)[:9000])
