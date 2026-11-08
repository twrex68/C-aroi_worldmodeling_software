"""Bind index-only raw-context survey and verifier at a v5 idle boundary."""
import argparse
from prepare_carrand_region143_context_v3 import ROOT, P, E, T, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_process_identity_v2 import process_identity
from launch_carrand_scoped_worker_v5 import validate_policy


CHAIN = E + 'carrand_continuation_chain_v5/'
TAG = 'raw_context_overlap_v1'
STEM = 'carrand_raw_context_overlap_v1'
SOURCES = (
    ('unowned_heights', 'unowned_heights_verified', 'carrand_unowned_height_context_v1',
     'carrand_unowned_height_context_v1_verified'),
    ('unowned_domain', 'unowned_domain_verified', 'carrand_unowned_domain_v1',
     'carrand_unowned_domain_v1_verified'),
    ('source_columns', 'source_columns_verified', 'carrand_uncovered_source_columns_v1',
     'carrand_uncovered_source_columns_v1_verified'),
    ('context_returns', 'context_returns_verified', 'carrand_context_native_returns_v1',
     'carrand_context_native_returns_verified_v1'),
    ('native195', 'native195_verified', 'carrand_native195_return_v1',
     'carrand_native195_return_verified_v1'),
    ('postfit_context', 'postfit_context_verified', 'carrand_postfit_context_v6',
     'carrand_postfit_context_verified_v6'),
)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('phase', choices=('survey', 'verify'))
    phase = ap.parse_args().phase
    launch = read(E + 'carrand_continuation_chain_v5_launch.json')
    state = process_identity(launch['controller_pid'])
    assert state['live'] and state['creation_filetime'] == launch['creation_filetime']
    assert not (ROOT / CHAIN / 'STOPPED.json').exists()
    hold_ref = ref(CHAIN + 'HOLD_' + TAG + '.json')
    ack_ref = ref(CHAIN + 'ACK_' + TAG + '.json')
    hold = read(hold_ref['path'])
    ack = read(ack_ref['path'])
    assert hold['controller_pid'] == ack['controller_pid'] == state['pid']
    assert hold['creation_filetime'] == state['creation_filetime']
    assert ack['hold'] == hold_ref
    assert not ack['worker_active'] and not ack['numerical_job_interrupted']
    assert not (ROOT / CHAIN / ('RELEASE_' + TAG + '.json')).exists()
    output_stem = STEM if phase == 'survey' else STEM + '_verified'
    assert not (ROOT / E / (output_stem + '.json')).exists()

    base = read(P + 'carrand_unowned_height_context_v1.json')
    cfg = dict(worker_api='profile', controller_pid=state['pid'],
        inputs=dict(runtime_probe=base['inputs']['runtime_probe'],
                    boundary_hold=hold_ref, boundary_ack=ack_ref),
        execution=dict(scope_id=base['execution']['scope_id'], phase='policy-check',
                       policy=base['execution']['policy'], prerequisites=[]))
    for name, proof_name, stem, proof_stem in SOURCES:
        candidate, _ = passed(stem)
        proof, proof_receipt = passed(proof_stem)
        candidate_ref = candidate['result']['control']
        proof_ref = proof['result']['control']
        proof_doc = read(proof_ref['path'])
        assert proof_doc['passed'] and all(proof_doc['checks'].values())
        assert proof_doc['inputs']['candidate'] == candidate_ref
        cfg['inputs'][name] = candidate_ref
        cfg['inputs'][proof_name] = proof_ref
        cfg['execution']['prerequisites'].append(dict(
            stage=name, receipt=proof_receipt, control=proof_ref))
    module = 'survey_carrand_raw_context_overlap_v1'
    if phase == 'verify':
        candidate, candidate_receipt = passed(STEM)
        cfg['inputs']['candidate'] = candidate['result']['control']
        cfg['execution']['prerequisites'].append(dict(
            stage='candidate_overlap', receipt=candidate_receipt,
            control=candidate['result']['control']))
        module = 'verify_carrand_raw_context_overlap_v1'
    cfg.update(worker_module=module, worker_source=ref(T + module + '.py'),
               algorithm_signature='carrand-raw-context-index-overlap-v1')
    deps = read(base['inputs']['provenance_dependencies']['path'])
    sources = {row['path']: row for row in deps['sources']}
    for name in ('survey_carrand_raw_context_overlap_v1',
                 'verify_carrand_raw_context_overlap_v1',
                 'prepare_carrand_raw_context_overlap_v1',
                 'carrand_process_identity_v2'):
        sources[T + name + '.py'] = ref(T + name + '.py')
    deps['sources'] = [sources[key] for key in sorted(sources)]
    save(P + output_stem + '_dependencies.json', deps)
    cfg['inputs']['provenance_dependencies'] = ref(P + output_stem + '_dependencies.json')
    validate_policy(cfg)
    save(P + output_stem + '.json', cfg)
    print(dict(report=E + output_stem + '.json', held_next=ack['next_task'],
               source_products=len(SOURCES), phase=phase))


if __name__ == '__main__':
    main()
