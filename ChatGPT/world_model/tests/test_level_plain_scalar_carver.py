"""Seven scalar references enter the registered level-plain constructor and its referee."""
from copy import deepcopy
import json
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from world_model.contracts import ContractError
from world_model.district_carver import (LEVEL_PLAIN_FORM, LEVEL_PLAIN_PROFILE, NETWORK_FORM_CODE_PATHS,
                                         execute, registered_level_targets)
from world_model.safe_io import file_identity, load_json
from world_model.tests.test_metric_carver import frame
from world_model.tests.test_network_first_producer import level_component
from world_model.tests.test_witness_construction import raw_oracle


ROOT = Path(__file__).resolve().parents[3]


class RegisteredLevelPlainTests(unittest.TestCase):
    def test_confidence_weights_apply_to_typical_values_only(self):
        registered = load_json(ROOT / LEVEL_PLAIN_PROFILE)
        targets, source = registered_level_targets(registered)
        self.assertAlmostEqual(targets['relief_1km_mw_m'], 1.476032929853956, places=12)
        self.assertEqual(source['comparison_ranges']['relief_1km_mw_m'],
                         [0.8165436553955079, 2.366270294189448])
        self.assertEqual(sorted(source['site_weights'].values()), [0.5] * 3 + [1.0] * 4)
        changed = deepcopy(registered)
        changed['examples']['eu_alfold']['weight'] = 1.0
        with self.assertRaises(ContractError):
            registered_level_targets(changed)

    def test_level_component_publishes_weighted_measurements_and_rejects_other_inputs(self):
        registered = load_json(ROOT / LEVEL_PLAIN_PROFILE)
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for rel in [*NETWORK_FORM_CODE_PATHS, LEVEL_PLAIN_PROFILE,
                        *(item['path'] for item in registered['lineage'].values())]:
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(ROOT / rel, target)
            def identity(rel):
                return dict(path=rel, sha256=file_identity(root / rel)['sha256'])

            z, authored, context, outlets = level_component()
            np.savez(root / 'terrain.npz', height_m=z, authored_fixed=authored, context_fixed=context, outlets=outlets)
            request = dict(
                schema='district-carver-component-v3', generation_id='registered-level-plain', world_id='fixture',
                inputs=dict(terrain=identity('terrain.npz'), level_plain=identity(LEVEL_PLAIN_PROFILE)),
                code={rel: identity(rel)['sha256'] for rel in NETWORK_FORM_CODE_PATHS}, spacing_m=50.,
                height_datum='fixture', control_role='manufactured_component_fixture', seed=9,
                context_taper_m=250., required_connections=[], metric_frame=frame(z.shape),
                connectivity=dict(method='network_first_form', form=LEVEL_PLAIN_FORM, raise_relief_factor=2.,
                                  max_lower_m=1.55 * registered['typical_values']['relief_1km_mw_m']))
            path = root / 'request.json'
            path.write_text(json.dumps(request), encoding='utf-8')
            result = execute(path, root, root / 'out')
            self.assertEqual(result['generation']['targets'], registered['typical_values'])
            self.assertEqual(result['mixture']['comparison_ranges'], registered['referee_ranges'])
            self.assertFalse(result['source_array_inputs_to_generator'])
            self.assertFalse(result['mixture']['source_geometry_consumed'])
            self.assertEqual(result, execute(path, root, root / 'out', resume=True))
            journal = root / 'out/journal'
            commit = load_json(journal / 'commit-000001.json')
            with np.load(journal / commit['blob']['path'], allow_pickle=False) as fields:
                np.testing.assert_array_equal(fields['height_m'][authored | context], z[authored | context])
                self.assertEqual(raw_oracle(fields['height_m'], outlets), z.size)

            rolling = dict(request, connectivity=dict(request['connectivity'], form='plains_feathered_graded_v1'))
            mixed = dict(request, inputs=dict(request['inputs'], measurements=identity(LEVEL_PLAIN_PROFILE)))
            for wrong in (rolling, mixed):
                path.write_text(json.dumps(wrong), encoding='utf-8')
                with self.assertRaises(ContractError):
                    execute(path, root, root / 'unpublished')

            path.write_text(json.dumps(request), encoding='utf-8')
            (root / registered['lineage']['surface_measurements']['path']).write_bytes(b'{}')
            with self.assertRaisesRegex(ContractError, 'Changed level-plain reference dependency'):
                execute(path, root, root / 'unpublished')
            self.assertFalse((root / 'unpublished').exists())
