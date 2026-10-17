"""Bind complete localized erosion schedules and their independent replay proofs."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='local_schedules_v1';state=held(tag)
assert state['next_task']['region']==121 and state['next_task']['step']==504
metadata,_=passed('carrand_local_schedules_metadata_v1')
pr,_=passed('carrand_bounded_preservation_v33');cat=read(pr['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==10247
controls={};seconds=0.;checks=0
for region,total in ((165,600),(213,300)):
    targets=list(range(26,total,25))+[total]
    stems=['carrand_local_region_%03d_segment_%03d_v1'%(region,t) for t in targets]
    stems+=['carrand_local_region_%03d_full_v1'%region,'carrand_local_region_%03d_equivalence_v1'%region]
    for stem in stems:
        r,_=passed(stem);c=read(r['result']['control']['path']);controls[stem]=r['result']['control']
        seconds+=r['seconds'];checks+=len(c['checks'])
    assert c['exact_whole_schedule_equivalence'] and c['maximum_float64_difference_m']==0
flat=E+'carrand_data_preservation_v89.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old=P+'carrand_system_contract_v140.json';new=copy.deepcopy(read(old));new['supersedes']=ref(old)
new['status']='Localized floor-bearing regions165 and213 completed their600/300-step schedules with exact uninterrupted replay. Every one-step checkpoint retained. Main Region121 completed503/600. Remaining contexts, terminal returns, whole fitting, joins and hydrology unfinished.'
new['localized_full_schedules_v141']=dict(controls=controls,metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_local_schedules_delivery_v1.json',localized_full_schedule_complete=True,exact_uninterrupted_equivalence=True,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After preserved delivery release unchanged Region121 at504. Integrate terminal native returns carrying the localized repair. Complete remaining50 context schedules, including native195 with native geometry and no resampling/filter. Complete remaining principal schedules, whole fits, receiving-water/land joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue89 retains all10247 prior assets plus full localized one-step journals, independent uninterrupted outputs, replay proofs and Region121 states497–503. Earlier failed and superseded records remain preserved.'
save(P+'carrand_system_contract_v141.json',new)
status='**Current Saral integration:** [Contract v141](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v141.json>) binds complete localized165/213 erosion schedules and exact uninterrupted replay. Region121 completed503/600; chain v3 is held before504 pending committed delivery. Remaining erosion schedules, terminal returns, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v88]','[integrity catalogue v89]').replace('/carrand_data_preservation_v88.json>) govern continuation','/carrand_data_preservation_v89.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        data,n=re.subn(r'(?m)^\*\*Verified schedule progress:\*\*[^\r\n]*',lambda _:'**Verified schedule progress:** Both localized full schedules and independent uninterrupted replay now pass. Contract141 supersedes the earlier in-flight progress report. Final delivery and exact controller release remain governed by the runtime paragraph.',data);assert n==1
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:'**Runtime follow-up:** Contract141/SI-323. Controller21708 / FILETIME134366516296682302 is held before Region121 step504. Localized165 completed600/600 and213 completed300/300, each with exact independent uninterrupted replay. Catalogue89 passes. Final delivery/local commit precedes release. Remaining contexts, terminal returns, whole fitting and hydrology remain.',data);assert n==1
        data,n=re.subn(r'(?m)^\*\*In-flight follow-up after Contract 140:\*\*[^\r\n]*',lambda _:'**Completed follow-up after Contract 140:** The serial localized schedules and independent replay checks are complete and bound by Contract141. The earlier continuation issue paragraph records their implementation history; its suggested follow-up runs are now completed. Current runtime status above governs release.',data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-323: complete localized floor-bearing schedules and exact replay

Controller21708 completed Region121 step503 and acknowledged local_schedules_v1 before504. No side numerical work overlapped the main controller. Prelaunch inspection found the proposed25-step segment wrapper still had a two-entry checkpoint container. It was never used numerically. Fresh segmented storev3 and workerv5 retain parent-plus-all-new commits, preserving the original one-step numerical signature, exact parent state, histories, pit baseline and byte reservations. A staging substitution typo affecting the helper default was corrected before any profile binding or numerical launch. Original sources and earlier candidate wrappers remain retained.

Region165 completed600 steps over370140 working cells and Region213 completed300 over44454. Every new step was saved and checked for finite state, held-cell identity, internal floor constraints and native shoreline floors. Independent full-schedule runs use the same initial arrays, geometry, coefficients, engine and localized return, with one uninterrupted erosion call. The verifier traverses every segmented parent and hashes retained checkpoints. Complete float64 terrain, original pits, crest history, stopped/done state and every numerical ledger field match exactly; only elapsed seconds are excluded. Both maximum differences are0m. This proves these two floor-bearing schedules; it does not prove all other contexts or hydrology.

All{len(controls)} numerical jobs pass,{checks} recorded checks,{seconds:.3f}s combined bounded runtime. Catalogue89 verifies{cat['summary']['asset_count']} retained assets/{cat['summary']['bytes']}bytes, including all10247 prior assets and Region121 states497–503. No arrays deleted or replaced. Remaining50 additional contexts, principal large schedules, final native returns, whole fitting, joins, integrated review plates and hydrology remain. Final delivery and local commit precede exact release504. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Localized full schedules and replay\n\nContract141/SI-323:165 at600/600 and213 at300/300, exact independent uninterrupted replay. Catalogue89 preserves all10247 prior assets. Main controller held before504 pending final delivery/commit/release. Policyv4 unchanged.\n')
print(dict(contract=141,assets=cat['summary']['asset_count'],next_step=504))
