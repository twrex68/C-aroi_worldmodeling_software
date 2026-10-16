"""Record the three verified remaining fitting-column packs and preservation."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

identity=held('remaining_fit_columns_v1')
assert identity['next_task']['region']==121 and identity['next_task']['step']==282
summary_ref=ref(E+'carrand_remaining_fit_columns_summary_v1.json');summary=read(summary_ref['path'])
assert summary['passed'] and summary['owned_cells']==7098556 and summary['new_columns']==16
assert summary['aggregate_checks']==24 and summary['regional_full_comparisons']==378
for row in summary['packs']:
    for key in ('candidate','verification','candidate_receipt','verification_receipt','payload'):
        assert ref(row[key]['path'])==row[key]
    v=read(row['verification']['path']);assert v['passed'] and v['owned_columns_verified'] and all(v['checks'].values())
metadata,mr=passed('carrand_remaining_columns_metadata_v1')
preserved,pr=passed('carrand_bounded_preservation_v11');catalogue=read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7143
flat=E+'carrand_data_preservation_v67.json'
with (ROOT/flat).open('xb') as stream:
    stream.write((ROOT/preserved['result']['control']['path']).read_bytes());stream.flush();os.fsync(stream.fileno())
old_path=P+'carrand_system_contract_v118.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='All126 regions /7,098,556 owned native cells now have verified prepared heights and16 additional exact fitting masks/source controls aligned to shared native indices. These preserve19 listed input columns; complete spatial state and whole fitting remain unassembled. All122 smaller raw surfaces remain complete. Region121 completed281/600 and chainv3 is held before282 pending committed delivery; four larger terminal schedules, integrated terrain and hydrology remain.'
new['owned_fit_columns_v119']=dict(summary=summary_ref,plan=ref(E+'carrand_remaining_fit_columns_plan_v1.json'),
    packs=summary['packs'],owned_cells=7098556,regions=126,new_columns=16,total_listed_columns=19,
    explicit_optional_field_presence=summary['secondary_field_presence'],
    metadata=metadata['result']['control'],preservation=ref(flat),
    boundary_ack=ref(CHAIN+'ACK_remaining_fit_columns_v1.json'),controller=identity,
    final_delivery_required=E+'carrand_remaining_columns_delivery_v1.json',
    complete_fitting_state=False,unowned_context_assembled=False,whole_fits_complete=False,
    terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery and local commit, release HOLD_remaining_fit_columns_v1 and resume Region121 at282. Finish four terminal erosion schedules and native returns, then complete raw ownership assembly. Assemble and verify the original complete fitting state from the19 listed owned columns plus genuine unowned/held context, physical restoration controls and whole component/pass records. Preserve original coordinates and reductions; qualify the original scope adapter numerically, then run whole fits and downstream integration/hydrology.'
new['next_work'][-1]='Catalogue67 verifies all7,143 earlier assets plus the three new column containers and Region121 states267–281. Original inputs and all failures/decisions remain retained. Later live checkpoints enter the next catalogue. All author-approved separate waters, lake-shore grades, Saral course, open northern channel, Falls and islands remain unchanged; integrity verification is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v119.json',new)
status=('**Current Saral integration:** [Contract v119](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v119.json>) '
    'binds 19 verified prepared/source fitting columns across all 126 regions / 7,098,556 owned cells. Optional field availability and original dtypes are retained. '
    'All 122 smaller raw surfaces remain complete; four larger schedules remain. Region 121 completed 281/600; chain v3 is held before 282 pending committed delivery. '
    'Complete fitting state, whole fits, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v66]','[integrity catalogue v67]').replace('/carrand_data_preservation_v66.json>) govern continuation','/carrand_data_preservation_v67.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract119/SI-301. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 282. '
            'Three additional fitting-column packs and independent full-cell verifiers pass; catalogue67 preserves all assets. '
            'Final delivery and local commit precede RELEASE_remaining_fit_columns_v1. Preserved owned fields do not substitute for unowned context, physical restoration controls or complete spatial records.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
times='; '.join(f"{r['column_pack']}: export {r['export_seconds']:.3f}s, verification {r['verification_seconds']:.3f}s" for r in summary['packs'])
note=f'''

## SI-301: exact remaining owned fitting masks and source controls

The previous goal turn completed the all-owner prepared-height export, independent comparison and catalogue66, committed as1c0849ff351a59a9700ac892e5cd5e838a3fd66b and released as31fa3093a626d7ff345c268d4f1466dc746195b9; that was progress. This turn confirmed the same controller live, then allowed Region121 to complete281/600 before the acknowledged remaining_fit_columns_v1 boundary. The six numerical jobs below ran serially with no overlap with erosion.

Three new shared-index containers preserve16 further listed input columns on every one of the126 regions /7,098,556 owned cells. The secondary pack contains transient-upland and plateau-hill masks, plateau background, hill-headroom exclusion, pass release/crest/spur masks and approach weight. The upland-source pack retains original class, upland type/group and ruled mean/peak. The stamp-source pack retains reference elevation, lone target and pass-col height. Together with the earlier three prepared height columns, these provide19 explicitly listed owned fitting inputs. Physical restoration controls, unowned/held context, complete pass and component geometry, scalar setup and actual numerical execution remain separate parts of the complete fitting state.

Original source values are retained through safe lossless promotion with per-region original dtypes recorded and recovered exactly. Optional availability is explicit in an8-bit field mask. All126 regions have transient arrays;63 have plateau-hill/background arrays;32 have hill-headroom exclusions;124 have pass arrays. Absent booleans and NaNs in unavailable floating fields are placeholders only, never substituted terrain or a choice of the global driver's branch. Independent verification compares each presence bit to the original archive members, so absent and present-but-neutral are distinguishable.

The exporter reads original prepared arrays and source crops; the independent source verifier uses original native-index gathering, including direct tiled-source gathering for the northern legacy schema. Each pack checks every owner against the original mask, rejects duplicates/missing/extra/protected ownership, compares every present value bit-for-bit at original and promoted dtype, and matches the preceding height vector exactly. Applicable mask/class/group/mean/peak/background values also agree with all previously saved core and follower operands. All24 aggregate checks and378 complete regional comparisons pass. The three retained containers total {summary['new_payload_bytes']} bytes. No terrain source, numerical recipe, approved geography or raw checkpoint was altered; no numerical failure occurred in this batch.

Bounded timings: {times}. Each receipt ends with zero active processes. Metadata audit passes; catalogue67 verifies {catalogue['summary']['asset_count']} assets / {catalogue['summary']['bytes']} bytes, including all7,143 previous assets, the three new containers and Region121 states267–281. The exact old inputs and prior failed attempts remain retained. Final delivery/local commit precedes release at282.

This completes the listed owned-column exports, not whole fitting or any additional raw region. Next finish the four terminal schedules/native returns and raw assembly; assemble actual full spatial state from these columns and original unowned/held/physical context; prove scope-adapter numerical equivalence and resource bounds; then execute original fitting and later terrain consumers. Integrated plates, catchments, forcing and connected hydraulic verification remain unfinished. The goal stays active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as stream:stream.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as stream:
    stream.write(('\n\n## 16 October: remaining owned fitting columns\n\nContract119/SI-301. All three packs /16 additional columns passed full independent checks on all126 regions and exact alignment with previous heights. Catalogue67 passes. Controller21708 held before282; final delivery/local commit precedes matching release. Unowned context, physical restoration controls, complete component/pass state and numerical fitting remain required.\n').encode('utf-8'))
print(json.dumps(dict(contract=119,audit='SI-301',assets=catalogue['summary']['asset_count'],new_columns=16,next_step=282)))
