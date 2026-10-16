"""Record exact saddle-state completion and conservative full-region dependencies."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='uncovered_postsaddle_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==405
sr=ref(E+'carrand_context_growth_summary_v1.json');s=read(sr['path']);pc=s['post_saddle_counts'];dc=s['dependency_counts']
assert s['passed'] and dc['active_unowned_cells']==504803 and dc['additional_initial_regions']==52 and pc['post_saddle_domain_cells']==419546
for k in ('post_saddle','post_saddle_verified','candidate','verification','post_saddle_payload','payload'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_context_growth_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v19')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==7732
flat=E+'carrand_data_preservation_v75.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v126.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='Recovered923611 source coordinates now have verified original post-saddle state/global casts. Pass19 integration gives419546 domain cells; combined with85257 covered active cells, all504803 unowned active identities map to52 additional complete initial source regions. Their conservative pre-physical domain totals1374641 cells and contacts passes19/21/22. Actual component closure and erosion admission remain unproven. Region121 completed404/600, held before405 pending committed delivery. Whole preparation/fitting, downstream terrain and hydrology remain unfinished.'
new['context_post_saddle_dependencies_v127']=dict(summary=sr,post_saddle=s['post_saddle'],post_saddle_verified=s['post_saddle_verified'],
    candidate=s['candidate'],verification=s['verification'],payload=s['payload'],post_saddle_payload=s['post_saddle_payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_context_growth_delivery_v1.json',post_saddle_counts=pc,dependency_counts=dc,
    actual_growth_component_closure=False,new_erosion_admitted=False,full_driver_prepared=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['context_post_saddle_dependencies_v127']['context_ownership_scope']=ref(P+'carrand_context_ownership_scope_v1.json')
new['next_work'][0]='After final delivery/local commit release HOLD_uncovered_postsaddle_v1 at Region121 step405. Use verified recovered post-saddle state and exact504803 active unowned identities. Resolve finite ordered fitting requirements, whole-group statistics and actual source/physical/saddle closure for52 conservatively mapped initial regions (1374641 pre-physical domain cells); held contacts19/21/22, with21/22 outside the earlier height envelope. No source-region bound automatically admits erosion. Keep full raw computational context separate from the existing7098556 target cells; raw context must not automatically reseed the fitting-height envelope or expand target ownership. Preserve current126 owners and complete their four terminal schedules/returns while preparing the remaining numerical context.'
new['next_work'][-1]='Catalogue75 verifies all7732 prior assets plus recovered post-saddle fields, exact context dependency identities and Region121 states395–404. Every original source/approved geography remains unchanged; later checkpoints enter the next catalogue. This verifies retained local integrity, not independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v127.json',new)
status=('**Current Saral integration:** [Contract v127](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v127.json>) '
    'binds verified recovered post-saddle state and all 504,803 active unowned context identities. These map to 52 additional original source regions; actual component closure and any extra erosion remain to be proved. '
    'Region 121 completed 404/600; chain v3 is held before 405 pending committed delivery. Whole preparation, fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v74]','[integrity catalogue v75]').replace('/carrand_data_preservation_v74.json>) govern continuation','/carrand_data_preservation_v75.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text=('**Runtime follow-up:** Contract127/SI-309. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 405. '
            'Recovered saddle state, original casts, independent global topology and graph checks pass; catalogue75 passes. Final delivery and local commit precede RELEASE_uncovered_postsaddle_v1. '
            'The52-region dependency bound is not extra erosion admission. Complete actual preparation and ordered dependencies next; no author decision is pending.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-309: recovered post-saddle state and complete active-context source-region dependencies

The previous goal turn made progress: contract126/SI-308 committed as2674660bd4ac17f4d74f259aa733975013af0eda, release395 as43e96921dc536a9027f3de8b45ab44a588a66500. The same controller was reobserved live and advanced through404/600, then acknowledged uncovered_postsaddle_v1 before405. Numeric work stayed serial under policyv4.

All60 recovered source columns agree byte-for-byte at16812 coordinates overlapping the previously verified original pass19 source. The new sparse post-saddle dataset uses the verified original pass19 state and the original full-sheet dtype casts everywhere else, preserving all unchanged source fields and retaining raw authoritative source targets separately. Independent verification executes the original nine casting statements and replays the complete unchanged saddle block from original source/noise/donor inputs, then gathers the sparse coordinates independently. Every resulting field, dtype and mask is exact; no erosion owner is added.

The923611 recovered coordinates contain419546 post-saddle domain cells:1534 domain cells added and46 removed relative to raw source. Actual masks retain1536 released cells,69 crest cells,46 spur cells and2074 approach-uplift cells. These counts distinguish all released-mask cells from newly admitted domain cells; two released cells were already in the raw domain. Physical fixed controls are disjoint from saddle changes. This completes the saddle phase only, not transient preparation or evolved heights.

Combining the419546 recovered post-saddle cells with85257 previously prepared active unowned cells gives504803 exact, unique, unowned active coordinates. Full original initial-source topology is reproduced by radius-four disk dilation and eight-neighbour component labeling, including every recorded component bbox, first identity and count. The independent verifier builds that support using whole-sheet Euclidean distance instead and reproduces all memberships.995 newly released pass cells lie outside any original dilated source component; all such cells are original pass releases and are explicitly retained rather than dropped or assigned invented component IDs.

The exact direct mapping reaches52 additional original source regions, none of the current126 owner regions. A conservative region/pass graph closure reaches the same52 regions, with complete original domain total1374641 cells. Contacts include passes19,21,22. Passes21/22 were outside the earlier refined height-read envelope; they appear here through complete source-region context, not a contradiction of the earlier19-pass record coverage. Original physical exclusions and actual saddle effects can split/join these source components. This remains a dependency bound: it neither proves actual growth closure nor admits52 new erosion runs. Whole fitting-group statistics and finite ordered dependency requirements still need resolution before any new ownership/erosion is registered. The explicit context-ownership scope profile keeps complete raw computation regions separate from the current7098556 registered fitting targets. Completing a raw context region must not itself reseed the height envelope or promote all its cells to new fitting targets; any target expansion needs explicit dependency evidence and a new bound contract. This prevents circular widening without narrowing the author goal.

Required initial IDs: {', '.join(str(x) for x in s['additional_initial_regions'])}. Complete bbox/buffer records and group membership are retained in carrand_context_growth_dependencies_v1; the sparse mapping payload is{s['payload']['bytes']} bytes. Recovered post-saddle payload is{s['post_saddle_payload']['bytes']} bytes. Four numeric jobs pass{s['independent_checks']} independent checks, total{s['total_successful_numeric_seconds']:.3f}s, peak{s['peak_memory_bytes']} bytes; all end with zero active processes. No failed numeric attempt occurred in this milestone.

Catalogue75 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all7732 prior assets and Region121 states395–404. Original source inputs, accepted lake/river/Falls geography and all previous checkpoints remain unchanged. Final delivery/local commit precedes release405. This is retained local integrity verification, not an independent backup.

Next resolve actual whole source/physical/saddle preparation and finite ordered fitting dependencies for the identified regions, including original21/22 effects where required. Preserve global noise/statistics and complete group membership before extra erosion admission. Continue current terminal schedules/returns, then complete full numerical state, original whole fitting, receiving-water/land joins, integrated author plates and physical hydrology. The full goal remains active; no new author decision is required.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: recovered saddle phase and active-context region dependencies\n\nContract127/SI-309. Original saddle/cast replay and independent global topology/graph checks pass.504803 active unowned coordinates map to52 conservatively required source regions;1374641 original domain cells, possible pass contacts19/21/22. No new erosion admitted. Catalogue75 passes. Controller21708 held before405 pending committed delivery/release. Full actual preparation, fitting and hydrology remain unfinished.\n').encode('utf-8'))
print(json.dumps(dict(contract=127,audit='SI-309',assets=cat['summary']['asset_count'],next_step=405)))
