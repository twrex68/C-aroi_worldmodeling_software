"""Record working-grid branch evidence and an unresolved, diagnosed shore failure."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

tag='growth_working_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==490
metadata,_=passed('carrand_growth_working_metadata_v1');pr,_=passed('carrand_bounded_preservation_v30');cat=read(pr['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==9811
flat=E+'carrand_data_preservation_v86.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
controls={}
for name in ('carrand_growth_working_geometry_v1','carrand_growth_working_branches_v1','carrand_growth_return_diagnostic_v2','carrand_increment_return_probe_v1'):
    r,_=passed(name);controls[name]=r['result']['control']
failures=[ref(E+s+'.json') for s in ('carrand_growth_rows_fine_start_v1','carrand_growth_return_diagnostic_v1')]
oldpath=P+'carrand_system_contract_v137.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All52 original working-grid geometries verified:51 rows-up, one native. Fine-start batch stopped at region165: six native shores violate their floors after zero-step absolute-height resampling/return. Diagnosis and unadmitted increment-transfer experiment preserved. Region121 completed489/600. Whole terrain and hydrology unfinished.'
new['growth_working_v138']=dict(controls=controls,failed_evidence=failures,preservation=ref(flat),metadata=metadata['result']['control'],controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_growth_working_delivery_v1.json',working_grid_geometry_verified=True,all_fine_starts_verified=False,candidate_increment_transfer_production_admitted=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After preserved delivery release unchanged Region121 erosion at490. Resolve the absolute-height resampling/return floor failure before admitting region165 or the remaining additional-context erosion. Candidate increment return needs broad comparison and independent implementation, engine-bound and native-return integration. Keep native195 on original native branch. Continue remaining schedules and whole fitting/joins/author plates/hydrology.'
new['next_work'][-1]='Catalogue86 retains all9811 previous assets, new geometry evidence, failed fine start and diagnostic, candidate mathematical probe, and Region121 states486–489. No input arrays or approved geography were changed.'
save(P+'carrand_system_contract_v138.json',new)
status='**Current Saral integration:** [Contract v138](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v138.json>) binds52 working-grid geometries and the diagnosed region165 resampling failure. The candidate increment-return fix is tested but not admitted to production. Region121 completed489/600; chain v3 is held before490 pending committed delivery. Additional working inputs, erosion, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8');data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v85]','[integrity catalogue v86]').replace('/carrand_data_preservation_v85.json>) govern continuation','/carrand_data_preservation_v86.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract138/SI-320. Controller21708 / FILETIME134366516296682302 is held before Region121 step490. Region165 zero-step return violates six shore floors by up to1.777267795m; unadmitted increment-transfer probe passes. Native195 must retain native branch. Catalogue86 passes. Final delivery/local commit precedes release. No author decision pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-320: working-grid branches and zero-step shore-return defect

Controller21708 completed Region121 step489 and acknowledged growth_working_v1 before490. All52 geometry records pass original fine-mode branch and independent metric checks:51 rows-up regions total1,800,108 model cells; native195 retains5,071,206 cells, fiso1.1995735278632325 and no movable floor constraints. No forced resampling of195. Branch views preserve all52 disjoint records.

Setup v1 stopped on a redundant string-replacement assertion after writing two source modules; retained, corrected in setup v2. The first52-row chain guard then stopped before launching numerical resampling because the measured native branch is real. The51-row branch chain was prepared and ran once: region125 passed (109 native floors,456 model bounds); region165 failed original_return_satisfies_all_native_floors and model_floor_not_above_start. Remaining49 row regions and all parameter/rounding/verification stages were not run. Saved failed arrays remain intact.

Independent read-only diagnosis reproduces all24 native constraints and the original positive Gaussian/interpolation weights. Six native shores fail: minimum return margin -1.7772677951471678m. Native source heights satisfy every floor (minimum slack0m). Original interpolation and Gaussian return mix the sharp shore with lower water and nearby lower terrain before erosion begins. SARAL.restore restores fixed water/bank cells only; it does not repair these movable native shore floors. Diagnosis v1 failed only at JSON serialization of a NumPy Boolean; fresh v2 converts scalar types and passes all five checks. Both attempts retained.

The unadmitted increment-transfer experiment computes native_start + R(model_final-model_start) on owned native cells. It preserves the zero-step native array exactly and applies conservative pre-erosion bounds from native slack and the same positive weights. Exactly-on-floor sources get zero permissible removal instead of an invented1cm raise; float32 bounds round upward. All12 checks pass for zero change, all-at-bounds, mixed signed changes and uplift, including independent sparse-weight oracle equality and held cells. This is a mathematical candidate, NOT production adoption, volume-conservation proof, completed erosion or a source-height patch. It changes the original absolute-height return operator and needs broader comparison, independent implementation, engine/return serialization integration and regression validation before use. Existing completed regions remain unchanged. The deep inland neighbor in the diagnostic remains source terrain; no new water mask or topography was inferred from it.

Catalogue86 preserves {cat['summary']['asset_count']} assets / {cat['summary']['bytes']} bytes, including all9811 previous assets, failed and superseded records, and Region121 states486–489. Local delivery/commit precedes exact release490. Next resolve this numerical defect, finish additional context working inputs and erosion (native195 separately), then remaining original terminal schedules, ordered whole fitting, water/land joins, author plates and hydrology. Goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Working-grid branch and shore-return diagnosis\n\nContract138/SI-320. Held before490 pending preservation/delivery/commit. All52 geometries pass; region165 zero-step shore-return failure remains unadmitted. Increment-transfer probe is experimental. Catalogue86 includes all9811 prior assets. Policyv4 unchanged.\n')
print(dict(contract=138,assets=cat['summary']['asset_count'],next_step=490))
