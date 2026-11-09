"""The unit-1 window lifecycle records: the committed evidence must bind the
chain proof, GIS export readback and chain-scope recovery to the accepted
attempt-7 payload identity, with every gate explicit. These are record
regressions over in-repo JSON; no terrain, no local GIS payloads needed."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[3]
EV = ROOT / 'ChatGPT/world_model/evidence/LP_R04_20261025'
ACCEPTED = '02e819419b86caad7d6c95c260283fc82a65ce50deb54a1292ae3e63cd31e2b7'


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


class Unit1LifecycleRecordTests(unittest.TestCase):
    def test_chain_proof_binds_the_accepted_identity(self):
        rb = read(EV / 'receiving_join_chain_proof_20261109/READBACK.json')
        self.assertEqual(rb['payload_sha256'], ACCEPTED)
        self.assertIs(rb['regression_match'], True)
        self.assertEqual(rb['status'], 'RECEIVING_JOIN_SLICE_SAVED_NOT_ACCEPTANCE')

    def test_gis_export_readback_gates_hold(self):
        rb = read(EV / 'receiving_join_gis_export_20261109/READBACK.json')
        self.assertEqual(rb['source_payload_sha256'], ACCEPTED)
        ex = rb['export_readback']
        self.assertIs(ex['values_exact'], True)
        self.assertIs(ex['crs_matches'], True)
        self.assertIs(ex['transform_exact'], True)
        self.assertIs(ex['nodata_is_nan'], True)
        self.assertLess(ex['max_center_lat_delta_deg'], 1e-9)
        self.assertLess(ex['max_center_lon_delta_deg'], 1e-9)
        self.assertEqual(ex['valid_cells'], 213635)
        self.assertEqual(rb['geometry']['window_yxyx'], [2915, 3275, 1835, 2548])

    def test_chain_recovery_reproduced_the_accepted_identity(self):
        rb = read(EV / 'receiving_join_chain_recovery_20261109/READBACK.json')
        self.assertEqual(rb['payload_sha256'], ACCEPTED)
        self.assertIs(rb['regression_match'], True)
        failed = read(ROOT / 'ChatGPT/world_model/evidence/receiving_join_chain_recovery_20261109_owner.result.json')
        self.assertEqual(failed['state'], 'WORKER_FAILURE')
        self.assertEqual(failed['accounting']['active_processes'], 0)
        resumed = read(ROOT / 'ChatGPT/world_model/evidence/receiving_join_chain_recovery_20261109_owner_r2.result.json')
        self.assertEqual(resumed['state'], 'WORKER_EXITED')
        self.assertEqual(resumed['exit_code'], 0)

    def test_numeric_before_after_measurements_are_recorded(self):
        fit = read(EV / 'receiving_join_chain_proof_20261109/FIT.json')
        self.assertGreater(fit['edge_error_energy_before'], fit['edge_error_energy_after'])
        soft = fit['soft_profile']
        self.assertGreater(soft['error_energy_before'], soft['error_energy_after'])
        self.assertIs(soft['production_weight_calibration_admitted'], False)


if __name__ == '__main__':
    unittest.main()
