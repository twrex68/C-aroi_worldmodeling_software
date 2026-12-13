"""Integrator-reviewed admission of two fixed visual relative comparisons only."""
import json
from pathlib import Path
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.evidence.wa33.common import dispatch


def main(a):
    assert declared.record()['declaration']['kind']=='earth_reference_data'
    store=Path('F:/LP-terrain/ChatGPT/world_model/evidence')
    proposalpath=store/'fs97/close_r1/out/PROPOSED-LOCAL-SOURCE-USE.json'
    proposal=load_json(proposalpath)
    for name in ('parent_permission','independent_readback','shape_plate','relative_profiles'):
        ref=proposal[name]
        assert file_identity(Path(ref['path']))=={k:ref[k] for k in ('sha256','bytes')}
    scope=proposal['scopes'][0]
    for name in ('source','mask'):
        ref=scope[name]
        assert file_identity(Path(ref['path']))=={k:ref[k] for k in ('sha256','bytes')}
    readback=load_json(Path(proposal['independent_readback']['path']))
    assert readback['status']=='ORIGINAL_NATIVE_SAMPLE_AND_MASK_READBACK_PASS'
    assert sum(r['cells50'] for r in readback['sections'])==58
    assert sum(r['native_samples'] for r in readback['sections'])==1450
    decision=dict(schema='fixed-visual-relative-source-use-v1',
        status='ADMITTED_FOR_FIXED_REVIEW_ONLY_VISUAL_RELATIVE_COMPARISON',
        integrator_review='Viewed corrected LOCAL-SECTIONS.png, both fixed profiles and source-support mask; read independent complete native-footprint readback. The observable asymmetry and sequence of hollow, interfluve and uneven flanks survive 50 m block means.',
        proposal=dict(path=str(proposalpath),**file_identity(proposalpath)),
        scope=scope,readback=proposal['independent_readback'],plate=proposal['shape_plate'],
        admitted_use='The two fixed visual relative sections in the first alpine recovery comparison only.',
        no_numeric_targets_or_parameter_fitting=True,old_contract_unchanged=True,
        no_other_cells_or_roles_admitted=True,no_new_bank_grade=True,no_world_acceptance=True,
        held=scope['held'],confidence='Local descriptive comparison; original10m/50m supports explicit, absolute error unmeasured, one orogen, no through-valley floor.',
        source_use_is_not_terrain_acceptance=True)
    write_new_json(a.out/'LOCAL_VISUAL_ADMISSION.json',decision)
    print('Two fixed alpine relative-profile views admitted for review only; all numerical, floor, geometry-transfer and seed holds preserved.')


if __name__=='__main__':dispatch(main)
