"""Independent morphology and physical replay for every remaining source plan."""
import hashlib
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_saral_terrain_reader_v14 import SaralSystemTerrain


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['plan']));deps=load_json(bound(cfg['inputs']['dependencies']))
    certified=load_json(bound(cfg['inputs']['verified']))
    assert plan['passed'] and deps['passed'] and certified['passed']
    assert certified['inputs']['candidate']==cfg['inputs']['dependencies'] and all(certified['checks'].values())
    assert plan['inputs']['terrain']==cfg['inputs']['terrain']
    rows={r['label']:r for r in deps['source_regions'] if r['label'] not in cfg['registered_target_regions']}
    assert [r['initial_region'] for r in plan['regions']]==sorted(rows)
    initial=load_json(bound(deps['inputs']['initial_domain']));h,w=initial['native_shape']
    with np.load(bound(initial['payload']),allow_pickle=False) as f:packed=f['packed_initial_source_domain']
    terrain=SaralSystemTerrain(bound(cfg['inputs']['terrain']));controls={}
    for name in ('bank','valley'):
        c=load_json(bound(cfg['inputs']['native_'+name+'_control']))
        assert c['passed'] and c['approved']
        with np.load(bound(c['payload']),allow_pickle=False) as f:controls[name]={k:f[k] for k in f.files}
    by,bx=controls['bank']['native_yx'].T;vy,vx=controls['valley']['native_yx'].T
    bi=by*w+bx;vi=vy*w+vx;core=controls['bank']['bank_core']&(controls['bank']['bank_contributors']>0)
    disk_y,disk_x=np.mgrid[-4:5,-4:5];disk=disk_y**2+disk_x**2<=16
    checks={};summaries=[];allowned=[];alltiles=[]
    for entry in plan['regions']:
        label=entry['initial_region'];row=rows[label];doc=load_json(bound(entry['control']));b=row['source_buffer_bbox'];shape=(b[1]-b[0],b[3]-b[2])
        assert doc['passed'] and doc['initial_region']==label and doc['native_bbox']==b and doc['payload']==entry['payload']
        domain=np.unpackbits(packed[b[0]:b[1]],axis=1,count=w,bitorder='little')[:,b[2]:b[3]].astype(bool)
        # Integer disk dilation independently reproduces distance<=4 grouping.
        near=ndi.binary_dilation(domain,structure=disk,border_value=0)
        labels,_=ndi.label(near,structure=np.ones((3,3),bool));seed=row['first'];chosen=labels[seed//w-b[0],seed%w-b[2]];assert chosen>0
        component=labels==chosen;before=domain&component;yy,xx=np.where(before);index=(yy+b[0])*w+xx+b[2]
        kinds=np.zeros(len(index),np.uint8);inner=np.zeros(len(index),bool);banks=np.zeros(len(index),bool);valleys=np.zeros(len(index),bool);floors=np.full(len(index),np.nan)
        for lo in range(0,len(index),257):
            q=index[lo:lo+257];sl=slice(lo,lo+len(q));v=terrain.sample_native(q//w,q%w)
            kinds[sl]=v['kind'];banks[sl]=v['bank_contributors']>0;valleys[sl]=v['valley_grade_applied'];inner[sl]=v['bank_core']&(v['bank_contributors']>0);floors[sl]=v['minimum_land_m']
        fixed=(kinds>0)|inner;expected=before.copy();expected[yy[fixed],xx[fixed]]=False
        with np.load(bound(doc['payload']),allow_pickle=False) as f:
            actual=np.unpackbits(f['packed_source_ownership'],axis=1,count=shape[1],bitorder='little').astype(bool)
            fi=f['native_floor_index'];fm=f['native_floor_m'];box=f['native_bbox']
        use=np.isfinite(floors)&~fixed;inbank=(by>=b[0])&(by<b[1])&(bx>=b[2])&(bx<b[3]);invalley=(vy>=b[0])&(vy<b[1])&(vx>=b[2])&(vx<b[3])
        local=dict(independent_complete_component=int(component.sum())==row['cells'] and len(index)==row['initial_source_domain_cells'],
            every_owned_cell_exact=np.array_equal(actual,expected),native_registration_exact=list(box)==b,
            all_fixed_exclusions_exact=int(actual.sum())==len(index)-int(fixed.sum())==doc['source_owned_cells'],
            all_dry_floor_indices_exact=np.array_equal(fi,index[use]),all_dry_floor_values_exact=np.array_equal(fm,floors[use]),
            bank_membership_from_original_pack=np.array_equal(banks,np.isin(index,bi)),
            valley_membership_from_original_pack=np.array_equal(valleys,np.isin(index,vi)),
            inner_bank_membership_from_original_pack=np.array_equal(inner,np.isin(index,bi[core])),
            complete_buffer_control_counts=(int(inbank.sum())==doc['buffer_bank_cells'] and int(invalley.sum())==doc['buffer_valley_cells'] and int((inbank&core).sum())==doc['buffer_inner_bank_cells']),
            held_passes_explicit=doc['held_pass_dependencies']==row['possible_held_passes'] and doc['saddle_preparation_pending']==bool(row['possible_held_passes']),
            all_buffer_edges_clear=not bool(component[0].any() or component[-1].any() or component[:,0].any() or component[:,-1].any()))
        coverage=np.zeros(shape,np.uint8)
        for tile in doc['tiles']:
            tb=tile['bbox'];sl=(slice(tb[0]-b[0],tb[1]-b[0]),slice(tb[2]-b[2],tb[3]-b[2]));coverage[sl]+=1
            assert int(actual[sl].sum())==tile['source_owned_cells'] and actual[sl].size==tile['cells']
        local['each_buffer_cell_exported_once']=bool((coverage==1).all())
        local['local_part_schedule_exact']=[t for part in doc['parts'] for t in part['tiles']]==doc['tiles']
        checks.update({'region_%03d_%s'%(label,k):bool(v) for k,v in local.items()})
        allowned.append(index[~fixed]);alltiles.extend(doc['tiles'])
        summaries.append(dict(initial_region=label,owned_cells=int(actual.sum()),bank_cells=doc['buffer_bank_cells'],valley_cells=doc['buffer_valley_cells'],
            owned_sha256=hashlib.sha256(memoryview(np.ascontiguousarray(actual)).cast('B')).hexdigest()))
    ix=np.concatenate(allowned)
    inventory=load_json(bound(cfg['inputs']['inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:assert not f['owners'].ravel()[ix].any()
    scope=load_json(bound(cfg['inputs']['ownership_scope']));assert scope['registered_target_cells']==7098556 and scope['registered_target_regions']==126
    assert scope['context_only_original_regions']==sorted(rows) and not scope['raw_context_completion_promotes_new_fitting_targets']
    checks['all_context_masks_disjoint_from_existing_target_owners']=True
    checks['target_set_unchanged_and_bound']=plan['scope_binding']==cfg['inputs']['ownership_scope'] and plan['computation_only'] and not plan['target_ownership_admitted']
    checks['all_remaining_regions_present']=len(summaries)==len(deps['source_regions'])
    checks['all_region_owned_cells_disjoint']=len(np.unique(ix))==len(ix)
    checks['source_and_buffer_totals_exact']=sum(r['initial_source_domain_cells'] for r in rows.values())==plan['source_cells'] and sum(r['source_buffer_cells'] for r in rows.values())==plan['buffer_cells_including_overlaps']
    checks['all_owned_totals_exact']=len(ix)==plan['owned_cells']
    checks['complete_combined_export_schedule']=alltiles==plan['tiles']==[t for part in plan['parts'] for t in part['tiles']]
    doc=report.parent/'CARRAND_GROWTH_SOURCE_PLANS_VERIFIED_v1.json'
    write_new_json(doc,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=summaries,
        independently_verified_regions=len(summaries),source_cells=plan['source_cells'],owned_cells=len(ix),
        buffer_cells_including_overlaps=plan['buffer_cells_including_overlaps'],export_parts=len(plan['parts']),
        computation_only=True,target_ownership_admitted=False,numeric_source_exported=False,full_driver_prepared=False,terrain_grown=False,
        scope='All 52 computational source masks independently grouped by integer-disk morphology and checked against original physical controls in different query batches. Existing target owners remain disjoint. Pending held passes are retained explicitly; no extra erosion or target admission is implied.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=doc.relative_to(ROOT).as_posix(),**file_identity(doc))))
