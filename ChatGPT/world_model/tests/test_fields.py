from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
import unittest

from world_model.contracts import ArrayHeader, ContractError, GridSpec, WorldSpec
from world_model.fields import AxisSpec, CellIndexSpec, PhaseAxis, TemporalSpec, TensorFieldSpec
from world_model.safe_io import load_json


class FieldTests(unittest.TestCase):
    def setUp(self):
        self.grid = GridSpec("tile", "example-moon", (3, 5), "geographic_degrees", "frame", "corner")
        self.phase = PhaseAxis("season", "example-moon", 100.0, (0.0, 10.0, 40.0, 100.0), "test epoch", "synthetic")
        self.field = TensorFieldSpec("q", "example-moon", "tile", "discharge", "m3/s", None, "land", "<f4", False,
                                     "indexed_grid", (AxisSpec("river", "entity", 2), AxisSpec("season", "phase", 3)),
                                     TemporalSpec("interval_mean", "season"), "river-cells")
        self.index = CellIndexSpec("river-cells", "tile", 2, "<i8", "C")

    def test_unequal_phase_mean_and_total_have_independent_expected_values(self):
        # Durations 10,30,60: total=36; time-weighted mean=4.2, not 12.
        self.assertEqual(self.phase.aggregate([30, 2, 4], meaning="interval_total"), 36)
        self.assertAlmostEqual(self.phase.aggregate([30, 2, 1], meaning="interval_mean"), 4.2)
        for meaning in ("interval_end", "cycle_mean", [], None):
            with self.subTest(meaning=meaning), self.assertRaises(ContractError):
                self.phase.aggregate([1, 2, 3], meaning=meaning)
        for values in ([1, 2], [1, True, 3], [1, float("nan"), 3], [1e308] * 3):
            with self.subTest(values=values), self.assertRaises(ContractError):
                self.phase.aggregate(values, meaning="interval_total")

    def test_two_worlds_use_different_years_and_phase_counts(self):
        root = Path(__file__).resolve().parents[1] / "profiles"
        worlds = [WorldSpec.from_dict(load_json(root / n)) for n in ("cearoi_v1.json", "example_world_v1.json")]
        for w, count in zip(worlds, (16, 3)):
            axis = PhaseAxis("season", w.world_id, w.planet.year_s,
                             tuple(w.planet.year_s * k / count for k in range(count + 1)), "perihelion", "test")
            axis.validate_world(w)
            self.assertEqual(axis.count, count)
            with self.assertRaises(ContractError):
                axis.validate_world(worlds[1] if w == worlds[0] else worlds[0])
            with self.assertRaises(ContractError):
                replace(axis, period_s=w.planet.year_s + 1, edges_s=(0, w.planet.year_s + 1)).validate_world(w)

    def test_bad_edges_and_schema_keys_refused(self):
        for edges in ((), (0,), (1, 100), (0, 50, 50, 100), (0, 110, 100), (0, 99), (False, 100), [0, 100]):
            with self.subTest(edges=edges), self.assertRaises(ContractError):
                replace(self.phase, edges_s=edges)
        doc = {"schema": "seasonal-axis-v1", "_meta": "test", **asdict(self.phase)}
        doc["edges_s"] = list(doc["edges_s"])
        self.assertEqual(PhaseAxis.from_dict(doc), self.phase)
        for changes in ({"period_s": True}, {"year_days": 620}, {"schema": "unknown"}, {"edges_s": "0,100"}):
            with self.assertRaises(ContractError):
                PhaseAxis.from_dict({**doc, **changes})

    def test_sparse_phase_order_is_coupled_to_index_and_exact_headers(self):
        self.field.validate_bindings(self.grid, phase=self.phase, index=self.index)
        self.field.validate_header(ArrayHeader("q", (2, 3), "<f4", False, 24))
        self.index.validate_header(ArrayHeader("idx", (2,), "<i8", False, 16))
        self.index.validate_values([0, 14], self.grid, max_values=2)
        for header in (ArrayHeader("q", (3, 2), "<f4", False, 24), ArrayHeader("q", (2, 3), "<f4", True, 24),
                       ArrayHeader("q", (2, 3), "<f8", False, 48)):
            with self.assertRaises(ContractError):
                self.field.validate_header(header)
        for index in (None, replace(self.index, count=3), replace(self.index, grid_id="other"),
                      replace(self.index, index_asset_id="other")):
            with self.assertRaises(ContractError):
                self.field.validate_bindings(self.grid, phase=self.phase, index=index)

    def test_flattened_non_square_indices_empty_rivers_duplicates_and_budget(self):
        for values, budget in (([0, 15], 2), ([1, 1], 2), ([-1, 4], 2), ([True, 4], 2), ([0, 14], 1), ([0], 2)):
            with self.subTest(values=values), self.assertRaises(ContractError):
                self.index.validate_values(values, self.grid, max_values=budget)
        empty = replace(self.index, count=0)
        empty.validate_values([], self.grid, max_values=1)
        field = replace(self.field, axes=(AxisSpec("river", "entity", 0), AxisSpec("season", "phase", 3)))
        field.validate_bindings(self.grid, phase=self.phase, index=empty)
        field.validate_header(ArrayHeader("q", (0, 3), "<f4", False, 0))
        with self.assertRaises(ContractError):
            replace(self.index, dtype="<i4").validate_values([0, 2 ** 31],
                replace(self.grid, shape=(2, 2 ** 31)), max_values=2)

    def test_dense_annual_and_latitude_forcing_are_distinct_layouts(self):
        annual = replace(self.field, field_id="annual", quantity="runoff_depth", units="mm", layout="grid",
                         axes=(AxisSpec("row", "row", 3), AxisSpec("col", "column", 5)),
                         temporal=TemporalSpec("cycle_total", "season"), index_asset_id=None)
        annual.validate_bindings(self.grid, phase=self.phase)
        annual.validate_header(ArrayHeader("annual", (3, 5), "<f4", False, 60))
        ra = replace(annual, field_id="radiation", quantity="toa_flux", units="W/m2", layout="axis_only",
                     axes=(AxisSpec("phase", "phase", 3), AxisSpec("latitude", "row", 3)),
                     temporal=TemporalSpec("interval_mean", "season"), validity_asset_id=None)
        ra.validate_bindings(self.grid, phase=self.phase)
        for grid in (replace(self.grid, shape=(5, 3)), replace(self.grid, world_id="other"),
                     replace(self.grid, grid_id="other")):
            with self.assertRaises(ContractError):
                annual.validate_bindings(grid, phase=self.phase)

    def test_state_flux_and_unbound_phase_refusals(self):
        state = replace(self.field, quantity="snow_storage", units="mm", temporal=TemporalSpec("interval_end", "season"))
        state.validate_bindings(self.grid, phase=self.phase, index=self.index)
        for temporal in (TemporalSpec("static", None), TemporalSpec("cycle_mean", "season")):
            with self.assertRaises(ContractError):
                replace(self.field, temporal=temporal)
        for phase in (None, replace(self.phase, axis_id="other"), replace(self.phase, edges_s=(0, 100)),
                      replace(self.phase, world_id="other")):
            with self.assertRaises(ContractError):
                self.field.validate_bindings(self.grid, phase=phase, index=self.index)

    def test_tensor_json_and_malformed_types_refuse_at_boundary(self):
        doc = {"schema": "tensor-field-v1", "_meta": "test", **asdict(self.field)}
        doc["axes"] = list(doc["axes"])
        self.assertEqual(TensorFieldSpec.from_dict(doc), self.field)
        variants = [{"schema": "unknown"}, {"extra": 1}, {"fortran_order": "False"},
                    {"axes": []}, {"axes": "axes"}, {"dtype": "|O8"}, {"layout": []}]
        for change in variants:
            with self.subTest(change=change), self.assertRaises(ContractError):
                TensorFieldSpec.from_dict({**deepcopy(doc), **change})
        for change in ({"role": []}, {"size": True}, {"role": "component"}, {"name": ""}):
            with self.assertRaises(ContractError):
                AxisSpec.from_dict({"name": "row", "role": "row", "size": 3, **change})
        with self.assertRaises(ContractError):
            replace(self.field, axes=(self.field.axes[0], self.field.axes[0]))
        for changes in ({"dtype": []}, {"count": True}, {"flattening": "F"}):
            with self.assertRaises(ContractError):
                replace(self.index, **changes)


if __name__ == "__main__":
    unittest.main()
