"""Retired report aliases must reproduce exact evidence and reject changed data."""
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from world_model.evidence_retention import retained_bytes,verified_worker_bytes
from world_model.tools.compact_lp_reports import compact
from world_model.tools.close_lp_production import owner_usage

class RetainedReportTests(unittest.TestCase):
    def fixture(self,folder,encoding='raw'):
        data=b'{"allowed": true, "original": 123}\n'
        target=folder/'canonical'
        target.write_bytes(gzip.compress(data,mtime=0) if encoding=='gzip' else data)
        record=dict(retained='canonical',encoding=encoding,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))
        (folder/'REPORT_ALIASES.json').write_text(json.dumps(dict(aliases={'owner.obligations.json':record})))
        return data,target

    def test_exact_duplicate(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);data,_=self.fixture(folder)
            self.assertEqual(retained_bytes(folder/'owner.obligations.json'),data)

    def test_lossless_compressed(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);data,_=self.fixture(folder,'gzip')
            self.assertEqual(retained_bytes(folder/'owner.obligations.json'),data)

    def test_corrupt_canonical_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);_,target=self.fixture(folder);target.write_bytes(b'changed')
            with self.assertRaises(ValueError):retained_bytes(folder/'owner.obligations.json')

    def test_alias_outside_round_rejected(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);self.fixture(folder)
            doc=json.loads((folder/'REPORT_ALIASES.json').read_bytes())
            doc['aliases']['owner.obligations.json']['retained']='../elsewhere'
            (folder/'REPORT_ALIASES.json').write_text(json.dumps(doc))
            with self.assertRaises(ValueError):retained_bytes(folder/'owner.obligations.json')

    def test_repeated_compaction_keeps_original_canonical(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            (folder/'CONTROL.json').write_text('{"jobs": []}')
            data=b'{"allowed":true}'
            for stem in ('z','zz'):
                (folder/(stem+'_owner.obligations.json')).write_bytes(data)
            compact(folder)
            (folder/'a_owner.obligations.json').write_bytes(data)
            compact(folder)
            for stem in ('a','z','zz'):
                self.assertEqual(retained_bytes(folder/(stem+'_owner.obligations.json')),data)

    def test_active_owner_blocks_compaction(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name)
            (folder/'CONTROL.json').write_text('{"jobs":[{"id":"carve_r1"}]}')
            (folder/'carve_r1_owner.result.json').write_text('{"accounting":{"active_processes":1}}')
            with self.assertRaises(ValueError):compact(folder)

    def test_archived_build_requires_successful_independent_check(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);(folder/'CONTROL.json').write_text('{"jobs":[]}')
            data=b'{"built":"exact"}'
            for number in (1,2,3):
                file=folder/f'regional_r{number}/out/BUILT.json'
                file.parent.mkdir(parents=True);file.write_bytes(data)
            checked=folder/'check_r1/out/CHECK.json';checked.parent.mkdir(parents=True)
            checked.write_text('{"status":"PASS"}')
            (folder/'check_r1_owner.result.json').write_text('{"exit_code":0,"accounting":{"active_processes":0}}')
            compact(folder,archive_builds=True)
            self.assertFalse((folder/'regional_r1/out/BUILT.json').exists())
            self.assertEqual(retained_bytes(folder/'regional_r1/out/BUILT.json'),data)
            self.assertTrue((folder/'regional_r2/out/BUILT.json').exists())

    def test_unverified_build_is_kept(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);(folder/'CONTROL.json').write_text('{"jobs":[]}')
            for number in (1,2,3):
                file=folder/f'regional_r{number}/out/BUILT.json'
                file.parent.mkdir(parents=True);file.write_text('{"built":"exact"}')
            compact(folder,archive_builds=True)
            self.assertTrue((folder/'regional_r1/out/BUILT.json').exists())

    def test_identical_stopped_source_copies_are_lossless(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);jobs=[dict(id=f'a_r{i}') for i in (1,2,3)]
            (folder/'CONTROL.json').write_text(json.dumps(dict(jobs=jobs)))
            worker=folder/'worker.py';worker.write_bytes(b'current worker')
            for i,job in enumerate(jobs):
                (folder/(job['id']+'_owner.result.json')).write_text('{"accounting":{"active_processes":0}}')
                (folder/(job['id']+'_source.py')).write_bytes(b'identical' if i<2 else b'distinct')
            compact(folder,dedupe_sources=True)
            self.assertEqual(retained_bytes(folder/'a_r2_source.py'),b'identical')
            self.assertEqual(retained_bytes(folder/'a_r3_source.py'),b'distinct')
            self.assertEqual(worker.read_bytes(),b'current worker')

    def test_canonical_gate_compression_flattens_older_aliases(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);(folder/'CONTROL.json').write_text('{"jobs":[]}')
            data=b'{"allowed":true}'
            for stem in ('a','b'):(folder/(stem+'_owner.obligations.json')).write_bytes(data)
            compact(folder)
            compact(folder,compress_gates=True)
            for stem in ('a','b'):
                self.assertEqual(retained_bytes(folder/(stem+'_owner.obligations.json')),data)
            compact(folder,compress_gates=True)

    def test_renamed_worker_uses_exact_snapshot(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);snapshot=folder/'snapshot.py';data=b'original worker'
            snapshot.write_bytes(data)
            self.assertEqual(verified_worker_bytes(folder/'renamed.py',snapshot,hashlib.sha256(data).hexdigest()),data)

    def test_changed_worker_requires_matching_snapshot(self):
        with tempfile.TemporaryDirectory() as name:
            folder=Path(name);worker=folder/'worker.py';snapshot=folder/'snapshot.py'
            worker.write_bytes(b'changed');snapshot.write_bytes(b'also changed')
            with self.assertRaises(ValueError):
                verified_worker_bytes(worker,snapshot,hashlib.sha256(b'original').hexdigest())

class OwnerUsageTests(unittest.TestCase):
    def test_measured_owner(self):
        self.assertEqual(owner_usage(dict(elapsed_seconds=12.5),{}),(12.5,12.5,None))

    def test_interrupted_is_reserved_without_invented_measurement(self):
        result=dict(elapsed_seconds=None,state='HOST_INTERRUPTED',reconciled_after_host_event=True,accounting=dict(active_processes=0))
        actual,charged,reason=owner_usage(result,dict(limits=dict(wall_seconds=590)))
        self.assertEqual((actual,charged),(0.,590.))
        self.assertIn('unavailable',reason)
        self.assertIsNone(result['elapsed_seconds'])

    def test_unqualified_missing_time_rejected(self):
        with self.assertRaises(ValueError):
            owner_usage(dict(elapsed_seconds=None,state='WORKER_FAILURE'),{})

    def test_unbounded_interruption_rejected(self):
        result=dict(elapsed_seconds=None,state='HOST_INTERRUPTED',reconciled_after_host_event=True,accounting=dict(active_processes=0))
        with self.assertRaises(ValueError):owner_usage(result,dict(limits=dict(wall_seconds=601)))
