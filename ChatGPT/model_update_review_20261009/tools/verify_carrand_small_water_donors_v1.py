"""Independently replay corrected water masks and prove every needed donor."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_small_region_context_v1 import context
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    doc=load_json(bound(cfg['inputs']['donors']));assert doc['passed']
    prior=load_json(bound(cfg['inputs']['context_attempt']))
    a,b,core,_=context(cfg);h,w=a['cls'].shape;assert b==doc['native_bbox']
    with np.load(bound(doc['payload']),allow_pickle=False) as f:p={k:f[k] for k in f.files}
    cb=p['water_support_bbox'].tolist();cw=cb[3]-cb[2]
    water=np.unpackbits(p['packed_water_support'],axis=1,count=cw,bitorder='little').astype(bool)
    binding=load_json(bound(cfg['inputs']['source_binding']));part=binding['inputs']['partition']
    assert file_identity(ROOT/part['path'])['sha256']==part['sha256']
    with np.load(ROOT/part['path'],allow_pickle=False) as f:expected=np.isin(f['cls'][cb[0]:cb[1],cb[2]:cb[3]],(0,1,2))
    sl=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]));expected[sl]=a['effective_water']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    rects=((cb[0],b[0],cb[2],cb[3]),(b[1],cb[1],cb[2],cb[3]),(b[0],b[1],cb[2],b[2]),(b[0],b[1],b[3],cb[3]))
    sampled=0
    for ya,yb,xa,xb in rects:
        for y in range(ya,yb):
            for x in range(xa,xb,1024):
                xx=np.arange(x,min(x+1024,xb));yy=np.full(xx.shape,y)
                v=terrain.sample_native(yy,xx);k=v['kind'];row=expected[y-cb[0],xx-cb[2]]
                row[k==1]=True;row[(k==2)|(v['bank_core']&(v['bank_contributors']>0))]=False
                expected[y-cb[0],xx-cb[2]]=row;sampled+=len(xx)
    need=np.zeros((h,w),bool);need[core]=True
    need=ndi.binary_dilation(need,np.ones((3,3),bool),20)&a['post_saddle_domain']&(a['upl_type']>0)
    yy,xx=np.nonzero(need);gy,gx=yy+b[0],xx+b[2]
    wy,wx=np.nonzero(expected);tree=cKDTree(np.column_stack((wy+cb[0],wx+cb[2])))
    distance,_=tree.query(np.column_stack((gy,gx)),workers=1)
    dy=p['water_row'][need].astype(np.int64)-gy;dx=p['water_col'][need].astype(np.int64)-gx
    clearance=np.full(len(gy),np.inf)
    for valid,value in ((cb[0]>0,gy-cb[0]+1),(cb[1]<7572,cb[1]-gy),(cb[2]>0,gx-cb[2]+1),(cb[3]<8192,cb[3]-gx)):
        if valid:np.minimum(clearance,value,out=clearance)
    _,indices=ndi.distance_transform_edt(~expected,return_indices=True)
    checks=dict(entire_corrected_water_mask_exact=np.array_equal(expected,water),
        original_context_water_preserved=np.array_equal(water[sl],a['effective_water']),
        complete_external_ring_replayed=sampled==water.size-h*w,
        independent_kdtree_nearest_distances=np.allclose(distance*distance,dy*dy+dx*dx,rtol=0,atol=1e-8),
        original_edt_donor_coordinates_exact=np.array_equal(indices[0][sl]+cb[0],p['water_row']) and np.array_equal(indices[1][sl]+cb[2],p['water_col']),
        every_needed_donor_is_current_water=bool(water[p['water_row'][need]-cb[0],p['water_col'][need]-cb[2]].all()),
        every_omitted_water_cell_strictly_farther=bool((clearance>distance).all()),
        needed_query_count_exact=int(need.sum())==doc['needed_cells'],
        all_other_context_checks_pass=all(v for k,v in prior['checks'].items() if k!='all_needed_fjord_water_donors_inside_complete_context'))
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'CARRAND_SMALL_WATER_DONORS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_bbox=b,
        needed_cells=int(need.sum()),expanded_cells=sampled,payload=doc['payload'],
        minimum_donor_clearance_px=float((clearance-distance).min()),full_driver_prepared=False,
        scope='Different batching replays all external physical-water, island and inner-bank overrides. KD-tree proves nearest distance independently; EDT replay additionally preserves original tied-donor coordinates. Strict omitted-edge clearance closes every needed query. Original failed local proof remains retained.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
