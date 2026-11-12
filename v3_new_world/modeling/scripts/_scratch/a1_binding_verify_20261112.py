"""Independent confirmation recount and optimistic current-path area bound.
Use minimum/maximum filters rather than the producer's binary morphology.
Only USGS losses are charged; every non-USGS admitted cell is credited fully,
so differing CRS frames and non-USGS context joins cannot cause this bound.
"""
from pathlib import Path
import argparse,hashlib,json,sys,traceback
import numpy as np
from scipy.ndimage import minimum_filter,maximum_filter
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,required=True);O=ap.parse_args().out;O.mkdir()
def record_failure(kind,value,tb):
    (O/'FAILURE.txt').write_text(''.join(traceback.format_exception(kind,value,tb)),encoding='utf-8')
sys.excepthook=record_failure
apath=B/'a1_binding_confirmation_20261112/out/APPROVAL.json';a=read(apath);cp=B/'a1_binding_capacity_20261112/out/REPORT.json';c=read(cp)
assert sha(apath)==c['approval_sha256'];by_source={};frames=[]
for r in a['registered_frames']:
    assert sha(R/r['grid_path'])==r['grid_sha256'] and sha(R/r['mask_path'])==r['mask_sha256']
    with np.load(R/r['mask_path']) as f:m=f[r['mask_key']];count=np.count_nonzero(m)
    assert count/1600==r['area_km2'];by_source[r['source_id']]=by_source.get(r['source_id'],0)+count
    frames.append(dict(frame_id=r['frame_id'],cells=int(count),mask_sha256=r['mask_sha256'],grid_sha256=r['grid_sha256']))
for k,v in by_source.items():
    assert abs(v/1600-a['source_areas_km2'][k])<1e-9,(k,v/1600,a['source_areas_km2'][k])
for p in a['plates']:assert sha(R/p['path'])==p['sha256']
target=c['target'];delta=target['maximum_adjacent_row_east_step_change_m']*(target['shape'][1]+1)+max(0,target['east_step_range_m'][1]-50)/2
assert target['north_step_m']<=50 and delta<1
us={'nebraska_loess','kansas_west','georgia_plain','iowa_till'};bounds=[]
for r in a['registered_frames']:
    if r['source_id'] not in us:continue
    with np.load(R/r['mask_path']) as f:m=f[r['mask_key']]
    safe=minimum_filter(m.astype(np.uint8),size=5,mode='constant',cval=0)>0
    envelope=(maximum_filter(safe.astype(np.uint8),size=3,mode='constant',cval=0)>0)&m
    census=next(g for g in c['groups'] if g['source_id']==r['source_id']);assert np.count_nonzero(envelope)/1600==census['axis_aligned_50m_envelope_km2']
    padded=np.pad(envelope.astype(np.int8),1);edges=int(np.abs(np.diff(padded,axis=0)).sum()+np.abs(np.diff(padded,axis=1)).sum())
    # The nearest-safe-centre domain is a union of 25 m squares. A <=50 m
    # target cell expands it by <=25 m, covered by the 3x3 envelope. Row
    # shear contributes at most delta in either axis. Exposed edge strips
    # plus two corner squares per exposed edge overbound that extra area,
    # including holes and disconnected pieces, without clipping to admission.
    upper=(np.count_nonzero(envelope)*625+edges*(25*delta+2*delta*delta))/1e6
    bounds.append(dict(source_id=r['source_id'],admitted_km2=r['area_km2'],envelope_cells=int(envelope.sum()),boundary_edges=edges,shear_expansion_m=delta,optimistic_supported_area_upper_km2=upper))
assert len(bounds)==4
non_us=sum(v for k,v in a['source_areas_km2'].items() if k not in us);upper=sum(r['optimistic_supported_area_upper_km2'] for r in bounds)+non_us
assert upper<target['locator_area_km2']<7774
binding=dict(status='PLANNING_BINDING_BLOCKED_BY_CURRENT_PATH_SUPPORT',world='cearoi',unit='LP-E024 unit-1',global_land_spacing_m=50,bank_approval=dict(path=str(apath.relative_to(R)),sha256=sha(apath)),control_receipt=dict(path='ChatGPT/world_model/evidence/LP_R04_20261025/unit1_50m_support_20261111/out/READBACK.json',sha256=sha(B/'unit1_50m_support_20261111/out/READBACK.json')),producer=dict(path=c['producer'],sha256=c['producer_sha256']),distinct_sources=8,source_frames=len(frames),arrangement_confirmed=False,production_ready=False,launch_authorized=False,blockers=['Current observed-context single-use coverage bound is below basin demand.','Distinct branch IDs do not enforce non-overlap of surrounding physical source support.','Whole-frame holistic helper fills 29418.5 km2; actual selected unit/context support must be explicit.','Palan Sea native-shore registration and complete receiving/course support remain open.'],preserved_historical_profile='ChatGPT/world_model/profiles/worlds/lp/receiving_join_unit1_v1.json')
(O/'BINDING.json').write_text(json.dumps(binding,indent=2)+'\n',encoding='utf-8')
result=dict(passed=True,confirmation_sha256=sha(apath),frames=frames,by_source_km2={k:v/1600 for k,v in by_source.items()},usgs_support_bounds=bounds,non_usgs_credited_without_any_losses_km2=non_us,optimistic_current_path_upper_km2=upper,minimum_shortfall_against_7774_km2=7774-upper,minimum_shortfall_against_control_locator_km2=target['locator_area_km2']-upper,layouts=0,terrain_attempts=0,limitations='This is a bound for v128 quarter-turn observed sampling with its present 5x5 collar and no repeated physical source area, not a revised eligibility rule or universal impossibility theorem. Larger physical distortions or another sampling method need their own fidelity and area proof.')
(O/'REPORT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ('frames','by_source_km2','usgs_support_bounds')}))
