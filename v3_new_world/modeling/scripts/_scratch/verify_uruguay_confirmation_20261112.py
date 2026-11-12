"""Read saved masks independently; verify replacement, identity and unchanged gates."""
from pathlib import Path
from decimal import Decimal
from collections import defaultdict
import argparse,hashlib,json
import numpy as np
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';P=B/'uci12/out'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
checked={}
def bound(row):
 p=R/row['path']
 if row['path'] not in checked:checked[row['path']]=sha(p)
 assert checked[row['path']]==row['sha256'];return p
report=read(P/'REPORT.json')
for row in report.values():
 if isinstance(row,dict) and 'sha256' in row:bound(row)
approval=read(bound(report['approval']));assert approval['author_verbatim']=='Confirm Uruguay reference mask'
assert not any(approval[k] for k in ('calibrated_weights','terrain_execution','full_bank_qualification','new_resources'))
for row in approval['plates']:
 bound(row)
 for r in row['inputs']:bound(r)
old=read(R/'ChatGPT/world_model/profiles/lp_production_manifest_v4.json');new=read(bound(report['manifest']));bank=read(bound(report['bank_report']))
allowed={'reference_banks','local_assets','derived_from','reference_inventory_revision'}
assert {k:v for k,v in new.items() if k not in allowed}=={k:v for k,v in old.items() if k not in allowed}
assert len(new['reference_banks'])==len(old['reference_banks'])==1
assert len(new['reference_banks'][0]['examples'])==8
prior={x['id']:x for x in old['reference_banks'][0]['examples']};total=Decimal(0);providers=defaultdict(Decimal);continents=set();areas={}
for ex in new['reference_banks'][0]['examples']:
 s=ex['representative_sample'];previous=prior[ex['id']]['representative_sample'];count=0
 for frame in s['frames']:
  with np.load(bound(frame['mask'])) as f:m=f[frame['mask_key']]
  assert m.dtype==bool;count+=sum(int(np.count_nonzero(row)) for row in m)
  bound(frame['source'])
  if ex['id']=='uruguay_lomadas':
   assert len(s['frames'])==1 and frame['mask']==approval['package'] and frame['mask_key']==approval['mask_key']
   with np.load(bound(frame['source'])) as f:assert np.all(f['valid'][m]) and np.isfinite(f['height_m'][m]).all()
 if ex['id']=='uruguay_lomadas':
  assert s['historical_representative_sample']['frames']==previous['frames']
  assert s['historical_representative_sample']['area_km2']==previous['area_km2']
  assert s['author_review_status']=='confirmed' and s['author_review_evidence']==[report['approval']]
  assert s['core_area_km2'] is None
 else:assert s['frames']==previous['frames'] and s['area_km2']==previous['area_km2'] and s['core_area_km2']==previous['core_area_km2']
 area=Decimal(count)/1600;assert area==Decimal(str(s['area_km2'])) and 1000<=area<=5000
 total+=area;providers[s['provider']]+=area;continents.add(s['continent']);areas[ex['id']]=float(area)
 assert s['qualification_status']!='qualified'
assert total==Decimal('12322.325625') and len(continents)==4
assert {k:float(v) for k,v in providers.items()}==bank['size_screen']['provider_area_km2']
assert not new['production_authorized'] and new['gates']==old['gates']
out=dict(passed=True,producer_report_sha256=sha(P/'REPORT.json'),checked_hashes=len(checked),area_by_source_km2=areas,area_by_provider_km2={k:float(v) for k,v in providers.items()},area_km2=float(total),continents=sorted(continents),examples=8,uruguay_counted_once=True,other_masks_and_terrain_pins_unchanged=True,new_fully_qualified_examples=0,layouts=0)
(O/'REPORT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
