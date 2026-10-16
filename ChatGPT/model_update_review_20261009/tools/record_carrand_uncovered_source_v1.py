"""Bind completed current-source coverage and its remaining preparation boundary."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='uncovered_source_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==395
sr=ref(E+'carrand_uncovered_source_summary_v1.json');s=read(sr['path']);c=s['counts']
assert s['passed'] and s['source_coverage_complete'] and c['source_coordinates']==923611 and c['source_fields']==60
for k in ('candidate','verification','candidate_receipt','verification_receipt','payload','plan','plan_receipt','failed_export','reference_schema_fix'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_uncovered_source_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v18')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==7400
flat=E+'carrand_data_preservation_v74.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v125.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All923611 previously uncovered context coordinates now have60 exact current-source columns from155 paired patches/15 independently verified batches. Source gap closed, preparation/evolved-state gap remains. Raw source domain418058 cells, including14731 in pass19 context;16640 total coordinates intersect that pass. All source and separate lake/physical rules verified. Region121 completed394/600, held before395 pending committed delivery. Whole fitting, downstream terrain and hydrology remain unfinished.'
new['uncovered_source_v126']=dict(summary=sr,candidate=s['candidate'],verification=s['verification'],payload=s['payload'],
    metadata=metadata['result']['control'],preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),
    final_delivery_required=E+'carrand_uncovered_source_delivery_v1.json',counts=c,source_coverage_complete=True,
    prepared_coverage_complete=False,new_erosion_admitted=False,complete_all_operator_closure=False,complete_numeric_context=False,
    whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_uncovered_source_v1 at Region121 step395. Source coverage is now complete for all923611 formerly missing coordinates; retain all60 fields and paired patch contexts. Apply existing original pass19 state at16640 contacting coordinates with original casts. Resolve transient preparation/global operands and finite ordered/evolved-state dependencies for418058 raw-domain cells and the earlier85257 active unowned cells. Do not treat source-domain counts as automatic new growth ownership or source starts as evolved terrain. Finish terminal returns, numerical state and original fitting before downstream stages/hydrology.'
new['next_work'][-1]='Catalogue74 verifies all7400 prior assets plus paired source patches, sparse source columns and Region121 states385–394. The failed first exporter and source-equivalent reference-schema repair are retained. Original inputs and accepted geography are unchanged; later checkpoints enter the next catalogue. This is local integrity verification, not independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v126.json',new)
status=('**Current Saral integration:** [Contract v126](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v126.json>) '
    'closes the source-data gap: all 923,611 formerly uncovered coordinates now have 60 exact source fields, verified across 155 paired patches. Source preparation and evolved-state requirements remain; these are not completed terrain heights. '
    'Region 121 completed 394/600; chain v3 is held before 395 pending committed delivery. Whole fitting, integrated terrain and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v73]','[integrity catalogue v74]').replace('/carrand_data_preservation_v73.json>) govern continuation','/carrand_data_preservation_v74.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text=('**Runtime follow-up:** Contract126/SI-308. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 395. '
            'All15 source batches and exact923611-coordinate collection pass; catalogue74 passes. Final delivery and local commit precede RELEASE_uncovered_source_v1. '
            'Raw source coverage is complete; post-saddle/transient preparation and evolved context remain. No author decision is pending.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-308: all missing current-source coordinates recovered and independently verified

The prior goal turn made concrete progress: contract125/SI-307 committed as54bfe2f23d22214bfa1dd7d094af76d2b94327dd, release385 as1b2da872439c504d5b0437b9ed58d7858b5d1ddd. Current controller21708 was reobserved live, advanced through394/600 and acknowledged uncovered_source_v1 before395. All auxiliary work was serial at that quiescent boundary.

The exact remaining source plan uses155 pairs of distinct enclosing rectangles, batched into15 jobs of at most180000 exported cells. The original final-source reader has a34-cell halo here; the largest query is40000 cells, below its300000-cell bound. Both enclosing exports retain source values; no crop edge is turned into an outlet. Combined exports contain{s['paired_export_cells']} cells and{s['paired_source_bytes']} saved bytes. Every original field agrees between paired windows; independent full bank/valley targets, held inner banks, water/island controls, source carry equations and separate lake IDs pass{s['paired_physical_checks']} checks across all batches.

The assembled sparse source dataset retains all60 original fields, original dtypes and pair provenance for all923611 previously uncovered coordinates. The independent10-check verifier derives coordinates from the previous observation_count==0 mask, gathers each inner rectangle by global coordinates, checks exactly-one coverage and every saved field byte, and executes the original raw-domain AST equation. The payload is{s['payload']['bytes']} bytes, sha256{s['payload']['sha256']}. Every enclosing patch remains preserved as preparation context. Source coverage is now complete; prepared/evolved context is not.

Measured source-domain split:418058 raw-domain cells and505553 outside that domain;104622 protected cells and41149 physically fixed cells. There are16640 coordinates in a held-pass padded context, all at pass19;14731 of them are in the raw domain and403327 raw-domain cells lie outside any held-pass context. Pass19's already verified original saddle record/state must be incorporated before final domain/preparation classification. These counts do not automatically authorize new erosion ownership. The earlier85257 active unowned cells remain a separate existing-preparation dependency.

Covered active-context breakdown is also retained:42814 class4/5/6/11 cells without an upland group, plus groups10067,10098,10109,10110,20134,25106,25109. Newly recovered raw-domain source includes group0 plus10067,10106,10110,10128,25109,25118,25129,40002,40008. These are observed portions, not claims that each entire component/group is prepared or evolved. Whole-component statistics, global noise and finite ordered operator dependencies remain necessary.

Issue/fix: the first exporter stopped before any array output because canonical profile references included byte counts while the pinned terrain record used SHA-only references. Strict dictionary equality rejected identical native bank/valley controls. Exporterv5 changes only those two reference comparisons: same path/SHA, measured bytes equal the canonical reference, and any older byte count checked if present. Reversing the two assertions and removing the helper reproduces the complete original exporter source text exactly. Numerical arithmetic and source/terrain inputs are unchanged. Fresh v2 batch paths all pass. The failed receipt/worker, old exporter and explicit reference-schema diagnosis remain retained.

The33 successful numeric jobs (plan,15 export/verify pairs,collection and independent verifier) total{s['total_successful_numeric_seconds']:.3f}s, peak{s['peak_memory_bytes']} bytes, all ending with zero active processes under policyv4. Catalogue74 verifies{cat['summary']['asset_count']} assets/{cat['summary']['bytes']} bytes including all7400 prior assets, every new source patch/vector and Region121 states385–394. Final delivery/local commit precedes release395. Original source arrays and approved geography remain unchanged. This is local preservation/integrity verification, not independent backup.

Next incorporate the existing pass19 state with original dtype handling, complete original transient preparation/global operands for the newly covered source and resolve finite ordered/evolved-state dependencies. Continue the four terminal raw schedules/native returns and full raw/numerical-state assembly, original whole fitting, receiving-water/land joins, author plates and hydrology. The full goal remains active; no new author question or geography decision is required at this milestone.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: missing current-source coverage complete\n\nContract126/SI-308. All923611 missing coordinates/60 source fields recovered and independently verified across15 paired-source batches. Initial schema-reference failure retained and corrected without source arithmetic changes. Catalogue74 passes. Controller21708 held before395 pending committed delivery/release. Source coverage complete; preparation/evolved context and whole terrain remain unfinished.\n').encode('utf-8'))
print(json.dumps(dict(contract=126,audit='SI-308',assets=cat['summary']['asset_count'],next_step=395)))
