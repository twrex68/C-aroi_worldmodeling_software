"""Record completed original native preparation and remaining production work."""
import copy,json,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='growth_preparation_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==486
sr=ref(E+'carrand_growth_native_summary_v1.json');s=read(sr['path']);assert s['passed'] and s['regions']==52 and s['full_native_preparation_verified']
metadata,_=passed('carrand_growth_native_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v29');cat=read(preserved['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==9693
flat=E+'carrand_data_preservation_v85.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v136.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='Original native preparation verified for all52 additional computation contexts, with exact primary replay and both ownership masks retained. Working grids and context erosion remain pending. Region121 completed485/600, held before486 pending delivery. Existing fitting targets unchanged; whole fitting, joins and hydrology unfinished.'
new['verified_growth_native_v137']=dict(summary=sr,controls=s['controls'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_growth_native_delivery_v1.json',full_native_preparation_verified=True,working_grids_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release preserved boundary before Region121 step486. Use verified52 native preparation outputs for actual fine working-grid geometry, original resampling and bounded resource admission, then run original per-region erosion schedules and preserve checkpoints/terminal returns. Retain initial_owned separately from candidate computation owned. These52 regions supply computation context, not new fitting targets; existing126 fitting targets remain fixed. Continue existing terminal schedules, ordered whole fitting, receiving-water and land joins, integrated author plates and hydrology.'
new['next_work'][-1]='Catalogue85 retains all9693 previous assets plus both native output halves and Region121 states479–485. Source arrays, failed historical records and all author geography remain retained.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v137.json',new)
status='**Current Saral integration:** [Contract v137](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v137.json>) binds verified original native preparation for52 additional computation contexts, preserving both ownership masks. Region121 completed485/600; chain v3 is held before486 pending committed delivery. Fine working grids, additional erosion, remaining terminal schedules, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v84]','[integrity catalogue v85]').replace('/carrand_data_preservation_v84.json>) govern continuation','/carrand_data_preservation_v85.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract137/SI-319. Controller21708 / FILETIME134366516296682302 is held before Region121 step486. All52 native preparations verified with exact six-array replay and initial ownership retained. Catalogue85 passes. Final delivery/local commit precedes release. Working grids and context erosion follow; no author question.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-319: original native preparation complete for52 additional contexts

Prior turn progressed: Contract136 commit26ed6e779d01ff0e8a0d78b44656f41f387ea96e and releasee8d22818077400088afda57876305618a3d5c010. Live controller21708 completed485, then cooperatively held before486. No active job interrupted.

Verified the eight actual source regions against the inherited bindings in exact file order: LP-1, LP-3, LP-4, LP-5, LP-6, LP-2, LP-7, LP-8; group IDs40001–40008 and kinds match. None has province-specific kinds. Thus native-v5's original table fallback is correct here; the suspected setup dependency is closed without altering region arithmetic or inventing a table. The completed source, saddle, geometry, whole-group, global stamp-density and all572 noise operands were bound in52 regional input records.

Fresh native-v6 retains original D47 numerical statements unchanged. Its context reader uses actual candidate_growth_own for computation while retaining the on-disk initial saved_own and an explicit initial_saved_own view. The secondary output saves both owned and initial_owned. Multi-provider source fields are bound to the earlier independent raw/saddle reconstruction and every retained field is rechecked against that immutable proven payload; this is reuse of the completed independent reconstruction, not a claim of rerunning it anew.

Both native halves completed for all52 regions, including region195's5,071,206-cell core. Total native core cells{s['native_core_cells']}; actual computation ownership{s['owned_cells']}, initial ownership{s['initial_owned_cells']}. Primary output bytes{s['primary_bytes']}, secondary{s['secondary_bytes']}. Each secondary run replayed all six primary arrays exactly. Fresh-process verification passed{s['regional_checks']} regional checks covering payload hashes/dtypes/registration, physical beds/islands/inner banks, protected/outlet fields, floors, saddle masks, source reference, original noise predicates, retained bank/valley targets, both ownership masks and inherited per-region schedules. The original adapted arithmetic/source hashes remain retained with each region.

All four bounded jobs passed in{s['total_numeric_seconds']:.3f} seconds, peak{s['peak_memory_bytes']} bytes. No numerical failure or retry. Catalogue85 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all9,693 prior assets and Region121 states479–485. Earlier arrays and author decisions remain preserved. Delivery/local commit precedes exact release486.

This completes native preparation for the52 extra computation contexts, not their erosion or the terrain system. Next build and independently verify original fine working grids/resampling, then resource admission and original erosion schedules. Existing126 fitting targets remain unchanged; no context is silently promoted to a new height-fitting target. Remaining terminal schedules, ordered whole fitting, receiving-water seals, joins, author plates and hydrology remain required. Goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## 17 October UTC: additional native preparation verified\n\nContract137/SI-319: all52 native preparations pass, both ownership masks retained. Working grids/context erosion and full terrain completion pending. Catalogue85 retains all9693 prior assets. Held before486 pending delivery/commit/release. Policyv4 unchanged.\n')
print(json.dumps(dict(contract=137,assets=cat['summary']['asset_count'],next_step=486)))
