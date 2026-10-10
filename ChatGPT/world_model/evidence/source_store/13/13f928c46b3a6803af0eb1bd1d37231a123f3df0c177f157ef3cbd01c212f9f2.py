from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile

from world_model.catalog import Catalog, verify_catalog
from world_model.contracts import ArrayHeader, ContractError, FieldSpec, GridSpec, WorldSpec
from world_model.safe_io import array_headers, file_identity, load_json, resolve_asset, write_new_json
from world_model.legacy_identity import resolve_code_identity

EXAMPLES = Path(__file__).resolve().parents[1] / "profiles"


def npy_bytes(shape=(2, 3), dtype="<f4", *, order=False, payload=None):
    """Independent NPY v1 fixture encoder; never import numpy or engine writer."""
    header = repr({"descr": dtype, "fortran_order": order, "shape": shape}).encode("ascii")
    header += b" " * ((64 - (10 + len(header) + 1) % 64) % 64) + b"\n"
    if payload is None:
        count = 1
        for n in shape:
            count *= n
        payload = b"\0" * (count * int(dtype[2:]))
    return b"\x93NUMPY\x01\x00" + struct.pack("<H", len(header)) + header + payload


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="world contract ü ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.profile = load_json(EXAMPLES / "example_world_v1.json")

    def test_two_worlds_preserve_their_own_parameters(self):
        a = WorldSpec.from_dict(load_json(EXAMPLES / "cearoi_v1.json"))
        b = WorldSpec.from_dict(self.profile)
        self.assertNotEqual(a.world_id, b.world_id)
        self.assertNotEqual(a.planet.radius_m, b.planet.radius_m)
        self.assertEqual(b.sea_level_m, 12.0)
        self.assertEqual(a.planet.year_s, 620 * 86400)

    def test_missing_unknown_and_nonfinite_planet_parameters_refused(self):
        for value in (None, True, 0, -1, "Earth", float("nan"), float("inf"), 10**1000):
            with self.subTest(value=type(value).__name__):
                doc = deepcopy(self.profile)
                doc["planet"]["radius_m"] = value
                with self.assertRaises(ContractError):
                    WorldSpec.from_dict(doc)
        for operation in ("missing", "extra", "authority", "schema"):
            doc = deepcopy(self.profile)
            if operation == "missing":
                del doc["planet"]["year_s"]
            elif operation == "extra":
                doc["planet"]["year_days"] = 620
            elif operation == "authority":
                del doc["parameter_authority"]["gravity_m_s2"]
            else:
                doc["schema"] = "future-unknown"
            with self.assertRaises(ContractError):
                WorldSpec.from_dict(doc)

    def test_grid_shapes_and_field_types_are_explicit(self):
        for shape in ((2, 3), (7, 4)):
            grid = GridSpec("tile", "example-moon", shape, "local_cartesian", "registration", "center")
            field = FieldSpec("height", "tile", "bed_elevation", "m", "test", "wet-mask", "<f4")
            field.validate_header({"shape": list(shape), "dtype": "<f4"}, grid)
            with self.assertRaises(ContractError):
                field.validate_header({"shape": list(reversed(shape)), "dtype": "<f4"}, grid)
            with self.assertRaises(ContractError):
                field.validate_header({"shape": list(shape), "dtype": "<f8"}, grid)
            with self.assertRaises(ContractError):
                field.validate_header({"shape": list(shape), "dtype": "<f4"}, replace(grid, grid_id="other"))
        for shape in ((True, 3), (0, 3), (2, 3, 4)):
            with self.assertRaises(ContractError):
                GridSpec("tile", "other", shape, "local_cartesian", "frame", "center")
        with self.assertRaises(ContractError):
            FieldSpec("height", "tile", "bed", "m", "test", "mask", "|O8")

    def test_json_duplicate_keys_nonfinite_and_size_refused(self):
        p = self.root / "bad.json"
        for raw in ('{"x":1,"x":2}', '{"x":NaN}', '{"x":Infinity}', '{"x":1e999}', '{"x":'):
            p.write_text(raw, encoding="utf-8")
            with self.assertRaises(ContractError):
                load_json(p)
        p.write_text('{"x":"123456789"}', encoding="utf-8")
        with self.assertRaises(ContractError):
            load_json(p, max_bytes=8)

    def test_root_resolution_and_relocation(self):
        p = self.root / "folder ü" / "asset.bin"
        p.parent.mkdir()
        p.write_bytes(b"independent data")
        identity = file_identity(resolve_asset(self.root, "folder ü/asset.bin"))
        target = self.root / "new location ø"
        p.parent.rename(target)
        self.assertEqual(identity, file_identity(resolve_asset(self.root, "new location ø/asset.bin")))
        for name in ("../escape", "/absolute", "C:/outside", "C:relative", "a\\b", "asset:stream", "NUL", "asset."):
            with self.subTest(path=name), self.assertRaises(ContractError):
                resolve_asset(self.root, name)

    def test_symlink_escape_refused_when_platform_supports_symlinks(self):
        with tempfile.TemporaryDirectory() as outside:
            other = Path(outside) / "secret.bin"
            other.write_bytes(b"outside")
            try:
                (self.root / "escape.bin").symlink_to(other)
            except OSError:
                self.skipTest("OS does not permit unprivileged symlink creation")
            with self.assertRaises(ContractError):
                resolve_asset(self.root, "escape.bin")

    def test_npy_shapes_limits_truncation_and_object_refusal(self):
        p = self.root / "grid.npy"
        p.write_bytes(npy_bytes())
        header = array_headers(p, max_payload_bytes=100)[0]
        self.assertEqual(header["shape"], [2, 3])
        self.assertEqual(header["payload_bytes"], 24)
        for raw in (npy_bytes()[:-1], npy_bytes() + b"trailing", npy_bytes(dtype="|O8"),
                    npy_bytes(shape=(10**12, 1), payload=b""), npy_bytes(order="False"), b"corrupt"):
            p.write_bytes(raw)
            with self.assertRaises(ContractError):
                array_headers(p, max_payload_bytes=100)
        p.write_bytes(npy_bytes())
        with self.assertRaises(ContractError):
            array_headers(p, max_payload_bytes=23)

    def test_npz_aggregate_and_member_names_refused(self):
        p = self.root / "grid.npz"
        for names, limit in ((["a.npy", "b.npy"], 40), (["../a.npy"], 100), (["a.txt"], 100)):
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as archive:
                for name in names:
                    archive.writestr(name, npy_bytes())
            with self.assertRaises(ContractError):
                array_headers(p, max_payload_bytes=limit)
        with zipfile.ZipFile(p, "w") as archive:
            archive.writestr("height.npy", npy_bytes())
        self.assertEqual(array_headers(p, max_payload_bytes=100)[0]["member"], "height")

    def test_corrupt_npz_is_structured_refusal(self):
        p = self.root / "corrupt.npz"
        p.write_bytes(b"not a zip archive")
        with self.assertRaises(ContractError):
            array_headers(p, max_payload_bytes=100)

    def test_legacy_resolution_requires_exact_preserved_and_current_code(self):
        (self.root / "current.py").write_bytes(b"pointer = 'new'\n")
        (self.root / "preserved.py").write_bytes(b"pointer = 'old'\n")
        write_new_json(self.root / "errata.json", {"errata": [{"id": "E-test"}]})
        original_hash = file_identity(self.root / "preserved.py")["sha256"]
        entry = {"name": "loader", "path": "current.py", "sha256": original_hash}
        resolution = {"original_path": "current.py", "frozen_sha256": original_hash,
                      "preserved_path": "preserved.py", "current_sha256": file_identity(self.root / "current.py")["sha256"],
                      "authority_path": "errata.json", "authority_id": "E-test"}
        result = resolve_code_identity(entry, resolution, self.root)
        self.assertEqual(result["entry_name"], "loader")
        for key, value in (("frozen_sha256", "0" * 64), ("current_sha256", "0" * 64),
                           ("authority_id", "missing"), ("original_path", "other.py")):
            with self.subTest(key=key), self.assertRaises(ContractError):
                resolve_code_identity(entry, {**resolution, key: value}, self.root)
        (self.root / "preserved.py").write_bytes(b"changed original")
        with self.assertRaises(ContractError):
            resolve_code_identity(entry, resolution, self.root)

    def test_catalog_verification_requires_positive_payload_budget(self):
        catalog = Catalog.from_dict(self._catalog_doc())
        for limit in (None, True, 0, -1):
            with self.assertRaises(ContractError):
                verify_catalog(catalog, self.root, max_payload_bytes=limit)

    def _catalog_doc(self):
        write_new_json(self.root / "world.json", self.profile)
        (self.root / "field.bin").write_bytes(b"test field")
        assets = []
        for name, status in (("world", "validated"), ("field", "candidate")):
            path = "world.json" if name == "world" else "field.bin"
            assets.append({"asset_id": name, "path": path, "role": name, "status": status,
                           **file_identity(self.root / path), "authority": ["synthetic test"], "array_headers": []})
        return {"schema": "baseline-catalog-v1", "_meta": "synthetic only", "catalog_id": "test",
                "world_id": "example-moon", "world_profile_asset_id": "world", "assets": assets,
                "bundles": [{"bundle_id": "terrain", "state": "candidate_baseline", "authority": ["test"],
                             "selected": {"height": "field"}, "dependencies": ["world"]}],
                "limitations": ["no production acceptance"]}

    def test_verification_does_not_approve_candidates_and_detects_mutation(self):
        catalog = Catalog.from_dict(self._catalog_doc())
        self.assertTrue(verify_catalog(catalog, self.root, max_payload_bytes=100)["verified"])
        self.assertFalse(verify_catalog(catalog, self.root, max_payload_bytes=100)["production_ready"])
        with self.assertRaises(ContractError):
            catalog.selected_asset("terrain", "height", require_adopted=True)
        with self.assertRaises(ContractError):
            catalog.selected_asset("other", "height")
        with self.assertRaises(ContractError):
            catalog.selected_asset("terrain", "rain")
        (self.root / "field.bin").write_bytes(b"replaced field")
        result = verify_catalog(catalog, self.root, max_payload_bytes=100)
        self.assertFalse(result["verified"])
        self.assertEqual(result["errors"][0]["asset_id"], "field")

    def test_bad_catalog_structure_and_promotion_refused(self):
        original = self._catalog_doc()
        changes = [lambda d: d["assets"].append(deepcopy(d["assets"][0])),
                   lambda d: d["bundles"][0]["selected"].update(height="missing"),
                   lambda d: d["bundles"][0].update(state="adopted_reference"),
                   lambda d: d["assets"][1].update(status="withdrawn"),
                   lambda d: d["assets"][1].update(status=[]),
                   lambda d: d["bundles"][0].update(dependencies=[{}]),
                   lambda d: d.update(schema="future"),
                   lambda d: d.update(world_profile_asset_id="missing")]
        for change in changes:
            doc = deepcopy(original)
            change(doc)
            with self.assertRaises(ContractError):
                Catalog.from_dict(doc)

    def test_world_mismatch_refused(self):
        doc = self._catalog_doc()
        doc["world_id"] = "another-world"
        result = verify_catalog(Catalog.from_dict(doc), self.root, max_payload_bytes=100)
        self.assertFalse(result["verified"])
        self.assertIn("world identity mismatch", result["errors"][0]["reason"])

    def test_evidence_cannot_overwrite_existing_file(self):
        p = self.root / "evidence.json"
        write_new_json(p, {"first": 1})
        with self.assertRaises(FileExistsError):
            write_new_json(p, {"second": 2})
        self.assertEqual(load_json(p), {"first": 1})

    def test_nonexistent_or_unsupported_numeric_dtypes_refused_consistently(self):
        for dtype in ("<f1", "|b4", "<c8", "|O8", "<i16"):
            with self.subTest(dtype=dtype):
                with self.assertRaises(ContractError):
                    FieldSpec("height", "tile", "bed", "m", "datum", "mask", dtype)
                with self.assertRaises(ContractError):
                    ArrayHeader(None, (2, 3), dtype, False, 24)
                p = self.root / "unsupported.npy"
                p.write_bytes(npy_bytes(dtype=dtype))
                with self.assertRaises(ContractError):
                    array_headers(p, max_payload_bytes=1000)


if __name__ == "__main__":
    unittest.main()
