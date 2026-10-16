"""Close the complete-source inventory without admitting new erosion or targets."""
from carrand_bounded_job_v1 import ROOT,load_json,file_identity,write_new_json
from launch_carrand_scoped_worker_v5 import bound

def worker(report,profile):
    cfg=load_json(profile)
    for r in cfg['inputs'].values():bound(r)
    plan=load_json(bound(cfg['inputs']['all_plans']));proof=load_json(bound(cfg['inputs']['plan_verification']))
    schedule=load_json(bound(cfg['inputs']['verification_schedule']));scope=load_json(bound(cfg['inputs']['ownership_scope']))
    assert plan['passed'] and proof['passed'] and schedule['passed'] and scope['passed']
    assert proof['inputs']['plan']==cfg['inputs']['all_plans']==schedule['plan']
    regions=[];seen_batches=[];tile_ids=[];checks={}
    for pair in cfg['batches']:
        rr=load_json(bound(pair['receipt']));d=load_json(bound(pair['control']))
        assert rr['passed'] and d['passed'] and not rr['changed'] and rr['accounting']['active_processes']==0 and rr['result']['control']==pair['control']
        assert d['inputs']['all_plans']==cfg['inputs']['all_plans'] and d['inputs']['ownership_scope']==cfg['inputs']['ownership_scope']
        assert d['computation_only'] and not d['target_ownership_admitted'] and not d['actual_growth_ownership_verified']
        seen_batches.append(d['batch'])
        for row in d['regions']:
            sub=load_json(bound(row['control']));bound(row['payload']);assert sub['payload']==row['payload']
            sourceplan=next(r for r in plan['regions'] if r['initial_region']==row['initial_region'])
            pp=load_json(bound(sourceplan['control']))
            assert sub['passed'] and all(sub['checks'].values()) and sub['inputs']['plan']==sourceplan['control']
            assert sub['complete_source_cells']==sourceplan['buffer_cells']==row['source_cells']
            assert sub['movable_source_cells']==sourceplan['owned_cells']==row['context_candidate_cells']
            assert sub['held_pass_dependencies']==pp['held_pass_dependencies']==row['held_pass_dependencies']
            assert sub['saddle_preparation_pending']==pp['saddle_preparation_pending']==row['saddle_preparation_pending']
            assert sub['complete_numeric_source_serialized'] and not sub['actual_growth_ownership_verified'] and not sub['terrain_grown']
            tile_ids.extend(t['id'] for t in sub['source_tiles']);regions.append(row)
            checks['region_%03d_complete_original_source_proof_bound'%row['initial_region']]=True
    regions.sort(key=lambda r:r['initial_region']);ids=[r['initial_region'] for r in regions]
    assert ids==[r['initial_region'] for r in plan['regions']]==scope['context_only_original_regions']
    assert seen_batches==[b['batch'] for b in schedule['batches']]
    assert len(set(tile_ids))==len(tile_ids)==len(plan['tiles']) and sorted(tile_ids)==sorted(t['id'] for t in plan['tiles'])
    assert sum(r['source_cells'] for r in regions)==plan['buffer_cells_including_overlaps']==6291273
    assert sum(r['context_candidate_cells'] for r in regions)==plan['owned_cells']==1374641
    assert scope['registered_target_cells']==7098556 and scope['registered_target_regions']==126
    assert not scope['raw_context_completion_promotes_new_fitting_targets'] and not scope['raw_context_completion_reseeds_height_envelope']
    checks.update(all52_regions_once=True,all202_source_tiles_once=True,complete_source_and_candidate_counts_exact=True,all3_verification_batches_bound=True,
        every_source_payload_retained_and_hash_verified=True,existing126_target_regions_unchanged=True,all7098556_target_cells_unchanged=True,
        all_pending_saddles_preserved=True,no_extra_erosion_admitted=True)
    dest=report.parent/'CARRAND_GROWTH_SOURCES_COMPLETE_v1.json'
    write_new_json(dest,dict(passed=True,checks=checks,inputs=cfg['inputs'],batches=cfg['batches'],regions=regions,
        counts=dict(regions=len(regions),source_tiles=len(tile_ids),source_cells=6291273,context_candidate_cells=1374641,
            independent_source_checks=sum(r['checks'] for r in regions),source_array_bytes=sum(r['payload']['bytes'] for r in regions)),
        held_pass_regions=[dict(initial_region=r['initial_region'],passes=r['held_pass_dependencies']) for r in regions if r['held_pass_dependencies']],
        complete_numeric_source_serialized=True,computation_only=True,target_ownership_admitted=False,actual_growth_component_closure=False,
        full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,
        scope='All complete pre-saddle computational source arrays independently verified and retained. The existing fitting target set is unchanged. Original held-pass effects, transient preparation/global operands and actual growth closure remain required before added erosion.'))
    write_new_json(report,dict(passed=True,control=dict(path=dest.relative_to(ROOT).as_posix(),**file_identity(dest))))
