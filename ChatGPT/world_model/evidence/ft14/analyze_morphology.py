"""Read-only attribution of the held morphology; no constructor or rendering.

Compare baseline D8 directions against saved witness/raw directions, and locate
where the requested initial field lies outside its closed feasible intervals.
These diagnostics describe this fixed candidate, not new acceptance thresholds.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).parent
try:
    import numpy as np
    import cearoi_metric_v1 as M
    read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
    c=D/'candidate_r1/out';state=read(c/'REPORT.json');entry=read(c/'journal/commit-000001.json')
    keys=('baseline_m','initial_m','height_m','requested_initial_delta_m','initial_lower_m','initial_upper_m',
        'feasibility_floor_m','cut_upper_m','initial_witness_receiver','witness_receiver','receiver','measurement_mask')
    with np.load(c/'journal'/entry['blob']['path'],allow_pickle=False) as f:arr={k:f[k] for k in keys}
    frame=state['profile']['metric_frame'];h,w=arr['baseline_m'].shape
    dy=float(np.float32(frame['dlat_deg']*M.KM_PER_DEG))*1000
    lat=frame['lat_n']-(np.arange(h)+.5)*frame['dlat_deg']
    dx=(frame['dlon_deg']*M.KM_PER_DEG*np.cos(np.radians(lat))).astype(np.float32).astype(float)*1000
    mask=arr['measurement_mask'];n=int(mask.sum());base=arr['baseline_m'];initial=arr['initial_m'];final=arr['height_m']
    count={k:0 for k in ('requested_below_closed_initial_lower','requested_above_closed_initial_upper',
        'initial_at_closed_lower','initial_at_closed_upper','final_at_closed_lower','final_at_closed_upper')}
    sums={k:0. for k in ('requested_mean','initial_change_mean','requested_square','initial_change_square')}
    dirs=[(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
    hist={name:{str(d):0 for d in dirs} for name in ('baseline_raw','initial_witness','final_witness','final_raw')}
    same={name:0 for name in ('initial_witness','final_witness','final_raw')};baseline_terminals=0
    for y0 in range(1,h-1,64):
        y1=min(y0+64,h-1);sl=(slice(y0,y1),slice(1,w-1));m=mask[sl]
        bb=base[sl].astype(float);ii=initial[sl].astype(float);ff=final[sl].astype(float);delta=arr['requested_initial_delta_m'][sl]
        wish=(bb+delta).astype(np.float32);lo=arr['initial_lower_m'][sl];hi=arr['initial_upper_m'][sl]
        count['requested_below_closed_initial_lower']+=int(np.count_nonzero(m&(wish<lo)))
        count['requested_above_closed_initial_upper']+=int(np.count_nonzero(m&(wish>hi)))
        count['initial_at_closed_lower']+=int(np.count_nonzero(m&(ii==lo)))
        count['initial_at_closed_upper']+=int(np.count_nonzero(m&(ii==hi)))
        count['final_at_closed_lower']+=int(np.count_nonzero(m&(ff==arr['feasibility_floor_m'][sl])))
        count['final_at_closed_upper']+=int(np.count_nonzero(m&(ff==arr['cut_upper_m'][sl])))
        sums['requested_mean']+=float(delta[m].sum());sums['initial_change_mean']+=float((ii-bb)[m].sum())
        sums['requested_square']+=float(np.sum(delta[m]**2));sums['initial_change_square']+=float(np.sum((ii-bb)[m]**2))
        yy=np.arange(y0,y1)[:,None];xx=np.arange(1,w-1)[None,:];best=np.full(bb.shape,-1.);br=np.full(bb.shape,-1,np.int32)
        for sy,sx in dirs:
            neighbor=base[y0+sy:y1+sy,1+sx:w-1+sx];length=np.hypot(sy*dy,sx*dx[y0:y1,None]);slope=(bb-neighbor)/length
            take=(neighbor<bb)&(slope>best);best[take]=slope[take];target=np.broadcast_to((yy+sy)*w+xx+sx,bb.shape);br[take]=target[take]
        baseline_terminals+=int(np.count_nonzero(m&(br<0)))
        for name,key in (('baseline_raw',None),('initial_witness','initial_witness_receiver'),('final_witness','witness_receiver'),('final_raw','receiver')):
            rr=br if key is None else arr[key][sl];valid=m&(rr>=0);ty,tx=np.divmod(rr,w);ry=ty-yy;rx=tx-xx
            for direction in dirs:hist[name][str(direction)]+=int(np.count_nonzero(valid&(ry==direction[0])&(rx==direction[1])))
            if key is not None:same[name]+=int(np.count_nonzero(m&(br>=0)&(rr==br)))
    assert not mask[[0,-1],:].any() and not mask[:,[0,-1]].any()
    fraction={k:v/n for k,v in count.items()};moment={k:v/n for k,v in sums.items()}
    record=dict(passed=True,cells_compared=n,baseline_interior_terminals=baseline_terminals,
        interval_counts=count,interval_fractions=fraction,initial_change_moments=moment,directions=hist,
        same_as_baseline_counts=same,same_as_baseline_fractions={k:v/n for k,v in same.items()},
        phase_measurements=state['measurements'],source_blob_sha256=entry['blob']['sha256'],
        terrain_generated=False,layout_rendered=False,thresholds_changed=False,
        interpretation_limit='Closed-interval saturation and direction agreement localize constraints; they do not prove a unique cause or an optimal alternative.')
    (a.out/'MORPHOLOGY.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
