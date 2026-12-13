"""Recover ownership, first stations, seam exits and physically shared heights independently."""
import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
from scipy.ndimage import maximum_filter
from cearoi_native_geom_v1 import NativeTransform
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'bc27'))
from check import panel
sys.path.insert(0,str(HERE.parent/'tf27'))
from check_feeders import downhill


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    folder=HERE/'build_r1/out'
    checks=[]
    for case in load_json(folder/'TILES.json'):
        state,f=panel(folder/case['folder'])
        box=state['system_bbox']
        trans=state['sources']['transform']
        assert file_identity(data/trans['path'])['sha256']==trans['sha256']
        transform=NativeTransform.from_json(data/trans['path'])
        z=f['drainage_elevation_m']
        eligible=np.isfinite(z)
        downstream,_=downhill(z,box,transform)
        route=np.ravel_multi_index((f['raw_route_yx']-box[:2]).T,z.shape)
        trunk={cell:index for index,cell in enumerate(route)}
        assert np.array_equal(np.flatnonzero(eligible & f['receiving_water']),[route[-1]])
        assert z.flat[route[-1]]==0 and np.all(z.ravel()[route[:-1]]>z.ravel()[route[1:]])
        first=np.full(z.shape,-1,int)
        for cell in np.flatnonzero(eligible):
            k=cell
            while k not in trunk:
                dest=downstream[k]
                assert z.flat[dest]<z.flat[k]
                k=dest
            first.flat[cell]=trunk[k]
        np.testing.assert_array_equal(first,f['first_trunk_station'])
        distances=f['chainage_m'][-1]-f['chainage_m']
        native_bins=(distances/1000/case['span_km']).astype(int)
        ids={q:i for i,q in enumerate(sorted(set(native_bins)))}
        owner=np.full(z.shape,-1,int)
        owner[eligible]=[ids[native_bins[k]] for k in first[eligible]]
        np.testing.assert_array_equal(owner,f['tile_owner'])
        counts=np.zeros(z.shape,int)
        wetroot=route[-1]
        seams=0
        for tile in state['trunk_tiles']:
            tid=tile['tile_id']
            core=owner==tid
            halo=maximum_filter(core,size=2*case['halo_cells']+1,mode='constant',cval=False) & eligible
            counts+=halo
            cells=np.flatnonzero(core)
            other=downstream[cells]
            crosses=cells[owner.ravel()[other]!=tid]
            if tid:
                assert len(crosses)==1
                receiving=downstream[crosses[0]]
                assert receiving==route[tile['exit_station']] and z.flat[receiving]==tile['exit_height_m']
                assert owner.flat[receiving]==tid-1 and halo.flat[receiving]
                seams+=1
            else:
                assert not len(crosses) and core.flat[wetroot]
            a,b,c,d=tile['local_read_bbox']
            assert halo[a:c,b:d].sum()==halo.sum()
        checks.append(dict(basin=case['basin'],span_km=case['span_km'],tiles=case['tiles'],
                           owned=int(eligible.sum()),shared_read_cells=int((counts>1).sum()),
                           cross_tile_exits=seams,source_to_sea_km=case['length_km'],
                           marine_terminal_native_yx=state['shore_yx'],terminal_m=float(z.flat[wetroot]),
                           projected_50m_stream_intervals=case['bounded_50m_line_intervals']))
    (args.out/'CHECK.json').write_text(json.dumps(checks,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','out','work'):
        p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=True)
    run(a)
