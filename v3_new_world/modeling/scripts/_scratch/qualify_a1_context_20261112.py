"""Measure retained reference context and Uruguay holds without altering sources.
REUSE CHECK: v4 source frames, existing approved masks and full Uruguay flags.
Statistics describe source support, never certify geology or calibrated rates.
"""
from pathlib import Path
from collections import defaultdict
import argparse,hashlib,json,sys,traceback
import numpy as np
import rasterio
from rasterio.transform import Affine
from rasterio.warp import reproject,Resampling
from scipy.ndimage import label,binary_erosion,distance_transform_edt
from pyproj import Geod,Transformer
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
sys.excepthook=lambda k,v,t:(O/'FAILURE.txt').write_text(''.join(traceback.format_exception(k,v,t)),encoding='utf-8')
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
inputs={}
def bound(r):
 p=Path(r['path']);p=p if p.is_absolute() else R/p
 h=sha(p);assert h==r['sha256'];inputs[p.relative_to(R).as_posix()]=h;return p
def ident(p):return dict(path=p.relative_to(R).as_posix(),sha256=sha(p))
def save(name,x):p=O/name;p.write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8');return p
def arrays(p):
 with np.load(p) as a:return {k:a[k] for k in a.files}
def components(m):
 g,n=label(m,np.ones((3,3),bool));s=np.sort(np.bincount(g.ravel())[1:])[::-1]
 return dict(count=int(n),largest_km2=float(s[0]/1600) if n else 0,top10_km2=(s[:10]/1600).tolist())
def pct(a):return np.percentile(a,[5,50,95]).tolist() if len(a) else []
bp=B/'bi12r2/out/BANK_REPORT.json';bank=read(bp);inputs[bp.relative_to(R).as_posix()]=sha(bp)
metrics=[]
for row in bank['sources']:
 if row['id'] in ('uruguay_lomadas','nz_southland_downs'):continue
 frames=[]
 for index,f in enumerate(row['frames']):
  p=bound(f['source']);m=arrays(bound(f['mask']))[f['mask_key']].astype(bool)
  if p.suffix=='.npz':
   a=arrays(p);z=a[f['height_key']];valid=a.get('valid',np.isfinite(z))
  else:
   with rasterio.open(p) as ds:z=ds.read(1);valid=ds.read_masks(1)>0
  core=m.copy()
  if 'roles' in f:core&=arrays(bound(f['roles']))[f['role_key']]==1
  assert np.isfinite(z[valid]).all() and np.all(valid[m])
  safe=core&binary_erosion(valid,np.ones((3,3),bool))
  gy,gx=np.gradient(z.astype(float),25);slope=np.degrees(np.arctan(np.hypot(gx,gy)))
  blocks={}
  for cells in (40,200):
   rows=[]
   for y in range(0,z.shape[0]-cells+1,cells):
    for x in range(0,z.shape[1]-cells+1,cells):
     sl=np.s_[y:y+cells,x:x+cells];v=valid[sl];k=core[sl]
     if not v.all() or not k.any():continue
     zz=z[sl];p05,p95=np.percentile(zz,[5,95])
     rows.append(dict(y=y,x=x,core_cells=int(k.sum()),candidate_cells=int(m[sl].sum()),
       relief_p95_minus_p05_m=float(p95-p05),range_m=float(zz.max()-zz.min()),
       core_height_p05_p50_p95_m=pct(zz[k])))
   file=save(row['id']+f'_frame{index}_{cells*25}m_blocks.json',rows)
   blocks[str(cells*25)]=dict(count=len(rows),relief_p05_p50_p95_m=pct([r['relief_p95_minus_p05_m'] for r in rows]),
     core_fraction_p05_p50_p95=pct([r['core_cells']/(cells*cells) for r in rows]),evidence=ident(file),
     meaning='Fully observed source neighborhoods intersecting the retained core. Context may include held cells; those cells are not training samples or qualified core.')
  frame=dict(index=index,source=f['source'],mask=f['mask'],candidate_km2=int(m.sum())/1600,
    core_km2=int(core.sum())/1600,candidate_components=components(m),
    core_elevation_p05_p50_p95_m=pct(z[safe]),core_slope_p05_p50_p95_deg=pct(slope[safe]),
    blocks=blocks,complete_catchment_claim=False,
    boundary_core_cells=int((core&~binary_erosion(valid,np.ones((3,3),bool))).sum()))
  if row['id'].startswith('campina_'):
   roles=arrays(bound(f['roles']))[f['role_key']]
   frame['roles']={str(code):dict(area_km2=int((m&(roles==code)).sum())/1600,
    height_p05_p50_p95_m=pct(z[m&(roles==code)])) for code in range(1,5)}
  frames.append(frame)
 metrics.append(dict(id=row['id'],frames=frames))
# Existing Uruguay full-frame flags retain their original values and thresholds.
lp=B/'lc12/out/REPORT.json';land=next(r for r in read(lp)['sources'] if r['id']=='uruguay_lomadas')
p=bound(dict(path=land['path'],sha256=land['sha256']));a=arrays(p);valid=a['valid'];coverage=a['image_coverage'];z=a['height_m'];t=Affine(*land['transform'][:6]);crs=land['crs_wkt']
mr=B/'uruguay_final_mask_r2_20261111/out/REPORT.json';mreport=read(mr)
mp=bound(dict(path=(B/'uruguay_final_mask_r2_20261111/out/proposal_masks.npz').relative_to(R).as_posix(),sha256=mreport['masks_sha256']));masks=arrays(mp)
keys=['2015_other_cover_150m_or_unmapped','ponds_canals_civil_works_100m','mapped_roads_100m','urban_250m','coherent_dark_1000m2_75m','fine_bright_75m','manual_concern_100m','imagery_boundary_100m']
candidate=valid&coverage;removed={}
for k in keys:removed[k]=int((candidate&masks[k]).sum())/1600;candidate&=~masks[k]
fr=B/'uruguay_final_features_r2_20261111/out/REPORT.json';q=read(fr);bbox=q['bbox_wgs84']
# Cell-corner containment in the actual saved feature-query box. Outside the
# queried area, absence of mapped objects cannot be treated as a clean screen.
yy,xx=np.indices((valid.shape[0]+1,valid.shape[1]+1));lon,lat=Transformer.from_crs(crs,4326,always_xy=True).transform(t.c+xx*25,t.f-yy*25)
corners=(lon>=bbox[0])&(lon<=bbox[2])&(lat>=bbox[1])&(lat<=bbox[3])
query=corners[:-1,:-1]&corners[1:,:-1]&corners[:-1,1:]&corners[1:,1:]
removed['outside_saved_feature_query']=int((candidate&~query).sum())/1600
screened=candidate&query
# Give the retained original 18 km source frame every possible benefit in an
# upper bound: count its entire area, even overlaps and unscreened cells.
registered=read(B/'a1_selection_confirmation_20261112/out/APPROVAL.json')['registered_frames']
old=next(f for f in registered if f['frame_id']=='uruguay_lomadas_original')
oldp=bound(dict(path=old['grid_path'],sha256=old['grid_sha256']));oldz=arrays(oldp)[old['height_key']]
old_optimistic=oldz.size/1600
positive_hold=masks['ponds_canals_civil_works_100m']|masks['mapped_roads_100m']|masks['urban_250m']|masks['coherent_dark_1000m2_75m']|masks['fine_bright_75m']|masks['manual_concern_100m']
generous=(valid&~positive_hold)
# Actual additional observed cells from the other retained frame are diagnosed
# by cell-centre registration only, not silently used to resample source heights.
oldvalid=np.isfinite(oldz).astype('uint8');dest=np.zeros(valid.shape,'uint8')
reproject(oldvalid,dest,src_transform=Affine(*old['transform'][:6]),src_crs=old['crs_wkt'],dst_transform=t,dst_crs=crs,resampling=Resampling.nearest,num_threads=1)
old_extra=dest.astype(bool)&~valid
up=dict(numeric_km2=int(valid.sum())/1600,image_supported_km2=int((valid&coverage).sum())/1600,
  sequential_removed_km2=removed,existing_holds_survivor_km2=int(candidate.sum())/1600,
  query_supported_survivor_km2=int(screened.sum())/1600,shortfall_to_1000_km2=max(0,1000-int(screened.sum())/1600),
  candidate_components=components(screened),saved_feature_query_bbox_wgs84=bbox,
  generous_numeric_minus_positive_holds_km2=int(generous.sum())/1600,
  original_frame_gross_km2=old_optimistic,
  deliberately_double_counted_upper_bound_km2=int(generous.sum())/1600+old_optimistic,
  original_frame_extra_cellcentre_support_km2=int(old_extra.sum())/1600,
  actual_old_frame_support_union_km2=int((valid|dest.astype(bool)).sum())/1600,
  old_frame_registration_limitation='Cell-centre coverage diagnosis only; no height merger or native identity replacement.',
  allowed_sample_minimum_km2=1000,qualifies=bool(screened.sum()/1600>=1000),
  holds_reused=keys,source=ident(p),prior_masks=ident(mp),feature_query=ident(fr),legacy_frame=ident(oldp),
  limitation='Thresholds were reused without tuning. Quality-held or unobserved terrain is not counted as qualified neighboring context.')
mask=O/'uruguay_reference_screen.npz';np.savez_compressed(mask,candidate=screened,existing_holds_survivor=candidate,feature_query_coverage=query,legacy_extra_coverage=old_extra)
up['screen']=ident(mask)
spanish=[r for r in bank['sources'] if r['id'].startswith('campina_')]
centres=[((r['bbox_wgs84'][0]+r['bbox_wgs84'][2])/2,(r['bbox_wgs84'][1]+r['bbox_wgs84'][3])/2) for r in spanish]
distance=Geod(ellps='WGS84').inv(*centres[0],*centres[1])[2]/1000
save('REPORT.json',dict(metrics=metrics,uruguay=up,spanish_frame_centre_separation_km=distance,
 inputs=[dict(path=k,sha256=v) for k,v in sorted(inputs.items())],new_qualified_examples=0,layouts=0,
 interpretation='Numerical evidence for source review; scientific dispositions are recorded separately with regional sources and permitted-use limits.'))
