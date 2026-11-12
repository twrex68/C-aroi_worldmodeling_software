"""Exercise the 7-15 law through actual placement at the 50 m target.

Manufactured donors prove count handling and unchanged shared-band behavior,
not variety, source admission, geomorphic fitness or terrain acceptance.
"""
import ast
from pathlib import Path
import unittest

import numpy as np
import l3_plains_stage_v127 as prior
import l3_plains_stage_v128 as current


def banks(count):
    labels = np.zeros((50, 50), np.int32)
    labels[24, 24] = labels[25, 24] = labels[25, 25] = 1
    receivers = np.full(labels.shape, -1, np.int32)
    receivers[24, 24] = receivers[25, 25] = 25*50+24
    receivers[25, 24] = 25*50+26
    feature = dict(label=1, cells=3, receiver_yx=[25, 26],
                   bbox_yxyx=[24, 26, 24, 26], area_km2=3*.025**2,
                   relief_above_outlet_m=1.)
    return [dict(id=f'donor-{i}', labels=labels, receivers=receivers,
                 eligible=np.ones(labels.shape, bool), step_m=25., features=[feature])
            for i in range(count)]


def placement(module, donors):
    allowed = np.zeros((10, 10), bool)
    allowed[4:8, 4:8] = True
    return module.plan_earth_seed_placement(
        allowed, donors, np.full(10, 50.), 50., core_cells=4,
        feature_key='manufactured-count-contract')


class DistrictBankProducerTests(unittest.TestCase):
    def test_actual_placement_accepts_seven_through_fifteen(self):
        for count in range(7, 16):
            with self.subTest(count=count):
                ownership, report = placement(current, banks(count))
                self.assertEqual(np.count_nonzero(ownership), 16)
                self.assertEqual(len(report['source_template_counts']), count)
                self.assertEqual(report['repeated_control_combinations'], 0)

    def test_six_sixteen_and_duplicate_ids_are_refused(self):
        for count in (6, 16):
            with self.subTest(count=count), self.assertRaisesRegex(ValueError, '7-15'):
                placement(current, banks(count))
        donors = banks(13)
        donors[-1]['id'] = donors[0]['id']
        with self.assertRaisesRegex(ValueError, '7-15'):
            placement(current, donors)

    def test_shared_valid_band_preserves_existing_placement_exactly(self):
        for count in (7, 8, 12):
            with self.subTest(count=count):
                old_owner, old_report = placement(prior, banks(count))
                new_owner, new_report = placement(current, banks(count))
                np.testing.assert_array_equal(new_owner, old_owner)
                self.assertEqual(new_report, old_report)

    def test_all_nine_guards_change_without_algorithm_or_binding_changes(self):
        old = Path(prior.__file__).read_text(encoding='utf-8')
        new = Path(current.__file__).read_text(encoding='utf-8')
        expected = old.replace('6<=len(banks)<=12', '7<=len(banks)<=15').replace('6-12', '7-15')
        expected = expected.replace('l3_plains_stage_v127.py', 'l3_plains_stage_v128.py').replace(chr(8212), '-')
        self.assertEqual(ast.dump(ast.parse(new)), ast.dump(ast.parse(expected)))
        self.assertEqual(new.count('7<=len(banks)<=15'), 9)
        self.assertNotIn('6<=len(banks)<=12', new)
        self.assertNotIn(chr(8212), new)


if __name__ == '__main__':
    unittest.main()
