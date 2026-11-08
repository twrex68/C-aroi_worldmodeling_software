"""Refresh whole-fit admission after exact unowned raw-context verification.

Metadata only. Terminal owned returns and all fitted-state operands remain
explicit blockers; no numerical fit or terrain adoption occurs here.
"""
import argparse
import datetime
import json

from carrand_durable_metadata_v1 import save
from plan_carrand_native_assembly_v1 import E, read, ref
from plan_carrand_whole_fit_v2 import build as prior_build


def build(assembly_path):
    plan = prior_build(assembly_path)
    candidate_ref = ref(E + 'carrand_unowned_raw_context_candidate_v1.work/CARRAND_UNOWNED_RAW_CONTEXT_v1.json')
    proof_ref = ref(E + 'carrand_unowned_raw_context_verified_v1.work/CARRAND_UNOWNED_RAW_CONTEXT_VERIFIED_v1.json')
    candidate, proof = read(candidate_ref), read(proof_ref)
    assert candidate['passed'] and candidate['unowned_raw_complete']
    assert proof['passed'] and proof['unowned_raw_complete']
    assert all(candidate['checks'].values()) and all(proof['checks'].values())
    assert proof['inputs']['candidate'] == candidate_ref
    assert candidate['source_counts'] == dict(prepared_held=4271834,
        retained_raw=504803, source_only_held=504065)
    assert proof['cells'] == 5280702
    assert not candidate['full_raw_surface_complete'] and not proof['full_raw_surface_complete']
    assert not plan['raw_assembly_admissible'] and not plan['numerical_execution_admissible']
    plan.update(schema='carrand-whole-fit-source-plan-v3',
                written_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
    plan['inputs']['unowned_raw_context'] = candidate_ref
    plan['inputs']['unowned_raw_context_verified'] = proof_ref
    plan['postfit_context']['unowned_raw_context_cells_verified'] = proof['cells']
    plan['postfit_context']['unowned_raw_pre_fit_complete'] = True
    plan['postfit_context']['actual_raw_and_fitted_context_exported'] = False
    plan['raw_assembly_admissible'] = False
    plan['numerical_execution_admissible'] = False
    plan['whole_fits_complete'] = False
    plan['pending_gates'] = [
        'Complete the four terminal native returns and independent proofs, then verify all126 owned native raw cells and complete raw assembly.',
        'Assemble original full-sheet pre-fit source, class, ceiling, group, pass, lone, protected and physical control fields at exact native coordinates.',
        'Qualify the post-growth scope adapter numerically against the untouched enclosing function.',
        'Prove whole-group and spatial operators preserve original origins, boundaries, dtypes and ordering within the bounded policy.',
        'Execute and independently verify the ordered original whole fits and fitted texture context before terrain adoption.',
    ]
    plan['scope'] = ('All5,280,702 required unowned raw pre-fit cells verified. '
                     'Four owned terminal returns and complete owned/raw/fitted state remain pending; no fit or terrain adoption.')
    return plan


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--assembly-plan', default=E + 'carrand_native_assembly_plan_v1.json')
    parser.add_argument('--output', default=E + 'carrand_whole_fit_source_plan_v3.json')
    args = parser.parse_args()
    result = build(args.assembly_plan)
    save(args.output, result)
    print(json.dumps(dict(output=args.output,
        unowned_raw_cells=result['postfit_context']['unowned_raw_context_cells_verified'],
        raw_assembly_admissible=result['raw_assembly_admissible'],
        numerical_execution_admissible=result['numerical_execution_admissible'],
        missing_terminal_regions=result['missing_terminal_regions'])))
