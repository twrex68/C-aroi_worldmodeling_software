"""Write source-role coverage with conservative AST grammar and explicit review."""
import ast
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path
from world_model.evidence.wa33.common import dispatch
from world_model.obligations import declared

BASE='F:/LP-terrain/ChatGPT/world_model/evidence/au120/lakewrappers_r1/out'
STATE_PATH=Path(__file__).with_name('CEAROI_PHYS_LOG_source-review-states_v1.json')
STATE_POLICY=json.loads(STATE_PATH.read_text(encoding='utf-8'))
FULL_STATES=set(STATE_POLICY['full_body_aliases'])
PREFIXES=('prepare','configure','record','deliver','launch','run','inspect','map','preflight','survey','render','verify','derive')
SHARED={'carrand_bounded_job_v1.py','carrand_durable_metadata_v1.py','launch_carrand_scoped_worker_v3.py','launch_carrand_scoped_worker_v4.py','launch_carrand_scoped_worker_v5.py','launch_carrand_source_worker_v3.py'}
DIRECT_EXTRA={
 'prepare_carrand_region143_context_v3.py','carrand_bounded_job_v3.py',
 'prepare_carrand_local_growth_v1.py','prepare_carrand_local_growth_v2.py',
 'prepare_carrand_final_tile106_growth_v1.py','prepare_carrand_type3_owner_growth_v1.py','prepare_carrand_type3_owner_growth_v2.py',
 'prepare_carrand_tile138_growth_v1.py','prepare_carrand_tile14_growth_v1.py',
 'prepare_carrand_tile28_growth_v1.py','prepare_carrand_tile28_growth_v2.py','prepare_carrand_tile32_growth_v1.py',
 'carrand_source_context_v1.py','carrand_source_noise_v1.py','carrand_source_noise_v2.py','carrand_source_noise_v3.py',
 'carrand_family_warp_v1.py','carrand_gap_source_v1.py','carrand_preparation_noise_contract_v1.py',
 'carrand_driver_context_reader_v1.py','carrand_small_region_context_v1.py',
 'carrand_native_return_v1.py','carrand_local_native_return_v1.py',
 'build_carrand_source_context_v1.py','verify_carrand_source_context_v1.py','carrand_controller_identity_v2.py',
 'render_saral_headwater_review_v1.py','carrand_process_identity_v2.py','carrand_held_saddles_v1.py',
 'carrand_driver_water_priority_v1.py','carrand_controller_identity_v1.py',
 'stage_carrand_growth_requirements_v1.py','repair_carrand_growth_requirements_v2.py',
 'repair_carrand_growth_source_profile_v2.py','stage_carrand_growth_source_v1.py',
 'stage_carrand_local_fine_start_v1.py','stage_carrand_local_return_comparison_v1.py',
 'stage_carrand_local_segments_v1.py','stage_carrand_local_segments_v2.py'}
DIRECT_EXTRA.update({'carrand_segmented_growth_v1.py','carrand_segmented_growth_v2.py','carrand_segmented_growth_v3.py',
 'saral_driver_growth_state_v1.py','record_carrand_native_assembly_plan_v1.py','record_carrand_native_assembly_plan_v2.py',
 'check_carrand_assembly_admission_v1.py','check_carrand_large_return_admission_v1.py',
 'plan_carrand_native_assembly_v1.py','assemble_carrand_owned_native_v1.py','verify_carrand_owned_native_v1.py'})
DIRECT_EXTRA.update({'carrand_original_postgrowth_v1.py','carrand_postgrowth_text_packet_v1.py','verify_carrand_postgrowth_packet_v1.py'})
DIRECT_EXTRA.update({'plan_carrand_whole_fit_v1.py','plan_carrand_whole_fit_v2.py','plan_carrand_whole_fit_v3.py','plan_carrand_whole_fit_v4.py',
 'inspect_carrand_postgrowth_state_v1.py','inspect_carrand_postgrowth_packet_v1.py','inspect_carrand_postgrowth_groups_v1.py',
 'inventory_carrand_postgrowth_inputs_v3.py','inventory_carrand_postgrowth_symbols_v3.py','inventory_carrand_current_region_payloads_v1.py',
 'extend_carrand_postfit_context_v6.py','summarize_carrand_postfit_context_v6.py',
 'export_carrand_fit_fields_v1.py','export_carrand_fit_fields_v2.py',
 'record_carrand_whole_fit_preparation_v1.py','repair_carrand_postgrowth_packet_v1.py','read_carrand_source_slice_v1.py'})
DIRECT_EXTRA.update({'survey_carrand_postfit_context_v%d.py'%v for v in range(1,7)})
DIRECT_EXTRA.update({'verify_carrand_postfit_context_v%d.py'%v for v in range(1,7)})
DIRECT_EXTRA.update({'adopt_saral_valley_grade_v1.py','adopt_saral_valley_grade_v2.py','export_carrand_fjord_source_support_v1.py',
 'integrate_carrand_falls_terrain_v1.py','integrate_carrand_water_terrain_v1.py','make_saral_driver_v45.py','make_saral_driver_v46.py','make_saral_driver_v48.py',
 'repair_carrand_valley_links_v1.py','saral_driver_recovery_v1.py','study_saral_valley_grade_v1.py',
 'export_carrand_fit_followers_v1.py','export_carrand_fit_followers_v2.py','build_carrand_expanded_spread_v1.py','build_carrand_prepared_spread_v1.py',
 'verify_carrand_fit_followers_v1.py','verify_carrand_fit_followers_v2.py','verify_carrand_expanded_spread_v1.py','verify_carrand_prepared_spread_v1.py',
 'return_carrand_large_region_v1.py','return_carrand_large_region_v2.py','verify_carrand_large_native_return_v1.py','verify_carrand_large_native_return_v2.py',
 'carrand_fit_region_native_source_v1.py','carrand_fit_region_native_source_v2.py','verify_carrand_fit_fields_v1.py','verify_carrand_fit_fields_v2.py','verify_carrand_fit_fields_v3.py'})
DIRECT_EXTRA.update({'grow_carrand_fit_region_step_v%d.py'%v for v in range(1,5)})
DIRECT_EXTRA.update({'grow_carrand_fit_region_segment_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'carrand_fit_region_native_preparation_v%d.py'%v for v in range(1,7)})
DIRECT_EXTRA.update({'carrand_fit_region_context_reader_v%d.py'%v for v in range(1,4)})
DIRECT_EXTRA.update({'carrand_growth_bank_checks_v1.py','grow_carrand_small_region_full_v1.py','grow_carrand_small_region_full_v2.py',
 'grow_carrand_local_region_full_v1.py','grow_carrand_northern_segment_v1.py','grow_carrand_native195_segment_v1.py',
 'grow_carrand_northern_step_v1.py','grow_carrand_native195_v1.py','carrand_fit_region_land_context_v1.py',
 'carrand_growth_preparation_context_v1.py','carrand_texture_preparation_context_v1.py'})
DIRECT_EXTRA.update({'build_carrand_fit_region_fine_start_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'build_carrand_fit_region_preparation_v%d.py'%v for v in range(1,7)})
DIRECT_EXTRA.add('build_carrand_fit_region_fine_parameters_v1.py')
DIRECT_EXTRA.update({'carrand_native_preparation_v%d.py'%v for v in range(1,5)})
DIRECT_EXTRA.update({'build_carrand_native_preparation_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'carrand_postfit_pass_records_v1.py','export_carrand_postfit_passes_v1.py','export_carrand_postfit_passes_v2.py',
 'verify_carrand_postfit_passes_v1.py','verify_carrand_postfit_passes_v2.py'})
DIRECT_EXTRA.update({'build_carrand_fit_region_noise_v%d.py'%v for v in range(1,3)})
DIRECT_EXTRA.update({'complete_carrand_fit_region_water_donors_v%d.py'%v for v in range(1,5)})
DIRECT_EXTRA.update({'inspect_carrand_fit_region_preparation_v%d.py'%v for v in range(1,4)})
DIRECT_EXTRA.update({'plan_carrand_fit_region_source_v%d.py'%v for v in range(1,5)})
DIRECT_EXTRA.update({'verify_carrand_fit_region_context_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'verify_carrand_fit_region_preparation_v%d.py'%v for v in range(1,7)})
DIRECT_EXTRA.update({'verify_carrand_fit_region_source_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'verify_carrand_fit_region_return_rounding_v1.py','verify_carrand_fit_region_return_rounding_v2.py','verify_carrand_floor_recovery_v1.py'})
DIRECT_EXTRA.update({'resume_carrand_evolution_v1.py','resume_carrand_evolution_v2.py','interrupt_carrand_evolution_v1.py','interrupt_carrand_evolution_v2.py',
 'prove_carrand_evolution_v1.py','prove_carrand_evolution_v2.py','build_carrand_contact_stamp_textures_v1.py','build_carrand_contact_upland_textures_v1.py',
 'build_carrand_contact_carry_1_v1.py','build_carrand_contact_carry_2_v1.py','prepare_carrand_glacial_width_v1.py','correct_carrand_catalogue82_label_v1.py',
 'inspect_carrand_preparation_table_v1.py','inspect_carrand_class_writes_v1.py','run_saral_immutable_resume_v1.py','run_saral_immutable_interrupt_v1.py',
 'run_saral_immutable_reference_v1.py','prepare_carrand_glacial_v11.py','prepare_carrand_estuary_verify_v1.py','inspect_carrand_global_geometry_inputs_v1.py',
 'prepare_saral_margin_noise_v1.py','prepare_carrand_link_protection_v1.py','prepare_carrand_link_contacts_v1.py','prepare_saral_source_core_v1.py',
 'prepare_saral_margin_checks_v1.py','prepare_saral_margin_fields_v1.py','prepare_saral_source_design_v1.py','prepare_saral_source_design_checks_v1.py',
 'prepare_saral_range_fields_v1.py','prepare_saral_source_neighbours_v1.py','summarize_carrand_texture_fine_v1.py','prepare_carrand_receiving_seals_v1.py',
 'prepare_carrand_postfit_class_diagnostic_v1.py','prepare_saral_margin_context_v1.py','prepare_carrand_texture_fine_sources_v1.py',
 'close_carrand_remaining_context_v1.py','check_carrand_native_admission_v1.py','carrand_native_scope_validation_v1.py','launch_carrand_native_worker_v1.py',
 'build_audit_crosswalk.py','build_registration_profile_v1.py','extract_document_findings.py'})
DIRECT_EXTRA.update({'prepare_carrand_receiving_seal_verify_v1.py','summarize_carrand_growth_noise_v1.py','inspect_carrand_prepared_column_schema_v1.py',
 'summarize_carrand_texture_preparation_v1.py','inspect_carrand_assembly_inputs_v1.py','inspect_carrand_restart_20261016_v1.py',
 'repair_carrand_full_growth_builder_v1.py','prepare_carrand_assembly_record_v2.py','prepare_saral_margin_noise_v2.py','make_carrand_glacial_v12.py',
 'inspect_carrand_texture_context_results_v1.py','prepare_carrand_estuary_review_v1.py','prepare_carrand_estuary_review_v2.py',
 'prepare_carrand_receiving_rasters_v1.py','prepare_carrand_bounded_preservation_v1.py','prepare_carrand_local_equivalence_v1.py',
 'prepare_saral_source_design_v2.py','prepare_carrand_growth_record_v2.py'})
DIRECT_EXTRA.update({'inventory_carrand_postgrowth_symbols_v2.py','prepare_carrand_boundary_recovery_v1.py',
 'repair_carrand_remaining_preparation_profile_v1.py','create_carrand_pass_commit_v1.py','create_carrand_context_commit_v1.py','create_carrand_lone_commit_v1.py',
 'inspect_carrand_receiver_profiles_v1.py','inspect_carrand_large_native_layout_v1.py','prepare_carrand_context_batches_v1.py',
 'summarize_carrand_growth_requirements_v1.py','prepare_carrand_native195_segment_v1.py','prepare_carrand_bounded_preservation_v2.py',
 'repair_carrand_pass19_stage_names_v3.py','stage_carrand_growth_rows_fine_v1.py','repair_carrand_texture_preparation_profile_v1.py',
 'prepare_carrand_remaining_noise_v1.py','prepare_saral_grade_checks_v1.py','prepare_carrand_bounded_preservation_v3.py','verify_delivery.py',
 'run_carrand_remaining_water_v1.py','run_carrand_growth_preparation_support_v1.py','stage_carrand_growth_fine_v2.py','prepare_carrand_native195_segment_v2.py',
 'inventory_carrand_saved_noise_v2.py'})
DIRECT_EXTRA.update({'stage_carrand_growth_fine_v1.py','repair_carrand_pass19_profile_v2.py','prepare_carrand_northern_segment_v2.py',
 'measure_carrand_remaining_geometry_v1.py','measure_carrand_growth_working_geometry_v1.py','prepare_carrand_northern_segment_v3.py',
 'measure_carrand_texture_geometry_v1.py','prepare_carrand_remaining_context_v1.py'})
DIRECT_EXTRA.update({'prepare_carrand_texture_water_v1.py','prepare_carrand_remaining_context_v2.py','prepare_carrand_texture_extensions_v1.py',
 'repair_carrand_texture_requirements_v1.py','verify_bounded.py','inspect_carrand_remaining_preparation_v1.py',
 'make_carrand_region121_context_v1.py','launch_carrand_scoped_worker_v1.py','launch_carrand_scoped_worker_v2.py',
 'prepare_carrand_texture_extensions_v2.py','prepare_carrand_texture_dependencies_v1.py','run_carrand_remaining_water_v2.py',
 'repair_carrand_context_reference_v5.py','repair_carrand_seal_verifier_v3.py','publish_carrand_native_returns_v1.py',
 'prepare_carrand_type3_screen_completion_v1.py','prepare_carrand_complete_native_assembly_v1.py','publish_carrand_prepared_membership_v1.py'})
DIRECT_EXTRA.update({'prepare_carrand_type3_raw_overlay_v1.py','plan_carrand_postfit_passes_v1.py','prepare_carrand_continuation_repair_v1.py',
 'repair_carrand_receiving_admission_v2.py','prepare_carrand_pass19_state_workers_v1.py','prepare_carrand_prepared_columns_v1.py'})
DIRECT_EXTRA.update({'prepare_carrand_terminal_large_return_v%d.py'%v for v in range(1,6)})
DIRECT_EXTRA.update({'prepare_carrand_region121_fine_v%d.py'%v for v in range(1,4)})
DIRECT_EXTRA.update({'audit_carrand_preservation_bounded_v%d.py'%v for v in range(1,4)})
DIRECT_EXTRA.update({'prepare_carrand_native195_growth_v1.py','prepare_carrand_native195_growth_v2.py'})
DIRECT_EXTRA.update({'prepare_carrand_incremental_returns_v%d.py'%v for v in range(1,4)})
DIRECT_EXTRA.update({'prepare_carrand_large_native_return_v1.py','prepare_carrand_large_native_return_v2.py',
 'prepare_carrand_profile_setup_recovery_v1.py','prepare_carrand_profile_setup_recovery_v2.py',
 'record_carrand_texture_growth_v1.py','record_carrand_texture_growth_v2.py',
 'run_carrand_texture_preparation_v1.py','run_carrand_growth_preparation_v1.py','run_carrand_remaining_preparation_v1.py','run_carrand_remaining_preparation_v2.py',
 'prepare_carrand_type3_screen_completion_v2.py'})
DIRECT_EXTRA.update({
 'run_carrand_remaining_fine_v1.py','run_carrand_texture_fine_v1.py','run_carrand_growth_fine_v1.py','run_carrand_growth_rows_fine_v1.py',
 'verify_carrand_remaining_numeric_sources_v1.py','plan_carrand_prepared_columns_v1.py','stage_carrand_context_scope_v1.py','survey_carrand_remaining_context_v1.py',
 'prepare_carrand_region121_donors_v1.py','plan_carrand_remaining_fit_columns_v1.py','verify_carrand_growth_source_batch_v1.py','prepare_carrand_texture_source_gap_v1.py',
 'commit_carrand_growth_sources_v1.py','commit_carrand_saddle_components_v1.py','publish_carrand_small_growth_v2.py','prepare_carrand_continuation_repair_v2.py',
 'carrand_bounded_job_v2.py','verify_carrand_local_inputs_v1.py','stage_carrand_growth_preparation_v1.py','prepare_carrand_raw_context_overlap_v1.py',
 'run_receiver_cycle_audit_v1.py','verify_receiver_cycle_delivery_v1.py','verify_foundation_v1.py','verify_portable_delivery_v1.py','verify_cell_area_delivery_v1.py',
 'verify_numerical_delivery_v1.py','prepare_carrand_pass19_record_workers_v1.py','prepare_carrand_texture_admission_v1.py','run_portable_tests_v1.py',
 'prepare_carrand_v6_recovery_v1.py','prepare_carrand_v7_recovery_v1.py','record_saral_source_completion_v1.py','record_saral_grade_integration_v1.py',
 'record_carrand_unowned_context_v1.py','record_carrand_uncovered_source_v1.py','verify_lake_delivery_v1.py','record_carrand_texture_preparation_v1.py',
 'run_discharge_recovery_v1.py','verify_run_control_v1.py','trace_pass1_pilot_v1.py','record_carrand_time_and_context_progress_v1.py'})
TEMPLATES={
 'c8de769ba5b98f70':'commit and release bookkeeping',
 'b91fd1a4ca8acbc2':'commit and release bookkeeping with git subprocess',
 'eeb131d28153c522':'commit-helper string-replacement generator; generated bodies separately open',
 '0cb001882a57529c':'verified-context profile binding',
 '7c32130995fdd5c3':'tile-context profile binding',
 'b7997549e3105e8a':'regional dispatch to carrand_regions_v2',
 'bc4d808b119dd858':'regional dispatch to carrand_regions_v1',
 '52a33889bb21547c':'named-lake dispatch to design v3',
 '6975d713d638f70a':'named-lake dispatch to design v1',
 '9a59b8f5282baa7c':'named-lake dispatch to design v2'}
IMPORTS={'argparse','copy','json','hashlib','datetime','pathlib',
 'prepare_carrand_region143_context_v3','carrand_durable_metadata_v1',
 'launch_carrand_scoped_worker_v3','launch_carrand_scoped_worker_v4','launch_carrand_scoped_worker_v5'}
IMPORTS.update({'carrand_bounded_job_v1','carrand_bounded_job_v2','carrand_bounded_job_v3','collections','carrand_controller_identity_v2','carrand_process_identity_v2','sys'})
CALLS={'read','ref','passed','save','validate_policy','dict','sorted','set','int','float','len','print','any','all','str','list','tuple','enumerate','range','zip','isinstance','ValueError','AssertionError','FileExistsError','Path','argparse.ArgumentParser','copy.deepcopy'}
CALLS.update({'load_json','file_identity','write_new_json','bound','bool','max','min','sum','next','abs','round',
 'SystemExit','RuntimeError','KeyError','NotImplementedError','json.dumps','json.loads','hashlib.sha256',
 'datetime.now','datetime.datetime.now','collections.Counter','collections.defaultdict'})
CALLS.update({'held','current','process_identity','require_quiescent','Counter','defaultdict','type','UnicodeError'})
METHODS={'items','values','keys','get','update','append','extend','copy','add','setdefault','add_argument','parse_args','startswith','endswith','split','join','format'}
METHODS.update({'relative_to','as_posix','resolve','isoformat','hexdigest','encode','lower','replace','strip','pop','sort','count','upper','issubset'})
METHODS.update({'exists','is_file','is_absolute','is_relative_to','glob','rglob','stat','with_name','with_suffix','parse_known_args','isalnum'})


def call_name(n):
    if isinstance(n,ast.Name):return n.id
    if isinstance(n,ast.Attribute):return call_name(n.value)+'.'+n.attr
    return ast.dump(n,include_attributes=False)


def profile_grammar(source, json_io=False):
    try: tree=ast.parse(source)
    except SyntaxError:return False,['syntax error']
    parents={child:parent for parent in ast.walk(tree) for child in ast.iter_child_nodes(parent)}
    imports=set()
    for n in ast.walk(tree):
        if isinstance(n,ast.Import): imports.update(x.name for x in n.names)
        elif isinstance(n,ast.ImportFrom): imports.add(n.module or '')
    reasons=[]
    if not imports<=IMPORTS:reasons.append('unreviewed import: '+','.join(sorted(imports-IMPORTS)))
    names={n.name for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))}
    if any(isinstance(n,(ast.ClassDef,ast.AsyncFunctionDef,ast.Await,ast.Yield,ast.YieldFrom)) for n in ast.walk(tree)):
        reasons.append('class or asynchronous/generator body')
    for n in ast.walk(tree):
        if isinstance(n,ast.Constant) and isinstance(n.value,str) and any(token in n.value for token in ('\ndef ','\nclass ','\nimport ','\nfrom ')):
            reasons.append('possible embedded code string')
        if isinstance(n,ast.Call):
            name=call_name(n.func)
            allowed=name in CALLS or name in names or isinstance(n.func,ast.Attribute) and n.func.attr in METHODS
            if json_io and name=='json.dump':allowed=True
            if json_io and isinstance(n.func,ast.Attribute):
                attr=n.func.attr
                if attr=='open':
                    mode=n.args[0] if n.args else next((x.value for x in n.keywords if x.arg=='mode'),None)
                    allowed=isinstance(mode,ast.Constant) and mode.value in ('x','xb')
                elif attr=='write':
                    allowed=len(n.args)==1 and isinstance(n.args[0],ast.Constant) and n.args[0].value in ('\n','\\n','')
                elif attr in ('read_text','read_bytes'):
                    parent=parents.get(n)
                    if isinstance(parent,ast.Attribute) and parent.attr=='decode':parent=parents.get(parents.get(parent))
                    allowed=isinstance(parent,ast.Call) and call_name(parent.func) in ('json.loads','hashlib.sha256')
                elif attr=='decode':
                    allowed=isinstance(n.func.value,ast.Call) and isinstance(n.func.value.func,ast.Attribute) and n.func.value.func.attr=='read_bytes'
            if not allowed:reasons.append('unreviewed call '+name)
    return not reasons, sorted(set(reasons))


def thin_dispatch(source):
    """Exhaustive syntax classification only; delegated worker stays open."""
    try:tree=ast.parse(source)
    except SyntaxError:return None
    bindings={}; imported={};mains=[]
    for n in tree.body:
        if isinstance(n,ast.Expr) and isinstance(n.value,ast.Constant) and isinstance(n.value.value,str):continue
        if isinstance(n,ast.Import):
            imported.update({x.asname or x.name.split('.')[0]:x.name for x in n.names});continue
        if isinstance(n,ast.ImportFrom):
            imported.update({x.asname or x.name:(n.module or '')+'.'+x.name for x in n.names});continue
        if isinstance(n,ast.Assign):
            if any(isinstance(x,(ast.Lambda,ast.ListComp,ast.DictComp,ast.SetComp,ast.GeneratorExp)) for x in ast.walk(n.value)):return None
            calls=[call_name(x.func) for x in ast.walk(n.value) if isinstance(x,ast.Call)]
            if any(c!='Path' and not c.endswith('.resolve') for c in calls):return None
            bindings.update({ast.unparse(t):ast.unparse(n.value) for t in n.targets});continue
        if isinstance(n,ast.If) and ast.unparse(n.test)=="__name__ == '__main__'" and not n.orelse:
            mains.append(n);continue
        return None
    if len(mains)!=1 or len(mains[0].body)!=1:return None
    statement=mains[0].body[0]
    if not isinstance(statement,ast.Raise) or not isinstance(statement.exc,ast.Call) or call_name(statement.exc.func)!='SystemExit' or len(statement.exc.args)!=1:return None
    run=statement.exc.args[0]
    if not isinstance(run,ast.Call):return None
    name=call_name(run.func);base=name.split('.')[0]
    origin=imported.get(base,'')
    if not (name=='run' and origin.startswith('carrand_bounded_job_v') or name.endswith('.run') and origin.startswith('carrand_bounded_job_v')):return None
    for call in (x for x in ast.walk(run) if isinstance(x,ast.Call)):
        cname=call_name(call.func)
        if cname in (name,'Path','tuple'):continue
        if isinstance(call.func,ast.Attribute) and call.func.attr=='worker' and call_name(call.func.value) in imported:continue
        return None
    return dict(run_call=ast.unparse(run),imports=imported,bindings=bindings,
        limitation='Syntax proves this body only binds metadata and dispatches. Imported worker/runtime/source body and execution/approval remain separate; no numerical equivalence claim.')


def main(a):
    assert declared.record()['declaration']['no_world_region']
    catalog=[json.loads(s) for s in (Path(BASE)/'CEAROI_PHYS_LOG_lake-wrapper-catalog_v1.jsonl').read_text(encoding='utf-8').splitlines()]
    team_path=Path(__file__).with_name('CEAROI_PHYS_LOG_code-coverage-map_v1.csv')
    team_raw=team_path.read_bytes()
    with team_path.open(encoding='utf-8-sig',newline='') as stream:
        team=[r for r in csv.DictReader(stream) if r['semantic_review'] in FULL_STATES]
    team_by_hash={}
    for r in team:team_by_hash.setdefault(r['sha256'],[]).append(r)
    rows=[]
    for record in catalog:
        path=Path(record['path']);hint=record['hint'];template=record.get('literal_template_sha256','')
        direct=path.name in SHARED|DIRECT_EXTRA or bool(hint and hint['family'].split('_',1)[0] in PREFIXES)
        template_role=next((role for prefix,role in TEMPLATES.items() if template.startswith(prefix)),None)
        row=dict(path=str(path),sha256=record['sha256'],hint=bool(hint),template=template,
            state='SOURCE_CAPTURED_PENDING_SEMANTIC_REVIEW',role=None,
            target_execution='NOT_ESTABLISHED_BY_THIS_AUDIT',numerical_acceptance='NOT_IMPLIED')
        if direct:
            row.update(state='DIRECT_BODY_REVIEW',role='Interface, verifier, preparation, record, review or shared launcher; see evidence note')
        elif template_role:
            row.update(state='EXACT_TYPED_LITERAL_TEMPLATE_BODY_REVIEW',role=template_role,
                qualification='Shared operators/identifiers/AST structure proven; all individual literal mappings retained. Generated numerical bodies and consumer dependencies remain separate.')
        elif path.suffix=='.py':
            ok,reasons=profile_grammar(path.read_text(encoding='utf-8-sig'))
            if ok:
                row.update(state='ALLOWED_CALL_SYNTAX_ONLY_ROLE_UNPROVEN',
                    role='Allowed import/call syntax screen only; actual role remains unproved',
                    qualification='This screen does not restrict arbitrary arithmetic, indexing, comprehensions or loop dataflow. Pure Python numerical transformations could pass. It is not semantic closure, a metadata-only proof or author acceptance.')
            else:row['grammar_residual_reasons']=reasons
            if not ok:
                json_ok,json_reasons=profile_grammar(path.read_text(encoding='utf-8-sig'),json_io=True)
                if json_ok:
                    row.update(state='JSON_IO_SYNTAX_ONLY_ROLE_UNPROVEN',
                        role='Restricted JSON I/O syntax only; actual computational role remains unproved',
                        qualification='Additional reads enter JSON parsing or SHA-256, output opens use exclusive creation and direct writes contain newline variants. Arbitrary pure Python arithmetic/dataflow is not excluded. This is not semantic closure or a metadata-only proof.')
                thin=thin_dispatch(path.read_text(encoding='utf-8-sig'))
                if thin:row.update(state='THIN_BOUNDED_DISPATCH_BODY_CLASSIFIED_BY_EXPLICIT_AST_GRAMMAR',role='No local numerical operator; actual delegated call and bindings retained',dispatch=thin)
        if record.get('error'):row['syntax_error']=record['error']
        matches=team_by_hash.get(record['sha256'],[])
        if matches:
            row['team_review_matches']=[dict(path=r['path'],sha256=r['sha256'],state=r['semantic_review'],normalized_state=STATE_POLICY['full_body_aliases'][r['semantic_review']],basis=r['coverage_basis']) for r in matches]
            if row['state']=='SOURCE_CAPTURED_PENDING_SEMANTIC_REVIEW' or row['state'].endswith('ROLE_UNPROVEN'):
                row.update(local_state=row['state'],state='TEAM_EXACT_SOURCE_BODY_REVIEW_IN_SHARED_MAP',
                    qualification='Exact source bytes reviewed by team; context-dependent imports/data bindings, execution and author acceptance remain separate. No matching filename inference.')
        rows.append(row)
    with (a.out/'CEAROI_PHYS_LOG_lake-wrapper-source-coverage_v1.jsonl').open('w',encoding='utf-8') as stream:
        for row in rows:stream.write(json.dumps(row,ensure_ascii=False)+'\n')
    residual=[r for r in rows if r['state']=='SOURCE_CAPTURED_PENDING_SEMANTIC_REVIEW' or r['state'].endswith('ROLE_UNPROVEN')]
    summary=dict(files=len(rows),states=dict(Counter(r['state'] for r in rows)),
        hint_states=dict(Counter(r['state'] for r in rows if r['hint'])),residual=len(residual),
        residual_hint_count=sum(r['hint'] for r in residual),
        residual_dynamic=sum(bool(next(c for c in catalog if c['path']==r['path']).get('dynamic_code_calls')) for r in residual),
        world_cells_read=0,target_executions=0,complete_semantic_audit=False,
        team_map=dict(path=str(team_path),sha256=hashlib.sha256(team_raw).hexdigest(),reviewed_rows=len(team),source_hash_matches=sum(bool(r.get('team_review_matches')) for r in rows)),
        grammar=dict(imports=sorted(IMPORTS),calls=sorted(CALLS),methods=sorted(METHODS)),
        state_policy=dict(path=str(STATE_PATH),sha256=hashlib.sha256(STATE_PATH.read_bytes()).hexdigest()))
    (a.out/'CEAROI_PHYS_LOG_lake-wrapper-residual_v1.json').write_text(json.dumps(dict(summary=summary,residual=residual),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    for name,selected in (
        ('actual-unread',[r for r in residual if r['state']=='SOURCE_CAPTURED_PENDING_SEMANTIC_REVIEW']),
        ('syntax-role-unproven',[r for r in residual if r['state'].endswith('ROLE_UNPROVEN')])):
        (a.out/('CEAROI_PHYS_LOG_lake-wrapper-'+name+'_v1.json')).write_text(json.dumps(dict(
            state='EXACT_RESIDUAL_ROSTER_NOT_SEMANTIC_CLOSURE',count=len(selected),
            unique_sha256=len({r['sha256'] for r in selected}),team_map=summary['team_map'],identities=selected),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary),flush=True)


if __name__=='__main__':dispatch(main)
