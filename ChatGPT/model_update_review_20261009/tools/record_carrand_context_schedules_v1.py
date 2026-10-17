"""Publish all51 completed rows-up context schedules and verified native returns."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='context_schedules_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==506
metadata,_=passed('carrand_context_schedules_metadata_v1');pr,_=passed('carrand_bounded_preservation_v34')
cat=read(pr['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==11197
proof,proofr=passed('carrand_context_native_returns_verified_v1');p=read(proof['result']['control']['path'])
candidate,cr=passed('carrand_context_native_returns_v1');c=read(candidate['result']['control']['path'])
assert p['raw_native_returns_verified'] and p['inputs']['candidate']==candidate['result']['control'] and len(c['regions'])==51
assert p['native_owned_cells']==c['native_owned_cells']==330219 and p['repair_cells']==7
controls={};seconds=0.;checks=0
for row in c['regions']:
    region=row['initial_region'];stem=('carrand_local_region_%03d_full_v1' if region in (165,213) else 'carrand_context_region_%03d_full_v1')%region
    r,rr=passed(stem);g=read(r['result']['control']['path']);assert g['raw_growth_complete'] and g['completed_steps']==g['inherited_total_steps']
    controls[stem]=r['result']['control'];seconds+=r['seconds'];checks+=len(g['checks'])
flat=E+'carrand_data_preservation_v90.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old=P+'carrand_system_contract_v141.json';new=copy.deepcopy(read(old));new['supersedes']=ref(old)
new['status']='All51 rows-up surrounding contexts completed inherited erosion and independently verified raw native returns. Native195 remains unstarted. Main Region121 completed505/600. Principal schedules, whole fitting, joins and hydrology remain incomplete.'
new['context_schedules_v142']=dict(growth_controls=controls,returns=candidate['result']['control'],verification=proof['result']['control'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,
    boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_context_schedules_delivery_v1.json',rows_up_contexts_complete=51,native195_growth_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After preserved delivery resume unchanged Region121 at506. Run native195 on its native geometry without interpolation or Gaussian return; prove recovery and terminal return. Finish principal large schedules and whole-source/whole-fitting assembly with the51 verified context returns. Complete receiving-water and land joins, integrated author plates and hydrology.'
new['next_work'][-1]='Catalogue90 retains all11197 prior assets,49 newly completed context schedules,51 raw native return payloads and independent verification, plus Region121 steps504–505. All failed and superseded evidence remains retained.'
save(P+'carrand_system_contract_v142.json',new)
status='**Current Saral integration:** [Contract v142](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v142.json>) binds all51 completed rows-up contexts and independently verified native returns. Region121 completed505/600; chain v3 is held before506 pending committed delivery. Native195, principal schedules, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v89]','[integrity catalogue v90]').replace('/carrand_data_preservation_v89.json>) govern continuation','/carrand_data_preservation_v90.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:'**Runtime follow-up:** Contract142/SI-324. Controller21708 / FILETIME134366516296682302 is held before Region121 step506. All51 rows-up context schedules and raw native returns pass. Native195 remains unstarted. Catalogue90 passes. Final delivery/local commit precedes release. Whole fitting, joins and hydrology remain.',data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-324: all51 rows-up context schedules and raw native returns

Contract141 commits cc222f0bc5f03f6898cefc17570312526481ed72 and590d6d43d157cf73cec4e8519475e40e71739d29 preserved localized schedules and exact replay. Main controller21708 completed steps504–505 before acknowledging context_schedules_v1 at506. The hold helper's reason retains old59-context boilerplate; this work is the exact49 remaining rows-up contexts, not59 new regions. Native195 remains a separate native-grid job.

Region125 first completed300 steps with all109 shore constraints. The remaining48 ran serially, largest first, using unchanged verified inputs, inherited300/600-step schedules, original engine arithmetic and50-step checkpoints. All51 rows-up contexts now have complete schedules, including previously proven165/213. Their full-run controls record{checks} checks and{seconds:.3f}s combined runtime; this includes the two prior independent full runs, not an estimate of total historical compute.

Native-return production retains three separate float32 arrays per region: filtered/localized native return, fixed-control restoration, and ownership-only assembly. The seven registered repairs retain native-start plus filtered evolution; all other return cells follow the original filter. Independent verification reads the source arrays directly and reconstructs Gaussian/linear arithmetic and localized increments without calling the producer or return helper. Every native value, ownership index, floor support, fixed water/island/bank value and unowned buffer is compared. All51 returns pass,{len(p['checks'])} independent checks,330219 uniquely owned native cells. These are raw pre-fit surfaces, not final adopted terrain.

Catalogue90 retains{cat['summary']['asset_count']} assets/{cat['summary']['bytes']}bytes, including all11197 prior assets. All source arrays, checkpoints and failed/superseded variants remain. Delivery/commit precede exact release506. Native195, the four principal large-region terminal schedules/returns, whole fitting and joins, author review plates, catchments and hydrology remain. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Complete rows-up context schedules and native returns\n\nContract142/SI-324:51 contexts complete and independently returned;330219 native owned cells. Native195 and principal large schedules remain. Catalogue90 retains all11197 prior assets. Main controller held before506 pending delivery/commit/release. Policyv4 unchanged.\n')
print(dict(contract=142,assets=cat['summary']['asset_count'],next_step=506))
