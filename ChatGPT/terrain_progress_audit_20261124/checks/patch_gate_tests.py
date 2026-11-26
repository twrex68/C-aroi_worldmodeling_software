"""One-off: update the gate tests and the closed launcher list for gate version 2. Run once from world_model/."""
import io
import json
import os

p = 'tests/test_obligations_gate.py'
s = io.open(p, encoding='utf-8', newline='').read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a, s.count(a))
    s = s.replace(a, b)


rep("NO_WORLD = dict(no_world_region=True, reason='analytical plane, no world cells')",
    "NO_WORLD = dict(no_world_region=True, kind='analytical_plane', reason='analytical plane, no world cells')\n"
    "AUTHORITY = 'author decision of 24 November 2026'")
rep("        self.assertFalse(self.gate(dict(no_world_region=True, reason='n/a'))[0])\n",
    "        self.assertFalse(self.gate(dict(no_world_region=True, reason='n/a'))[0])\n"
    "        self.assertFalse(self.gate(dict(no_world_region=True, reason='analytical plane, no world cells'))[0], 'kind is required')\n"
    "        self.assertFalse(self.gate(dict(NO_WORLD, kind='other'))[0])\n"
    "        self.assertFalse(self.gate(dict(NO_WORLD, reason='xxxxxxxxxxxxxxxx'))[0], 'filler is not a reason')\n")
rep("authority='author'),\n", "authority=AUTHORITY),\n")
rep("authority=' ')):",
    "authority=' '),\n"
    "                    dict(obligation_id='F-STAGED', reason='the staged mask is loaded by this job', authority='me'),\n"
    "                    dict(obligation_id='F-STAGED', reason='............', authority=AUTHORITY)):")
rep("authority='author decision, fixture')", "authority=AUTHORITY)", 2)
rep("authority='fixture')", "authority=AUTHORITY)")

NEW_TESTS = '''    def test_malformed_regions_are_refused_not_passed(self):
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
        ok, rec = self.gate(dict(regions=[dict(sheet='lp', bbox=[148.2, 148.9, 148.9, 149.1])]))
        self.assertEqual(rec['regions'][0]['bbox'], [148, 148, 149, 150])
        self.assertTrue(ok, rec['refusals'])
        self.assertFalse(self.gate(dict(regions=[dict(sheet='lp', bbox=[149.2, 149.9, 150.1, 150.1])]))[0])

    def test_no_world_declaration_with_world_data_in_the_worker_is_warned(self):
        w = os.path.join(self.tmp.name, 'worker_reads_world.py')
        with open(w, 'w', encoding='utf-8') as f:
            f.write("PATH = 'v3_new_world/modeling/intermediates/" + "rf1/x/lp_" + "elev.npy'\\n")
        ok, rec = evaluate(self.tmp.name, NO_WORLD, self.registry, ['python', w])
        self.assertTrue(ok)
        self.assertEqual(len(rec['warnings']), 1)
        clean = os.path.join(self.tmp.name, 'worker_clean.py')
        with open(clean, 'w', encoding='utf-8') as f:
            f.write('print(1)\\n')
        self.assertEqual(evaluate(self.tmp.name, NO_WORLD, self.registry, ['python', clean])[1]['warnings'], [])

'''
rep("    def run_cli(self, declaration, write=True):", NEW_TESTS + "    def run_cli(self, declaration, write=True):")
rep("""               'import sys;open(sys.argv[1],"w").close();sys.exit(7)', marker]""",
    """               'import os,sys;open(sys.argv[1],"w").write(os.environ.get("CEAROI_OBLIGATIONS_RECORD",""));sys.exit(7)', marker]""")
rep("        return code, os.path.exists(marker), read_json(rep + '.obligations.json')",
    "        seen = None\n"
    "        if os.path.exists(marker):\n"
    "            with open(marker, encoding='utf-8') as f:\n"
    "                seen = f.read()\n"
    "        return code, seen, read_json(rep + '.obligations.json')")
rep("        self.assertFalse(ran)\n        self.assertFalse(rep['allowed'])", "        self.assertIsNone(ran)\n        self.assertFalse(rep['allowed'])")
rep("        self.assertEqual(code, REFUSED)\n        self.assertFalse(ran)\n\n", "        self.assertEqual(code, REFUSED)\n        self.assertIsNone(ran)\n\n")
rep("        self.assertEqual(code, 7)\n        self.assertTrue(ran)\n        self.assertTrue(rep['allowed'])",
    "        self.assertEqual(code, 7)\n"
    "        self.assertTrue(ran.endswith('job_owner.obligations.json'), 'the job is told where its gate record is')\n"
    "        self.assertTrue(rep['allowed'])\n"
    "        self.assertEqual(len(rep['registry_sha256']), 64)")

WORKER_TESTS = '''class WorkerProvesItsWindow(unittest.TestCase):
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
        for box, sheet in (([99, 100, 110, 110], 'lp'), ([150, 150, 201, 160], 'lp'), ([100, 100, 110, 110], 'kethara')):
            with self.assertRaises(RuntimeError):
                require_inside(sheet, box)
        self.write(allowed=False)
        with self.assertRaises(RuntimeError):
            require_inside('lp', [100, 100, 110, 110])


'''
rep("class GateIsInTheLauncher(unittest.TestCase):", WORKER_TESTS + "class GateIsInTheLauncher(unittest.TestCase):")
rep("        found = {p.relative_to(REPO).as_posix(): p for p in (PACKAGE / 'evidence').rglob('run_job.ps1')}",
    "        found = {}\n"
    "        for ext in ('*.ps1', '*.cmd', '*.bat', '*.sh'):\n"
    "            for p in (PACKAGE / 'evidence').rglob(ext):\n"
    "                if 'owned_process_v' in p.read_text(encoding='utf-8-sig', errors='replace'):\n"
    "                    found[p.relative_to(REPO).as_posix()] = p")
rep("        self.assertEqual(len(before), 93)\n        for p in before:\n"
    "            self.assertTrue(p.startswith('ChatGPT/world_model/evidence/') and p.endswith('/run_job.ps1'), p)",
    "        self.assertEqual(len(before), 99)\n        for p in before:\n"
    "            self.assertTrue(p.startswith('ChatGPT/world_model/evidence/') and p.endswith('.ps1'), p)")
io.open(p, 'w', encoding='utf-8', newline='').write(s)

found = []
for root, _, files in os.walk('evidence'):
    for f in files:
        if f.lower().endswith(('.ps1', '.cmd', '.bat', '.sh')):
            q = os.path.join(root, f)
            if 'owned_process_v' in io.open(q, encoding='utf-8-sig', errors='replace').read():
                found.append('ChatGPT/world_model/' + q.replace(os.sep, '/'))
old = json.load(open('obligations/ROUNDS_BEFORE_GATE.json', encoding='utf-8'))
assert set(old['launchers']) <= set(found), sorted(set(old['launchers']) - set(found))
doc = dict(schema='rounds-before-obligations-gate-v2',
           note='Shell launchers under evidence that start the supervisor and existed on 24 November 2026, before the gate. '
                'Closed history: not edited, not gated. Version 2 adds the six launchers not named run_job.ps1, which version 1 '
                'and its test did not see. Any other launcher under evidence must call obligations_gate.py.',
           launchers=sorted(found))
io.open('obligations/ROUNDS_BEFORE_GATE.json', 'w', encoding='utf-8', newline='\n').write(json.dumps(doc, indent=1) + '\n')
print(len(found), sorted(set(found) - set(old['launchers'])))
