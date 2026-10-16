"""Carry original saddle fields and measure complete computation-only components."""
import gc
import numpy as np
from scipy import ndimage as ndi
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_growth_saddle_sources_v1 import MAPPING,CASTS,PASS_KEYS,RAW_KEYS,providers,overlap,local

def ref(path):return dict(path=path.relative_to(ROOT).as_posix(),**file_identity(path))

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    complete=load_json(bound(cfg['inputs']['complete_sources']));assert complete['passed']
    source_rows=[dict(row,**{k:load_json(bound(row['control']))[k] for k in ('native_bbox','native_shape')}) for row in complete['regions']]
    ps,held=providers(cfg,source_rows);rows=[];checks={};all_owned=[];total_bytes=0
    inventory=load_json(bound(cfg['inputs']['inventory']))
    with np.load(bound(inventory['payload']),allow_pickle=False) as f:existing=f['owners']
    for row in source_rows:
        label=row['initial_region'];b=row['native_bbox']
        with np.load(bound(row['payload']),allow_pickle=False) as f:raw={k:f[k] for k in f.files}
        a=dict(raw);shape=tuple(row['native_shape']);initial=raw['saved_own']
        before=~raw['driver_protect']&(raw['u_shape']>0)&(np.isin(raw['cls'],(4,5,6,11))|raw['lem_extra'])
        for k in MAPPING:a[k]=raw[k].astype(CASTS.get(k,raw[k].dtype),copy=True)
        for k in PASS_KEYS:a[k]=np.ones(shape,np.float64) if k=='ps_wapp' else np.zeros(shape,bool)
        a['post_saddle_domain']=before.copy();contacts=[];patch_covered=np.zeros(shape,bool)
        for p in ps:
            provider_covered=np.zeros(shape,bool)
            for hp in p['passes']:
                cut=overlap(b,hp['padded_bbox'])
                if cut is None:continue
                ss=local(cut,b);old=local(cut,p['bbox']);contacts.append(hp['label'])
                for k in RAW_KEYS:
                    assert raw[k][ss].dtype==p['raw'][k][old].dtype and raw[k][ss].tobytes()==p['raw'][k][old].tobytes(),(label,hp['label'],k)
                # Overlapping supports from one provider already contain the
                # final original ordered result; repeated assignment is exact.
                assert not (patch_covered[ss]&~provider_covered[ss]).any()
                for k,v in MAPPING.items():
                    assert a[k].dtype==p['post'][v].dtype;a[k][ss]=p['post'][v][old]
                for k,v in ((*((k,k) for k in PASS_KEYS),('post_saddle_domain','dom'))):a[k][ss]=p['post'][v][old]
                patch_covered[ss]=True;provider_covered[ss]=True
        wanted=[p['label'] for p in held['components'] if overlap(b,p['padded_bbox'])]
        assert sorted(contacts)==wanted
        expected=((before|a['ps_rel'])&~a['ps_crest']&~a['ps_spur'])&~a['fixed']
        assert np.array_equal(expected,a['post_saddle_domain'])
        near=ndi.distance_transform_edt(~expected)<=4;lab,n=ndi.label(near,np.ones((3,3),bool))
        ids=np.unique(lab[initial&expected]);assert len(ids)>0 and ids[0]>0
        connected=np.isin(lab,ids);selected=connected&expected
        assert not (connected[0].any() or connected[-1].any() or connected[:,0].any() or connected[:,-1].any())
        assert not (selected&~initial&~a['ps_rel']).any()
        assert not (initial&~selected&~(a['ps_crest']|a['ps_spur'])).any()
        assert not (selected&(a['driver_protect']|a['fixed'])).any()
        yy,xx=np.where(selected);index=(yy+b[0])*8192+xx+b[2]
        assert not existing.ravel()[index].any();all_owned.append(index)
        a.update(initial_source_domain=before,candidate_growth_own=selected)
        component_rows=[]
        for ident in ids:
            use=(lab==ident)&expected;y,x=np.where(use)
            component_rows.append(dict(local_component=int(ident),cells=len(y),first_native_index=int((y[0]+b[0])*8192+x[0]+b[2]),bbox=[int(y.min()+b[0]),int(y.max()+b[0]+1),int(x.min()+b[2]),int(x.max()+b[2]+1)]))
        counts=dict(initial_candidate_cells=int(initial.sum()),post_saddle_candidate_cells=int(selected.sum()),added_cells=int((selected&~initial).sum()),removed_cells=int((initial&~selected).sum()),candidate_components=len(ids),all_buffer_domain_cells=int(expected.sum()),pass_support_cells=int(patch_covered.sum()))
        local_checks=dict(all_original_source_overlap_bytes_exact=True,all_held_support_contacts_carried=True,original_global_casts=True,original_domain_rule_exact=True,complete_radius4_components=True,only_original_pass_releases_added=True,only_original_held_cells_removed=True,no_existing_target_owner_overlap=True,initial_source_mask_retained=np.array_equal(a['saved_own'],initial),fixed_heights_original_cast=np.array_equal(a['z_start'][a['fixed']],raw['z_start'][a['fixed']].astype(np.float32)),dry_shore_floors_met=bool((a['z_start']>=a['carrand_minimum_land_height_m']-.002).all()))
        assert all(local_checks.values()),(label,local_checks)
        payload=report.parent/('context_region_%03d_postsaddle_source_v1.npz'%label)
        with payload.open('xb') as f:np.savez_compressed(f,**a)
        total_bytes+=payload.stat().st_size;assert total_bytes<230*1048576
        rowdoc=report.parent/('CARRAND_CONTEXT_REGION_%03d_POSTSADDLE_SOURCE_v1.json'%label)
        write_new_json(rowdoc,dict(passed=True,checks=local_checks,inputs=cfg['inputs'],initial_region=label,native_bbox=b,native_shape=list(shape),source=row['control'],source_payload=row['payload'],payload=ref(payload),counts=counts,held_pass_contacts=wanted,components=component_rows,computation_only=True,new_erosion_admitted=False,full_driver_prepared=False))
        rows.append(dict(initial_region=label,control=ref(rowdoc),payload=ref(payload),native_bbox=b,counts=counts,held_pass_contacts=wanted))
        checks['region_%03d_original_saddles_and_complete_candidates'%label]=True
        del raw,a,near,lab,expected,selected,connected,initial,before;gc.collect()
    indices=np.concatenate(all_owned);assert len(indices)==len(np.unique(indices))
    active=load_json(bound(cfg['inputs']['active_context']))
    with np.load(bound(active['payload']),allow_pickle=False) as f:needed=f['native_index']
    indices.sort();ix=np.searchsorted(indices,needed);assert (ix<len(indices)).all() and np.array_equal(indices[ix],needed)
    checks.update(all52_regions_once=[r['initial_region'] for r in rows]==[r['initial_region'] for r in complete['regions']],candidate_components_disjoint=True,all504803_active_context_cells_selected=len(needed)==504803,existing_target_scope_unchanged=True,no_extra_erosion_admitted=True)
    dest=report.parent/'CARRAND_GROWTH_POSTSADDLE_SOURCES_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],regions=rows,counts=dict(regions=len(rows),source_cells=sum((r['native_bbox'][1]-r['native_bbox'][0])*(r['native_bbox'][3]-r['native_bbox'][2]) for r in rows),initial_candidate_cells=sum(r['counts']['initial_candidate_cells'] for r in rows),post_saddle_candidate_cells=len(indices),added_cells=sum(r['counts']['added_cells'] for r in rows),removed_cells=sum(r['counts']['removed_cells'] for r in rows),candidate_components=sum(r['counts']['candidate_components'] for r in rows),required_active_context_cells=len(needed),payload_bytes=total_bytes),independent_verified=False,actual_component_candidates_complete=True,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,scope='Original global casts and all intersecting verified saddle effects carried into complete source buffers. Candidate computation components are complete and cover all required active unowned context. Existing saved source masks and fitting targets are unchanged. Independent verification, expanded transient preparation and working-grid admission still follow.'))
    write_new_json(report,dict(passed=all(checks.values()),control=ref(dest)))
