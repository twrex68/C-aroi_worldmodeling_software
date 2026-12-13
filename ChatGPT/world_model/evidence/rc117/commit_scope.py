"""Prepare the explicit source/authority preservation commit, leaving other work alone."""
import hashlib,json,subprocess
from world_model.obligations import declared,epoch
from world_model.safe_io import file_identity,load_json,resolve_asset,write_new_json
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    staged=subprocess.check_output(['git','diff','--cached','--name-only'],cwd=a.root)
    assert not staged.strip(),'Existing staged work must be preserved separately'
    previous=json.loads(subprocess.check_output(['git','show','HEAD:ChatGPT/world_model/obligations/REGISTRY.json'],cwd=a.root))
    current=load_json(a.root/'ChatGPT/world_model/obligations/REGISTRY.json')
    assert current['obligations'][:len(previous['obligations'])]==previous['obligations']
    names={
        'AGENTS.md','ChatGPT/world_model/approved_construction.py',
        'ChatGPT/world_model/approved_constructions/README.md','ChatGPT/world_model/approved_constructions/lp_f3_v5.json',
        'ChatGPT/world_model/terrain_quality.py','ChatGPT/world_model/tests/test_terrain_quality.py',
        'ChatGPT/world_model/tests/test_approved_construction.py','ChatGPT/world_model/lp_production_store.py',
        'ChatGPT/world_model/profiles/worlds/cearoi/rejected_terrain_v1.json','ChatGPT/world_model/profiles/INDEX.json',
        'ChatGPT/world_model/production_readiness.py','ChatGPT/world_model/tests/test_production_readiness.py',
        'ChatGPT/world_model/profiles/worlds/cearoi/policy_v1.json',
        'ChatGPT/world_model/DISTRICT_REFERENCE_GOALS_2026-11-12.md',
        'ChatGPT/world_model/obligations/epoch.py','ChatGPT/world_model/tests/test_registry_epoch.py',
        'ChatGPT/world_model/obligations/REGISTRY.json','ChatGPT/world_model/obligations/REGISTRY.csv',
        'ChatGPT/world_model/TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md',
        'ChatGPT/world_model/LP_DISTRICT_CARVER_ARCHITECTURE_2026-11-20.md',
        'ChatGPT/world_model/evidence/rc117/APPROVED_BASELINE.json',
        'ChatGPT/world_model/evidence/rc117/SOURCE_NOTES.md',
        'ChatGPT/world_model/evidence/ph115/READING_FLUVIAL.md',
        'ChatGPT/world_model/evidence/ph115/READING_TECTONIC_GLACIAL.md',
        'ChatGPT/world_model/evidence/ph115/DIAGNOSIS_PROCESS_R1_R2.md'}
    for name in ('record.py','capture.py','complete.py','replay.py','summarize.py','check.py','commit_scope.py'):
        names.add('ChatGPT/world_model/evidence/rc117/'+name)
    records=['CARVER_READINESS_REGISTRY_APPEND_2026-11-29.json','RECOVERY_REGISTRY_APPEND_CHAIN_2026-11-29.json',
        'COUPLED_REGISTRY_APPEND_2026-11-29.json','BOULDER_REGISTRY_APPEND_2026-11-29.json',
        'ACTUAL_TERRAIN_REGISTRY_APPEND_2026-11-29.json','PROCESS_FORMATION_REGISTRY_APPEND_2026-11-29.json',
        'LANDLAB_INSTALL_REGISTRY_APPEND_2026-11-29.json','F3_RECOVERY_ARCHITECTURE_REGISTRY_APPEND_2026-11-29.json']
    names.update('ChatGPT/world_model/obligations/records/'+name for name in records)
    names.update(row['source_file'] for row in current['obligations'][len(previous['obligations']):])
    assert epoch.bridge()['current_registry_sha256']==file_identity(a.root/'ChatGPT/world_model/obligations/REGISTRY.json')['sha256']
    paths=sorted(names)
    identities={name:file_identity(resolve_asset(a.root,name)) for name in paths}
    (a.out/'PATHSPEC.nul').write_bytes(b'\0'.join(p.encode() for p in paths)+b'\0')
    (a.out/'PATHS.txt').write_text('\n'.join(paths)+'\n')
    write_new_json(a.out/'SCOPE.json',dict(paths=identities,prior_committed_rulings=len(previous['obligations']),
        current_rulings=len(current['obligations']),all_prior_committed_rows_preserved=True,
        unrelated_work_excluded=True,failed_prototype_code_excluded=True))
    print('Prepared explicit commit scope:',len(paths),'files; prior committed ruling rows unchanged.')

if __name__=='__main__':dispatch(main)
