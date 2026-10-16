"""Record actual component closure, original saddle fidelity and preserved data."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='pass2122_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==432
sr=ref(E+'carrand_pass2122_components_summary_v2.json');s=read(sr['path']);c=s['counts']
assert s['passed'] and c['regions']==c['candidate_components']==52 and c['post_saddle_candidate_cells']==1377734
assert s['global_pass_candidates']==22 and s['global_shaped_passes']==13 and s['minimum_omitted_source_clearance_cells']==25
for k in ('joint_application','joint_verified','all_pass_records','all_pass_records_verified','candidate','verification','component_witness'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_saddle_components_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v21')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==8100
flat=E+'carrand_data_preservation_v77.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v128.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='Original joint pass21/22 saddle effects are reconstructed and verified. All22 original pass records/13 shaped records are preserved and replayed. All52 computation-only source regions now have verified post-saddle fields and complete component candidates:1377734 cells covering all504803 required active context identities, with no existing target overlap. Strong omitted-source support guard passes at minimum25 cells. Original126 fitting target regions/7098556 cells remain unchanged. Region121 completed431/600, held before432 pending committed delivery. Native transient preparation, added erosion admission, whole fitting, terrain joins and hydrology remain unfinished.'
new['verified_saddle_component_candidates_v129']=dict(summary=sr,joint_application=s['joint_application'],joint_verified=s['joint_verified'],all_pass_records=s['all_pass_records'],all_pass_records_verified=s['all_pass_records_verified'],candidate=s['candidate'],verification=s['verification'],component_witness=s['component_witness'],counts=c,ownership_scope=ref(P+'carrand_context_ownership_scope_v1.json'),metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_saddle_components_delivery_v1.json',source_saddle_phase_verified=True,actual_component_candidates_complete=True,new_erosion_admitted=False,full_driver_prepared=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_pass2122_v1 at Region121 step432. Use the52 verified post-saddle computation components and all22 original pass records. Complete original native transient preparation: expanded finite context, global noise/statistics, nearest donors, whole stamp/group operands, and working-grid/resource proofs before additional context erosion. Preserve existing126 fitting target regions/7098556 cells without reseeding the envelope. Continue four current terminal schedules/returns, finite ordered fitting dependencies, whole fitting and downstream terrain/hydrology.'
new['next_work'][-1]='Catalogue77 verifies all8100 prior assets plus original joint saddle state, complete post-saddle source arrays, independent component witness and Region121 states425–431. All prior arrays, original inputs and accepted geography remain unchanged; later checkpoints enter the next catalogue. This proves retained local integrity, not independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v129.json',new)
status=('**Current Saral integration:** [Contract v129](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v129.json>) '
    'binds all 22 original pass records and 52 verified post-saddle computation components containing 1,377,734 cells. All required active context is covered; existing fitting targets stay fixed. '
    'Region 121 completed 431/600; chain v3 is held before 432 pending committed delivery. Native preparation, additional erosion admission, whole fitting, terrain joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v76]','[integrity catalogue v77]').replace('/carrand_data_preservation_v76.json>) govern continuation','/carrand_data_preservation_v77.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text=('**Runtime follow-up:** Contract129/SI-311. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 432. '
            'Joint pass21/22 replay, all22 original records and all52 complete context components pass; catalogue77 passes. Final delivery and local commit precede RELEASE_pass2122_v1. '
            'Complete native preparation and working-grid admission next; no new fitting target or author decision is pending.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-311: original joint saddle state and complete computational components

The previous goal turn made concrete progress: contract128 committed as e4128ac62ff018fb6d5a1ac3695f5d4077e82fe6 and release425 as 2405a8985d925bb819431e44fb0475496d0a954b. The live controller advanced through 431/600, then acknowledged pass2122_v1 before step432 without interrupting a numerical job. This turn continued serial bounded work under the unchanged policyv4.

Passes21 and22 have overlapping 36-cell support rectangles. They were reconstructed together, in original global order, inside the joint outer rectangle [4687,4809,3348,3513] and independently exported inner rectangle [4688,4808,3349,3512]. All source fields and original physical/control equations pass 103 checks. Complete original geometry agrees in both frames. Every required range donor is proven with independent nearest distances, exact ties in the alternate frame, and strict omitted-support separation. All four original full-sheet seeded fields were regenerated with exact global moments and original float32/float64 casting rules.

The unedited saddle block and independent alternate-frame/formula replay pass. Joint state contains 1,684 released cells, 132 crest cells, 79 spur cells and 2,143 approach-uplift cells. Its erosion ownership is explicitly empty. The full retained pass set now contains all 22 candidates and 13 shaped records; every original dictionary, scalar, array, relative index and source/global frame is reproduced. All earlier record dictionaries and payload bytes remain unchanged. The existing refined fitting envelope still contacts its original 19 pass frames;21/22 enter through complete raw computational context, without expanding fitting targets.

All 52 complete source buffers now carry the original global casts and every intersecting verified saddle effect. Before copying any saddle field, every relevant original source field matches the corresponding provider byte-for-byte. Region195's full buffer also touches pass20, and region217's buffer touches pass19; these context dependencies were carried despite leaving their initial source ownership unchanged. Overlapping pass supports use their already ordered final provider state. All raw source arrays remain separately retained.

The actual post-saddle candidates contain 1,377,734 cells: the 1,374,641 initial candidates gain 3,218 original released cells and lose 125 original held cells. Every change is in region195, whose candidate count becomes 1,047,515. Each of the52 source regions still contains one complete candidate component. All 504,803 required active context identities are covered exactly once, with their original group/type/class values preserved. Candidate components are mutually disjoint and overlap none of the existing126 fitting regions/7,098,556 target cells. Initial saved source masks are retained separately from candidate_growth_own; no new erosion or fitting target is admitted.

Independent verification executes the original nine global casts and original domain statements at lines2004,2058,2553, uses a separate global-index gather for every transferred field, and builds radius-four support with integer-disk morphology. It passes 1,976 complete field comparisons and 62 component checks. All post-saddle source payloads total 72,873,385 bytes; the sparse candidate witness is 2,121,726 bytes and records native indices, initial source region and component-first-native identity.

Proof issue and strengthening: a component merely avoiding a rectangle edge would not alone exclude the radius-four dilation of an omitted exterior source plus one eight-neighbour labeling step. Verification v2 therefore requires the whole selected dilated support to lie beyond the complete five-cell boundary strip, except at a physical sheet edge. Every region passes; minimum measured clearance is 25 cells. V1 is retained, V2 is authoritative, and the candidate witness payload is byte-identical between them. This is a stronger topology proof, not a terrain change or relaxed gate.

All 15 numerical jobs pass; no numerical attempt failed. Total numerical time is {s['total_successful_numeric_seconds']:.3f} seconds, peak memory {s['peak_memory_bytes']} bytes, with zero active job processes at completion. A read-only path lookup initially used the profiles directory for a plan stored in evidence; scoped file discovery resolved it without changing data.

Catalogue77 verifies {cat['summary']['asset_count']} assets / {cat['summary']['bytes']} bytes, including all 8,100 prior assets, every new array and Region121 states425–431. Original sources, approved geography, earlier checkpoints and earlier proof versions remain unchanged. Final delivery/local commit precedes release432. This establishes retained local integrity, not independent backup.

Next complete the original native transient preparation for these verified computation-only components: sufficient finite context, full-sheet normalization/statistics, exact nearest donors and whole stamp/group operands. Then prove the actual working grids/resources and admit required context erosion. Continue the existing four terminal schedules, full numerical state and ordered fitting, receiving-water/land joins, integrated author plates and hydrology. The full goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: original saddle state and complete context components\n\nContract129/SI-311. All22 original pass records and52 complete computational components verified; 1,377,734 candidate cells cover all504,803 required active identities. Minimum omitted-source guard clearance25 cells. Existing fitting targets unchanged; native preparation and further erosion admission remain pending. Catalogue77 passes. Controller21708 held before432 pending committed delivery/release.\n').encode('utf-8'))
print(json.dumps(dict(contract=129,audit='SI-311',assets=cat['summary']['asset_count'],next_step=432)))
