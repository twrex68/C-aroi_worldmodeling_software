"""Sample the lake-relative grade on the channel drainage edges touching 24/74 and verify joins."""
import argparse
import json
import os
from pathlib import Path
import traceback
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from cearoi_metric_v1 import gc_km
from world_model.lp_channel_stage_profiles import sample_receiver
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent
BOX=[2304,7104,2400,7200]
HALO=[2303,7103,2401,7201]
GRADE=HERE.parent/'cg27/stages_r2/out/STAGES.json'
GRADE_SHA='8ea567f3bb6d1696a82db07141c7d1cccde8bf27aa8f79cbe5746c55e4dce442'


def inside(pt,box):
    return box[0]<=pt[0]<box[2] and box[1]<=pt[1]<box[3]


def build(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',HALO,root=root)
    checked_sha(GRADE,GRADE_SHA)
    meta=load_json(GRADE)
    net=GRADE.with_name('NETWORK.npz')
    checked_sha(net,meta['network_sha256'])
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    world=NativeTransform.from_json(root/TRANSFORM)
    with np.load(net,allow_pickle=False) as archive:
        location=archive['native_yx']; receivers=archive['receiver_yx']; fractions=archive['stage_fraction']; terminals=archive['terminal_ocean_yx']
    index={tuple(p):i for i,p in enumerate(location)}
    targets={tuple(r['native_yx']):r for r in meta['channels']}
    nodes=sorted({key for key in index if inside(key,BOX)} | targets.keys())
    arrays=[]; ranges=[]; downstream=[]; slices={}; offset=0; end_heads={}
    for source in nodes:
        i=index[source]
        target=tuple(receivers[i])
        assert inside(source,HALO) and inside(target,HALO)
        if target in index:
            lower=fractions[index[target]]
        else:
            assert np.array_equal(target,terminals[i])
            lower=0.
        a,b=world.latlon(*source),world.latlon(*target)
        data=sample_receiver(a,b,fractions[i],lower)
        slices[source]=data
        end_heads[source]=target
        arrays.append(data)
        ranges.append((offset,offset+len(data)))
        downstream.append(target)
        offset+=len(data)
    path=out/'HYDRAULIC_PROFILES.npz'
    np.savez_compressed(path,source_yx=np.asarray(nodes,dtype=np.int32),receiver_yx=np.array(downstream,dtype=np.int32),
                        station_offsets=np.array(ranges),station=np.concatenate(arrays))
    with np.load(path,allow_pickle=False) as read:
        recovered=read['station']
        ids=read['source_yx']
        links=read['receiver_yx']
        limits=read['station_offsets']
    max_delta=0.; sea=0; shared=0
    for p,q,(lo,hi) in zip(ids,links,limits):
        key=tuple(p); target=tuple(q)
        arr=recovered[lo:hi]
        chain,lat,lon,head=arr.T
        spacing=1000*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:])
        assert np.max(np.abs(spacing-np.diff(chain)))<0.01 and chain[0]==0 and np.all(np.diff(head)<0)
        assert np.allclose(spacing[:-1],50.,rtol=0,atol=.01) and 0<spacing[-1]<=50.01
        assert head[0]==fractions[index[key]]
        if key in targets:
            assert head[0]==targets[key]['stage_fraction']
        if target in slices:
            assert np.array_equal(arr[-1,1:],slices[target][0,1:])
            shared+=1
        if head[-1]==0:sea+=1
        max_delta=max(max_delta,float(np.max(np.abs(spacing-np.diff(chain)))))
    assert {tuple(r['native_yx']) for r in meta['nested_channels']}<=set(nodes) and set(targets)<=set(nodes)
    return dict(status='PASS',canonical_reference='planet_mean_sea_level_m',columns=['local_chainage_m','lat_deg','lon_deg','stage_fraction'],
                stage_m='stage_fraction times the positive lake level in metres above the fixed 0 m sea',signed_55=len(targets),
                native_drawn_channel_edges=len(nodes),joined_receiver_edges=shared,terminal_marine_edges=sea,
                station_records=len(recovered),maximum_station_length_error_m=max_delta,
                represented_flow_edge_length_km=float(sum(a[-1,0] for a in arrays)/1000),
                grade_sha256=GRADE_SHA,source_network_sha256=meta['network_sha256'],payload=file_identity(path),
                bed_heights_generated=0)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(parents=True,exist_ok=True)
    try: report=build(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
    (a.out/'WATER.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
