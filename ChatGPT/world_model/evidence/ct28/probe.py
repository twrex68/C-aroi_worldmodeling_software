"""Exercise the same relief mapping on two real native-coast fixture widths."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from cearoi_metric_v1 import KM_PER_DEG
from world_model.district_carver import LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256
from world_model.district_descriptors_v5 import generated_metric_summary
from world_model.lp_coast_relief import ROSTER,ROSTER_SHA,fit,sources
from world_model.lp_district_window import grid_window,INPUTS
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(HERE.parent/'co28'))
from check import sea_destinations


def verify(z,water,original,recv,lat,ny,nx,row,ranges,root):
    box=row['native_bbox']
    declared.require_inside('lp',box,root=root)
    z=np.where(np.isfinite(z),z,water)
    dry=np.isnan(water)
    wet=~dry
    edge=np.zeros(dry.shape,bool)
    edge[[0,-1],:]=True
    edge[:,[0,-1]]=True
    assert np.array_equal(z[edge],original[edge]) and np.array_equal(z[wet],original[wet])
    assert np.all(z[wet]==0.) and np.all(z[dry]>0.)
    cls=grid_window(root/INPUTS['partition'][0],'cls',box)
    local=(ny-box[0],nx-box[1])
    masks=AcceptedPlains().window(box)[0]
    assert np.all(masks['accepted_level_plain'][local][dry])
    assert np.all(~masks['reserved_level_plain'][local][dry]) and np.all(cls[local][dry]==12)
    assert np.all(cls[local][wet]==0)
    assert np.all(recv[wet]<0)
    rr=recv.ravel().copy()
    land=np.flatnonzero(dry)
    assert np.all((rr[land]>=0)&(rr[land]<z.size))
    assert np.all(z.ravel()[rr[land]]<z.ravel()[land])
    rr[~dry.ravel()]=np.flatnonzero(wet)
    for _ in range(z.size.bit_length()):
        rr=rr[rr]
    assert wet.ravel()[rr[land]].all()
    pitch=1000*KM_PER_DEG*row['frame']['dlon_deg']*np.cos(np.radians(lat))
    sinks=sea_destinations(z,wet,pitch)
    core=dry.copy()
    core[:21]=core[-21:]=False
    core[:,:21]=core[:,-21:]=False
    metric=generated_metric_summary(z,core,row['frame'])['metrics']
    measured={k:float(metric[k]) for k in ranges}
    failed=[k for k,v in measured.items() if not ranges[k][0]<=v<=ranges[k][1]]
    return dict(shape=list(z.shape),land_cells=int(dry.sum()),marine_stage_cells=int(wet.sum()),exact_edge_samples=int(edge.sum()),
                all_saved_and_raw_paths_reach_sea=True,marine_terminals=sinks,measures=measured,outside=failed,
                area_km2=float(np.sum(dry*pitch[:,None])*50/1.e6))


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    checked_sha(ROOT/LEVEL_PLAIN_PROFILE,LEVEL_PLAIN_PROFILE_SHA256)
    profile=load_json(ROOT/LEVEL_PLAIN_PROFILE)['referee_ranges']
    checked_sha(ROSTER,ROSTER_SHA)
    roster=load_json(ROSTER)
    first=next(r for r in roster['tiles'] if r['id']=='b47_71_04')
    rows=[first,sources()['b44_57_01']]
    checks=[]
    for row in rows:
        blob=ROOT/row['blob']
        checked_sha(blob,row['blob_sha256'])
        with np.load(blob) as f:
            original=np.where(np.isfinite(f['land_height_m']),f['land_height_m'],f['water_surface_m'])
            updated,stats=fit(f['land_height_m'],f['water_surface_m'])
            test=verify(updated,f['water_surface_m'],original,f['receiver'],f['latitude'],f['native_y'],f['native_x'],row,profile,data)
        checks.append(dict(tile_id=row['id'],original_measures=row['measures'],**stats,**test))
    assert len({tuple(c['shape']) for c in checks})==2
    (out/'PROBE.json').write_text(json.dumps(dict(cases=checks,passed=all(not r['outside'] for r in checks)),indent=2)+'\n')
    assert all(not r['outside'] for r in checks)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'): p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        main(args.out)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
