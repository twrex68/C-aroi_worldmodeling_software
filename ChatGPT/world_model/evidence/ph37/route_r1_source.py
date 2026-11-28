"""Grade the continuous paired terrain to the exact prior fjord-corridor sample."""

import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd

from world_model.evidence.ht35.landform import neighbors
from world_model.evidence.ht35.routing import direction, fill
from world_model.evidence.ph37.carve import load_controls, SECTORS
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
RADIUS_M = 10512070.


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    fields,key=load_controls(store)
    box=fields['bbox']; declared.require_inside('lp',box.tolist(),root=root)
    dry=fields['dry']; signed=fields['signed']; stamp=fields['stamp']; terminal=fields['terminal']
    rows=np.argwhere(dry|terminal); p=rows+box[:2]; cols=tuple(rows.T)
    h,w=map(int,fields['subdivision'])
    stages=[load_json(j) for j in HERE.glob('carve_r*/out/CARVED.json')]
    parts=sorted([s for s in stages if s['source_key']==key],key=lambda s:s['index'])
    assert [s['index'] for s in parts]==list(range(SECTORS))
    shape=(len(p),h,w)
    raw=np.empty(shape,float)
    curves=[]
    for part in parts:
        receipt=part['release']; manifest=store/receipt['manifest']
        assert file_identity(manifest)['sha256']==receipt['sha256']
        records=load_json(manifest)['files']
        curves += [name for name in records if name.endswith('/curved-tributaries.npz')]
        assert file_identity(store/part['restart'])==part['identity']
        with np.load(store/part['restart']) as f:
            np.testing.assert_array_equal(f['coords'],p[f['indices']]);raw[f['indices']]=f['height']
    assert len(curves)==1
    origin=float(fields['terminal_ground']); lat,lon,dy,dx=map(float,fields['chart'])
    ns=RADIUS_M*np.radians(dy); ew=RADIUS_M*np.radians(dx)*np.cos(np.radians(lat-p[:,0]*h*dy))
    tid=int(np.flatnonzero(terminal[cols]).item()); tr,tc=map(int,fields['terminal_rc'])
    valid=np.ones(shape,bool); valid[tid]=False; valid[tid,tr,tc]=True
    end=np.zeros(shape,bool); end[tid,tr,tc]=True
    nb=neighbors(p)
    relative=raw-origin; relative[tid,tr,tc]=0.
    routed=fill(relative,valid,end,nb,ns,ew)
    routed[~valid]=np.nan
    assert np.isfinite(routed[valid]).all()
    routed+=origin
    code=direction(routed,valid,end,nb,ns,ew)
    qat=valid&~end
    assert np.all(code[qat]>0) and not np.any(code[~qat])
    assert routed[tid,tr,tc]==origin and routed[qat].min()>origin
    rg,cg=np.indices((h,w)); ss=((rg+.5)/h-.5,(cg+.5)/w-.5)
    own=signed[cols]; mountain=stamp[cols]
    residual=np.concatenate([(routed[i]-nd.map_coordinates(fields['background'],[q[0]+ss[0],q[1]+ss[1]],order=1)).ravel()
                             for i,q in enumerate(rows) if own[i]])
    bounds=[float(residual.min()),float(residual.max())]
    peak_i=int(np.flatnonzero((p==fields['peak_yx']).all(axis=1)).item())
    summit=float(routed[peak_i,h//2,w//2])
    highest=float(np.nanmax(routed)); summit_cells=int(np.count_nonzero(routed==summit))
    repair=routed-raw
    terrain_ring=abs(fields['stamp_signed_depth'][cols])<=4.
    raw_ring=float(np.max(repair[terrain_ring]))
    rim=float(np.median(routed[terrain_ring]));prominence=summit-rim
    peak_neighborhood=routed[peak_i,h//2-1:h//2+2,w//2-1:w//2+2]
    peak_neighbor_drop=float(summit-peak_neighborhood.min())
    seam=[]; loc={tuple(q):i for i,q in enumerate(p)}
    for i, q in enumerate(p):
        if own[i]!=58 or q[1]!=5663:
            continue
        j=loc.get((q[0],q[1]+1))
        if j is None or own[j]!=59:
            continue
        delta=routed[j,:,0]-routed[i,:,-1]
        rw=int(np.sum(np.isin(code[i,:,-1],[4,6,8])));lw=int(np.sum(np.isin(code[j,:,0],[3,5,7])))
        seam.append(dict(y=int(q[0]),crossing_rx=[rw,lw],absolute_step_m=[float(np.mean(abs(delta))),float(np.max(abs(delta)))]))
    values=dict(signed_heights_relative_to_region_m=bounds,peak_m=summit,highest_m=highest,summit_at_target_cells=summit_cells,
                approximate_native_ring_median_m=rim,prominence_m=prominence,
                peak_max_fine_neighbor_drop_m=peak_neighbor_drop,
                raw_maximum_repair_near_stamp_ring_m=raw_ring, stamp_min_m=float(routed[mountain].min()),
                fill_over_1m=int(np.count_nonzero(repair>1.)), fill_over_10m=int(np.count_nonzero(repair>10.)),
                signed_fill_over_1m=int(np.count_nonzero(repair[own>0]>1.)), dry=int(qat.sum()), signed=int((own>0).sum()*h*w),
                stamp=int(mountain.sum()*h*w), exact_receiver_ground_m=origin, max_pitch_m=max(ns,float(ew.max())), seam=seam)
    write(args.out/'GRADE_CHECK.json',values)
    assert summit==float(fields['peak_target_m'])==highest and summit_cells==1
    assert prominence>=200.
    assert len(seam)==5 and any(sum(row['crossing_rx']) for row in seam)
    assert bounds[0]>=-100.001 and bounds[1]<=100.001, values
    assert max(ns,float(ew.max()))<=50.001
    name=f'restart/hill-country/19-58-and-19-59-{key}/terrain-and-drainage.npz'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder); packet=tmp/'terrain.npz'
        np.savez_compressed(packet,coords=p,height=routed,codes=code,signed=own,stamp=mountain,bbox=box,
                            terminal_index=tid,terminal_rc=[tr,tc],chart=[lat,lon,dy,dx],subdivision=[h,w])
        identity=file_identity(packet)
        receipt=publish(store,f'lp-d111-paired-hills-{key}-drainage', {name:(packet,identity)},values,policy,tmp)
    write(args.out/'TERRAIN.json',dict(status='PASS',source_key=key,restart=name,identity=identity,
          release=receipt,curved_control=curves[0],**values))


if __name__=='__main__':
    dispatch(main)
