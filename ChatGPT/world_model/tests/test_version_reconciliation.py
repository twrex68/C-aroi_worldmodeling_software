"""Pin the reconciled producer identities to their approval records.

The 8 November reconciliation (LP_VERSION_RECONCILIATION_2026-11-08.md) selects
uplift v35, carve v63 and the v64 fit-floor stage from recorded approvals, not
suffixes. These tests fail if a reconciled producer file silently changes, or
if it stops matching the committed approval record that selected it.
"""
import json
from pathlib import Path
import unittest

from world_model.safe_io import file_identity

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
FIT_FLOOR_CONTRACT = (ROOT / "ChatGPT/world_model/evidence/LP_R04_20261025"
                      / "downstream_fit_floor_20261030_r5.contract.json")

# From the run provenance (uplift v35, run 20261029T104927) and the committed
# fit-floor contract's frozen_code (v63, v64). v34 is v35's exact parent.
RECONCILED = {
    "l3_uplift_field_v34.py": "f88bb1d99e45b19b1d83eff590e40f45980c0192e9759a1302f24abbe50adcf2",
    "l3_uplift_field_v35.py": "af56776427f9f5eae4ba7d0a78b3619f0d266ec2161458d26f65c50d7bbd14cd",
    "l3_mountain_lem_v63.py": "e17a634aa0637b32a5f4dac5b3ba698c19dcf210904e2ac9039c25b6a667f22c",
    "l3_mountain_lem_v64.py": "2ffa7a3e7bcb3a9f41589ed5222ba42d5d46f949a9295cd19860aa1288d5bf25",
}


class VersionReconciliationTests(unittest.TestCase):
    def test_reconciled_producers_match_their_approval_records(self):
        for name, recorded in RECONCILED.items():
            with self.subTest(producer=name):
                self.assertEqual(file_identity(SCRIPTS / name)["sha256"], recorded)

    def test_fit_floor_contract_still_selects_the_same_producers(self):
        contract = json.loads(FIT_FLOOR_CONTRACT.read_text(encoding="utf-8"))
        self.assertTrue(contract["approved"])
        self.assertIn("fit-floor repair", contract["authority"])
        frozen = contract["frozen_code"]
        self.assertEqual(frozen["v3_new_world/modeling/scripts/l3_mountain_lem_v64.py"],
                         RECONCILED["l3_mountain_lem_v64.py"])
        self.assertEqual(frozen["v3_new_world/modeling/scripts/l3_mountain_lem_v63.py"],
                         RECONCILED["l3_mountain_lem_v63.py"])
        fit_floor = contract["stages"][0]
        self.assertEqual(fit_floor["stage"], "fit_floor")
        self.assertEqual(fit_floor["command"][0], "l3_mountain_lem_v64.py")
        self.assertIn("--repair-fit-floor", fit_floor["command"])
        self.assertTrue(contract["qualification"]["driver_default_functions_exact"])
        # The carve input to the approved repair is the v63 generation, and the
        # field is the v35 bed-completion field: the accepted lineage, by name.
        command = fit_floor["command"]
        self.assertIn("mountain_lem_20261030_lone225_carve_v63_lp",
                      command[command.index("--lem") + 1])
        self.assertIn("uplift_field_20261029_bed_completion_c35_lp",
                      command[command.index("--field") + 1])
