"""Record measured preparation gaps, source extensions and the reference repair."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
TAG='growth_spatial_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==456
sr=ref(E+'carrand_growth_spatial_summary_v1.json');s=read(sr['path']);assert s['passed'] and len(s['extensions'])==6 and s['missing_noise_count']==114
export,er=passed('carrand_growth_extensions_export_v1');ex=read(export['result']['control']['path']);assert len(ex['tiles'])==24 and sum(t['cells'] for t in ex['tiles'])==42170
metadata,_=passed('carrand_growth_spatial_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v24')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==8669
flat=E+'carrand_data_preservation_v80.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v131.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='Original spatial requirements measured for52 computational components. Four whole-hill/context-halo gaps and region110 local-no-upland case retained unresolved. Whole-feature/group inventory requests six extensions totaling42170 cells; all24 extension tiles exported. Current provider inventory lacks114 required noise fields. No missing water or plateau-clock donors in existing contexts. Region121 completed455/600, held before456 pending committed delivery. Native preparation, extra erosion admission, fitting, joins and hydrology unfinished.'
new['measured_preparation_dependencies_v132']=dict(summary=sr,spatial=s['spatial'],requirements=s['requirements'],extensions=export['result']['control'],extension_plan=ref(E+'carrand_growth_extensions_plan_v1.json'),reference_repair=ref(E+'carrand_growth_requirements_partition_reference_fix_v2.json'),metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_growth_spatial_delivery_v1.json',extension_arrays_exported=True,extended_arrays_assembled=False,spatial_dependencies_closed=False,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release the preserved boundary at Region121 step456. Assemble and independently verify the24 extension tiles into the six contexts117,168,195,217,223,241; repeat original saddle carry and spatial closure. Prove region110 local-no-upland handling against the original globally active transient branch (including initialized fitting state), without dropping the component or weakening a gate. Verify global stamp-density/class and whole-group operands, exact noise reuse/regeneration (114 uncovered required fields in current22-provider inventory), independent geometry, original native preparation and working-grid admission. Keep fitting targets unchanged; continue terminal schedules and full downstream terrain/hydrology.'
new['next_work'][-1]='Catalogue80 verifies all8669 prior assets plus52 geometry arrays, measured dependency records, all24 extension arrays, retained failed inventory attempt and Region121 states450–455. Original sources and approved geography unchanged; later receipts govern runtime progress.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v132.json',new)
status=('**Current Saral integration:** [Contract v132](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v132.json>) records52 spatial dependency surveys and24 exported extension tiles (42,170 cells). Six contexts need assembly/closure; region110 no-local-upland handling and114 uncovered noise operands remain. Region121 completed455/600; chain v3 is held before456 pending committed delivery. Native preparation, erosion, fitting, joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v79]','[integrity catalogue v80]').replace('/carrand_data_preservation_v79.json>) govern continuation','/carrand_data_preservation_v80.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract132/SI-314. Controller21708 / FILETIME134366516296682302 is held before Region121 step456. Spatial measurements and24 extension exports retained; catalogue80 passes. Final delivery/local commit precedes release. Assemble six context extensions and prove remaining original preparation dependencies; no author question pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-314: measured spatial dependencies, exact extension extents and retained metadata fix

Previous turn made numerical progress: expanded source/saddle milestone13a3d09f2171fbb3c1e0303ecc347ca3f5146acb and release2d98a2db6975029e5f51191ee963c5b9dc384581. The existing controller was observed live at450 and through455; a cooperative hold acknowledged before456. No active numerical work was interrupted or restarted.

The original spatial measurement block was extracted without changing its equations; the verified candidate_growth_own is used explicitly while saved_own initial masks remain untouched. All52 contexts were surveyed, retaining17,543,131 bytes of nearest-water/upland, stamp-density and packed-mask geometry. Every current context's stamp mask matches the original partition within that context. All finite composed Gaussian supports pass; no missing needed fjord-water donors or plateau-stamp clock donors were measured. Global class/density equivalence and independent geometry proof remain separate requirements, not implied by local agreement.

Four contexts117,168,223,241 fail whole-hill component and three-cell contact-halo closure. Region110 contains no local transient upland; the old adapter's nonempty-upland assumption fails there. This is retained as an unresolved branch-proof requirement, not waived or treated as a request to omit the component. The original driver2091–2098 initializes UM/upl_tr, then tests UM.any(), initializes zs_fit and computes backgrounds only inside that branch. Because the full-sheet branch is active elsewhere, a local skip alone is not proof of equivalent fitting state. The correct native adapter needs explicit original-equation proof for this region.

The full-sheet original hill/group inventory requests six extensions:117 adds4,995 cells,168 adds6,072,195 adds23,826,217 adds515,223 adds5,742,241 adds1,020. Total42,170 cells in24 strips; the exact rectangles are in carrand_growth_extensions_plan_v1.json. All24 original physical source exports pass and are retained ({ex['array_bytes']} bytes). These exports still need assembly, independent source/overlap replay, original saddle carry and renewed closure checks before use. Inventory of22 existing top-level original-noise providers leaves114 required region/noise operands uncovered; further exact reuse or full-sheet recipe regeneration follows. Global group bounds and normalization are still subject to current-source verification.

One inventory attempt failed before array loading: the legacy partition reference carried SHA256 without a bytes field, while the strict checker requires both. V2 confirms the original SHA and any existing size, then adds the measured byte count to a new local reference. The original binding, failed v1 receipt/work directory and source remain unchanged. Reverse-source evidence proves no arithmetic change. V2 passes. This was one controlled corrected attempt, not an automatic retry or a relaxed source gate. A guessed helper path and a cmd wildcard lookup also failed read-only; scoped rg discovery resolved navigation with no data changes. The initial wide original-driver search was truncated; a saved bounded line read recovered the relevant2091–2119 branch exactly.

Three successful bounded numerical jobs (spatial survey, corrected whole-feature inventory, extension export) and the failed metadata-reference attempt are retained. No preparation/erosion admission is inferred from inventory pass flags. Catalogue80 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes, including all8,669 prior assets and Region121 states450–455. All earlier arrays, controls, failures and geography preserved. Final delivery/local commit precedes exact release456.

Next assemble and independently verify the six extensions; prove region110's original global/local branch equivalence, full stamp/group statistics and geometry; bind exact noise operands; execute original native preparation and working-grid/resource admission. Existing126 fitting targets remain fixed. Four current terminal schedules, complete ordered fitting, receiving-water/land joins, author review plates and hydrology remain required. Full goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 17 October UTC: spatial requirements and measured extensions\n\nContract132/SI-314:52 geometry surveys retained; six exact context extensions/24 tiles/42,170 cells exported. Four hill closure gaps, region110 empty-local-upland branch and114 noise gaps explicitly pending. Legacy SHA-only metadata reference repaired in fresh v2 after retained v1 failure. Catalogue80 passes. Controller21708 held before456 pending delivery/commit/release; policyv4 unchanged.\n').encode('utf-8'))
print(json.dumps(dict(contract=132,assets=cat['summary']['asset_count'],next_step=456)))
