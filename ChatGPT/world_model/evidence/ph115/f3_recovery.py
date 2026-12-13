"""Record the quality regression and recover the approved producer baseline."""
import json
from datetime import datetime,timezone
from pathlib import Path
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared
from world_model.evidence.ph115.progress import write

def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115')
    assert all(json.loads(p.read_bytes())['accounting']['active_processes']==0 for p in base.glob('*_owner.result.json'))
    accepted=Path('F:/LP-terrain/terrain/fjord-review/LP-F3-531-v5-14a4da0f00/candidate.tif')
    identity=file_identity(accepted)
    assert identity['sha256']=='14a4da0f00781d08a03dc7971e70aba73b7f3358ba2dc44663f14784854b7d34'
    files=['fv31/build.py','fv31/form.py','fv32/build.py','fv32/relief.py','fv32/map.py']
    record=dict(written_utc=datetime.now(timezone.utc).isoformat(),
        user_question_verbatim='how has progress regressed this far from the detail in the coastal reference created before?',
        question_is_not_a_new_terrain_ruling=True,approved_F3=dict(path=str(accepted),**identity),
        accepted_terrain_unchanged=True,
        complete_producer_sources={name:file_identity(a.root/'ChatGPT/world_model/evidence'/name) for name in files},
        failure=['F3 was reduced to selected channel/shape helpers rather than its full geographic and landform context.',
            'The three-family adaptation reused a synthetic 57-reach template and forced broad floor repairs.',
            'The subsequent replacement simulation began with an inadequate geologic body and mesh-dominated slopes.',
            'Numerical proofs were allowed to occupy the main development path despite a visibly failing quality comparison.'],
        recovery=['Use the complete approved F3 construction as the minimum visual and structural regression baseline.',
            'Retain useful source research, routing and material checks as subordinate tools for specific defects.',
            'Repair body, floors, walls, ridges and joins together; show matched-scale F3/Boulder comparison before class expansion.',
            'Do not reuse failed prototype heights, fixed synthetic drainage templates or unsupported dry fills.'],
        new_process_path_auto_advance_stopped=True,all_441_rulings_preserved=True,
        terrain_acceptance=False,production_expansion_held=True,propagation_allowed=False,
        remaining_author_terrain_decisions=[])
    write(base/'F3-RECOVERY.json',record)
    text='# F3 quality regression and recovery\n\nThe author asks why progress has regressed from the earlier coastal reference. The approved F3 terrain is intact and its exact hash was verified. The failure is the development path: selected fjord helpers lost the complete landform context, then a replacement simulation started from an inadequate body. Numerical conservation and restart checks do not establish the required terrain appearance.\n\nNo further automatic forward evolution of the replacement path is scheduled. Its scientific findings and tested utilities remain available for specific repairs. The next work is to recover the complete F3 construction contract, identify which whole-body and detail components were lost during generalization, and repair the three-family constructors while maintaining that quality floor. Do not transplant fjord geometry into other classes. Do not reuse rejected prototype heights or the fixed synthetic network. All authored terrain and navigation rulings survive. The required three-family review and full LP terrain build remain unfinished.\n'
    (base/'CONTINUE.md').write_text(text,encoding='utf-8')
    for path in (base/'LIVE_STATUS.json',Path('F:/LP-terrain/restart/reference-work/CURRENT.json')):
        value=json.loads(path.read_bytes())
        value.update(current_work='F3 producer and quality-baseline recovery after author identified regression.',
            work_state='F3_quality_regression_recovery',next_action='Recover complete approved construction contract; repair the family adaptations against it.',
            automatic_process_evolution_stopped=True,first_three_family_review_ready=False,
            production_expansion_held=True,propagation_allowed=False,
            F3_recovery=dict(path=str(base/'F3-RECOVERY.json'),**file_identity(base/'F3-RECOVERY.json')))
        write(path,value)
    storage=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json'
    value=json.loads(storage.read_bytes());value['latest_carver_progress']=dict(path=str(base/'LIVE_STATUS.json'),**file_identity(base/'LIVE_STATUS.json'))
    write(storage,value)
    (a.out/'VERIFIED.json').write_text(json.dumps(record,indent=2)+'\n')
    print('Approved F3 intact; regression causes and construction-baseline recovery saved. No terrain accepted.')

if __name__=='__main__':dispatch(main)
