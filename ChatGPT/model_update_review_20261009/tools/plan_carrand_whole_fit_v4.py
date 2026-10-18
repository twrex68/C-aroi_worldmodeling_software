"""Bind verified terminal raw support to the original whole-fit source.

Metadata only: compiling the exact source packet does not execute or qualify
the numerical fit, and this plan cannot authorize terrain adoption.
"""
import datetime
import json

from prepare_carrand_region143_context_v3 import ROOT, E, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_postgrowth_text_packet_v1 import packet


def control(stem):
    receipt, receipt_ref = passed(stem)
    assert receipt['accounting']['active_processes'] == 0, stem
    result_ref = receipt['result']['control']
    result = read(result_ref['path'])
    assert result['passed'], stem
    return receipt_ref, result_ref, result


def build():
    source_ref = ref(E + 'carrand_whole_fit_source_plan_v3.json')
    source = read(source_ref['path'])
    assert source['passed'] and source['metadata_only']
    driver_ref = source['inputs']['driver']
    assert ref(driver_ref['path']) == driver_ref
    compiled = packet((ROOT / driver_ref['path']).read_text(encoding='utf-8'), source)
    assert not compiled['numerical_execution_performed']
    assert not compiled['numerical_equivalence_qualified']

    completion_ref = ref(E + 'carrand_continuation_chain_v7/COMPLETE.json')
    completion = read(completion_ref['path'])
    assert completion['passed'] and completion['all_requested_raw_growth_complete']
    assert completion['completed_jobs'] == 497
    assert not completion['whole_fits_complete'] and not completion['terrain_complete']

    catalogue_receipt_ref, catalogue_control_ref, catalogue_control = control(
        'carrand_v7_terminal_preservation_v101')
    catalogue_ref = ref(E + 'carrand_data_preservation_v101.json')
    assert catalogue_control_ref['sha256'] == catalogue_ref['sha256']
    assert catalogue_control_ref['bytes'] == catalogue_ref['bytes']
    assert not catalogue_control['failures']

    returns = []
    for region in (121, 143, 4, 12):
        stem = f'carrand_principal_region_{region:03d}_return_v1'
        candidate_receipt, candidate_ref, candidate = control(stem)
        proof_receipt, proof_ref, proof = control(stem + '_verified')
        assert candidate['raw_native_return_complete']
        assert proof['raw_native_returns_verified']
        assert proof['inputs']['candidate'] == candidate_ref
        returns.append(dict(region=region, receipt=candidate_receipt,
                            control=candidate_ref, proof_receipt=proof_receipt,
                            proof=proof_ref))

    assembly_plan_ref = ref(E + 'carrand_native_assembly_plan_v2.json')
    assembly_plan = read(assembly_plan_ref['path'])
    assert assembly_plan['passed'] and assembly_plan['assembly_admissible']
    assert assembly_plan['complete_regions'] == assembly_plan['expected_regions'] == 126
    assert assembly_plan['completed_owned_cells'] == assembly_plan['expected_owned_cells'] == 7098556
    assert not assembly_plan['missing_native_return_regions']

    owned_receipt, owned_ref, owned = control('carrand_complete_owned_native_v1')
    owned_proof_receipt, owned_proof_ref, owned_proof = control(
        'carrand_complete_owned_native_v1_verified')
    assert owned['raw_owned_assembly_complete']
    assert owned_proof['raw_owned_assembly_verified']
    assert owned_proof['inputs']['candidate'] == owned_ref

    support_receipt, support_ref, support = control('carrand_fit_raw_support_v1')
    support_proof_receipt, support_proof_ref, support_proof = control(
        'carrand_fit_raw_support_v1_verified')
    assert support['complete_sparse_raw_fit_support']
    assert support_proof['complete_sparse_raw_fit_support']
    assert support_proof['inputs']['candidate'] == support_ref
    assert all(support['checks'].values())
    assert (support['support_cells'], support['owned_cells'], support['unowned_cells']) == (
        12379258, 7098556, 5280702)
    assert not support_proof['complete_full_sheet_state']
    assert not support_proof['whole_fits_complete']

    return dict(schema='carrand-whole-fit-readiness-v4', passed=True,
                written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                metadata_only=True, inputs=dict(source_plan=source_ref,
                    driver=driver_ref, controller_complete=completion_ref,
                    catalogue=catalogue_ref, catalogue_receipt=catalogue_receipt_ref,
                    assembly_plan=assembly_plan_ref, terminal_returns=returns,
                    owned_raw=owned_ref, owned_raw_receipt=owned_receipt,
                    owned_verified=owned_proof_ref,
                    owned_verified_receipt=owned_proof_receipt,
                    sparse_raw_support=support_ref,
                    sparse_raw_support_receipt=support_receipt,
                    sparse_raw_verified=support_proof_ref,
                    sparse_raw_verified_receipt=support_proof_receipt),
                source_packet=dict(source_text_sha256=compiled['source_text_sha256'],
                    adapted_text_sha256=compiled['adapted_text_sha256'],
                    helpers_text_sha256=compiled['helpers_text_sha256'],
                    line_span=compiled['original_line_span'],
                    scope_change=compiled['scope_change'], compiled=True,
                    numerical_execution_performed=False,
                    numerical_equivalence_qualified=False),
                owned_raw_cells=7098556, unowned_raw_cells=5280702,
                sparse_raw_support_cells=12379258,
                native_raw_ownership_complete=True,
                sparse_raw_fit_support_complete=True,
                complete_full_sheet_state=False,
                numerical_execution_admissible=False,
                whole_fits_complete=False, terrain_complete=False,
                pending_gates=[
                    'Assemble and verify the original full-sheet pre-fit source, class, ceiling, group, pass, lone, protected and physical controls at exact native coordinates.',
                    'Numerically qualify the post-growth scope adapter against the untouched original enclosing function on complete inputs.',
                    'Prove whole-group and spatial operators preserve original origins, boundaries, dtypes and ordering within the bounded policy.',
                    'Execute and independently verify the ordered original whole fits and fitted texture context before terrain adoption.',
                    'Join approved Carrand geography into final terrain, validate hydrology and present required visual plates.'
                ])


if __name__ == '__main__':
    output = E + 'carrand_whole_fit_readiness_v4.json'
    plan = build()
    save(output, plan)
    print(json.dumps(dict(output=output, owned=plan['owned_raw_cells'],
                          unowned=plan['unowned_raw_cells'],
                          support=plan['sparse_raw_support_cells'],
                          numerical_execution_admissible=plan['numerical_execution_admissible'])))
