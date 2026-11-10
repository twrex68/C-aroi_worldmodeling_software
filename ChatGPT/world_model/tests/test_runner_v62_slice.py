"""Runner v62 chain-slice regressions: the exempted --receiving-join-slice
branch is identity-gated against the manifest pin and delegates to the v127
profile route; the null path, selections and hold are v61's unchanged, and
the chain-invoked fixture reproduces the direct CLI result bit for bit.
No launch authority."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from world_model.runner_bindings import extract_file
from .test_runner_v60_bindings import null_selections
from .test_receiving_join_slice import build_case, sha_file

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / "v3_new_world/modeling/scripts"
V61 = SCRIPTS / "c1_s12_medium_chain_v61.py"
V62 = SCRIPTS / "c1_s12_medium_chain_v62.py"
MANIFEST_V2 = ROOT / "ChatGPT/world_model/profiles/lp_production_manifest_v2.json"

HAVE_CLARABEL = importlib.util.find_spec('clarabel') is not None


def run_chain(args, timeout=600):
    env = dict(os.environ)
    env['PYTHONPATH'] = str(ROOT / 'ChatGPT') + os.pathsep + str(SCRIPTS) + os.pathsep + env.get('PYTHONPATH', '')
    env['PYTHONDONTWRITEBYTECODE'] = '1'
    return subprocess.run([sys.executable, '-B', str(V62), *args],
                          capture_output=True, text=True, env=env,
                          cwd=str(SCRIPTS), timeout=timeout)


class RunnerV62StaticTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.v61 = extract_file(V61)
        cls.v62 = extract_file(V62)

    def test_null_path_and_selections_equal_v61(self):
        self.assertEqual(null_selections(self.v62), null_selections(self.v61))
        def rows(doc):
            return sorted((stage["stage"], option["producer"])
                          for stage in doc["stages"] for option in stage["options"])
        self.assertEqual(rows(self.v62), rows(self.v61))

    def test_declarations_and_hold_unchanged(self):
        d = lambda doc: {k: v["producer"] for k, v in doc["declarations"].items()}
        self.assertEqual(d(self.v62), d(self.v61))
        holds = self.v62["holds"]
        self.assertEqual([hold["function"] for hold in holds],
                         ["_require_qualified_earth_workflow"])
        self.assertIn("EARTH_WORKFLOW_HOLD", holds[0]["message"])

    def test_plain_run_still_holds(self):
        result = run_chain(["lp", "tag", "work"], timeout=120)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("EARTH_WORKFLOW_HOLD", result.stdout + result.stderr)

    def test_manifest_v2_binds_v62_by_identity(self):
        doc = json.loads(MANIFEST_V2.read_text(encoding="utf-8"))
        binding = doc["runner_binding"]
        self.assertEqual(binding["runner_path"],
                         "v3_new_world/modeling/scripts/c1_s12_medium_chain_v62.py")
        with V62.open("rb") as f:
            self.assertEqual(binding["runner_sha256"],
                             hashlib.file_digest(f, "sha256").hexdigest())


class ChainSliceGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_missing_profile_is_stopped(self):
        result = run_chain(["--receiving-join-slice", str(self.root / "absent.json"),
                            "--out", str(self.root / "out")], timeout=240)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("STOPPED: slice profile missing", result.stdout + result.stderr)

    def test_doctored_producer_pin_is_held(self):
        doc = json.loads(MANIFEST_V2.read_text(encoding="utf-8"))
        stage = next(s for s in doc["stages"] if s["id"] == "plains_fit")
        for row in doc["code"]:
            if row["path"] == stage["candidate_path"]:
                row["sha256"] = "0" * 64
        doctored = self.root / "doctored_manifest.json"
        doctored.write_text(json.dumps(doc), encoding="utf-8")
        # The doctored copy sits outside the project, which the branch also
        # refuses; both gates land on a HOLD before any producer runs.
        result = run_chain(["--receiving-join-slice", str(self.root / "absent.json"),
                            "--out", str(self.root / "out"),
                            "--production-bindings", str(doctored)], timeout=240)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("HOLD:", result.stdout + result.stderr)

    def test_in_project_manifest_with_wrong_candidate_is_held(self):
        doc = json.loads(MANIFEST_V2.read_text(encoding="utf-8"))
        stage = next(s for s in doc["stages"] if s["id"] == "plains_fit")
        stage["candidate_path"] = "v3_new_world/modeling/scripts/l3_plains_stage_v126.py"
        scratch = ROOT / "ChatGPT/world_model/evidence/_test_doctored_manifest_v62.json"
        scratch.write_text(json.dumps(doc), encoding="utf-8")
        try:
            result = run_chain(["--receiving-join-slice", str(self.root / "absent.json"),
                                "--out", str(self.root / "out"),
                                "--production-bindings",
                                "ChatGPT/world_model/evidence/_test_doctored_manifest_v62.json"],
                               timeout=240)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("HOLD: manifest plains_fit candidate differs",
                          result.stdout + result.stderr)
        finally:
            scratch.unlink()


@unittest.skipUnless(HAVE_CLARABEL, 'clarabel 0.11.1 not installed on this interpreter')
class ChainSliceFixtureTests(unittest.TestCase):
    def test_chain_route_matches_the_direct_cli_bit_for_bit(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            build_case(root)
            profile = json.loads((root / 'profile.json').read_text(encoding='utf-8'))
            # Direct CLI first (the proven route), then the chain route with
            # the direct result's identity as the expected regression pin.
            env = dict(os.environ)
            env['PYTHONPATH'] = str(ROOT / 'ChatGPT') + os.pathsep + str(SCRIPTS) + os.pathsep + env.get('PYTHONPATH', '')
            env['PYTHONDONTWRITEBYTECODE'] = '1'
            direct = subprocess.run(
                [sys.executable, '-B', str(SCRIPTS / 'l3_plains_stage_v127.py'),
                 '--receiving-join-profile', str(root / 'profile.json'),
                 '--root', str(root), '--out', str(root / 'direct')],
                capture_output=True, text=True, env=env, timeout=600)
            self.assertEqual(direct.returncode, 0, direct.stderr)
            fitted_sha = sha_file(root / 'direct' / 'fitted.npz')
            profile['expected'] = {'fitted_sha256': fitted_sha}
            # The chain resolves profile input paths against PV.PROJECT, so the
            # fixture profile must carry project-relative input paths.
            for spec in profile['inputs'].values():
                spec['path'] = str((root / spec['path']).resolve())
            chained = dict(profile)
            (root / 'chain_profile.json').write_text(json.dumps(chained), encoding='utf-8')
            result = run_chain(['--receiving-join-slice', str(root / 'chain_profile.json'),
                                '--out', str(root / 'chained')])
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('Chain-invoked typed slice saved', result.stdout)
            self.assertEqual(sha_file(root / 'chained' / 'fitted.npz'), fitted_sha)
            rb = json.loads((root / 'chained' / 'READBACK.json').read_text(encoding='utf-8'))
            self.assertIs(rb['regression_match'], True)
            # Chain-scope interruption recovery: a partial output (stale lock,
            # orphan tmp, no READBACK) refuses without resume and recovers with
            # it, reproducing the same identity with a clean final state.
            partial = root / 'recovered'
            partial.mkdir()
            (partial / '.receiving_join_lock').write_text('{"pid": 0}', encoding='utf-8')
            (partial / 'fitted.npz.tmp').write_bytes(b'interrupted before rename')
            refused = run_chain(['--receiving-join-slice', str(root / 'chain_profile.json'),
                                 '--out', str(partial)])
            self.assertNotEqual(refused.returncode, 0)
            self.assertIn('not empty', refused.stdout + refused.stderr)
            resumed = run_chain(['--receiving-join-slice', str(root / 'chain_profile.json'),
                                 '--out', str(partial), '--resume'])
            self.assertEqual(resumed.returncode, 0, resumed.stdout + resumed.stderr)
            self.assertEqual(sha_file(partial / 'fitted.npz'), fitted_sha)
            self.assertEqual(list(partial.glob('*.tmp')), [])
            self.assertFalse((partial / '.receiving_join_lock').exists())


if __name__ == '__main__':
    unittest.main()
