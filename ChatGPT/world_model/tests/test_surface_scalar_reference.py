import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.reference_use import SURFACE_SCALARS, validate_use_contract
from world_model.surface_scalar_reference import KEYS, level_plain_scalars


class SurfaceScalarReferenceTests(unittest.TestCase):
    def setUp(self):
        identity = [dict(path='fixture',sha256='f'*64)]
        self.contract = dict(schema='surface-scalar-reference-v1',source_kind='DSM',
            permitted_uses=[SURFACE_SCALARS], no_raw_patch_export=True, confidence='canopy_sensitive',
            absolute_error_sigma_m=None, mask_rule='all_contributing_cells_eligible',
            licence='fixture',datum='fixture',attribution='synthetic',works_limit='manufactured plain',
            cover_date='fixture',source_evidence=identity,acceptance_evidence=identity)
        _, x = np.indices((108,108))
        self.plane = 2.*x
        self.land = np.ones(x.shape,bool)
        self.transform = [50.,0.,0.,0.,-50.,0.]

    def test_screened_canopy_and_known_slope(self):
        base = self.land.copy()
        base[:,51:55] = False
        self.plane[:,51:55] += 2500
        result = level_plain_scalars(self.plane,self.land,base,self.transform,self.contract)
        self.assertEqual(set(result['treeless']),set(KEYS)|{'eligible_area_km2'})
        slope = np.degrees(np.arctan(2./50.))
        self.assertAlmostEqual(result['treeless']['slope_p50_deg']['parts']['full'],slope,places=10)
        self.assertLess(result['treeless']['eligible_area_km2'],result['screened']['eligible_area_km2'])
        with self.assertRaises(ContractError):
            validate_use_contract(self.contract)

    def test_surface_scalar_use_cannot_admit_seed_or_unmasked_source(self):
        for key, value in [('source_kind','DTM'), ('permitted_uses',['earth_patch_seed']),
                           ('mask_rule','any_valid_cell'), ('no_raw_patch_export',False)]:
            with self.subTest(key=key), self.assertRaises(ContractError):
                level_plain_scalars(self.plane,self.land,self.land,self.transform,dict(self.contract,**{key:value}))
        with self.assertRaises(ContractError):
            level_plain_scalars(self.plane,~self.land,self.land,self.transform,self.contract)
