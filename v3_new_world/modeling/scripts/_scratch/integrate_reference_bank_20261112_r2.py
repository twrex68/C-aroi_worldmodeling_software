"""Bind confirmed study windows into the existing planning manifest.
REUSE CHECK: registered A1 masks, reviewed packages, inventory/readiness reader.
No new mask, qualification waiver, source download or terrain execution.
"""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.warp import transform_bounds
from scipy.ndimage import binary_erosion
from world_model.production_readiness import audit_manifest
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
def save(name,obj):p=O/name;p.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8');return p
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def bound(path,digest):
 p=Path(path);p=p if p.is_absolute() else R/p;assert sha(p)==digest,(str(p),digest);return p
def load(p):
 with np.load(p) as f:return {k:f[k] for k in f.files}
stamp=datetime.now(timezone.utc).isoformat()
review_path=B/'rs12/out/REPORT.json';review=read(review_path)
plate_path=B/'rsp12/out/REPORT.json';plates=read(plate_path)['plates']
verification_path=B/'rsv12/out/REPORT.json';verification=read(verification_path)
assert verification['passed'] and verification['producer_report_sha256']==sha(review_path)
for p in plates:
 bound(p['path'],p['sha256'])
 for a in p['inputs']:bound(a['path'],a['sha256'])
approval=save('APPROVAL.json',dict(status='AUTHOR_CONFIRMED_REPRESENTATIVE_STUDY_WINDOWS',written_utc=stamp,
 author_verbatim='Approved, continue.',
 question_answered='Confirm the three representative study windows and provisional terrain roles/quality holds in the Spanish and Southland plates for reference-bank evidence integration, with source limitations and full bank qualification remaining open.',
 plates=plates,producer=ident(review_path),verification=ident(verification_path),
 confirmed_support_km2={r['id']:r['candidate_landscape_km2'] for r in review['spanish']+[review['southland']]},
 full_bank_qualification=False,terrain_execution=False,new_resources=False))
registered_path=B/'a1_selection_confirmation_20261112/out/APPROVAL.json';registered=read(registered_path)['registered_frames']
by_source=defaultdict(list)
for f in registered:by_source[f['source_id']].append(f)
regions={
 'nebraska_loess':('southeastern_nebraska_loess','North America','USGS 3DEP','NAVD88',['loess uplands','alluvial valleys','low plains']),
 'kansas_west':('western_kansas_dissected_high_plains','North America','USGS 3DEP','NAVD88',['higher plains','dissected uplands','alluvial floors']),
 'georgia_plain':('georgia_coastal_plain_dissection','North America','USGS 3DEP','NAVD88',['low coastal plains','alluvial floodplains','wetlands']),
 'iowa_till':('southern_iowa_dissected_till','North America','USGS 3DEP','NAVD88',['till uplands','alluvial valleys','low plains']),
 'nz_southland_downs':('southland_hokonui_apron','Oceania','Environment Southland / LINZ lineage','NZVD2016',['structural hills','rolling foothills','lowland transitions']),
 'campina_cordoba':('campina_de_cordoba','Europe','IGN/CNIG','Product lineage orthometric; exact local realization unresolved',['rolling hills','gullied slopes','alluvial valleys']),
 'campina_guadalete':('campina_de_jerez_guadalete','Europe','IGN/CNIG','Product lineage orthometric; exact local realization unresolved',['rolling hills','alluvial plains','structural hills']),
 'uruguay_lomadas':('uruguay_lomadas','South America','IDE Uruguay','EGM2008 lineage',['rolling grassland','low hills','alluvial floors'])}
source_rows=[];metrics=[];all_assets={}
def asset(p):r=ident(p);all_assets[r['path']]=r;return r
def frame_bounds(t,shape,crs):return list(transform_bounds(crs,4326,t[2],t[5]-shape[0]*25,t[2]+shape[1]*25,t[5],densify_pts=21))
for name,(region,continent,provider,datum,neighbors) in regions.items():
 frames=[];boxes=[];values=[];slopes=[];count=0;core_count=0
 current=next((r for r in review['spanish']+[review['southland']] if r['id']==name),None)
 if current:
  p=bound(current['package']['path'],current['package']['sha256']);m=load(p)
  if name=='nz_southland_downs':
   sp=bound(current['source']['path'],current['source']['sha256']);a=load(sp);z=a['height_m'];valid=a['valid'];crs=current['crs_wkt']
   ip=bound(current['imagery']['path'],current['imagery']['sha256']);imagery=asset(ip);source=asset(sp)
  else:z=m['height_m'];valid=m['valid'];crs=current['crs'];source=asset(p);imagery=source
  keep=m['candidate_landscape'];count=int(keep.sum());core=keep&(m['role']==1);core_count=int(core.sum())
  assert Decimal(count)/1600==Decimal(str(current['candidate_landscape_km2']))
  frames.append(dict(source=source,height_key='height_m',mask=asset(p),mask_key='candidate_landscape',
   roles=asset(p),role_key='role',core_role=1,imagery=imagery,transform=current['transform'],crs=crs,shape=list(z.shape)))
  boxes.append(frame_bounds(current['transform'],z.shape,crs));review_status='confirmed';standing='review_confirmed_qualification_open'
  metrics_masks=[(z,valid,core)]
 else:
  metrics_masks=[];review_status='historical_source_mask_confirmed';standing='historical_mask_context_recheck_required'
  cell_sets=[]
  for f in by_source[name]:
   gp=bound(f['grid_path'],f['grid_sha256']);mp=bound(f['mask_path'],f['mask_sha256']);m=load(mp)[f['mask_key']].astype(bool)
   if gp.suffix.lower()=='.npz':z=load(gp)[f['height_key']];valid=np.isfinite(z)
   else:
    with rasterio.open(gp) as ds:z=ds.read(1);valid=ds.read_masks(1)>0
   assert m.shape==z.shape and np.all(valid[m]) and np.isfinite(z[m]).all()
   cells=int(m.sum());assert Decimal(cells)/1600==Decimal(str(f['area_km2']))
   count+=cells;core_count+=cells;metrics_masks.append((z,valid,m))
   frames.append(dict(source=asset(gp),height_key=f.get('height_key','band_1'),mask=asset(mp),mask_key=f['mask_key'],transform=f['transform'],crs=f['crs_wkt'],shape=list(z.shape)))
   boxes.append(frame_bounds(f['transform'],z.shape,f['crs_wkt']))
   if name=='kansas_west':
    yy,xx=np.where(m);t=f['transform'];cell_sets.append(np.stack((np.rint((t[2]+(xx+.5)*25)*1000).astype('int64'),np.rint((t[5]-(yy+.5)*25)*1000).astype('int64')),axis=1))
  if len(cell_sets)==2:
   assert rasterio.crs.CRS.from_wkt(frames[0]['crs'])==rasterio.crs.CRS.from_wkt(frames[1]['crs'])
   coords=np.concatenate(cell_sets);assert len(np.unique(coords,axis=0))==len(coords),'Kansas mask double count'
 for z,valid,m in metrics_masks:
  safe=m&binary_erosion(valid,np.ones((3,3),bool));gy,gx=np.gradient(z.astype(float),25);sl=np.degrees(np.arctan(np.hypot(gx,gy)))
  values.append(z[safe].astype(float));slopes.append(sl[safe])
 vals=np.concatenate(values);sl=np.concatenate(slopes)
 metrics.append(dict(id=name,core_metric_cells=len(vals),elevation_p05_p50_p95_m=np.percentile(vals,[5,50,95]).tolist(),slope_p05_p50_p95_deg=np.percentile(sl,[5,50,95]).tolist(),
  interpretation='Descriptive 25 m source-core statistics, not process calibration or proof of fidelity.'))
 bbox=[min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes)]
 row=dict(id=name,region_id=region,parent_region_id='andalusian_sedimentary_campinas' if name.startswith('campina_') else region,
  physical_area_id='earth_'+name,continent=continent,provider=provider,source_kind='DTM',datum=datum,effective_resolution_m=25,
  area_km2=count/1600,core_area_km2=core_count/1600,frames=frames,bbox_wgs84=bbox,natural_neighbors=neighbors,
  author_review_status=review_status,qualification_status=standing,
  area_basis='confirmed representative study-window support' if current else 'historical confirmed source masks, new context qualification pending',
  remaining_checks=['Local absolute accuracy remains a recorded limitation, not an invented calibrated error.',
    'Bind source uncertainty and permitted uses to the district consumer before calibrated influence.',
    'Review regional independence and district/context semantics; author mask review alone is not full qualification.'])
 source_rows.append(row)
pairs=[]
for i,a in enumerate(source_rows):
 for b in source_rows[i+1:]:
  aa,bb=a['bbox_wgs84'],b['bbox_wgs84'];disjoint=aa[2]<bb[0] or bb[2]<aa[0] or aa[3]<bb[1] or bb[3]<aa[1]
  assert disjoint,(a['id'],b['id']);pairs.append(dict(a=a['id'],b=b['id'],full_frame_bounds_disjoint=True))
screened=[r for r in source_rows if 1000<=r['area_km2']<=5000]
total=sum(Decimal(str(r['area_km2'])) for r in screened);assert total==Decimal('11096.332500') and len(screened)==7
providers=defaultdict(Decimal)
for r in screened:providers[r['provider']]+=Decimal(str(r['area_km2']))
parent_groups={}
for r in screened:
 if r['parent_region_id'] not in parent_groups or r['area_km2']>parent_groups[r['parent_region_id']]['area_km2']:parent_groups[r['parent_region_id']]=r
raw_path=B/'dr12/out/REPORT.json';raw=read(raw_path)
bank_report=dict(status='APPROVED_STUDY_WINDOWS_BOUND_QUALIFICATION_OPEN',written_utc=stamp,approval=ident(approval),sources=source_rows,
 size_screen=dict(examples=7,area_km2=float(total),continents=sorted({r['continent'] for r in screened}),
  provider_area_km2={k:float(v) for k,v in providers.items()},provider_percent={k:float(v/total*100) for k,v in providers.items()},qualified=False),
 regional_sensitivity=dict(method='Collapse only the two explicitly shared Andalusian parent-region entries; retain the larger for a conservative sensitivity check.',
  examples=len(parent_groups),area_km2=float(sum(Decimal(str(r['area_km2'])) for r in parent_groups.values()))),
 physical_nonoverlap=pairs,core_metrics=metrics,other_banks=raw['banks'],other_banks_source=ident(raw_path),
 other_banks_cutoff=raw['raw_collection_cutoff'],complete_qualified_banks=0,
 next_actions=['Reconcile the four US historical masks against representative landscape/context requirements.',
  'Resolve the two Spanish regions as separate local examples while keeping their shared parent and provider visible.',
  'Qualify retained Uruguay context as the preferred eighth example and fourth continent, before new acquisition.',
  'Other banks remain raw inventories; huge-T and large-T have one raw example each, medium-T has six.'])
bp=save('BANK_REPORT.json',bank_report)
previous=R/'ChatGPT/world_model/profiles/lp_production_manifest_v3.json';doc=deepcopy(read(previous));bank=doc['reference_banks'][0]
bank['scope']='Eight physical A1 examples reconciled for district-carver study. Seven pass the numerical size/count/continent screen; qualification remains open. No generation-area budget is inferred.'
bank['qualification_status']='representative_study_windows_bound_qualification_open'
source_map={r['id']:r for r in source_rows}
for example in bank['examples']:
 r=source_map[example['id']];example['effective_resolution_m']=25
 example['representative_sample']={k:r[k] for k in ('area_km2','region_id','parent_region_id','physical_area_id','continent','qualification_status','author_review_status','area_basis','core_area_km2','natural_neighbors','remaining_checks')}
 sample=example['representative_sample'];sample['qualification_evidence']=[ident(bp)];sample['landscape_context_evidence']=[ident(bp)]
 if r['author_review_status']=='confirmed':sample['author_review_evidence']=[ident(approval)]
 sample['frames']=r['frames'];sample['source_kind']=r['source_kind'];sample['datum']=r['datum'];sample['provider']=r['provider']
 assets={x['path']:x for x in example['assets']}
 for f in r['frames']:
  for key in ('source','mask','roles','imagery'):
   if key in f:assets[f[key]['path']]=f[key]
 example['assets']=list(assets.values())
local={x['path']:x for x in doc['local_assets']};local.update(all_assets);doc['local_assets']=list(local.values())
doc['derived_from']=ident(previous)
doc['reference_inventory_revision']=dict(date='2026-11-12',authority=ident(approval),bank_evidence=ident(bp),
 meaning='Current representative study windows and exact source masks; historical terrain runner/stage pins unchanged; qualification still open.')
manifest=save('lp_production_manifest_v4.json',doc)
audit=audit_manifest(doc,R,verify_local_assets=True);assert not audit['production_ready'] and not audit['production_authorized']
assert audit['reference_bank_checks'][0]['size_screen']['examples']==7
assert audit['reference_bank_checks'][0]['metadata_eligible_examples']==0
save('READINESS.json',audit)
save('REPORT.json',dict(approval=ident(approval),bank_report=ident(bp),manifest=ident(manifest),readiness=ident(O/'READINESS.json'),
  source_count=8,screened_count=7,screened_area_km2=float(total),new_qualified_examples=0,layouts=0,new_admission_km2=0))
print(json.dumps(dict(screened_count=7,screened_area_km2=float(total),provider_percent=bank_report['size_screen']['provider_percent'],
 regional_sensitivity=bank_report['regional_sensitivity'],production_ready=False),indent=2),flush=True)
