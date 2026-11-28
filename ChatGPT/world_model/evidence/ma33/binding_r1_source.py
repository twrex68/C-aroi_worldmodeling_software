"""Check actual district calls, crossing-only clips and exactly shared fine river points."""
import argparse
import json
import os
from pathlib import Path
import tempfile
import traceback

import numpy as np
from world_model.district_carver import execute
from world_model.lp_fitted_river_courses import clip_course, window
from world_model.obligations import declared
from world_model.safe_io import load_json

HERE=Path(__file__).resolve().parent


def fixture(size):
    box=[0,0,size,size]
    line=np.array([[2.,-8.],[2.,size+8.]])
    x,s=next(clip_course(line,np.array([0.,size+16.]),box))
    np.testing.assert_equal(x,[[2.,-.5],[2.,size-.5]])
    np.testing.assert_equal(s,[7.5,size+7.5])
    cut=size//2
    first=next(clip_course(line,np.array([0.,size+16.]),[0,0,size,cut]))
    second=next(clip_course(line,np.array([0.,size+16.]),[0,cut,size,size]))
    for p,q in zip(first,second):
        np.testing.assert_array_equal(p[-1],q[0])
    on_edge=np.array([[size-.5,0.],[size-.5,2.]])
    assert not list(clip_course(on_edge,np.array([0.,2.]),box))
    revisits=np.array([[2.,0.],[2.,size+1.],[4.,size+1.],[4.,0.]])
    assert len(list(clip_course(revisits,np.array([0.,10.,12.,22.]),box)))==2


def verify(work,out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    for size in [8,32]:
        fixture(size)
    control=load_json(HERE/'courses_r2/out/COURSES.json')
    target=next(e for e in control['edges'] if e['edge']=='ink-05-e04')
    with np.load(HERE/'courses_r2/out/plain-river-courses-50m.npz') as src:
        k=target['intervals'][0]['part']
        a,b=src['offsets'][k:k+2]
        points=src['native_yx'][a:b]
    at=np.rint(points[len(points)//2]).astype(int)
    centre=np.array(at)
    checks=[]
    for radius in [4,9]:
        box=[*map(int,centre-radius),*map(int,centre+radius)]
        direct,metadata=window(box)
        outpath=work/f'district-{radius}'
        request=work/f'p{radius}.json'
        request.write_text(json.dumps(dict(schema='district-carver-lp-bindings-v1',operation='bind',
                            native_bbox=box,include_fitted_rivers=True)),encoding='utf-8')
        first=execute(request,data,outpath)
        second=execute(request,data,outpath,resume=True)
        assert first==second and first['geography']['fitted_rivers']==metadata
        journal=load_json(outpath/'journal/commit-000001.json')
        with np.load(outpath/'journal'/journal['blob']['path'],allow_pickle=False) as arrays:
            for name,arr in direct.items():
                np.testing.assert_equal(arrays[name],arr)
            assert 'mega_river_guide' in arrays
            fine=arrays['fitted_river_native_yx']
            assert np.all((fine>=np.array(box[:2])-.5-1e-10)&(fine<=np.array(box[2:])-.5+1e-10))
            inside=points[((points>np.array(box[:2])-.5)&(points<np.array(box[2:])-.5)).all(axis=1)]
            assert set(map(tuple,inside))<=set(map(tuple,fine))
            assert len(inside)>20
            checks.append(dict(box=box,interior_stations=len(inside),fragments=len(metadata['pieces']),restart='exact'))
    (out/'BINDING.json').write_text(json.dumps(dict(status='PASS',actual=checks,fixtures=[8,32]),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.work.mkdir(exist_ok=True,parents=True)
    a.out.mkdir(exist_ok=True,parents=True)
    try:
        with tempfile.TemporaryDirectory(dir=a.work) as temp:
            verify(Path(temp),a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
