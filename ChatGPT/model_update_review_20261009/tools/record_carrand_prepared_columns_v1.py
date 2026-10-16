"""Record verified prepared height columns and preserve the full milestone."""
import copy
import datetime
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

identity=held('prepared_height_columns_v1')
assert identity['next_task']['region']==121 and identity['next_task']['step']==267
candidate,cr=passed('carrand_prepared_height_columns_v1')
verified,vr=passed('carrand_prepared_height_columns_v1_verified')
c=read(candidate['result']['control']['path']);v=read(verified['result']['control']['path'])
assert c['passed'] and c['prepared_height_columns_complete'] and c['owned_cells']==7098556
assert v['passed'] and v['prepared_height_columns_verified'] and all(v['checks'].values())
assert v['inputs']['candidate']==candidate['result']['control'] and v['payload']==c['payload']
assert len(v['regions'])==126 and all(r['passed'] for r in v['regions'])
assert c['fit_reference_present_cells']==7098556 and not c['absent_fit_reference_regions']
metadata,mr=passed('carrand_prepared_columns_metadata_v1')
preservation,pr=passed('carrand_bounded_preservation_v10')
catalogue=read(preservation['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7030
flat=E+'carrand_data_preservation_v66.json'
with (ROOT/flat).open('xb') as stream:
    stream.write((ROOT/preservation['result']['control']['path']).read_bytes());stream.flush();os.fsync(stream.fileno())
fix=E+'carrand_prepared_column_schema_fix_v1.json'
save(fix,dict(passed=True,diagnostic=ref(E+'carrand_prepared_column_schema_diagnostic_v1.json'),
    corrected_planner=ref(T+'plan_carrand_prepared_columns_v1.py'),
    original_independent_verifier=ref(T+'verify_carrand_native_preparation_v1.py'),
    fresh_full_column_verification=verified['result']['control'],
    finding='The first planner required every historical producer passed flag. Northern primary retains its known wrong-stage ceilings_above_start failure, while the independently verified adoption records an exact fresh replay of all six arrays.',
    resolution='Require that sole recorded failure, all original adoption checks, the exact six-array secondary replay and unchanged payload identity. No general failed-input bypass or array alteration.',
    terrain_inputs_changed=False))
old_path=P+'carrand_system_contract_v117.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='Exact prepared start, ceiling and fitting-reference columns are preserved and independently verified for all126 regions /7,098,556 owned native cells. All122 smaller raw surfaces remain complete; four larger schedules continue. Region121 completed266/600 and chainv3 is held before267 pending committed delivery. No whole-fitting, integrated terrain or hydrology completion is claimed.'
new['prepared_height_columns_v118']=dict(candidate=candidate['result']['control'],verification=verified['result']['control'],
    candidate_receipt=cr,verification_receipt=vr,payload=c['payload'],plan=ref(E+'carrand_prepared_height_columns_plan_v1.json'),
    schema_resolution=ref(fix),source_sequence_plan=ref(E+'carrand_whole_fit_source_plan_v1.json'),
    source_sequence_structural_check=ref(E+'carrand_postgrowth_packet_verified_v1.json'),
    owned_cells=7098556,regions=126,all_fit_references_present=True,
    original55_group_cells_matched=5300166,original_follower_cells_matched=556183,
    numeric_checks=len(v['checks']),regional_full_comparisons=126,
    metadata=metadata['result']['control'],preservation=ref(flat),
    boundary_ack=ref(CHAIN+'ACK_prepared_height_columns_v1.json'),controller=identity,
    final_delivery_required=E+'carrand_prepared_columns_delivery_v1.json',whole_fits_complete=False,
    unowned_context_assembled=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final metadata delivery and local commit, release HOLD_prepared_height_columns_v1 and resume Region121 at267. Finish four original large erosion schedules and independently verified terminal native returns, then complete ownership assembly. Use the verified prepared height columns when assembling actual complete fitting state; preserve original component/coordinate context and qualify the original postgrowth scope adapter numerically before whole fits, downstream terrain integration and hydrology.'
new['next_work'][-1]='Catalogue66 verifies all earlier7,030 assets, the complete prepared-height container and Region121 states211–266. Failed planner source and exact schema-resolution evidence are retained. Later live outputs enter the next catalogue. Keep all approved lake, river, shore, Falls and island decisions unchanged; integrity verification is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v118.json',new)
status=('**Current Saral integration:** [Contract v118](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v118.json>) '
    'preserves and independently verifies the exact prepared height columns for all 126 regions / 7,098,556 owned cells, including exact agreement with all prior core and follower operands. '
    'All 122 smaller raw surfaces remain complete; four larger schedules remain. Region 121 completed 266/600 and chain v3 is held before 267 pending committed delivery. Whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v65]','[integrity catalogue v66]').replace('/carrand_data_preservation_v65.json>) govern continuation','/carrand_data_preservation_v66.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract118/SI-300. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 267. '
            'The 126-region prepared-height export and fresh full-cell verifier pass. Catalogue66 preserves every earlier asset and new checkpoint. '
            'Final delivery/local commit precedes RELEASE_prepared_height_columns_v1. Actual raw growth, unowned fitting context, numerical adapter qualification and final fits remain required.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-300: complete owned prepared-height columns exported and independently verified

The previous goal turn committed the original fitting source packet and structural comparison as 6f2c1dc9be3388ad53f13117f6f67af086d84ebd; that was progress. This turn revalidated the same live controller, which completed Region 121 through266/600. HOLD_prepared_height_columns_v1 was acknowledged before267. An initial read occurred before the acknowledgement file existed; it did not authorize a job, interrupt erosion or trigger a restart. The subsequent PID/creation-time and process inventory confirmed the acknowledged quiescent boundary before either numerical job.

Every original prepared owner is now represented once in a sorted native-index vector:126 regions and7,098,556 cells. The preserved columns are prepared start (original float32), prepared ceiling (original float64) and fitting reference (stored losslessly in float64 with original float32 source dtype recoverable), plus native index, original region identity and explicit fitting-reference presence. All126 actual sources contain zs_fit, so all7,098,556 presence flags are true and there are no absent references. The producer nevertheless handles absence explicitly as NaN plus a false availability flag, never as a fabricated terrain value or a global branch decision.

The independently executed verifier reconstructs every original ownership mask, gathers every saved value back from the complete sorted vector, checks region identity, verifies no missing/extra/duplicate or protected ownership, and compares height bytes at original and promoted dtypes. Ten aggregate checks and126 complete regional comparisons pass. It also bridges the result directly to every previously saved field of all55 core fitting groups /5,300,166 cells and all556,183 follower cells; the three height columns agree bit-for-bit after the documented lossless dtype promotion. Source arrays, raw growth and authored controls were not changed. The retained compressed payload is {c['payload']['bytes']} bytes.

The initial metadata planner wrongly required every historical primary producer's passed flag. The northern primary deliberately retains the earlier ceilings_above_start diagnostic failure: the original preparation adoption proved that this was a wrong-stage gate and that all six primary arrays replay exactly in a fresh secondary run. The new planner now requires that exact sole failure, the existing independently verified adoption and its six-array replay, and unchanged payload identities; other failed cases remain rejected. The failed planner source/hash and observed assertion are retained in evidence/carrand_prepared_column_schema_diagnostic_v1.json, with the exact resolution in evidence/carrand_prepared_column_schema_fix_v1.json. This is a metadata-admission correction to honor existing evidence, not a new terrain failure or a weakened physical threshold.

The export took {candidate['seconds']:.3f} seconds and the independent verifier {verified['seconds']:.3f} seconds; both stayed within policyv4 and ended with zero active processes. A separate bounded metadata audit passed. Catalogue66 verifies {catalogue['summary']['asset_count']} assets / {catalogue['summary']['bytes']} bytes, including all7,030 prior assets, the new complete prepared-height container and Region121 checkpoint states211–266. No earlier asset is dropped or rewritten. Final delivery/local commit must precede the matching release at267.

This milestone preserves actual inputs for later fitting. It does not assemble unowned/held context, the remaining masks and pass records, execute whole fits, or complete any additional raw-growth region. Finish the four terminal schedules and native returns, complete raw ownership assembly, assemble and verify complete original fitting state, prove the staged scope adapter numerically, then apply the original fitting sequence and downstream physical terrain stages. Integrated review, catchments, compatible forcing and connected hydrology remain unfinished. The goal stays active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as stream:stream.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as stream:
    stream.write(('\n\n## 16 October: complete prepared-height input columns\n\nContract118/SI-300. All126 regions /7,098,556 owned cells exported and independently compared against original inputs and prior core/follower operands. Catalogue66 passes. Controller21708 is held before267; final delivery and local commit precede RELEASE_prepared_height_columns_v1. No additional raw region, fit, integrated terrain or hydrology completion is claimed.\n').encode('utf-8'))
print(json.dumps(dict(contract=118,audit='SI-300',assets=catalogue['summary']['asset_count'],
    owned_cells=c['owned_cells'],compressed_bytes=c['payload']['bytes'],next_step=267)))
