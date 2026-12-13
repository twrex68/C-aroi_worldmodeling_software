"""Find exact, separated raised LP-1 receiving faces on the verified ordinary terrain."""

import os
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ph37.carve import load_controls
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE=Path(__file__).resolve().parent


def main(args):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);fields,_=load_controls(store)
    box=fields['bbox'];declared.require_inside('lp',box.tolist(),root=root)
    ordinary=load_json(HERE/'partial_r2/out/TERRAIN.json'); path=store/ordinary['restart']
    assert file_identity(path)==ordinary['identity']
    with np.load(path) as f:
        coord=f['coords']; height=f['height']; code=f['codes']; h,w=map(int,f['subdivision']); tid=int(f['terminal_index'])
    rough=fields['dry']&(fields['rough']==1)
    assert np.all(rough[fields['stamp']]) and not np.any(rough&(fields['signed']!=0))
    assert not np.any(rough[tuple((coord-box[:2]).T)])
    label,n=nd.label(rough); counts=np.bincount(label.ravel())
    peaks=fields['stamp']&rough; known_peak=int(label[tuple(fields['peak_yx']-box[:2])]);assert known_peak
    possible={}
    for k,p in enumerate(coord):
        if k==tid:continue
        r,c=p-box[:2]
        for a,b in ((-1,0),(1,0),(0,-1),(0,1)):
            component=int(label[r+a,c+b])
            if not component:continue
            yy=slice(2,-2) if not a else 0 if a<0 else h-1
            xx=slice(2,-2) if not b else 0 if b<0 else w-1
            grade=height[k,yy,xx];receiver=code[k,yy,xx]
            assert (receiver>0).all()
            chosen=int(np.argmin(grade))+2
            port=dict(existing_native_yx=p.tolist(),raised_dry_neighbor=(p+[a,b]).tolist(),
                      existing_fine_rc=[chosen if not a else yy,chosen if not b else xx],
                      exact_height_m=float(grade.min()),component=component)
            possible.setdefault(component,[]).append(port)
    step=fields['step_km'];ports=[]; owners=[]
    for group in range(1,n+1):
        geom=possible.get(group,[]);best=[]
        for r in sorted(geom,key=lambda a:a['exact_height_m']):
            p=np.asarray(r['existing_native_yx'])
            if all(np.linalg.norm((p-np.asarray(s['existing_native_yx']))*step)>=7.5 for s in best):
                best.append(r)
        owners.append(dict(component=group,native=int(counts[group]),possible_ordinary_contacts=len(geom),selected_ports=len(best),
                           stamp_cells=int(np.count_nonzero(peaks&(label==group)))))
        ports+=best
    write(args.out/'RAISED_PORTS.json',dict(status='PASS' if all(row['selected_ports'] for row in owners) else 'MISSING_RECEIVERS',
          actual_ordinary_terrain=ordinary['identity'],ordinary_census=file_identity(HERE/'overlap_r1/out/INTEGRABLE.json'),
          primary_component=known_peak,all_raised_native=int(rough.sum()),all_stamp_native=int(peaks.sum()),
          component_summary=owners,receiving_faces=ports))


if __name__=='__main__':dispatch(main)
