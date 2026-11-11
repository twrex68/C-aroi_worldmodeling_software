"""Checkpoint raw collection progress, without promoting fragments to bank members."""
from pathlib import Path
import json,hashlib,datetime
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025'
OUT=B/'district_snapshot_r2_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
inventory=read(B/'district_inventory_20261110/out/INVENTORY.json');known={r['id']:r for r in inventory['rows']};records={i:[] for i in known}
for p in sorted(B.glob('district_*/out/*.READBACK.json')):
    if any(k in p.parts[-3] for k in ['_probe_','_r4_proof_','_r5_proof_']):continue
    raw=p.read_bytes();j=json.loads(raw);ident=j.get('id')
    if j.get('probe_only'):continue
    if ident not in known or 'status' not in j:continue
    records[ident].append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(raw).hexdigest(),status=j['status'],valid_cells=j.get('valid_cells',0),total_cells=j.get('total_cells'),failure=j.get('failure'),grid=j.get('grid'),grid_sha256=j.get('grid_sha256'),complete_request_set=j.get('complete_request_set'),provider=j.get('actual_provider',j.get('provider')),qualified=False))
banks={};sources=[]
for ident,row in known.items():
    rr=records[ident];positive=[r for r in rr if r['valid_cells']];best=max(positive,key=lambda r:r['valid_cells']) if positive else None
    state='NUMERIC_WINDOW_OR_FRAGMENT' if best else ('READ_ATTEMPT_FAILED' if rr else 'NO_NUMERIC_READBACK_YET')
    sources.append(dict(id=ident,bank=row['bank'],state=state,best_readback=best,all_readbacks=rr))
    bank=banks.setdefault(row['bank'],dict(roster_rows=0,numeric_windows_or_fragments=0,complete_rectangles=0,qualified_sources=0,missing_numeric=[]))
    bank['roster_rows']+=1
    if best:
        bank['numeric_windows_or_fragments']+=1
        if best['valid_cells']==best['total_cells']:bank['complete_rectangles']+=1
    else:bank['missing_numeric'].append(ident)
snapshot=dict(status='COLLECTION_IN_PROGRESS',written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),scope_banks_including_A1=23,banks=banks,sources=sources,A1=dict(confirmed_sources=8,admitted_area_km2=6920.196875,unit1_km2=7774,shortfall_km2=853.803125,usgs_share_percent=92.716970209),warning='Any positive coverage includes tiny fragments. Complete rectangles can include water or coarse substituted cells. Neither is a qualification or 7-15-bank completion count.',layouts=0,terrain_attempts=0)
(OUT/'SNAPSHOT.json').write_text(json.dumps(snapshot,indent=2),encoding='utf-8')
lines=['# District collection checkpoint','',snapshot['warning'],'','| Bank | Roster rows | Numeric windows or fragments | Full numeric rectangle | Qualified new sources |','|---|---:|---:|---:|---:|']
for bank,v in sorted(banks.items()):lines.append(f"| {bank} | {v['roster_rows']} | {v['numeric_windows_or_fragments']} | {v['complete_rectangles']} | 0 |")
lines+=['','A1 has eight confirmed masks and a measured 853.803125 km2 single-use area shortfall. Other banks remain in collection. No composition or terrain fitting has run.','']
(OUT/'STATUS.md').write_text('\n'.join(lines),encoding='utf-8')
