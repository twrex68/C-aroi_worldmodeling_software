from pathlib import Path
import tempfile
import unittest

from world_model.contracts import ContractError
from world_model.provenance import snapshot_config, snapshot_source
from world_model.safe_io import file_identity


class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="source evidence fixture ")
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def test_source_changes_preserve_both_exact_versions(self):
        p = self.root / "source.py"
        p.write_bytes(b"parameter = 1\n")
        first = snapshot_source(p, self.root / "store")
        p.write_bytes(b"parameter = 2\n")
        second = snapshot_source(p, self.root / "store")
        self.assertNotEqual(first["sha256"], second["sha256"])
        self.assertEqual(Path(first["stored"]).read_bytes(), b"parameter = 1\n")
        self.assertEqual(file_identity(Path(second["stored"])), file_identity(p))

    def test_corrupt_snapshot_is_refused_without_replacement(self):
        p = self.root / "source.py"
        p.write_bytes(b"parameter = 1\n")
        result = snapshot_source(p, self.root / "store")
        archived = Path(result["stored"])
        archived.write_bytes(b"corrupt")
        with self.assertRaises(ContractError):
            snapshot_source(p, self.root / "store")
        self.assertEqual(archived.read_bytes(), b"corrupt")

    def test_configuration_is_snapshotted_and_unsafe_types_refused(self):
        p = self.root / "config.json"
        p.write_bytes(b'{"world_id":"fixture"}\n')
        result = snapshot_config(p, self.root / "store")
        self.assertEqual(file_identity(Path(result["stored"])), file_identity(p))
        with self.assertRaises(ContractError):
            snapshot_source(p, self.root / "store")
        p.write_bytes(b'{"unsafe":NaN}\n')
        with self.assertRaises(ContractError):
            snapshot_config(p, self.root / "store")
