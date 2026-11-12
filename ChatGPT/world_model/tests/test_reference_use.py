"""Reference consumption invariants, including poison and datum perturbations."""
import unittest
import numpy as np
from world_model.contracts import ContractError
from world_model.reference_use import FORBIDDEN, USE, relative_descriptors, validate_use_contract


def contract():
    evidence = [{'path': 'fixture.json', 'sha256': 'a' * 64}]
    return dict(schema='reference-use-v1', permitted_uses=[USE], prohibited_uses=list(FORBIDDEN),
        source_kind='DTM', datum='fixture local datum',
        uncertainty=dict(local_absolute_error_status='unmeasured', local_error_sigma_m=None,
                         inverse_variance_weight=None, provider_accuracy_is_local_measurement=False),
        mask_rule='all_contributing_cells_eligible',
        role_rule='separate_roles_exclude_uncertain_boundaries', no_raw_patch_export=True,
        limitations=['No local absolute accuracy measurement.'], source_evidence=evidence,
        acceptance_evidence=evidence)


class ReferenceUseTests(unittest.TestCase):
    def setUp(self):
        y, x = np.indices((12, 16))
        self.z = 3.0 * x + 4.0 * y + 700.0
        self.mask = np.ones(self.z.shape, bool)

    def test_independent_plane_oracle_and_coarsening(self):
        d = relative_descriptors(self.z, self.mask, 25, contract(), lags_m=(50, 100))
        self.assertEqual(d['target_shape'], [6, 8])
        self.assertEqual(d['complete_target_cells'], 48)
        lag = d['roles']['landscape_context']['lags']
        self.assertEqual(lag['50']['grid_x']['pairs'], 42)
        self.assertEqual(lag['50']['grid_x']['signed_difference_p05_p50_p95_m'], [6.0]*3)
        self.assertEqual(lag['100']['grid_y']['pairs'], 32)
        self.assertEqual(lag['100']['grid_y']['signed_difference_p05_p50_p95_m'], [16.0]*3)

    def test_constant_datum_change_does_not_change_descriptors(self):
        a = relative_descriptors(self.z, self.mask, 25, contract())
        b = relative_descriptors(self.z + 1000, self.mask, 25, contract())
        self.assertEqual(a, b)

    def test_held_poison_cannot_change_result_or_bridge_gap(self):
        self.mask[:, 6:8] = False
        poison = self.z.copy()
        poison[~self.mask] = np.nan
        a = relative_descriptors(self.z, self.mask, 25, contract(), lags_m=(100,))
        b = relative_descriptors(poison, self.mask, 25, contract(), lags_m=(100,))
        self.assertEqual(a, b)
        # Three good columns left and four right, hence 1+2 length-3 spans per row.
        self.assertEqual(a['roles']['landscape_context']['lags']['100']['grid_x']['pairs'], 18)

    def test_uncertain_role_boundaries_are_not_core(self):
        roles = np.ones(self.z.shape, np.uint8)
        roles[:, 8:] = 2
        uncertain = np.zeros(self.z.shape, bool)
        uncertain[:, 6:10] = True
        d = relative_descriptors(self.z, self.mask, 25, contract(),
                                 roles=roles, role_boundary_uncertain=uncertain)
        self.assertEqual(d['roles']['landscape_context']['target_cells'], 48)
        self.assertEqual(d['roles']['role_1']['target_cells'], 18)
        self.assertEqual(d['roles']['role_2']['target_cells'], 18)

    def test_unsupported_uses_and_invented_weights_fail(self):
        for use in FORBIDDEN:
            with self.subTest(use=use), self.assertRaises(ContractError):
                validate_use_contract(contract(), use)
        for key, value in [('local_error_sigma_m', .2), ('inverse_variance_weight', 25)]:
            bad = contract()
            bad['uncertainty'][key] = value
            with self.assertRaises(ContractError):
                relative_descriptors(self.z, self.mask, 25, bad)
        bad = contract()
        bad['source_evidence'] = []
        with self.assertRaises(ContractError):
            validate_use_contract(bad)

    def test_bad_resolution_and_invalid_eligible_values_fail(self):
        for spacing in (0, float('nan'), 30, 100):
            with self.subTest(spacing=spacing), self.assertRaises(ContractError):
                relative_descriptors(self.z, self.mask, spacing, contract())
        self.z[1, 1] = np.nan
        with self.assertRaises(ContractError):
            relative_descriptors(self.z, self.mask, 25, contract())


if __name__ == '__main__':
    unittest.main()
