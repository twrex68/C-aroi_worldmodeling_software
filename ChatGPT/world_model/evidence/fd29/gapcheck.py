"""Read the additional full-width upper valley cells and trace every one into verified v4 terrain."""
import argparse
from collections import Counter
import os
from pathlib import Path
from zipfile import ZipFile
import traceback
import numpy as np
from world_model.obligations import declared
from world_model.lp_fjord_terrain import inverse,project,BLOCK,GROUP
from world_model.lp_fjord_atlas import tile_arrays
from world_model.safe_io import file_identity,load_json
from inlet import atlas,save,NativeTransform
from heads import encode
from finish import canonical,RANGE,TILE as BASE
from gaps import TILE,INDEX

def verify(args):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store=Path(load_json(atlas.POLICY)['destination']);tf=NativeTransform.from_json(base/atlas.FRAME)
    p,_,auth=canonical(store,tf);meta=load_json(store/INDEX)
    receipt=load_json(store/'releases/lp-fjord-exposed-head-final-gaps-v1.json')
    for name in (INDEX,TILE):assert file_identity(store/name)==receipt['files'][name]
    assert meta['base_identity']==file_identity(store/BASE)
    with np.load(store/TILE) as z:f={k:z[k] for k in z.files}
    with np.load(store/BASE) as q:
        g0=q['grid_rc'];z0=q['height_m'];anchor_root=q['source_root'];v4cert=q['terminal_index'];wetted=q['terminal_water_grid_rc']
    g=f['grid_rc'];keys=encode(g);h=f['height_m'];bkeys=encode(g0);lookup={int(q):i for i,q in enumerate(keys)};bl={int(q):i for i,q in enumerate(bkeys)}
    assert not np.isin(keys,bkeys).any() and len(np.unique(keys))==len(keys)
    d=f['dry_receiver_grid_rc'];dk=encode(d);anchor=f['downstream_is_existing_v4'];down=np.full(len(g),-1,np.int32);floor=np.full(len(g),np.nan,float)
    if len(g):
        down[~anchor]=np.array([lookup[int(k)] for k in dk[~anchor]],np.int32)
        floor[~anchor]=h[down[~anchor]]
    af=np.array([bl[int(k)] for k in dk[anchor]],np.int32);floor[anchor]=z0[af]
    terminal=np.array([bl[int(k)] for k in encode(f['v4_terminal_grid_rc'])],np.int32)
    assert np.array_equal(f['source_root'],anchor_root[terminal])
    assert np.array_equal(terminal[~anchor],terminal[down[~anchor]]) and np.array_equal(terminal[anchor],af)
    assert np.all(h>floor) and np.all(np.max(abs(d-g),axis=1)==1)
    lat,lon=inverse(g[:,0]+.5,g[:,1]+.5);s1=project(lat,lon)[2]
    la,ln=inverse(d[:,0]+.5,d[:,1]+.5);s2=project(la,ln)[2]
    length=np.linalg.norm(g-d,axis=1)*50/(.5*(s1+s2));rate=(h.astype(float)-floor)/(length*.001)
    np.testing.assert_allclose(rate,f['regraded_downstream_step_m_per_km'],atol=1.e-5,rtol=1.e-5)
    assert np.all((rate>=RANGE[0]-1e-5)&(rate<=RANGE[1]+1e-5))
    for feature in np.unique(f['feature']):
        sl=f['feature']==feature;sa=f['physical_source_station_m'][sl];a,b=p['feature_offsets'][feature:feature+2];arc=p['chainage_m'][a:b]
        ref=np.interp(sa,arc,p['floor_m'][a:b]).astype(np.float32)
        np.testing.assert_allclose(ref,f['source_reference_floor_m'][sl],atol=.00002,rtol=1e-6)
        width=np.interp(sa,arc,p['width_m'][a:b]);assert np.all(f['lateral_distance_from_center_m'][sl]<=width/2-100+.05)
        low=p['floor_m'][a]+sa*RANGE[0]*.001;high=p['floor_m'][a]+sa*RANGE[1]*.001
        assert (h[sl]>=low-1e-4).all() and (h[sl]<=high+1e-4).all()
    # Independent check against the actual corrected release, including empty or superseded sparse blocks.
    index=load_json(store/'restart/fjords/s13/f4-f5-canonical-wet-v1.json');regional={tuple(v['region']):v['replacement_tile'] for v in index['regions']}
    checked=Counter();archives={}
    for by,bx in np.unique(g//BLOCK,axis=0):
        iy=np.flatnonzero(np.all(g//BLOCK==[by,bx],axis=1));yy,xx=(g[iy]%BLOCK).T
        reg=(by//GROUP,bx//GROUP);name=atlas.region_name(*reg)
        if reg not in archives:
            replacement=reg in regional
            file=regional.get(reg,f'terrain/fjords/s13/atlas-63dad9d9932539/{name}.npz')
            release=f'fjord-canonical-f4-f5-v1-{name}' if replacement else f'fjord-atlas-63dad9d9932539-{name}'
            manifest=load_json(store/f'releases/{release}.json')
            assert file_identity(store/file)==manifest['files'][file]
            archives[reg]=ZipFile(store/file)
        archive=archives[reg]
        if f'{by%GROUP}_{bx%GROUP}/role.npy' in archive.namelist():
            role,bed,own=tile_arrays(archive,by%GROUP,bx%GROUP);assert not role[yy,xx].any()
        checked['physical_blocks']+=1
    for ar in archives.values():ar.close()
    save(args.out/'VERIFY.json',dict(status='PASS',new_dry_cells=len(g),strict_downhill_edges=len(g),all_routes_into_verified_v4=True,
         registered_water_terminals=len(np.unique(v4cert[terminal])),v4_unchanged=True,corrected_wet_regions=len(archives),
         checked_blocks=dict(checked),permitted_realized_edge_grade_m_per_km=[float(rate.min()),float(rate.max())] if len(rate) else [],
         width_and_mouth_control_bounds_verified=True))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for k in ('out','work','root'):ap.add_argument('--'+k,type=Path,required=True)
    a=ap.parse_args();a.out.mkdir(exist_ok=True,parents=True)
    try:verify(a)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
