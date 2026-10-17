"""Preserve expanded raw equations and original saddle state in contract131."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN
TAG='growth_raw_context_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==450
sr=ref(E+'carrand_growth_expanded_context_summary_v1.json');s=read(sr['path']);assert s['passed'] and s['component_witness_bytes_unchanged']
metadata,_=passed('carrand_growth_expanded_context_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v23')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==8552
flat=E+'carrand_data_preservation_v79.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v130.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All52 expanded raw source contexts/11206833 cells assembled and independently verified, including every fresh-ring physical/source and separate lake-ID equation. All original intersecting saddle effects carried and independently verified. Component witness byte-identical to previous52 candidates/1377734 cells. Existing126 fitting targets unchanged. Region121 completed449/600, held before450 pending committed delivery. Whole nonlocal operands, original native transient preparation and working-grid admission remain before additional context erosion; fitting, joins and hydrology unfinished.'
new['verified_expanded_context_v131']=dict(summary=sr,controls=s['controls'],witness=s['component_witness'],metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_growth_expanded_context_delivery_v1.json',expanded_source_and_saddles_verified=True,full_driver_prepared=False,new_erosion_admitted=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release at Region121 step450. Use the52 verified expanded post-saddle contexts to prove whole stamp/group operands, global noise/statistics, nearest donors and sufficient composed finite support. Bind actual candidate_growth_own for native preparation without destroying retained initial saved_own masks or promoting new fitting targets. Complete original native transient preparation, then working-grid/resource admission and context erosion. Continue current terminal schedules, whole ordered fitting, joins, author plates and hydrology.'
new['next_work'][-1]='Catalogue79 verifies all8552 prior assets plus expanded raw/source/saddle arrays, independent topology witness and Region121 states444–449. Original sources and approved geography unchanged. Later immutable receipts govern runtime. Local integrity is not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v131.json',new)
status=('**Current Saral integration:** [Contract v131](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v131.json>) binds52 verified expanded source contexts (11,206,833 cells), original saddle state and unchanged computational component identities. Existing fitting targets stay fixed. Region121 completed449/600; chain v3 is held before450 pending committed delivery. Nonlocal operands, native preparation, further erosion, whole fitting, joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;data=p.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v78]','[integrity catalogue v79]').replace('/carrand_data_preservation_v78.json>) govern continuation','/carrand_data_preservation_v79.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text='**Runtime follow-up:** Contract131/SI-313. Controller21708 / FILETIME134366516296682302 is held before Region121 step450. All52 expanded raw contexts and original saddle state pass; catalogue79 passes. Final delivery/local commit precedes release. Complete nonlocal operands and original native preparation next; no author question pending.'
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    p.write_bytes(data.encode('utf-8'))
note=f'''

## SI-313: expanded physical source contexts and exact original saddle state

The prior turn made numerical progress: contract130 and release444 were committed as2d691eaf047d9352930b30f3d9690f8cc9170b23 andc6840a8c3961e9cebaa730b13d1e78bc60dfc84a. Live controller21708 advanced through449/600; a cooperative hold acknowledged before450 without interruption. Serial work remains under policyv4:12GB,1800seconds,4core maximum, no concurrent numerical jobs.

All52 expanded source contexts were assembled from the retained original complete buffers and296 surrounding tiles. Their11,206,833 cells retain the original1,374,641 initial source-mask cells. The post-saddle candidate controls remain separately bound, avoiding premature reuse of their changed masks as raw source ownership. Header-based conservative allocation estimate was6,537,042,932 bytes, below12GB. Raw payloads total{s['raw_counts']['payload_bytes']} bytes.

The existing complete source assembler and independent verifier were adapted with reversible source substitutions only: fresh names, the current export-plan reference and exact new source count. Source arithmetic and the physical verifier were unchanged. Every assembled field was exhaustively reconstructed by global native indices; every original source-buffer value and ownership mask matched. Fresh rings additionally replayed physical water/island fields, bank/valley masks and targets, datum carry, relative source fields, inner-bank protection/routing and separate lake identities. All{s['raw_counts']['independent_checks']} regional checks passed, including disjoint initial source ownership. These are full regional array checks, not sampled visual agreement.

The expanded sources were then registered without rewriting their arrays and passed through the existing original ordered saddle provider transfer. Every intersecting support was carried: region172/pass1,195/passes19,20,21,22 and217/pass19. All corresponding raw-source fields matched the verified original provider byte-for-byte before transfer. Other context cells retained original global casts and neutral saddle fields. Initial source masks stayed saved separately from candidate_growth_own.

The independent saddle proof executes the original cast/domain AST and uses separate global-index gathers plus integer-disk morphology and omitted-source support clearance. Expanded raw payloads already contain their PRE-saddle domain; the verifier therefore routes that one field through its unchanged original before/after AST replay instead of incorrectly requiring it unchanged. This representation adjustment is documented with exact reverse-source proof; no numerical rule or topology gate was relaxed.

All{s['field_checks']} source/saddle field checks and{s['checks']} component checks passed. Expanded post-saddle arrays total{s['post_saddle_counts']['payload_bytes']} bytes. The52 actual components still contain1,377,734 cells, cover every504,803 required active context identity once, and overlap no existing fitting target. The sparse component witness is byte-identical to the prior verified witness ({s['component_witness']['sha256']}); minimum omitted-source clearance is{s['minimum_omitted_source_clearance_cells']} cells. Expanding preparation context has not enlarged computational ownership or the126 fitting targets.

All four numerical jobs passed, taking{s['total_numeric_seconds']:.3f} seconds total with peak{s['peak_memory_bytes']} bytes. No numerical failure or retry. Catalogue79 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes, including all8,552 prior assets and Region121 states444–449. All original arrays, failures, checkpoints, controls and approved geography remain retained unchanged. Final delivery/local commit precedes release450.

Still required: prove complete whole-stamp/group operands, global moments/noise, nearest donors and composed finite support; original native transient preparation with the verified actual candidate mask; working-grid/resource admission and additional context erosion; four existing terminal schedules and returns; complete ordered fitting, land-water joins, author review plates and hydrology. This milestone verifies expanded source/saddle inputs, not finished terrain. The full goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: expanded raw contexts and original saddle state\n\nContract131/SI-313:all52 expanded contexts/11,206,833 cells independently verified, original saddle effects carried, computational topology witness byte-identical. Catalogue79 preserves all prior8,552 assets. Controller21708 held before450 pending final delivery/local commit/release. Nonlocal operands and original native preparation remain next; policyv4 unchanged.\n').encode('utf-8'))
print(json.dumps(dict(contract=131,assets=cat['summary']['asset_count'],next_step=450)))
