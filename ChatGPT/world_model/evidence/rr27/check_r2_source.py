"""Verify the repaired records via the current native LP registry and the original ruling."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_basin_routes import resolve_basin_routes
from world_model.obligations import declared
from world_model.obligations.registry_lib import Registry, UNCARRIED, parse_place
from register import HERE, ROOT, REG, RULE, SEARCH, BAY, HILLS, ROUGH, load, digest
import sys
sys.path.insert(0,str(HERE.parent/'tf27'))
from check_feeders import downhill, terminals


def verify_inputs():
    manifest=load(HERE/'BINDING_INPUTS.json')
    receipt=declared.record()
    assert receipt['declaration']['binding_inputs_sha256']==digest(HERE/'BINDING_INPUTS.json')
    assert receipt['registry_sha256']==manifest['registry_sha256']==digest(REG)
    for path, expected in manifest['files'].items():
        assert digest(ROOT/path)==expected,path
    return manifest


def run(args):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    manifest=verify_inputs()
    for path, expected in manifest['external_source'].items():
        assert digest(data/path)==expected
    reg=Registry(str(data),str(REG))
    rows={r['obligation_id']:r for r in reg.rows if r['status']=='CURRENT' and 'lp' in r['sheets']}
    carry=load(HERE/'CARRY_OVER_LP.json')
    assert {r['obligation_id'] for r in carry['rows']}=={k for k,r in rows.items() if r['carrier'] in UNCARRIED}
    record=rows['OBL-R102-1']
    words=RULE.read_text(encoding='utf-8').splitlines()[record['source_line']-1]
    assert words=='> *"'+record['author_verbatim']+'"*'
    with np.load(data/ROUGH,allow_pickle=False) as f:
        actual=f['region_id']>0
    assert np.array_equal(reg._packed_locator(record['locator']),np.packbits(actual,axis=1))
    p11=reg.check(parse_place(reg,'P11')[0])
    ruled,=[r for r in p11['hits'] if r['obligation_id']=='OBL-R102-1']
    assert ruled['flag']=='rule' and ruled['share_of_region']>0
    evidence=[]
    for ident, item in load(SEARCH)['corridors'].items():
        loc=item['locator']
        row=rows[ident]
        assert row['locator']['locators'][-1]==loc
        mask=reg._render_locator(loc)
        assert mask.sum()==item['native_cells']
        old=dict(type='any_of',locators=row['locator']['locators'][:-1])
        old_mask=np.unpackbits(reg._packed_locator(old),axis=1,count=mask.shape[1]).astype(bool)
        added=np.argwhere(mask & ~old_mask)
        assert len(added)
        y,x=map(int,added[len(added)//2])
        query=reg.check({'bbox':[y,x,y+1,x+1]})
        assert ident in {r['obligation_id'] for r in query['hits']}
        evidence.append(dict(basin=item['basin'],trial_corridor_cells=int(mask.sum()),
            outside_previous_lookup=len(added),interior_lookup_yx=[y,x]))
    bay=rows['OBL-R127-1-P7']['routing']['confirmed_bay']
    assert bay['sha256']==digest(BAY) and bay['native_shore_yx']==load(BAY)['nearest_native_ocean_yx']
    graph=resolve_basin_routes(reg.rows)
    assert graph['P7']['confirmed_bay']==bay and graph['P11']['rough_valley_trials']['sha256']==digest(HILLS)
    for basin in ('P12','P14'):
        assert graph[basin]['checked_native_candidate']['sha256']==digest(SEARCH)
    measured=[]
    for item in load(HILLS)['cases']:
        journal=HILLS.parent/item['full_folder']/'journal'
        rec=load(journal/'commit-000001.json')
        state=rec['state']
        blob=journal/rec['blob']['path']
        assert digest(blob)==rec['blob']['sha256']
        tr,=[key for key in state['sources'] if key.endswith('candidate_transform.json')]
        with np.load(blob,allow_pickle=False) as fields:
            z=fields['surface_m']
            box=state['native_bbox']
            finite=np.isfinite(z)
            receiver,_=downhill(z,box,NativeTransform.from_json(data/tr))
            route=fields['raw_route_yx']-box[:2]
            ids=np.ravel_multi_index(route.T,z.shape)
            assert (terminals(receiver)[finite.ravel()]==ids[-1]).all()
            np.testing.assert_array_equal(receiver[ids[:-1]], ids[1:])
            assert np.all(np.diff(z.ravel()[ids])<0) and z.ravel()[ids[-1]]==35.
            outside=fields['rough_outside_valley']
            np.testing.assert_array_equal(z[outside],fields['background_m'][outside],strict=True)
            assert outside.sum()==item['exterior_rough_cells'] and not (finite & fields['r124_interior']).any()
            measured.append(dict(trial_summit_relief_m=item['summit_relief_trial_m'],routed_cells=int(finite.sum()),
                exterior_hill_cells=int(outside.sum()),inlet_yx=(route[-1]+box[:2]).tolist()))
    output=dict(status='PASS',registry_sha256=digest(REG),restored_source=record['source_file'],
        exact_author_words=record['author_verbatim'],lp_bound_region_cells=int(actual.sum()),
        p11_share_in_bound_rough_region=ruled['share_of_region'],carried_unimplemented_lp_controls=len(carry['rows']),
        candidates=evidence,p7_confirmed_bay=bay,p11_independent_downhill_readbacks=measured)
    (args.out/'REGISTRY_CHECK.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
