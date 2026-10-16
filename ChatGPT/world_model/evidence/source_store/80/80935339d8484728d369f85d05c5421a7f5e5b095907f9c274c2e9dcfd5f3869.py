"""Bind all126 source/preparation regions and run only at a cooperative boundary."""
import argparse
import datetime
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import current,held,CHAIN
from launch_carrand_scoped_worker_v5 import validate_policy

TAG='all_owner_postfit_context_v1'


def main():
    ap=argparse.ArgumentParser();ap.add_argument('phase',choices=('plan','hold','build','verify'));a=ap.parse_args()
    if a.phase=='plan':
        old=read(P+'carrand_postfit_context_v5.json')
        prior=read(old['inputs']['membership']['path'])
        columns_ref=ref(E+'carrand_remaining_fit_columns_plan_v1.json');columns=read(columns_ref['path'])
        summary_ref=ref(E+'carrand_remaining_fit_columns_summary_v1.json');summary=read(summary_ref['path'])
        assert summary['passed'] and columns['expected_regions']==126
        rows=[{k:r[k] for k in ('initial_region','preparation','source','owned_cells')} for r in columns['regions']]
        assert len({r['initial_region'] for r in rows})==126
        assert sum(r['owned_cells'] for r in rows)==7098556
        byid={r['initial_region']:r for r in rows}
        for r in prior['regions']:
            assert byid[r['initial_region']]['preparation']==r['preparation']
            assert byid[r['initial_region']]['source']==r['source']
        save(E+'carrand_all_owner_fit_membership_v1.json',dict(passed=True,metadata_only=True,
            inputs=dict(fit_support=prior['inputs']['fit_support'],owned_column_plan=columns_ref,owned_column_summary=summary_ref,
                        prior_membership=old['inputs']['membership']),
            regions=rows,total_owned_cells=7098556,original_regions=67,added_regions=59,
            scope='Exact126 source/preparation identities. No new geometry, arrays, fitting or growth.'))
        print('Bound126 original preparations.');return
    if a.phase=='hold':
        state=current();save(CHAIN+'HOLD_'+TAG+'.json',dict(controller_pid=state['pid'],creation_filetime=state['creation_filetime'],
            requested_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            reason='Extend original global component, nearest-range and texture-support inventory from67 to126 verified owners; independently verify and retain it. Finish active erosion step first; no fitted terrain or geography change.'))
        print(dict(hold=TAG,controller=state));return
    identity=held(TAG)
    cfg=read(P+'carrand_postfit_context_v5.json');deps=read(cfg['inputs']['provenance_dependencies']['path'])
    cfg['inputs']['membership']=ref(E+'carrand_all_owner_fit_membership_v1.json')
    cfg['inputs']['boundary_hold']=ref(CHAIN+'HOLD_'+TAG+'.json')
    cfg['inputs']['boundary_ack']=ref(CHAIN+'ACK_'+TAG+'.json')
    cfg['controller_pid']=identity['controller_pid']
    old,oldr=passed('carrand_postfit_context_verified_v5')
    oldproof=read(old['result']['control']['path'])
    cfg['inputs']['previous_inventory']=oldproof['inputs']['candidate']
    cfg['inputs']['previous_verified']=old['result']['control']
    col,colr=passed('carrand_fit_columns_upland_source_v1_verified')
    colproof=read(col['result']['control']['path']);candidate=read(colproof['inputs']['candidate']['path'])
    cfg['inputs']['owned_columns_payload']=candidate['payload']
    cfg['inputs']['owned_columns_verified']=col['result']['control']
    cfg['execution']['prerequisites'].extend([
        dict(stage='old_component_inventory',receipt=oldr,control=old['result']['control']),
        dict(stage='all_owned_columns',receipt=colr,control=col['result']['control'])])
    stem='carrand_postfit_context_v6';module='survey_carrand_postfit_context_v6'
    if a.phase=='verify':
        result,rr=passed(stem);cfg['inputs']['candidate']=result['result']['control']
        cfg['execution']['prerequisites'].append(dict(stage='inventory',receipt=rr,control=result['result']['control']))
        stem='carrand_postfit_context_verified_v6';module='verify_carrand_postfit_context_v6'
    cfg.update(worker_module=module,worker_source=ref(T+module+'.py'),
        algorithm_signature='carrand-postfit-context-all126-v6|'+cfg['inputs']['membership']['sha256'])
    sources={r['path']:r for r in deps['sources']}
    for name in ('extend_carrand_postfit_context_v6','survey_carrand_postfit_context_v6','verify_carrand_postfit_context_v6',
                 'prepare_carrand_postfit_context_v6','carrand_controller_identity_v2','carrand_process_identity_v2'):
        sources[T+name+'.py']=ref(T+name+'.py')
    deps['sources']=[sources[k] for k in sorted(sources)]
    save(P+stem+'_dependencies.json',deps);cfg['inputs']['provenance_dependencies']=ref(P+stem+'_dependencies.json')
    validate_policy(cfg);save(P+stem+'.json',cfg)
    print(dict(report=E+stem+'.json',boundary=identity['next_task']))


if __name__=='__main__':main()
