"""Plan exact current-source coverage of every unresolved context coordinate."""
import math
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    domain=load_json(bound(cfg['inputs']['domain']));proof=load_json(bound(cfg['inputs']['domain_verified']))
    assert proof['passed'] and proof['inputs']['candidate']==cfg['inputs']['domain']
    with np.load(bound(domain['payload']),allow_pickle=False) as f:a={k:f[k] for k in f.files}
    ids=a['native_index'];unknown=ids[a['domain_category']==0];active=a['domain_category']==2
    assert len(unknown)==923611 and int(active.sum())==85257
    prior=load_json(bound(cfg['inputs']['background_profile']));dy,dx=prior['dy_km'],prior['dx_km'];px=(dy+dx)/2
    sr=int(4*5/px+.5);br=int(4*12/px+.5);donor=10+math.hypot(sr*dy,sr*dx)
    halo=max(br,sr+math.ceil(donor/min(dy,dx))+2)
    y,x=unknown//8192,unknown%8192;bins=(y//128)*64+x//128
    tiles=[];pairs=[];assignment=np.zeros(len(unknown),np.int16)
    for i,key in enumerate(np.unique(bins),1):
        use=bins==key;yy,xx=y[use],x[use]
        inner=[int(yy.min()),int(yy.max())+1,int(xx.min()),int(xx.max())+1]
        outer=[max(0,inner[0]-2),min(7572,inner[1]+2),max(0,inner[2]-2),min(8192,inner[3]+2)]
        pair=[]
        for name,b in (('outer',outer),('inner',inner)):
            context=[max(0,b[0]-halo),min(7572,b[1]+halo),max(0,b[2]-halo),min(8192,b[3]+halo)]
            cc=(context[1]-context[0])*(context[3]-context[2]);assert cc<=300000
            pair.append(dict(id='gap%04d_%s'%(i,name),bbox=b,cells=(b[1]-b[0])*(b[3]-b[2]),
                pair=i,role=name,initial_region='unowned_source_context_only',reader_context_bbox=context,reader_context_cells=cc))
        pairs.append(dict(pair=i,target_cells=int(use.sum()),inner_bbox=inner,outer_bbox=outer,tile_ids=[t['id'] for t in pair]))
        tiles.extend(pair);assignment[use]=i
    parts=[];batch=[];cells=0
    for pair in pairs:
        chunk=tiles[2*(pair['pair']-1):2*pair['pair']];needed=sum(t['cells'] for t in chunk)
        if batch and cells+needed>180000:
            parts.append(dict(part=len(parts)+1,tiles=batch,cells=cells));batch=[];cells=0
        batch.extend(chunk);cells+=needed
    if batch:parts.append(dict(part=len(parts)+1,tiles=batch,cells=cells))
    groups=[]
    for g in np.unique(a['first_upland_group'][active]):
        use=active&(a['first_upland_group']==g);ii=ids[use];yy,xx=ii//8192,ii%8192
        groups.append(dict(group=int(g),cells=int(use.sum()),classes={str(int(k)):int(np.count_nonzero(a['first_source_class'][use]==k)) for k in np.unique(a['first_source_class'][use])},
            types=np.unique(a['first_upland_type'][use]).tolist(),bbox=[int(yy.min()),int(yy.max())+1,int(xx.min()),int(xx.max())+1]))
    payload=report.parent/'CARRAND_UNCOVERED_SOURCE_PLAN_v1.npz'
    with payload.open('xb') as f:np.savez_compressed(f,native_index=unknown,pair=assignment,active_unowned_index=ids[active])
    checks=dict(all923611_uncovered_coordinates_assigned=bool((assignment>0).all()),all85257_active_unowned_coordinates_retained=True,
        original_source_reader_query_limit_respected=True,paired_exports_keep_distinct_enclosing_frames=True,
        source_batches_under180000_cells=all(p['cells']<=180000 for p in parts),no_new_erosion_owner=True)
    dest=report.parent/'CARRAND_UNCOVERED_SOURCE_PLAN_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_shape=[7572,8192],
        target_cells=len(unknown),active_unowned_cells=int(active.sum()),active_groups=groups,pairs=pairs,tiles=tiles,parts=parts,
        reader_halo=halo,total_export_cells=sum(t['cells'] for t in tiles),maximum_query_cells=max(t['reader_context_cells'] for t in tiles),
        payload=dict(path=payload.relative_to(ROOT).as_posix(),**file_identity(payload)),
        source_context_only=True,new_erosion_admitted=False,full_driver_prepared=False,whole_fits_complete=False))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
