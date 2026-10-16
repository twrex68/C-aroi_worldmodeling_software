"""Record verified full component selection across all126 existing owners."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='all_owner_postfit_context_v1'
identity=held(TAG)
assert identity['next_task']['region']==121 and identity['next_task']['step']==301
summary_ref=ref(E+'carrand_all_owner_postfit_summary_v1.json');summary=read(summary_ref['path'])
assert summary['passed'] and summary['regions']==126 and summary['owned_cells']==7098556
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload'):
    assert ref(summary[k]['path'])==summary[k]
assert all(r['complete_source_coverage'] and r['unresolved_unowned_cells']==0 for r in summary['components'].values())
assert summary['additional_upland_cells']==summary['additional_followers']==0 and not summary['additional_groups']
metadata,mr=passed('carrand_all_owner_context_metadata_v1')
preserved,pr=passed('carrand_bounded_preservation_v12');catalogue=read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7176
flat=E+'carrand_data_preservation_v68.json'
with (ROOT/flat).open('xb') as stream:
    stream.write((ROOT/preserved['result']['control']['path']).read_bytes());stream.flush();os.fsync(stream.fileno())
old_path=P+'carrand_system_contract_v119.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='Full global component selection verified for all126 existing owners /7,098,556 cells:9 ranges,178 lones,1345 hill stamps and187 combined range/lone island-cap stamps. Every selected component has complete source coverage and zero unresolved unowned component cells; original identities and nearest donors remain exact. Four lones and82 hill components were added to the required fitting selection. No additional upland groups/followers or erosion owners are required by this inventory. Region121 completed300/600 and chainv3 is held before301 pending committed delivery. Complete numerical fitting context, four terminal schedules, integrated terrain and hydrology remain unfinished.'
new['all_owner_spatial_inventory_v120']=dict(summary=summary_ref,membership=ref(E+'carrand_all_owner_fit_membership_v1.json'),
    candidate=summary['candidate'],verification=summary['verification'],payload=summary['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=identity,
    boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_all_owner_context_delivery_v1.json',
    complete_numerical_fitting_context=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_all_owner_postfit_context_v1 and resume Region121 at301. Use the verified all126 component selection (including4 additional lones and82 hills), not the old67-owner selection. Complete four terminal schedules/native returns and raw assembly; build actual full fitting context including saved supplemental texture tiles, complete pass records and ordered lone neighborhoods. Numerically qualify the original scope adapter, then run original fitting and downstream integration/hydrology.'
new['next_work'][-1]='Catalogue68 verifies all7,176 prior assets plus the new spatial inventory and Region121 states282–300. Preserve exact inputs, failed attempts and all earlier decisions. Later checkpoints enter the next catalogue. All author-approved geography is unchanged; integrity verification is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v120.json',new)
status=('**Current Saral integration:** [Contract v120](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v120.json>) '
    'binds the independently verified full component selection for all 126 existing owners: 9 ranges, 178 lones and 1,345 hill components, with complete source coverage. '
    'All 19 owned fitting columns and 122 completed smaller raw surfaces remain preserved. '
    'Region 121 completed 300/600; chain v3 is held before 301 pending committed delivery. Complete numerical context, whole fits, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v67]','[integrity catalogue v68]').replace('/carrand_data_preservation_v67.json>) govern continuation','/carrand_data_preservation_v68.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract120/SI-302. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 301. '
            'The all126-owner component inventory and independent verification pass; catalogue68 preserves all assets. '
            'Final delivery and local commit precede RELEASE_all_owner_postfit_context_v1. Use the expanded component selection for fitting; complete numerical context and pass/lone neighborhoods remain required.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-302: complete fitting components for all126 existing owners

The previous milestone preserved19 original fitting columns on all7,098,556 owned native cells and released the controller at282. This turn observed the same healthy controller, allowed Region121 to finish300/600, and requested the all_owner_postfit_context_v1 boundary. An initial status probe preceded ACK creation and failed closed with a missing-ACK message; no auxiliary numerical job started. The subsequent ACK, PID/FILETIME and process-quiescence checks passed before either job. No erosion checkpoint was interrupted, changed or repeated.

The earlier spatial inventory covered67 owners. Its global labels, component IDs, original owner assignments and all277,223 nearest-range margin donor identities remain bit-exact. Extending selection to the59 already completed texture donor regions adds four lone components (122,136,152,220),82 hill components and four combined range/lone island-cap components. The final selection now contains9 range components,178 lones,1,345 hill stamps and187 combined stamps. The combined category overlaps the range/lone categories and must not be summed as additional terrain. Every selected component is entirely covered by retained original sources; unresolved unowned component cells are zero. This updates which complete original components must be fitted; it does not author new mountains or alter geography.

The existing55 upland groups /5,300,166 core cells and556,183 followers remain sufficient: no additional upland core, group or follower is found. All126 owner assignments agree exactly with the verified owned-column vector. The guarded texture target remains5,196,513 cells, its composed43-pixel neighborhood9,796,529 cells. Including the extra donor owners reduces unowned support to3,731,435 cells. There are63,236 context cells outside the126 preparation rectangles; their original sources are in the already retained supplemental texture-source package. This inventory deliberately does not count those raw source tiles as fully prepared or fitted context. Actual raw and fitted context, the complete pass records and ordered lone neighborhoods still need assembly/qualification.

The independent verifier relabels complete selected component crops, recovers all original masks, checks nearest-range distances against a global KD-tree, reproduces the two-stage texture support, and compares original identities and saved owned columns. All14 aggregate checks pass. Inventory {summary['build_seconds']:.3f}s, verifier {summary['verify_seconds']:.3f}s; both finish with zero active processes. The new retained inventory container is {summary['payload']['bytes']} bytes. No numerical failure occurred in this batch. The source generator and both versioned workers are retained alongside the unmodified v5 evidence.

Metadata and catalogue68 pass: {catalogue['summary']['asset_count']} assets /{catalogue['summary']['bytes']} bytes, including all7,176 earlier assets, the new inventory and Region121 states282–300. The prior malformed forensic files remain hashed and retained, not admitted as valid controls. Original input hashes are unchanged. Final delivery and local commit precede release at301.

Next use this expanded selection when constructing the complete numerical fitting state; do not revert to the old67-owner selection. The four terminal raw schedules/native returns and owned raw assembly remain pending. Original ordered fitting, downstream terrain consumers, integrated author plates and connected hydrology remain required. No geography decision is pending and the goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as stream:stream.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as stream:
    stream.write(('\n\n## 16 October: all-owner complete component inventory\n\nContract120/SI-302. All126 original owners checked;4 additional lone and82 hill components included with complete source coverage. Fourteen independent checks and catalogue68 pass. Controller21708 held before301; final delivery/local commit precedes matching release. Complete numerical context and original ordered fitting remain pending.\n').encode('utf-8'))
print(json.dumps(dict(contract=120,audit='SI-302',assets=catalogue['summary']['asset_count'],next_step=301)))
