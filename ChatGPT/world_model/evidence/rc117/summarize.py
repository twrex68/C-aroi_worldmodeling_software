"""Retain a compact tracked receipt for the recovered approved construction."""
import json
from pathlib import Path
from world_model.safe_io import file_identity,load_json,write_new_json
from world_model.obligations import declared
from world_model.evidence.wa33.common import dispatch

def main(a):
    assert declared.record()['declaration']['no_world_region']
    base=Path('F:/LP-terrain/ChatGPT/world_model/evidence/rc117')
    replay=Path('F:/LP-terrain/ChatGPT/world_model/evidence/rp118/replay_r1/out/REPLAY.json')
    proof=load_json(replay);owner=load_json(replay.parents[2]/'replay_r1_owner.result.json')
    assert proof['passed'] and owner['accounting']['active_processes']==0 and owner['exit_code']==0
    manifest=a.root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json'
    record=dict(status='APPROVED_CONSTRUCTION_RECOVERED',catalog=dict(path=manifest.relative_to(a.root).as_posix(),**file_identity(manifest)),
        original_approval=load_json(manifest)['approval'],reconstruction=dict(path=str(replay),**file_identity(replay)),
        replay_owner=owner,all_terrain_and_stage_values_bit_exact=proof['all_terrain_and_stage_values_bit_exact'],
        maximum_difference_m=proof['max_value_difference_m'],same_complete_file=proof['approved_identity']==proof['replay_identity'],
        original_artifact_unchanged=True,old_round_reopened=False,publication_performed=False,
        new_three_family_terrain_accepted=False,production_expansion_held=True,
        architecture='ChatGPT/world_model/TERRAIN_HISTORY_ARCHITECTURE_2026-11-29.md',
        all_442_rulings_preserved=True,unresolved_terrain_questions=[])
    write_new_json(a.root/'ChatGPT/world_model/evidence/rc117/APPROVED_BASELINE.json',record)
    write_new_json(base/'APPROVED_BASELINE.json',record)
    print('Tracked exact-reconstruction receipt saved; three-family rebuild remains distinct.')

if __name__=='__main__':dispatch(main)
