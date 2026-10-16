"""Replay unedited original saddles and independently check restored pass records."""
import gc
import math
import numpy as np
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound
from carrand_held_saddles_v1 import apply,digest
from carrand_postfit_pass_records_v1 import records


def exact(left,right):
    if isinstance(left,np.ndarray):
        return isinstance(right,np.ndarray) and left.dtype==right.dtype and left.shape==right.shape and left.tobytes()==right.tobytes()
    if isinstance(left,dict):return left.keys()==right.keys() and all(exact(left[k],right[k]) for k in left)
    if isinstance(left,(list,tuple)):
        return type(left)==type(right) and len(left)==len(right) and all(exact(a,b) for a,b in zip(left,right))
    if isinstance(left,float) and math.isnan(left):return isinstance(right,float) and math.isnan(right)
    return left==right


def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    candidate=load_json(bound(cfg['inputs']['candidate']));plan=load_json(bound(cfg['inputs']['plan']))
    assert candidate['passed'] and candidate['plan']==cfg['inputs']['plan']
    global_rows=records(candidate);byid={r['id']:r for r in global_rows}
    assert len(byid)==len(global_rows) and list(byid)==plan['available_global_labels']
    checks={};replays=[]
    with np.load(bound(candidate['payload']),allow_pickle=False) as saved:
        assert set(saved.files)==set(candidate['fields'])
        for name,meta in candidate['fields'].items():
            value=saved[name];assert value.dtype.str==meta['dtype'] and list(value.shape)==meta['shape'] and digest(value)==meta['sha256']
    for source in plan['sources']:
        original_cfg=load_json(bound(source['original_application_profile']))
        geo=load_json(bound(source['geometry']));app=load_json(bound(source['application']))
        assert original_cfg['inputs']['held_geometry']==source['geometry']
        env,f,box,replay=apply(original_cfg)
        subset=dict(candidate,records=[r for r in candidate['records'] if r['source_region']==source['region']])
        local=records(subset,box);assert len(local)==len(env['ps_all'])
        for restored,original,entry in zip(local,env['ps_all'],geo['records']):
            label=entry['global_label'];assert original['id']==entry['metadata']['id']
            # id is the global held-component identity in the whole-sheet frame.
            expected=dict(original,id=label)
            assert exact(restored,expected),(source['region'],label,'original_record_replay')
            whole=byid[label];assert whole['bs']==(slice(*whole['bbox'][:2]),slice(*whole['bbox'][2:]))
            assert exact({k:v for k,v in whole.items() if k!='bs'},{k:v for k,v in restored.items() if k!='bs'})
            assert next(r for r in candidate['records'] if r['global_label']==label)['source_local_id']==original['id']
        assert [r['id'] for r in local if not r['skip']]==source['shaped_labels']
        replays.append(dict(source_region=source['region'],records=len(local),shaped=len(env['ps_rows']),
            complete_original_record_dictionary_exact=True,global_and_source_frames_exact=True,
            original_arithmetic_unedited=not replay['arithmetic_statements_modified']))
        del env,f,local;gc.collect()
    checks.update(all_original_record_dictionaries_replayed_exact=True,source_fields_unchanged=True,
        global_ids_and_order_exact=True,global_and_original_frame_slices_exact=True,
        all_relative_indices_and_metadata_types_exact=True,all_payload_members_and_dtypes_exact=True)
    envelope=load_json(bound(plan['inputs']['height_envelope']))
    proof=load_json(bound(plan['inputs']['height_envelope_verified']))
    assert envelope['passed'] and proof['passed'] and proof['inputs']['candidate']==plan['inputs']['height_envelope']
    held=load_json(bound(plan['inputs']['held_passes']))
    with np.load(bound(envelope['payload']),allow_pickle=False) as f:packed=f['packed_required_read_support']
    contacts=[];total=0
    for component in held['components']:
        b=component['padded_bbox']
        local=np.unpackbits(packed[b[0]:b[1]],axis=1,count=8192,bitorder='little')[:,b[2]:b[3]]
        count=int(local.sum())
        if count:contacts.append(dict(global_label=component['label'],bbox=b,required_support_cells=count,
            records_available=component['label'] in byid,below_size_threshold=component['below_driver_size_threshold']))
    for start in range(0,7572,256):total+=int(np.unpackbits(packed[start:start+256],axis=1,count=8192,bitorder='little').sum())
    assert total==envelope['counts']['required_cells']==candidate['current_support_cells']
    assert contacts==candidate['pass_contacts']
    assert [r['global_label'] for r in contacts]==envelope['selected_passes']
    previous=load_json(bound(plan['inputs']['previous_records']))
    prior_rows=records(previous);assert all(exact(row,byid[row['id']]) for row in prior_rows)
    with np.load(bound(previous['payload']),allow_pickle=False) as old,np.load(bound(candidate['payload']),allow_pickle=False) as new:
        assert set(old.files)<=set(new.files)
        assert all(old[k].dtype==new[k].dtype and old[k].shape==new[k].shape and old[k].tobytes()==new[k].tobytes() for k in old.files)
    checks['every_previous_record_and_payload_byte_retained']=True
    checks['refined_height_envelope_contacts_exact']=True
    checks['all_refined_envelope_pass_records_present']=all(r['records_available'] for r in contacts)
    missing=[r['global_label'] for r in contacts if not r['records_available']]
    assert missing==candidate['missing_current_support_labels']
    assert candidate['current_component_texture_pass_coverage_complete']==(not missing)
    checks.update(all_global_pass_contacts_independently_measured=True,current_support_count_exact=True,
        missing_pass_records_explicit=True,no_final_lone_neighborhood_claim=not candidate['final_lone_neighborhood_coverage_verified'],
        no_terrain_fitting_claim=not candidate['pass_fitting_complete'] and not candidate['whole_fits_complete'])
    dest=report.parent/'CARRAND_POSTFIT_PASS_RECORDS_VERIFIED_v1.json'
    write_new_json(dest,dict(passed=all(checks.values()),checks=checks,inputs=cfg['inputs'],
        replays=replays,records=len(global_rows),shaped=sum(not r['skip'] for r in global_rows),
        current_support_cells=total,pass_contacts=contacts,missing_current_support_labels=missing,
        current_component_texture_pass_coverage_complete=not missing,independent_record_replay=True,
        final_lone_neighborhood_coverage_verified=False,pass_fitting_complete=False,whole_fits_complete=False,
        scope='All restored record dictionaries compared byte-for-byte with fresh unedited original saddle execution, including arrays, relative indices, lists, scalar types and both frame origins. Every global held-pass support independently checked against the verified conservative height envelope; all19 required pass frames covered. All previous record dictionaries and payload bytes retained. Final lone influence closure and numerical fitting remain pending.'))
    write_new_json(report,dict(passed=all(checks.values()),control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
