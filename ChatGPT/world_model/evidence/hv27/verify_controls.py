"""Independently read the active map binding, four lake constraints and both D-109 quotations."""
import csv
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
MODEL=HERE.parents[1]
sys.path.insert(0,str(MODEL.parent))
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.ruling_tests import TileEvidence, WaterBody, water_level
import numpy as np


def verify():
    atlas=LPGeologyMap.load()
    current=atlas.controls['named_lakes']['lakes']
    expected={'osul':853.440,'wuran':874.776,'carrand':914.400,'saral':1280.160}
    expected_min={'osul':-446.560,'wuran':-225.224,'carrand':-585.600,'saral':480.160}
    assert set(current)==set(expected)
    reg=MODEL/'obligations/REGISTRY.json'
    rows={r['obligation_id']:r for r in json.loads(reg.read_bytes())['obligations']}
    with (reg.parent/'REGISTRY.csv').open(encoding='utf-8',newline='') as f:
        table={r['obligation_id']:r for r in csv.DictReader(f)}
    allnew=[r for key,r in rows.items() if key.startswith('OBL-D109-')]
    assert len(allnew)==7 and all(r['status']=='CURRENT' for r in allnew)
    lines=(HERE/'RULING.md').read_text(encoding='utf-8').splitlines()
    for r in allnew:
        assert lines[r['source_line']-1]=='> '+r['author_verbatim']
        assert table[r['obligation_id']]['decision']==r['decision']
    receipts={}
    for name,value in expected.items():
        lake=current[name]
        oid=lake['obligation_id']
        assert lake['design_surface_m']==value and abs(lake['required_plain_mean_m']-value-35)<1e-9
        assert lake['design_bed_minimum_m']==expected_min[name]
        old=rows['OBL-carrand-middle-elevation-approval-v1-'+name]
        rule=rows[oid]
        assert old['status']=='SUPERSEDED' and old['amended_by']==oid
        assert rule['ruling_test']['level_m']==value and rule['locator']==old['locator']
        frame=dict(H=1,W=3,lat_n=1,lon_w=0,dlat_deg=0.1,dlon_deg=0.1)
        mask=np.array([[True,True,False]])
        tile=TileEvidence(np.zeros(mask.shape),frame,water_surface_m=np.full(mask.shape,value),
                          water_bodies={name:WaterBody(mask,complete_body=True)})
        assert water_level(tile,rule['ruling_test'])['status']=='pass'
        tile.water_surface_m[mask]=old['ruling_test']['level_m']
        assert water_level(tile,rule['ruling_test'])['status']=='fail'
        receipts[name]=dict(target_m=value, local_ring_m=lake['required_plain_mean_m'], bed_minimum_m=lake['design_bed_minimum_m'])
    nav=atlas.controls['navigation']
    assert nav['both_directions'] and nav['propulsion']=='powered boat' and not nav['hydraulic_validation']
    assert nav['itinerary']==['wuran','osul','carrand','saral'] and nav['boat_barrier']=='sea_facing_falls'
    orange=atlas.controls['layers']['high_plains']
    assert orange['near_saral_reference_m']==4800.0 and orange['regional_base_m'] is None
    assert 'adjoining terrain' in orange['transition']
    return dict(levels=receipts, itinerary=nav['itinerary'], travel_both_directions=nav['both_directions'],
                only_boat_barrier=nav['boat_barrier'], orange_near_saral_m=orange['near_saral_reference_m'],
                hydraulic_validation=False, active_map_numeric_sources=atlas.provenance['numeric_control_sources'])


if __name__=='__main__':
    result=verify()
    (HERE/'ACTIVE_CONTROLS.json').write_bytes((json.dumps(result,indent=2)+'\n').encode())
    print(json.dumps(result['levels']))
