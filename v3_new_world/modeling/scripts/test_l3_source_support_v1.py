"""Fast source-carry contract checks; no continent arrays or solver run."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l3_source_support_v1 as source


class SourceSupportTests(unittest.TestCase):
    def setUp(self):
        self.shape = (3, 4)
        self.ref = np.full(self.shape, 700, np.float32)
        self.cls = np.full(self.shape, 12, np.uint8)
        self.cls[1, 1] = 4
        self.cls[0, 0] = 1
        self.fields = {
            "z_start": self.ref.copy(), "ceiling": np.full(self.shape, 800, np.float32),
            "upl_type": np.zeros(self.shape, np.uint8),
            "lem_extra": np.zeros(self.shape, bool),
            "upl_mean": np.full(self.shape, 750, np.float32),
            "upl_peak": np.full(self.shape, 790, np.float32),
            "lone_target": np.zeros(self.shape, np.float32),
            "canyon_base": np.zeros(self.shape, np.float32),
            "canyon_h": np.zeros(self.shape, np.float32),
        }
        eligible = np.zeros(self.shape, bool)
        eligible[1, 1] = eligible[1, 2] = True
        water = np.zeros(self.shape, bool)
        water[0, 0] = True
        self.pack = {
            "target_base_m": np.full(self.shape, 900, np.float32),
            "baseline_base_m": np.full(self.shape, 700, np.float32),
            "eligible_land": eligible, "selected_water": water,
            "water_surface_m": np.full(self.shape, 650, np.float32),
            "height_cap_m": 1000.0, "land_floor_m": 500.0,
            "binding": {"fixture": "source-carry"},
        }
        self.pack["minimum_land_height_m"] = np.full(self.shape, -np.inf, np.float32)
        self.pack["minimum_land_height_m"][1, 2] = 850

    def test_null_path_and_original_arrays(self):
        out, report = source.rebase_stage_c(self.fields, self.ref, self.cls)
        self.assertIs(out, self.fields)
        self.assertEqual(report, {})

    def test_feature_and_plain_carry_to_driver(self):
        out, report = source.rebase_stage_c(self.fields, self.ref, self.cls, self.pack)
        self.assertEqual(out["z_start"][1, 2], 900)
        self.assertEqual(out["z_start"][1, 1], 900)
        self.assertEqual(out["ceiling"][1, 1], 1000)
        self.assertEqual(out["z_start"][0, 0], 650)
        self.assertEqual(out["z_start"][2, 2], 700)
        np.testing.assert_array_equal(self.fields["z_start"], self.ref)
        window = np.s_[:, :]
        carried = source.reference_from_field(out, window, self.ref)
        self.assertEqual(carried[1, 1], 900)
        compact = dict(out)
        compact.pop("source_reference_m")
        np.testing.assert_array_equal(source.reference_from_field(compact, window, self.ref), carried)
        self.assertEqual(source.feature_shift_from_field(out, window)[1, 1], 200)
        self.assertEqual(source.island_pre_target(np.array([790.]), 0.5, np.array([200.]))[0], 495)
        self.assertEqual(report["plain_cells"], 1)
        self.assertEqual(report["feature_cells"], 1)
        eroded = out["z_start"].copy()
        eroded[1, 2] = 849.5
        restored, floor_report = source.enforce_minimum(eroded, out["source_minimum_land_height_m"])
        self.assertEqual(restored[1, 2], 850)
        self.assertEqual(floor_report["cells_raised"], 1)

    def test_registration_hash_and_floor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            payload = root / "pack.npz"
            np.savez_compressed(payload, **{k: v for k, v in self.pack.items() if isinstance(v, np.ndarray)})
            meta = {
                "schema": "terrain-source-window-pack-v1", "shape": list(self.shape),
                "origin_yx": [0, 0], "payload": {"path": payload.name,
                "sha256": hashlib.sha256(payload.read_bytes()).hexdigest()},
                "binding": self.pack["binding"], "land_floor_m": 500,
                "height_cap_m": 1000,
            }
            manifest = root / "pack.json"
            manifest.write_text(json.dumps(meta), encoding="utf-8")
            loaded = source.load_pack(manifest, self.shape)
            self.assertEqual(loaded["height_cap_m"], 1000)
            self.assertEqual(source.load_pack(manifest, (6, 8))["origin_yx"], (0, 0))
            with self.assertRaises(ValueError):
                source.load_pack(manifest, (6, 8), origin=(1, 1))
            with self.assertRaises(ValueError):
                source.load_pack(manifest, (4, 3))
            payload.write_bytes(payload.read_bytes() + b"changed")
            with self.assertRaises(ValueError):
                source.load_pack(manifest, self.shape)

    def test_sparse_window_carry_and_overlap_rejection(self):
        full_ref = np.tile(self.ref, (2, 2))
        full_cls = np.tile(self.cls, (2, 2))
        full_cls[2:5, 3:7] = self.cls
        full_fields = {key: np.tile(value, (2, 2)) for key, value in self.fields.items()}
        support = dict(self.pack, origin_yx=(2, 3))
        out, report = source.rebase_stage_c(full_fields, full_ref, full_cls, support)
        self.assertEqual(report["origin_yx"], [2, 3])
        self.assertEqual(out["z_start"][3, 5], 900)
        self.assertEqual(out["z_start"][0, 0], 700)
        self.assertEqual(out["source_reference_m"][0, 0], 700)
        compact = dict(out)
        compact.pop("source_reference_m")
        np.testing.assert_array_equal(source.reference_from_field(compact, np.s_[:, :], full_ref), out["source_reference_m"])
        self.assertEqual(full_fields["z_start"][3, 5], 700)
        with self.assertRaisesRegex(ValueError, "Overlapping"):
            source.rebase_stage_c(out, full_ref, full_cls, support)


if __name__ == "__main__":
    unittest.main()
