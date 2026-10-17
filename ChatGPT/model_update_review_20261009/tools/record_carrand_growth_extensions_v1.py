"""Record extended raw/saddle fidelity and closure of measured feature extents."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
TAG='growth_extensions_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==461
sr=ref(E+'carrand_growth_extensions_summary_v1.json');s=read(sr['path']);assert s['passed'] and s['component_witness_unchanged'] and not s['whole_feature_extensions_remaining']
metadata,_=passed('carrand_growth_extensions_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v25');cat=read(preserved['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==8757
flat=E+'carrand_data_preservation_v81.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v132.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All six measured context extensions assembled and independently source/saddle verified across52 regions/11249003 cells. All measured whole-hill/contact-halo and registered-group extent requirements now closed; component witness unchanged. Region110 local-no-upland branch,114 uncovered noise operands and independent global/geometry proofs remain before native preparation. Existing fitting targets unchanged. Region121 completed460/600, held before461 pending committed delivery. Extra erosion, full fitting, joins and hydrology unfinished.'
new['verified_whole_feature_extensions_v133']=dict(summary=sr,controls=s['controls'],component_witness=s['component_witness'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_growth_extensions_delivery_v1.json',measured_feature_extents_closed=True,full_spatial_preparation_complete=False,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release preserved boundary before Region121 step461. Use raw/saddle contexts v2 and spatial measurements v2/requirements v3. Prove region110 handling against the original global transient branch, preserving initialized fitting state; prove global class/stamp-density and complete group operands plus independent geometry. Bind exact noise reuse/regeneration for114 uncovered required operands in current inventory. Execute original native preparation with candidate_growth_own while preserving initial masks, then working-grid/resource admission and context erosion. Continue existing terminal schedules, ordered whole fitting, joins, author plates and hydrology; do not reseed fitting targets.'
new['next_work'][-1]='Catalogue81 verifies all8757 prior assets plus enlarged raw/saddle arrays,52 geometry arrays and Region121 states456–460. Original arrays and geography remain retained; later immutable receipts govern runtime progress.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v133.json',new)
status=('**Current Saral integration:** [Contract v133](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v133.json>) binds52 extended source/saddle contexts (11,249,003 cells) and closes all measured whole-feature extent gaps. Component identities unchanged. Region121 completed460/600; chain v3 is held before461 pending committed delivery. Region110 branch proof, noise/global operands, native preparation, erosion, fitting, joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v80]','[integrity catalogue v81]').replace('/carrand_data_preservation_v80.json>) govern continuation','/carrand_data_preservation_v81.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract133/SI-315. Controller21708 / FILETIME134366516296682302 is held before Region121 step461. All six extensions source/saddle verified; whole-feature extent gaps closed; catalogue81 passes. Final delivery/local commit precedes release. Prove remaining branch/global/noise operands and original native preparation next; no author question pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-315: exact whole-feature context extensions assembled and verified

The previous turn made numerical progress: contract132 commit 5f9457e4603aec9055cbc1a02661de91285d2f6d and release fd4af8be7b5c2c610dce164efbcd90afec92e8c6 preserved measured dependencies and24 source strips. Controller21708 was observed live at457 after456 passed, then completed460. The cooperative extension hold acknowledged before461 without interrupting work.

All52 raw contexts were rebuilt using their previously independently verified complete arrays, adding only the exact24 strips/42,170 cells to six contexts117,168,195,217,223,241. All original source masks remain unchanged. Total context size11,249,003 cells; conservative header-based allocation estimate6,554,531,216 bytes. The original assembler/verifier modules were reused unchanged through fresh profiles and output paths. Raw arrays total{s['raw_payload_bytes']} bytes.

Every enlarged raw field was independently reconstructed by native index, every retained source-buffer value compared, and all fresh-strip physical/source, shore-floor, bank/valley and separate lake-ID equations replayed. All{s['independent_source_checks']} regional source checks passed. Earlier surrounding-ring proofs remain bound and retained; they were not discarded or replaced by a narrow new-strip test.

The original saddle transfer and independent original-cast/domain/component proof were rerun on all52 enlarged contexts. All{s['saddle_field_checks']} field comparisons passed. Candidate ownership remains1,377,734 cells in52 complete components, covering all504,803 required active context identities without existing fitting-target overlap. The2,121,726-byte component witness is byte-identical to the prior witness, SHA{s['component_witness']['sha256']}. Expanded post-saddle arrays total{s['post_saddle_counts']['payload_bytes']} bytes; initial1,374,641-cell source masks remain separately preserved.

The unchanged spatial equations were rerun and saved{s['geometry_bytes']} bytes of geometry. All four whole-hill and contact-halo failures from SI-314 are closed. A repeat of the original whole-feature/group-extent inventory returns no further context extensions. No water or plateau-clock donor gap is measured. This closes measured extents, not independent global class/density equivalence or group statistics.

The only remaining local preparation gate is region110's absence of local transient upland. It remains failed/pending; the original globally active branch and initialized fitting arrays still require explicit proof. Current saved-noise coverage still leaves114 required operands uncovered. No geometry/global/noise completeness or native preparation approval is inferred from inventory success. Existing126 fitting targets are unchanged.

All six numerical jobs passed, total{s['total_numeric_seconds']:.3f} seconds and peak{s['peak_memory_bytes']} bytes. No new numerical failure or retry. Catalogue81 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all8,757 prior assets and Region121 states456–460. All earlier data, failures, profiles and author geography remain preserved. Final delivery/local commit precedes exact release461.

Next prove original branch equivalence for110, global class/stamp-density and whole-group operands, independent geometry and original noise recipes/moments. Then original native preparation, actual working grids and context erosion. Existing terminal schedules, whole ordered fitting, land-water joins, integrated author plates and hydrology remain required. Full goal active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 17 October UTC: exact whole-feature extensions verified\n\nContract133/SI-315:all52 enlarged raw/saddle contexts verified; six measured extension requirements closed, component witness byte-identical. Region110 branch,114 noise operands and independent global/geometry proofs remain. Catalogue81 retains all prior8,757 assets. Controller21708 held before461 pending delivery/local commit/release; policyv4 unchanged.\n').encode('utf-8'))
print(json.dumps(dict(contract=133,assets=cat['summary']['asset_count'],next_step=461)))
