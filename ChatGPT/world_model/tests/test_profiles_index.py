"""Every file in profiles/ is classified by profiles/INDEX.json (no unclassified configuration)."""
import fnmatch
import json
import unittest
import tempfile
from pathlib import Path

PROFILES = Path(__file__).resolve().parents[1] / 'profiles'


def classify(names, rules):
    out = {}
    for name in names:
        out[name] = next((r['category'] for r in rules if fnmatch.fnmatchcase(name, r['pattern'])), None)
    return out


class ProfilesIndexTest(unittest.TestCase):
    def setUp(self):
        self.index = json.loads((PROFILES / 'INDEX.json').read_text(encoding='utf-8'))

    def test_every_profile_file_is_classified(self):
        names = [p.relative_to(PROFILES).as_posix() for p in PROFILES.rglob('*') if p.is_file()
                 and p.relative_to(PROFILES).as_posix() not in self.index['excluded_paths']]
        result = classify(names, self.index['rules'])
        unclassified = sorted(n for n, c in result.items() if c is None)
        self.assertEqual(unclassified, [], 'add a rule to profiles/INDEX.json for these files')

    def test_rule_categories_are_declared(self):
        declared = set(self.index['categories'])
        for rule in self.index['rules']:
            self.assertIn(rule['category'], declared, rule['pattern'])

    def test_configuration_is_not_shadowed_by_run_record_rules(self):
        rules = self.index['rules']
        expected = {
            'example_world_v1.json': 'world_profile',
            'cearoi_v1.json': 'world_profile',
            'cearoi_policy_v1.json': 'world_policy',
            'lp_production_manifest_v1.json': 'production_manifest',
            'carrand_system_contract_v144.json': 'pilot_system_contract',
            'carrand_bounded_preservation_v70.json': 'pilot_run_record',
            'saral_network_geometry_v1.json': 'pilot_run_record',
        }
        self.assertEqual(classify(expected, rules), expected)

    def test_unknown_name_is_reported_unclassified(self):
        self.assertIsNone(classify(['new_world_v1.json'], self.index['rules'])['new_world_v1.json'])

    def test_nested_unclassified_profile_fails_actual_coverage_check(self):
        global PROFILES
        original = PROFILES
        with tempfile.TemporaryDirectory() as folder:
            try:
                PROFILES = Path(folder)
                nested = PROFILES / 'worlds/new_world/unclassified.json'
                nested.parent.mkdir(parents=True)
                nested.write_text('{}', encoding='utf-8')
                with self.assertRaisesRegex(AssertionError, 'worlds/new_world/unclassified.json'):
                    self.test_every_profile_file_is_classified()
            finally:
                PROFILES = original

    def test_nested_world_definition_has_explicit_classification(self):
        names = ['worlds/new_world/world_v1.json', 'worlds/new_world/policy_v1.json',
                 'worlds/new_world/unclassified.json']
        self.assertEqual(classify(names, self.index['rules']), dict(zip(names,
                         ['world_profile', 'world_policy', None])))


if __name__ == '__main__':
    unittest.main()
