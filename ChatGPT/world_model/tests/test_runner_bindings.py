"""Static runner bindings: the extractor reports what the selected runner actually executes, without running it."""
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

    def test_manifest_candidates_not_executed_are_visible(self):
        rows = {r['stage']: r for r in compare_manifest(self.doc, json.loads(MANIFEST.read_text(encoding='utf-8')))}
        for stage in ('seams', 'glacial', 'plains_fit', 'interiors', 'drainage'):
            with self.subTest(stage=stage):
                self.assertFalse(rows[stage]['runner_can_execute_candidate'])
        for stage in ('uplift', 'mountain_carve', 'spikes', 'sea_cliff', 'routing_qa'):
            with self.subTest(stage=stage):
                self.assertTrue(rows[stage]['runner_can_execute_candidate'])

    def test_extraction_records_runner_identity(self):
        import hashlib
        self.assertEqual(self.doc['sha256'], hashlib.sha256(RUNNER.read_bytes()).hexdigest())


class SyntheticRunnerTests(unittest.TestCase):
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


if __name__ == '__main__':
    unittest.main()
