"""The typed receiving-join slice: identity-checked inputs, atomic published
outputs with saved readback, explicit refusals, resume, the preserved hold,
and the v126 null path. The solve tests run wherever clarabel 0.11.1 is
installed (CI installs it); refusal and null-path tests run everywhere."""
import importlib.util
import json
import hashlib
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
SCRIPTS = ROOT / 'v3_new_world/modeling/scripts'
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

HAVE_CLARABEL = importlib.util.find_spec('clarabel') is not None


def sha_file(p):
    with Path(p).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def build_case(folder, drop=0.01):
    """A tiny self-contained authored world: no project data, no fixed paths."""
    folder = Path(folder)
    h, w = 12, 16
    yy, xx = np.meshgrid(np.arange(h, dtype=float), np.arange(w, dtype=float), indexing='ij')
    zt = 50.0 + 0.6 * (h - yy) + 0.9 * (w - xx) + 0.05 * np.sin(yy) * np.cos(xx)
    valid = np.ones((h, w), bool)
    fixed = np.zeros((h, w), bool)
    anchor = (6, 8)
    fixed[anchor] = True
    guidance = dict(valid=valid, authored_fixed=fixed, baseline_m=zt + 0.5,
                    seed=zt.copy(), east_difference_m=np.diff(zt, axis=1),
                    south_difference_m=np.diff(zt, axis=0),
                    owner=np.zeros((h, w), np.int16))
    np.savez_compressed(folder / 'guidance.npz', **guidance)
    course = [(6, x) for x in range(2, 14)]
    idx = [y * w + x for y, x in course]
    edges = np.array([[a, b] for a, b in zip(idx, idx[1:])], np.int64)
    constraints = dict(edges=edges, minimum_drop_m=np.full(len(edges), drop),
                       witness_m=zt, selected=np.zeros((h, w), bool))
    np.savez_compressed(folder / 'constraints.npz', **constraints)
    profile = {
        'schema': 'receiving-join-slice-profile-v1',
        'world': 'fixture-moon',
        'inputs': {
            'guidance': {'path': 'guidance.npz', 'sha256': sha_file(folder / 'guidance.npz')},
            'constraints': {'path': 'constraints.npz', 'sha256': sha_file(folder / 'constraints.npz')},
        },
        'window_yxyx': [0, h, 0, w],
        'anchor_yx': list(anchor),
        'anchor_height_m': float(zt[anchor]),
        'fit': {'profile_weight': 1.0, 'constraint_tol_m': 'derived_quarter_min_drop',
                'quadratic_solver': 'clarabel', 'constraint_generation': True,
                'solver_time_limit_s': 120.0},
    }
    (folder / 'profile.json').write_text(json.dumps(profile, indent=1), encoding='utf-8')
    return profile, anchor, float(zt[anchor]), edges


class SliceRefusalTest(unittest.TestCase):
    """Invalid evidence refuses loudly before any solve (no solver needed)."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.profile, self.anchor, self.anchor_h, self.edges = build_case(self.root)
        import l3_plains_stage_v127 as P
        self.P = P

    def tearDown(self):
        self.tmp.cleanup()

    def run_profile(self, prof, out='out', resume=False):
        pp = self.root / 'case.json'
        pp.write_text(json.dumps(prof), encoding='utf-8')
        return self.P.run_receiving_join_profile(pp, self.root, self.root / out, resume=resume)

    def test_unknown_profile_key_refused(self):
        bad = dict(self.profile, surprise=1)
        with self.assertRaisesRegex(ValueError, 'unknown keys'):
            self.run_profile(bad)

    def test_wrong_schema_refused(self):
        bad = dict(self.profile, schema='something-else-v9')
        with self.assertRaisesRegex(ValueError, 'Unknown profile schema'):
            self.run_profile(bad)

    def test_missing_input_refused(self):
        bad = json.loads(json.dumps(self.profile))
        bad['inputs']['guidance']['path'] = 'absent.npz'
        with self.assertRaisesRegex(ValueError, 'input missing'):
            self.run_profile(bad)

    def test_stale_identity_refused(self):
        bad = json.loads(json.dumps(self.profile))
        bad['inputs']['guidance']['sha256'] = '0' * 64
        with self.assertRaisesRegex(ValueError, 'identity differs'):
            self.run_profile(bad)

    def test_other_solver_route_refused(self):
        bad = json.loads(json.dumps(self.profile))
        bad['fit']['quadratic_solver'] = 'admm'
        with self.assertRaisesRegex(ValueError, 'qualified generated-Clarabel'):
            self.run_profile(bad)

    def test_anchor_outside_support_refused(self):
        bad = json.loads(json.dumps(self.profile))
        bad['anchor_yx'] = [0, 0]
        with self.assertRaisesRegex(ValueError, 'declared authored anchor'):
            self.run_profile(bad)

    def test_nonempty_output_without_resume_refused(self):
        out = self.root / 'out'
        out.mkdir()
        (out / 'leftover.tmp').write_bytes(b'partial')
        with self.assertRaisesRegex(SystemExit, 'not empty'):
            self.run_profile(self.profile)

    def test_completed_output_refused(self):
        out = self.root / 'out'
        out.mkdir()
        (out / 'READBACK.json').write_text('{}', encoding='utf-8')
        for resume in (False, True):
            with self.assertRaisesRegex(SystemExit, 'already complete'):
                self.run_profile(self.profile, resume=resume)

    def test_hold_stands_on_every_other_route(self):
        old = sys.argv
        sys.argv = ['l3_plains_stage_v127.py', '--slug', 'lp']
        try:
            with self.assertRaisesRegex(RuntimeError, 'EARTH REFERENCE HOLD.*retained-25 m'):
                self.P.main()
        finally:
            sys.argv = old


class SliceNullPathTest(unittest.TestCase):
    """v127's kernel is v126 unchanged: identical arrays on the same inputs."""

    def test_unconstrained_join_bit_identical(self):
        import l3_plains_stage_v126 as A
        import l3_plains_stage_v127 as B
        rng = np.random.default_rng(7)
        zt = np.cumsum(rng.normal(0, 1, (9, 11)), axis=1)
        valid = np.ones((9, 11), bool)
        fixed = np.zeros((9, 11), bool)
        fixed[4, 5] = True
        base = zt + rng.normal(0, 0.1, zt.shape)
        base[4, 5] = zt[4, 5]
        args = (base, valid, fixed, np.diff(zt, axis=1), np.diff(zt, axis=0),
                np.ones((9, 10)), np.ones((8, 11)))
        za, ra = A.join_earth_gradients(*args)
        zb, rb = B.join_earth_gradients(*args)
        self.assertTrue(np.array_equal(za, zb))
        self.assertEqual(ra['iterations'], rb['iterations'])


@unittest.skipUnless(HAVE_CLARABEL, 'clarabel 0.11.1 not installed on this interpreter')
class SliceSolveTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.profile, self.anchor, self.anchor_h, self.edges = build_case(self.root)
        import l3_plains_stage_v127 as P
        self.P = P

    def tearDown(self):
        self.tmp.cleanup()

    def run_profile(self, prof, out, resume=False):
        pp = self.root / ('case_%s.json' % out)
        pp.write_text(json.dumps(prof), encoding='utf-8')
        return self.P.run_receiving_join_profile(pp, self.root, self.root / out, resume=resume)

    def check_saved(self, out):
        with np.load(self.root / out / 'fitted.npz') as f:
            z = f['height_m']
            self.assertTrue(f['valid'].all())
        self.assertEqual(z[self.anchor], self.anchor_h)
        flat = z.ravel()
        self.assertTrue((flat[self.edges[:, 0]] > flat[self.edges[:, 1]]).all())
        rb = json.loads((self.root / out / 'READBACK.json').read_text(encoding='utf-8'))
        self.assertEqual(rb['payload_sha256'], sha_file(self.root / out / 'fitted.npz'))
        return rb

    def test_solves_and_readback_binds_saved_output(self):
        rb = self.run_profile(self.profile, 'a')
        self.assertEqual(rb['status'], 'RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE')
        saved = self.check_saved('a')
        self.assertIsNone(saved['regression_match'])
        self.assertEqual(sorted(p.name for p in (self.root / 'a').glob('*.tmp')), [])

    def test_deterministic_and_regression_identity(self):
        rb1 = self.run_profile(self.profile, 'b1')
        prof = json.loads(json.dumps(self.profile))
        prof['expected'] = {'fitted_sha256': rb1['payload_sha256']}
        rb2 = self.run_profile(prof, 'b2')
        self.assertIs(rb2['regression_match'], True)
        self.assertEqual(rb1['payload_sha256'], rb2['payload_sha256'])

    def test_regression_mismatch_is_loud_and_recorded(self):
        prof = json.loads(json.dumps(self.profile))
        prof['expected'] = {'fitted_sha256': '0' * 64}
        with self.assertRaisesRegex(SystemExit, 'REGRESSION'):
            self.run_profile(prof, 'c')
        rb = json.loads((self.root / 'c' / 'READBACK.json').read_text(encoding='utf-8'))
        self.assertIs(rb['regression_match'], False)

    def test_interrupted_finalization_resumes_clean(self):
        out = self.root / 'd'
        out.mkdir()
        (out / 'fitted.npz.tmp').write_bytes(b'interrupted before rename')
        (out / 'INPUTS.json').write_text('{"partial": true}', encoding='utf-8')
        (out / '.receiving_join_lock').write_text('{"pid": 0}', encoding='utf-8')
        with self.assertRaisesRegex(SystemExit, 'not empty'):
            self.run_profile(self.profile, 'd')
        rb = self.run_profile(self.profile, 'd', resume=True)
        self.assertEqual(rb['status'], 'RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE')
        self.check_saved('d')
        self.assertEqual(sorted(p.name for p in out.glob('*.tmp')), [])
        self.assertFalse((out / '.receiving_join_lock').exists())

    def test_cli_is_the_supported_entry_point(self):
        pp = self.root / 'cli.json'
        pp.write_text(json.dumps(self.profile), encoding='utf-8')
        env = dict(os.environ)
        env['PYTHONPATH'] = str(SCRIPTS) + os.pathsep + env.get('PYTHONPATH', '')
        env['PYTHONDONTWRITEBYTECODE'] = '1'
        producer = SCRIPTS / 'l3_plains_stage_v127.py'
        held = subprocess.run([sys.executable, '-B', str(producer), '--slug', 'lp'],
                              capture_output=True, text=True, env=env)
        self.assertNotEqual(held.returncode, 0)
        self.assertIn('EARTH REFERENCE HOLD', held.stderr)
        run = subprocess.run([sys.executable, '-B', str(producer),
                              '--receiving-join-profile', str(pp), '--root', str(self.root),
                              '--out', str(self.root / 'e')],
                             capture_output=True, text=True, env=env)
        self.assertEqual(run.returncode, 0, run.stderr)
        self.assertIn('RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE', run.stdout)
        self.check_saved('e')


if __name__ == '__main__':
    unittest.main()
