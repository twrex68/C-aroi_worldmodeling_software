from dataclasses import asdict, replace
import math
import unittest

from world_model.contracts import ContractError, GridSpec
from world_model.geometry import AffineRegistration, GeographicGrid, SphericalAEQD, great_circle_m


class GeometryTests(unittest.TestCase):
    def setUp(self):
        self.frame = AffineRegistration("tile", "example-moon", "frame", "geographic_degrees", (3, 5),
                                         "corner", (175.0, 2.0, 0.0, 60.0, 0.0, -3.0))

    def test_non_square_known_centers_corners_and_dateline(self):
        geo = GeographicGrid(self.frame, 2400000.0)
        self.assertEqual(self.frame.xy(0, 0), (176.0, 58.5))
        self.assertEqual(self.frame.xy(0, 0, reference="corner"), (175.0, 60.0))
        self.assertEqual(geo.latlon(2, 4), (52.5, -176.0))
        self.assertEqual(geo.row_col(52.5, -176.0), (2.0, 4.0))
        self.assertEqual(self.frame.xy(3, 5, reference="corner"), (185.0, 51.0))
        equivalent = replace(self.frame, cell_reference="center", transform=(176, 2, 0, 58.5, 0, -3))
        for r, c in ((0, 0), (2, 4), (1.2, 3.5)):
            self.assertEqual(self.frame.xy(r, c), equivalent.xy(r, c))
        self.assertEqual(equivalent.xy(0, 0, reference="corner"), (175, 60))

    def test_rotated_reflected_affine_and_known_vector_orientation(self):
        # Independent hand calculation: X=100-2*(c+.5)+3*(r+.5); Y=200+4*(c+.5)+5*(r+.5).
        f = replace(self.frame, coordinate_system="projected_metres", transform=(100, -2, 3, 200, 4, 5))
        self.assertEqual(f.xy(1, 2), (99.5, 217.5))
        self.assertEqual(f.row_col(99.5, 217.5), (1, 2))
        p, r, c = f.xy(0, 0), f.xy(1, 0), f.xy(0, 1)
        self.assertEqual(tuple(b - a for a, b in zip(p, r)), (3, 5))
        self.assertEqual(tuple(b - a for a, b in zip(p, c)), (-2, 4))
        f.validate_grid(GridSpec(f.grid_id, f.world_id, f.shape, f.coordinate_system, f.registration_asset_id, f.cell_reference))
        with self.assertRaises(ContractError):
            GeographicGrid(f, 2400000)
        for angle in (-145, -60, 30, 170):
            co, si = math.cos(math.radians(angle)), math.sin(math.radians(angle))
            rotated = replace(f, transform=(125.123, 0.37 * co, 0.19 * si, 22.111, -0.37 * si, 0.19 * co))
            for reference, corners in (("center", ((0, 0), (2, 4))), ("corner", ((0, 0), (3, 5)))):
                for r0, c0 in corners:
                    r1, c1 = rotated.row_col(*rotated.xy(r0, c0, reference=reference), reference=reference)
                    self.assertAlmostEqual(r0, r1, places=9)
                    self.assertAlmostEqual(c0, c1, places=9)
            with self.assertRaises(ContractError):
                rotated.row_col(*rotated.xy(-0.001, 0, bounded=False))

    def test_exact_axis_aligned_area_sums_to_sphere_and_polar_cap(self):
        radius = 2400000
        f = replace(self.frame, shape=(6, 12), transform=(-180, 30, 0, 90, 0, -30))
        geo = GeographicGrid(f, radius)
        areas = [geo.cell_area_m2(r, c) for r in range(6) for c in range(12)]
        self.assertAlmostEqual(sum(areas) / (4 * math.pi * radius ** 2), 1, places=14)
        self.assertAlmostEqual(sum(areas[:12]) / (2 * math.pi * radius ** 2 * (1 - math.sin(math.pi / 3))), 1, places=14)
        self.assertLess(areas[0], areas[24])
        with self.assertRaises(ContractError):
            GeographicGrid(replace(self.frame, transform=(175, 1, 0.1, 60, 0, -1)), radius).cell_area_m2(0, 0)

    def test_great_circle_known_arcs_different_radii_and_antipodes(self):
        for radius in (1, 2400000, 8500000):
            for a, b, angle in (((0, 0), (0, 90), math.pi / 2), ((0, 179), (0, -179), math.pi / 90),
                                ((90, 10), (0, 40), math.pi / 2), ((0, 0), (0, 180), math.pi)):
                self.assertAlmostEqual(great_circle_m(*a, *b, radius_m=radius) / radius, angle, places=14)
            self.assertEqual(great_circle_m(20, 30, 20, 30, radius_m=radius), 0)

    def test_polar_aeqd_exact_ring_orientation_and_area_distortion(self):
        radius = 2400000
        for pole, lat, ysign in ((90, 60, -1), (-90, -60, 1)):
            projection = SphericalAEQD("moon", radius, pole, 0, 170)
            rho = radius * math.pi / 6
            x, y = projection.forward(lat, 0)
            self.assertAlmostEqual(x, 0, places=8)
            self.assertAlmostEqual(y, ysign * rho, places=8)
            x, y = projection.forward(lat, 90)
            self.assertAlmostEqual(x, rho, places=8)
            self.assertAlmostEqual(y, 0, places=8)
            lat2, lon2 = projection.inverse(rho, 0)
            self.assertAlmostEqual(lat2, lat, places=12)
            self.assertAlmostEqual(lon2, 90, places=12)
            self.assertAlmostEqual(projection.area_scale_at(rho, 0), 3 / math.pi, places=14)
            self.assertEqual(projection.area_scale_at(0, 0), 1)

    def test_oblique_projection_matches_independent_trigonometric_oracle(self):
        # Spherical trig equations, independent of the engine's orthonormal-vector calculation.
        residuals = []
        for origin in ((0, 0), (43, 170), (-72, -23), (90, 110), (-90, 0)):
            p0, l0 = map(math.radians, origin)
            projection = SphericalAEQD("test", 8500000, *origin, 175)
            for lat, lon in ((0, 15), (20, -179), (-65, 72), (65, 178), (43.0001, 170.0002)):
                p, l = math.radians(lat), math.radians(lon) - l0
                cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l)
                angle = math.acos(max(-1, min(1, cosc)))
                if angle >= math.radians(175) or angle < 1e-5:
                    continue  # near-center tested by analytic distances below; acos oracle loses precision there
                k = 8500000 * angle / math.sin(angle)
                expected = (k * math.cos(p) * math.sin(l),
                            k * (math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l)))
                actual = projection.forward(lat, lon)
                error = math.hypot(*(a - e for a, e in zip(actual, expected)))
                residuals.append(error)
                self.assertLess(error, 1e-6)
                lat2, lon2 = projection.inverse(*actual)
                self.assertAlmostEqual(lat2, lat, places=10)
                self.assertLess(abs((lon2 - lon + 180) % 360 - 180), 1e-9)
        self.assertGreater(len(residuals), 15)
        OBSERVATIONS.append({"case": "spherical_aeqd_independent_trig", "samples": len(residuals),
                             "maximum_coordinate_error_m": max(residuals), "tolerance_m": 1e-6})

    def test_near_center_arc_and_antipodal_domain_refusals(self):
        p = SphericalAEQD("test", 2400000, 0, 0, 170)
        self.assertEqual(p.forward(0, 0), (0, 0))
        self.assertEqual(p.inverse(0, 0), (0, 0))
        x, y = p.forward(0, 1e-8)
        self.assertAlmostEqual(x, 2400000 * math.radians(1e-8), delta=1e-9)
        self.assertEqual(y, 0)
        for lat, lon in ((0, 180), (0, 175)):
            with self.assertRaises(ContractError):
                p.forward(lat, lon)
        with self.assertRaises(ContractError):
            p.inverse(2400000 * math.pi, 0)

    def test_invalid_metadata_outside_grid_and_unimplemented_domains_refused(self):
        for changes in ({"transform": (0, 1, 2, 0, 2, 4)}, {"transform": (0, 0, 0, 0, 0, 0)},
                        {"transform": (0, 1, 0, 0, 0, float("nan"))}, {"shape": (True, 5)},
                        {"cell_reference": []}, {"transform": [0, 1, 0, 0, 0, 1]}):
            with self.subTest(changes=changes), self.assertRaises(ContractError):
                replace(self.frame, **changes)
        for point in ((-1, 0), (0, 5), (3, 0), (True, 0)):
            with self.assertRaises(ContractError):
                self.frame.xy(*point)
        with self.assertRaises(ContractError):
            self.frame.xy(0, 0, bounded="False")
        with self.assertRaises(ContractError):
            GeographicGrid(replace(self.frame, transform=(0, 2, 0, 92, 0, -1)), 1)
        with self.assertRaises(ContractError):
            GeographicGrid(replace(self.frame, transform=(0, 100, 0, 20, 0, -1)), 1)
        for changes in ({"radius_m": True}, {"central_lat_deg": 91}, {"max_angular_distance_deg": 180},
                        {"max_angular_distance_deg": 0}, {"central_lon_deg": float("inf")}):
            with self.assertRaises(ContractError):
                SphericalAEQD(**{**asdict(SphericalAEQD("test", 1, 0, 0, 170)), **changes})

    def test_json_roundtrip_unknown_fields_and_grid_identity(self):
        doc = {"schema": "affine-registration-v1", "_meta": "fixture", **asdict(self.frame)}
        doc["shape"], doc["transform"] = list(doc["shape"]), list(doc["transform"])
        self.assertEqual(AffineRegistration.from_dict(doc), self.frame)
        for change in ({"unknown": 1}, {"schema": "other"}, {"transform": "string"}):
            with self.assertRaises(ContractError):
                AffineRegistration.from_dict({**doc, **change})
        with self.assertRaises(ContractError):
            self.frame.validate_grid(GridSpec("other", "example-moon", (3, 5), "geographic_degrees", "frame", "corner"))

    def test_unrepresentable_area_and_incompatible_world_are_explicit_refusals(self):
        from pathlib import Path
        from world_model.contracts import WorldSpec
        from world_model.safe_io import load_json
        world = WorldSpec.from_dict(load_json(Path(__file__).resolve().parents[1] / "profiles/example_world_v1.json"))
        GeographicGrid(self.frame, world.planet.radius_m).validate_world(world)
        with self.assertRaises(ContractError):
            GeographicGrid(self.frame, 1e308).cell_area_m2(0, 0)
        with self.assertRaises(ContractError):
            GeographicGrid(self.frame, 1).validate_world(world)
        with self.assertRaises(ContractError):
            SphericalAEQD("other", world.planet.radius_m, 90, 0, 170).validate_world(world)
        with self.assertRaises(ContractError):
            GeographicGrid(self.frame, world.planet.radius_m).cell_area_m2(True, 0)


OBSERVATIONS = []
if __name__ == "__main__":
    unittest.main()
