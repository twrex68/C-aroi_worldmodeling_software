"""Reopen saved bed arrays and independently verify locality and preservation."""
from pathlib import Path
import numpy as np
from scipy import ndimage
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from carrand_falls_terrain_reader_v1 import FallsTerrain

PROFILE=PKG/'profiles/carrand_estuary_transition_verify_v1.json'


def arrays(ref):
    path=ROOT/ref['path']
    assert file_identity(path)['sha256']==ref['sha256']
    with np.load(path,allow_pickle=False) as f:return {k:f[k] for k in f.files}


def worker(report):
    p=load_json(PROFILE)
    for ref in p['inputs'].values():assert file_identity(ROOT/ref['path'])['sha256']==ref['sha256']
    control=load_json(ROOT/p['inputs']['transition']['path']);a=arrays(control['payload'])
    approval=load_json(ROOT/control['inputs']['approval']['path'])
    assert approval['approved']
    review=load_json(ROOT/approval['review']['path']);original=arrays(review['payload'])
    fixed=FallsTerrain(ROOT/review['inputs']['falls_terrain']['path'])
    e,n=np.meshgrid(a['east_km'],a['north_km']);old=fixed.sample(e,n);held=old['kind']==1
    new=a['wet']&~held&~a['unsupported_water'];change=a['proposed']&(a['bed_m']!=a['base_bed_m'])
    checks={}
    checks['approval_exact_control_and_plate']=approval['review']==p['inputs']['approved_review'] and approval['plate']==review['plate']
    checks['saved_beds_float64']=a['bed_m'].dtype==np.float64
    checks['grid_and_wet_mask_exact']=np.array_equal(a['east_km'],original['east_km']) and np.array_equal(a['north_km'],original['north_km']) and np.array_equal(a['wet'],original['wet'])
    checks['fixed_falls_bed_exact']=np.array_equal(a['bed_m'][held],old['solid_m'][held])
    checks['fixed_falls_water_exact']=np.array_equal(a['accepted_water_m'][held],old['water_m'][held])
    checks['accepted_islands_dry']=not a['wet'][old['kind']==2].any() and np.isnan(a['bed_m'][old['kind']==2]).all()
    checks['dry_land_excluded']=np.isnan(a['bed_m'][~a['wet']]).all()
    checks['new_beds_submerged_in_design_datum']=np.isfinite(a['bed_m'][new]).all() and np.all(a['bed_m'][new]<0)
    checks['upstream_gaps_held_unsupported']=int(a['unsupported_water'].sum())==5 and np.isnan(a['bed_m'][a['unsupported_water']]).all()
    checks['estuary_gaps_identified']=int(a['missing_before'].sum())==93
    outside=a['proposed']&~a['transition_band']
    checks['approved_channel_outside_join_exact']=np.array_equal(a['bed_m'][outside],-original['depth_m'][outside])
    radius=control['parameters']['join_width_km'];card=np.array([[0,1,0],[1,1,1],[0,1,0]],bool)
    allowed=a['wet']&~a['unsupported_water'];reachable=held.copy()
    for _ in range(int(radius)-1):reachable|=ndimage.binary_dilation(reachable,structure=card)&allowed
    checks['all_changes_reachable_within_four_cardinal_km']=not np.any(change&~reachable)
    checks['reported_change_count_matches']=int(change.sum())==control['measurements']['approved_estuary_cells_changed']
    # Follow every saved donor chain to its held endpoint, proving locality
    # without relying on the producer's priority-queue implementation.
    distance=a['wet_path_distance_km'];donor=a['donor_flat'];width=a['wet'].shape[1]
    paths_ok=True;donor_levels=[]
    for y,x in zip(*np.nonzero(a['transition_band'])):
        origin=int(donor[y,x]);oy,ox=divmod(origin,width)
        if not held[oy,ox]:paths_ok=False;break
        donor_levels.append(old['water_m'][oy,ox]);yy,xx=int(y),int(x)
        for _ in range(int(distance[y,x])):
            parents=[]
            for dy,dx in ((-1,0),(0,-1),(0,1),(1,0)):
                py,px=yy+dy,xx+dx
                if 0<=py<distance.shape[0] and 0<=px<width and allowed[py,px] and donor[py,px]==origin and distance[py,px]==distance[yy,xx]-1:parents.append((py,px))
            if not parents:paths_ok=False;break
            yy,xx=parents[0]
        if (yy,xx)!=(oy,ox):paths_ok=False
    checks['every_donor_has_contiguous_water_path']=paths_ok
    checks['only_terminal_fixed_water_used']=bool(donor_levels) and max(abs(float(x)) for x in donor_levels)<1
    blend=a['transition_band'];endpoint=a['base_bed_m'].ravel()[a['donor_flat'][blend]];candidate=a['bed_m'][blend];baseline=a['filled_bed_m'][blend]
    checks['blend_introduces_no_overshoot']=np.all(candidate>=np.minimum(endpoint,baseline)-1e-12) and np.all(candidate<=np.maximum(endpoint,baseline)+1e-12)
    checks['plate_file_matches_control']=file_identity(ROOT/control['plate']['path'])['sha256']==control['plate']['sha256']
    checks={k:bool(v) for k,v in checks.items()}
    write_new_json(report,dict(passed=all(checks.values()),checks=checks,measurements=dict(fixed_falls_samples=int(held.sum()),fixed_island_samples=int((old['kind']==2).sum()),filled_estuary_samples=int(a['missing_before'].sum()),modified_estuary_samples=int(change.sum()),unchanged_approved_estuary_samples=int((a['proposed']&~change).sum()),max_terminal_donor_surface_m=max(float(x) for x in donor_levels)),scope='Independent saved-array locality/preservation verification on the 1 km design grid. Does not approve the new join, certify subcell continuity or solve flow/tides.'))


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('carrand_falls_terrain_reader_v1.py'),)))
