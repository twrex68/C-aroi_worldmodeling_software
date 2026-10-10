import hashlib
from pathlib import Path
import tempfile
import unittest

from world_model.checkpoint import CheckpointStore
from world_model.contracts import ContractError
from world_model.safe_io import load_json, write_new_json


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.store = CheckpointStore(self.root, "a" * 64, max_blob_bytes=64, max_entries=3)

    def test_chain_readback_and_immutable_records(self):
        first = self.store.commit(b"one", {"index": 1})
        second = self.store.commit(b"two", {"index": 2})
        self.assertEqual(self.store.recover(), [first, second])
        self.assertEqual(second["previous"], hashlib.sha256((self.root / "commit-000001.json").read_bytes()).hexdigest())

    def test_orphan_blobs_and_temporary_files_are_not_checkpoints(self):
        (self.root / ".uncommitted-abcd.tmp").write_bytes(b"partial")
        (self.root / "blobs").mkdir()
        (self.root / "blobs" / ("b" * 64 + ".bin")).write_bytes(b"orphan")
        self.assertEqual(self.store.recover(), [])
        self.store.commit(b"one", {"index": 1})
        self.assertEqual(len(self.store.recover()), 1)

    def test_gaps_corrupt_blobs_and_stale_signatures_refused(self):
        record = self.store.commit(b"one", {"index": 1})
        with self.assertRaises(ContractError):
            CheckpointStore(self.root, "b" * 64, max_blob_bytes=64).recover()
        blob = self.root / record["blob"]["path"]
        blob.write_bytes(b"bad")  # deliberate corruption of a disposable synthetic fixture
        with self.assertRaises(ContractError):
            self.store.recover()
        blob.write_bytes(b"one")
        (self.root / "commit-000001.json").rename(self.root / "commit-000002.json")
        with self.assertRaises(ContractError):
            self.store.recover()

    def test_altered_chain_and_invalid_metadata_refused(self):
        self.store.commit(b"one", {"index": 1})
        path = self.root / "commit-000001.json"
        original = path.read_bytes()
        import json
        for key, value in (("sequence", True), ("previous", "a" * 64), ("signature", "b" * 64), ("state", [])):
            with self.subTest(key=key):
                record = load_json(path)
                record[key] = value
                path.write_text(json.dumps(record), encoding="utf-8")
                with self.assertRaises(ContractError):
                    self.store.recover()
                path.write_bytes(original)

    def test_payload_and_entry_budgets_refused(self):
        with self.assertRaises(ContractError):
            self.store.commit(b"x" * 65, {})
        for index in range(3):
            self.store.commit(bytes([index]), {"index": index})
        with self.assertRaises(ContractError):
            self.store.commit(b"four", {})

    def test_interrupted_publication_keeps_verified_predecessor(self):
        self.store.commit(b"one", {"index": 1})
        def fail(phase):
            if phase == "commit_flushed":
                raise RuntimeError("injected interruption")
        with self.assertRaises(RuntimeError):
            self.store.commit(b"two", {"index": 2}, on_phase=fail)
        self.assertEqual(len(self.store.recover()), 1)
        self.store.commit(b"two", {"index": 2})
        self.assertEqual(len(self.store.recover()), 2)

    def test_blob_symlink_escape_is_refused_before_write(self):
        outside = self.root / "outside"
        outside.mkdir()
        scoped = self.root / "scoped"
        scoped.mkdir()
        try:
            (scoped / "blobs").symlink_to(outside, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        store = CheckpointStore(scoped, "a" * 64, max_blob_bytes=64)
        with self.assertRaises(ContractError):
            store.commit(b"one", {})
        self.assertEqual(list(outside.iterdir()), [])

    def test_host_serial_lock_refuses_overlap_and_releases_without_deletion(self):
        import os
        from world_model.windows_job import ExclusiveRunLock
        if os.name != "nt":
            self.skipTest("Host serial-lock proof requires Windows")
        path = self.root / "host_serial.lock"
        with ExclusiveRunLock(path):
            with self.assertRaises(OSError):
                with ExclusiveRunLock(path):
                    self.fail("Concurrent owner acquired the serial lock")
        self.assertTrue(path.exists())
        with ExclusiveRunLock(path):
            pass  # pathname survives, but the kernel-held owner has released
