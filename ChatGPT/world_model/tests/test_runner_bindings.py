"""Static selection regressions; no runner is imported or executed."""
import json
from pathlib import Path
import unittest

from world_model.runner_bindings import compare_manifest, extract_bindings, extract_file

ROOT = Path(__file__).resolve().parents[3]
RUNNER = ROOT / 'v3_new_world/modeling/scripts/c1_s12_medium_chain_v59.py'
MANIFEST = ROOT / 'ChatGPT/world_model/profiles/lp_production_manifest_v1.json'


def options(doc, stage):
    return [o['producer'] for s in doc['stages'] if s['stage'] == stage for o in s['options']]


class RunnerV59BindingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.doc = extract_file(RUNNER)

    def test_general_path_hold_is_reported(self):
        holds = self.doc['holds']
        self.assertEqual([h['function'] for h in holds], ['_require_qualified_earth_workflow'])
        self.assertIn('EARTH_WORKFLOW_HOLD', holds[0]['message'])
        self.assertIn("'--fine-review' not in sys.argv", holds[0]['condition'])

    def test_main_chain_executes_recorded_versions(self):
        expected = {
            'stageC': ['l3_uplift_field_v34.py', 'l3_uplift_field_v26.py'],
            'stageD': ['l3_mountain_lem_v63.py', 'l3_mountain_lem_v62.py', 'l3_mountain_lem_v61.py',
                       'l3_mountain_lem_v45.py', 'l3_mountain_lem_v44.py'],
            'seam': ['l3_seam_grade_v7.py'],
            'stageE': ['l3_glacial_v10.py'],
            'stageF': ['l3_plains_stage_v11.py'],
            'interiors_a': ['l3_mountain_interiors_v11.py'],
            'spike': ['l3_spike_grade_v1.py'],
            'collapse': ['l3_sea_cliff_collapse_v1.py'],
            'routingQA': ['c1_terrain_routing_qa_v4.py'],
        }
        for stage, producers in expected.items():
            with self.subTest(stage=stage):
                self.assertEqual(options(self.doc, stage), producers)
        self.assertIn('l3_drainage_integrity_v6.py', self.doc['producers'])

    def test_driver_selection_records_flag_conditions(self):
        driver = next(s for s in self.doc['stages'] if s['stage'] == 'stageD')
        v61 = next(o for o in driver['options'] if o['producer'] == 'l3_mountain_lem_v61.py')
        self.assertEqual(v61['when'], ['not (a.lone_carve_review)', 'not (a.bed_completion_review)',
                                       'a.allow_native_review_stage_d'])
        default = driver['options'][-1]
        self.assertEqual(default['producer'], 'l3_mountain_lem_v44.py')
        self.assertTrue(all(c.startswith('not (') for c in default['when']))

    def test_fine_review_branch_is_a_separate_selection(self):
        fine = [c for c in self.doc['other_commands'] if c['function'] == '_fine_plains_review']
        self.assertEqual(len(fine), 1)
        self.assertEqual([o['producer'] for o in fine[0]['options']],
                         ['l3_plains_stage_v95.py', 'l3_plains_stage_v94.py', 'l3_plains_stage_v93.py',
                          'l3_plains_stage_v78.py', 'l3_plains_stage_v75.py', 'l3_plains_stage_v58.py'])

    def test_manifest_candidates_compare_only_explicit_stage_bindings(self):
        aliases = dict(uplift=['stageC'], mountain_carve=['stageD'], seams=['seam'], glacial=['stageE'],
                       plains_fit=['stageF'], interiors=['interiors_a'], spikes=['spike'],
                       sea_cliff=['collapse'], routing_qa=['routingQA'])
        rows = {r['stage']: r for r in compare_manifest(self.doc, json.loads(MANIFEST.read_text(encoding='utf-8')),
                producer_root='v3_new_world/modeling/scripts', stage_map=aliases)}
        for stage in ('seams', 'glacial', 'plains_fit', 'interiors'):
            with self.subTest(stage=stage):
                self.assertIs(rows[stage]['candidate_observed'], False)
        for stage in ('uplift', 'mountain_carve', 'spikes', 'sea_cliff', 'routing_qa'):
            with self.subTest(stage=stage):
                self.assertIs(rows[stage]['candidate_observed'], True)
                self.assertFalse(rows[stage]['integration_proven'])
                self.assertTrue(rows[stage]['holds'])
        self.assertIsNone(rows['drainage']['candidate_observed'])  # dynamic stage name is not a proven binding

    def test_extraction_records_runner_identity(self):
        import hashlib
        self.assertEqual(self.doc['sha256'], hashlib.sha256(RUNNER.read_bytes()).hexdigest())


class SyntheticRunnerTests(unittest.TestCase):
    def test_alias_captures_value_before_reassignment(self):
        doc = extract_bindings("driver='old.py'\nalias=driver\ndriver='new.py'\nstep('D','o','w',[alias])")
        self.assertEqual(options(doc, 'D'), ['old.py'])

    def test_loop_assignment_and_dynamic_launch_are_explicitly_unresolved(self):
        doc = extract_bindings("driver='old.py'\nfor x in values:\n    driver=x\nstep('D','o','w',[driver])\nsubprocess.run(cfg['command'])")
        self.assertEqual(options(doc, 'D'), [])
        self.assertTrue(doc['stages'][0]['unresolved'])
        self.assertEqual(len(doc['launch_sites']), 1)
        self.assertEqual(doc['launch_sites'][0]['status'], 'unresolved_wrapper_and_reachability')

    def test_incidental_lists_do_not_establish_stage_binding(self):
        doc = extract_bindings("reference_files=['plain.py']")
        row = compare_manifest(doc, {'stages': [{'id': 'D', 'candidate_path': 'scripts/plain.py'}]},
                               producer_root='scripts')[0]
        self.assertIsNone(row['candidate_observed'])
        self.assertEqual(doc['other_commands'][0]['kind'], 'list_observation_not_proven_launch')

    def test_unbound_directory_and_unsafe_paths_cannot_match(self):
        doc = extract_bindings("step('D','o','w',['plain.py'])")
        manifest = {'stages': [{'id': 'D', 'candidate_path': 'scripts/plain.py'}]}
        self.assertIsNone(compare_manifest(doc, manifest)[0]['candidate_observed'])
        for bad in ('../scripts', '/absolute', 'C:/absolute'):
            with self.subTest(root=bad), self.assertRaises(ValueError):
                compare_manifest(doc, manifest, producer_root=bad)

    def test_manifest_comparison_requires_stage_and_full_path(self):
        doc = extract_bindings('step("C", "o", "w", ["plain.py"])')
        manifest = {'stages': [
            {'id': 'F', 'candidate_path': 'scripts/plain.py'},
            {'id': 'C', 'candidate_path': 'different/plain.py'},
            {'id': 'uplift', 'candidate_path': 'scripts/plain.py'},
        ]}
        rows = compare_manifest(doc, manifest, producer_root='scripts', stage_map={'uplift': ['C']})
        self.assertEqual([r['candidate_observed'] for r in rows], [None, False, True])
        self.assertTrue(all('runner_can_execute_candidate' not in r for r in rows))
        self.assertEqual(rows[0]['status'], 'unresolved')

    def test_fixed_fine_command_survives_real_runner_mutation(self):
        source = RUNNER.read_text(encoding='utf-8-sig')
        start = source.index("command=['l3_plains_stage_v95.py'")
        end = source.index(",'--fine-review'", start)
        source = source[:start] + "command=['l3_plains_stage_v126.py'" + source[end:]
        fine = [c for c in extract_bindings(source)['other_commands'] if c['function'] == '_fine_plains_review']
        self.assertEqual([o['producer'] for c in fine for o in c['options']], ['l3_plains_stage_v126.py'])

    def test_branch_reassignment_preserves_both_selections(self):
        doc = extract_bindings('''
def main(a):
    driver = 'old.py'
    if a.new:
        driver = 'new.py'
    step('D', 'out', 'why', [driver])
''')
        self.assertEqual([(o['producer'], o['when']) for o in doc['stages'][0]['options']],
                         [('new.py', ['a.new']), ('old.py', ['not (a.new)'])])

    def test_partial_dynamic_selection_is_unresolved_not_absent(self):
        doc = extract_bindings('''
driver = 'known.py'
if flag:
    driver = config['producer']
step('D', 'out', 'why', [driver])
''')
        row = compare_manifest(doc, {'stages': [{'id': 'D', 'candidate_path': 'scripts/new.py'}]},
                               producer_root='scripts')[0]
        self.assertIsNone(row['candidate_observed'])
        self.assertEqual(row['status'], 'unresolved')

    SOURCE = '''
def hold():
    raise SystemExit("HOLD: not qualified")
if __name__ == "__main__" and "--x" not in sys.argv:
    hold()
def main(a):
    def step(name, out, why, cmd, needs=()):
        pass
    driver = "d_v2.py" if a.new else "d_v1.py"
    step("D", "out", "why", [driver, "--k"] + extra)
    if a.flag:
        step("E", "o", "w", ["e_v3.py"])
    else:
        step("E", "o", "w", ["e_v2.py"])
    command = ["f_v9.py" if a.fine else "f_v8.py", "--fine"]
'''

    def test_mutation_changes_bindings(self):
        base = extract_bindings(self.SOURCE)
        mutated = extract_bindings(self.SOURCE.replace('"e_v2.py"', '"e_v5.py"'))
        self.assertIn('e_v2.py', base['producers'])
        self.assertNotIn('e_v2.py', mutated['producers'])
        self.assertIn('e_v5.py', mutated['producers'])
        self.assertNotEqual(base['sha256'], mutated['sha256'])

    def test_conditions_and_names_resolved(self):
        doc = extract_bindings(self.SOURCE)
        self.assertEqual([(o['producer'], o['when']) for s in doc['stages'] if s['stage'] == 'D' for o in s['options']],
                         [('d_v2.py', ['a.new']), ('d_v1.py', ['not (a.new)'])])
        e = [(s['options'][0]['producer'], s['conditions']) for s in doc['stages'] if s['stage'] == 'E']
        self.assertEqual(e, [('e_v3.py', ['a.flag']), ('e_v2.py', ['not (a.flag)'])])
        self.assertEqual([o['producer'] for o in doc['other_commands'][0]['options']], ['f_v9.py', 'f_v8.py'])
        self.assertEqual(doc['holds'][0]['message'], 'HOLD: not qualified')

    def test_source_is_never_executed(self):
        doc = extract_bindings('raise RuntimeError("executed")\nstep("S", "o", "w", ["s_v1.py"])\n')
        self.assertEqual(doc['producers'], ['s_v1.py'])

    def test_a_repository_relative_stage_root_resolves_a_slashed_producer(self):
        doc = extract_bindings("step('X', 'o', 'w', ['pkg/tools/run.py'])")
        manifest = {'stages': [{'id': 'X', 'candidate_path': 'pkg/tools/run.py'}]}
        row = compare_manifest(doc, manifest, producer_root='scripts', stage_roots={'X': ''})[0]
        self.assertIs(row['candidate_observed'], True)
        without = compare_manifest(doc, manifest, producer_root='scripts')[0]
        self.assertIs(without['candidate_observed'], False)

    def test_a_declaration_resolves_only_a_stage_with_no_step(self):
        source = ("PRODUCTION_STAGE_DECLARATIONS = {'lib': 'support.py', 'run': 'other.py'}\n"
                  "step('run', 'o', 'w', ['real.py'])\n")
        doc = extract_bindings(source)
        manifest = {'stages': [{'id': 'lib', 'candidate_path': 'scripts/support.py'},
                               {'id': 'run', 'candidate_path': 'scripts/other.py'}]}
        rows = {row['stage']: row for row in compare_manifest(doc, manifest, producer_root='scripts')}
        self.assertEqual(rows['lib']['status'], 'declared_static_match')
        self.assertIs(rows['lib']['candidate_observed'], True)
        self.assertEqual(rows['run']['status'], 'no_static_match')

    def test_a_dynamic_declaration_is_not_recorded(self):
        doc = extract_bindings("PRODUCTION_STAGE_DECLARATIONS = {'lib': picked}\n")
        self.assertEqual(doc['declarations'], {})


if __name__ == '__main__':
    unittest.main()
