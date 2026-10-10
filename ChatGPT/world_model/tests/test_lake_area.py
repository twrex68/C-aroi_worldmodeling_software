from dataclasses import replace
from decimal import Decimal, localcontext
import unittest

from world_model.contracts import ContractError
from world_model.lake_area import TerminalBand, terminal_wet_area
from world_model.water_budget import WaterTerm, assess_budget

OBSERVATIONS = []


def solve(bands, **changes):
    kw = dict(world_id="fixture", lake_id="terminal", period_id="year", period_s=1000,
              upstream_m3=80, source_m3=0, forcing_provenance="analytical fixture; depths over this period",
              source_provenance="explicit zero external source", max_bands=16,
              absolute_tolerance_m3=1e-10, relative_tolerance=1e-12)
    kw.update(changes)
    return terminal_wet_area(bands, **kw)


def band(**changes):
    kw = dict(band_id="floor", floor_elevation_m=5, area_m2=10, precipitation_m=10,
              evaporation_m=30, seepage_m=0, dry_runoff_m=2)
    kw.update(changes)
    return TerminalBand(**kw)


class LakeAreaTests(unittest.TestCase):
    def test_exact_audit_counterexample_and_separate_fluxes(self):
        result = solve((band(),))
        with localcontext() as ctx:
            ctx.prec = 60
            expected = Decimal(100) / Decimal(22)
            self.assertLess(abs(Decimal.from_float(result["wet_area_m2"]) - expected), Decimal("1e-14"))
        self.assertEqual(result["status"], "PARTIAL_TERMINAL")
        self.assertTrue(result["passed"])
        v = result["volumes_m3"]
        self.assertAlmostEqual(v["precipitation"], 10 * 100 / 22)
        self.assertAlmostEqual(v["dry-runoff"], 2 * (10 - 100 / 22))
        self.assertAlmostEqual(v["evaporation"], 30 * 100 / 22)
        self.assertNotAlmostEqual(result["wet_area_m2"], 9)
        OBSERVATIONS.append({"case": "terminal_audit_counterexample", "oracle": "exact 100/22, independent full wet/dry equation", "result": result})

    def test_heterogeneous_bands_and_equal_height_permutation(self):
        bands = (band(band_id="a", area_m2=3, precipitation_m=2, evaporation_m=5, dry_runoff_m=1),
                 band(band_id="b", area_m2=7, precipitation_m=1, evaporation_m=10, dry_runoff_m=2))
        # Baseline dry input = 17; upstream 27 -> target 44; wet demand = 12+77.
        result = solve(bands, upstream_m3=27)
        self.assertAlmostEqual(result["bands"][0]["wet_fraction"], 44/89)
        self.assertAlmostEqual(result["bands"][1]["wet_fraction"], 44/89)
        other = solve(tuple(reversed(bands)), upstream_m3=27)
        self.assertAlmostEqual(other["wet_area_m2"], result["wet_area_m2"])
        self.assertEqual(other["volumes_m3"], result["volumes_m3"])
        self.assertTrue(result["passed"])

    def test_ordered_partial_band_seepage_and_numeric_source(self):
        bands = (band(band_id="a", area_m2=2, precipitation_m=1, evaporation_m=4, seepage_m=1, dry_runoff_m=1),
                 band(band_id="b", floor_elevation_m=10, area_m2=3, precipitation_m=2, evaporation_m=10, seepage_m=2, dry_runoff_m=0))
        # target=2+8+5=15, lower demand=10, upper demand=30 -> second wet fraction=1/6.
        r = solve(bands, upstream_m3=8, source_m3=5, source_provenance="explicit synthetic spring")
        self.assertEqual(r["bands"][0]["wet_fraction"], 1)
        self.assertAlmostEqual(r["bands"][1]["wet_fraction"], 1/6)
        self.assertAlmostEqual(r["wet_area_m2"], 2.5)
        self.assertEqual(r["volumes_m3"]["source"], 5)
        self.assertAlmostEqual(r["volumes_m3"]["seepage"], 3)
        self.assertTrue(r["budget"]["independent_closure_verified"])

    def test_dry_full_and_spill_required_are_distinct(self):
        dry = solve((band(dry_runoff_m=0),), upstream_m3=0)
        self.assertEqual(dry["status"], "DRY_TERMINAL")
        self.assertEqual(dry["wet_area_m2"], 0)
        self.assertTrue(dry["passed"])
        full = solve((band(),), upstream_m3=200)
        self.assertEqual(full["status"], "FULL_AT_BALANCE")
        self.assertTrue(full["passed"])
        spill = solve((band(),), upstream_m3=230)
        self.assertEqual(spill["status"], "SPILL_REQUIRED")
        self.assertEqual(spill["required_spill_m3"], 30)
        self.assertEqual(spill["volumes_m3"]["outlet"], 0)
        self.assertEqual(spill["budget"]["residual_m3"], 30)
        self.assertFalse(spill["passed"])

    def test_zero_demand_and_nonmonotone_demand_refusal(self):
        zero = band(precipitation_m=30, dry_runoff_m=0)
        self.assertEqual(solve((zero,), upstream_m3=0)["wet_area_m2"], 0)
        self.assertFalse(solve((zero,), upstream_m3=1)["passed"])
        with self.assertRaises(ContractError):
            band(precipitation_m=100)

    def test_budget_perturbation_is_not_absorbed_in_evaporation(self):
        r = solve((band(),))
        terms = tuple(WaterTerm(**t) for t in r["terms"])
        changed = tuple(replace(t, volume_m3=t.volume_m3+1) if t.term_id == "evaporation" else t for t in terms)
        qa = assess_budget(changed, scope_id="terminal", period_id="year", required_terms={t.term_id:t.role for t in terms}, absolute_tolerance_m3=1e-10, relative_tolerance=1e-12)
        self.assertFalse(qa["passed"])
        self.assertAlmostEqual(qa["residual_m3"], -1)

    def test_invalid_shapes_ids_order_limits_and_numbers_refused(self):
        for bands in ([band()], (), (band(), band()), (band(floor_elevation_m=10), band(band_id="b"))):
            with self.assertRaises(ContractError):
                solve(bands)
        for changes in ({"upstream_m3":-1}, {"source_m3":True}, {"period_s":0}, {"max_bands":True},
                        {"max_bands":4097}, {"forcing_provenance":""}, {"relative_tolerance":1}):
            with self.assertRaises(ContractError):
                solve((band(),), **changes)
        for changes in ({"area_m2":0}, {"evaporation_m":float("nan")}, {"seepage_m":-1}):
            with self.assertRaises(ContractError):
                band(**changes)

    def test_overflow_refused(self):
        with self.assertRaises(ContractError):
            solve((band(area_m2=1e308),))
