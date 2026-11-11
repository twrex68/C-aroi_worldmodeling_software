"""Inspect retained source support and plan a bounded same-frame supplement.
REUSE: district_uruguay_cog_plan_20261110.py binds native index polygons;
district_cog_samples_20261111_r8.py consumes the resulting existing schema.
No source heights or accepted masks are altered and no layout is rendered.
"""
from pathlib import Path
import json,sys,hashlib
import numpy as np
import rasterio
from rasterio.warp import transform_geom
from rasterio.features import bounds
from scipy.ndimage import binary_erosion
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025';O=B/'district_qualification_native_20261111/out';O.mkdir();O.with_name('work').mkdir();sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));prior=read(B/'district_uruguay_lomadas_expanded_20261110/out/uruguay_lomadas_expanded.READBACK.json');plan=read(B/'district_uruguay_cog_plan_20261110/out/uruguay_lomadas_expanded.PLAN.json');sid=prior['id']
with rasterio.open(R/prior['grid']) as ds:z=ds.read(1);valid=ds.read_masks(1)>0;t=ds.transform;crs=ds.crs
with np.load(B/'district_uruguay_lomadas_expanded_20261110/out/uruguay_lomadas_expanded_support.npz') as f:owner=f['source_index']
assert np.array_equal(owner>0,valid)
good=[(i+1,a) for i,a in enumerate(prior['source_files']) if a.get('contributed_cells',0)>0];assert len(good)==60
assert all(a['native_step_upper_m']==2.5 and a['used_overview_factor']==1 and not a['overview_factors'] and a['native_tags']['AREA_OR_POINT']=='Point' for i,a in good)
lc=read(B/'district_priority_landcover_r3_20261111/out/REPORT.json')['results'][0]
with np.load(R/lc['path']) as f:land=np.isin(f['cover'],[30,40])&~f['water']&~f['built']&~f['wetland']
clean=binary_erosion(valid&land,iterations=2);seams=[]
for axis in [0,1]:
 a=(slice(0,-1),slice(None)) if axis==0 else (slice(None),slice(0,-1));c=(slice(1,None),slice(None)) if axis==0 else (slice(None),slice(1,None));m=clean[a]&clean[c];different=m&(owner[a]!=owner[c]);same=m&(owner[a]==owner[c]);delta=np.abs(z[a]-z[c]);pairs=owner[a].astype('int64')*1000+owner[c]
 for label,mask in [('cross_source',different),('within_source',same)]:seams.append(dict(axis=axis,kind=label,edges=int(mask.sum()),absolute_jump_percentiles_m=np.percentile(delta[mask],[50,90,95,99,100]).tolist()))
known={a['tile_id'] for i,a in good};choices=[]
for asset in plan['assets'][sid]:
 if asset['tile_id'] in known:continue
 x0,y0,x1,y1=bounds(transform_geom(4326,crs,asset['source_index_feature']['geometry']));c0=max(0,int((x0-t.c)/25));c1=min(z.shape[1],int(np.ceil((x1-t.c)/25)));r0=max(0,int((t.f-y1)/25));r1=min(z.shape[0],int(np.ceil((t.f-y0)/25)))
 if r0>=r1 or c0>=c1:continue
 patch=np.s_[r0:r1,c0:c1];newland=int((~valid[patch]&land[patch]).sum());pad=np.s_[max(0,r0-60):min(z.shape[0],r1+60),max(0,c0-60):min(z.shape[1],c1+60)];contact=int(valid[pad].sum())
 choices.append(dict(asset=asset,estimated_new_grass_crop_cells=newland,existing_contact_cells=contact,score=newland*(1+min(1,contact/50000))))
choices.sort(key=lambda x:(x['score'],x['asset']['tile_id']),reverse=True);chosen=[x for x in choices if x['existing_contact_cells']>0][:18];assert len(chosen)==18
plan.update(campaign='ChatGPT/world_model/evidence/LP_R04_20261025/district_qualification_supplement_20261111',worker_seconds=400,assets={sid:[x['asset'] for x in chosen]})
(O/'SUPPLEMENT_PLAN.json').write_text(json.dumps(plan,indent=2),encoding='utf-8')
report=dict(native_contributors=len(good),native_spacing_m=2.5,overview_contributors=0,point_registration_verified=True,source_seam_diagnostics=seams,comparison_meaning='Adjacent-cell jumps include real slope; not a co-located residual or absolute-accuracy estimate.',selected_supplement=[{k:v for k,v in x.items() if k!='asset'}|dict(tile_id=x['asset']['tile_id']) for x in chosen],selection_basis='Highest estimated missing grass/crop area adjoining retained coverage inside the unchanged approved frame; bbox estimates are not admitted area.',witness_sources=[good[k][1] for k in [0,15,30,45]],layouts=0,terrain_attempts=0)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print({k:report[k] for k in ['native_contributors','overview_contributors','source_seam_diagnostics']})
