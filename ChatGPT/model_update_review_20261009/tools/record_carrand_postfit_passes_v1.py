"""Record reusable original pass input state and its independent exact replay."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='postfit_pass_records_v1';identity=held(TAG)
assert identity['next_task']['region']==121 and identity['next_task']['step']==316
sr=ref(E+'carrand_postfit_pass_records_summary_v1.json');summary=read(sr['path'])
assert summary['passed'] and summary['records']==19 and summary['shaped']==10 and not summary['missing_current_support_labels']
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload','plan'):assert ref(summary[k]['path'])==summary[k]
metadata,mr=passed('carrand_postfit_pass_metadata_v1')
preserved,pr=passed('carrand_bounded_preservation_v13');catalogue=read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7215
flat=E+'carrand_data_preservation_v69.json'
with (ROOT/flat).open('xb') as f:
    f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v120.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='Nineteen original whole-pass records (10 shaped,9 skipped) reconstructed in global order with exact geometry, seeded start heights, release masks and both coordinate frames. Fresh unedited original saddle replay verifies every dictionary and array. All global held-pass contacts with current owner/component/texture support have records. Region121 completed315/600 and chainv3 is held before316 pending committed delivery. All prior owned columns and full component inventory retained. Final lone influence closure, complete numerical context, terminal raw surfaces, whole fits, integrated terrain and hydrology remain pending.'
new['original_postfit_pass_records_v121']=dict(summary=sr,reader=ref('ChatGPT/model_update_review_20261009/tools/carrand_postfit_pass_records_v1.py'),
    candidate=summary['candidate'],verification=summary['verification'],payload=summary['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=identity,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_postfit_pass_delivery_v1.json',current_component_texture_pass_coverage_complete=True,
    final_lone_neighborhood_coverage_verified=False,pass_fitting_complete=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_postfit_pass_records_v1 and resume Region121 at316. Use the verified all126 component selection and exact original pass-record reader. Establish original lone read/write windows, ordering, ring/cone/lowering/fill dependencies and full-sheet normalized lone-lowering noise. Assemble real held/unowned numerical context and terminal raw surfaces, qualify the source-scope adapter numerically, then execute original fits and downstream integration/hydrology.'
new['next_work'][-1]='Catalogue69 verifies all7,215 prior assets plus the pass-record array container and Region121 states301–315. Original inputs, prior failures and author decisions remain unchanged and retained. Later checkpoints enter the next catalogue; integrity verification is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v121.json',new)
status=('**Current Saral integration:** [Contract v121](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v121.json>) '
    'binds 19 complete original pass records, including 10 shaped systems, with exact fresh original-code replay and complete pass coverage for current component/texture support. '
    'All 126 owners, 19 fitting columns, complete component inventory and 122 smaller raw surfaces remain preserved. '
    'Region 121 completed 315/600; chain v3 is held before 316 pending committed delivery. Final lone neighborhoods, numerical context, whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v68]','[integrity catalogue v69]').replace('/carrand_data_preservation_v68.json>) govern continuation','/carrand_data_preservation_v69.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract121/SI-303. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 316. '
            'Original pass records and fresh numerical replay pass; catalogue69 preserves all assets. '
            'Final delivery and local commit precede RELEASE_postfit_pass_records_v1. Final lone influence closure, complete numerical fitting state and terminal raw schedules remain required.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-303: complete original pass records ready for the fitting state

The previous turn completed the all126-owner component inventory, independent proof and catalogue68, committed asbb4ab6778931c6356478af21b033eecb207ae7e9 and released at301 asf9c8a6c5cde27e945b8521b42fc4a3f5ab508578. That was progress. This turn confirmed the same live controller, then allowed Region121 to complete315/600 before ACK_postfit_pass_records_v1. Every auxiliary numerical job ran after verified process quiescence, serially under unchanged policyv4.

The needed complete pass geometry and seeded saddle starts were already retained in the Region121 and143 source packages. The new reader assembles19 original candidate records:10 shaped systems and9 skipped for the original small/no-flank reasons. All geometry masks, distances, local near-side indices, scalar controls, zone lists, seeded z0, release masks and rim-held counts are retained. Global candidate IDs and label order govern the combined records; original source-local IDs remain separately recorded. The outer bs slices are reconstructed only for an explicitly containing frame; global bboxes and within-pass indices remain unchanged. Original integer pocket_classes keys are restored from their JSON representation. No pass is reshaped or fitted here.

The new independent verifier executes the unchanged original saddle code afresh on both complete saved source contexts, then compares every restored record dictionary and array byte-for-byte, including dtype, key/list shape, seeded heights, relative indices and source/global coordinate frames. All{summary['checks']} checks pass. The current owner/component/texture union contains{summary['current_support_cells']} cells. Every global held-pass padded box is independently checked against that support; all contacting passes have records, and the unbound global candidates19,21,22 are outside this current support. This proof does not cover as-yet-unclosed lone influence neighborhoods. No numerical failure occurred and no growth or geography value changed.

The retained pass container holds{summary['original_array_count']} original arrays in{summary['payload']['bytes']} bytes. Export {summary['build_seconds']:.3f}s; independent original replay/coverage verification {summary['verify_seconds']:.3f}s. Both finish with zero active processes. The original inputs and all previous arrays remain intact. Catalogue69 verifies{catalogue['summary']['asset_count']} assets /{catalogue['summary']['bytes']} bytes, including all7,215 previous assets, this container and Region121 states301–315. Final delivery and local commit precede release at316.

Source review confirms the next spatial requirement: lone fitting reads rings, can lower transient surrounding ground, applies centered and later cones/fill, and makes an ordered second pass. Its source windows use full native metrics and global component order; the conditional lone-lowering noise uses full-sheet mean/std normalization. Independent local fits cannot substitute for that sequence. Next close those original read/write neighborhoods and genuine held/unowned context, finish the four terminal raw schedules/native returns and assembly, and qualify/run the original fitting packet. Pass fitting, final terrain joins, integrated author plates, drainage and connected hydrology remain unfinished. The goal stays active; no author decision is pending.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:
    f.write(('\n\n## 16 October: original pass record assembly\n\nContract121/SI-303. Nineteen original pass records /10 shaped systems reconstructed and independently matched against fresh unedited saddle execution. Current component/texture pass coverage is complete; final lone influence closure remains pending. Catalogue69 passes. Controller21708 held before316; final delivery/local commit precedes matching release.\n').encode('utf-8'))
print(json.dumps(dict(contract=121,audit='SI-303',assets=catalogue['summary']['asset_count'],next_step=316)))
