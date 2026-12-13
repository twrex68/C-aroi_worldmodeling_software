"""Read back a geographically anchored 50 m R25-4 branch between two LP confluences."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy.spatial import cKDTree
from cearoi_metric_v1 import gc_km
from cearoi_native_geom_v1 import NativeTransform
from world_model.district_carver import execute
from world_model.lp_district_window import INPUTS, grid_window, rift_window
from world_model.lp_mega_rivers import REFERENCE
from world_model.lp_river_meanders import SCHEMA, TRANSFORM
from world_model.obligations import declared

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'mr27'))
from current_inputs import verify_inputs


def read(path):
    return json.loads(path.read_bytes())


def run(args):
    native=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=native)
    verify_inputs()
    args.out.mkdir(parents=True,exist_ok=True)
    graph=read(args.root/REFERENCE['path'])
    edge=next(e for e in graph['edges'] if e['id']=='ink-05-e04')
    nodes={n['id']:n for n in graph['nodes']}
    assert all(nodes[edge[key]]['degree']==3 for key in ('from_node','to_node'))
    template=dict(schema=SCHEMA,edge_id=edge['id'],bend_limit_m=600.,seed=27,stations=None)
    def build(name,request):
        path=args.work/(name+'.json')
        dest=args.out/name
        path.write_text(json.dumps(request),encoding='utf-8')
        state=execute(path,native,dest)
        blob,=(dest/'journal/blobs').glob('*.bin')
        assert hashlib.sha256(blob.read_bytes()).hexdigest()==blob.stem
        with np.load(blob,allow_pickle=False) as f:
            return state,{k:f[k] for k in f}
    state,f=build('a',template)
    line,s=f['native_yx'],f['chainage_m']
    np.testing.assert_array_equal(line[[0,-1]],np.asarray(edge['native_yx'])[[0,-1]])
    np.testing.assert_allclose(np.diff(s)[:-1],50.,atol=1e-8,rtol=0)
    for label,n in [('b',41),('c',81)]:
        a=len(s)//2-n//2
        _,sub=build(label,dict(template,stations=[a,a+n]))
        for key in f:
            np.testing.assert_array_equal(sub[key],f[key][a:a+n])
    # Dense substep readback against the signed cell geography independently of
    # the producer's exact half-cell edge crossing enumeration.
    box=state['terrain_bbox']
    orig=np.asarray(box[:2])
    sample=np.vstack([line[:-1]+q*np.diff(line,axis=0) for q in [0,.25,.5,.75]]+[line[-1:]])
    cells=np.unique(np.floor(sample+.5).astype(int),axis=0)
    ix=tuple((cells-orig).T)
    def field(name,key):
        return grid_window(native/INPUTS[name][0],key,box)[ix]
    cls=field('partition','cls')
    assert np.isin(cls,[8,12]).all()
    assert not field('partition','lake_id').any() and not field('fjord_district','lp').any()
    assert not rift_window(native/INPUTS['rift_floor'][0],box)[ix].any()
    tr=NativeTransform.from_json(native/TRANSFORM)
    lat,lon=tr.latlon(*line.T)
    lengths=1000*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:])
    assert np.max(lengths)<50.05 and np.min(lengths[:-1])>48.
    # A pair closer than an adjacent step is a useful independent nonlocal
    # self-contact screen in addition to exact segment intersection checks.
    dy,dx=tr.step_km(float(np.median(lat)))
    xy=(line-line[0])*[dy*1000,dx*1000]
    pairs=cKDTree(xy).query_pairs(40.,output_type='ndarray')
    assert not np.any(pairs[:,1]-pairs[:,0]>2)
    measures=state['controls']
    assert min(measures['construction_offset_range_m']) < -20
    assert max(measures['construction_offset_range_m']) > 20
    report=dict(edge=edge['id'],system=edge['system_id'],joins=[edge['from_node'],edge['to_node']],
                flow=edge['flow'],source=REFERENCE,station_count=len(s),controls=measures,
                start_and_end_native_yx=line[[0,-1]].tolist(),length_km=float(lengths.sum()/1000),
                p05_p50_p95_interval_m=np.percentile(lengths,[5,50,95]).tolist(),
                native_classes={str(k):int((cls==k).sum()) for k in np.unique(cls)},overlaps_exact=[41,81],
                trial_bend_limit_m=600.,retained_complete_course='a/journal',scientific_acceptance=False)
    (args.out/'MEANDERS.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
