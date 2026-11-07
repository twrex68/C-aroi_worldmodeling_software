"""Every file in profiles/ is classified by profiles/INDEX.json (no unclassified configuration)."""
import fnmatch
import json
import unittest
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
        names = [p.name for p in PROFILES.iterdir() if p.is_file() and p.name not in ('INDEX.json', 'INDEX.md')]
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


if __name__ == '__main__':
    unittest.main()
