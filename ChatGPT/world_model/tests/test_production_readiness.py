"""Requirement/boundary/state tests for production readiness, without local GIS."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from world_model.contracts import ContractError
from world_model.production_readiness import audit_manifest, project_path, reference_bank_status, validate_manifest
from world_model.safe_io import file_identity

ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v3.json"


class ProductionReadinessTests(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(MANIFEST.read_text(encoding="utf-8"))

    def test_actual_inventory_is_valid_but_not_production_acceptance(self):
        report = audit_manifest(self.doc, ROOT)
        self.assertTrue(report["manifest_valid"])
        self.assertFalse(report["production_ready"])
        self.assertFalse(report["production_authorized"])
        self.assertFalse(report["local_assets_verified"])
        self.assertEqual(report["district_count"], 105)
        self.assertIn("fine_stage_integration", report["blockers"])
        self.assertNotIn("district_reference_bank_requirements_unmet", report["blockers"])
        self.assertFalse(report["reference_library_targets_met"])
        self.assertTrue(report["reference_library_gaps"])
        self.assertEqual(report["reference_readiness_basis"], "scoped_carver_evidence")
        self.assertIn("scientific_evidence_semantics_unverified", report["blockers"])
        self.assertEqual(report["reference_bank_checks"][0]["metadata_eligible_examples"], 0)

    def representative_bank(self, count=7, area=1500):
        proof = dict(path=MANIFEST.relative_to(ROOT).as_posix(), sha256=file_identity(MANIFEST)['sha256'])
        return dict(id='manufactured-metadata', examples=[dict(
            id=f'example-{i}', effective_resolution_m=50,
            representative_sample=dict(area_km2=area, region_id=f'region-{i}',
                physical_area_id=f'landscape-{i}', continent=('Asia', 'Europe', 'North America')[i % 3],
                qualification_status='qualified', qualification_evidence=[proof],
                landscape_context_evidence=[proof])) for i in range(count)])

    def test_incomplete_library_does_not_invalidate_development_manifest(self):
        for count in (0,2):
            document=deepcopy(self.doc)
            document['reference_banks'][0]['examples']=document['reference_banks'][0]['examples'][:count]
            with self.subTest(count=count):
                report=audit_manifest(document,ROOT)
                self.assertTrue(report['manifest_valid'])
                self.assertFalse(report['reference_library_targets_met'])
                self.assertFalse(report['production_ready'])
                self.assertIn('fine_stage_integration',report['blockers'])
                self.assertIn('scientific_evidence_semantics_unverified',report['blockers'])

    def test_confirmed_study_inventory_preserves_historical_runner_and_open_gates(self):
        current = json.loads((MANIFEST.parent / 'lp_production_manifest_v4.json').read_text(encoding='utf-8'))
        report = audit_manifest(current, ROOT)
        bank = report['reference_bank_checks'][0]
        self.assertEqual(bank['size_screen']['examples'], 7)
        self.assertAlmostEqual(bank['size_screen']['area_km2'], 11096.3325)
        self.assertEqual(bank['size_screen']['continents'], ['Europe', 'North America', 'Oceania'])
        self.assertEqual(bank['size_screen']['author_review_confirmed_examples'], 3)
        self.assertEqual(bank['metadata_eligible_examples'], 0)
        self.assertFalse(report['production_ready'])
        self.assertFalse(report['production_authorized'])
        for key in ('stages', 'code', 'runner_binding', 'gates', 'districts', 'preservation'):
            self.assertEqual(current[key], self.doc[key], key)

    def test_uruguay_confirmation_replaces_old_accounting_without_releasing_generation(self):
        previous = json.loads((MANIFEST.parent / 'lp_production_manifest_v4.json').read_text(encoding='utf-8'))
        current = json.loads((MANIFEST.parent / 'lp_production_manifest_v5.json').read_text(encoding='utf-8'))
        report = audit_manifest(current, ROOT)
        check = report['reference_bank_checks'][0]
        self.assertEqual(check['size_screen']['examples'], 8)
        self.assertAlmostEqual(check['size_screen']['area_km2'], 12322.325625)
        self.assertEqual(check['size_screen']['continents'], ['Europe', 'North America', 'Oceania', 'South America'])
        self.assertEqual(check['size_screen']['author_review_confirmed_examples'], 4)
        self.assertEqual(check['metadata_eligible_examples'], 0)
        self.assertFalse(report['production_ready'])
        self.assertFalse(report['production_authorized'])
        old = {x['id']: x['representative_sample'] for x in previous['reference_banks'][0]['examples']}
        for example in current['reference_banks'][0]['examples']:
            sample = example['representative_sample']
            if example['id'] == 'uruguay_lomadas':
                self.assertEqual(len(sample['frames']), 1)
                self.assertEqual(sample['frames'][0]['mask_key'], 'candidate')
                self.assertEqual(sample['frames'][0]['mask']['sha256'],
                                 'a808ccc87ba8ab3efc96f536e1a2d35890c19a676a2734a4bfda3600ba2e989b')
                self.assertEqual(sample['historical_representative_sample']['frames'], old[example['id']]['frames'])
                self.assertEqual(sample['author_review_status'], 'confirmed')
                self.assertIsNone(sample['core_area_km2'])  # Mixed landscape is not all A1 core.
            else:
                self.assertEqual(sample['frames'], old[example['id']]['frames'])
                self.assertEqual(sample['area_km2'], old[example['id']]['area_km2'])
        for key in ('stages', 'code', 'runner_binding', 'gates', 'districts', 'preservation'):
            self.assertEqual(current[key], previous[key], key)

    def test_use_qualified_inventory_preserves_sources_and_terrain_holds(self):
        previous = json.loads((MANIFEST.parent / 'lp_production_manifest_v5.json').read_text(encoding='utf-8'))
        current = json.loads((MANIFEST.parent / 'lp_production_manifest_v6.json').read_text(encoding='utf-8'))
        report = audit_manifest(current, ROOT)
        bank = report['reference_bank_checks'][0]
        self.assertTrue(bank['metadata_meets_targets'])
        self.assertEqual(bank['metadata_eligible_examples'], 8)
        self.assertAlmostEqual(bank['metadata_eligible_area_km2'], 12322.325625)
        self.assertEqual(len(bank['continents']), 4)
        self.assertFalse(bank['scientifically_qualified'])
        self.assertFalse(report['production_ready'])
        old = {e['id']: e for e in previous['reference_banks'][0]['examples']}
        for example in current['reference_banks'][0]['examples']:
            sample = example['representative_sample']
            self.assertEqual(sample['frames'], old[example['id']]['representative_sample']['frames'])
            self.assertEqual(sample['qualification_scope'], 'relative_landform_comparison')
            self.assertIsNone(sample['consumer_contract']['uncertainty']['local_error_sigma_m'])
            self.assertIn('earth_patch_seed', sample['consumer_contract']['prohibited_uses'])
        for key in ('stages', 'code', 'runner_binding', 'gates', 'districts', 'preservation', 'local_assets'):
            self.assertEqual(current[key], previous[key], key)

    def test_use_qualification_requires_its_executable_policy(self):
        current = json.loads((MANIFEST.parent / 'lp_production_manifest_v6.json').read_text(encoding='utf-8'))
        sample = current['reference_banks'][0]['examples'][0]['representative_sample']
        sample['consumer_contract']['uncertainty']['inverse_variance_weight'] = 1
        with self.assertRaises(ContractError):
            audit_manifest(current, ROOT)

    def test_reference_bank_sample_area_and_total_are_separate(self):
        bank = self.representative_bank(area=1000)
        report = reference_bank_status(bank)
        self.assertEqual(report['metadata_eligible_examples'], 7)
        self.assertEqual(report['metadata_eligible_area_km2'], 7000)
        self.assertFalse(report['metadata_meets_targets'])
        bank['examples'][0]['representative_sample']['area_km2'] = 4000
        self.assertTrue(reference_bank_status(bank)['metadata_meets_targets'])  # exactly 10,000
        for area in (1000, 5000):
            changed = self.representative_bank()
            changed['examples'][0]['representative_sample']['area_km2'] = area
            self.assertTrue(reference_bank_status(changed)['metadata_meets_targets'])
        for area in (999.9, 5000.1, 0, True, float('nan'), float('inf'), '1500'):
            with self.subTest(area=area):
                changed = self.representative_bank()
                changed['examples'][0]['representative_sample']['area_km2'] = area
                self.assertFalse(reference_bank_status(changed)['metadata_meets_targets'])

    def test_reference_bank_count_geography_and_quality(self):
        for count, expected in ((6, False), (7, True), (15, True), (16, False)):
            self.assertEqual(reference_bank_status(self.representative_bank(count))['metadata_meets_targets'], expected)
        for field, value in (('physical_area_id', 'landscape-1'), ('region_id', 'region-1'),
                             ('qualification_status', 'raw'), ('qualification_evidence', []),
                             ('landscape_context_evidence', []), ('continent', 'unknown')):
            with self.subTest(field=field):
                changed = self.representative_bank()
                changed['examples'][0]['representative_sample'][field] = value
                self.assertFalse(reference_bank_status(changed)['metadata_meets_targets'])

    def test_continental_feasibility_needs_evidence_not_an_unexplored_gap(self):
        bank = self.representative_bank()
        for example in bank['examples']:
            example['representative_sample']['continent'] = 'Europe'
        bank['continental_exception'] = dict(status='not_feasible', reason='Only surveyed here so far')
        self.assertFalse(reference_bank_status(bank)['metadata_meets_targets'])
        bank['continental_exception']['evidence'] = bank['examples'][0]['representative_sample']['qualification_evidence']
        report = reference_bank_status(bank)
        self.assertTrue(report['metadata_meets_targets'])
        self.assertFalse(report['continental_target_met'])
        self.assertFalse(report['scientifically_qualified'])  # a citation cannot prove impossibility

    def test_size_screen_preserves_progress_without_promoting_review_to_qualification(self):
        bank = self.representative_bank()
        for example in bank['examples']:
            example['representative_sample']['qualification_status'] = 'review_confirmed_qualification_open'
            example['representative_sample']['author_review_status'] = 'confirmed'
        report = reference_bank_status(bank)
        self.assertEqual(report['size_screen']['examples'], 7)
        self.assertEqual(report['size_screen']['area_km2'], 10500)
        self.assertTrue(report['size_screen']['numerical_targets_met'])
        self.assertEqual(report['size_screen']['author_review_confirmed_examples'], 7)
        self.assertFalse(report['size_screen']['qualified'])
        self.assertEqual(report['metadata_eligible_examples'], 0)
        self.assertFalse(report['metadata_meets_targets'])
        duplicate = deepcopy(bank['examples'][0])
        duplicate['id'] = 'second-download-of-same-region'
        duplicate['representative_sample']['region_id'] = ' REGION-0 '
        duplicate['representative_sample']['physical_area_id'] = ' LANDSCAPE-0 '
        bank['examples'].append(duplicate)
        report = reference_bank_status(bank)
        self.assertEqual(report['size_screen']['examples'], 7)
        self.assertEqual(report['size_screen']['area_km2'], 10500)
        self.assertFalse(report['samples'][-1]['size_screened'])

    def test_size_screen_rejects_invalid_area_resolution_and_identity(self):
        for field, value in (('area_km2', True), ('area_km2', float('nan')),
                             ('area_km2', 999), ('area_km2', 5001),
                             ('region_id', ''), ('physical_area_id', None),
                             ('continent', 'unknown')):
            bank = self.representative_bank()
            bank['examples'][0]['representative_sample'][field] = value
            self.assertEqual(reference_bank_status(bank)['size_screen']['examples'], 6)
        bank = self.representative_bank()
        bank['examples'][0]['effective_resolution_m'] = 51
        self.assertEqual(reference_bank_status(bank)['size_screen']['examples'], 6)

    def test_bank_evidence_hashes_and_no_generation_area_cap(self):
        bank = self.representative_bank()
        current = self.doc['reference_banks'][0]
        for index, example in enumerate(current['examples']):
            example.update(deepcopy(bank['examples'][index % 7]))
            example['id'] = f'example-{index}'
            example['representative_sample'].update(region_id=f'region-{index}', physical_area_id=f'landscape-{index}')
        report = audit_manifest(self.doc, ROOT)
        self.assertTrue(report['reference_bank_checks'][0]['metadata_meets_targets'])
        self.assertFalse(report['production_ready'])
        self.assertFalse(report['district_reference_bank_requirements']['generation_area_limited_by_reference_area'])
        current['examples'][0]['representative_sample']['qualification_evidence'][0]['sha256'] = '0' * 64
        with self.assertRaisesRegex(ContractError, 'Changed bound file'):
            audit_manifest(self.doc, ROOT)

    def test_correct_hashes_and_self_declared_passes_never_prove_science(self):
        # The planning manifest is real JSON with a correct hash, not measured
        # terrain or author acceptance evidence. Reusing it must not prove readiness.
        proof = dict(path=MANIFEST.relative_to(ROOT).as_posix(), sha256=file_identity(MANIFEST)['sha256'])
        self.doc['state'] = 'qualified'
        # Extend the bank scope explicitly so the document is structurally
        # consistent; structural consistency still must not buy readiness.
        self.doc['reference_banks'][0]['district_ids'] = [d['id'] for d in self.doc['districts']]
        for gate in self.doc['gates']:
            gate.update(status='passed', evidence=[proof])
        for district in self.doc['districts']:
            district.update(subclass_status='verified', bank_ids=[self.doc['reference_banks'][0]['id']],
                            binding_evidence=[proof])
        report = audit_manifest(self.doc, ROOT)
        self.assertFalse(report['production_ready'])
        self.assertIn('scientific_evidence_semantics_unverified', report['blockers'])
        self.assertEqual(report['evidence_validation'], 'identity_only')

    def test_truthy_evidence_is_not_a_bound_evidence_record(self):
        for evidence in ({'measured': True}, [True], [{'path': 'fake.json', 'sha256': True}]):
            with self.subTest(evidence=evidence):
                self.doc['gates'][0].update(status='passed', evidence=evidence)
                with self.assertRaisesRegex(ContractError, 'Bound evidence'):
                    validate_manifest(self.doc)

    def test_resolution_regression_and_unearned_release_refused(self):
        for field, value in (("land_spacing_m", 250), ("land_spacing_m", True),
                             ("state", "qualified"), ("production_authorized", True)):
            with self.subTest(field=field, value=value):
                changed = deepcopy(self.doc); changed[field] = value
                with self.assertRaises(ContractError):
                    validate_manifest(changed)

    def test_fifty_metre_plan_and_selected_finer_stages_are_valid(self):
        self.doc['land_spacing_m'] = 50
        validate_manifest(self.doc)  # Existing 25 m stages retain finer detail.
        for stage in self.doc['stages']:
            stage['retained_spacing_m'] = 50
        validate_manifest(self.doc)

    def test_land_and_stage_resolution_boundaries(self):
        for spacing in (0, -1, 51, 90, True, 50.0, None):
            with self.subTest(land_spacing=spacing):
                changed = deepcopy(self.doc); changed['land_spacing_m'] = spacing
                with self.assertRaises(ContractError): validate_manifest(changed)
        for spacing in (0, -1, 51, True, 50.0):
            with self.subTest(stage_spacing=spacing):
                changed = deepcopy(self.doc); changed['land_spacing_m'] = 50
                changed['stages'][0]['retained_spacing_m'] = spacing
                with self.assertRaises(ContractError): validate_manifest(changed)
        self.doc['stages'][0]['retained_spacing_m'] = 50
        with self.assertRaises(ContractError): validate_manifest(self.doc)  # Declared 25 m refinement cannot lose detail.

    def test_representative_source_resolution_ceiling(self):
        for resolution in (1, 30.9, 50):
            with self.subTest(resolution=resolution):
                self.doc['reference_banks'][0]['examples'][0]['effective_resolution_m'] = resolution
                validate_manifest(self.doc)
        for resolution in (0, -1, 50.01, 90, True, float('nan'), float('inf'), '30'):
            with self.subTest(resolution=resolution):
                self.doc['reference_banks'][0]['examples'][0]['effective_resolution_m'] = resolution
                with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_feedback_requirement_is_explicit_and_not_claimed_implemented(self):
        report = audit_manifest(self.doc, ROOT)
        self.assertEqual(report['global_land_goal_m'], 50)
        self.assertEqual(report['plan_land_spacing_m'], 25)
        cycle = report['build_cycle_requirement']
        self.assertEqual(cycle['sequence'], ['initial_terrain', 'hydrology_and_climate',
                         'terrain_refinement', 'affected_downstream_recalculation'])
        self.assertEqual(cycle['status'], 'diagnostic_step_integrated_full_cycle_unverified')
        self.assertIn('--refinement-feedback', cycle['diagnostic_runner'])
        self.assertIn('authored_features', cycle['preserve'])
        self.assertIn('terrain_hydrology_climate_feedback_unverified', report['blockers'])
        self.assertFalse(report['production_ready'])
        self.assertEqual(report['terrain_policy']['sha256'],
                         file_identity(ROOT / report['terrain_policy']['path'])['sha256'])

    def test_library_counts_do_not_gate_schema_but_duplicate_ids_still_fail(self):
        original = self.doc["reference_banks"][0]["examples"]
        for count in (0,2,6,7,15,16):
            changed = deepcopy(self.doc)
            changed["reference_banks"][0]["examples"] = [dict(original[0], id=f"synthetic-{i}") for i in range(count)]
            validate_manifest(changed)  # Schema only; distinct names do not qualify GIS.
        self.doc["reference_banks"][0]["examples"][1]["id"] = original[0]["id"]
        with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_historical_six_area_manifests_are_readable_without_production_release(self):
        for version in (1, 2):
            historical = MANIFEST.with_name(f"lp_production_manifest_v{version}.json")
            with self.subTest(version=version):
                report=audit_manifest(json.loads(historical.read_text(encoding="utf-8")),ROOT)
                self.assertTrue(report['manifest_valid'])
                self.assertFalse(report['production_ready'])
                self.assertIn('scientific_evidence_semantics_unverified',report['blockers'])

    def test_absent_evidence_and_unbound_subclasses_cannot_pass(self):
        self.doc["gates"][0]["status"] = "passed"
        with self.assertRaises(ContractError): validate_manifest(self.doc)
        self.doc["gates"][0]["status"] = "open"
        self.doc["districts"][0]["subclass_status"] = "verified"
        with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_dependency_cycle_and_missing_stage_code_refused(self):
        self.doc["stages"][0]["depends_on"] = [self.doc["stages"][-1]["id"]]
        with self.assertRaises(ContractError): validate_manifest(self.doc)
        self.doc["stages"][0]["depends_on"] = []
        self.doc["stages"][0]["candidate_path"] = "missing.py"
        with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_retired_file_cap_and_overallocated_time_refused(self):
        self.doc["integration_proposal"]["limits"]["file_count_cap"] = 3000
        with self.assertRaises(ContractError): validate_manifest(self.doc)
        self.doc["integration_proposal"]["limits"]["file_count_cap"] = None
        self.doc["integration_proposal"]["phases"][0]["owned_seconds"] = 28801
        with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_changed_code_identity_is_not_silently_accepted(self):
        self.doc["code"][0]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ContractError, "Changed bound file"):
            audit_manifest(self.doc, ROOT)

    def test_unsafe_paths_refused_without_opening_them(self):
        for path in ("../outside", "/outside", "C:/outside", "a\\outside", ""):
            with self.subTest(path=path), self.assertRaises(ContractError):
                project_path(ROOT, path)
        self.doc["local_assets"][0]["path"] = "../outside"
        with self.assertRaises(ContractError): audit_manifest(self.doc, ROOT)

    def test_missing_bound_evidence_does_not_turn_into_skipped_success(self):
        self.doc["gates"][0].update(status="passed", evidence=[{"path": "nonexistent-science-proof.json", "sha256": "0"*64}])
        with self.assertRaisesRegex(ContractError, "Missing bound file"):
            audit_manifest(self.doc, ROOT)

    def test_verified_binding_requires_readable_matching_evidence(self):
        declared = self.doc['reference_banks'][0]['district_ids'][0]
        row = next(d for d in self.doc['districts'] if d['id'] == declared)
        row.update(subclass_status='verified', bank_ids=['rolling_dendritic_plains'],
                   binding_evidence=[{'path': 'missing-binding.json', 'sha256': '0'*64}])
        with self.assertRaisesRegex(ContractError, 'Missing bound file'):
            audit_manifest(self.doc, ROOT)

    def test_numerical_boundary_cannot_be_promoted_to_author_constraint(self):
        self.doc['preservation']['numerical_boundaries_fixed'] = True
        with self.assertRaises(ContractError):
            validate_manifest(self.doc)

    def test_bank_asset_must_match_the_checked_local_inventory(self):
        # 8 Nov review finding 1: a bank asset detached from the canonical
        # inventory is refused even when large local data is not read.
        for change in ({'path': 'nonexistent-bank-source.npz', 'sha256': '0' * 64},
                       {'sha256': '0' * 64}):
            with self.subTest(change=change):
                changed = deepcopy(self.doc)
                changed['reference_banks'][0]['examples'][0]['assets'][0].update(change)
                with self.assertRaisesRegex(ContractError, 'Bank asset'):
                    validate_manifest(changed)
        duplicated = deepcopy(self.doc)
        duplicated['local_assets'].append(dict(duplicated['local_assets'][0]))
        with self.assertRaisesRegex(ContractError, 'Duplicate path'):
            validate_manifest(duplicated)
        validate_manifest(self.doc)  # the real inventory still validates unchanged

    def test_cited_bank_must_declare_the_district(self):
        # 8 Nov review finding 2: a valid bank name does not imply that the
        # bank's declared scope covers this district.
        bank = self.doc['reference_banks'][0]
        row = self.doc['districts'][0]
        self.assertNotIn(row['id'], bank['district_ids'])
        evidence = [dict(self.doc['reused_evidence']['soft_profile_join_qualification_20261107'])]
        for status in ('verified', 'partially_bound'):
            with self.subTest(status=status):
                changed = deepcopy(self.doc)
                changed['districts'][0].update(subclass_status=status, bank_ids=[bank['id']],
                                               binding_evidence=evidence)
                with self.assertRaisesRegex(ContractError, 'does not declare'):
                    validate_manifest(changed)
