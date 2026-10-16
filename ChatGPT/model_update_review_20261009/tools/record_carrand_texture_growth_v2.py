"""Publish completed additional raw growth/native return after preserved validation."""
import copy
import datetime
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v2 import held,CHAIN

identity=held('texture_working_growth_v1');step=identity['next_task']['step']
assert identity['next_task']['region']==121 and step==167
names=('carrand_texture_geometry_v1','carrand_texture_fine_verify_v1','carrand_texture_growth_equivalence_v1',
       'carrand_texture_native_returns_v1','carrand_texture_native_returns_verified_v1',
       'carrand_texture_growth_metadata_v1','carrand_bounded_preservation_v8')
receipts={s:passed(s)[0] for s in names};controls={s:r['result']['control'] for s,r in receipts.items()}
docs={s:read(r['path']) for s,r in controls.items()}
geo=docs[names[0]];fine=docs[names[1]];eq=docs[names[2]];returned=docs[names[3]];proof=docs[names[4]];catalogue=docs[names[6]]
growth_path=E+'carrand_texture_growth_chain_v1/COMPLETE.json';growth=read(growth_path)
assert geo['branches']=={'rows_up':59} and geo['model_cells']==fine['model_cells']==715152
assert fine['full_resampling_verified'] and eq['exact_whole_schedule_equivalence'] and eq['maximum_float64_difference_m']==0
assert growth['passed'] and growth['all59_raw_growth_complete'] and growth['exact_published_checkpoints']==708
assert proof['passed'] and proof['raw_native_returns_verified'] and proof['native_owned_cells']==28670
assert proof['prior_native_owned_cells']==687724 and proof['combined_native_owned_cells']==716394
assert len(proof['combined_regions'])==122 and len(proof['regions'])==59
assert catalogue['passed'] and not catalogue['failures']
flat=E+'carrand_data_preservation_v64.json';raw=(ROOT/controls[names[6]]['path']).read_bytes()
with (ROOT/flat).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
old_path=P+'carrand_system_contract_v115.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']='All59 additional texture regions completed actual native preparation,715152 working cells, full600-step erosion and independently verified native returns. Combined with the original63 smaller regions,122 regions/716394 owned native cells have complete raw growth and native returns. The four larger schedules remain:121166/600,14357/600,northern31/300,122/300. Whole fits, integrated terrain and hydrology remain unfinished.'
new['texture_growth_v116']=dict(geometry=controls[names[0]],fine_grid=controls[names[1]],whole_schedule_equivalence=controls[names[2]],
    growth_complete=ref(growth_path),native_returns=controls[names[3]],native_verification=controls[names[4]],
    regions=59,model_cells=715152,steps_per_region=600,completed_region_steps=35400,
    retained_fifty_step_checkpoints=708,separate_uninterrupted_pilot_checkpoints=1,maximum_pilot_float64_difference_m=0,
    added_native_owned_cells=28670,combined_completed_regions=122,combined_native_owned_cells=716394,
    native_constraint_counts=proof['constraint_counts'],independent_native_return_checks=proof['independent_regional_checks'],
    raw_growth_complete=True,raw_native_returns_verified=True,whole_fits_complete=False,terrain_complete=False,hydrology_complete=False,
    source_generation_fix=ref(E+'carrand_full_growth_builder_fix_v1.json'),metadata=controls[names[5]],preservation=ref(flat),
    controller=identity,boundary_ack=ref(CHAIN+'ACK_texture_working_growth_v1.json'),
    final_delivery_required=E+'carrand_texture_growth_delivery_v1.json')
new['next_work'][0]='After final metadata delivery/commit release chainv3 HOLD_texture_working_growth_v1, continuing Region121 at167. All122 smaller-region raw growth/native returns are now complete. Finish the four larger schedules and exact native returns, assemble the complete original ownership surface, perform whole-component/follower/stamp/texture fits, then actual receiving-water carving and later terrain-stage integration. Preserve separate lake levels/shore grades and every approved channel/Falls/island control. Complete integrated plates and hydrology/reuse proofs before declaring the objective complete.'
new['next_work'][-1]='Catalogue64 preserves all retained assets, including all59 working-grid fields,708 production checkpoints, the independent600-step pilot,59 raw native-return containers and Region121 checkpoints158–166. Prior inputs and arrays remain unchanged; failed source-generation setup is retained. Later live outputs require the next catalogue. Local integrity checks are not an independent backup.'
for k in old:
    if k not in ('supersedes','status','next_work'):assert new[k]==old[k],k
save(P+'carrand_system_contract_v116.json',new)
status=('**Current Saral integration:** [Contract v116](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v116.json>) '
    'binds completed working grids, full 600-step erosion and independently verified native returns for all 59 additional regions. '
    'Together with the original 63, 122 smaller regions and 716,394 owned native cells now have completed raw growth and native returns. '
    'The four larger schedules remain; Region 121 completed step 166 and chain v3 is held before 167 at HOLD_texture_working_growth_v1 until its matching release. '
    'Whole fitting, integrated terrain, visual review and hydrology remain unfinished.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    p=ROOT/'ChatGPT/world_model'/name;text=p.read_bytes().decode('utf-8')
    text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,text);assert n==1
    if name=='HANDOFF_CARRAND_PILOT.md':
        runtime=('**Runtime follow-up:** Contract v116 / SI-296. Controller21708 / FILETIME134366516296682302 is held before Region121167. '
            'All59 additional600-step schedules and native-return proofs passed. The largest-region checkpointed and uninterrupted600-step runs match exactly. '
            'A source-generation substitution guard stopped a draft before worker publication; the fresh corrected generator and retained diagnosis are bound. '
            'Final delivery/commit precedes RELEASE_texture_working_growth_v1. Numerical policy and stop-on-fault remain unchanged.')
        text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:runtime,text);assert n==1
    text=text.replace('[integrity catalogue v63]','[integrity catalogue v64]').replace('/carrand_data_preservation_v63.json>) govern continuation','/carrand_data_preservation_v64.json>) govern continuation')
    p.write_bytes(text.encode('utf-8'))
growth_seconds=sum(r['seconds'] for r in growth['regions'])
note=f'''

## SI-296: all59 additional regions complete working grids,600-step erosion and native return

The preceding goal turn made progress: contract115 completed actual native preparation for59 additional regions and released Region121 at158. The live controller subsequently completed through166, then acknowledged a clean boundary before167. This turn completes those59 regions through actual original erosion and native return. The main controller stays alive at its cooperative hold throughout the serial auxiliary work; no numerical jobs overlap.

Actual original geometry selected rows-up fine grids for every region:715,152 working cells across59 regions, with1,180 independent geometry checks. Heights, ownership, outlets and K/D/U/area-threshold fields use the existing regional resampling producers unchanged. Final verification replays the original driver AST and all four original growth-argument expressions for every cell, checking exact start/owner/outlet arrays, all geometry hashes, all parameter cells, source schedules, physical controls and dtype return. All1,711 final resampling checks pass; the other bounded stages and their full arrays are retained.

The complete-schedule wrapper was generalized from its explicit300-step limit to the actual inherited300/600-step value, without changing the engine, state update, ledger arithmetic, dt, no-stop setting or numerical inputs. An exact replacement-count guard found two occurrences of a broad preflight steps substring and stopped the draft generator before publishing any worker. The original draft and diagnosis are retained; the fresh corrected generator anchors that replacement to the complete preflight statement. No numerical attempt used the rejected draft and no policy changed.

Region77 is the largest new working grid:210x196/41,160 cells. Two separately retained full600-step runs compare twelve50-step checkpoints against one uninterrupted600-step engine call. Final float64 terrain, original pits, complete crest history and every numerical ledger field match exactly; only elapsed seconds are excluded. Maximum terrain difference is0m. This subset has no movable shore-floor constraints, so the comparison does not claim a floor-bearing sample. Existing floor-bearing recovery evidence remains independently bound.

The remaining58 schedules then ran once, serially, on the same qualified worker. All59 production regions completed600 steps each:35,400 region-steps and708 retained50-step checkpoints, plus the separately retained uninterrupted pilot checkpoint. Every published state has finite float64 terrain, exact held cells, complete history/prefixes, original pits and balanced sediment ledgers. The empty-floor path delegates to the original v7 engine; it does not claim the active-floor diffusion diagnostic. Actual production growth receipts sum to{growth_seconds:.3f}s. Every bounded receipt ends with zero active processes and all jobs obey policyv4.

Native return uses the original float32 engine delivery, Gaussian/linear return, fixed-control restoration and ownership-only merge. All three native surfaces are separately saved for every region. Independent verification reconstructs the entire return, samples its positive stencil directly, checks every original additional-region ownership index against the certified saved context, and checks disjointness against all63 previously verified returns. All{proof['independent_regional_checks']} regional return checks pass. The new28,670 owned cells plus prior687,724 give716,394 cells across122 complete smaller regions. Actual physical/constraint sample counts are{proof['constraint_counts']}; zero counts are not presented as positive coverage. Original core-fit membership is distinct from the new texture-support ownership and remains separately bound.

Before delivery, the estimate draft was found to retain prior numeric counters and a pending-work sentence after updating its prose. The fresh v2 writer updates those counters to122 and removes the completed additional-region work from the remaining list; the original unexecuted draft is retained. No terrain calculation changed.

These are completed raw regional surfaces. The four larger schedules and native returns, whole component/follower/stamp/texture fits, receiving-water carving, seam/glacial/interior/integrity integration, integrated visual review and physical hydrology/reuse proofs remain required. No unfinished height is substituted into those later stages and no terrain is promoted to canon here. All authored lake separation, elevations, varied inland grades, Saral valley/channel, open northern waterway and Falls/island geography remain unchanged.

Catalogue64 verifies{catalogue['summary']['asset_count']} retained assets/{catalogue['summary']['bytes']} bytes with all prior assets and both original inputs unchanged. New resampling fields, every checkpoint, native returns and the resumed Region121158–166 states are retained. Metadata and source validation passed; the six maintained documents preserve prior line endings. Local integrity verification is not a verified independent backup. Final delivery/local commit precedes the exact chainv3 release before167, after which actual continuation is observed. The full terrain/hydrology goal remains active.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:f.write((
    '\n\n## 16 October: additional working grids,600-step growth and native return complete\n\n'
    'Contract116/SI-296. All59 additional regions passed resampling, full600-step growth and independent native return. '
    'Largest-region checkpointed/uninterrupted comparison is exact;708 production checkpoints plus the separate pilot are retained. '
    'Combined122 smaller regions/716,394 native owned cells are complete. Four larger schedules and whole integration remain. '
    'Controller21708 is held before Region121167; final delivery/commit precedes RELEASE_texture_working_growth_v1. Policyv4 remains unchanged.\n').encode('utf-8'))
estimate=read(E+'carrand_completion_estimate_20261016_v2.json')
estimate.update(schema='carrand-completion-estimate-v9',supersedes=ref(E+'carrand_completion_estimate_20261016_v2.json'),observed_utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
estimate['larger_progress'][0]['done']=166
estimate['additional_texture_regions'].update(working_grids_complete=True,model_cells=715152,erosion_complete=True,native_returns_verified=True,
    completed_region_steps=35400,production_checkpoint_count=708,observed_production_growth_receipt_seconds=growth_seconds)
estimate['runtime_note']='All59 additional600-step schedules/native returns complete. Chainv3 held before Region121167 for delivery; matching release governs continuation. Four larger schedules and later integration/hydrology remain.'
estimate['small_regions']['status']='Original63 plus added59 regions have complete erosion and independently verified native returns:122 regions,716394 owned cells.'
estimate['small_regions'].update(grids_prepared=122, complete_erosion=122,
    independently_verified_native_returns=122, queued_or_running=0,
    controller_pid=identity['controller_pid'], controller_filetime=identity['creation_filetime'],
    controller_initially_held=True)
estimate['native_returns'].update(independently_verified_regions=122, completed_regions_awaiting_return=0)
estimate['remaining'][0]='Finish the four larger erosion schedules and their native returns, retaining every checkpoint. All 122 smaller regions are complete.'
estimate['preservation_catalogue']=flat;estimate['current_evidence']=[P+'carrand_system_contract_v116.json',controls[names[4]]['path'],growth_path,CHAIN+'ACK_texture_working_growth_v1.json']
estimate['known_large_steps_seconds_at_recent_rates']=sum((r['target']-r['done'])*r['recent_seconds_per_step'] for r in estimate['larger_progress'])
save(E+'carrand_completion_estimate_20261016_v3.json',estimate)
print(dict(contract=116,audit='SI-296',complete_additional_regions=59,combined_regions=122,native_owned_cells=716394,assets=catalogue['summary']['asset_count'],next_step=167))
