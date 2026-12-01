"""Persist the open rebuild state and exact rulings without accepting terrain."""
import csv,json
from datetime import datetime,timezone
from pathlib import Path
from world_model.safe_io import file_identity
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

def write(path,value):
    temporary=path.with_name(path.name+'.ph115-tmp')
    temporary.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    temporary.replace(path)

def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/ph115')
    registry=a.root/'ChatGPT/world_model/obligations/REGISTRY.json'
    rows=json.loads(registry.read_bytes())['obligations']
    assert len(rows)==441 and rows[-1]['author_verbatim']=='landlab installation is approved'
    with registry.with_suffix('.csv').open(encoding='utf-8',newline='') as f:flat=list(csv.DictReader(f))
    by_id={r['obligation_id']:r for r in flat}
    assert len(flat)==441 and len(by_id)==441
    assert all((j['author_verbatim'] or '')==by_id[j['obligation_id']]['author_verbatim'] for j in rows)
    owners=[]
    for spec in json.loads((base/'CONTROL.json').read_text(encoding='utf-8-sig'))['jobs']:
        path=base/(spec['id']+'_owner.result.json')
        owners.append(dict(id=spec['id'],result=json.loads(path.read_bytes()) if path.exists() else None))
    summary=dict(written_utc=datetime.now(timezone.utc).isoformat(),round='ph115',round_closed=False,
        registry=dict(rows=441,**file_identity(registry)),csv_all_author_quotes_match=True,
        installation=json.loads((base/'dependencies_r1/out/ENVIRONMENT.json').read_bytes()),
        current_work='Structured geologic three-family evolution after rejected plane/combs and corrected coupled-process defects.',
        proofs={name:dict(path=str(base/relative),**file_identity(base/relative)) for name,relative in {
            'installed_kernel':'kernel_r1/out/PROOFS.json','finite_water_and_feed':'regression_r1/out/REGRESSIONS.json',
            'convergence_restart_bank_feed':'steps_r4/out/STEP-PROOF.json','double_precision_routing':'routing_r2/out/ROUTING-PROOF.json'}.items()},
        baseline_three_families=dict(path=str(base/'physical_r2/out/FAMILIES.json'),**file_identity(base/'physical_r2/out/FAMILIES.json')),
        internal_visual_failure='F:/LP-terrain/ChatGPT/world_model/evidence/pv116/view_r1/out/LIVE-COMPARISON.png',
        source_contract=str(a.root/'ChatGPT/world_model/evidence/ph115/MODEL_CONTRACT.md'),
        owners=owners,remaining_author_terrain_decisions=[],first_three_family_review_ready=False,
        new_terrain_accepted=False,production_expansion_held=True,propagation_allowed=False,
        whole_lp_complete=False,attempt27_released=False,final_sea_polygons_released=False)
    write(base/'LIVE_STATUS.json',summary)
    continuation=base/'CONTINUE.md'
    continuation.write_text('# Continue the physical terrain rebuild\n\nThe author approved Landlab installation. Landlab 2.11.0 is installed in dependencies_r1/out/environment; the base environment is unchanged. The scientific rebuild instruction and installation approval are exact registry rows 440 and 441. All prior terrain and cargo rulings survive.\n\nRead LIVE_STATUS.json and the source MODEL_CONTRACT.md plus DIAGNOSIS_PROCESS_R1_R2.md. Corrected solids/water/cover, full-step convergence, bit-exact restart and faster double-precision accumulation witnesses are retained. The featureless plane family remains an internally failed comparison, never a production input. The structured geologic run is geology_r1; inspect its owner result and all family checkpoints before continuation. Do not launch a second ph115 owner while it is active. Continue actual terrain development until canyon/mesa, sharp alpine and hill/plain meet the approved F3/Boulder standard, then obtain the required three-family review before expansion. Another diagnostic export does not finish the task.\n\nKeep 50 m native terrain, existing source-use limits, authored geography, water stages, original raised cores/ridges, organic courses and cargo passage. No real LP cells have been dispatched here. Attempt 27 and final sea polygons remain held. No new terrain question is identified.\n',encoding='utf-8')
    pointer=Path('F:/LP-terrain/restart/reference-work/CURRENT.json')
    before=pointer.read_bytes();(a.out/'CURRENT-BEFORE.json').write_bytes(before);current=json.loads(before)
    current.update(registry_sha256=file_identity(registry)['sha256'],round='ph115',continuation=str(continuation),
        work_state='science_grounded_geologic_three_family_rebuild_in_progress',
        latest_carver_progress=dict(path=str(base/'LIVE_STATUS.json'),**file_identity(base/'LIVE_STATUS.json')),
        first_three_family_review_ready=False,production_expansion_held=True,propagation_allowed=False,
        latest_candidate_propagation_allowed=False,production_candidate_use_allowed=False,no_new_accepted_terrain=True,
        remaining_author_terrain_decisions=[])
    write(pointer,current)
    storage=a.root/'ChatGPT/world_model/evidence/PRODUCTION_STORAGE.json'
    before=storage.read_bytes();(a.out/'PRODUCTION-STORAGE-BEFORE.json').write_bytes(before);value=json.loads(before)
    value.update(registry_sha256=file_identity(registry)['sha256'],carver_continuation=str(continuation),
        latest_carver_progress=dict(path=str(base/'LIVE_STATUS.json'),**file_identity(base/'LIVE_STATUS.json')),
        production_expansion_held=True,whole_lp_complete=False)
    write(storage,value)
    print('441 exact ruling quotes verified; active physical rebuild and quality holds persisted.')

if __name__=='__main__':dispatch(main)
