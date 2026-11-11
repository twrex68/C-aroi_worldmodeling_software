"""Close raw collection coverage without promoting partial windows to bank members.
REUSE: r2 readback scan and source-ID deduplication; include the new A1 expansion
separately, preserve per-source limitations and make missing examples explicit.
"""
from pathlib import Path
import json,hashlib,datetime
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_snapshot_r5_20261111/out';O.mkdir();O.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
known={r['id']:r for r in read(B/'district_inventory_20261110/out/INVENTORY.json')['rows']}
assert len(known)==242 and len({r['bank'] for r in known.values()})==22
records={i:[] for i in known};additional=[]
for p in sorted(B.glob('district_*/out/*.READBACK.json')):
    if any(k in p.parts[-3] for k in ['_probe_','_r4_proof_','_r5_proof_']):continue
    raw=p.read_bytes();j=json.loads(raw);ident=j.get('id')
    if j.get('probe_only') or 'status' not in j:continue
    entry=dict(path=str(p.relative_to(R)),sha256=hashlib.sha256(raw).hexdigest(),status=j['status'],valid_cells=j.get('valid_cells',0),total_cells=j.get('total_cells'),failure=j.get('failure'),grid=j.get('grid'),grid_sha256=j.get('grid_sha256'),complete_request_set=j.get('complete_request_set'),provider=j.get('actual_provider',j.get('provider')),limitations=j.get('limitations',[]),qualified=False)
    if ident in known:records[ident].append(entry)
    elif ident=='uruguay_lomadas_expanded':additional.append(dict(id=ident,bank='A1',readback=entry,additional_distinct_sources=0,admitted_area_change_km2=0))
banks={};sources=[]
for ident,row in known.items():
    rr=records[ident];positive=[r for r in rr if r['valid_cells']];best=max(positive,key=lambda r:r['valid_cells']) if positive else None
    state='NUMERIC_WINDOW_OR_FRAGMENT' if best else ('READ_ATTEMPT_FAILED' if rr else 'NO_NUMERIC_READBACK_YET')
    sources.append(dict(id=ident,bank=row['bank'],roster_provider=row['provider'],state=state,best_readback=best,all_readbacks=rr))
    bank=banks.setdefault(row['bank'],dict(roster_rows=0,numeric_windows_or_fragments=0,complete_rectangles=0,qualified_sources=0,missing_numeric=[]))
    bank['roster_rows']+=1
    if best:
        bank['numeric_windows_or_fragments']+=1
        if best['valid_cells']==best['total_cells']:bank['complete_rectangles']+=1
    else:bank['missing_numeric'].append(ident)
for bank in banks.values():bank['raw_count_shortfall_to_seven']=max(0,7-bank['numeric_windows_or_fragments'])
warning='Any positive coverage includes tiny fragments. Complete rectangles can include water or coarse substituted cells. Neither is a qualification or 7-15-bank completion count.'
snapshot=dict(status='COLLECTION_STOPPED_WITH_ACCESS_AND_QUALIFICATION_GAPS',written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope_banks_including_A1=23,banks_with_any_numeric_including_A1=1+sum(v['numeric_windows_or_fragments']>0 for v in banks.values()),banks=banks,sources=sources,additional_reads=additional,A1=dict(confirmed_sources=8,admitted_area_km2=6920.196875,unit1_km2=7774,shortfall_km2=853.803125,usgs_share_percent=92.716970209),warning=warning,layouts=0,terrain_attempts=0)
(O/'SNAPSHOT.json').write_text(json.dumps(snapshot,indent=2),encoding='utf-8')
lines=['# District collection coverage at stop','',warning,'','| Bank | Roster rows | Numeric windows or fragments | Full numeric rectangles | Qualified new sources |','|---|---:|---:|---:|---:|']
for bank,v in sorted(banks.items()):lines.append(f"| {bank} | {v['roster_rows']} | {v['numeric_windows_or_fragments']} | {v['complete_rectangles']} | 0 |")
lines+=['','A1 has eight confirmed masks and a measured 853.803125 km2 single-use area shortfall. Its expanded Uruguay read is the same source and remains unqualified. No composition or terrain fitting has run.','','## Sources still without numeric readback','']
for bank,v in sorted(banks.items()):
    if v['missing_numeric']:lines.append(f"- {bank}: "+', '.join(v['missing_numeric']))
lines+=['','## Retained windows and fragments','', '| Bank | Source | Valid / requested cells | Coverage of rectangle | Complete request set |','|---|---|---:|---:|---|']
for s in sorted(sources,key=lambda s:(s['bank'],s['id'])):
    q=s['best_readback']
    if q:lines.append(f"| {s['bank']} | {s['id']} | {q['valid_cells']:,} / {q['total_cells']:,} | {100*q['valid_cells']/q['total_cells']:.3f}% | {q['complete_request_set']} |")
lines+=['','Coverage is of a rectangular context window, not surveyed land area or usable admission area. Low island percentages may include surrounding sea; tiny survey fragments still cannot establish a whole qualified example.','']
(O/'STATUS.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(dict(banks=snapshot['banks_with_any_numeric_including_A1'],new_numeric_sources=sum(v['numeric_windows_or_fragments'] for v in banks.values()),under_seven={k:v['numeric_windows_or_fragments'] for k,v in banks.items() if v['numeric_windows_or_fragments']<7},A1_expansion=additional),indent=2))
