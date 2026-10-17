"""Preserve complete localized working-input evidence without declaring erosion done."""
import copy,os,re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
tag='growth_return_comparison_v1';state=held(tag);assert state['next_task']['region']==121 and state['next_task']['step']==493
metadata,_=passed('carrand_local_inputs_metadata_v1');pr,_=passed('carrand_bounded_preservation_v31');cat=read(pr['result']['control']['path'])
assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==9822
flat=E+'carrand_data_preservation_v87.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/pr['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
stems=['carrand_growth_return_comparison_v1','carrand_local_return_comparison_v1','carrand_growth_rows_local_start_v1','carrand_local_return_verified_v1',*[f'carrand_growth_rows_local_{k}_v1' for k in ('k','d','u','acc')],'carrand_local_inputs_verified_v1']
controls={};seconds=0.
for stem in stems:
    r,_=passed(stem);controls[stem]=r['result']['control'];seconds+=r['seconds']
oldpath=P+'carrand_system_contract_v138.json';new=copy.deepcopy(read(oldpath));new['supersedes']=ref(oldpath)
new['status']='All51 rows-up working inputs verified against original driver AST. Seven infeasible native shore return cells in regions165/213 have a separately verified localized increment-return candidate; original return stays exact elsewhere. Native195 working inputs and actual erosion/return integration pending. Region121 completed492/600; whole terrain/hydrology unfinished.'
new['localized_working_inputs_v139']=dict(controls=controls,metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+tag+'.json'),final_delivery_required=E+'carrand_local_inputs_delivery_v1.json',rows_up_working_inputs_verified=True,localized_return_verified=True,native195_working_inputs_complete=False,production_erosion_admitted=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='Release preserved boundary before Region121 step493. Build/verify native195 original working inputs without resampling. Integrate the localized return control and source/algorithm signature through actual erosion admission, checkpoints and terminal native return; validate restart and limiting floor behavior. Use the verified51 input controls rather than failed original fine starts. Retain original return outside seven infeasible shore sites. Then finish additional-context erosion and existing schedules, whole fitting, joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue87 retains all9822 previous assets, all comparison arrays and candidate working/parameter/return evidence, plus Region121 states490–492. Earlier failures and global increment-return experiments remain retained and are not production terrain.'
save(P+'carrand_system_contract_v139.json',new)
status='**Current Saral integration:** [Contract v139](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v139.json>) binds51 working-input sets verified against the original driver and a localized return repair for seven shore cells. Region121 completed492/600; chain v3 is held before493 pending committed delivery. Native195 inputs, actual erosion/return integration, whole fitting, joins and hydrology remain unfinished.'
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8');data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v86]','[integrity catalogue v87]').replace('/carrand_data_preservation_v86.json>) govern continuation','/carrand_data_preservation_v87.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract139/SI-321. Controller21708 / FILETIME134366516296682302 is held before Region121 step493. All51 rows-up inputs pass1479 original AST checks; localized return passes1142 checks with seven repairs and326 shore constraints. Native195 working inputs and erosion/return integration remain. Catalogue87 passes. Final delivery/local commit precedes release. No author decision pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-321: localized shore return and51 complete working-input sets

Previous turn progressed through Contract138 and local release commit2598b88887daa1c3e690330b71f153f5cfae5bad. Live controller21708 completed492 and held before493 under growth_return_comparison_v1. No active solver was interrupted.

The all52 comparison measures every actual geometry branch and all326 native shore constraints:51 rows-up, native195 unchanged. It finds seven original zero-step return violations, six in165 and one in213. A global increment return passes614 candidate checks, but removes intentional original smoothing everywhere (maximum absolute zero-step difference about496m in225). Thus it is retained as a diagnostic and is not selected for production. No claim that every original smoothing difference is a defect.

The localized candidate rebases only the seven preidentified infeasible native shore cells: native_start + R(engine_float32_final - model_float32_start). Every other native cell uses the original AST return, bit-for-bit. It is not a final-height clamp. The fixed repair mask, native start references, original model start and positive return weights define the bounds before erosion. Native floor slack funds allowable removal; zero slack permits zero removal, without an artificial1cm raise. Sparse lower bounds round upward to representable float32 values. All326 constraints retain their source minima. No source height, mask, shore profile, model input or erosion equation changes.

Localized comparison passes767 checks over52 contexts. Seven zero-step corrections are confined to165/213, maximum3.834212569m relative to original smoothed output. Saved full owned-cell bias arrays and both candidate comparisons preserve the scope evidence. The actual fine-start-v5 producer then builds all51 rows-up starts (918 checks). It retains original start/ownership/outlets/geometry and adds explicit repair coordinates/native targets with conservative bounds. All four original parameter fields K,D,U,acc complete serially.

The separately implemented carrand_local_native_return_v1 delegates ordinary output to the original driver AST and handles only the seven repair sites. Independent verification passes1142 checks: mask derived from original zero-step infeasibility; source minima/native starts; bounded positive contributors; exact dtype sequence; zero, simultaneous limiting and mixed-change states; sparse Gaussian/linear oracle; original output everywhere else. Full input verification passes1479 checks by replaying the original driver AST and all four growth argument expressions for every cell of all51 grids. No erosion has been run on these new inputs. Native195 still needs its separate native input path; it must not receive row interpolation or Gaussian return.

Nine numerical jobs all pass, total{seconds:.3f}seconds. No numerical retry or source mutation. Catalogue87 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']}bytes including all9822 prior assets and Region121 states490–492. Earlier failed evidence and broader candidate remain retained. Delivery and local commit precede release493.

Next: native195 inputs; bind localized algorithm signatures and repair controls into actual erosion, restart/checkpoint and terminal-return consumers; prove the end-to-end path before admission. Then additional computation schedules, remaining original terminal schedules, ordered whole fitting, receiving-water and land joins, integrated author plates, catchments and hydrology. These52 contexts do not become new fitting targets. Goal active; no author question.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(b'\n\n## Localized shore return and working inputs\n\nContract139/SI-321. All51 rows-up inputs verified; seven-site return repair separately verified. Native195 and erosion/checkpoint/terminal integration remain. Catalogue87 retains all9822 prior assets. Held before493 pending delivery/commit/release. Policyv4 unchanged.\n')
print(dict(contract=139,assets=cat['summary']['asset_count'],next_step=493))
