"""Read-only lower bound on request error from immutable saved real inputs."""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir()
try:
    import numpy as np
    from scipy.spatial import cKDTree
    import cearoi_metric_v1 as M
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    c=a.root/'ChatGPT/world_model/evidence/ft14/candidate_r1/out';state=read(c/'REPORT.json');entry=read(c/'journal/commit-000001.json')
    blob=c/'journal'/entry['blob']['path']
    with blob.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==entry['blob']['sha256']
    with np.load(blob,allow_pickle=False) as f:
        base=f['baseline_m'];delta=f['requested_initial_delta_m'];fixed=f['authored_fixed']|f['context_fixed'];mask=f['measurement_mask']
    frame=state['profile']['metric_frame'];h,w=base.shape;n=base.size
    yy,xx=np.nonzero(fixed);la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
    tree=cKDTree(M.unit_xyz(la,lo));taper_length=state['profile']['context_taper_m']
    search_bound=2*np.sin((taper_length+1)/(2000*M.RADIUS_KM))
    maximum=0.;location=None;violations=0;positive=negative=0;raw_min=float('inf');raw_max=float('-inf')
    for first in range(0,n,65536):
        end=min(n,first+65536);ids=np.arange(first,end);yy,xx=np.divmod(ids,w);locked=fixed.ravel()[ids]
        la=frame['lat_n']-(yy+.5)*frame['dlat_deg'];lo=frame['lon_w']+(xx+.5)*frame['dlon_deg']
        chord,_=tree.query(M.unit_xyz(la,lo),workers=1,distance_upper_bound=search_bound)
        distance=2000*M.RADIUS_KM*np.arcsin(np.clip(chord/2,0,1));t=np.clip(distance/taper_length,0,1);t=t*t*(3-2*t)
        cap=state['profile']['connectivity']['max_initial_adjustment_m']*t;bb=base.ravel()[ids].astype(float)
        rawlo,rawhi=bb-cap,bb+cap;lower=rawlo.astype(np.float32);upper=rawhi.astype(np.float32)
        lower=np.where(lower.astype(float)<rawlo,np.nextafter(lower,np.float32(np.inf)),lower)
        upper=np.where(upper.astype(float)>rawhi,np.nextafter(upper,np.float32(-np.inf)),upper)
        lower[locked]=upper[locked]=base.ravel()[ids][locked]
        wish=(bb+delta.ravel()[ids]).astype(np.float32);wish[locked]=base.ravel()[ids][locked]
        unavoidable=np.maximum(np.maximum(lower.astype(float)-wish,wish.astype(float)-upper),0.)
        violations+=int(np.count_nonzero(unavoidable));positive+=int(np.count_nonzero(wish>upper));negative+=int(np.count_nonzero(wish<lower))
        if float(unavoidable.max())>maximum:
            k=int(np.argmax(unavoidable));maximum=float(unavoidable[k]);location=dict(y=int(yy[k]),x=int(xx[k]),baseline_m=float(bb[k]),request_m=float(wish[k]),lower_m=float(lower[k]),upper_m=float(upper[k]),complete_measurement_support=bool(mask.ravel()[ids[k]]))
        raw_min=min(raw_min,float(delta.ravel()[ids][~locked].min()) if (~locked).any() else raw_min)
        raw_max=max(raw_max,float(delta.ravel()[ids][~locked].max()) if (~locked).any() else raw_max)
    bracket=state['generation']['initial_witness']['error_bracket_m'];actual=state['generation']['initial_witness']['maximum_request_error_m']
    record=dict(passed=True,cells=n,source_blob_sha256=entry['blob']['sha256'],unavoidable_error_lower_bound_m=maximum,
        published_uniform_error_bracket_m=bracket,published_actual_max_error_m=actual,excess_over_bound_m=actual-maximum,
        out_of_bounds_requested_cells=violations,above_bound_cells=positive,below_bound_cells=negative,maximum_location=location,
        original_requested_delta_range_m=[raw_min,raw_max],bounds_alone_determine_saved_bracket=bracket[0]<=maximum<=bracket[1],
        terrain_generated=False,layout_rendered=False,
        interpretation='A per-cell infeasible request supplies an unavoidable error lower bound. Equality with the whole-frame bracket identifies global error coupling, not a claim that all other morphology defects vanish after clipping guidance.')
    (a.out/'BRACKET.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
