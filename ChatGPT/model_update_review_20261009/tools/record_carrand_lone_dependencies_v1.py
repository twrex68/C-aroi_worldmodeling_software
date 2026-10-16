"""Record conservative original spatial bounds without claiming full fit closure."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='lone_spatial_dependencies_v1';identity=held(TAG)
assert identity['next_task']['region']==121 and identity['next_task']['step']==338
sr=ref(E+'carrand_lone_spatial_dependencies_summary_v1.json');s=read(sr['path'])
assert s['passed'] and s['global_lones']==252 and s['selected_lones']==238 and s['missing_pass_records']==[19]
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload','failed_verifier','signature_fix'):assert ref(s[k]['path'])==s[k]
metadata,mr=passed('carrand_lone_dependencies_metadata_v1')
preserved,pr=passed('carrand_bounded_preservation_v14');catalogue=read(preserved['result']['control']['path'])
assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7246
flat=E+'carrand_data_preservation_v70.json'
with (ROOT/flat).open('xb') as f:
    f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v121.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='Original geometry bounds independently checked for all252 global lones. A conservative lone/pass rectangular fixed point selects238 lones (60 beyond the prior178),20 pass frames including unassembled pass19, and17,970,999 potential read cells. This is an upper dependency envelope, not a decision to grow every touched cell. Refine original eligible write masks/read stencils and finite operation ordering before admitting new erosion. Region121 completed337/600; chainv3 held before338 pending committed delivery. Original pass records, owned columns and prior outputs retained. Full numerical context, terminal raw surfaces, whole fitting, integrated terrain and hydrology remain unfinished.'
new['lone_spatial_bounds_v122']=dict(summary=sr,candidate=s['candidate'],verification=s['verification'],payload=s['payload'],
    failed_verifier=s['failed_verifier'],signature_fix=s['signature_fix'],metadata=metadata['result']['control'],preservation=ref(flat),
    controller=identity,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_lone_dependencies_delivery_v1.json',
    conservative_upper_envelope_only=True,additional_growth_admitted=False,complete_all_operator_closure=False,
    complete_numeric_context=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_lone_spatial_dependencies_v1 and resume Region121 at338. Refine the verified conservative lone/pass envelope with original eligibility masks, real read stencils and finite ordered phases before admitting extra growth or full-component/group fits. Investigate pass19 and newly touched source/context only where those dependencies survive. Preserve rounded versus full cone-radius semantics, actual global ordering and full-sheet normalized lowering noise. Then complete true numerical fitting state and terminal raw schedules/assembly, qualify and execute the original fitting packet and downstream hydrology.'
new['next_work'][-1]='Catalogue70 verifies all7,246 prior assets plus the new spatial support arrays and Region121 states316–337. The failed v1 verifier, exact missing-argument diagnosis, v2 fix and all previous failures remain retained. Original inputs and approved geography are unchanged. Later checkpoints enter the next catalogue; integrity verification is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v122.json',new)
status=('**Current Saral integration:** [Contract v122](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v122.json>) '
    'binds verified original spatial bounds for all 252 lone mountains. The conservative influence envelope exposes additional context, including pass 19; actual eligibility and read stencils must refine it before any extra erosion is admitted. '
    'All previous columns, pass records and terrain checkpoints remain preserved. Region 121 completed 337/600; chain v3 is held before 338 pending committed delivery. '
    'Complete numerical context, whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v69]','[integrity catalogue v70]').replace('/carrand_data_preservation_v69.json>) govern continuation','/carrand_data_preservation_v70.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract122/SI-304. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 338. '
            'Conservative lone/pass bounds and independent original-prefix/graph checks pass; failed verifier v1 and corrected v2 are retained. Catalogue70 passes. '
            'Final delivery and local commit precede RELEASE_lone_spatial_dependencies_v1. Refine potential dependencies before admitting additional growth; whole fitting remains unperformed.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-304: original lone spatial bounds and the remaining context question

The previous turn completed original pass record reconstruction/replay and catalogue69, committed as00955b58b3e8a8948584e262136a6f5df5dd926f and released at316 as364160fc3c13e171234ab87519d57677d408451a. That was progress. This turn verified the same controller live and allowed Region121 to complete337/600 before the lone_spatial_dependencies_v1 boundary. The first build admission preceded ACK creation and failed closed; a live process/status observation showed the step completed, then ACK and quiescence passed. No erosion was interrupted or restarted.

The producer inventories all252 global lone footprints at original native metric coordinates. It retains the original5km ring rule, centered-cone window, later cone/fill window, and lowering window. The centered cone uses the full equivalent radius; later cones use the radius rounded to0.01km by lone_checks. The lowering source window uses max(15km,3 times equivalent radius), its original1.3 padding multiplier and native edge clipping. These are existing algorithm bounds, not new terrain dimensions. All-protected cases and height-dependent branches are deliberately not used to remove potential dependencies in this upper envelope.

Starting with the current10,830,296 owner/complete-component/texture support cells and178 selected lones, the conservative rectangular fixed point selects238 lones and20 pass frames. Its17,970,999 potential read cells include7,140,703 newly covered cells;7,098,556 are existing owners,3,716,704 are covered unowned cells held in every covering preparation,2,392,922 are other covered unowned context, and4,762,817 lie outside the126 preparation rectangles. It touches five additional range components,597 hill components,65 combined range/lone components and24 potential upland groups. Pass19 lacks a restored fitting record; passes21/22 remain outside this envelope. These counts are explicitly an upper dependency envelope, not proof that every touched cell affects the result or needs erosion. Original write eligibility, actual read stencils and finite ordered stages must refine this before new numerical ownership is admitted. No new erosion region is admitted here.

The verifier uses unedited geometry-only prefixes extracted from the original driver on every real component size, plus an independent directed-graph closure (rather than the producer's evolving raster support). Every saved mask, native/radius rule, support count, additional component/group identity and missing pass record is checked. Its first bounded attempt stopped with TypeError: lp_cone() missing required reason_. That argument is part of the original function signature but is not read by its extracted geometry prefix. The original failed source/receipt are preserved unchanged; v2 supplies the explicit string extent-proof, with a structural check that it cannot change any geometry arithmetic. The corrected independent job passes all11 checks. Failure, diagnosis and fix are retained under carrand_lone_verifier_signature_fix_v1.json; this was a checking-interface failure, not a terrain failure.

Inventory {s['build_seconds']:.3f}s; corrected verification {s['verification_seconds']:.3f}s. Every job finishes with zero active processes. The retained support container is{s['payload']['bytes']} bytes. Catalogue70 verifies{catalogue['summary']['asset_count']} assets /{catalogue['summary']['bytes']} bytes, including all7,246 previous assets, this container and Region121 states316–337. Original input hashes remain unchanged. Final delivery/local commit precedes release at338.

Next refine the upper envelope, preserving the source's actual ordered ring/cone/lowering/fill/second-pass interactions and full-sheet normalized lowering noise. Do not silently use source elevations as missing evolved context, independently fit disconnected windows, or treat these conservative rectangular bounds as mandatory new terrain scope. Complete numerical context, the four terminal raw schedules/native returns, original whole fitting, downstream terrain integration, author review plates and connected hydrology remain unfinished. No geography decision is currently required; the goal stays active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:
    f.write(('\n\n## 16 October: original lone spatial dependency bounds\n\nContract122/SI-304. All252 original lone bounds verified; conservative closure exposes60 additional potential lone dependencies and pass19. No new erosion admitted. Failed verifier v1 retained; corrected signature v2 passes. Catalogue70 passes. Controller21708 held before338; final delivery/local commit precedes matching release. Refine actual eligible read/write support and finite ordering next.\n').encode('utf-8'))
print(json.dumps(dict(contract=122,audit='SI-304',assets=catalogue['summary']['asset_count'],next_step=338)))
