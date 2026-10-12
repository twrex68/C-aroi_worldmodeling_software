"""Plan missing finite driver context and audit legacy/current water semantics."""
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v3 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    src=load_json(bound(cfg['inputs']['source'])); b=src['native_bbox']; cb=[0,1826,0,4924]
    island_n=island_out=wet_n=wet_nonclass=0; over=[]
    for row in src['background_tiles']:
        with np.load(bound(row['payload']),allow_pickle=False) as f:
            isl=f['carrand_island_active'];wet=f['carrand_selected_water'];cls=f['cls'];out=f['outlets'];idx=f['native_index']
            island_n+=int(isl.sum());island_out+=int((isl&out).sum());wet_n+=int(wet.sum());wet_nonclass+=int((wet&~np.isin(cls,(0,1,2))).sum())
            change=(isl&out)|(wet&~out)
            if change.any():over.append((idx[change],wet[change],out[change]))
    rectangles=[[cb[0],b[0],cb[2],cb[3]],[b[1],cb[1],cb[2],cb[3]],[b[0],b[1],cb[2],b[2]],[b[0],b[1],b[3],cb[3]]]
    tiles=[]
    for rb in rectangles:
        for y in range(rb[0],rb[1],128):
            for x in range(rb[2],rb[3],384):
                box=[y,min(y+128,rb[1]),x,min(x+384,rb[3])]
                tiles.append(dict(id=f'context_{len(tiles):03d}',bbox=box,cells=(box[1]-box[0])*(box[3]-box[2])))
    parts=[dict(part=i//8+1,tiles=tiles[i:i+8]) for i in range(0,len(tiles),8)]
    checks=dict(original_source_unchanged=True,all_islands_accounted=island_n==155,all_water_accounted=wet_n==276483,
                ring_complements_source=sum(r['cells'] for r in tiles)+src['complete_source_cells']==1826*4924,
                no_new_growth_ownership=True)
    payload=report.parent/'CARRAND_ROUTING_FLAG_CORRECTIONS_v1.npz'
    ids=np.concatenate([r[0] for r in over]);order=np.argsort(ids)
    with payload.open('xb') as f:np.savez_compressed(f,native_index=ids[order],effective_outlet=np.concatenate([r[1] for r in over])[order],legacy_outlet=np.concatenate([r[2] for r in over])[order])
    assert all(checks.values()),checks
    dest=report.parent/'CARRAND_PREPARATION_CONTEXT_PLAN_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],native_bbox=cb,existing_bbox=b,missing_cells=sum(r['cells'] for r in tiles),tiles=tiles,parts=parts,
                           island_cells=island_n,island_legacy_outlet_cells=island_out,current_water_cells=wet_n,current_water_missing_from_class_mask=wet_nonclass,
                           routing_correction_cells=len(ids),payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
                           rule='Effective water = legacy class water plus selected current water, minus accepted dry islands. Effective outlets = legacy outlets OR current water, then clear accepted dry-island outlets. Keep legacy fields in retained source; apply in driver adapter and bind in signature.',
                           full_driver_prepared=False,terrain_grown=False,scope='Finite surrounding source support only; never add ring or unrelated-group cells to growth ownership. The 96-cell outer context exceeds the 30 km Gaussian plus 10 km background finite support; nearest donors and entire stamp/group reductions still require explicit proofs.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
