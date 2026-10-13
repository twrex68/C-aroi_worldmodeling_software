"""Run original component and buffer inspection for all remaining numeric sources."""
import copy
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
import inspect_carrand_fit_region_preparation_v3 as inspect


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    sources=load_json(bound(cfg['inputs']['complete_sources']));assert sources['passed'] and sources['complete_numeric_source_serialized']
    rows=[];tiles=[];checks={}
    for region in sources['regions']:
        label=region['initial_region'];child=copy.deepcopy(cfg);child['inputs']['regional_source']=region['control']
        child['worker_module']='inspect_carrand_fit_region_preparation_v3';child['worker_source']=cfg['region_worker']
        directory=report.parent/('region_%03d'%label);directory.mkdir(exist_ok=False)
        cp=directory/'profile.json';rp=directory/'worker.json';write_new_json(cp,child);inspect.worker(rp,cp)
        result=load_json(rp);doc=load_json(bound(result['control']))
        checks['region_%03d_complete_component_and_context'%label]=result['passed'] and doc['passed']
        rows.append(dict(initial_region=label,source=region['control'],profile=ref(cp),result=ref(rp),control=result['control'],payload=doc['payload'],
            native_bbox=doc['native_bbox'],source_bbox=doc['source_bbox'],context_bbox=doc['proposed_context_bbox'],
            owned_cells=doc['owned_cells'],source_cells=doc['source_cells'],ring_cells=doc['missing_context_cells'],
            held_pass_overlaps=doc['held_pass_overlaps'],groups=doc['groups'],stamp_contacts=doc['stamp_contacts'],
            family_rough_cells=doc['family_rough_cells'],upland_type_cells=doc['upland_type_cells']))
        tiles.extend(doc['tiles'])
    checks['every_numeric_region_inspected']=[r['initial_region'] for r in rows]==[r['initial_region'] for r in sources['regions']]
    checks['all_owned_cells_retained']=sum(r['owned_cells'] for r in rows)==sources['owned_cells']
    checks['all_tile_ids_unique']=len({t['id'] for t in tiles})==len(tiles)
    dest=report.parent/'CARRAND_REMAINING_PREPARATION_SUPPORT_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,
        owned_cells=sum(r['owned_cells'] for r in rows),source_cells=sum(r['source_cells'] for r in rows),
        missing_context_cells=sum(r['ring_cells'] for r in rows),tiles=tiles,
        parts=[dict(part=i//8+1,tiles=tiles[i:i+8]) for i in range(0,len(tiles),8)],
        full_driver_prepared=False,complete_nonlocal_operands_verified=False,terrain_grown=False,
        scope='Original driver grouping and24-cell tile buffer measured independently for every complete source region. Each96-cell surrounding context ring is scheduled separately without changing ownership. Complete context, nonlocal operands and preparation remain pending.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
