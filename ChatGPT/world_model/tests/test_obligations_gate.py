"""Launcher gate for authored obligations: refusal by default, recorded exceptions, and its presence in new rounds.

Fixture registry only; no world rasters. The checks on the real LP rasters are in
world_model/obligations/check_on_lp_rasters.py.
"""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).resolve().parents[1]
OBL = str(PACKAGE / 'obligations')
if OBL not in sys.path:
    sys.path.insert(0, OBL)
from obligations_gate import REFUSED, evaluate  # noqa: E402
from registry_lib import read_json  # noqa: E402

REPO = PACKAGE.parents[1]
NO_WORLD = dict(no_world_region=True, reason='analytical plane, no world cells')
STAGED = dict(sheet='lp', bbox=[150, 150, 160, 160])
CARRIED = dict(sheet='lp', bbox=[100, 100, 140, 140])


def row(oid, carrier, yxyx):
    return dict(obligation_id=oid, source_id=oid, date='2026-01-01', source_file='fixture', source_line=1, sheets=['lp'],
                place='fixture', decision='fixture decision', values=[], author_verbatim='', status='CURRENT', status_reason='',
                carrier=carrier, carrier_evidence='', locator=dict(type='bbox', yxyx=yxyx))


class GateDecisions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.registry = os.path.join(cls.tmp.name, 'REGISTRY.json')
        with open(cls.registry, 'w', encoding='utf-8') as f:
            json.dump(dict(meta={}, obligations=[row('F-CARRIED', 'VERIFIED_IN_BASE', [100, 100, 200, 200]),
                                                 row('F-STAGED', 'STAGED_CONTROL', [150, 150, 300, 300])]), f)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def gate(self, declaration):
        return evaluate(self.tmp.name, declaration, self.registry)

    def test_no_declaration_is_refused(self):
        ok, rec = self.gate(None)
        self.assertFalse(ok)
        self.assertIn('no declaration', rec['refusals'])
        self.assertFalse(self.gate([])[0])

    def test_empty_declaration_is_refused(self):
        self.assertFalse(self.gate({})[0])
        self.assertFalse(self.gate(dict(regions=[]))[0])

    def test_no_world_region_needs_a_stated_reason(self):
        self.assertFalse(self.gate(dict(no_world_region=True))[0])
        self.assertFalse(self.gate(dict(no_world_region=True, reason='n/a'))[0])
        self.assertTrue(self.gate(NO_WORLD)[0])

    def test_cannot_state_both_no_region_and_regions(self):
        self.assertFalse(self.gate(dict(NO_WORLD, regions=[CARRIED]))[0])

    def test_carried_region_is_allowed(self):
        ok, rec = self.gate(dict(regions=[CARRIED]))
        self.assertTrue(ok, rec['refusals'])
        self.assertEqual(rec['results'][0]['blocking'], [])

    def test_uncarried_overlap_is_refused_and_named(self):
        ok, rec = self.gate(dict(regions=[STAGED]))
        self.assertFalse(ok)
        self.assertEqual(rec['results'][0]['blocking'], ['F-STAGED'])
        self.assertIn('F-STAGED', rec['refusals'][0])

    def test_one_refused_region_refuses_the_job(self):
        self.assertFalse(self.gate(dict(regions=[CARRIED, STAGED]))[0])

    def test_acceptance_needs_a_reason_and_an_authority(self):
        for acc in (dict(obligation_id='F-STAGED', reason='x', authority='author'),
                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job'),
                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority=' ')):
            self.assertFalse(self.gate(dict(regions=[STAGED], accept=[acc]))[0], acc)

    def test_full_acceptance_is_allowed_and_recorded(self):
        acc = dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority='author decision, fixture')
        ok, rec = self.gate(dict(regions=[STAGED], accept=[acc]))
        self.assertTrue(ok, rec['refusals'])
        self.assertEqual(rec['results'][0]['accepted'], ['F-STAGED'])
        self.assertEqual(rec['declaration']['accept'], [acc])

    def test_accepting_a_different_row_does_not_help(self):
        acc = dict(obligation_id='F-CARRIED', reason='the staged mask is loaded by this job', authority='author decision, fixture')
        self.assertFalse(self.gate(dict(regions=[STAGED], accept=[acc]))[0])

    def test_sheet_without_locators_does_not_pass_silently(self):
        other = dict(sheet='kethara', bbox=[0, 0, 10, 10])
        ok, rec = self.gate(dict(regions=[other]))
        self.assertFalse(ok)
        self.assertFalse(rec['results'][0]['checked'])
        acc = dict(obligation_id='SHEET-NOT-COVERED:kethara', reason='registry version 1 covers LP only', authority='fixture')
        self.assertTrue(self.gate(dict(regions=[other], accept=[acc]))[0])
        self.assertFalse(self.gate(dict(regions=[dict(bbox=[0, 0, 10, 10])]))[0], 'a region without a sheet is not LP')

    def run_cli(self, declaration, write=True):
        t = tempfile.mkdtemp(dir=self.tmp.name)
        d, rep, marker = os.path.join(t, 'OBLIGATIONS.json'), os.path.join(t, 'job_owner'), os.path.join(t, 'ran.txt')
        if write:
            with open(d, 'w', encoding='utf-8') as f:
                json.dump(declaration, f)
        cmd = [sys.executable, '-B', os.path.join(OBL, 'obligations_gate.py'), '--project', self.tmp.name, '--registry', self.registry,
               '--declaration', d, '--report', rep, '--', sys.executable, '-c',
               'import sys;open(sys.argv[1],"w").close();sys.exit(7)', marker]
        code = subprocess.call(cmd, stderr=subprocess.DEVNULL)
        return code, os.path.exists(marker), read_json(rep + '.obligations.json')

    def test_cli_refusal_does_not_run_the_job(self):
        code, ran, rep = self.run_cli(dict(regions=[STAGED]))
        self.assertEqual(code, REFUSED)
        self.assertFalse(ran)
        self.assertFalse(rep['allowed'])

    def test_cli_missing_declaration_file_is_refused(self):
        code, ran, rep = self.run_cli(None, write=False)
        self.assertEqual(code, REFUSED)
        self.assertFalse(ran)

    def test_cli_allowed_job_runs_and_keeps_its_exit_code(self):
        code, ran, rep = self.run_cli(NO_WORLD)
        self.assertEqual(code, 7)
        self.assertTrue(ran)
        self.assertTrue(rep['allowed'])


class GateIsInTheLauncher(unittest.TestCase):
    """A round created after the gate must launch through it and carry its declaration."""

    def launchers(self):
        before = set(read_json(os.path.join(OBL, 'ROUNDS_BEFORE_GATE.json'))['launchers'])
        found = {p.relative_to(REPO).as_posix(): p for p in (PACKAGE / 'evidence').rglob('run_job.ps1')}
        return before, found

    def assert_gated(self, text, name):
        launch = [line for line in text.splitlines() if 'world_model.owned_process_v' in line and not line.lstrip().startswith('#')]
        self.assertTrue(launch, name + ' does not launch the supervisor')
        for line in launch:
            self.assertIn('obligations_gate.py', text, name)
            self.assertIn('$taskGate', line.split('world_model.owned_process_v')[0], name + ' launches the supervisor outside the gate')
            self.assertIn('--declaration', line, name)

    def test_template_launches_through_the_gate(self):
        text = (PACKAGE / 'obligations' / 'run_job_template.ps1').read_text(encoding='utf-8')
        self.assert_gated(text, 'run_job_template.ps1')
        self.assertLess(text.index("'_precheck'"), text.index('New-Item -ItemType Directory'), 'the precheck must precede the job folder')

    def test_closed_list_names_only_launchers(self):
        before, _ = self.launchers()
        self.assertEqual(len(before), 93)
        for p in before:
            self.assertTrue(p.startswith('ChatGPT/world_model/evidence/') and p.endswith('/run_job.ps1'), p)

    def test_every_later_round_is_gated_and_declares_its_regions(self):
        before, found = self.launchers()
        for name, path in sorted(found.items()):
            if name in before:
                continue
            self.assert_gated(path.read_text(encoding='utf-8-sig'), name)
            declaration = path.parent / 'OBLIGATIONS.json'
            self.assertTrue(declaration.exists(), name + ' has no OBLIGATIONS.json beside it')
            d = read_json(str(declaration), 'utf-8-sig')
            self.assertTrue(d.get('no_world_region') or d.get('regions'), name + ' declares nothing')

    def test_an_ungated_launcher_is_detected(self):
        old = (PACKAGE / 'evidence' / 'cb23' / 'run_job.ps1').read_text(encoding='utf-8-sig')
        with self.assertRaises(AssertionError):
            self.assert_gated(old, 'cb23 as a new round')


if __name__ == '__main__':
    unittest.main()
