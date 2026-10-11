"""Independent artifact replay; retain accepted depths in their original precision."""
from pathlib import Path
import numpy as np
from carrand_bounded_job_v1 import ROOT,PKG,load_json,file_identity,write_new_json,run
from adopt_saral_feature_cuts_v2 import read,arrays
from carrand_falls_terrain_reader_v1 import FallsTerrain
import inspect_carrand_source_support_v1 as crops
PROFILE=PKG/'profiles/carrand_estuary_verify_v1.json'
def worker(report):
 p=load_json(PROFILE);r=read(p['inputs']['review']);a=arrays(r['payload']);old=arrays(read(p['inputs']['superseded'])['payload']);f=FallsTerrain(ROOT/r['inputs']['falls_terrain']['path']);ee,nn=np.meshgrid(a['east_km'],a['north_km']);v=f.sample(ee,nn);wet=v['kind']==1;island=v['kind']==2;sel=a['proposed'];checks={}
 checks['saved_depth_float64']=a['depth_m'].dtype==np.float64
 checks['all_accepted_sampled_depths_bit_exact']=np.array_equal(a['depth_m'][wet],v['depth_m'][wet])
 checks['approved_islands_dry_and_without_new_depth']=not a['wet'][island].any() and np.isnan(a['depth_m'][island]).all()
 checks['proposal_does_not_claim_any_approved_cell']=not np.any(sel&(v['kind']>0))
 checks['proposal_finite_positive_submerged']=np.isfinite(a['depth_m'][sel]).all() and np.all(a['depth_m'][sel]>0)
 checks['no_dry_cells_receive_depth']=np.isnan(a['depth_m'][~a['wet']]).all()
 # Query every dense guide sample against original native topology, separately
 # from the builder's review-grid nearest lookup.
 y,x=a['guide_native_yx'].T;box=[int(np.floor(y.min()))-2,int(np.ceil(y.max()))+3,int(np.floor(x.min()))-2,int(np.ceil(x.max()))+3]
 cc=crops.member_crops(ROOT/r['inputs']['partition']['path'],'cls',[box])[0];ll=crops.member_crops(ROOT/r['inputs']['partition']['path'],'lake_id',[box])[0];iy=np.rint(y).astype(int)-box[0];ix=np.rint(x).astype(int)-box[2];open_=np.isin(cc[iy,ix],[0,1,2])|(ll[iy,ix]>0)
 outlet=read(r['inputs']['outlet']);po=outlet['patch']['native_origin_yx']
 with np.load(ROOT/r['inputs']['patch']['path']) as z:pw=z['wet_after']
 py=np.rint(y).astype(int)-po[0];px=np.rint(x).astype(int)-po[1];valid=(py>=0)&(py<pw.shape[0])&(px>=0)&(px<pw.shape[1]);open_[valid]=pw[py[valid],px[valid]]
 checks['every_dense_guide_sample_native_open']=open_.all()
 checks['guide_northward_and_positive_distance']=np.all(np.diff(a['guide_en_km'][:,1])>0) and np.all(np.diff(a['guide_chainage_km'])>0)
 checks['depth_family_matches_displayed_range']=a['guide_depth_m'].min()>=35 and 140<=a['guide_depth_m'].max()<=160
 checks['layout_unchanged_from_v2']=np.array_equal(a['guide_en_km'],old['guide_en_km']) and np.array_equal(a['proposed'],old['proposed'])
 prior=read(p['inputs']['superseded']);checks['plate_visual_bytes_unchanged']=r['plate']['sha256']==prior['plate']['sha256']
 error=float(np.max(np.abs(old['depth_m'][wet].astype(float)-v['depth_m'][wet])))
 checks={k:bool(v) for k,v in checks.items()};write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=dict(accepted_bed_sample_cells=int(wet.sum()),accepted_island_sample_cells=int(island.sum()),new_proposal_cells=int(sel.sum()),dense_guide_samples=len(y),guide_length_km=float(a['guide_chainage_km'][-1]),guide_depth_range_m=[float(a['guide_depth_m'].min()),float(a['guide_depth_m'].max())],superseded_float32_max_accepted_depth_error_m=error),scope='Independent saved-array verification and native guide topology. Existing fields/islands preserved at all overview queries; proposed grid is a review design, not finalized joins or hydrology.'))
if __name__=='__main__':raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(crops.__file__),)))
