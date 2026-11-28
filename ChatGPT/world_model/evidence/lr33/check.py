"""Read the four signed bed footprints and verify their surrounding regional heights on disk."""
import argparse
import hashlib
import json
import os
import traceback
from pathlib import Path

import numpy as np
from scipy.ndimage import distance_transform_cdt
from cearoi_native_geom_v1 import NativeTransform

from world_model.lake_plain_ring import measure_stage
from world_model.lp_district_window import INPUTS, grid_window
from world_model.lp_production_store import publish
from world_model.lp_river_meanders import TRANSFORM, TRANSFORM_SHA
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def main(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    policy=load_json(EV/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination'])
    source=HERE/'ring_r1/out'
    report=load_json(source/'RINGS.json')
    beds=load_json(EV/'bn26/probe_r2/out/GEOMETRY.json')['source_records']
    stages=load_json(EV/'hv27/current_r1/out/CURRENT_READBACK.json')['lakes']
    part=root/INPUTS['partition'][0]
    assert file_identity(part)['sha256']==INPUTS['partition'][1]
    assert file_identity(root/TRANSFORM)['sha256']==TRANSFORM_SHA
    tr=NativeTransform.from_json(root/TRANSFORM)
    files={}
    digest=file_identity(source/'RINGS.json')['sha256']
    prefix='drainage/named-lake-plains/regional-'+digest[:12]+'/'
    seen=set()
    rows=[]
    for entry in report['lakes']:
        name=entry['lake']
        native=beds[name]
        bed=root/native['path']
        assert file_identity(bed)=={k:entry['bed_identity'][k] for k in ('bytes','sha256')}
        top,left=native['origin_yx']
        h,w=native['shape']
        pad=15
        box=[top-pad,left-pad,top+h+pad,left+w+pad]
        with np.load(bed,allow_pickle=False) as f:
            body=np.zeros((h+2*pad,w+2*pad),bool)
            body[f['cell_y']+pad,f['cell_x']+pad]=True
        distance=distance_transform_cdt(~body,metric='chessboard')
        independent=(distance>0)&(distance<=12)&(grid_window(part,'cls',box)==12)&(grid_window(part,'lake_id',box)==0)
        path=source/(name+'.npz')
        assert file_identity(path)==entry['regional']
        with np.load(path,allow_pickle=False) as p:
            coord=p['native_yx']
            np.testing.assert_array_equal(coord,np.argwhere(independent)+box[:2])
            ids=coord[:,0].astype(np.int64)*8192+coord[:,1]
            assert len(seen.intersection(ids))==0
            seen.update(ids)
            yy,xx=(coord-np.asarray(box[:2])).T
            area=np.ones_like(body,dtype=np.float64)
            height=np.full(area.shape,np.nan)
            lat,_=tr.latlon(*coord.T)
            true_area=tr.cell_area_km2(lat)
            np.testing.assert_allclose(true_area,p['area_km2'],rtol=1e-13)
            area[yy,xx]=true_area
            height[yy,xx]=p['regional_height_m']
            distances=p['shore_distance_km']
            order=np.argsort(distances)
            assert np.all(np.diff(height[yy,xx][order])>=-1e-10)
            verify=measure_stage(independent,height,area)
            assert verify['area_fraction']==1. and verify['present_samples']==entry['native_positions']
            assert np.isclose(verify['mean_plain_m'],stages[name]['plain_mean_m'],rtol=0.,atol=1e-9)
            assert np.isclose(verify['lake_stage_m'],stages[name]['shoreline_m'],rtol=0.,atol=1e-9)
            assert np.min(height[yy,xx])>verify['lake_stage_m']
            assert not np.any(independent & body)
            rows.append(dict(lake=name,native_cells=len(ids),dry_area_km2=float(true_area.sum()),**verify))
        files[prefix+name+'.npz']=(path,file_identity(path))
    assert len(rows)==4 and len(seen)==report['distinct_positions']==report['ring_positions']
    files[prefix+'RINGS.json']=(source/'RINGS.json',file_identity(source/'RINGS.json'))
    summary=dict(regional_index=prefix+'RINGS.json',rules='D-109 and R12-2',ring_cells=len(seen),
                 ring_area_km2=sum(r['dry_area_km2'] for r in rows),lakes=rows,
                 use='Native regional grounds for ordinary dry plains. Specific signed landforms, cargo passages and bed footprints have precedence. Fine surrounding-plain heights require independent area closure.')
    batch='four-named-lake-plain-grades-'+digest[:12]
    pub=publish(store,batch,files,summary,policy,work)
    for name,(_,ident) in files.items():
        assert file_identity(store/name)==ident
    record=dict(status='PASS',registry=declared.record()['registry_sha256'],**summary,
                release='releases/'+batch+'.json',published=pub)
    (out/'CHECK.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(parents=True,exist_ok=True)
    try:main(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
