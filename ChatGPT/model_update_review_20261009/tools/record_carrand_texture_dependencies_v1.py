"""Record closed additional-region inputs and preserve all failures and arrays."""
import copy
import datetime
import os
import re
from prepare_carrand_region143_context_v3 import ROOT,P,E,T,read,ref,passed
from carrand_durable_metadata_v1 import save
from carrand_controller_identity_v1 import held

held('texture_dependencies_v1')
ack_path=E+'carrand_continuation_chain_v2/ACK_texture_dependencies_v1.json'
ack=read(ack_path)
assert ack['next_task']['region']==121 and ack['next_task']['step']==145
stems=('carrand_texture_driver_requirements_v2','carrand_texture_water_donors_v1','carrand_texture_water_verified_v1',
       'carrand_texture_extension_sources_v2','carrand_texture_extended_contexts_v2','carrand_texture_extended_contexts_verified_v2',
       'carrand_texture_dependencies_closed_v1','carrand_texture_dependencies_metadata_v1','carrand_bounded_preservation_v6')
receipts={s:passed(s)[0] for s in stems};controls={s:r['result']['control'] for s,r in receipts.items()}
docs={s:read(r['path']) for s,r in controls.items()}
closed=docs['carrand_texture_dependencies_closed_v1'];water=docs['carrand_texture_water_donors_v1'];wp=docs['carrand_texture_water_verified_v1']
extension=docs['carrand_texture_extended_contexts_verified_v2'];catalogue=docs['carrand_bounded_preservation_v6']
assert closed['passed'] and closed['preparation_inputs_complete'] and not closed['full_driver_prepared']
assert len(closed['regions'])==59 and closed['context_cells']==4304127 and closed['owned_cells']==28670
assert closed['noise_array_pairs']==649 and closed['noise_numeric_checks']==4543
assert all(r['spatial_context_complete'] and all(r['spatial_checks'].values()) for r in closed['regions'])
assert len(water['regions'])==len(wp['regions'])==24 and water['sampled_cells']==wp['physical_cells_replayed']==7676844
catalogue_path=E+'carrand_data_preservation_v62.json'
raw=(ROOT/controls['carrand_bounded_preservation_v6']['path']).read_bytes()
with (ROOT/catalogue_path).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert (ROOT/catalogue_path).read_bytes()==raw and catalogue['passed']
old_path=P+'carrand_system_contract_v113.json';old=read(old_path);new=copy.deepcopy(old)
new['supersedes']=ref(old_path)
new['status']=(
    'All63 original smaller regions retain complete erosion and independently verified native returns. '
    'All59 additional texture regions now have complete verified spatial inputs and all11 original noise operands:4304127 context cells,28670 unchanged owned cells,649 saved noise array pairs. '
    'All24 water-donor searches are independently closed; Regions67/89 have exact source extensions closing whole hills/contact halos. '
    'Original source inputs, global normalization and actual five saddle contexts are preserved. '
    'Actual preparation through a compatible context adapter, working-grid conversion and erosion remain for all59. '
    'The unchanged larger-region queue resumes before Region121 step145 after delivery. Whole fitting, carving, terrain joins, hydrology, representative reuse and author review remain.')
new['texture_dependencies_v114']=dict(
    requirements=controls['carrand_texture_driver_requirements_v2'],water_completion=controls['carrand_texture_water_donors_v1'],
    water_verification=controls['carrand_texture_water_verified_v1'],extended_sources=controls['carrand_texture_extension_sources_v2'],
    extended_contexts=controls['carrand_texture_extended_contexts_v2'],extended_verification=controls['carrand_texture_extended_contexts_verified_v2'],
    complete_inputs=controls['carrand_texture_dependencies_closed_v1'],regions=59,context_cells=4304127,unchanged_owned_cells=28670,
    water_regions_closed=24,physical_water_cells_replayed=7676844,hill_extensions=[67,89],added_source_cells=6551,
    noise_operands=11,noise_array_pairs=649,noise_numeric_checks=4543,preparation_inputs_complete=True,
    actual_preparation_complete=False,working_grids_complete=False,additional_regions_eroded=False,
    adapter_requirement='New context reader must consume current registration, verified water overrides and actual saved saddle fields. Preserve original preparation arithmetic and predicates; old neutral-only adapter is insufficient for five saddle contexts.',
    requirements_failure=ref(E+'carrand_texture_driver_requirements_v1.json'),requirements_fix=ref(E+'carrand_texture_requirements_schema_fix_v1.json'),
    export_failure=ref(E+'carrand_texture_extension_sources_v1.json'),export_fix=ref(E+'carrand_texture_extension_schema_fix_v1.json'),
    large_growth_snapshot=dict(region121=144,region143=57,northern=31,region12=2),boundary_ack=ref(ack_path),
    metadata=controls['carrand_texture_dependencies_metadata_v1'],preservation=ref(catalogue_path))
new['next_work'][0]=(
    'After final delivery/commit release only HOLD_texture_dependencies_v1, continuing the unchanged large-region queue at Region121 step145. '
    'All59 added texture regions now have complete saved spatial and original noise operands. Implement/verify a context adapter for the closed-input manifest, '
    'including actual five saddle contexts, original region/group predicates, water indices and global normalization. Execute the original preparation block in separately preserved parts, '
    'independently verify its fields and expected noise calls, then complete working-grid conversion, full inherited erosion and native returns. '
    'Do not substitute source-only heights for unfinished raw growth or edit the pinned main controller plan.')
new['next_work'][-1]=(
    'Cataloguev62 preserves all retained assets and original input identities including new shared water masks, donors, hillside strips/contexts, '
    'all649 original noise array pairs and Region121 checkpoints131–144. Both diagnosed metadata-schema failures and corrected fresh attempts are retained. '
    'Later live outputs require a new catalogue; local integrity verification is not an independent backup.')
for key in old:
    if key not in ('supersedes','status','next_work'):assert old[key]==new[key],key
save(P+'carrand_system_contract_v114.json',new)
status=(
    '**Current Saral integration:** [Contract v114](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/world_model/profiles/carrand_system_contract_v114.json>) '
    'retains all 63 original smaller regions with complete erosion and verified native returns. All 59 additional texture regions have complete verified spatial inputs '
    'and all 11 original noise operands: 4,304,127 context cells, 28,670 unchanged owned cells and 649 noise array pairs. '
    'The 24 water-donor searches and two hill/contact-halo extensions are closed. Actual preparation, working grids and erosion remain for these 59; '
    'the adapter must preserve the five actual saddle contexts. Whole fitting, terrain integration and hydrology remain. '
    'The delivery snapshot holds controller 21780 before Region 121 step 145; its matching release record governs continuation.')
for name in ('README.md','HANDOFF_CARRAND_PILOT.md','CARRAND_INPUT_CONTRACT.md','CARRAND_RELIEF_METHOD.md'):
    path=ROOT/'ChatGPT/world_model'/name;text=path.read_bytes().decode('utf-8')
    text,n=re.subn(r'(?m)^\*\*Current Saral integration:\*\*[^\r\n]*',lambda _:status,text);assert n==1
    if name=='HANDOFF_CARRAND_PILOT.md':
        runtime=('**Runtime follow-up:** Contract v114 / SI-294. Controller 21780, FILETIME 134363945879720415. '
            'ACK_texture_dependencies_v1 binds Region 121 step 145 with no active worker; release after final delivery/commit. '
            'Two metadata-schema mismatches stopped before source array loading/export; corrected fresh attempts passed and both failures are retained. '
            'All water, extension, noise and consolidated input proofs passed. No host or numerical-recipe change was made.')
        text,n=re.subn(r'(?m)^\*\*Runtime follow-up:\*\*[^\r\n]*',lambda _:runtime,text);assert n==1
    text=text.replace('[integrity catalogue v61]','[integrity catalogue v62]').replace('/carrand_data_preservation_v61.json>) govern continuation','/carrand_data_preservation_v62.json>) govern continuation')
    path.write_bytes(text.encode('utf-8'))
note=f'''

## SI-294: all59 additional preparation inputs closed; original computation remains

The preceding goal turn was progress: contract113, catalogue61, estimatev6 and local commits preserved verified raw/post-saddle contexts and resumed the larger queue at Region121 step131. This turn changes authoritative state by closing every measured spatial dependency and retaining all original preparation-noise operands for59 additional regions. The main controller completed through Region121 step144 before ACK_texture_dependencies_v1; no numerical step was interrupted. Other large schedules remain143:57/600, northern:31/300,12:2/300. All63 original small regions and687,724 native owned cells remain complete and verified.

Full native class-component measurement finds only two actual source-context extensions: Region67 needs14 more eastern columns and Region89 needs11. Their complete hill bounds plus a four-cell enclosing margin close the original three-cell contact test. Only6,551 extra source cells are required. None of the59 needs an additional whole island-group maximum operand. The first requirement measurement failed before loading partition arrays because the legacy partition identity has path/sha256 but no bytes, while the new bound helper requires bytes. Requirementsv2 restores the existing source-reader SHA-256 validation and passes. The original code/failure and schema diagnosis remain. An earlier setup call ran before ACK existed and stopped at held(), before profile creation; the same live controller subsequently acknowledged normally. A draft repair-builder parenthesis error was rejected by Python before execution and fixed before the v2 worker was generated or pinned.

The24 nearest-water repairs share two rectangular supports, preserving512 pixels of search beyond each proposed context while avoiding repeated overlapping sampling. All7,676,844 support cells are sampled through current terrainv17/reader14; original water is overlaid with actual current water and dry island/inner-bank controls. All existing context water masks agree exactly. The original EDT retains its donor coordinates, including tie behavior. Independent verification resamples every support cell with different batching and uses a KD-tree to verify nearest distances, plus strict positive clearance to every omitted edge. All24 repairs pass {wp['regional_checks']} regional checks for {water['needed_cells']} required queries. Supports and per-region donor arrays are saved; no water geometry or ownership changed.

The first two-strip export attempt stopped before its array loop: the unchanged exporter requires literal equality with the terrain's path/sha256 control dictionaries, but the preparation profile added bytes. Both dictionaries identify the exact same files. A fresh v2 export profile validates full identities and then uses the exact declared legacy format, matching prior successful exports. No exporter or source values were changed. The corrected export passes. Two raw and two neutral post-saddle context arrays are assembled; every existing value and original ownership is bit-exact. Independent native-index reconstruction, current physical/source/lake-ID replay, domain membership, complete hill/contact margins and plateau-clock tests pass {extension['extension_regional_checks']} extension checks. Their water indices match the expanded registration. Together with the57 retained contexts, all59 pass every measured spatial gate. Total context is4,304,127 cells; owned cells remain28,670.

Eleven serial bounded jobs regenerate the original full-sheet noise fields, compare each full native float32 hash and global moments against its prior preserved reference, and retain every59 regional crop. Seeds, scales, octave count, dtype and normalization are unchanged; family-K operands remain unclipped before their original weighted sum. No crop normalization or newly chosen texture is introduced. Each job passes on its first attempt. The consolidated check verifies649 raw/normalized array pairs with4,543 numeric checks, including exact normalization, hashes, registration, original recipes and moments. Saved noise payloads total{closed['noise_payload_bytes']} bytes. The preliminary provider inventory was conservative, not an exhaustive proof of absent reusable nested regional providers; this completed global-hash-verified generation supplies all eleven operands explicitly instead of relying on that inventory for admission.

All59 preparation input sets are now complete and bound in CARRAND_TEXTURE_DEPENDENCIES_CLOSED_v1. This is not a claim that actual preparation or erosion has run. The older neutral-saddle-only adapter cannot consume all59 unchanged: five retain actual independently verified saddle fields and the new contexts have their own source/geometry registrations. Next implement the compatible context reader while retaining the original preparation statements, global operands, source masks and predicate/noise-call checks. Preserve separate preparation parts, verify native fields, then produce working grids, run inherited erosion schedules and verify native returns before whole fits. No smaller or source-only terrain result substitutes for these required stages.

Bounded metadata and cataloguev62 pass. The catalogue preserves{catalogue['summary']['asset_count']} assets/{catalogue['summary']['bytes']} bytes, with all prior retained assets and original input identities unchanged. New donor, source, context, geometry and noise arrays and Region121 checkpoints131–144 are retained alongside both diagnosed failed attempts. Local integrity is not an independent backup. All author geography, separate lakes and levels, shore grades, channel/Falls/island rulings remain unchanged. Maintained documents preserve historical line endings.

Final metadata delivery and local commit precede release of only HOLD_texture_dependencies_v1, then actual worker continuation is checked. The complete terrain/hydrology/reuse objective remains active. The planning estimate remains40–50% complete with25–35 hours of currently estimable serial compute and4–10 days of continued work, excluding author review waits; later stages remain un-timed and the estimate is not a guarantee.
'''
with (ROOT/'ChatGPT/world_model/SARAL_INTEGRATION_AUDIT_2026-10-11.md').open('ab') as f:f.write(note.encode('utf-8'))
with (ROOT/'ChatGPT/world_model/RUN_CONTROL.md').open('ab') as f:
    f.write(('\n\n## 13 October: additional texture preparation inputs complete\n\nContract v114 / SI-294. All59 spatial contexts and all11 original noise operands are saved and checked. '
        'Actual preparation, context-adapter validation, working grids and erosion remain. Requirementsv1 and extension-exportv1 stopped on diagnosed legacy identity-format mismatches; '
        'corrected fresh v2 attempts passed and all evidence is retained. Controller21780 is held before Region121 step145 until final delivery/commit, '
        'then RELEASE_texture_dependencies_v1 resumes its unchanged large queue. Policyv4, data retention and stop-on-fault remain unchanged.\n').encode('utf-8'))
estimate=read(E+'carrand_completion_estimate_20261013_v6.json')
estimate['schema']='carrand-completion-estimate-v7';estimate['supersedes']=ref(E+'carrand_completion_estimate_20261013_v6.json')
estimate['observed_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();estimate['larger_progress'][0]['done']=144
estimate['small_regions']['status']='Original small queue complete; delivery hold before Region121 step145, release record governs continuation.'
estimate['additional_texture_regions'].update(context_cells=4304127,measured_spatial_gates_passed=59,unresolved_water_donor_regions=0,
    unresolved_whole_hill_contact_regions=[],noise_and_global_group_operands_complete=True,preparation_inputs_complete=True,
    driver_prepared=False,erosion_complete=False)
estimate['runtime_note']='Cooperative delivery hold before Region121 step145. All59 input dependencies closed; metadata and preservation passed. Release record governs continuation.'
estimate['preservation_catalogue']=catalogue_path
estimate['current_evidence']=[ack_path,P+'carrand_system_contract_v114.json',controls['carrand_texture_dependencies_closed_v1']['path']]
estimate['known_large_steps_seconds_at_recent_rates']=sum((r['target']-r['done'])*r['recent_seconds_per_step'] for r in estimate['larger_progress'])
save(E+'carrand_completion_estimate_20261013_v7.json',estimate)
print(dict(contract=114,audit='SI-294',complete_input_regions=59,noise_array_pairs=649,preserved_assets=catalogue['summary']['asset_count'],next_region=121,next_step=145))
