"""Record verified preparation support, complete ring exports and preservation."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
TAG='growth_preparation_support_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==444
support,_=passed('carrand_growth_preparation_support_verified_v1');exports,_=passed('carrand_growth_preparation_exports_complete_v1')
s=read(support['result']['control']['path']);x=read(exports['result']['control']['path'])
assert s['counts']['candidate_cells']==1377734 and x['counts']['cells']==4915560 and x['counts']['tiles']==296
metadata,_=passed('carrand_growth_preparation_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v22')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==8180
flat=E+'carrand_data_preservation_v78.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v129.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All52 verified computational components have original24-cell native tile geometry and independently verified96-cell context partitions. All296 missing-ring source tiles/4915560 cells exported in19 bounded jobs, retained and checked. Expanded saddle contact found at172/pass1;195 and217 contacts retained. Existing126 fitting targets remain unchanged. Region121 completed443/600, held before444 pending committed delivery. Expanded source assembly, independent physical equations, saddle carry, whole operands and native preparation remain before additional erosion admission. Terrain joins and hydrology unfinished.'
new['verified_preparation_support_v130']=dict(support=support['result']['control'],exports=exports['result']['control'],export_plan=ref(E+'carrand_growth_preparation_export_plan_v1.json'),metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_growth_preparation_delivery_v1.json',expanded_source_exported=True,source_context_assembled=False,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release the preserved checkpoint before Region121 step444. Assemble the52 expanded source contexts from retained original source buffers and296 missing-ring exports; independently replay physical/source equations and all overlaps. Carry all original saddle effects including region172/pass1,195/passes19–22 and217/pass19. Prove global/whole-stamp/group/nearest/noise operands, then original native preparation and working-grid/resource admission. Keep existing126 fitting targets fixed. Continue current four terminal schedules, ordered whole fitting, joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue78 verifies all8180 prior assets plus preparation support masks, source-ring exports and Region121 states432–443. All original arrays/checkpoints and approved geography retained unchanged. Later immutable job receipts govern runtime progress. This proves local retention/integrity, not independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v130.json',new)
status=('**Current Saral integration:** [Contract v130](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v130.json>) binds verified native preparation support for52 computational components and all296 surrounding source tiles (4,915,560 cells). Existing fitting targets stay fixed. Region121 completed443/600; chain v3 is held before444 pending committed delivery. Expanded-context assembly, original preparation, further erosion, fitting, joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v77]','[integrity catalogue v78]').replace('/carrand_data_preservation_v77.json>) govern continuation','/carrand_data_preservation_v78.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract130/SI-312. Controller21708 / FILETIME134366516296682302 is held before Region121 step444. All52 support partitions and296 source-ring exports pass; catalogue78 passes. Final delivery/local commit precedes release. Assemble and independently verify expanded source contexts, then carry original saddle effects and prove original native preparation. No author question is pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
jobs=['carrand_growth_preparation_support_v1','carrand_growth_preparation_support_verified_v1']+['carrand_growth_preparation_export_%02d_v1'%i for i in range(1,20)]+['carrand_growth_preparation_exports_complete_v1']
receipts=[passed(j)[0] for j in jobs]
note=f'''

## SI-312: original native preparation support and surrounding source exports

The prior turn made concrete numerical progress: contract129 and release432 were committed as decee80febb55878b756e777e3abc6b3f0ece4d8 and14d07faf65698dbdb88061b08279db4e2019c760. Live controller21708 was observed advancing through438,442 and443. A cooperative hold was acknowledged before444 without interrupting the numerical job. An early read of the acknowledgement correctly failed while443 was still running; no setup profile or job was created until the live controller acknowledged. No controller restart or numeric retry occurred.

The52 independently verified post-saddle computation components retain1,377,734 cells. Original GROUP_PX4 and BUFFER_PX24 define their native tiles. The support inspector was adapted by exact reversible source substitutions: use candidate_growth_own/post_saddle_domain, preserve original tile logic, and explicitly register saddle contacts as pending work rather than incorrectly claiming no saddle effects. Independent verification compared component-derived native bounds, unpacked ownership/upland masks and every missing-ring rectangle with dense exact coverage. All52 partitions have no overlap or omission, with the previously saved complete source buffers reused.

The96-cell surrounding context is a starting finite extent, not a claim of sufficient nonlocal preparation. It requires4,915,560 source cells in296 tiles. Expanded support introduces pass1 at region172. Region195 touches19,20,21,22;217 touches19. Their full saddle effects must be carried after source assembly. Whole group/stamp, nearest-donor, global noise/statistics and composed finite operator requirements still need proof. Existing126 fitting target regions/7,098,556 cells remain unchanged; no extra erosion is admitted by this inventory.

All19 serial exports passed using the unchanged export_carrand_preparation_context_v5 source reader. Each retains original datum, distinct water/island identity, bank/valley targets, protected inner banks and floor checks. A separate bounded collection job hashes and opens every payload, checks exact plan geometry,296 unique tile identities, complete19-part coverage, all array shapes/dtypes, finite starts and shore floors. The source set contains{x['counts']['fields']} fields and{x['counts']['payload_bytes']} compressed bytes. Collection is not misrepresented as independent replay of every physical source equation: that and numeric overlap checks remain for assembly.

All{len(jobs)} numerical jobs passed; no numerical failure. Source arrays, support masks, exact profiles, receipts and previous states are preserved. Read-only discovery initially guessed a nonexistent older helper filename; scoped discovery found the actual helpers, with no state mutation. Catalogue78 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all8,180 prior assets and Region121 states432–443. Every original source remains unchanged. Final delivery/local commit precedes exact release444.

Next assemble the expanded contexts and independently verify all source equations and overlaps; apply original saddle fields and prove the remaining nonlocal operands before native preparation and working-grid admission. Existing terminal schedules, complete ordered fitting, receiving-water/land joins, integrated author plates and hydrology remain required. The full goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: computational preparation support and source rings\n\nContract130/SI-312:52 original native tile partitions independently verified;296 missing-ring tiles/4,915,560 cells exported and retained. Expanded pass1 contact at172 explicitly pending. All22 numerical jobs passed. Catalogue78 preserves all prior8,180 assets. Controller21708 held before444 pending final delivery/local commit/release. Expanded source assembly and original preparation follow; resource policyv4 unchanged.\n').encode('utf-8'))
print(json.dumps(dict(contract=130,assets=cat['summary']['asset_count'],exports=x['counts'],next_step=444)))
