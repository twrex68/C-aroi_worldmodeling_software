"""Record exact unowned heights and the corrected erosion-domain partition."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='unowned_height_context_v1';state=held(TAG)
assert state['next_task']['region']==121 and state['next_task']['step']==385
sr=ref(E+'carrand_unowned_context_summary_v2.json');s=read(sr['path']);c=s['counts']
assert s['passed'] and c['outside_original_domain_in_every_cover']==4271834 and c['inside_original_domain_in_every_cover']==85257
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload','height_summary'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_unowned_context_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v17')
catalogue=read(preserved['result']['control']['path']);assert catalogue['passed'] and not catalogue['failures'] and catalogue['summary']['prior_assets_checked']==7368
flat=E+'carrand_data_preservation_v73.json'
with (ROOT/flat).open('xb') as f:
    f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v124.json';old=read(old_path);new=copy.deepcopy(old);new['supersedes']=ref(old_path)
new['status']='Exact unowned prepared heights agree across6,080,257 observations. Original domain equations independently classify4,271,834 covered unowned cells outside erosion and85,257 inside;923,611 remain outside preparation coverage. The earlier all-movable label is corrected to all-unprotected; no arrays changed. Region121 completed384/600, held before385 pending committed delivery. Whole numerical context, original fitting, downstream terrain and hydrology remain unfinished.'
new['unowned_height_domain_v125']=dict(summary=sr,candidate=s['candidate'],verification=s['verification'],payload=s['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_unowned_context_delivery_v1.json',counts=c,terminology_correction=s['terminology_correction'],
    new_erosion_admitted=False,complete_all_operator_closure=False,complete_numeric_context=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_unowned_height_context_v1 at Region121 step385. Use exact unowned height survey and domain classification together:4,271,834 outside-domain raw-context candidates;85,257 inside-domain cells need finite ordered/evolved-state resolution;923,611 uncovered cells need source/preparation/domain coverage. Never equate unprotected with erosion domain or substitute prepared starts for active evolved state. Complete terminal native returns, full numerical state and original fitting before downstream terrain/hydrology.'
new['next_work'][-1]='Catalogue73 verifies all7,368 prior assets plus unowned height/domain arrays and Region121 states370–384. All source inputs and accepted geography remain unchanged. The terminology issue and correction are retained in SI-307. Later checkpoints enter the next catalogue; this integrity audit is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v125.json',new)
status=('**Current Saral integration:** [Contract v125](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v125.json>) '
    'binds exact unowned prepared heights and independently verified original erosion-domain membership. Of covered context, 4,271,834 cells are outside erosion and 85,257 inside; 923,611 cells still lack preparation coverage. '
    'Region 121 completed 384/600; chain v3 is held before 385 pending committed delivery. Whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v72]','[integrity catalogue v73]').replace('/carrand_data_preservation_v72.json>) govern continuation','/carrand_data_preservation_v73.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        followup=('**Runtime follow-up:** Contract125/SI-307. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 385. '
            'Unowned height and original domain proofs pass; catalogue73 passes. Final delivery and local commit precede RELEASE_unowned_height_context_v1. '
            'Use the corrected domain partition rather than the earlier all-movable label. Full numerical context and fitting remain open; no author decision is pending.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:followup,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-307: exact unowned heights and corrected original erosion-domain classification

Contract124/SI-306 was committed asfd9764b48b01ac22bbcfcbc919668ab1c88f0e70, release370 as33c74897e9a5863dd79dcca5ca76214dd09dbb6e. The verified controller progressed through384/600, then acknowledged unowned_height_context_v1 before385 with no active numeric worker. No source or approved geography was changed.

The refined envelope requires5,280,702 unowned coordinates. All126 existing preparations supply4,357,091 distinct coordinates and6,080,257 observations. Every repeated height, ceiling, fit-reference, protection and presence value agrees exactly. The saved sparse vector retains original dtypes (lossless common promotion for ceiling/fit reference), first provider, all observation/protection/presence counts, disagreement bits and explicit NaNs for923,611 uncovered coordinates. The independent12-check verifier gathers by sorted native indices, rechecks every first-provider byte and every overlap, and matches prior independent coverage/protection masks. Pass19 source-only coverage remains separate:16,812 uncovered coordinates have source context, not completed transient preparation.

Finding/fix: the initial height-survey label all_movable_exact_height_cells was too broad. Its1,365,613 cells are unprotected, which alone does not establish original erosion-domain membership. V1 evidence is preserved; summaryv2 and contract125 explicitly supersede that terminology. No numeric values were altered.

The domain followup evaluates source class, positive uplift and enclosed-hole flags, with actual final protection and pass release/crest/spur masks. All124 retained post_saddle_domain grids agree over their complete preparation rectangles. Regions4/12 lack an explicit saved domain; both are reconstructed from original rules, and all22 global held-pass padded boxes are proven disjoint from these rectangles, so no missing saddle effect is inferred away. Every owned cell is in the reconstructed domain and prepared uplift is zero outside it. The independent11-check verifier executes the pinned original AST domain statements and independently gathers sparse global indices. Every domain overlap and source class/type/group label agrees; there are zero conflicts.

Result:4,271,834 covered unowned cells are outside the original erosion domain, comprising2,991,478 protected cells and1,280,356 unprotected cells. Their exact prepared starts are candidates for original raw context. Only85,257 covered unowned cells are inside the original erosion domain and require evolved-state/finite-ordered-dependency resolution. The923,611 uncovered coordinates remain explicitly unresolved. No additional erosion was admitted and no active prepared start is substituted for evolved terrain. These proofs do not supply every fitting operand or settle finite ordered numerical closure.

Four successful numeric jobs total{s['total_successful_numeric_seconds']:.3f}s, with peak{s['peak_memory_bytes']} bytes; all finish with zero active processes under unchanged policyv4. Height payload18,505,604 bytes; domain payload{s['payload']['bytes']} bytes. Catalogue73 verifies{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes including all7,368 prior assets and new Region121 states370–384. Final delivery/local commit precedes release385. This verifies retained local integrity, not an independent backup.

Next resolve85,257 active unowned cells and923,611 uncovered coordinates while preserving all original cone/ring/fill dependencies, globally normalized noise, separate lake geometry and source provenance. Complete the four terminal raw schedules/native returns, full raw/numerical-state assembly, original whole fitting, physical receiving-water and land joins, integrated author plates and hydrology. The full goal remains active; there is no pending design question.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: exact unowned context and domain distinction\n\nContract125/SI-307. Four height/domain jobs passed.4,271,834 outside-domain raw-context candidates;85,257 active unowned cells;923,611 uncovered cells. The prior movable label now explicitly means unprotected. Catalogue73 passes. Controller21708 held before385 pending committed delivery/release. No new erosion, resource or geography change.\n').encode('utf-8'))
print(json.dumps(dict(contract=125,audit='SI-307',assets=catalogue['summary']['asset_count'],next_step=385)))
