"""Same journal invariants for file-backed bounded publication."""
from pathlib import Path
import tempfile
import unittest
from world_model.checkpoint_v2 import FileCheckpointStore
from world_model.checkpoint import CheckpointStore
from world_model.contracts import ContractError


class FileCheckpointTests(unittest.TestCase):
    def test_interrupted_blob_publication_recovers_and_preserves_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            store=FileCheckpointStore(Path(directory)/'journal','b'*64,max_blob_bytes=4096,max_entries=1)
            staging=store.root/'staging';staging.mkdir();source=staging/'data.bin';source.write_bytes(b'payload'*200)
            def interrupt(phase):
                if phase=='blob_published':raise RuntimeError('interrupted')
            with self.assertRaises(RuntimeError):store.commit_file(source,{'kind':'test'},on_phase=interrupt)
            self.assertEqual(store.recover(),[]);self.assertTrue(source.exists())
            record=store.commit_file(source,{'kind':'test'})
            self.assertFalse(source.exists());self.assertEqual(store.recover(),[record])
            blob=store.root/record['blob']['path'];self.assertEqual(blob.read_bytes(),b'payload'*200)
            self.assertEqual(CheckpointStore(store.root,'b'*64,max_blob_bytes=4096,max_entries=1).recover(),[record])
            blob.write_bytes(b'corrupt')
            with self.assertRaises(ContractError):store.recover()

    def test_boundaries_and_mutation_do_not_create_commit(self):
        with tempfile.TemporaryDirectory() as directory:
            store=FileCheckpointStore(Path(directory)/'journal','c'*64,max_blob_bytes=4,max_entries=1)
            staging=store.root/'staging';staging.mkdir();source=staging/'data.bin';source.write_bytes(b'12345')
            with self.assertRaises(ContractError):store.commit_file(source,{})
            self.assertTrue(source.exists());self.assertEqual(store.recover(),[])
            with self.assertRaises(ContractError):store.commit_file(Path(directory)/'outside',{})
            source.write_bytes(b'1234')
            def mutate(phase):
                if phase=='blob_flushed':source.write_bytes(b'4321')
            with self.assertRaisesRegex(ContractError,'changed'):store.commit_file(source,{},on_phase=mutate)
            self.assertEqual(store.recover(),[]);self.assertTrue(source.exists())
