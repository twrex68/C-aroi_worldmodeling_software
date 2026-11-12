"""Bind exact author-confirmed Uruguay evidence without changing terrain gates.
REUSE CHECK: v4 manifest, existing source report, qualification and readback.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
import argparse,hashlib,json
import numpy as np
from rasterio.warp import transform_bounds
from world_model.production_readiness import audit_manifest
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def save(name,obj):p=O/name;p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');return p
def bound(row):p=R/row['path'];assert sha(p)==row['sha256'];return p
def portable(row):return ident(bound(row))
rp=B/'urq12/out/REPORT.json';r=read(rp);vp=B/'urv12/out/REPORT.json';v=read(vp)
assert v['passed'] and v['producer_report_sha256']==sha(rp)
plates=read(B/'urp12/out/REPORT.json')['plates'];assert len(plates)==1
for p in plates:
 bound(p)
 for item in p['inputs']:bound(item)
package=portable(r['package']);assert package['sha256']=='a808ccc87ba8ab3efc96f536e1a2d35890c19a676a2734a4bfda3600ba2e989b'
with np.load(R/package['path']) as f:
 mask=f['candidate'];assert mask.dtype==bool and np.all(f['valid'][mask]);assert np.isfinite(f['height_m'][mask]).all();shape=list(mask.shape)
 area=Decimal(int(mask.sum()))/1600
assert area==Decimal('1225.993125')
stamp=datetime.now(timezone.utc).isoformat()
approval=save('APPROVAL.json',dict(status='AUTHOR_CONFIRMED_URUGUAY_REFERENCE_MASK',written_utc=stamp,author_verbatim='Confirm Uruguay reference mask',
 question_answered='Confirm the proposed 1,225.993125 km2 Uruguay reference landscape with exclusions and dated-data limitations; eighth size-qualified A1 example, fourth continent, 12,322.325625 km2 total. No calibrated weights or terrain generation.',
 package=package,mask_key='candidate',area_km2=float(area),plates=plates,producer=ident(rp),verification=ident(vp),
 calibrated_weights=False,terrain_execution=False,full_bank_qualification=False,new_resources=False))
previous=R/'ChatGPT/world_model/profiles/lp_production_manifest_v4.json';doc=deepcopy(read(previous));bank=doc['reference_banks'][0]
br=deepcopy(read(B/'bi12r2/out/BANK_REPORT.json'));source=next(x for x in br['sources'] if x['id']=='uruguay_lomadas')
source['historical_representative_sample']=deepcopy({k:source[k] for k in ('area_km2','core_area_km2','frames','qualification_status','author_review_status')})
t=r['transform'];crs=r['crs'];source.update(area_km2=float(area),core_area_km2=None,core_assignment_status='Mixed landscape; neighboring valley context is not automatically A1 core.',
 frames=[dict(source=package,height_key='height_m',mask=package,mask_key='candidate',imagery=package,imagery_key='photo',transform=t,crs=crs,shape=shape)],
 bbox_wgs84=list(transform_bounds(crs,4326,t[2],t[5]-shape[0]*25,t[2]+shape[1]*25,t[5],densify_pts=21)),
 qualification_status='review_confirmed_consumer_binding_open',author_review_status='confirmed',area_basis='Author-confirmed representative landscape after quality holds; replaces historical sample accounting.',
 remaining_checks=['Bind source uncertainty and permitted uses before calibrated influence.','Retain mixed-landscape neighbor roles; do not treat the full sample as pure A1 core.'],
 completed_checks=['native source lineage','numeric and imagery custody','exclusion mask review','representative sample size'],author_review_evidence=[ident(approval)],qualification_evidence=[ident(rp),ident(vp)],
 use_limits=r['limitations'])
decision=ident(B/'a1_qualification_checkpoint_20261112/QUALIFICATION_DECISIONS.json')
six={'nebraska_loess','kansas_west','georgia_plain','iowa_till','campina_cordoba','campina_guadalete'}
for row in br['sources']:
 if row['id'] in six:
  row['completed_checks']=['representative landscape context','regional variety and independence with related settings recorded']
  row['qualification_status']='context_checks_passed_consumer_binding_open'
  row['remaining_checks']=[x for x in row['remaining_checks'] if not x.startswith('Review regional independence')]
  row['qualification_evidence']=[decision]
providers=defaultdict(Decimal)
for row in br['sources']:assert 1000<=row['area_km2']<=5000;providers[row['provider']]+=Decimal(str(row['area_km2']))
total=sum(providers.values());assert total==Decimal('12322.325625')
br.update(status='EIGHT_CONFIRMED_SIZE_SCREENED_EXAMPLES_CONSUMER_QUALIFICATION_OPEN',written_utc=stamp,previous_bank_evidence=ident(B/'bi12r2/out/BANK_REPORT.json'),approval=ident(approval),
 size_screen=dict(examples=8,area_km2=float(total),continents=sorted({x['continent'] for x in br['sources']}),provider_area_km2={k:float(v) for k,v in providers.items()},provider_percent={k:float(v/total*100) for k,v in providers.items()},qualified=False),
 regional_sensitivity=dict(method='Collapse shared Andalusian parent, keeping the larger local example.',examples=7,area_km2=11226.239375,continents=4),
 next_actions=['Bind source-use restrictions and uncertainty to the district consumer before calibrated influence.','Preserve district cores and natural neighboring roles in mixed landscapes.','Complete scientific bank qualification before the bounded 50 m Lishan/Palantine carver test.'])
br['historical_core_metrics']=[x for x in br['core_metrics'] if x['id']=='uruguay_lomadas'];br['core_metrics']=[x for x in br['core_metrics'] if x['id']!='uruguay_lomadas']
br['uruguay_context_metrics_evidence']=ident(rp)
bp=save('BANK_REPORT.json',br);byid={x['id']:x for x in br['sources']}
for example in bank['examples']:
 s=example['representative_sample'];row=byid[example['id']]
 if example['id']=='uruguay_lomadas':
  s.update({k:row[k] for k in ('area_km2','core_area_km2','core_assignment_status','frames','qualification_status','author_review_status','area_basis','remaining_checks','completed_checks','author_review_evidence','use_limits','historical_representative_sample')})
  s['qualification_evidence']=[ident(rp),ident(vp),ident(bp)];s['landscape_context_evidence']=[ident(rp),ident(bp)];example['assets'].append(package)
 elif example['id'] in six:
  for k in ('qualification_status','remaining_checks','completed_checks'):s[k]=row[k]
  s['qualification_evidence']+=[decision,ident(bp)];s['landscape_context_evidence'].append(ident(bp))
bank['scope']='Eight size-screened regional A1 landscapes across four continents. Each meets 1,000-5,000 km2 and the set exceeds 10,000 km2. Consumer qualification remains open; no generation-area cap.'
bank['qualification_status']='eight_size_screened_examples_consumer_qualification_open'
local={x['path']:x for x in doc['local_assets']};local[package['path']]=package;doc['local_assets']=list(local.values());doc['derived_from']=ident(previous)
doc['reference_inventory_revision']=dict(date='2026-11-12',authority=ident(approval),bank_evidence=ident(bp),meaning='Confirmed Uruguay representative landscape replaces its historical size accounting. Existing stage/runner pins and scientific production holds remain unchanged.')
mp=save('lp_production_manifest_v5.json',doc);audit=audit_manifest(doc,R,verify_local_assets=True)
assert not audit['production_ready'] and not audit['production_authorized'];check=audit['reference_bank_checks'][0]
assert check['size_screen']['examples']==8 and check['metadata_eligible_examples']==0
save('READINESS.json',audit);save('REPORT.json',dict(approval=ident(approval),bank_report=ident(bp),manifest=ident(mp),readiness=ident(O/'READINESS.json'),screened_examples=8,screened_area_km2=float(total),continents=4,new_fully_qualified_examples=0,layouts=0,new_downloads=0))
print(json.dumps(dict(examples=8,area_km2=float(total),continents=4,provider_percent=br['size_screen']['provider_percent'],production_ready=False)))
