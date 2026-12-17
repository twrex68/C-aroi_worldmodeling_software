"""Launcher gate for authored obligations: refusal by default, recorded exceptions, and its presence in new rounds.

Fixture registry only; no world rasters. The checks on the real LP rasters are in
world_model/obligations/check_on_lp_rasters.py.
"""
import ast
import hashlib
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
from obligations_gate import REFUSED, evaluate, world_data_names  # noqa: E402
from registry_lib import Registry, read_json  # noqa: E402
from worker_entry_guard import entry_helper  # noqa: E402

REPO = PACKAGE.parents[1]
NO_WORLD = dict(no_world_region=True, kind='analytical_plane', reason='analytical plane, no world cells')
AUTHORITY = 'author decision of 24 November 2026'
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

    def test_nonspatial_standing_instruction_is_visible_without_changing_region_hits(self):
        reg = Registry(self.tmp.name, self.registry)
        before = reg.check(CARRIED)
        rule = row('F-METHOD', 'STANDING_RULE', [0, 0, 1, 1])
        rule.update(locator=None, decision='Collect samples for the consuming feature.')
        reg.rows.append(rule)
        after = reg.check(CARRIED)
        self.assertEqual(after['hits'], before['hits'])
        self.assertEqual(after['blocking'], before['blocking'])
        self.assertIn(rule['decision'], [r['decision'] for r in after['unlocated_standing_rules']])
        self.assertFalse(self.gate(dict(regions=[]))[0])

    def test_no_world_region_needs_a_stated_reason(self):
        self.assertFalse(self.gate(dict(no_world_region=True))[0])
        self.assertFalse(self.gate(dict(no_world_region=True, reason='n/a'))[0])
        self.assertFalse(self.gate(dict(no_world_region=True, reason='analytical plane, no world cells'))[0], 'kind is required')
        self.assertFalse(self.gate(dict(NO_WORLD, kind='other'))[0])
        self.assertFalse(self.gate(dict(NO_WORLD, reason='xxxxxxxxxxxxxxxx'))[0], 'filler is not a reason')
        self.assertTrue(self.gate(NO_WORLD)[0])

    def test_cannot_state_both_no_region_and_regions(self):
        self.assertFalse(self.gate(dict(NO_WORLD, regions=[CARRIED]))[0])
        for bad in (dict(NO_WORLD, no_world_region='false'), dict(NO_WORLD, kind=[])):
            self.assertFalse(self.gate(bad)[0])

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
        for acc in (dict(obligation_id='F-STAGED', reason='x', authority=AUTHORITY),
                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job'),
                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority=' '),
                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority='me'),
                    dict(obligation_id='F-STAGED', reason='............', authority=AUTHORITY)):
            self.assertFalse(self.gate(dict(regions=[STAGED], accept=[acc]))[0], acc)

    def test_full_acceptance_is_allowed_and_recorded(self):
        acc = dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority=AUTHORITY)
        ok, rec = self.gate(dict(regions=[STAGED], accept=[acc]))
        self.assertTrue(ok, rec['refusals'])
        self.assertEqual(rec['results'][0]['accepted'], ['F-STAGED'])
        self.assertEqual(rec['declaration']['accept'], [acc])

    def test_accepting_a_different_row_does_not_help(self):
        acc = dict(obligation_id='F-CARRIED', reason='the staged mask is loaded by this job', authority=AUTHORITY)
        self.assertFalse(self.gate(dict(regions=[STAGED], accept=[acc]))[0])

    def test_sheet_without_locators_does_not_pass_silently(self):
        other = dict(sheet='kethara', bbox=[0, 0, 10, 10])
        ok, rec = self.gate(dict(regions=[other]))
        self.assertFalse(ok)
        self.assertFalse(rec['results'][0]['checked'])
        acc = dict(obligation_id='SHEET-NOT-COVERED:kethara', reason='registry version 1 covers LP only', authority=AUTHORITY)
        self.assertTrue(self.gate(dict(regions=[other], accept=[acc]))[0])
        self.assertFalse(self.gate(dict(regions=[dict(bbox=[0, 0, 10, 10])]))[0], 'a region without a sheet is not LP')

    def test_malformed_regions_are_refused_not_passed(self):
        acc = dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority=AUTHORITY)
        bad = [dict(regions=[dict(sheet='lp', bbox=[150, 150, 150, 160])]),            # empty
               dict(regions=[dict(sheet='lp', bbox=[160, 160, 150, 150])]),            # reversed
               dict(regions=[dict(sheet='lp', bbox=[9000, 9000, 9010, 9010])]),        # off the sheet
               dict(regions=[dict(sheet='lp', bbox=[-10, -10, -5, -5])]),              # negative indices wrap in numpy
               dict(regions=[dict(sheet='lp', bbox=[150, 150, 160])]),
               dict(regions=[dict(sheet='lp', bbox=['a', 0, 1, 1])]),
               dict(regions=[dict(sheet='lp', bbox=[0, 0, 1, 1], instance='LP-E024')]),
               dict(regions=[dict(sheet='lp')]),
               dict(regions=[dict(sheet='lp', locator=dict(type='bbox', yxyx=[0, 0, 1, 1]))]),
               dict(regions=[dict(sheet='atlantis', bbox=[0, 0, 1, 1])]),
               dict(regions=dict(sheet='lp', bbox=[150, 150, 160, 160])),
               dict(regions=['lp']),
               dict(regions=[STAGED], accept=['F-STAGED']),
               dict(regions=[STAGED], accept=dict(obligation_id='F-STAGED')),
               dict(regions=[CARRIED], accept=[dict(acc, obligation_id='NO-SUCH-ROW')]),
               dict(regions=[CARRIED], accept=[acc]),                                   # accepted but not overlapped
               dict(NO_WORLD, accept=[acc])]
        for d in bad:
            ok, rec = self.gate(d)
            self.assertFalse(ok, d)
            self.assertTrue(rec['refusals'], d)

    def test_sheet_name_is_normalised_so_capitals_do_not_skip_the_check(self):
        acc = dict(obligation_id='SHEET-NOT-COVERED:LP', reason='registry covers lp only now', authority=AUTHORITY)
        self.assertFalse(self.gate(dict(regions=[dict(sheet='LP', bbox=[150, 150, 160, 160])], accept=[acc]))[0])
        ok, rec = self.gate(dict(regions=[dict(sheet=' Lp ', bbox=[150, 150, 160, 160])]))
        self.assertEqual(rec['results'][0]['blocking'], ['F-STAGED'])

    def test_a_box_is_rounded_outward(self):
        for end in (148.2, 148.1):
            self.assertFalse(self.gate(dict(regions=[dict(sheet='lp', bbox=[148.2, 100, end, 101])]))[0])
        ok, rec = self.gate(dict(regions=[dict(sheet='lp', bbox=[148.2, 148.9, 148.9, 149.1])]))
        self.assertEqual(rec['regions'][0]['bbox'], [148, 148, 149, 150])
        self.assertTrue(ok, rec['refusals'])
        self.assertFalse(self.gate(dict(regions=[dict(sheet='lp', bbox=[149.2, 149.9, 150.1, 150.1])]))[0])

    def test_no_world_declaration_with_world_data_in_the_worker_is_warned(self):
        w = os.path.join(self.tmp.name, 'worker_reads_world.py')
        with open(w, 'w', encoding='utf-8') as f:
            f.write("PATH = 'v3_new_world/modeling/intermediates/" + "rf1/x/lp_" + "elev.npy'\n")
        ok, rec = evaluate(self.tmp.name, NO_WORLD, self.registry, ['python', w])
        self.assertTrue(ok)
        self.assertEqual(len(rec['warnings']), 1)
        clean = os.path.join(self.tmp.name, 'worker_clean.py')
        with open(clean, 'w', encoding='utf-8') as f:
            f.write('print(1)\n')
        self.assertEqual(evaluate(self.tmp.name, NO_WORLD, self.registry, ['python', clean])[1]['warnings'], [])

    def run_cli(self, declaration, write=True):
        t = tempfile.mkdtemp(dir=self.tmp.name)
        d, rep, marker = os.path.join(t, 'OBLIGATIONS.json'), os.path.join(t, 'job_owner'), os.path.join(t, 'ran.txt')
        if write:
            with open(d, 'w', encoding='utf-8') as f:
                json.dump(declaration, f)
        cmd = [sys.executable, '-B', os.path.join(OBL, 'obligations_gate.py'), '--project', self.tmp.name, '--registry', self.registry,
               '--declaration', d, '--report', rep, '--', sys.executable, '-c',
               'import os,sys;open(sys.argv[1],"w").write(os.environ.get("CEAROI_OBLIGATIONS_RECORD",""));sys.exit(7)', marker]
        code = subprocess.call(cmd, stderr=subprocess.DEVNULL)
        seen = None
        if os.path.exists(marker):
            with open(marker, encoding='utf-8') as f:
                seen = f.read()
        return code, seen, read_json(rep + '.obligations.json')

    def test_cli_refusal_does_not_run_the_job(self):
        code, ran, rep = self.run_cli(dict(regions=[STAGED]))
        self.assertEqual(code, REFUSED)
        self.assertIsNone(ran)
        self.assertFalse(rep['allowed'])

    def test_cli_missing_declaration_file_is_refused(self):
        code, ran, rep = self.run_cli(None, write=False)
        self.assertEqual(code, REFUSED)
        self.assertIsNone(ran)

    def test_cli_allowed_job_runs_and_keeps_its_exit_code(self):
        code, ran, rep = self.run_cli(NO_WORLD)
        self.assertEqual(code, 7)
        self.assertTrue(ran.endswith('job_owner.obligations.json'), 'the job is told where its gate record is')
        self.assertTrue(rep['allowed'])
        self.assertEqual(len(rep['registry_sha256']), 64)


class WorkerProvesItsWindow(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.old = os.environ.get('CEAROI_OBLIGATIONS_RECORD')
        self.path = os.path.join(self.tmp.name, 'job_owner.obligations.json')

    def tearDown(self):
        os.environ.pop('CEAROI_OBLIGATIONS_RECORD', None)
        if self.old is not None:
            os.environ['CEAROI_OBLIGATIONS_RECORD'] = self.old
        self.tmp.cleanup()

    def write(self, allowed=True):
        with open(self.path, 'w', encoding='utf-8') as f:
            json.dump(dict(allowed=allowed, regions=[dict(sheet='lp', bbox=[100, 100, 200, 200])]), f)
        os.environ['CEAROI_OBLIGATIONS_RECORD'] = self.path

    def test_window_inside_outside_and_without_a_gate_record(self):
        from declared import require_inside
        os.environ.pop('CEAROI_OBLIGATIONS_RECORD', None)
        with self.assertRaises(RuntimeError):
            require_inside('lp', [100, 100, 110, 110])
        self.write()
        self.assertEqual(require_inside('LP', [100, 100, 200, 200])['bbox'], [100, 100, 200, 200])
        import numpy as np
        self.assertEqual(require_inside('lp', np.array([100, 100, 110, 110]))['sheet'], 'lp')
        for box, sheet in (([99, 100, 110, 110], 'lp'), ([150, 150, 201, 160], 'lp'), ([100, 100, 110, 110], 'kethara')):
            with self.assertRaises(RuntimeError):
                require_inside(sheet, box)
        self.write(allowed=False)
        with self.assertRaises(RuntimeError):
            require_inside('lp', [100, 100, 110, 110])


class GateIsInTheLauncher(unittest.TestCase):
    """A round created after the gate must launch through it and carry its declaration."""

    def launchers(self):
        before = set(read_json(os.path.join(OBL, 'ROUNDS_BEFORE_GATE.json'))['launchers'])
        found = {}
        for ext in ('*.ps1', '*.cmd', '*.bat', '*.sh'):
            for p in (PACKAGE / 'evidence').rglob(ext):
                if 'owned_process_v' in p.read_text(encoding='utf-8-sig', errors='replace'):
                    found[p.relative_to(REPO).as_posix()] = p
        return before, found

    def assert_gated(self, text, name):
        launch = [line for line in text.splitlines() if 'world_model.owned_process_v' in line and not line.lstrip().startswith('#')]
        self.assertTrue(launch, name + ' does not launch the supervisor')
        for line in launch:
            self.assertIn('world_model.owned_process_v4 ', line, name)
            self.assertIn('obligations_gate.py', text, name)
            self.assertIn('$taskGate', line.split('world_model.owned_process_v')[0], name + ' launches the supervisor outside the gate')
            self.assertIn('--declaration', line, name)

    def test_template_launches_through_the_gate(self):
        text = (PACKAGE / 'obligations' / 'run_job_template.ps1').read_text(encoding='utf-8')
        self.assert_gated(text, 'run_job_template.ps1')
        self.assertLess(text.index("'_precheck'"), text.index('New-Item -ItemType Directory'), 'the precheck must precede the job folder')

    def test_closed_list_names_only_launchers(self):
        before, _ = self.launchers()
        self.assertEqual(len(before), 99)
        for p in before:
            self.assertTrue(p.startswith('ChatGPT/world_model/evidence/') and p.endswith('.ps1'), p)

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

    def test_each_new_control_names_workers_with_consistent_declarations(self):
        before = {REPO / Path(p).parent for p in read_json(Path(OBL) / 'ROUNDS_BEFORE_GATE.json')['launchers']}
        for control in (PACKAGE / 'evidence').rglob('[Cc][Oo][Nn][Tt][Rr][Oo][Ll].json'):
            # Windows also finds lowercase scientific outputs such as test109's
            # shore_r1/out/control.json. A job manifest still requires its declaration.
            if control.name != 'CONTROL.json' and 'jobs' not in read_json(control, 'utf-8-sig'):
                self.assertIn('out', control.parts)
                continue
            if control.parent in before:
                continue
            declaration = read_json(control.with_name('OBLIGATIONS.json'), 'utf-8-sig')
            jobs = read_json(control, 'utf-8-sig')['jobs']
            for job in jobs:
                with self.subTest(control=control, job=job['id']):
                    worker = REPO / job['worker']
                    from world_model.evidence_retention import verified_worker_bytes
                    snapshot=control.parent/(job['id']+'_source.py')
                    data=verified_worker_bytes(worker,snapshot,job['sha256'])
                    self.assertEqual(hashlib.sha256(data).hexdigest(), job['sha256'])
                    try:
                        self.assert_worker(data.decode('utf-8-sig'), declaration, control.parent, jobs)
                    except SyntaxError:
                        self.assert_archived_parse_failure(control.parent, job, data, declaration)

    def assert_archived_parse_failure(self, folder, job, data, declaration):
        # Two immutable snapshots never compiled. Require the exact failed run,
        # its contemporary gate receipt and a matching non-executable source.
        records = {
            ('network90','network_r1'): (
                '055061cbf678f9b16698d502aa65db95b4ab3298da616e75f3e13ddfe47b2a66',
                '3a20ebbd5173b23a59ad9cfeea024d13686f2c573daac44adbccb09a0931b141',
                'ca8fa6325ca004960d42e176f8d2856dbd79e41b739a0da8444268ac46318de9'),
            ('tracks15','cross_r1'): (
                'e8e794fc20ca4001e0eaae2834638bec7f04baece9224df96689cfab03fbb461',
                'b7e74b76035303b1d605d1d31700a939818761c46f28c71066ae88866b01dee0',
                'f5f6a1a76c4e3372ff9d78426845ed7664751c53f50e9262022545201c119a83')}
        key = (folder.name, job['id'])
        self.assertIn(key, records)
        self.assertEqual(folder.parent, PACKAGE/'evidence')
        gate, result = [(folder/(job['id']+'_owner.'+name+'.json')).read_bytes()
                        for name in ('obligations','result')]
        self.assertEqual(tuple(hashlib.sha256(b).hexdigest() for b in (data,gate,result)), records[key])
        with self.assertRaises(SyntaxError):
            compile(data, job['worker'], 'exec')
        self.assertTrue(json.loads(gate)['allowed'])
        self.assertEqual(json.loads(gate)['declaration']['regions'], declaration['regions'])
        receipt = json.loads(result)
        self.assertEqual((receipt['state'],receipt['exit_code'],receipt['accounting']['active_processes']),
                         ('WORKER_FAILURE',1,0))

    def assert_worker(self, source, declaration, directory=None, sibling_jobs=()):
        if not world_data_names(source):
            return
        self.assertTrue(declaration.get('regions') and not declaration.get('no_world_region'),
                        'worker names world data but has no declared region')
        tree = list(ast.walk(ast.parse(source)))
        functions = {a.asname or a.name for n in tree if isinstance(n, ast.ImportFrom)
                     and (n.module or '').split('.')[-1] == 'declared'
                     for a in n.names if a.name == 'require_inside'}
        modules = {a.asname or a.name for n in tree if isinstance(n, (ast.Import, ast.ImportFrom))
                   for a in n.names if a.name.split('.')[-1] == 'declared'}
        calls = {ast.unparse(n.func) for n in tree if isinstance(n, ast.Call)}
        direct = calls & (functions | {m + '.require_inside' for m in modules})
        if not direct and directory is not None:
            self.assertIsNotNone(entry_helper(source, declaration, directory, sibling_jobs),
                                 'worker lacks a direct or source-verified entry guard')
        else:
            self.assertTrue(direct, 'worker names world data without calling declared.require_inside')

    def test_source_verified_shared_guard(self):
        worker = 'from helper import *\ndef build():\n    base=gate()\n    open("RF1/fixture")\nif __name__=="__main__":dispatch(build)'
        helper = ('from world_model.obligations import declared\n'
                  'def gate():\n    root=Path(os.environ["CEAROI_ROOT"])\n'
                  '    declared.require_inside("lp",[1,2,3,4],root=root)\n    return root\n'
                  'def dispatch(fn):\n    try:fn(None)\n    except Exception:raise\n')
        declaration = dict(regions=[dict(sheet='lp',bbox=[1,2,3,4])])
        with tempfile.TemporaryDirectory() as folder:
            directory = Path(folder)/'fixture'
            directory.mkdir()
            source,archive = directory/'helper.py',directory/'scout_r1_source.py'
            def record(text):
                raw=text.encode('utf-8')
                source.write_bytes(raw)
                archive.write_bytes(raw)
                return [dict(id='scout_r1',worker='evidence/fixture/helper.py',sha256=hashlib.sha256(raw).hexdigest())]
            jobs=record(helper)
            self.assertIsNotNone(entry_helper(worker,declaration,directory,jobs))
            for broken in (worker.replace('base=gate()', 'base=1'),
                           worker.replace('base=gate()', 'open("RF1/unsafe")\n    base=gate()'),
                           worker.replace('dispatch(build)', 'dispatch(unrelated)')):
                self.assertIsNone(entry_helper(broken,declaration,directory,jobs))
            self.assertIsNone(entry_helper(worker,NO_WORLD,directory,jobs))
            source.write_bytes((helper+'# different module').encode())
            self.assertIsNone(entry_helper(worker,declaration,directory,jobs))
            early=record(helper.replace('    declared.require_inside(', '    return root\n    declared.require_inside('))
            self.assertIsNone(entry_helper(worker,declaration,directory,early))

    def test_worker_declaration_check_on_fixtures(self):
        data = 'path = "RF1/fixture"\n'
        call = 'from declared import require_inside as prove\nprove("lp", [1, 1, 2, 2])\n'
        self.assert_worker(data + call, dict(regions=[CARRIED]))
        for source, declaration in ((data + call, NO_WORLD), (data + '# require_inside()', dict(regions=[CARRIED]))):
            with self.assertRaises(AssertionError):
                self.assert_worker(source, declaration)


class OwnerGateTests(unittest.TestCase):
    def test_maker_preserves_all_other_v3_bytes(self):
        from world_model.make_owned_process_v4 import build, CHECK
        generated = (PACKAGE / 'owned_process_v4.py').read_bytes()
        self.assertEqual(generated, build())
        self.assertEqual(generated.count(CHECK), 1)
        self.assertEqual(generated.replace(CHECK, b''), (PACKAGE / 'owned_process_v3.py').read_bytes())

    def test_direct_launch_refused_before_owner_or_worker_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            folder = root / 'ChatGPT/world_model/evidence/new_round'
            job = folder / 'job'
            job.mkdir(parents=True)
            stem = folder / 'job_owner'
            cmd = [sys.executable, '-B', '-m', 'world_model.owned_process_v4', '--project', str(root),
                   '--cwd', str(root), '--work', str(job / 'w'), '--out', str(job / 'out'),
                   '--report', str(stem), '--memory-bytes', '100000000', '--output-bytes', '4096',
                   '--min-free-bytes', '1', '--wall-seconds', '5', '--', sys.executable, '-V']
            receipt = stem.with_suffix('.obligations.json')
            for value in (None, '{', '{"allowed": false}', '{"allowed": "true"}', '{"allowed": true}'):
                if value is not None:
                    receipt.write_text(value, encoding='utf-8')
                result = subprocess.run(cmd, capture_output=True, text=True)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn('obligations gate', result.stderr)
                self.assertFalse(stem.with_suffix('.start.json').exists())
                self.assertFalse(stem.with_suffix('.lock').exists())
                self.assertEqual(list(job.iterdir()), [])

    def test_instance_window_must_fit_the_sheet_before_mask_slicing(self):
        from declared import require_inside
        from unittest.mock import patch
        rec = dict(allowed=True, regions=[dict(sheet='lp', instance='LP-E008')])
        with patch('declared.record', return_value=rec), patch('declared.Registry') as registry:
            for box in ([-1, 5, 2, 8], [7571, 0, 7573, 1], [1.2, 0, 1.1, 1]):
                with self.assertRaises(ValueError):
                    require_inside('lp', box, root=REPO)
            registry.assert_not_called()


if __name__ == '__main__':
    unittest.main()
