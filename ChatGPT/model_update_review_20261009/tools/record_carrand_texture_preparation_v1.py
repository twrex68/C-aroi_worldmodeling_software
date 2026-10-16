"""Record actual native preparation for59 additional regions and retained assets."""
import copy
import datetime
import os
import re
from collections import Counter
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

identity=held('texture_preparation_v1');assert identity['next_task']['region']==121
step=identity['next_task']['step'];assert step==158
names=('carrand_texture_preparation_part_1_v2','carrand_texture_preparation_part_2_v2',
       'carrand_texture_preparation_verified_v2','carrand_texture_preparation_metadata_v1','carrand_bounded_preservation_v7')
receipts={name:passed(name)[0] for name in names};controls={name:r['result']['control'] for name,r in receipts.items()}
docs={name:read(r['path']) for name,r in controls.items()}
proof=docs['carrand_texture_preparation_verified_v2'];assert proof['passed'] and proof['full_driver_prepared'] and len(proof['regions'])==59
assert proof['regional_checks']==5889 and sum(r['owned_cells'] for r in proof['regions'])==28670
schedules=dict(Counter(r['inherited_tile_steps'] for r in proof['regions']));assert schedules=={600:59}
old_batch=read(E+'carrand_remaining_preparation_part_1_v2.work/CARRAND_REMAINING_PREPARATION_PART_1_v2.json')
old_region=read(old_batch['regions'][0]['control']['path'])
for name in names[:2]:
    for row in docs[name]['regions']:
        c=read(row['control']['path'])
        assert c['original_block_sha256']==old_region['original_block_sha256']
        assert c['adapted_source_sha256']==old_region['adapted_source_sha256']
catalogue=docs['carrand_bounded_preservation_v7'];assert catalogue['passed'] and not catalogue['failures']
flat=E+'carrand_data_preservation_v63.json';raw=(ROOT/controls['carrand_bounded_preservation_v7']['path']).read_bytes()
with (ROOT/flat).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v114.json';old=read(old_path);new=copy.deepcopy(old);new['supersedes']=ref(old_path)
new['status']='All63 original small regions retain complete erosion/native returns. All59 additional texture regions now have actual original native driver preparation in two saved halves and independent verification:28670 owned cells across361768 prepared core cells;5889 independent checks. All59 inherit600 growth steps. Working-grid conversion, erosion and native returns remain for these59. Large Region121 completed157/600;14357/600,northern31/300,122/300. Whole fits, terrain integration, hydrology and representative reuse remain.'
new['texture_preparation_v115']=dict(primary=controls[names[0]],secondary=controls[names[1]],verification=controls[names[2]],
    regions=59,owned_cells=28670,prepared_core_cells=361768,independent_checks=5889,
    inherited_steps_per_region=600,verified_native_preparation=True,working_grids_complete=False,additional_regions_eroded=False,
    owned_movable_floor_cells=sum(r['movable_floor_cells'] for r in proof['regions']),
    actual_saddle_context_regions=[180,181,182,184,185],neutral_context_regions=54,
    original_block_sha256=old_region['original_block_sha256'],adapted_source_sha256=old_region['adapted_source_sha256'],
    identical_preparation_statements_to_original63=True,setup_fix=ref(E+'carrand_texture_preparation_setup_fix_v1.json'),
    metadata=controls['carrand_texture_preparation_metadata_v1'],preservation=ref(flat),
    boundary_ack=ref(CHAIN+'ACK_texture_preparation_v1.json'),controller=identity,
    final_delivery_required=E+'carrand_texture_preparation_delivery_v1.json')
new['next_work'][0]='After final delivery/commit release only chainv3 HOLD_texture_preparation_v1, resuming large Region121 at step158. All59 added regions now have verified native preparation. Build and independently verify their inherited working-grid geometry/resampling, saved-state recovery, full600-step erosion and native returns. Preserve original schedules, actual saddle fields, global operands and ownership. Complete the four larger schedules and whole component/follower/texture fits afterward.'
new['next_work'][-1]='Catalogue63 preserves all retained assets including118 new prepared-array containers and Region121 checkpoints145–157. Original data, prior checkpoints, sources and diagnosed failed setup remain. Later live outputs need the next catalogue. Local integrity checking is not an independent backup.'
for key in old:
    if key not in ('supersedes','status','next_work'):assert new[key]==old[key],key
save(P+'carrand_system_contract_v115.json',new)
status=('**Current Saral integration:** [Contract v115](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v115.json>) '
    'retains all 63 original smaller regions with complete erosion and verified native returns. All 59 additional texture regions now have actual native preparation in two saved halves and 5,889 independent checks: '
    '28,670 owned cells across 361,768 prepared core cells. The five actual saddle contexts and all original noise operands are preserved. '
    'All 59 inherit 600 growth steps; working grids, erosion and native returns remain. Region 121 completed step 157; chain v3 waits before step 158 at HOLD_texture_preparation_v1 until its matching release. '
    'Whole fitting, terrain integration and hydrology remain.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;text=p.read_bytes().decode('utf-8')
    text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,text);assert n==1
    if name=='HANDOFF_CARRAND_PILOT.md':
        runtime=('**Runtime follow-up:** Contract v115 / SI-295. Controller 21708, FILETIME 134366516296682302, completed Region121 steps145–157 after recovery. '
            'ACK_texture_preparation_v1 records the next step158 with no numerical job active. Both additional-region preparation halves and independent verification passed. '
            'A setup-only missing-prerequisite rejection was corrected in fresh v2 profiles; no numerical attempt used the rejected setup. Final delivery/commit precedes the matching release.')
        text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:runtime,text);assert n==1
    text=text.replace('[integrity catalogue v62]','[integrity catalogue v63]').replace('/carrand_data_preservation_v62.json>) govern continuation','/carrand_data_preservation_v63.json>) govern continuation')
    p.write_bytes(text.encode('utf-8'))
note=f'''

## SI-295: actual native preparation complete for all59 additional texture regions

The recovered controller ran Region121 steps145–157 successfully and acknowledged a clean serial boundary before158. The four larger schedules remain active and unchanged; no numerical job was interrupted. Contract114/input closure is followed here by actual original driver preparation, not another input inventory. The59 added regions retain28,670 owned cells and361,768 core cells across their separate prepared tiles.

The new context reader consumes the exact verified saved fields, complete hill/contact extensions, independent expanded water coordinates and original full-sheet noise operands. Fifty-four contexts retain neutral saddle fields; Regions180,181,182,184,185 retain the actual original saddle application. It reconstructs the post-saddle domain from original masks and verifies protected/held terrain and unchanged ownership. The native preparation adapter changes only context loading and proof admission. Every one of the118 prepared halves has the same original and adapted preparation-block hashes as the previously completed63-region preparation. The arithmetic, casts, global noise normalization, family predicates, source constraints and inherited model parameters are unchanged.

The first profile-construction call replaced the inherited prerequisite list with only the new complete-input gate. The policy validator rejected it with "Named preceding-stage receipts required" before the profile or numerical job existed. Its dependency file and original builder are retained. Fresh v2 profiles append the new gate while preserving all inherited native-source and geometry receipts; no policy relaxation or numerical recipe change was made. The correction is carrand_texture_preparation_setup_fix_v1.json.

Both serial preparation batches passed on their first numerical attempts. Primary:59 regions,1,027 regional checks,{receipts[names[0]]['seconds']:.3f}s,{docs[names[0]]['output_array_bytes']} saved array bytes. Secondary:59 regions,1,381 checks,{receipts[names[1]]['seconds']:.3f}s,{docs[names[1]]['output_array_bytes']} saved array bytes. The second pass replays all six primary fields exactly before saving its separate auxiliary/saddle/ownership fields. Each bounded worker stayed below315MB reported peak memory and ended with zero active processes.

Fresh-process verification passed5,889 checks in{receipts[names[2]]['seconds']:.3f}s. It reconstructs every post-saddle field from raw arrays plus the original saddle output where applicable, checks all saved array bytes/dtypes/registration, original noise-call predicates, domain/owner identities, fixed water/island/inner-bank controls, preserved saddle releases/crests/spurs and exact primary replay. The new regions have zero owned movable dry-floor cells; the passing floor predicate is not evidence of a nonempty floor sample in this subset. The existing system's other shore proofs remain separately bound.

All59 owned components have the inherited600-step schedule. This is preparation only: their actual working-grid conversion/resampling, checkpoint recovery, complete erosion and native return remain next. No unfinished source height is substituted into a final fit. The four larger schedules, whole-component fits, follower/stamp/texture assembly, receiving-water carving, later terrain stages, integrated visual decisions and hydrology/reuse proofs remain unfinished.

Metadata replay and bounded preservation passed. Catalogue63 retains{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes, including118 new preparation array containers and the13 resumed Region121 checkpoints, with every prior asset and both original inputs unchanged. All arrays, failed setup and source/configuration provenance remain saved. This is local integrity verification, not an independent backup. The six maintained documents retain their existing historical line endings. Final metadata delivery and local commit precede RELEASE_texture_preparation_v1; continuation from158 is then observed. No new geography decision or plate approval is needed for this numerical milestone.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write((
    '\n\n## 16 October: all59 additional native preparations verified\n\n'
    'Contract115/SI-295. Primary and secondary batches plus independent verification pass;59 regions,28,670 owned cells,5,889 independent checks. '
    'Every new region inherits600 growth steps. Working grids/resampling, recovery, erosion and native returns remain. '
    'Controller21708 completed Region121 through157 and is held before158. Final delivery/commit precedes chainv3 RELEASE_texture_preparation_v1. '
    'The setup prerequisite omission is diagnosed and retained; fresh profiles preserve all original gates. Policyv4 and stop-on-fault remain unchanged.\n').encode('utf-8'))
estimate=read(E+'carrand_completion_estimate_20261016_v1.json')
estimate.update(schema='carrand-completion-estimate-v8',supersedes=ref(E+'carrand_completion_estimate_20261016_v1.json'),observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
estimate['larger_progress'][0]['done']=157
estimate['additional_texture_regions'].update(driver_prepared=True,prepared_core_cells=361768,independent_preparation_checks=5889,
    inherited_steps_per_region=600,working_grids_complete=False,erosion_complete=False)
estimate['runtime_note']='Recovered chainv3 completed through Region121157. Held before158 for native-preparation delivery; matching release governs continuation. All59 native preparations passed. Later stages remain un-timed.'
estimate['small_regions']['status']='Original63 small regions retain completed erosion/native returns. Additional59 now have verified native preparation; actual erosion remains.'
estimate['preservation_catalogue']=flat;estimate['current_evidence']=[P+'carrand_system_contract_v115.json',controls[names[2]]['path'],CHAIN+'ACK_texture_preparation_v1.json']
estimate['known_large_steps_seconds_at_recent_rates']=sum((r['target']-r['done'])*r['recent_seconds_per_step'] for r in estimate['larger_progress'])
save(E+'carrand_completion_estimate_20261016_v2.json',estimate)
print(dict(contract=115,audit='SI-295',prepared_regions=59,independent_checks=5889,assets=catalogue['summary']['asset_count'],next_step=158))
