"""Manufactured terrain and archive refusal fixtures. No world rasters are loaded."""
import json
import io
import math
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

import numpy as np
from cearoi_metric_v1 import RADIUS_KM

from world_model.ruling_tests import (
    FrontContact, RangeSection, TileEvidence, WaterBody, cross_range_profile, range_front,
    verify_tile, water_level,
)
from world_model.tools import check_attempt26_rulings


RANGE = {"kind": "range_front", "front_bearing_deg": {"LP-R04": 270, "LP-R05": 270}}


def fixture(values=(0, 6, 12, 10, 8), section=RangeSection(0, 0, 2, 4)):
    heights = np.array([values], dtype=float)
    return TileEvidence(heights, dict(H=1, W=len(values), lat_n=0.5, lon_w=0, dlat_deg=1, dlon_deg=1),
                        sections={"LP-R05": [section]})


class Registration:
    def inverse(self, lat, lon):
        return -np.asarray(lat), np.asarray(lon) - 0.5


class FixtureRegistry:
    def __init__(self):
        binding = dict(obligation_id="OBL-R89-1", ruling_test=RANGE,
                       locator=dict(type="npz_label", key="range_id", path="fixture", values=[4, 5]))
        self.rows = [binding, dict(obligation_id="untested")]
        self.labels = np.full((1, 5), 5)

    def check(self, spec):
        return dict(hits=[dict(obligation_id=r["obligation_id"]) for r in self.rows],
                    untested_ids=["unlocated"])

    def load(self, path):
        return dict(range_id=self.labels)


class TestRangeFront(unittest.TestCase):
    def test_route_interior_of_unknown_extent_cannot_clear_a_tile(self):
        reg = FixtureRegistry()
        overlap = dict(hits=[], untested_ids=[], unresolved_route_corridors=["OBL-R127-1-P1"])
        with patch.object(reg, "check", return_value=overlap):
            result = verify_tile(reg, "lp", [0, 0, 1, 5], fixture(), registration=Registration())
        self.assertEqual(result["status"], "untested")
        self.assertFalse(result["passed"])
        self.assertEqual(result["results"][0]["obligation_id"], "OBL-R127-1-P1")

    def test_opposite_polarities_and_metric(self):
        tile = fixture()
        section = tile.sections["LP-R05"][0]
        result = cross_range_profile(tile, section, 270)
        self.assertEqual(result["status"], "pass")
        self.assertAlmostEqual(result["west_run_m"], 2 * math.radians(1) * RADIUS_KM * 1000)
        self.assertAlmostEqual(result["west_grade"] * result["west_run_m"], 12)
        self.assertAlmostEqual(result["east_grade"] * result["east_run_m"], 4)
        reversed_tile = fixture((8, 10, 12, 6, 0))
        self.assertEqual(cross_range_profile(reversed_tile, section, 270)["status"], "fail")
        self.assertEqual(cross_range_profile(reversed_tile, section, 90)["status"], "pass")

    def test_unequal_runs_are_compared_as_grade(self):
        tile = fixture((4, 12, 9, 6, 3), RangeSection(0, 0, 1, 4))
        r = range_front(tile, "LP-R05", 270)
        self.assertEqual(r["status"], "pass")
        profile = r["physical_asymmetry"]["profiles"][0]
        self.assertAlmostEqual(profile["west_grade"] / profile["east_grade"], 8 / 3)

    def test_no_direction_and_incomplete_support(self):
        for values in [(0, 1, 2, 1, 0), (1, 1, 1, 1, 1)]:
            result = range_front(fixture(values), "LP-R05", 270)
            self.assertEqual(result["status"], "fail")
            self.assertIsNone(result["physical_asymmetry"]["profiles"][0]["observed_bearing_deg"])
        for section in (RangeSection(0, -1, 2, 4), RangeSection(0, 0, 2, 5), RangeSection(1, 0, 2, 4)):
            self.assertEqual(range_front(fixture(section=section), "LP-R05", 270)["status"], "untested")
        tile = fixture()
        tile.height_m[0, 1] = np.nan
        self.assertEqual(range_front(tile, "LP-R05", 270)["status"], "untested")
        self.assertEqual(range_front(fixture(), "LP-R05", 296)["status"], "untested")

    def test_operator_independently_fails_unmeasured_or_passing_shape(self):
        east_contact = FrontContact(np.array([[8, 8, 8, 24, 24]]), 8, 24, 2, 1)
        tile = fixture()
        tile.contacts["LP-R05"] = east_contact
        self.assertEqual(range_front(tile, "LP-R05", 270)["status"], "fail")
        tile.sections.clear()
        result = range_front(tile, "LP-R05", 270)
        self.assertEqual(result["status"], "fail")
        self.assertEqual(result["physical_asymmetry"]["status"], "untested")
        self.assertEqual(result["front_placement"]["observed_bearing_deg"], 90)
        tile.contacts["LP-R05"] = FrontContact(np.array([[24, 24, 8, 8, 8]]), 8, 24, 2, 1)
        result = range_front(tile, "LP-R05", 270)
        self.assertEqual(result["front_placement"]["status"], "pass")
        self.assertEqual(result["status"], "untested")
        tile.contacts["LP-R05"] = FrontContact(np.array([[24, 8, 8, 8, 24]]), 8, 24, 2, 1)
        self.assertEqual(range_front(tile, "LP-R05", 270)["front_placement"]["status"], "untested")

    def test_runner_selects_overlapping_range_and_lists_gaps(self):
        reg, tile = FixtureRegistry(), fixture()
        tile.height_m = np.flip(tile.height_m, axis=1)
        result = verify_tile(reg, "lp", [0, 0, 1, 5], tile, registration=Registration())
        self.assertEqual(result["status"], "fail")
        self.assertFalse(result["passed"])
        ruling, unbound, unlocated = result["results"]
        self.assertEqual([r["range_id"] for r in ruling["ranges"]], ["LP-R05"])
        self.assertEqual(ruling["status"], "fail")
        self.assertEqual([unbound["status"], unlocated["status"]], ["untested", "untested"])
        reg.labels[0, 0] = 4
        result = verify_tile(reg, "lp", [0, 0, 1, 5], tile, registration=Registration())
        self.assertEqual(result["results"][0]["status"], "untested")
        with self.assertRaisesRegex(ValueError, "footprint"):
            verify_tile(reg, "lp", [0, 1, 1, 6], tile, registration=Registration())

    def test_archived_parent_decodes_only_interior_front_columns(self):
        with tempfile.TemporaryDirectory() as td:
            chart = Path(td) / "chart.npz"
            data = np.arange(5 * 9, dtype=np.float64).reshape(5, 9)
            np.savez_compressed(chart, parent_halo_m=data)
            front = data[1:4, 1:4].copy()
            front[0, 0] -= 1
            front[-1, -1] += 1
            expected_bytes = [row.tobytes() for row in data[1:4, 1:4]]
            with patch.object(check_attempt26_rulings.np, "frombuffer", wraps=np.frombuffer) as decode:
                changed = check_attempt26_rulings.count_front_edits(chart, (3, 7), front)
            self.assertEqual(changed, 2)
            self.assertEqual([c.args[0] for c in decode.call_args_list], expected_bytes)
            with self.assertRaises(ValueError):
                check_attempt26_rulings.count_front_edits(chart, (3, 6), front)
            raw = io.BytesIO()
            np.save(raw, data)
            with ZipFile(chart, "w") as archive:
                archive.writestr("parent_halo_m.npy", raw.getvalue()[:-1])
            with self.assertRaisesRegex(ValueError, "payload"):
                check_attempt26_rulings.count_front_edits(chart, (3, 7), front)

    def test_archive_command_refuses_unverified_input_and_preserves_record(self):
        with tempfile.TemporaryDirectory() as td, patch.dict("os.environ", {"CEAROI_OBLIGATIONS_RECORD": ""}):
            out = Path(td) / "check.json"
            args = ["--root", td, "--out", str(out)]
            self.assertEqual(check_attempt26_rulings.main(args), 2)
            refusal = json.loads(out.read_text(encoding="utf8"))
            self.assertEqual(refusal["status"], "untested")
            self.assertFalse(refusal["passed"])
            self.assertIn("gate", refusal["reason"])
            with self.assertRaises(FileExistsError):
                check_attempt26_rulings.main(args)


class TestWaterLevel(unittest.TestCase):
    def setUp(self):
        self.tile = fixture()
        self.mask = np.array([[True, True, False, True, False]])
        self.tile.water_bodies["A"] = WaterBody(self.mask, complete_body=True)
        self.tile.water_surface_m = np.array([[103., 103., np.nan, 103., np.nan]])
        self.binding = dict(kind="water_level", body_id="A", level_m=100)

    def test_level_allowance_and_uniformity(self):
        r = water_level(self.tile, self.binding)
        self.assertEqual((r["status"], r["cells"]), ("pass", 3))
        self.tile.water_surface_m[self.mask] = 104
        self.assertEqual(water_level(self.tile, self.binding)["status"], "fail")
        self.tile.water_surface_m[self.mask] = [99, 100, 101]
        self.assertEqual(water_level(self.tile, self.binding)["status"], "fail")
        self.tile.water_surface_m[self.mask] = -103
        self.assertEqual(water_level(self.tile, dict(self.binding, level_m=-100))["status"], "pass")

    def test_incomplete_water_and_bed_are_never_certificates(self):
        self.tile.water_surface_m[0, 1] = np.nan
        self.assertEqual(water_level(self.tile, self.binding)["status"], "untested")
        self.tile.water_surface_m = self.tile.height_m.copy()
        self.tile.water_bodies["A"] = WaterBody(self.mask, complete_body=False)
        self.assertEqual(water_level(self.tile, self.binding)["status"], "untested")
        self.tile.water_bodies["A"] = WaterBody(self.mask, complete_body=True)
        self.tile.water_surface_m = None
        self.assertEqual(water_level(self.tile, self.binding)["status"], "untested")

    def test_runner_checks_complete_body_registration(self):
        reg = FixtureRegistry()
        reg.rows = [dict(obligation_id="water", ruling_test=self.binding, locator={"type": "fixture"})]
        native = np.zeros((1, 6), dtype=bool)
        native[:, :5] = self.mask
        reg.locator_mask = lambda locator: native

        def result():
            report = verify_tile(reg, "lp", [0, 0, 1, 5], self.tile, registration=Registration())
            return report["results"][0]["status"]

        self.assertEqual(result(), "pass")
        native[0, 5] = True
        self.assertEqual(result(), "untested")
        native[0, 5] = False
        native[0, 2] = True
        self.assertEqual(result(), "untested")
