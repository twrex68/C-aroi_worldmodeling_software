"""Preserve native195 inputs and localized full-grid growth/recovery proofs."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='growth_native195_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==497
metadata,_=passed('carrand_native_growth_metadata_v1');pr,_=passed('carrand_bounded_preservation_v32');cat=read(pr['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==10236
flat=E+'carrand_data_preservation_v88.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
stems=['carrand_native195_inputs_v1','carrand_native195_inputs_verified_v1','carrand_native195_trunk_verified_v1','carrand_local_region_165_growth_v2','carrand_local_region_165_recovery_v2','carrand_local_region_213_growth_v2','carrand_local_region_213_recovery_v2']
controls={};seconds=0.;checks=0
for stem in stems:
    r,_=passed(stem);controls[stem]=r['result']['control'];seconds+=r['seconds'];checks+=len(read(r['result']['control']['path'])['checks'])
oldpath=P+'carrand_system_contract_v139.json';new=copy.deepcopy(read(oldpath));new['supersedes']=ref(oldpath)
new['status']='All52 additional contexts now have verified working inputs:51 rows-up and native195. Localized shoreline return survived one real full-grid erosion step and exact fresh-process recovery in both affected regions165/213. Remaining schedules, terminal return integration, whole fitting, joins and hydrology unfinished. Region121 completed496/600.'
new['native_and_local_growth_v140']=dict(controls=controls,metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_native_growth_delivery_v1.json',native195_inputs_verified=True,localized_real_step_and_recovery_verified=True,localized_full_schedule_complete=False,native195_growth_started=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After preserved delivery release unchanged Region121 at497. Continue from immutable localized region165 step1/600 and213 step1/300; add segmented/full-schedule and terminal-return consumers carrying exact localized algorithm signatures. Prove full-size resumed vs uninterrupted evolution before queueing the remaining contexts. Native195 needs its native-grid growth/recovery/return adapter with original engine float32 delivery and no filtering. Finish52 context schedules, remaining126-target schedules, whole fits, joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue88 retains all10236 prior assets, native195 inputs, localized actual-step journals and exact recovery evidence, and Region121 states493–496. The rejected prerequisite setup and every previous failed/candidate record remain preserved.'
save(P+'carrand_system_contract_v140.json',new)
status='**Current Saral integration:** [Contract v140](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v140.json>) binds all52 additional working-input sets and real-step/recovery proofs for the localized shoreline return in165/213. Region121 completed496/600; chain v3 is held before497 pending committed delivery. Remaining erosion schedules, terminal returns, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8');data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v87]','[integrity catalogue v88]').replace('/carrand_data_preservation_v87.json>) govern continuation','/carrand_data_preservation_v88.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract140/SI-322. Controller21708 / FILETIME134366516296682302 is held before Region121 step497. Native195 inputs verified; localized165 completed1/600 and213 completed1/300 with exact fresh-process recovery. Catalogue88 passes. Final delivery/local commit precedes release. Remaining context schedules/returns and whole terrain remain; no author question.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-322: native195 inputs and localized erosion/recovery

Contract139 milestone1162081a26aefc5541f28775aacb2a7dbce04e0b and release096905730269ddae9c884b9b5fc361de041c3abf progressed. Live controller21708 completed496 before acknowledging growth_native195_v1 at497. Serial numerical work followed that hold.

Region195 retains the native branch:5,071,206 cells,1,047,515 owned, no movable floor constraints. Saved original native float32 start, ownership, outlets, inner-bank controls and all four native K/D/U/acc arrays. Independent verification replays the original upland scale/outlet statements and native _grow argument AST, including float32 multiplication before float64 casting for D/acc. Native metrics reproduce the earlier independent whole-grid fingerprints. No row/column interpolation or Gaussian return is introduced.

One optional-input concern was investigated: the builder used the wet mask for the trunk argument, whereas the original optional canyon-trunk field must be followed. The additional proof binds actual prefix controls and all layer payloads: canyon_trunk initializes false, no constants/aliases override it, all available layer trunk arrays are false, and LP has no --canyons recipe. Replaying native outlets with no optional trunk gives the exact saved array; the wet-mask addition was redundant. No array repair was required. These statements concern inherited source bookkeeping, not removal or redrawing of the authored Saral river.

Localized growth setup v1 was rejected by validate_policy before a numerical launch because required named native_source/driver_preparation/resampling/checkpoint gates were absent. Its dependency record and source remain retained. Fresh setup v2 supplies real passed source/native-preparation/resampling/checkpoint receipts under those exact names. No policy bypass or retry of a numerical job occurred.

Actual first-step worker v4 retains original erosion and state-adapter code, adding the previously verified localized native return at its seven registered cells. Signature binds working-input control, driver, engine, state/floor implementation and localized return source. Region165 advanced its entire370,140-cell model to step1/600; region213 advanced44,454 cells to step1/300. Internal floor enforcement, unchanged held cells/banks, finite float64 checkpoints and sediment/diffusion ledgers pass. Minimum returned shore margins are0.0201416015625m (165) and1.46038818359375m (213). Both exact immutable journals are retained.

Fresh-process recovery v4 reached the actual next erosion-call boundary for each full grid, checking every recovered cell, history/pits, geometry, parameters, uplift, area threshold, floor, ownership, outlets, routing, time step and signature. Original journals remain unchanged. It recomputes the localized return and all native shore constraints pass again. This is exact next-call recovery, not a second erosion step or an uninterrupted-versus-resumed full-size continuation comparison. Those checks, remaining schedules and terminal-return integration remain next.

All seven numerical jobs pass with{checks} checks, total{seconds:.3f}seconds. Catalogue88 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']}bytes including all10236 prior assets, new native arrays, both journals, and Region121 states493–496. Local delivery/commit precedes release497. All52 extra computation contexts have verified working inputs, but only the two localized pilots have begun erosion. Native195 growth and all context terminal schedules remain. Existing126 fitting targets are unchanged. Whole fitting, receiving-water and land joins, author plates, catchments and hydrology remain required. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Native195 inputs and localized real erosion/recovery\n\nContract140/SI-322. Native195 working inputs pass;165 and213 each complete one full-model step and exact recovery. Remaining schedules/returns unfinished. Catalogue88 preserves all10236 prior assets. Held before497 pending delivery/commit/release. Policyv4 unchanged.\n')
print(dict(contract=140,assets=cat['summary']['asset_count'],next_step=497))
