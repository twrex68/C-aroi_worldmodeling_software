"""Refresh the original whole-fit source gate against all 126 prepared owners.

Metadata only. This does not assemble raw heights or run any fitting operator.
The v1 plan remains the historical 67-owner source inventory.
"""
import argparse
import datetime
import json

from carrand_original_postgrowth_v1 import packet
from carrand_durable_metadata_v1 import save
from plan_carrand_native_assembly_v1 import ROOT, E, read, ref


T = 'ChatGPT/model_update_review_20261009/tools/'
DRIVER = 'ChatGPT/model_update_review_20261009/terrain_candidates_v2/l3_mountain_lem_v48_saral.py'


def bound(name, leaf):
    reference = ref(E + name + '.work/' + leaf + '.json')
    value = read(reference)
    assert value['passed']
    return reference, value


def build(assembly_path):
    prior_ref = ref(E + 'carrand_whole_fit_source_plan_v1.json')
    prior = read(prior_ref)
    assert prior['passed'] and prior['metadata_only'] and not prior['whole_fits_complete']
    driver = ref(DRIVER)
    assert prior['inputs']['driver'] == driver
    _, source_packet = packet((ROOT / DRIVER).read_text(encoding='utf-8'))
    for key in ('original_source_text_sha256', 'original_ast_sha256',
                'adapted_ast_sha256', 'original_statements'):
        assert source_packet[key] == prior['source_packet'][key]
    assert source_packet['stages'] == [
        {key: value for key, value in row.items() if key != 'required_context'}
        for row in prior['source_packet']['stages']]

    context_ref, context = bound('carrand_postfit_context_v6', 'CARRAND_POSTFIT_CONTEXT_v1')
    proof_ref, proof = bound('carrand_postfit_context_verified_v6',
                             'CARRAND_POSTFIT_CONTEXT_VERIFIED_v1')
    assert proof['inputs']['candidate'] == context_ref
    assert all(proof['checks'].values())
    assert len(context['regions']) == 126 and context['owned_cells'] == 7098556
    assert context['checks']['all126_preparations_accounted']
    assert not context['actual_complete_postfit_support']
    assert not context['texture']['actual_raw_and_fitted_context_exported']
    assert not context['whole_fits_complete']

    columns_ref = ref(E + 'carrand_remaining_fit_columns_summary_v1.json')
    columns = read(columns_ref)
    assert columns['passed'] and columns['all_current_owned_fitting_columns_verified']
    assert not columns['complete_fitting_state'] and not columns['whole_fits_complete']
    assert columns['owned_cells'] == context['owned_cells']

    assembly_ref = ref(assembly_path)
    assembly = read(assembly_ref)
    assert assembly['passed'] and assembly['expected_regions'] == 126
    assert assembly['expected_owned_cells'] == context['owned_cells']
    if assembly['assembly_admissible']:
        assert assembly['complete_regions'] == 126
        assert assembly['completed_owned_cells'] == context['owned_cells']
        assert not assembly['missing_native_return_regions']
    else:
        assert assembly['missing_native_return_regions']

    inputs = dict(prior_source_plan=prior_ref, driver=driver,
                  adapter=ref(T + 'carrand_original_postgrowth_v1.py'),
                  current_postfit_inventory=context_ref,
                  current_postfit_verified=proof_ref,
                  owned_column_summary=columns_ref,
                  assembly_plan=assembly_ref)
    for key in ('followers', 'followers_verified', 'spread', 'spread_verified',
                'texture_closed', 'texture_preparations_verified'):
        inputs[key] = prior['inputs'][key]
        read(inputs[key])
    texture = context['texture']
    return dict(schema='carrand-whole-fit-source-plan-v2', passed=True,
        metadata_only=True, written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=inputs, source_packet=prior['source_packet'],
        bound_operand_summary=prior['bound_operand_summary'],
        postfit_context=dict(prepared_owner_regions=126,
            owned_cells=context['owned_cells'],
            texture_target_cells=texture['target_cells'],
            texture_support_cells=texture['support_cells'],
            unowned_texture_context_cells=texture['unowned_context_cells'],
            uncovered_texture_source_cells=texture['uncovered_source_cells'],
            actual_raw_and_fitted_context_exported=False,
            all_owned_columns_verified=True),
        missing_terminal_regions=assembly['missing_native_return_regions'],
        raw_assembly_admissible=assembly['assembly_admissible'],
        numerical_execution_admissible=False, whole_fits_complete=False,
        pending_gates=[
            'Complete the four terminal native returns and independent proofs, then verify full native raw assembly.',
            'Assemble actual prepared, unowned and held fields at original native coordinates; verify every global component, pass and lone record.',
            'Qualify the scope adapter numerically against the untouched enclosing function.',
            'Prove whole-group and spatial operators preserve original origins, boundaries, dtypes and ordering within the bounded policy.',
            'Execute and independently verify the original whole fit before any downstream terrain or hydrology adoption.',
        ],
        scope='Current all126-owner source inventory and admission gaps only. No raw assembly, whole fit or terrain adoption is performed.')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--assembly-plan', default=E + 'carrand_native_assembly_plan_v1.json')
    ap.add_argument('--output', default=E + 'carrand_whole_fit_source_plan_v2.json')
    args = ap.parse_args()
    result = build(args.assembly_plan)
    save(args.output, result)
    print(json.dumps(dict(output=args.output, owner_regions=126,
        raw_assembly_admissible=result['raw_assembly_admissible'],
        numerical_execution_admissible=False,
        missing_terminal_regions=result['missing_terminal_regions'])))
