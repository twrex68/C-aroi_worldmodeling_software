"""Reject known morphology failures without requiring retained GIS payloads."""
import json
import math
from pathlib import Path
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import assess_generated_morphology


RANGES = {
    'slope_p50_deg': [1., 3.],
    'slope_p90_deg': [4., 8.],
    'relief_1km_mw_m': [20., 40.],
    'structure_hurst': [.4, .8],
}
INSIDE = dict(slope_p50_deg=2., slope_p90_deg=6.,
              relief_1km_mw_m=30., structure_hurst=.6)


class GeneratedMorphologyTests(unittest.TestCase):
    def test_both_reference_boundaries_are_inclusive(self):
        for key, bounds in RANGES.items():
            for boundary in bounds:
                with self.subTest(metric=key, boundary=boundary):
                    values = dict(INSIDE, **{key: boundary})
                    result = assess_generated_morphology(values, RANGES, complete_support=True)
                    self.assertTrue(result['passed'])
                    self.assertEqual(result['comparisons'][key]['value'], boundary)
                    self.assertIsNone(result['comparisons'][key]['reason'])

    def test_adjacent_representable_values_outside_each_boundary_hold(self):
        for key, (low, high) in RANGES.items():
            for value in (math.nextafter(low, -math.inf), math.nextafter(high, math.inf)):
                with self.subTest(metric=key, value=value):
                    result = assess_generated_morphology(
                        dict(INSIDE, **{key: value}), RANGES, complete_support=True)
                    self.assertFalse(result['passed'])
                    self.assertEqual(result['status'], 'HELD_MORPHOLOGY')
                    self.assertEqual(result['comparisons'][key]['reason'], 'outside_reference_range')
                    self.assertEqual(result['comparisons'][key]['value'], value)
                    self.assertTrue(all(row['inside'] for name, row in result['comparisons'].items()
                                        if name != key))

    def test_missing_and_unusable_measurements_hold_and_serialize(self):
        for key in RANGES:
            for value in (None, math.nan, math.inf, -math.inf, True, False, np.bool_(True), '2'):
                with self.subTest(metric=key, value=value):
                    result = assess_generated_morphology(
                        dict(INSIDE, **{key: value}), RANGES, complete_support=True)
                    self.assertFalse(result['passed'])
                    self.assertIsNone(result['comparisons'][key]['value'])
                    self.assertEqual(result['comparisons'][key]['reason'], 'missing_or_nonfinite_measurement')
                    json.dumps(result, allow_nan=False)
            values = dict(INSIDE)
            del values[key]
            with self.subTest(metric=key, omitted=True):
                result = assess_generated_morphology(values, RANGES, complete_support=True)
                self.assertFalse(result['passed'])
                self.assertEqual(result['comparisons'][key]['reason'], 'missing_or_nonfinite_measurement')

    def test_in_range_measurements_require_explicit_complete_support(self):
        for support in (False, None, 1, 'true', np.bool_(True)):
            with self.subTest(support=support):
                result = assess_generated_morphology(INSIDE, RANGES, complete_support=support)
                self.assertFalse(result['passed'])
                self.assertFalse(result['complete_support'])
                self.assertTrue(all(row['reason'] == 'incomplete_support'
                                    for row in result['comparisons'].values()))

    def test_invalid_reference_ranges_are_contract_errors(self):
        invalid = (None, '1,3', 3, [], [1], [1, 2, 3], [3, 1], [math.nan, 3],
                   [1, math.inf], [-math.inf, 3], [True, 3], [1, False],
                   [np.bool_(True), 3], ['1', 3], [1, 3j])
        for key in RANGES:
            for bounds in invalid:
                with self.subTest(metric=key, bounds=bounds):
                    with self.assertRaisesRegex(ContractError, 'Invalid morphology comparison range: ' + key):
                        assess_generated_morphology(INSIDE, dict(RANGES, **{key: bounds}), complete_support=True)
            ranges = dict(RANGES)
            del ranges[key]
            with self.subTest(metric=key, omitted=True):
                with self.assertRaisesRegex(ContractError, 'Invalid morphology comparison range: ' + key):
                    assess_generated_morphology(INSIDE, ranges, complete_support=True)

    def test_range_pass_is_not_scientific_or_novelty_acceptance(self):
        result = assess_generated_morphology(INSIDE, RANGES, complete_support=True)
        self.assertTrue(result['passed'])
        self.assertEqual(result['status'], 'RANGES_MET_UNREVIEWED')
        self.assertFalse(result['scientific_acceptance'])
        self.assertFalse(result['novelty_qualified'])
        self.assertEqual(INSIDE, {key: row['value'] for key, row in result['comparisons'].items()})

    def test_retained_inland_failure_remains_held_despite_two_passing_metrics(self):
        path = Path(__file__).with_name('fixtures') / 'morphology_failure_20261114.json'
        fixture = json.loads(path.read_text(encoding='utf-8'))
        result = assess_generated_morphology(fixture['metrics'], fixture['ranges'],
                                             complete_support=fixture['complete_support'])
        self.assertFalse(result['passed'])
        self.assertEqual(result['status'], 'HELD_MORPHOLOGY')
        self.assertEqual(sorted(key for key, row in result['comparisons'].items() if not row['inside']),
                         fixture['expected_outside'])
        self.assertTrue(result['comparisons']['slope_p90_deg']['inside'])
        self.assertTrue(result['comparisons']['relief_1km_mw_m']['inside'])
        self.assertFalse(result['scientific_acceptance'])
        self.assertFalse(result['novelty_qualified'])


if __name__ == '__main__':
    unittest.main()
