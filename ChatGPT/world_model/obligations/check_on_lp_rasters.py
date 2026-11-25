"""Checks of the registry, the place lookup and the launcher gate on the real LP rasters. Not part of the suite.

Usage: python -m unittest check_on_lp_rasters   (from this folder, with CEAROI_ROOT set to a checkout that holds the rasters)
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from obligations_gate import REFUSED, evaluate  # noqa: E402
from registry_lib import Registry, parse_place  # noqa: E402

ROOT = os.environ['CEAROI_ROOT']
LAKE_LOWLAND = dict(sheet='lp', instance='LP-E037')


class GateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.reg = Registry(ROOT)

    def test_no_declaration_is_refused(self):
        ok, rec = evaluate(ROOT, None)
        self.assertFalse(ok)
        self.assertIn('no declaration', rec['refusals'])

    def test_empty_declaration_is_refused(self):
        self.assertFalse(evaluate(ROOT, {})[0])

    def test_no_world_region_needs_a_reason(self):
        self.assertFalse(evaluate(ROOT, dict(no_world_region=True))[0])
        self.assertFalse(evaluate(ROOT, dict(no_world_region=True, reason='n/a'))[0])
        self.assertTrue(evaluate(ROOT, dict(no_world_region=True, kind='analytical_plane', reason='analytical plane, no world cells'))[0])

    def test_cannot_claim_both(self):
        d = dict(no_world_region=True, kind='analytical_plane', reason='analytical plane, no world cells', regions=[LAKE_LOWLAND])
        self.assertFalse(evaluate(ROOT, d)[0])

    def test_lake_lowland_is_refused_and_names_the_lake_rulings(self):
        ok, rec = evaluate(ROOT, dict(regions=[LAKE_LOWLAND]))
        self.assertFalse(ok)
        blocking = rec['results'][0]['blocking']
        self.assertIn('OBL-R138-1-4', blocking)                             # the raise extent
        self.assertIn('OBL-carrand-middle-elevation-approval-v1', blocking)  # the four lake levels

    def test_join_pilot_window_is_refused_on_front_direction(self):
        ok, rec = evaluate(ROOT, dict(regions=[dict(sheet='lp', bbox=[4048, 3734, 4113, 3764])]))
        self.assertFalse(ok)
        self.assertIn('OBL-R89-1', rec['results'][0]['blocking'])

    def test_acceptance_needs_reason_and_authority(self):
        d = dict(regions=[dict(sheet='lp', bbox=[4048, 3734, 4113, 3764])],
                 accept=[dict(obligation_id='OBL-R89-1', reason='x')])
        self.assertFalse(evaluate(ROOT, d)[0])

    def test_full_acceptance_passes_and_is_recorded(self):
        ok0, rec0 = evaluate(ROOT, dict(regions=[dict(sheet='lp', bbox=[4048, 3734, 4113, 3764])]))
        acc = [dict(obligation_id=b, reason='hinterland form bound on this face', authority='author decision of 24 November 2026')
               for b in rec0['results'][0]['blocking']]
        ok, rec = evaluate(ROOT, dict(regions=[dict(sheet='lp', bbox=[4048, 3734, 4113, 3764])], accept=acc))
        self.assertTrue(ok)
        self.assertEqual(sorted(rec['results'][0]['accepted']), sorted(a['obligation_id'] for a in acc))

    def test_other_sheet_does_not_pass_silently(self):
        ok, rec = evaluate(ROOT, dict(regions=[dict(sheet='kethara', bbox=[0, 0, 10, 10])]))
        self.assertFalse(ok)
        acc = [dict(obligation_id='SHEET-NOT-COVERED:kethara', reason='registry version 1 covers LP only', authority='author decision of 24 November 2026')]
        self.assertTrue(evaluate(ROOT, dict(regions=[dict(sheet='kethara', bbox=[0, 0, 10, 10])], accept=acc))[0])

    def test_empty_ocean_region_passes(self):
        ok, rec = evaluate(ROOT, dict(regions=[dict(sheet='lp', bbox=[7000, 100, 7010, 110])]))
        self.assertTrue(ok, rec['refusals'])

    def test_lookup_resolves_every_kind_of_name(self):
        for name in ('LP-E008', 'e008', 'LP-R05', 'LP-7', 'P4', 'Carrand Sea', 'LP-ISL-010', 'falls', '61.15N 72.34E', '4022,3546'):
            spec, how = parse_place(self.reg, name)
            self.assertGreater(self.reg.check(spec)['cells'], 0, name)
        with self.assertRaises(KeyError):
            parse_place(self.reg, 'Mordor')

    def test_three_accepted_valleys_resolve_to_their_basins(self):
        for point, basin in (('4022,3546', 'P1'), ('3698,3990', 'P2'), ('3426,4227', 'P4')):
            a, _ = self.reg.region_mask(parse_place(self.reg, point)[0])
            b, _ = self.reg.region_mask(parse_place(self.reg, basin)[0])
            self.assertTrue((a & b).any(), '%s should lie in basin %s' % (point, basin))

    def test_cli_refusal_exit_code_and_report(self):
        with tempfile.TemporaryDirectory() as t:
            d = os.path.join(t, 'decl.json')
            json.dump(dict(regions=[LAKE_LOWLAND]), open(d, 'w'))
            rep = os.path.join(t, 'job_owner')
            marker = os.path.join(t, 'ran.txt')
            cmd = [sys.executable, os.path.join(HERE, 'obligations_gate.py'), '--project', ROOT, '--declaration', d, '--report', rep,
                   '--', sys.executable, '-c', 'open(r"%s","w").write("ran")' % marker]
            self.assertEqual(subprocess.call(cmd, stderr=subprocess.DEVNULL), REFUSED)
            self.assertFalse(os.path.exists(marker), 'the refused job must not run')
            self.assertFalse(json.load(open(rep + '.obligations.json'))['allowed'])
            json.dump(dict(no_world_region=True, kind='analytical_plane', reason='analytical plane, no world cells'), open(d, 'w'))
            self.assertEqual(subprocess.call(cmd), 0)
            self.assertTrue(os.path.exists(marker), 'the allowed job must run')


if __name__ == '__main__':
    unittest.main()
