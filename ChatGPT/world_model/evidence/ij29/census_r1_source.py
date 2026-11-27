"""Find the disjoint signed inland corridor joined to an installed coastal terrain product."""
import argparse
import json
import os
from pathlib import Path
import traceback
import numpy as np
from scipy import ndimage
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_terrain_bindings import checked_sha
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent
EV=HERE.parent
POLICY=EV/'rg28/EXTERNAL_RETENTION.json'
TARGET='front-W-1864-4064-4067'
def save(p,doc):p.write_text(json.dumps(doc,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def run(out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(POLICY)['destination']);tr=NativeTransform.from_json(root/TRANSFORM)
    checked_sha(root/TRANSFORM,TRANSFORM_SHA);part=root/INPUTS['partition'][0];checked_sha(part,INPUTS['partition'][1])
    plan=load_json(EV/'dl29/census_r1/out/TILES.json')
    earlier=load_json(EV/'co28/plan_r1/out/TILES.json')
    boxes=[r['native_bbox'] for r in earlier['tiles']]+[r['box'] for r in earlier['existing']]
    boxes+=[load_json(EV/'ba28/plan_r2/out/FRAME.json')['box'],[2348,7123,2358,7132]]
    boxes.extend(r['native_bbox'] for r in load_json(EV/'fb28/export_r1/out/PUBLISHED.json')['spatial_units'])
    products={}
    for f in sorted((store/'releases').glob('*.json')):
        batch=load_json(f);summ=batch['summary']
        if f.name.startswith(('coastal-plain-frontage-','coastal-catchments-')):
            cat=store/summ['catalog'];assert file_identity(cat)==batch['files'][summ['catalog']]
            for row in load_json(cat):
                boxes.append(row['native_bbox'])
                if row['tile'].startswith('front-'):
                    products[row['tile']]=dict(row,release=f.name,release_identity=file_identity(f),
                        packet_identity=batch['files'][row['receiver_and_restart']])
    assert len(products)==714
    accepted=AcceptedPlains()
    # The concrete contact is the corrected 42/19 front. Its entire inland edge is used.
    target=next(t for t in plan['tiles'] if t['id']==TARGET);old=products[TARGET]
    a,b,c,d=old['native_bbox'];assert target['shore']=='W' and old['block']=='42/19'
    near=[a-35,b-35,c+35,d+43]
    cls=grid_window(part,'cls',near);lid=grid_window(part,'lake_id',near)
    assert (cls[:,0]>=0).all()
    allowed,_=accepted.window(near)
    openwater=(cls==0)&(lid==0)
    yy=slice(a-near[0],c-near[0]);start=d-near[1]
    dy,dx=tr.step_km(float(np.mean(tr.latlon(np.arange(a,c),d)[0])))
    distances=ndimage.distance_transform_edt(~openwater,sampling=(dy,dx))
    valid=[];stopping=None
    # Eight native columns bound this first inland unit, at most about sixteen km.
    # Both halves have enough independent ground for an interior morphology check.
    for col in range(d,d+8):
        j=col-near[1]
        claims=[x for x in boxes if x[0]<c and a<x[2] and x[1]<=col<x[3]]
        if not (allowed['accepted_level_plain'][yy,j].all() and (cls[yy,j]==12).all() and (lid[yy,j]==0).all()):
            stopping='The signed ordinary-plain footprint ends';break
        if claims:stopping='An existing ownership rectangle intervenes';break
        if not np.all(distances[yy,j]>=distances[yy,j-1]-1e-9):
            stopping='The native distance-to-sea grade turns toward a different shore';break
        valid.append(col)
    stage=dict(id=TARGET,source=old,source_spec=target,
        owner_box=[a,d,c,d+len(valid)],inland_native_columns=len(valid),stopping=stopping,
        distances_km_by_row=distances[yy,start-1:start+len(valid)].tolist(),
        native_footprint_reg_sha256=declared.record()['registry_sha256'],packet_identity=old['packet_identity'])
    if len(valid)<2:stage['status']='INSUFFICIENT_SIGNED_WIDTH'
    else:stage['status']='READY'
    save(out/'CONTACT.json',stage)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args();a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
