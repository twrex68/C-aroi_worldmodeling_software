"""Bind the resolved pass19 record and complete refined-envelope pass coverage."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='pass19_context_v1';state=held(TAG)
assert state['next_task']['region']==121 and state['next_task']['step']==370
sr=ref(E+'carrand_pass19_complete_summary_v1.json');s=read(sr['path'])
assert s['passed'] and s['original_pass_records']==20 and not s['missing_required_pass_records'] and s['previous_records_byte_exact']
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload','failed_source_verifier','profile_identity_fix','stage_name_fix','context_ownership_adapter','record_extension'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_pass19_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v16')
catalogue=read(preserved['result']['control']['path']);assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7340
flat=E+'carrand_data_preservation_v72.json'
with (ROOT/flat).open('xb') as f:
    f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v123.json';old=read(old_path);new=copy.deepcopy(old);new['supersedes']=ref(old_path)
new['status']='Pass19 original source, geometry, donor coefficients, global normalized noise and complete saddle record reconstructed and independently verified without erosion ownership. Combined set20 records/11 shaped covers every pass1–19 required by the refined12,379,258-cell height envelope; all previous record dictionaries and payload bytes retained exactly. Region121 completed369/600 and is held before370 pending committed delivery. Remaining unowned numerical context, terminal raw assembly, original whole fitting, integrated terrain and hydrology remain unfinished.'
new['pass19_context_record_v124']=dict(summary=sr,candidate=s['candidate'],verification=s['verification'],payload=s['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_pass19_delivery_v1.json',pass_records_cover_refined_height_envelope=True,missing_pass19_record_resolved=True,
    new_erosion_admitted=False,complete_all_operator_closure=False,complete_numeric_context=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_pass19_context_v1 at Region121 step370. Pass19 record is resolved; use combined original pass records v2. Resolve remaining unowned source/evolved-height context and finite ordered original dependencies, preserving full cone/fill/ring reads and globally normalized lowering noise. Complete four terminal raw schedules/native returns, full numerical state and assembly before qualifying/executing original whole fitting and downstream hydrology.'
new['next_work'][-1]='Catalogue72 verifies all7,340 prior assets plus new pass19 source/noise/geometry/state/record payloads and Region121 states362–369. Failed verifier, rejected setup manifests and exact fixes remain retained. Original source hashes and accepted geography are unchanged. Later checkpoints enter the next catalogue; this integrity audit is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v124.json',new)
status=('**Current Saral integration:** [Contract v124](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v124.json>) '
    'binds the reconstructed and independently verified original pass19 record. The combined 20-record set covers all 19 passes required by the refined height envelope; all previous record values remain byte-exact. '
    'Region 121 completed 369/600; chain v3 is held before 370 pending committed delivery. Remaining numerical context, whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v71]','[integrity catalogue v72]').replace('/carrand_data_preservation_v71.json>) govern continuation','/carrand_data_preservation_v72.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract124/SI-306. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 370. '
            'Pass19 source/geometry/donors/noise/state and combined original-record replay passed; catalogue72 passes. '
            'Final delivery and local commit precede RELEASE_pass19_context_v1. No missing pass record remains in the refined envelope; full numerical context and fitting still remain.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-306: missing pass19 reconstructed and original record set complete for the refined envelope

The preceding goal turn made progress: contract123/SI-305 committed as1f1ca30a468c34a16ccfc4cfd78d81bf5aae406b, release362 as7e56bec6b1f9dc187fe391524ebe6add47cbb535. The same verified live controller progressed through369/600, then acknowledged pass19_context_v1 before370 with no active numeric worker. No erosion restart, extra owner or policy change occurred.

Pass19 is a1603-cell original held candidate outside the prior prepared rectangles. Its complete padded box is[3274,3402,4362,4492]; the retained source enclosure[3272,3404,4360,4494] contains17,688 cells. Two independently exported enclosing windows agree for every source field. The saved67-field source package passes103 checks, including independent approved physical-water/land equations, separate lake identities and exact original held-component masks. The whole source ownership mask stays empty: this is numerical fitting context, not a new erosion region.

Original geometry shapes the pass and reproduces every value in a second enclosing frame. All1,536 approach donors pass independent nearest-distance and exact tie/coordinate/value checks; omitted-source clearances exceed26.978pixels in the outer frame and25.978pixels in the alternate frame. Four original full-sheet noise fields are generated and normalized with the original cast-before-moments rules (float32 starts; float64 rim), with native samples and full-field hashes/moments retained. The unchanged original saddle block reconstructs heights, ceilings, coefficients, held/released masks, approach fading and the original z0/rel/rim_held_px record. A second-frame replay and independent normalized-operand height equations pass.

The existing regional adapters require positive erosion ownership. For this context-only record, source-identical successor adapters replace those ownership assertions with explicit empty-owner/empty-selection assertions and suppress the component-closure claim. Original saddle numerical arithmetic, all retained fields and actual source/donor/physical checks remain unchanged. No fabricated region is introduced. The adaptation is recorded in carrand_pass19_context_ownership_adapter_v1.json.

The combined original record package now has20 candidates,11 shaped,315 arrays and{s['payload']['bytes']} bytes. Its14-check independent verifier replays all three source contexts through the original saddle block, checks every complete record dictionary including types/relative indices/both origins, and confirms every byte of every old payload member and every old runtime record is unchanged. All passes1–19 touching the refined12,379,258-cell height envelope have records; pass20 remains preserved although not required by this envelope. Passes21/22 are outside the envelope. Thus the missing-pass19-record dependency is resolved. This does not claim whole operator closure or fitted terrain.

Issues/fixes retained: the first source verifier stopped before numeric reads with KeyError(bytes), because two inherited native bank/valley references carried SHA256 but no byte counts. Builderv2 measures the required lengths only after checking the original hashes; unchanged verifier/arrays then pass. Geometry setup next rejected a duplicate regional_source prerequisite inherited from the exporter base. Builderv3 gives new pass19 prerequisites distinct names, retaining every old gate and unchanged policy; the unused rejected dependency manifest remains. The attempted dependent launch found no admitted profile and executed no numeric worker. Builderv4 supplies the context-only ownership adapters. The failed source receipt, profile identity diagnosis, stage-name diagnosis, all old builders and all passed successors remain preserved.

The12 successful numerical jobs total{s['total_successful_numeric_seconds']:.3f}s; largest observed memory{s['peak_memory_bytes']} bytes, well below the unchanged12GB ceiling. Every job ends with zero active processes. Catalogue72 verifies{catalogue['summary']['asset_count']} assets /{catalogue['summary']['bytes']} bytes, including all7,340 previous assets, new pass19 payloads and Region121 states362–369. Final delivery/local commit precedes release370. Original inputs and accepted geography are unchanged.

Next use the combined records v2 and resolve surviving unowned source/evolved-height context and finite ordered dependencies. Never substitute raw source elevations for missing evolved/fitted state. Four terminal raw schedules/native returns, full raw assembly and numerical fitting state, original whole fitting, downstream land/water joins, author plates and physical hydrology remain unfinished. The full goal stays active; no author decision is pending.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: pass19 original record resolved\n\nContract124/SI-306. Source, geometry, donors, global noise, original saddle state and combined record replay pass. All19 refined-envelope passes covered; previous record bytes exact. Failed metadata verifier and rejected duplicate-stage setup retained with fixes. Catalogue72 passes. Controller21708 held before370 pending committed delivery/release. No new erosion ownership.\n').encode('utf-8'))
print(json.dumps(dict(contract=124,audit='SI-306',assets=catalogue['summary']['asset_count'],next_step=370)))
