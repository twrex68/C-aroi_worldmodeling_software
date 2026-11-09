"""Runner v61 binding regressions: v61 is v60 with only the opt-in plains_fit
candidate moved to l3_plains_stage_v127; the no-bind null path and the hold
are unchanged, and manifest v2 binds v61 by identity. No launch authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import unittest

from world_model.runner_bindings import extract_file
from .test_runner_v60_bindings import null_selections

ROOT = Path(__file__).resolve().parents[3]
V60 = ROOT / "v3_new_world/modeling/scripts/c1_s12_medium_chain_v60.py"
V61 = ROOT / "v3_new_world/modeling/scripts/c1_s12_medium_chain_v61.py"
MANIFEST_V2 = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v2.json"


class RunnerV61BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v60 = extract_file(V60)
        cls.v61 = extract_file(V61)

    def test_null_path_equals_v60(self):
        self.assertEqual(null_selections(self.v61), null_selections(self.v60))

    def test_only_the_bound_plains_candidate_moves(self):
        def rows(doc):
            return sorted((stage["stage"], option["producer"])
                          for stage in doc["stages"] for option in stage["options"])
        moved = [(a, b) for a, b in zip(rows(self.v60), rows(self.v61)) if a != b]
        self.assertEqual(moved, [(("stageF", "l3_plains_stage_v126.py"),
                                  ("stageF", "l3_plains_stage_v127.py"))])

    def test_declarations_adopt_v127_and_nothing_else(self):
        d60 = {k: v["producer"] for k, v in self.v60["declarations"].items()}
        d61 = {k: v["producer"] for k, v in self.v61["declarations"].items()}
        self.assertEqual(d61.pop("plains_fit"), "l3_plains_stage_v127.py")
        self.assertEqual(d60.pop("plains_fit"), "l3_plains_stage_v126.py")
        self.assertEqual(d60, d61)

    def test_hold_remains_with_manifest_spacing(self):
        holds = self.v61["holds"]
        self.assertEqual([hold["function"] for hold in holds],
                         ["_require_qualified_earth_workflow"])
        self.assertIn("EARTH_WORKFLOW_HOLD", holds[0]["message"])
        self.assertNotIn("250 m", holds[0]["message"])
        self.assertNotIn('"250 m workflow', V61.read_text(encoding="utf-8"))
        result = subprocess.run([sys.executable, "-B", str(V61), "lp", "tag", "work"],
                                capture_output=True, text=True, cwd=str(V61.parent), timeout=120)
        self.assertNotEqual(result.returncode, 0)
        message = result.stdout + result.stderr
        self.assertIn("EARTH_WORKFLOW_HOLD", message)
        self.assertIn("retained 25 m", message)

    def test_manifest_v2_binds_v61_by_identity(self):
        doc = json.loads(MANIFEST_V2.read_text(encoding="utf-8"))
        binding = doc["runner_binding"]
        self.assertEqual(binding["runner_path"],
                         "v3_new_world/modeling/scripts/c1_s12_medium_chain_v61.py")
        with V61.open("rb") as f:
            self.assertEqual(binding["runner_sha256"],
                             hashlib.file_digest(f, "sha256").hexdigest())
        stages = {stage["id"]: stage for stage in doc["stages"]}
        self.assertEqual(stages["plains_fit"]["candidate_path"],
                         "v3_new_world/modeling/scripts/l3_plains_stage_v127.py")


if __name__ == '__main__':
    unittest.main()
