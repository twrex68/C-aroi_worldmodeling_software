"""Record the Oct 1 bathymetry handoff revision. Documentation only; no model run."""
from pathlib import Path
from datetime import datetime
from urllib.parse import unquote
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'ChatGPT/bathymetry_creation_instructions_20260925'
OLD = BASE / '_pre-update_20261001_v1'
OUT = BASE / 'package_provenance_v2'
sys.path.insert(0, str(ROOT / 'v3_new_world/modeling/scripts'))
import cearoi_provenance_v1 as PV

if OUT.exists():
    raise SystemExit('Refused: immutable package_provenance_v2 already exists')

contract = json.loads((OLD / 'PROTECTION_AND_BUILD_CONTRACT.json').read_text(encoding='utf-8'))
contract['schema'] = 'cearoi_protected_fine_bathymetry_instruction_contract_v2'
contract['updated'] = '2026-10-01'
contract['authority'] = 'Author request: bathymetry creation on new stitch is next Claude step; R107-R110; medium_handoff_v1/AUTHOR_REQUEST.txt for the subsequent phase'
contract['execution_sequence'] = [
    'resolve_completed_current_continents_and_Stage_H', 'base_stitch_with_structural_marine_parent',
    'detailed_bathymetry_creation_and_marine_phase_checks', 'medium_terrain_hydrology_update',
    'dependent_marine_refresh_and_final_stitch', 'final_coupled_and_release_acceptance']
contract['required_inputs'].update({
    'completed_post_R108_R110_continent_manifest': None,
    'completed_R109_Stage_H_surfaces_and_body_identity': None,
    'new_base_stitch_with_geometry_ownership_and_completion_evidence': None,
    'R109_reef_creation_footprints_and_type_ledger': None,
    'coastal_dependency_ledger_with_provisional_mouth_status': None,
    'structural_parent_realization_on_new_wet_domain': None})
contract['protection'].update({
    'spatial_classes': ['locked', 'functional_guard', 'eligible', 'author_authorized_creation'],
    'locked_feature_delta': 'zero_outside_explicit_author_authorized_creation_footprints',
    'authorized_creation': 'R109_reef_geometry_with_named_authority_scope_and_tests',
    'future_medium_fjord_corridors_unlocked_now': False,
    'exception_may_change_unrelated_exchange_controls': False})
contract['reef_creation'] = {
    'authority': 'R109-2_and_R109-3', 'adopted_rule': 'A', 'coldest_season_SST_min_C': 18.0,
    'mouth_Q_min_m3_s': 1000.0, 'exclusion_radius_km': '20 * sqrt(Q_m3_s / 1000)',
    'distance': 'physical_great_circle_with_periodic_longitude',
    'SST_and_discharge_generation_hashes_required': True,
    'discharge_statistic_explicit': True, 'old_annual_band_is_placement_rule': False,
    'types': {'Titha_NW_bay': 'fringing', 'W-ISL-06': 'fringing',
        'W-ISL-02': 'fringing_with_barrier_segments', 'W-ISL-03/04': 'fringing_with_barrier_segments',
        'Mon_Alar_and_LP_Farhold_limb': 'barrier_with_lagoons',
        'Fain_Eversummer_Kyvan': 'fringing', 'Solis': 'include_barrier_segments_with_lagoons'},
    'Solis_quarter_to_third_share': 'R109_implementation_proposal_to_show_on_plate_not_exact_global_quota',
    'atolls_on_drawn_land': False, 'Titha_narrow_inlet_must_remain_open': True,
    'unknown_current_mouth_or_discharge': 'flag_affected_zone_do_not_certify_final_eligibility_continue_independent_coast',
    'later_routing_change': 'invalidate_and_recheck_affected_exclusions_and_report_authored_reef_conflicts'}
contract['creation']['phase'] = 'bathymetry_on_new_base_stitch_before_medium_terrain_update'
contract['creation']['new_stitch_resolved_not_legacy_defaults'] = True
contract['creation']['authoritative_feature_design_before_tiles'] = True
contract['state_and_process'].update({
    'new_living_reef_or_biome_inventory_automatic': False,
    'approved_R109_reef_substrate_creation_required': True,
    'present_mouths_are_future_routing_targets': False,
    'active_delta_branch_acceptance': 'actual_source_flow_flow_division_and_viable_grade_or_justified_hydraulics',
    'failed_audit_trial_is_approved_producer': False})
contract['coupling'].update({
    'mode': 'preserve_unaffected_interfaces_and_protected_controls_separately_account_for_authorized_changes',
    'comparison_domains': ['original_structural_parent', 'structural_realization_on_new_stitch', 'free_detail_candidate'],
    'authorized_coast_and_R109_effects': 'measure_separately_integrator_disposition_and_required_later_coupled_replay',
    'new_reef_mask_must_equal_old_absent_reef_mask': False,
    'marine_completion_implies_climate_revalidated': False})
contract['medium_update_interface'] = {
    'execution': 'after_marine_phase', 'source': 'ChatGPT/s12v2 audit/medium_handoff_v1/HANDOFF_PLAN.md',
    'fjord_selected_fraction': 0.4, 'bias': 'larger_eligible_complexes',
    'complex_mouth_bed_relative_to_sea_level_m': -100,
    'all_branches': True, 'branch_depth': 'inherit_fork_depth_never_reset',
    'continuous_depth_reduction_m': 5, 'distance_per_reduction_km': [8, 15],
    'termination': ['actual_valley_end', 'natural_emergence_to_sea_level_or_above'],
    'terrain_derived_mouths': True, 'old_mouth_seeding_or_snapping': False,
    'qualifying_super_rivers_minimum': {'ela_tarem': 1, 'karas_guran': 2, 'lp': 1},
    'marine_refresh': 'transitive_dependency_closure_then_affected_stitch_and_consumer_rechecks',
    'unchanged_deep_ocean_tiles': 'preserve_bit_exact_when_all_dependencies_match'}
contract['coastal_dependency_record_fields'] = [
    'feature_id', 'source_generations_and_hashes', 'mouth_id', 'receiver_id', 'routing_status',
    'discharge_and_statistic', 'support_and_guard_geometry', 'upstream_downstream_dependencies',
    'process_parent_and_deltas', 'affected_tiles', 'invalidation_rule', 'required_rechecks']
contract['required_gate_groups'].append('R109_reef_and_coastal_dependency_integrity')
contract['diagnostics'] = {
    'equal_physical_extents_and_final_display_sampling': True, 'common_depth_palette_and_illumination': True,
    'unexaggerated_grayscale_and_sections': True, 'pad_missing_reference_coverage': True,
    'independent_panel_fit_counts_as_equal_scale': False, 'flat_blue_water_is_seafloor_evidence': False,
    'old_T_IDs': 'stable_historical_labels', 'latest_audit_reference_count_topography_bathymetry': 66}
contract['completion'].update({
    'base_stitch_requires_finished_fine_marine_manifest': False,
    'world_stitch_requires_explicit_accepted_fine_marine_manifest': 'final_assembly_only',
    'milestones': ['marine_phase', 'combined_medium_and_marine_integration', 'final_coupled_release'],
    'unfinished_current_dependencies': 'explicit_deferred_not_pass',
    'later_phase_obligation_is_present_phase_pass': False})
(BASE / 'PROTECTION_AND_BUILD_CONTRACT.json').write_text(json.dumps(contract, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')

docs = [BASE / n for n in ['CLAUDE_START_HERE.md', 'BATHYMETRY_CREATION_INSTRUCTIONS.md',
    'CURRENT_STATE_AND_AUDIT_CROSSWALK.md', 'REFERENCE_AND_FEATURE_ATLAS.md', 'PROTECTION_AND_BUILD_CONTRACT.json']]
docs += [ROOT / 'ChatGPT/world_stitch_instructions_20260925/WORLD_STITCH_INSTRUCTIONS.md',
    ROOT / 'ChatGPT/s12v2 audit/medium_handoff_v1/CLAUDE_START_HERE.md']
links = []
for doc in docs:
    if doc.suffix != '.md':
        continue
    for first, second in re.findall(r'\]\((?:<([^>]+)>|([^\s)]+))\)', doc.read_text(encoding='utf-8')):
        target = first or second
        if target.startswith(('https://', 'http://')):
            links.append({'document': PV.rel(doc), 'target': target, 'kind': 'external_retained_not_refetched'})
            continue
        resolved = Path(unquote(target.split('#')[0]))
        if not resolved.is_absolute():
            resolved = doc.parent / resolved
        assert resolved.is_file(), f'Broken local link: {doc}: {target}'
        links.append({'document': PV.rel(doc), 'target': target, 'kind': 'local', 'exists': True})

assert contract['medium_update_interface']['branch_depth'] == 'inherit_fork_depth_never_reset'
assert contract['reef_creation']['adopted_rule'] == 'A'
assert all(v is None for v in contract['required_inputs'].values())
assert contract['completion']['production_bathymetry_changed_by_this_package'] is False
atlas = (BASE / 'REFERENCE_AND_FEATURE_ATLAS.md').read_text(encoding='utf-8')
assert all(f'**{recipe} ' in atlas for recipe in contract['creation']['recipe_ids'])
old_manifest = json.loads((BASE / 'package_provenance_v1/manifest.json').read_text(encoding='utf-8'))
for item in old_manifest['deliverables']:
    assert PV.sha256(OLD / Path(item['path']).name) == item['sha256'], 'Old deliverable backup mismatch'

sources = [
    'AGENTS.md', 'ChatGPT/AGENTS.md', 'prompts/CEAROI_MASTER_PROMPT_physical.md',
    'CEAROI_CURRENT_STATE_MANIFEST.md', 'CEAROI_S12_HANDOFF_2026-09-26b.md',
    'CEAROI_S12_TOPOGRAPHY_BUILD_AUDIT_2026-09-25.md', 'AUTHOR_DECISION_QUEUE.md',
    'AUTHOR_RULINGS_2026-09-29_R106.md', 'AUTHOR_RULINGS_2026-10-01_R107.md',
    'AUTHOR_RULINGS_2026-10-01_R108.md', 'AUTHOR_RULINGS_2026-10-01_R109.md',
    'AUTHOR_RULINGS_2026-10-01_R110.md', 'AUTHOR_RULINGS_2026-09-23_R73.md',
    'ChatGPT/s12v2 audit/AUDIT_REPORT_v1.md', 'ChatGPT/s12v2 audit/notes/04_marine_scope_v1.md',
    'ChatGPT/s12v2 audit/notes/03_delta_grade_review_v1.md',
    'ChatGPT/s12v2 audit/evidence/visual_source_inventory_v1.json',
    'ChatGPT/s12v2 audit/evidence/visual_review_crop_index_v1.json',
    'ChatGPT/s12v2 audit/medium_handoff_v1/HANDOFF_PLAN.md',
    'ChatGPT/s12v2 audit/medium_handoff_v1/AUTHOR_REQUEST.txt',
    'ChatGPT/s12v2 audit/medium_handoff_v1/REQUIREMENTS.json',
    'ChatGPT/s12v2 audit/medium_handoff_v1/SOURCE_MAP.md',
    'ChatGPT/CEAROI_BATHYMETRIC_DETAIL_PROPOSAL_2026-09-20.md',
    'v3_new_world/modeling/scripts/c1_world_stitch_v1.py',
    'v3_new_world/modeling/scripts/cearoi_reef_rule_v1.py',
    'v3_new_world/modeling/scripts/c1_bathymetry_stageb_v7.py',
    'v3_new_world/modeling/scripts/c1_bathymetry_gates_v4.py',
    'v3_new_world/modeling/intermediates/rf1/bathymetry_20260922_v7/report.json',
    'v3_new_world/modeling/intermediates/rf1/bathymetry_20260922_v7/gates_v4.json',
    'v3_new_world/modeling/intermediates/rf1/bathymetry_20260922_v7/passage_contracts_applied.json',
    'v3_new_world/modeling/intermediates/rf1/world_island_frames_20261001_v1/frames_index.json']
assert all((ROOT / s).is_file() for s in sources)
OUT.mkdir()
records = []
for index, path in enumerate([ROOT / s for s in sources] + docs + list(OLD.iterdir())):
    data = path.read_bytes()
    # Flat numbered copies avoid Windows path limits; records retain original paths.
    dst = OUT / 'source_snapshot' / f'{index:03d}{path.suffix}'
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(data)
    digest = hashlib.sha256(data).hexdigest()
    assert PV.sha256(dst) == digest
    records.append({'path': PV.rel(path), 'sha256': digest, 'snapshot': dst.relative_to(OUT).as_posix()})

rf = ROOT / 'v3_new_world/modeling/intermediates/rf1'
observations = []
for path in sorted(rf.iterdir()):
    if path.is_dir() and (path.name.startswith(('world_stitch_', 'bathymetry_', 'world_island_frames_', 'drainage_integrity_20261001'))):
        observations.append({'path': PV.rel(path), 'directory_exists': True,
            'completion_inferred_from_presence': False,
            'top_level_files': sorted(p.name for p in path.iterdir() if p.is_file())})
reference_counts = {}
for name in ['topography and bathymetry', 'Hydrology']:
    folder = ROOT / 'Review/3rd party Reference images' / name
    reference_counts[name] = sum(p.suffix.lower() in {'.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff', '.bmp'} for p in folder.rglob('*') if p.is_file())
inventory = json.loads((ROOT / 'ChatGPT/s12v2 audit/evidence/visual_source_inventory_v1.json').read_text(encoding='utf-8'))
audit_refs = [s for s in inventory['sources'] if s['group'] == 'references']
assert len(audit_refs) == 66
write = lambda name, obj: (OUT / name).write_text(json.dumps(obj, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
write('observed_state.json', {'observed_at': datetime.now().astimezone().isoformat(), 'directories': observations,
    'live_reference_counts': reference_counts, 'audit_topography_bathymetry_reference_count': len(audit_refs),
    'scope': 'Metadata only. No full numeric field validation, model execution or completion inference.'})
deliverables = [{'path': PV.rel(p), 'sha256': PV.sha256(p)} for p in docs]
validation = {'scope': 'Documentation links, contract consistency, retained recipe coverage and preservation only',
    'local_links_passed': sum(x['kind'] == 'local' for x in links), 'links': links,
    'contract_json_valid': True, 'runtime_inputs_intentionally_unpopulated': True,
    'original_three_deliverable_hashes_match_backups': True, 'recipe_count': 14,
    'audit_reference_count_verified': len(audit_refs), 'source_snapshot_files': len(records),
    'physical_tests_run': False, 'external_sources_refetched': False,
    'word_counts': {p.name: len(p.read_text(encoding='utf-8').split()) for p in docs if p.suffix == '.md'}}
write('validation.json', validation)
manifest = {'created': datetime.now().astimezone().isoformat(), 'status': 'updated_instruction_handoff_not_model_release',
    'authority': contract['authority'], 'deliverables': deliverables, 'inputs': records,
    'prior_package': 'package_provenance_v1', 'backups': '_pre-update_20261001_v1',
    'validation': 'validation.json', 'state_observation': 'observed_state.json',
    'preserved_failed_attempt': 'package_provenance_v2_interrupted_1: nested snapshot hit Windows path length; no model outputs affected'}
write('manifest.json', manifest)
PV.write_provenance(OUT, {
    'why': {'authority': 'Author 2026-10-01 bathymetry handoff update; R73-1',
        'reason': 'Reconcile current rulings, stitch dependency and audit/medium handoff with protected marine creation',
        'requested_by': 'author via Codex'},
    'run': {'command': sys.argv, 'cwd': str(Path.cwd()), 'return_code': 0},
    'code': PV.code_record(Path(__file__)), 'inputs': records, 'freeze': None, 'seeds': {},
    'parameters': {'model_run': False, 'revision': 2}, 'environment': PV.environment(),
    'outputs': PV.files_of(OUT), 'producer_report': manifest,
    'note': 'ChatGPT documentation changed only; no root authority, physical arrays, canon or production pointers changed.'})
print(json.dumps({'package': str(OUT), 'local_links': validation['local_links_passed'],
    'snapshot_files': len(records), 'live_reference_counts': reference_counts, 'physical_tests_run': False}))
