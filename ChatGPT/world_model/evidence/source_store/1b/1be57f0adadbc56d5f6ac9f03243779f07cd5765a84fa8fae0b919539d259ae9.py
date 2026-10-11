"""Measure the approved concept's actual interface with fixed Falls beds."""
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation
from carrand_bounded_job_v1 import ROOT, PKG, load_json, file_identity, write_new_json, run
from carrand_falls_terrain_reader_v1 import FallsTerrain

PROFILE = PKG/'profiles/carrand_estuary_join_v1.json'


def worker(report):
    profile=load_json(PROFILE)
    for row in profile['inputs'].values():
        assert file_identity(ROOT/row['path'])['sha256']==row['sha256']
    approval=load_json(ROOT/profile['inputs']['approval']['path'])
    assert approval['approved']
    review=load_json(ROOT/approval['review']['path'])
    assert file_identity(ROOT/review['payload']['path'])['sha256']==review['payload']['sha256']
    with np.load(ROOT/review['payload']['path'],allow_pickle=False) as f:
        a={k:f[k] for k in f.files}
    falls=FallsTerrain(ROOT/review['inputs']['falls_terrain']['path'])
    e,n=np.meshgrid(a['east_km'],a['north_km'])
    sampled=falls.sample(e,n)
    old=sampled['kind']==1
    proposed=a['proposed']
    edges=[]
    for di,dj in ((0,1),(1,0)):
        y0,x0=np.nonzero(old[:-di or None,:-dj or None]&proposed[di:,dj:])
        edges.extend((int(y),int(x),int(y+di),int(x+dj)) for y,x in zip(y0,x0))
        y0,x0=np.nonzero(proposed[:-di or None,:-dj or None]&old[di:,dj:])
        edges.extend((int(y+di),int(x+dj),int(y),int(x)) for y,x in zip(y0,x0))
    edges=np.asarray(edges,dtype=int)
    oy,ox,py,px=edges.T
    oldbed=sampled['solid_m'][oy,ox]
    newbed=-a['depth_m'][py,px]
    delta=newbed-oldbed
    edge_en=np.c_[e[oy,ox],n[oy,ox],e[py,px],n[py,px]]
    payload=report.parent/'CARRAND_ESTUARY_JOIN_DIAGNOSTIC_v1.npz'
    with payload.open('xb') as f:
        np.savez_compressed(f,edge_indices=edges,edge_en_km=edge_en,old_bed_m=oldbed,new_bed_m=newbed,bed_change_m=delta,old_water_m=sampled['water_m'][oy,ox])
    missing=a['wet']&~old&~proposed
    near=binary_dilation(proposed)&missing
    ranges=lambda v:[float(np.min(v)),float(np.median(v)),float(np.max(v))]
    checks=dict(approval_bound=True,accepted_grid_beds_unchanged=np.array_equal(a['depth_m'][old],sampled['depth_m'][old]),interfaces_found=len(edges)>0,all_new_beds_finite=np.isfinite(newbed).all())
    checks={k:bool(v) for k,v in checks.items()}
    record=dict(schema='carrand-estuary-join-diagnostic-v1',passed=all(checks.values()),inputs=profile['inputs'],checks=checks,payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),measurements=dict(edge_pairs=len(edges),old_water_range_m=ranges(sampled['water_m'][oy,ox]),old_bed_range_m=ranges(oldbed),new_bed_range_m=ranges(newbed),new_minus_old_bed_range_m=ranges(delta),absolute_bed_change_percentiles_m=np.percentile(np.abs(delta),[50,90,95,99,100]).tolist(),unrepresented_wet_cells=int(missing.sum()),unrepresented_adjacent_to_proposal=int(near.sum()),largest_jump_edge_en_km=edge_en[int(np.argmax(np.abs(delta)))].tolist()),scope='Adjacent 1 km overview samples, not the exact subcell interface. Mean-sea zero is a design datum; water-surface and final joins remain unresolved. This diagnostic does not alter any accepted payload.')
    write_new_json(report.parent/'CARRAND_ESTUARY_JOIN_DIAGNOSTIC_v1.json',record)
    write_new_json(report,record)


if __name__=='__main__':
    raise SystemExit(run(__file__,PROFILE,worker,extra_sources=(Path(__file__).with_name('carrand_falls_terrain_reader_v1.py'),)))
