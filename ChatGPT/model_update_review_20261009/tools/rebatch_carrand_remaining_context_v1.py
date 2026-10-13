"""Group identical context tiles into32-tile streaming jobs; no terrain change."""
import copy
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    old=load_json(bound(cfg['inputs']['support']));assert old['passed']
    new=copy.deepcopy(old);tiles=old['tiles']
    assert [t for p in old['parts'] for t in p['tiles']]==tiles
    new['original_eight_tile_parts']=old['parts'];new['supersedes_export_schedule']=cfg['inputs']['support']
    new['parts']=[dict(part=i//32+1,tiles=tiles[i:i+32]) for i in range(0,len(tiles),32)]
    new['checks']=dict(old['checks'],export_tile_order_and_contents_unchanged=[t for p in new['parts'] for t in p['tiles']]==tiles,
        region_ownership_and_context_unchanged=new['regions']==old['regions'],all_ring_cells_unchanged=sum(t['cells'] for t in tiles)==old['missing_context_cells'])
    new['passed']=all(new['checks'].values())
    new['batching_scope']='Only export grouping changes from8 to32 tiles. The existing producer streams one tile at a time and keeps its125MiB output guard; host memory/time/output caps unchanged. Exact tile order, bboxes, fields and per-region ownership unchanged.'
    dest=report.parent/'CARRAND_REMAINING_CONTEXT_BATCHES_v1.json';write_new_json(dest,new)
    write_new_json(report,dict(passed=new['passed'],control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
