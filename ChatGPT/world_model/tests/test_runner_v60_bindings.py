"""Runner v60 / manifest v2 binding regressions; no runner import, no terrain.

The null path is the load-bearing claim: with no --bind flag, runner v60 must
present exactly runner v59's producer selections. The conditions are compared
after substituting an empty binding set into every extracted condition, so a
swap that leaks into the default path fails here. The hold must remain, and the
stored manifest v2 binding must statically resolve every stage. None of this is
integration, qualification or launch authority.
"""
import ast
import json
from pathlib import Path
import subprocess
import sys
import unittest

from world_model.production_readiness import audit_manifest
from world_model.contracts import ContractError
from world_model.runner_bindings import extract_file

ROOT = Path(__file__).resolve().parents[3]
V59 = ROOT / "v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py"
V60 = ROOT / "v3_new_world/modeling/scripts/c1_s12_medium_chain_v60.py"
MANIFEST_V1 = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v1.json"
MANIFEST_V3 = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v3.json"


def null_condition(condition):
    """Evaluate one extracted condition with bound = frozenset(); None = no constraint."""
    node = _simplify(ast.parse(condition, mode="eval").body)
    if node is True:
        return None
    if node is False:
        return False
    return ast.unparse(node)


def _simplify(node):
    if (isinstance(node, ast.Compare) and len(node.ops) == 1 and isinstance(node.ops[0], ast.In)
            and isinstance(node.comparators[0], ast.Name) and node.comparators[0].id == "bound"):
        return False
    if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.Not):
        inner = _simplify(node.operand)
        if inner is True:
            return False
        if inner is False:
            return True
        return ast.UnaryOp(ast.Not(), inner)
    if isinstance(node, ast.BoolOp):
        values = [_simplify(value) for value in node.values]
        if isinstance(node.op, ast.Or):
            if any(value is True for value in values):
                return True
            values = [value for value in values if value is not False]
            if not values:
                return False
        else:
            if any(value is False for value in values):
                return False
            values = [value for value in values if value is not True]
            if not values:
                return True
        return values[0] if len(values) == 1 else ast.BoolOp(node.op, values)
    return node


def null_selections(doc):
    """(stage, producer, normalized conditions) rows reachable with no binding."""
    rows = []
    for stage in doc["stages"]:
        for option in stage["options"]:
            conditions = [null_condition(c) for c in stage["conditions"] + option["when"]]
            if any(condition is False for condition in conditions):
                continue
            rows.append((stage["stage"], option["producer"],
                         tuple(c for c in conditions if c is not None)))
    return rows


class NullPathEquivalenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v59 = extract_file(V59)
        cls.v60 = extract_file(V60)

    def test_no_bind_flag_preserves_every_v59_selection(self):
        v59_rows = null_selections(self.v59)
        v60_rows = null_selections(self.v60)
        new_stages = {"fit_floor", "comparison", "gis_export"}
        self.assertEqual([row for row in v60_rows if row[0] not in new_stages], v59_rows)

    def test_new_stages_are_unreachable_without_their_binding(self):
        v60_rows = null_selections(self.v60)
        self.assertEqual([row for row in v60_rows
                          if row[0] in {"fit_floor", "comparison", "gis_export"}], [])

    def test_the_hold_remains_and_names_no_hard_coded_spacing(self):
        holds = self.v60["holds"]
        self.assertEqual([hold["function"] for hold in holds],
                         ["_require_qualified_earth_workflow"])
        self.assertIn("EARTH_WORKFLOW_HOLD", holds[0]["message"])
        self.assertNotIn("250 m", holds[0]["message"])
        source = V60.read_text(encoding="utf-8")
        self.assertNotIn('"250 m workflow', source)

    def test_fine_review_ladder_is_unchanged(self):
        for doc in (self.v59, self.v60):
            fine = [c for c in doc["other_commands"] if c["function"] == "_fine_plains_review"]
            self.assertEqual([o["producer"] for o in fine[0]["options"]],
                             ["l3_plains_stage_v95.py", "l3_plains_stage_v94.py",
                              "l3_plains_stage_v93.py", "l3_plains_stage_v78.py",
                              "l3_plains_stage_v75.py", "l3_plains_stage_v58.py"])

    def test_declarations_name_the_manifest_candidates(self):
        declared = {stage: row["producer"] for stage, row in self.v60["declarations"].items()}
        self.assertEqual(declared["controls"], "l3_source_support_v26.py")
        self.assertEqual(declared["uplift"], "l3_uplift_field_v35.py")
        self.assertEqual(declared["gis_export"],
                         "ChatGPT/gis_conversion_pilot_20261002_v1/run_pilot_v3.py")
        self.assertEqual(self.v59["declarations"], {})

    def test_runtime_hold_fires_and_reads_the_manifest_spacing(self):
        result = subprocess.run([sys.executable, "-B", str(V60), "lp", "tag", "work"],
                                capture_output=True, text=True, cwd=str(V60.parent), timeout=120)
        self.assertNotEqual(result.returncode, 0)
        message = result.stdout + result.stderr
        self.assertIn("EARTH_WORKFLOW_HOLD", message)
        self.assertIn("retained 25 m", message)
        self.assertNotIn("250 m", message)


class ManifestV3BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = json.loads(MANIFEST_V3.read_text(encoding="utf-8"))

    def test_v3_resolves_every_stage_and_v1_declares_no_binding(self):
        report = audit_manifest(self.doc, ROOT)
        self.assertTrue(report["manifest_valid"])
        self.assertFalse(report["production_ready"])
        binding = report["runner_binding"]
        self.assertEqual(binding["stages_observed"], 14)
        self.assertEqual(binding["declared_stages"], ["controls"])
        self.assertTrue(any("EARTH_WORKFLOW_HOLD" in hold for hold in binding["holds"]))
        v1 = json.loads(MANIFEST_V1.read_text(encoding="utf-8"))
        self.assertNotIn("runner_binding", v1)
        old_report=audit_manifest(v1, ROOT)
        self.assertTrue(old_report['manifest_valid'])
        self.assertIsNone(old_report['runner_binding'])
        self.assertFalse(old_report['production_ready'])

    def test_v3_pins_the_reconciled_lineage(self):
        stages = {stage["id"]: stage for stage in self.doc["stages"]}
        self.assertEqual(stages["uplift"]["candidate_path"],
                         "v3_new_world/modeling/scripts/l3_uplift_field_v35.py")
        self.assertEqual(stages["fit_floor"]["candidate_path"],
                         "v3_new_world/modeling/scripts/l3_mountain_lem_v64.py")
        self.assertEqual(stages["fit_floor"]["depends_on"], ["mountain_carve"])
        self.assertEqual(stages["seams"]["depends_on"], ["fit_floor"])
        self.assertEqual(stages["mountain_carve"]["candidate_path"],
                         "v3_new_world/modeling/scripts/l3_mountain_lem_v63.py")
        names = {record["name"] for record in self.doc["accepted_lineage"]["records"]}
        self.assertIn("accepted_local_drainage_repair_surface", names)

    def test_v3_carries_the_environment_lock_and_coverage(self):
        lock = self.doc["environment_lock"]
        self.assertTrue(lock["python"])
        self.assertIn("numpy", lock["packages"])
        coverage = self.doc["coverage"]
        self.assertEqual((coverage["mapped_instances"], coverage["bound_partial"],
                          coverage["blocked"]), (105, 1, 104))
        self.assertFalse(self.doc["production_authorized"])

    def test_the_approved_allowance_carries_its_recorded_authority(self):
        proposal = self.doc["integration_proposal"]
        self.assertEqual(proposal["limits"]["status"], "approved_by_author")
        self.assertEqual(proposal["approval"]["verbatim"], "Yes, approved")
        self.assertEqual(proposal["approval"]["date"], "2026-11-08")
        self.assertEqual(proposal["limits"]["owned_seconds"], 28800)
        self.assertEqual(proposal["limits"]["terrain_attempts"], 8)
        self.assertEqual(proposal["limits"]["comparison_layouts"], 12)

    def test_an_approved_status_without_authority_is_refused(self):
        doc = json.loads(MANIFEST_V3.read_text(encoding="utf-8"))
        del doc["integration_proposal"]["approval"]
        with self.assertRaises(ContractError):
            audit_manifest(doc, ROOT)

    def test_a_changed_runner_identity_is_refused(self):
        doc = json.loads(MANIFEST_V3.read_text(encoding="utf-8"))
        doc["runner_binding"]["runner_sha256"] = "0" * 64
        with self.assertRaises(ContractError):
            audit_manifest(doc, ROOT)

    def test_an_alias_for_an_unknown_stage_is_refused(self):
        doc = json.loads(MANIFEST_V3.read_text(encoding="utf-8"))
        doc["runner_binding"]["stage_aliases"]["bathymetry"] = ["stageZ"]
        with self.assertRaises(ContractError):
            audit_manifest(doc, ROOT)

    def test_a_missing_candidate_observation_is_refused(self):
        doc = json.loads(MANIFEST_V3.read_text(encoding="utf-8"))
        for stage in doc["stages"]:
            if stage["id"] == "seams":
                stage["candidate_path"] = "v3_new_world/modeling/scripts/l3_seam_grade_v14.py"
        for row in doc["code"]:
            if row["path"].endswith("l3_seam_grade_v15.py"):
                row["path"] = "v3_new_world/modeling/scripts/l3_seam_grade_v14.py"
        with self.assertRaises(ContractError):
            audit_manifest(doc, ROOT)


if __name__ == "__main__":
    unittest.main()
