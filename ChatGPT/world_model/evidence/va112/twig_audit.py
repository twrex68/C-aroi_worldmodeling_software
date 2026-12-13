"""Inspect the stage and downhill path through the largest alpine floor fill."""
import json
import os
from pathlib import Path

import numpy as np
from world_model.evidence.va112.continuous_audit import path_for
from world_model.evidence.va112.growth_audit import identity
from world_model.evidence.wa33.common import dispatch, write
from world_model.obligations import declared


def reach_path(data, record):
    axis=data['axis_m']; z=data['height_m']; nx=len(axis)
    yx=np.rint((path_for(record)[:,::-1]-axis[0])/50.).astype(int)
    mask=np.all((yx>=0)&(yx<nx),axis=1)
    yx=yx[mask]
    unique_step=np.r_[True,np.any(np.diff(yx,axis=0)!=0,axis=1)]
    points=yx[unique_step]
    rows,cols=points.T
    valley=data['valley']; formed=data['formed_m']; datum=data['initial_floor_datum_m']
    planned=datum[rows,cols]; observed=z[rows,cols]; floor=valley[rows,cols]
    records=[dict(x=float(axis[c]),y=float(axis[r]),floormask=bool(valley[r,c]),
                  intended_m=float(datum[r,c]),formed_m=float(formed[r,c]),final_m=float(z[r,c])) for r,c in points]
    receiver=data['receiver'].ravel()
    head=int(rows[-1]*nx+cols[-1]); track=[head]
    while receiver[track[-1]]>=0:track.append(int(receiver[track[-1]]))
    rr,cc=np.unravel_index(track,z.shape)
    return dict(reach=record['i'],samples=records,
                breaks_in_floor=int(np.count_nonzero(floor[1:]&~floor[:-1])),
                maximum_formed_upstream_step_m=float(np.diff(formed[rows,cols]).max()),
                maximum_final_upstream_step_m=float(np.diff(observed).max()),
                maximum_final_reverse_step_m=float(max(0.,-np.diff(observed).min())),
                maximum_planned_upstream_step_m=float(np.diff(planned).max()),
                head_raw_route_first_points_xy=np.column_stack((axis[cc[:18]],axis[rr[:18]])).tolist(),
                head_raw_route_outlet_xy=[float(axis[cc[-1]]),float(axis[rr[-1]])])


def main(args):
    assert declared.record()['declaration']['no_world_region']
    base=Path(os.environ.get('CEAROI_VA_INPUT','F:/LP-terrain/ChatGPT/world_model/evidence/tf111/continuous_r4/out'))
    manifest=base/'TERRAIN.json'
    reports=[]
    for sample in json.loads(manifest.read_bytes())['records']:
        if sample['family'] != 'sharp_alpine':continue
        path=Path(sample['file']['path'])
        assert path.parent == base.resolve() and identity(path)==sample['file']['sha256']
        with np.load(path) as data:
            reports.append(dict(core_half_m=sample['core_half_m'],
                                reaches=[reach_path(data,record) for record in sample['network_records'] if record['i'] in (18,22,55) and (record['i']==22 or sample['core_half_m']==12800.)]))
    write(args.out/'REACHES.json',dict(source=str(manifest),records=reports))


if __name__ == '__main__':
    dispatch(main)
