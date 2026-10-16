"""Complete source ownership for every remaining small fit dependency.

Each region stays separate. Approved native bank/valley controls are bound from
their complete packs; buffer export, original driver preparation and growth follow.
"""
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain
from carrand_native_land_priority_v2 import NativeLandPriority


def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    deps=load_json(bound(cfg['inputs']['dependencies']));verified=load_json(bound(cfg['inputs']['verified']))
    assert deps['passed'] and verified['passed']
    skip=cfg['already_prepared_regions'];assert skip==cfg['registered_target_regions']
    regions=sorted([r for r in deps['source_regions'] if r['label'] not in skip],key=lambda r:r['label'])
    assert len(regions)==52==len(deps['source_regions']); assert sorted(r['label'] for r in regions)==deps['required_initial_regions']
    initial=load_json(bound(deps['inputs']['initial_domain']));h,w=initial['native_shape'];assert w==8192
    with np.load(bound(initial['payload']),allow_pickle=False) as f:packed=f['packed_initial_source_domain']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']));native={}
    for name in ('bank','valley'):
        r=cfg['inputs']['native_'+name+'_control'];old=terrain.record['inputs']['native_'+name+'_control']
        assert all(r[k]==old[k] for k in ('path','sha256'))
        c=load_json(bound(r));assert c['passed'] and c['approved']
        with np.load(bound(c['payload']),allow_pickle=False) as f:native[name]={k:f[k] for k in f.files}
    land=NativeLandPriority(native['bank'],native['valley']);plans=[];checks={};alltiles=[]
    for row in regions:
        label=row['label'];b=row['source_buffer_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        domain=np.unpackbits(packed[b[0]:b[1]],axis=1,count=w,bitorder='little')[:,b[2]:b[3]].astype(bool)
        labels,_=ndi.label(ndi.distance_transform_edt(~domain)<=4,np.ones((3,3),bool))
        seed=row['first'];ident=labels[seed//w-b[0],seed%w-b[2]];assert ident>0
        component=labels==ident;owned=component&domain;yy,xx=np.where(owned)
        index=(yy+b[0])*w+xx+b[2];target,bank,valley,inner=land.rectangle(b)
        kinds=np.zeros(len(index),np.uint8);floors=np.full(len(index),np.nan);physical_bank=np.zeros(len(index),bool);physical_valley=np.zeros(len(index),bool);physical_inner=np.zeros(len(index),bool)
        for lo in range(0,len(index),1024):
            q=index[lo:lo+1024];sl=slice(lo,lo+len(q));v=terrain.sample_native(q//w,q%w)
            kinds[sl]=v['kind'];floors[sl]=v['minimum_land_m'];physical_bank[sl]=v['bank_contributors']>0;physical_valley[sl]=v['valley_grade_applied'];physical_inner[sl]=v['bank_core']&(v['bank_contributors']>0)
        fixed=(kinds>0)|physical_inner;owned[yy[fixed],xx[fixed]]=False
        local=dict(complete_source_component=int(component.sum())==row['cells'] and len(index)==row['initial_source_domain_cells'],
            component_clear_of_all_buffer_edges=not bool(component[0].any() or component[-1].any() or component[:,0].any() or component[:,-1].any()),
            known_physical_kinds=bool(np.isin(kinds,(0,1,2)).all()),
            exact_native_bank_membership=np.array_equal(bank[yy,xx],physical_bank),
            exact_native_valley_membership=np.array_equal(valley[yy,xx],physical_valley),
            exact_native_inner_bank_membership=np.array_equal(inner[yy,xx],physical_inner),
            every_land_target_finite=bool(np.isfinite(target[bank|valley]).all()),
            water_and_land_controls_disjoint=not bool(((kinds>0)&(physical_bank|physical_valley)).any()),
            all_fixed_cells_excluded=int(owned.sum())==len(index)-int(fixed.sum()),
            held_pass_dependencies_explicit=set(row['possible_held_passes']).issubset(set(deps['required_passes'])))
        tiles=[]
        for y in range(b[0],b[1],128):
            for x in range(b[2],b[3],384):
                box=[y,min(y+128,b[1]),x,min(x+384,b[3])];sl=(slice(y-b[0],box[1]-b[0]),slice(x-b[2],box[3]-b[2]))
                tiles.append(dict(id='fit_region_%03d_%03d'%(label,len(tiles)),initial_region=label,bbox=box,
                    cells=(box[1]-y)*(box[3]-x),source_owned_cells=int(owned[sl].sum())))
        local['complete_export_schedule']=sum(t['cells'] for t in tiles)==owned.size and sum(t['source_owned_cells'] for t in tiles)==int(owned.sum())
        payload=report.parent/('fit_region_%03d_source_plan_v5.npz'%label);use=np.isfinite(floors)&~fixed
        with payload.open('xb') as f:np.savez_compressed(f,packed_source_ownership=np.packbits(owned,axis=1,bitorder='little'),
            native_bbox=np.asarray(b),native_floor_index=index[use],native_floor_m=floors[use])
        doc=report.parent/('CARRAND_FIT_REGION_%03d_SOURCE_PLAN_v5.json'%label)
        write_new_json(doc,dict(passed=all(local.values()),checks={k:bool(v) for k,v in local.items()},inputs=cfg['inputs'],
            initial_region=label,native_bbox=b,buffer_cells=int(owned.size),initial_source_cells=len(index),source_owned_cells=int(owned.sum()),
            excluded_fixed_water_cells=int((kinds==1).sum()),excluded_fixed_island_cells=int((kinds==2).sum()),
            excluded_fixed_inner_bank_cells=int(physical_inner.sum()),finite_reader_floor_cells=int(use.sum()),
            buffer_bank_cells=int(bank.sum()),buffer_valley_cells=int(valley.sum()),buffer_inner_bank_cells=int(inner.sum()),
            held_pass_dependencies=row['possible_held_passes'],saddle_preparation_pending=bool(row['possible_held_passes']),computation_only=True,target_ownership_admitted=False,tiles=tiles,
            parts=[dict(part=i//8+1,tiles=tiles[i:i+8]) for i in range(0,len(tiles),8)],payload=ref(payload),
            source_ownership_stage='after physical fixed-control exclusions; actual driver grouping remains',
            actual_prepared_growth_region_verified=False,full_driver_prepared=False,terrain_grown=False))
        checks.update({'region_%03d_%s'%(label,k):bool(v) for k,v in local.items()})
        plans.append(dict(initial_region=label,control=ref(doc),payload=ref(payload),source_cells=len(index),owned_cells=int(owned.sum()),buffer_cells=int(owned.size)))
        alltiles.extend(tiles)
    checks['every_remaining_dependency_once']=[r['initial_region'] for r in plans]==[r['label'] for r in regions]
    checks['original_known_region_set_unchanged']=set(skip).isdisjoint({r['label'] for r in deps['source_regions']})
    doc=report.parent/'CARRAND_GROWTH_SOURCE_PLANS_v1.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],native_shape=[h,w],already_prepared_regions=skip,
        regions=plans,source_cells=sum(r['source_cells'] for r in plans),owned_cells=sum(r['owned_cells'] for r in plans),
        buffer_cells_including_overlaps=sum(r['buffer_cells'] for r in plans),
        parts=[dict(part=i//8+1,tiles=alltiles[i:i+8]) for i in range(0,len(alltiles),8)],tiles=alltiles,
        computation_only=True,target_ownership_admitted=False,scope_binding=cfg['inputs']['ownership_scope'],independent_verified=False,numeric_source_exported=False,full_driver_prepared=False,terrain_grown=False,
        scope='All 52 computational source regions remain separate after physical exclusions. These masks are source candidates, not new fitting targets or admitted erosion ownership. Passes 19, 21 and 22 remain explicit dependencies. Numeric export, post-saddle grouping and original transient preparation are still pending.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(doc)))
