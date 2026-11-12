"""Requirement/boundary/state tests for production readiness, without local GIS."""
from copy import deepcopy
import json
from pathlib import Path
import unittest

from world_model.contracts import ContractError
from world_model.production_readiness import audit_manifest, project_path, validate_manifest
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

    def test_bank_reference_count_boundaries_and_duplicates(self):
        original = self.doc["reference_banks"][0]["examples"]
        for count, accepted in ((0, False), (6, False), (7, True), (15, True), (16, False)):
            changed = deepcopy(self.doc)
            changed["reference_banks"][0]["examples"] = [dict(original[0], id=f"synthetic-{i}") for i in range(count)]
            if accepted:
                validate_manifest(changed)  # Schema only; distinct names do not qualify GIS.
            else:
                with self.assertRaises(ContractError): validate_manifest(changed)
        self.doc["reference_banks"][0]["examples"][1]["id"] = original[0]["id"]
        with self.assertRaises(ContractError): validate_manifest(self.doc)

    def test_historical_six_area_manifests_fail_current_count_law(self):
        for version in (1, 2):
            historical = MANIFEST.with_name(f"lp_production_manifest_v{version}.json")
            with self.subTest(version=version), self.assertRaisesRegex(ContractError, "7-15"):
                validate_manifest(json.loads(historical.read_text(encoding="utf-8")))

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
