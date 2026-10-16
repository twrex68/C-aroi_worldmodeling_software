"""Preserve the narrower dependency envelope and its unchanged terrain scope."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT, P, E, read, ref, passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held, CHAIN

TAG='lone_lowering_eligibility_v1';state=held(TAG)
assert state['next_task']['region']==121 and state['next_task']['step']==362
sr=ref(E+'carrand_lone_lowering_eligibility_summary_v1.json');s=read(sr['path'])
assert s['passed'] and s['checks']==13 and s['selected_lones']==206 and s['missing_pass_records']==[19]
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload'):assert ref(s[k]['path'])==s[k]
metadata,mr=passed('carrand_lone_eligibility_metadata_v1')
preserved,pr=passed('carrand_bounded_preservation_v15');catalogue=read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7291
flat=E+'carrand_data_preservation_v71.json'
with (ROOT/flat).open('xb') as f:
    f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v122.json';old=read(old_path);new=copy.deepcopy(old);new['supersedes']=ref(old_path)
new['status']='Maximal-domain lowering eligibility independently verified against original source expressions and all7,098,556 owned cells. The narrowed conservative height envelope removes5,591,741 rectangular-only cells and leaves12,379,258 potential read cells, including923,611 outside preparation crops. It selects206 lones and19 pass frames; pass19 remains unassembled. No additional erosion admitted. Region121 completed361/600 and is held before362 pending committed delivery. Complete numeric context, terminal raw assembly, original whole fitting, integrated terrain and hydrology remain unfinished.'
new['lone_lowering_eligibility_v123']=dict(summary=sr,candidate=s['candidate'],verification=s['verification'],payload=s['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_lone_eligibility_delivery_v1.json',conservative_upper_envelope_only=True,
    complete_cone_fill_ring_windows_retained=True,additional_growth_admitted=False,complete_all_operator_closure=False,
    complete_numeric_context=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_lone_lowering_eligibility_v1 at Region121 step362. Use the narrower verified height envelope to investigate surviving numerical sources/pass19, actual eligible writes and finite original phase ordering. Preserve full cone/fill/ring windows and full-sheet normalized lowering noise. No new growth is admitted by a support bound alone. Complete four terminal raw schedules/native returns, full numerical state and assembly before qualifying/executing original whole fitting and downstream hydrology.'
new['next_work'][-1]='Catalogue71 verifies all7,291 prior assets, the new eligibility/support arrays and Region121 states338–361. All prior failures/fixes and original input hashes remain preserved. Later outputs enter the next catalogue; integrity checking is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v123.json',new)
status=('**Current Saral integration:** [Contract v123](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v123.json>) '
    'binds independently checked lowering eligibility, removing 5,591,741 impossible rectangular height dependencies while retaining complete cone, fill and ring windows. '
    'The remaining conservative envelope includes 206 lones, 19 pass frames and 923,611 cells outside preparation crops; pass 19 still needs its record. '
    'Region 121 completed 361/600; chain v3 is held before 362 pending committed delivery. Complete numerical context, whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v70]','[integrity catalogue v71]').replace('/carrand_data_preservation_v70.json>) govern continuation','/carrand_data_preservation_v71.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract123/SI-305. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 362. '
            'All 13 original-expression, owned-source, graph and support checks passed; catalogue71 passes. '
            'Final delivery and local commit precede RELEASE_lone_lowering_eligibility_v1. Surviving context and pass19 remain to resolve; no new erosion admitted.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-305: original lowering eligibility narrows the height dependency envelope

Contract122/SI-304 was committed as031e064b0b10a0fb275b6f09be0650d296808122 and its release338 asa048ba0a1cf6c0d252f032fa7ca03911c21b024f. The same live controller progressed to361/600; the new cooperative boundary acknowledged362 with no active worker. No erosion restart or altered numerical policy occurred.

The original lowering block writes only transient upland/follower cells in dom, excludes every lone footprint, and further excludes pass release/crest cells and zero weights. A maximal-domain bound therefore comprises positive-upland source cells plus complete hill footprints touching that core within three pixels, with class5 excluded. Taking dom true everywhere is deliberately conservative; actual protection, pass exclusions, distance/noise weights and height-dependent branch conditions are not used to discard any dependency. The fixed point still retains full centered/general cone, fill and ring windows, including Gaussian context and the fill's full-window maximum. It must not be read as complete finite-order numerical equivalence.

The producer uses a seven-cell maximum filter for the touching-hill upper set. The independent verifier executes the unedited original UM and hill-touch statements (three iterations of eight-neighbour dilation), verifies the source assignment chain for upl_tr, and checks every one of7,098,556 owned class/upland-source values against the global source. All5,318,830 actual owned transient nonlone cells are inside the upper set: zero omissions. It independently reconstructs node masks by coordinate predicates and closes their directed read/write graph, then compares every saved mask, all counts, component/group identities and missing pass records. All13 checks pass. No bounded numerical attempt failed in this milestone. Initial shell/source-view attempts used an incompatible path separator or incomplete/out-of-range arguments; they returned without changing files or executing terrain and were corrected to native paths and valid saved-reader arguments.

The refined upper envelope contains12,379,258 potential height reads, down from17,970,999:5,591,741 rectangular-only cells removed. Its1,548,962 reads beyond the initial support comprise a total partition of7,098,556 owned cells,2,991,478 covered unowned held cells,1,365,613 other covered unowned cells and923,611 outside the126 preparation crops. The graph selects206 lones (28 beyond the initial178), passes1–19, three additional range components,203 hill components,31 combined stamps and13 potential upland groups. Pass19 remains missing; pass20 no longer enters this narrowed dependency graph, but its previously verified original record remains retained. These are still potential dependencies, not permission for new erosion or a claim that every touched component must run.

Build{s['build_seconds']:.3f}s, verification{s['verification_seconds']:.3f}s; both bounded jobs finish with zero active processes. The retained packed eligibility/support payload is{s['payload']['bytes']} bytes. Catalogue71 verifies{catalogue['summary']['asset_count']} assets /{catalogue['summary']['bytes']} bytes, including all7,291 previous assets and Region121 states338–361. The previous conservative maps, failed checker and fix remain intact. Original inputs, accepted geography and resource policyv4 are unchanged. Final delivery/local commit precedes release362.

Next resolve surviving context and pass19 using original source/state, refine actual masks and finite ordered phase dependencies where justified, and retain global normalized lowering noise. Do not fill missing evolved heights with source values. Four terminal schedules/native returns, raw assembly, complete fitting state, original whole fits, downstream terrain joins, author plates and hydrology are still required. This milestone is concrete progress; the active goal is not complete and no author decision is pending.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:
    f.write(('\n\n## 16 October: narrower lone lowering dependency envelope\n\nContract123/SI-305. Original maximal-domain eligibility and all owned source values verified; 13 checks pass, 5,591,741 impossible rectangular height reads removed. Pass19 and full numeric context remain unresolved. Catalogue71 passes. Controller21708 held before362; final delivery/local commit precedes release. No new erosion or changed geography admitted.\n').encode('utf-8'))
print(json.dumps(dict(contract=123,audit='SI-305',assets=catalogue['summary']['asset_count'],next_step=362)))
