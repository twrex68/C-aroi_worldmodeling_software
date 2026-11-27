"""Read D-109 through the normal district entry and refresh the checked block table with current rulings."""
import argparse
import gc
import json
import os
from pathlib import Path
import traceback

import numpy as np

from prepare_inputs import BOX, HERE, MODEL, OLD, PROFILE, REGISTRY, digest, read, verify_inputs
from block_sources import Sources
from build_blocks import registry_blocks
from world_model.district_carver import execute
from world_model.lp_terrain_bindings import LPGeologyMap
from world_model.obligations import declared


LAKES = {1:('carrand',3000),2:('wuran',2870),3:('osul',2800),4:('saral',4200)}


def dump(path, value, pretty=False):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2 if pretty else None,
                              separators=None if pretty else (',',':'),allow_nan=False)+'\n',encoding='utf-8')


def refresh(args, data, manifest):
    original = OLD/'blocks_r1/out/BLOCK_BINDINGS.json'
    acceptance = OLD/'check_r2/out/CHECK_BLOCKS.json'
    assert read(acceptance)['block_table_sha256']==digest(original)
    table=read(original)
    atlas=LPGeologyMap.load()
    for name in ('source_masks.json','registration.json','author_map.png'):
        assert table['map_provenance'][name] == atlas.provenance[name]
    sources=Sources(args.root,data)
    rows, ids, omitted, block_hits = registry_blocks(sources)
    gc.collect()
    keys={}
    cols={name:i for i,name in enumerate(table['columns'])}
    per_lake={name:0 for name,_ in LAKES.values()}
    orange_blocks=0
    for row in table['rows']:
        y,x=row[:2]
        members=tuple(block_hits[y,x])
        lookup={ids[i] for i in members}
        for number,count in row[cols['named_water_cells']]:
            name=LAKES[number][0]
            assert 'OBL-D109-SHORE-'+name.upper() in lookup,(y,x,name)
            per_lake[name]+=count
        if any(word&2 for word,n in row[cols['bound_geology']]):
            orange_blocks+=1
            assert 'OBL-D109-SARAL-HIGH-PLAINS' in lookup,(y,x)
        row[cols['registry_set']]=keys.setdefault(members,len(keys))
    table.update(authority='D-107 regional geography with D-109 numeric and navigation bindings',
                 registry_codes=ids,registry_sets=list(keys),unlocated=omitted,map_provenance=atlas.provenance,
                 binding_inputs_sha256=declared.record()['declaration']['binding_inputs_sha256'],
                 numeric_controls=atlas.controls,geographic_table_sha256=digest(original),
                 geographic_verification_sha256=digest(acceptance))
    table['source_sha256'].update(sources.ids)
    table['field_evidence']['named_water_cells']='Signed footprints; 1 Carrand, 2 Wuran, 3 Osul, 4 Saral. D-109 assigns individual shoreline stages; R12-2 keeps the surrounding plain mean 35 m higher. See numeric_controls.'
    table['field_evidence']['numeric_controls']='The current D-109 source binds water elevations, the two-way powered itinerary and the Saral high-plain reference in metres. The orange target is local to Saral; it tapers to neighboring terrain. Fields describe controls to build and verify.'
    dump(args.out/'BLOCK_BINDINGS.json',table)
    return per_lake,orange_blocks,atlas


def sample(args, data, name, y, x, grow):
    bounds=[y-grow,x-grow,y+grow+1,x+grow+1]
    declared.require_inside('lp',bounds,root=data)
    req=args.work/(name+str(grow)+'.json')
    dump(req,dict(schema='district-carver-lp-bindings-v1',operation='bind',native_bbox=bounds))
    out=args.out/(name+'_'+str(grow))
    result=execute(req,data,out)
    journal=out/'journal/commit-000001.json'
    descriptor=read(journal)['blob']
    blob=journal.parent/descriptor['path']
    assert digest(blob)==descriptor['sha256']
    with np.load(blob,allow_pickle=False) as saved:
        fields={k:saved[k] for k in saved}
    return result, fields


def verify(args):
    data=Path(os.environ['CEAROI_ROOT']).resolve(strict=True)
    declared.require_inside('lp',BOX,root=data)
    manifest=verify_inputs()
    per_lake,orange_blocks,atlas=refresh(args,data,manifest)
    # Use the signed cell/depth vectors and native origins as a second path to geographic and absolute-stage checks.
    names=read(MODEL/'obligations/CROSSWALK.json')['names']
    profile=read(PROFILE)
    approval=read(MODEL/'profiles/carrand_named_lake_beds_approval_v1.json')['accepted_lakes']
    prior={r['lake']:r for r in approval}
    checks={}
    for number,(name,feet) in LAKES.items():
        loc=names[name.upper()]['locator']
        payload=data/loc['path']
        assert digest(payload)==loc['sha256']==prior[name]['payload']['sha256']
        with np.load(payload,allow_pickle=False) as z:
            yy=z['cell_y'].astype(int)+loc['origin_yx'][0]
            xx=z['cell_x'].astype(int)+loc['origin_yx'][1]
            depth=z['depth_m'].astype(float)
        assert len(depth)==len(yy)==len(xx)==per_lake[name]
        assert np.isfinite(depth).all() and np.min(depth)>=0
        assert abs(np.max(depth)-prior[name]['maximum_depth_m'])<.001
        stage=round(feet*.3048,3)
        assert np.isclose(stage,profile['lakes'][name]['design_surface_m'],rtol=0,atol=1e-10)
        assert np.isclose(stage+35,profile['lakes'][name]['required_plain_mean_m'],rtol=0,atol=1e-10)
        i=int(np.argmax(depth))
        y,x=int(yy[i]),int(xx[i])
        before=None
        for grow in (2,8):
            state, fields=sample(args,data,name,y,x,grow)
            want_ids=np.zeros((2*grow+1,2*grow+1),np.uint8)
            want_depth=np.full(want_ids.shape,np.nan)
            within=(abs(yy-y)<=grow)&(abs(xx-x)<=grow)
            pixel=(yy[within]-y+grow,xx[within]-x+grow)
            want_ids[pixel]=number
            want_depth[pixel]=depth[within]
            np.testing.assert_array_equal(fields['named_lake_id'],want_ids)
            np.testing.assert_array_equal(fields['design_depth_m'],want_depth)
            np.testing.assert_allclose(fields['design_stage_m'],np.where(want_ids,stage,np.nan),atol=1.e-9,rtol=0)
            np.testing.assert_allclose(fields['design_bed_m'],stage-want_depth,atol=1.e-9,rtol=0)
            assert not fields['land'][want_ids!=0].any() and not fields['bound_bits'][want_ids!=0].any()
            assert state['layer_controls']['named_lakes']['lakes']==profile['lakes']
            assert state['layer_controls']['navigation']==atlas.controls['navigation']
            assert not state['real_unit_generated']
            if before:
                for key in fields:
                    np.testing.assert_array_equal(fields[key][grow-2:grow+3,grow-2:grow+3],before[key])
            before=fields
        checks[name]=dict(shoreline_ft=feet,shoreline_m=stage,plain_mean_m=round(stage+35,3),signed_cells=len(depth),
            north_edge_y=int(yy.min()),centroid_yx=[float(yy.mean()),float(xx.mean())],deepest_native_yx=[y,x],
            preserved_maximum_depth_m=float(depth.max()),design_minimum_bed_m=round(stage-float(depth.max()),3))
    for field in ('north_edge_y','centroid_yx'):
        assert sorted(checks,key=lambda name:checks[name][field])[:2]==['osul','wuran']
    result,fields=sample(args,data,'orange',2275,2591,2)
    assert fields['bound_bits'][2,2]==2 and np.isnan(fields['design_stage_m']).all()
    assert result['layer_controls']['layers']['high_plains']['near_saral_reference_m']==4800
    return dict(geographic_input_verified=True,current_table_sha256=digest(args.out/'BLOCK_BINDINGS.json'),
                registry_sha256=digest(REGISTRY),profile_sha256=digest(PROFILE),lakes=checks,
                orange_blocks=orange_blocks,orange_saral_reference_m=4800,actual_binding_windows=9,
                navigation_control=result['layer_controls']['navigation'],physical_navigation_verified=False,
                new_height_attempts=0)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('root','work','out'):
        p.add_argument('--'+k,type=Path,required=True)
    args=p.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    try:
        dump(args.out/'CURRENT_READBACK.json',verify(args),True)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
