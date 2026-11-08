"""Read-only coverage census of accepted courses, sections and receiving context.
REUSE CHECK: F95 extraction admission, accepted source/profile/section reports,
native inventory. No new elevation extraction, source footprint or terrain.
"""
from pathlib import Path
import json,hashlib,os,contextlib
root=Path(__file__).resolve().parents[4];ev=root/'ChatGPT/world_model/evidence/LP_R04_20261025'
out=ev/'production_bank_coverage_20261103';work=ev/'_w_pbc_20261103';out.mkdir();work.mkdir()
import numpy as np
from scipy import ndimage
import l3_plains_stage_v95 as F
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
 bank=ev/'source_extent_proposal_20261101_r2';courses=ev/'holistic_profile_scale_check_20261102';sections=ev/'valley_section_review_20261102_r2'
 br,cr,sr=[read(p/'READBACK.json') for p in (bank,courses,sections)]
 assert sha(bank/'source_context.npz')==br['payload_sha256']==cr['source_sha256']
 assert sha(courses/'profiles.npz')==cr['payload_sha256']==sr['course_sha256']
 assert sha(sections/'sections.npz')==sr['payload_sha256']
 rows=[]
 with np.load(bank/'source_context.npz') as b,np.load(courses/'profiles.npz') as c,np.load(sections/'sections.npz') as s:
  for ref in cr['references']:
   k=ref['id'];z=b[k+'_height_m'];m=b[k+'_proposed'];p=c[k+'_path'];iy,ix=p[:,:2].astype(int).T
   # Pad false so even all-valid context edges remain recognized as missing support.
   distance=ndimage.distance_transform_edt(np.pad(m,1))[1:-1,1:-1]*25.
   data,q=F.extract_earth_valley_sections(z,m,p[:,:2],p[:,2],25.)
   for name,a in data.items():assert np.array_equal(a,s[k+'_'+name])
   rows.append(dict(id=k,context_shape=list(z.shape),approved_area_km2=float(m.sum()*.025**2),course_points=len(p),course_length_km=float(p[-1,2]/1000),
    existing_sections_exact=True,complete_2km_lateral_stencils=q['eligible_candidates'],course_fraction_with_2km_stencil=q['eligible_candidates']/len(p),
    approved_footprint_clearance_m_percentiles=np.percentile(distance[iy,ix],[0,10,50,90,100]).tolist(),
    upstream_donor_leaves_approved_footprint=ref['upstream_donor_leaves_approved_footprint'],complete_watershed=False,
    physical_bank_to_divide_coverage='UNPROVEN: stencil width and clearance do not identify geomorphic banks or divides'))
 src=ev/'production_geography_review_20261103';nr=read(src/'READBACK.json');scopes=[]
 with np.load(src/'native_inventory.npz') as d:
  z=d['height_m'];origin=d['origin_yx'];r=d['receivers'].ravel();path=d['receiving_path_yx']-origin
  pathmask=np.zeros(z.shape,bool);pathmask[tuple(path.T)]=True
  # Numerical immediate neighbors identify missing support, never sufficient bank width.
  immediate=ndimage.binary_dilation(pathmask,np.ones((3,3)))
  for key in ('first_shared_receiving_catchment','parent_tributary','raw_ocean_catchment'):
   mask=d[key];edge=mask&~ndimage.binary_erosion(mask,np.ones((3,3)));ids=np.flatnonzero(edge);q=r[ids];exitids=ids[(q>=0)&~mask.ravel()[np.maximum(q,0)]]
   pids=np.flatnonzero(pathmask&mask);targets=r[pids];cross=pids[(targets>=0)&~mask.ravel()[np.maximum(targets,0)]]
   adjacent=ndimage.binary_dilation(pathmask&mask,np.ones((3,3)))&~mask
   scopes.append(dict(id=key,native_cells=int(mask.sum()),native_route_cells_inside=int(len(pids)),native_route_cells_outside=int(np.sum(pathmask&~mask)),
    immediate_route_neighbors_outside=int(adjacent.sum()),downstream_route_crossings=(np.column_stack(np.divmod(cross,z.shape[1]))+origin).tolist(),
    outgoing_d8_boundary_edges=int(len(exitids)),protected_route_neighbor_cells=int(np.sum(immediate&d['protect'])),
    fine_bank_coverage_qualified=False,reason='Coarse upstream closure ends at cut; opposite/downstream banks and fine profile not certified'))
 report=dict(status='COVERAGE_GAPS_MEASURED_NO_TERRAIN_CHANGE',source_references=rows,native_scopes=scopes,
  source_hashes={str(p):sha(p) for p in (bank/'source_context.npz',courses/'profiles.npz',sections/'sections.npz',src/'native_inventory.npz')},
  terrain_attempts=0,layouts=0,physical_steps=0,limitations=['A truncated Earth source course can remain valid local morphology guidance; it is not a complete watershed template.',
  'Neither the six approved sources nor the target catchment masks prove complete receiving-bank coverage. No new source selection, fixed-width collar or full-ocean generation is implied.',
  'Complete banks must be identified from connected landforms, both sides of each confluence and receiving profile, with authored controls retained.'])
 with (out/'READBACK.json').open('x') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
 print(json.dumps(report),flush=True)
