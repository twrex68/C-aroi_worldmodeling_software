"""Identify the complete plain support needed by the northeastern LP lake shared by both outlets."""
import argparse
import json
import os
from pathlib import Path
import sys
import traceback

import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform

from world_model.lake_plain_ring import measure_stage, plain_ring
from world_model.lp_district_window import INPUTS
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE.parent
sys.path.insert(0,str(EVIDENCE/'hc27'))
from check import PROFILES, source

def build(args):
    root = Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    sources = [source(ref) for ref in PROFILES]
    anchor = sources[0][0]['native_shore_contacts'][1]['lake_shore_yx']
    obligations = Registry(str(root)).check({'bbox':[*anchor,anchor[0]+1,anchor[1]+1]})
    ids = {r['obligation_id'] for r in obligations['hits']}
    assert 'OBL-R12-2' in ids
    partition = root/INPUTS['partition'][0]
    checked_sha(partition,INPUTS['partition'][1])
    with np.load(partition,allow_pickle=False) as f:
        ids_native = f['lake_id']
        yy,xx = np.where(ids_native == 2)
        box = [int(yy.min())-16,int(xx.min())-16,int(yy.max())+17,int(xx.max())+17]
        y,x,b,r = box
        crop = np.s_[y:b,x:r]
        part = ids_native[crop].copy()
        del ids_native
        cls = f['cls'][crop].copy()
    labels,_ = ndimage.label((part==2)&(cls==2))
    lake = labels[anchor[0]-y,anchor[1]-x]
    assert lake != 0
    body = labels == lake
    ports = sources[0][0]['native_shore_contacts']
    for port in ports:
        yy,xx = port['lake_shore_yx']
        assert body[yy-y,xx-x]
    land_plain = (cls==12) & (part==0)
    ring = plain_ring(body, land_plain, 12)
    # A second, tighter native crop must give the same 12-cell ring at every coordinate.
    assert np.array_equal(plain_ring(body[3:-3,3:-3],land_plain[3:-3,3:-3],12), ring[3:-3,3:-3])
    tf=sources[0][0]['transform']
    checked_sha(root/tf['path'],tf['sha256'])
    tr=NativeTransform.from_json(root/tf['path'])
    grid_y,grid_x=np.ogrid[y:b,x:r]
    lat,lon=tr.latlon(grid_y,grid_x)
    area=np.broadcast_to(tr.cell_area_km2(lat),ring.shape)
    trial_rows=[]
    for meta,path in sources:
        top,left,bottom,right=meta['native_bbox']
        y0,x0,y1,x1=max(y,top),max(x,left),min(b,bottom),min(r,right)
        values=np.full(body.shape,np.nan)
        with np.load(path,allow_pickle=False) as f:
            values[y0-y:y1-y,x0-x:x1-x]=f['surface_m'][y0-top:y1-top,x0-left:x1-left]
        stage=measure_stage(ring,values,area)
        valid=ring & np.isfinite(values)
        trial_rows.append(dict(lake_trial_m=meta['request']['lake_stage_m'],**stage,
                             mean_on_supported_subset_m=float(np.average(values[valid],weights=area[valid])) if np.any(valid) else None))
    # The native ring is a selection for rebuilt surface samples. Its final terrain must be measured at 50 m.
    # Annotate earlier physical trials separately; finite trial cells are never counted as final samples.
    coords=np.argwhere(ring)+[y,x]
    np.savez_compressed(args.out/'RING.npz',native_yx=coords.astype(np.int32),area_km2=area[ring],
                        lake_native_bbox_yx=np.array(box))
    result=dict(status='PASS',partition_lake_id=2,authored_graph_lake='lake-4',lake_native_cells=int(body.sum()),
                native_bbox_yx=box,native_shore_port_yx=[p['lake_shore_yx'] for p in ports],native_ring_width_cells=12,
                ring_cells=int(ring.sum()),ring_area_km2=float(area[ring].sum()),trials=trial_rows,
                lake_rule='Area-weighted rebuilt surrounding plain mean minus 35 m.',
                final_mean_m=None,final_lake_stage_m=None,final_height_source='Complete rebuilt 50 m ring still required',
                scope_lookup=sorted(ids),input_refs=dict(PROFILES),partition_sha256=INPUTS['partition'][1],
                mask=file_identity(args.out/'RING.npz'),two_crops_exact=True)
    (args.out/'CHECK.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for k in ('root','work','out'):
        parser.add_argument('--'+k,type=Path,required=True)
    args=parser.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        build(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
