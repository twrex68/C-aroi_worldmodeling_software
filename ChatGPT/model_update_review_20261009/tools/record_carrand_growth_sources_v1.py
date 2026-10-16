"""Record complete computational source arrays, preservation and remaining work."""
import copy
import json
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

TAG='growth_source_v1';state=held(TAG);assert state['next_task']['region']==121 and state['next_task']['step']==425
sr=ref(E+'carrand_growth_sources_summary_v1.json');s=read(sr['path']);c=s['counts']
assert s['passed'] and c['regions']==52 and c['source_cells']==6291273 and c['context_candidate_cells']==1374641
for k in ('candidate','source_plan_verified','verification'):assert ref(s[k]['path'])==s[k]
metadata,_=passed('carrand_growth_sources_metadata_v1');preserved,_=passed('carrand_bounded_preservation_v20')
cat=read(preserved['result']['control']['path']);assert cat['passed'] and not cat['failures'] and cat['summary']['prior_assets_checked']==7754
flat=E+'carrand_data_preservation_v76.json'
with (ROOT/flat).open('xb') as f:f.write((ROOT/preserved['result']['control']['path']).read_bytes());f.flush();os.fsync(f.fileno())
oldpath=P+'carrand_system_contract_v127.json';old=read(oldpath);new=copy.deepcopy(old);new['supersedes']=ref(oldpath)
new['status']='All52 computational source regions have complete independently verified pre-saddle source arrays:6291273 buffer cells,1374641 candidate domain cells,202 original source tiles. All existing126 fitting target regions/7098556 cells remain unchanged. Region195 retains explicit original pass19/21/22 dependencies. Actual post-saddle growth closure, transient preparation and extra erosion admission remain unfinished. Region121 completed424/600 and is held before425 pending committed delivery; whole fitting, terrain joins and hydrology remain unfinished.'
new['complete_computational_sources_v128']=dict(summary=sr,source_plans=s['candidate'],source_plans_verified=s['source_plan_verified'],complete_sources=s['verification'],
    source_counts=c,held_pass_regions=s['held_pass_regions'],ownership_scope=ref(P+'carrand_context_ownership_scope_v1.json'),metadata=metadata['result']['control'],
    preservation=ref(flat),controller=state,boundary_ack=ref(CHAIN+'ACK_'+TAG+'.json'),final_delivery_required=E+'carrand_growth_sources_delivery_v1.json',
    complete_numeric_source_serialized=True,new_erosion_admitted=False,actual_growth_component_closure=False,full_driver_prepared=False,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False)
new['next_work'][0]='After final delivery/local commit release HOLD_growth_source_v1 at Region121 step425. Use the complete52-region source packs; carry verified pass19 and reconstruct original21/22 effects for195, close actual source/physical/post-saddle components, and complete original transient preparation/global operands with working-grid/resource proofs before additional computation-only erosion. Do not reseed the fitting envelope or expand the existing126 target regions/7098556 target cells from full raw context. Continue the four current terminal schedules/returns and resolve ordered fitting/group dependencies.'
new['next_work'][-1]='Catalogue76 verifies all7754 prior assets plus complete context-source arrays and Region121 states405–424. Original inputs, accepted geography, failed setup evidence and every prior checkpoint remain preserved. Later checkpoints enter the next catalogue; this is retained local integrity, not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k]
save(P+'carrand_system_contract_v128.json',new)
status=('**Current Saral integration:** [Contract v128](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v128.json>) '
    'binds complete verified source arrays for all 52 computational context regions: 6,291,273 source cells and 1,374,641 candidate domain cells. Existing fitting targets remain unchanged. '
    'Region 121 completed 424/600; chain v3 is held before 425 pending committed delivery. Original pass effects, transient preparation, whole fitting, terrain joins and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;data=path.read_bytes().decode('utf-8')
    data,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,data);assert n==1
    data=data.replace('[integrity catalogue v75]','[integrity catalogue v76]').replace('/carrand_data_preservation_v75.json>) govern continuation','/carrand_data_preservation_v76.json>) govern continuation')
    if name=='HANDOFF_CARRAND_PILOT.md':
        text=('**Runtime follow-up:** Contract128/SI-310. Controller 21708 / FILETIME 134366516296682302 is held before Region 121 step 425. '
            'All 52 complete source packs pass 8,064 checks; catalogue76 passes. Final delivery and local commit precede RELEASE_growth_source_v1. '
            'Region195 retains passes19/21/22 for original saddle preparation. No extra erosion or target expansion is admitted; no author decision is pending.')
        data,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:text,data);assert n==1
    path.write_bytes(data.encode('utf-8'))
note=f'''

## SI-310: complete computational source arrays for all 52 additional regions

The previous contract127 milestone committed as1286f22f9523b845e2868eb962d831dd427efc58 and release405 as3206254b5a8707a66fb9c53f9b17905eac94a685. The live controller advanced through424/600 and acknowledged growth_source_v1 before425 without interrupting a numerical job. Work remained serial under policyv4 (4 affinity slots,12GB,1800seconds/job,256MiB output; no automatic retry).

The52 source-region candidates were rebuilt from complete original source components, then checked against all approved native bank/valley and physical water/island controls. All1374641 candidate domain cells remain after physical exclusions. Independent integer-disk grouping, separately batched physical queries and direct original control-pack membership reproduce every mask.735 plan checks pass. All candidate masks are disjoint from the existing fitting owners. The context-ownership scope remains bound:126 target regions and7098556 target cells, with no automatic target promotion or envelope reseeding.

All6291273 source-buffer cells were exported in202 tiles across26 serial jobs. These retain the complete60-field raw exports and all original native coordinates. The complete region assemblies preserve the driver's20 primary source fields plus physical/control fields needed by the original preparation. All52 complete arrays remain separate. Source exports total151946437bytes; assembled region payloads total74195942bytes. No source or earlier array was overwritten or deleted.

The unchanged verify_carrand_fit_region_source_v5 independently replays full source equations, absolute datum carry, relative fields, native land targets, bank/valley membership, fixed water/island semantics, separate lake identities, positive source-domain grouping and all prior overlap. It passes7268 source checks. The final inventory binds all52 region proofs and hashes, every202 source tile exactly once, all counts, unchanged target scope and pending saddles. Total checks including independent plan and collection checks:8064. These are completed pre-saddle source arrays, not evolved terrain heights or full transient preparation.

Region195 contains1044422 candidate domain cells within5107614 source-buffer cells and retains held passes19/21/22. The other51 source components have no direct held-pass dependency in their source plan; wider preparation context must still be checked. Pass19 already has verified original state;21/22 still need original source/geometry/noise/donor replay where retained by actual closure. Post-saddle component splits/joins, transient preparation/global operands, finite ordered fitting requirements and bounded extra erosion admission remain pending. Existing126 fitting owners are unchanged.

Resource preflight reads original source-field declarations and NPY headers without loading arrays. It estimates7049672768bytes for the largest verification, using fourfold assembled/prior workspace plus2GiB. Measured compressed exports put195 in its own verification job;33 earlier and18 later regions are separate batches. Actual peak across the32 successful numeric jobs is{s['peak_memory_bytes']}bytes. Total successful numeric time{s['total_successful_numeric_seconds']:.3f}seconds. The largest source verification completed in114.386seconds. Every job ended with zero active processes.

Issue/fix: the first metadata-only profile builder omitted mandatory native_source and geometry prerequisite references when constructing a fresh list. Policy validation rejected it before a numerical worker or output was created. The original builder and unadmitted dependency manifest are retained. Fresh v2 profiles restore both original bound gates with unique additional stages; source formulas and policy remain unchanged. No numerical job failed. A quoted read-only rg command also hit Windows shell quoting errors; subsequent inspection used simple arguments/file reads and changed no data.

Catalogue76 verifies{cat['summary']['asset_count']}assets/{cat['summary']['bytes']}bytes, including all7754 prior assets, new source arrays, and Region121 states405–424. Original inputs and approved geography remain unchanged. Final delivery/local commit precedes release425. This proves retained local integrity, not independent backup.

Next: apply/reconstruct the original held-pass effects and close actual components, then complete original preparation and any admitted context erosion while preserving global operands and the existing target scope. Continue current terminal schedules/returns, whole fitting, receiving-water/land joins, integrated author review plates and hydrology. The overall goal remains active; no new author decision is required.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write(('\n\n## 16 October: complete computational source arrays\n\nContract128/SI-310. All52 source regions/6291273 source-buffer cells independently verified;8064 checks pass. Existing fitting targets unchanged. Region195 retains original pass19/21/22 dependencies. Catalogue76 passes. Controller21708 held before425 pending committed delivery/release. Actual post-saddle closure, transient preparation, fitting, terrain joins and hydrology remain unfinished.\n').encode('utf-8'))
print(json.dumps(dict(contract=128,audit='SI-310',assets=cat['summary']['asset_count'],next_step=425)))
