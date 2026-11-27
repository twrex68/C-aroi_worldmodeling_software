"""Verify F-store openings by rebuilding U-walls from signed current wet/dry faces."""
import argparse
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage

from build import HERE, MODEL, POLICY, NATIVE, PITCH, body_files, save, sources
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json


def recon_walls(mask, origin, locs, center, matrix):
    # Distances to the actual finite wet/dry face segments; no reference elevations enter here.
    coords=(locs-center) @ matrix
    answer=np.full(len(coords),100.)
    for axis in (0,1):
        low,high=(mask[:-1],mask[1:]) if axis==0 else (mask[:,:-1],mask[:,1:])
        step=np.eye(2)[1-axis]
        for yy,xx in np.argwhere(low!=high):
            mid=origin+np.array([yy,xx])+np.eye(2)[axis]/2
            a,b=(np.vstack((mid-step/2,mid+step/2))-center)@matrix
            direction=b-a
            within=(np.abs(coords-(a+b)/2) <= np.abs(direction)/2+100.).all(axis=1)
            if not within.any():
                continue
            offset=coords[within]-a
            t=np.clip((offset*direction).sum(axis=1)/(direction@direction),0,1)
            answer[within]=np.minimum(answer[within],np.linalg.norm(offset-t[:,None]*direction,axis=1))
    return answer*(-170./100.)


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    policy=load_json(POLICY); store=Path(policy['destination'])
    primary=load_json(HERE/'build_r2/out/BUILD.json')
    old=sources('fm22')
    rows=[]
    with np.load(data/NATIVE) as z:
        types, lakes = z['cls'],z['lake_id']
    for item in primary['mouths']:
        i=item['body']
        release=store/item['release']['manifest']
        assert file_identity(release)['sha256']==item['release']['sha256']
        published=load_json(release)
        for name,tag in published['files'].items():
            assert file_identity(store/name)==tag
        root=store/f'water/fjords/r13-{i}'
        with np.load(root/'mouth-controls-250m.npz',allow_pickle=False) as z:
            fields={k:z[k] for k in z.files}
        meta=load_json(store/f'restart/fjords/r13-{i}/grid.json')
        assert meta['registry_sha256']==declared.record()['registry_sha256']
        grade,walls,shelf=body_files(i)
        path=grade/'mouth_96_on.npz'
        assert file_identity(data/path)['sha256']==old[path.as_posix()]
        with np.load(data/path) as z:
            origin,channel,protected=z['origin_yx'],z['new_channel'],z['protected']
        y0,x0=origin
        cls=types[y0:y0+96,x0:x0+96]
        assert not np.any(channel & (protected|(lakes[y0:y0+96,x0:x0+96]>0)))
        native_wet=(cls<=1)|channel
        locs=np.stack((fields['native_y'],fields['native_x']),axis=-1)
        yy,xx=np.floor(locs+.5).astype(int).transpose((2,0,1))
        assert np.array_equal(fields['native_class'],types[yy,xx])
        assert np.array_equal(native_wet[yy-y0,xx-x0],fields['wet'])
        assert np.array_equal(channel[yy-y0,xx-x0],fields['opened_channel'])
        np.testing.assert_array_equal(np.isfinite(fields['bed_m']),fields['opened_channel'])
        np.testing.assert_array_equal(fields['stage_m'],np.where(fields['wet'],0.,np.nan))
        axes=np.meshgrid(fields['along_m'],fields['across_m'])
        xy=(locs-meta['native_center_yx'])@np.asarray(meta['native_to_along_across_m'])
        np.testing.assert_allclose(xy,np.stack(axes,axis=-1),atol=1.e-8,rtol=0)
        opened=fields['opened_channel']
        expected=recon_walls(native_wet,origin,locs[opened],np.asarray(meta['native_center_yx']),np.asarray(meta['native_to_along_across_m']))
        residual=float(np.max(abs(expected-fields['bed_m'][opened])))
        assert residual<1.e-7
        np.testing.assert_array_equal(fields['face_native_yx'],load_json(data/shelf/'SHELF.json')['face_yx'])
        assert fields['face_bed_m']==-170 and fields['face_stage_m']==0
        first=fields['wet'] & (fields['native_class']==1)
        last=fields['wet'] & (fields['native_class']==0)
        # The fixed opening may be wider than this centred chart. Check its native-scale connectivity
        # along the actual crossing first, then its fine chart where both water bodies are in view.
        g=load_json(data/grade/'GRADE.json')
        fj,oc=(tuple(np.array(g['crossing'][k])-origin) for k in ('fjord_cell','ocean_cell'))
        labels,_=ndimage.label(native_wet)
        assert labels[fj] and labels[fj]==labels[oc]
        connected_fine=ndimage.binary_propagation(first,mask=fields['wet'])
        assert np.any(connected_fine&last)
        with np.load(HERE/f'build_r2/out/alternatives-{i}.npz', allow_pickle=False) as z:
            full=z['ocean']; probe=z['possible_connected_trough']
            ty,tx=(np.floor(z[k]+.5).astype(int) for k in ('native_y','native_x'))
            assert np.array_equal(full,types[ty,tx]==0)
            assert np.array_equal(z['ordinary_shelf_eligible'],full)
            assert not (probe & ~full).any()
            seeds=np.zeros_like(probe);seeds[:,0]=probe[:,0]
            assert np.array_equal(ndimage.binary_propagation(seeds,mask=probe),probe)
            weights=z['comparison_relative_incision_weight']
            assert np.all((weights>=0)&(weights<=1)) and np.all(weights[~probe]==0)
        rows.append(dict(body=i,shoreline_segment_max_bed_error_m=residual,
            chart_samples=int(opened.size),fixed_bed_samples=int(opened.sum()),
            wet_stage_samples=int(fields['wet'].sum()),unassigned_wet_bed_samples=int((fields['wet']&~opened).sum()),
            connected_native_and_chart=True,release_sha256=item['release']['sha256']))
    save(args.out/'CHECK.json',dict(status='PASS',mouths=rows,min_free_bytes=policy['min_free_bytes']))


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args();args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
