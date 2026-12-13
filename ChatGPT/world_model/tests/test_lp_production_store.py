import json
from pathlib import Path
import tempfile
import unittest

from world_model.lp_production_store import checked_path, occupied, publish
from world_model.safe_io import file_identity


class LPProductionStoreTests(unittest.TestCase):
    def setUp(self):
        self.base = tempfile.TemporaryDirectory()
        self.addCleanup(self.base.cleanup)
        folder = Path(self.base.name)
        self.root = folder/'store'
        self.work = folder/'work'
        self.source = folder/'constructed'
        self.source.write_bytes(b'constructed terrain')
        self.files = {'terrain/tile.bin':(self.source, file_identity(self.source))}
        self.policy = {'cap_bytes':10000, 'min_free_bytes':0}

    def put(self):
        return publish(self.root,'batch',self.files,{'tiles':1},self.policy,self.work)

    def test_interrupted_copy_and_idempotent_publication(self):
        stage = self.root/'terrain/.tile.bin.lp-part'
        stage.parent.mkdir(parents=True)
        stage.write_bytes(b'half')
        first = self.put()
        self.assertEqual(first,self.put())
        self.assertEqual(occupied(self.root),first['retained_bytes'])
        self.assertEqual(json.loads((self.root/first['manifest']).read_bytes())['files']['terrain/tile.bin'],file_identity(self.source))
        self.assertFalse(stage.exists())

    def test_quota_and_wrong_content_stop_before_manifest(self):
        self.policy['cap_bytes'] = 1
        with self.assertRaises(OSError):
            self.put()
        self.assertFalse((self.root/'releases/batch.json').exists())
        self.policy['cap_bytes'] = 10000
        self.source.write_bytes(b'changed')
        with self.assertRaises(ValueError):
            self.put()
        self.assertFalse((self.root/'terrain/tile.bin').exists())

    def test_existing_conflict_and_relative_path(self):
        self.put()
        path=self.root/'terrain/tile.bin'
        path.write_bytes(b'foreign')
        with self.assertRaises(ValueError):
            self.put()
        self.assertEqual(path.read_bytes(),b'foreign')
        for target in ('../../elsewhere','terrain/../bad','/absolute','Z:/x'):
            with self.assertRaises(ValueError):
                checked_path(self.root,target)

    def test_crossing_growth_interval_audits_the_committed_files(self):
        self.policy['audit_interval_bytes']=200
        result=self.put()
        files=list((self.root/'audits').glob('retention-*.json'))
        self.assertEqual(len(files),1)
        audit=json.loads(files[0].read_bytes())
        self.assertEqual(audit['verified_products'],1)
        self.assertGreaterEqual(audit['interval_number'],1)
        self.assertEqual(self.put(),result)
