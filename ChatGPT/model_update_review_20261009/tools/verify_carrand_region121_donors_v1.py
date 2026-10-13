"""Independent whole-sheet clock-distance and water-neighbour verification."""
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_fit_region_context_reader_v3 import context
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    doc=load_json(bound(cfg['inputs']['donors']));assert doc['passed']
    a,b,core,_=context(cfg);h,w=a['cls'].shape
    assert b==doc['native_bbox']
    with np.load(bound(doc['payload']),allow_pickle=False) as z:p={k:z[k] for k in z.files}
    group=load_json(bound(cfg['inputs']['global_groups']))
    with np.load(bound(group['payloads']['type']),allow_pickle=False) as z:whole_um=z['upl_type']>0
    whole_um[b[0]:b[1],b[2]:b[3]]=False
    qy,qx=p['clock_query_row'],p['clock_query_col']
    outside_distance=ndi.distance_transform_edt(~whole_um)[qy,qx]
    checks=dict(independent_whole_sheet_external_distance=np.allclose(outside_distance**2,p['potential_external_distance_squared'],rtol=0,atol=1e-8))
    um=a['post_saddle_domain']&(a['upl_type']>0);whole_um[b[0]:b[1],b[2]:b[3]]=um
    # The exterior is deliberately an overestimate: if it cannot alter which
    # full components touch uplands, uncomputed exterior exclusions cannot.
    near=ndi.binary_dilation(whole_um,np.ones((3,3),bool),3);del whole_um
    binding=load_json(bound(cfg['inputs']['source_binding']));part=binding['inputs']['partition']
    assert file_identity(ROOT/part['path'])['sha256']==part['sha256']
    with np.load(ROOT/part['path'],allow_pickle=False) as z:cls=z['cls']
    assert np.array_equal(np.isin(cls[b[0]:b[1],b[2]:b[3]],(5,6)),np.isin(a['cls'],(5,6)))
    actual=np.zeros(len(qy),bool)
    for code in (5,6):
        lab,n=ndi.label(cls==code,np.ones((3,3),bool));touch=np.zeros(n+1,bool)
        touch[np.unique(lab[near & (lab>0)])]=True;touch[0]=False
        use=touch[lab[qy,qx]] & (cls[qy,qx]==code)
        if code==6:use &= ~um[qy-b[0],qx-b[2]]
        actual |= use
        del lab,touch
    del near
    checks['full_component_external_touch_cannot_change_actual_clock_mask']=np.array_equal(actual,p['clock_actual_need'])
    dy=p['clock_donor_row']-qy;dx=p['clock_donor_col']-qx
    checks['saved_local_distances_exact']=np.array_equal(dy.astype(np.int64)**2+dx.astype(np.int64)**2,p['clock_distance_squared'])
    checks['actual_local_donors_are_eligible']=bool(um[p['clock_donor_row'][actual]-b[0],p['clock_donor_col'][actual]-b[2]].all())
    local_distance=ndi.distance_transform_edt(~um)[qy-b[0],qx-b[2]]
    checks['local_donors_are_nearest']=np.allclose(local_distance**2,p['clock_distance_squared'],rtol=0,atol=1e-8)
    checks['actual_donors_strictly_beat_all_external_candidates']=bool((p['potential_external_distance_squared'][actual]>p['clock_distance_squared'][actual]).all())
    cb=p['water_support_bbox'].tolist();cw=cb[3]-cb[2]
    water=np.unpackbits(p['packed_water_support'],axis=1,count=cw,bitorder='little').astype(bool)
    expected=np.isin(cls[cb[0]:cb[1],cb[2]:cb[3]],(0,1,2));del cls
    sl=(slice(b[0]-cb[0],b[1]-cb[0]),slice(b[2]-cb[2],b[3]-cb[2]));expected[sl]=a['effective_water']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']))
    rects=((cb[0],b[0],cb[2],cb[3]),(b[1],cb[1],cb[2],cb[3]),(b[0],b[1],cb[2],b[2]),(b[0],b[1],b[3],cb[3]))
    for ya,yb,xa,xb in rects:
        for y in range(ya,yb):
            for x in range(xa,xb,1024):
                xx=np.arange(x,min(x+1024,xb));yy=np.full(xx.shape,y)
                v=terrain.sample_native(yy,xx);k=v['kind'];row=expected[y-cb[0],xx-cb[2]]
                row[k==1]=True;row[(k==2)|(v['bank_core']&(v['bank_contributors']>0))]=False;expected[y-cb[0],xx-cb[2]]=row
    checks['entire_water_support_replayed_with_different_batching']=np.array_equal(expected,water)
    need=np.zeros((h,w),bool);need[core]=True
    need=ndi.binary_dilation(need,np.ones((3,3),bool),20)&um&(a['upl_type']==1)
    yy,xx=np.nonzero(need);gy,gx=yy+b[0],xx+b[2]
    wy,wx=np.nonzero(water);tree=cKDTree(np.column_stack((wy+cb[0],wx+cb[2])))
    d,_=tree.query(np.column_stack((gy,gx)),workers=1)
    dy=p['water_row'][need].astype(np.int64)-gy;dx=p['water_col'][need].astype(np.int64)-gx
    checks['independent_water_nearest_distances']=np.allclose(d*d,dy*dy+dx*dx,rtol=0,atol=1e-8)
    checks['all_needed_selected_donors_are_water']=bool(water[p['water_row'][need]-cb[0],p['water_col'][need]-cb[2]].all())
    clearance=np.full(len(gy),np.inf)
    for valid,value in ((cb[0]>0,gy-cb[0]+1),(cb[1]<7572,cb[1]-gy),(cb[2]>0,gx-cb[2]+1),(cb[3]<8192,cb[3]-gx)):
        if valid:np.minimum(clearance,value,out=clearance)
    checks['all_omitted_water_strictly_farther']=bool((clearance>d).all())
    checks={k:bool(v) for k,v in checks.items()}
    dest=report.parent/'CARRAND_REGION121_NONLOCAL_DONORS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],donor_payload=doc['payload'],
        actual_clock_cells=int(actual.sum()),water_needed_cells=int(need.sum()),nonclock_stamp_cells_not_requiring_donor=int((~actual).sum()),
        full_driver_prepared=False,scope='Independent full-sheet EDT for the exterior positive-upland superset and whole-sheet stamp components with possible exterior touches. Water mask replay uses a different batching layout; KD-tree independently proves nearest water. Every actual clock and water query is checked.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
