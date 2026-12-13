"""Carve the paired hills, canyonland flank and seated lone on their shared geographic grid."""

import hashlib
import os
from pathlib import Path
import tempfile

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from world_model.evidence.ht35.landform import eased, fine_fields
from world_model.evidence.ph37.lone import LoneShape, seated_lone
from world_model.evidence.ph37.rough import canyonland_shoulder
from world_model.evidence.wa33.common import POLICY, dispatch, write
from world_model.lp_production_store import publish
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


HERE = Path(__file__).resolve().parent
SECTORS = 8


def load_controls(store):
    geography = load_json(HERE/'bind_r1/out/SURVEY.json')
    datum = load_json(HERE/'datum_r1/out/DATUM.json')
    source = store / geography['restart']
    assert file_identity(source) == geography['geography']
    relief = store / datum['restart']
    assert file_identity(relief) == datum['file']
    with np.load(source) as f:
        fields = {name: f[name] for name in f.files}
    with np.load(relief) as f:
        assert np.array_equal(f['bbox'], fields['bbox'])
        fields.update({name: f[name] for name in f.files if name != 'bbox'})
    rise_path=HERE/'seat_r1/out/R151_CORRECTION.json'
    rise=load_json(rise_path)
    assert rise['source']['peak_m']==float(fields['peak_target_m'])
    fields.update(source_peak_m=rise['source']['peak_m'], peak_target_m=rise['effective']['peak_m'],
                  tier_cap_m=rise['effective']['tier_cap_m'], r151=rise)
    code = [HERE/n for n in ('carve.py', 'lone.py', 'rough.py')]
    code += [HERE.parent/'ht35/landform.py', HERE.parent/'hh35/continuous_streams.py']
    source_hashes = [geography['geography']['sha256'], datum['file']['sha256'], file_identity(rise_path)['sha256']]
    source_hashes += [file_identity(p)['sha256'] for p in code]
    identity = hashlib.sha256(''.join(source_hashes).encode('ascii')).hexdigest()[:12]
    return fields, identity


def erode_shape(z, p, indices, fields, net, bed_origin, subdivision):
    h, w = subdivision
    box=fields['bbox']; step=fields['step_km']; bg=fields['background']; signed=fields['signed']
    amplitude=fields['uplift_amplitude']; footprint=fields['stamp_signed_depth']
    peak=fields['peak_yx']; peak_height=float(fields['peak_target_m'])
    shape = LoneShape(tuple(peak * step), tuple(fields['axes_km']), float(fields['bearing_rad']), peak_height, fields['tier_cap_m'], 133)
    r,c=np.indices((h,w))
    yoff=(r+.5)/h-.5; xoff=(c+.5)/w-.5
    endpoint=np.argwhere(fields['terminal']).squeeze()+box[:2]
    er,ec=fields['terminal_rc']
    target=(endpoint+[(er+.5)/h-.5,(ec+.5)/w-.5])*step
    tree=cKDTree((net[0]+net[1])*.5)
    for k,i in enumerate(indices):
        q=p[i]
        if np.array_equal(q,endpoint):
            z[k]=bed_origin
            continue
        ly,lx=q-box[:2]
        y=(q[0]+yoff)*step[0]; x=(q[1]+xoff)*step[1]
        local=[ly+yoff,lx+xoff]
        dist=np.hypot(y-target[0],x-target[1])
        # Attach to the exact shared grid through a curved low, gently widening hollow.
        if dist.min()<4.:
            approach=bed_origin+.001+1.12*dist**1.24
            mix=eased((dist-.05)/3.55)
            z[k]=mix*z[k]+(1.-mix)*approach
        if signed[ly,lx]:
            mean=nd.map_coordinates(bg,local,order=1)
            z[k]=np.clip(z[k],mean-98.5,mean+95.)
            continue
        relief=nd.map_coordinates(amplitude,local,order=1)
        if relief.max()>0.1:
            points=np.column_stack((y.ravel(),x.ravel()))
            distance, id_near=tree.query(points)
            width=np.maximum(0.,distance-.042).reshape((h,w))
            area=net[4][id_near,0].reshape((h,w))
            major=eased((area-35.)/115.)
            connection=1.-major*(1.-eased(width/.29))
            z[k]+=connection*canyonland_shoulder(y,x,relief,width)
        if footprint[ly,lx]>=-3.:
            depth=nd.map_coordinates(footprint,local,order=1)
            z[k]=seated_lone(shape,y,x,z[k],depth)


def transfer_raised_bed(z,p,fields,subdivision):
    """Raise an already evaluated seat by the same relief fraction, leaving every other sample exact."""
    h,w=subdivision
    box=fields['bbox']; step=fields['step_km']; signed=fields['signed']; footprint=fields['stamp_signed_depth']
    loc=p-box[:2]
    select=np.flatnonzero((footprint[tuple(loc.T)]>=-3.) & (signed[tuple(loc.T)]==0))
    ry,rx=np.indices((h,w)); yoff=(ry+.5)/h-.5; xoff=(rx+.5)/w-.5
    pure=LoneShape(tuple(fields['peak_yx']*step),tuple(fields['axes_km']),float(fields['bearing_rad']),1.,1.,133)
    affected=0
    for k in select:
        q=p[k]; y=(q[0]+yoff)*step[0]; x=(q[1]+xoff)*step[1]
        depth=nd.map_coordinates(footprint,[loc[k,0]+yoff,loc[k,1]+xoff],order=1)
        fraction=seated_lone(pure,y,x,0.,depth)
        # The old evaluated terrain is at least as high as its input base at every sample.
        # Thus the old stored height bound also establishes the transfer identity's domain.
        assert np.all(z[k][fraction>0.]<=fields['source_peak_m'])
        affected+=int(np.count_nonzero(fraction))
        z[k]+=fields['r151']['lift_m']*fraction
    return affected


def prior_sector(store, old, p, indices, fields, subdivision):
    source=store/old['restart']
    receipt=old['release']; manifest=store/receipt['manifest']
    assert file_identity(manifest)['sha256']==receipt['sha256']
    assert load_json(manifest)['files'][old['restart']]==file_identity(source)==old['identity']
    with np.load(source) as f:
        np.testing.assert_array_equal(f['indices'],indices)
        np.testing.assert_array_equal(f['coords'],p[indices])
        z=f['height']
    affected=transfer_raised_bed(z,p[indices],fields,subdivision)
    return z,affected


def main(args):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(POLICY);store=Path(policy['destination'])
    fields,key=load_controls(store)
    box=fields['bbox']; dry=fields['dry']; terminal=fields['terminal']; step=fields['step_km']; bg=fields['background']
    declared.require_inside('lp',box.tolist(),root=root)
    h,w=map(int,fields['subdivision'])
    p=np.argwhere(dry|terminal)+box[:2]
    sea=terminal[tuple((p-box[:2]).T)]
    reports=[load_json(q) for q in HERE.glob('carve_r*/out/CARVED.json')]
    seen={r['index'] for r in reports if r['source_key']==key}
    index=next(k for k in range(SECTORS) if k not in seen)
    lo,hi=np.linspace(0,len(p),SECTORS+1).astype(int)[index:index+2]
    indices=np.arange(lo,hi)
    origin=float(fields['terminal_ground'])
    old=next((r for r in reports if r['source_key']==fields['r151']['unchanged_legacy_semantic_key'] and r['index']==index),None)
    retargeted=0
    net=None
    if old:
        transfer=load_json(HERE/'raiseproof_r1/out/RAISED_SEAT.json'); assert transfer['status']=='PASS'
        z,retargeted=prior_sector(store,old,p,indices,fields,(h,w))
        summary=old['curved_streams']
        if not retargeted:
            write(args.out/'CARVED.json',dict(**(old|dict(source_key=key)),reused_every_sample=True,r151_changed_samples=0))
            return
    else:
        coast=fields['coast_km']
        row,col=np.indices(dry.shape)+box[:2,None,None]
        receiver=p[sea][0]
        coast=np.minimum(coast,np.hypot((row-receiver[0])*step[0],(col-receiver[1])*step[1]))
        void=np.zeros(dry.shape,float)
        z,_,summary,net=fine_fields(p,sea,fields['hill_share'],void,void,bg,coast,step,box,h,w,indices,chart_datum=origin)
        z+=origin
        erode_shape(z,p,indices,fields,net,origin,(h,w))
    assert np.isfinite(z).all() and z.min()>=origin
    base=f'restart/hill-country/19-58-and-19-59-{key}'
    with tempfile.TemporaryDirectory(dir=args.work) as folder:
        tmp=Path(folder)
        packet=tmp/'sector.npz'
        np.savez_compressed(packet, indices=indices, coords=p[indices], height=z)
        name=f'{base}/pregrade-{index+1}.npz'
        files={name:(packet,file_identity(packet))}
        if index==0 and net is not None:
            curves=tmp/'valleys.npz'
            np.savez_compressed(curves,start_yx_km=net[0],end_yx_km=net[1],start_bed_m=net[2],end_bed_m=net[3],
                                start_area_age_development_width_depth=net[4],end_area_age_development_width_depth=net[5])
            files[f'drainage/hill-country/19-58-and-19-59-{key}/curved-tributaries.npz']=(curves,file_identity(curves))
        receipt=publish(store,f'lp-d111-paired-hills-{key}-sector-{index+1}',files,
                        dict(terrain='LP-E025 D-111 / LP-1 R102 rocky outskirts',part=index,parts=SECTORS),policy,tmp)
    write(args.out/'CARVED.json',dict(status='PASS',source_key=key,index=index,restart=name,identity=files[name][1],
          release=receipt,range_m=[float(z.min()),float(z.max())],curved_streams=summary,r151_changed_samples=retargeted))


if __name__=='__main__':
    dispatch(main)
