"""Qualify the eastern bank of the connected inland 2332–2334 reach before height construction."""
import argparse
import json
import math
import os
from pathlib import Path
import numpy as np
import cearoi_metric_v1 as planet
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_level_plain_bindings import AcceptedPlains
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_terrain_bindings import MODEL,checked_sha
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from world_model.lp_drawn_channel_stages import NETWORK,NETWORK_SHA256
from world_model.obligations import declared
from world_model.safe_io import load_json

REG=MODEL/'evidence/ro28/region_r1/out'
REG_SHA='6d433b9ce234a54bfda286a73527f136216d8907acffec1287b02d7b0af505cd'
STAGE_SHA='d4cc08181eedfa9d92a8fff0e02912e4ef5800020388e640ddd972c06f3506c8'
BOX=[2332,7104,2335,7116]
def qualify(out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',BOX,root=root)
    checked_sha(NETWORK,NETWORK_SHA256)
    checked_sha(REG/'REGIONAL_BASE.npz',REG_SHA)
    checked_sha(REG/'REGIONAL_STAGE.json',STAGE_SHA)
    stage=load_json(REG/'REGIONAL_STAGE.json')
    checked_sha(root/TRANSFORM,TRANSFORM_SHA)
    tf=NativeTransform.from_json(root/TRANSFORM)
    loc=root/INPUTS['partition'][0]
    checked_sha(loc,INPUTS['partition'][1])
    substrate=grid_window(loc,'cls',BOX)
    mask=AcceptedPlains().window(BOX)[0]['accepted_level_plain']
    with np.load(REG/'REGIONAL_BASE.npz',allow_pickle=False) as data:
        native=data['regional_ground_m'][2332-1720:2335-1720,7104-6120:7116-6120]
    with np.load(NETWORK,allow_pickle=False) as data:
        stages={tuple(k):float(v) for k,v in zip(data['native_yx'],data['stage_fraction'])}
        dest={tuple(k):tuple(v) for k,v in zip(data['native_yx'],data['receiver_yx'])}
    stops=[]
    for y in range(2332,2335):
        source=(y,7104)
        assert dest[source]==(y+1,7104)
        row=native[y-2332];soil=mask[y-2332]
        stops.append(dict(y=y,stage_fraction=stages[source],regional_plain=list(map(float,row[1:])) if np.isfinite(row[1:]).all()
                         else [float(v) if np.isfinite(v) else None for v in row[1:]],
                         eligible=list(map(bool,soil[1:])),native_classes=list(map(int,substrate[y-2332]))))
    signs=load_json(MODEL/'evidence/hc27/contact_r1/out/CONTACTS.json')['contacts']
    for y in range(2332,2335):
        assert any(r['plain_yx']==[y,7105] and r['contact_yx']==[y,7104] and r['native_class']==3 for r in signs)
    contiguous=0
    for i in range(1,mask.shape[1]):
        if not mask[:,i].all():break
        contiguous+=1
    assert contiguous>0
    y,x=tf.latlon(2332,7104)
    v,w=tf.latlon(2333,7105)
    dy=y-v;dx=w-x
    m_ns=dy*planet.KM_PER_DEG*1000
    m_ew=dx*planet.KM_PER_DEG*1000*math.cos(math.radians(tf.latlon(2334,7104)[0]))
    stride_y=math.ceil(m_ns/50)
    stride_x=math.ceil(m_ew/50)
    if stride_x%2==0:stride_x+=1
    cols=min(240,int((contiguous+.5)*stride_x-.5))
    assert cols>stride_x*2
    box=[2332,7104,2335,int(math.floor(7104+cols/stride_x+.5))+1]
    coast=load_json(MODEL/'evidence/co28/plan_r1/out/TILES.json')
    for old in [r['box'] for r in coast['existing']]+[r['native_bbox'] for r in coast['tiles']]:
        assert not (box[0]<old[2] and old[0]<box[2] and box[1]<old[3] and old[1]<box[3]), 'Overlap with built coastal ownership'
    result=dict(schema='lp-24-74-inland-bank-frame-v1',box=box,stops=stops,downstream_stage_fraction=stages[2335,7104],
                global_lake_stage_m=stage['lake_stage_m'],signed_dry_width_native=contiguous,frame=dict(H=2*stride_y+1,W=cols+1,
                    lat_n=y+dy/stride_y/2,lon_w=x-dx/stride_x/2,dlat_deg=dy/stride_y,dlon_deg=dx/stride_x),
                native_steps_yx=[stride_y,stride_x],network_sha256=NETWORK_SHA256,regional_sha256=REG_SHA,stage_sha256=STAGE_SHA)
    out.mkdir(parents=True,exist_ok=True)
    (out/'FRAME.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n',encoding='utf-8')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    try:qualify(a.out)
    except Exception:
        import traceback
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
