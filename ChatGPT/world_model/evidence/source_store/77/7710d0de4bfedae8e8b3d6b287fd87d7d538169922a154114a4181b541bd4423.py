from dataclasses import replace
from pathlib import Path
import struct
import tempfile
import unittest
import warnings
import zipfile

from world_model.contracts import ArrayHeader, ContractError
from world_model.stream_payload import stream_flat_chunks
from world_model.tests.test_payload import npy_bytes


class StreamTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def chunks(self, path, header, **changes):
        options = dict(max_payload_bytes=2048, max_scan_bytes=1024, chunk_values=2, max_chunk_bytes=16)
        options.update(changes)
        return list(stream_flat_chunks(path, header, **options))

    def test_non_square_big_endian_and_short_last_chunk(self):
        path = self.root / "values.npy"
        path.write_bytes(npy_bytes((1,5), ">i4", (1,-2,0,4,5)))
        chunks = self.chunks(path, ArrayHeader(None,(1,5),">i4",False,20))
        self.assertEqual([(o,list(v)) for o,v in chunks], [(0,[1,-2]),(2,[0,4]),(4,[5])])

    def test_compressed_member_and_zero_length(self):
        path = self.root / "values.npz"
        with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("empty.npy",npy_bytes((0,),"<i8",()))
            archive.writestr("rates.npy",npy_bytes((3,),"<f4",(0,.125,2.5)))
        self.assertEqual(self.chunks(path,ArrayHeader("empty",(0,),"<i8",False,0)),[])
        self.assertEqual([v for _, block in self.chunks(path,ArrayHeader("rates",(3,),"<f4",False,12)) for v in block],[0,.125,2.5])

    def test_crc_failure_after_first_chunk_is_not_success(self):
        path = self.root / "bad.npz"
        data = npy_bytes((1024,),"<i8",range(1024))
        with zipfile.ZipFile(path,"w",compression=zipfile.ZIP_STORED) as archive:
            archive.writestr("values.npy",data)
        raw = bytearray(path.read_bytes())
        raw[raw.index(data)+len(data)-1] ^= 1
        path.write_bytes(raw)
        iterator = stream_flat_chunks(path,ArrayHeader("values",(1024,),"<i8",False,8192),
            max_payload_bytes=16384,max_scan_bytes=8192,chunk_values=2,max_chunk_bytes=16)
        offset, first = next(iterator)
        self.assertEqual((offset,list(first)),(0,[0,1]))
        with self.assertRaises(ContractError):
            list(iterator)

    def test_bool_corruption_in_late_chunk_refused(self):
        path = self.root / "mask.npy"
        path.write_bytes(npy_bytes((5,),"|b1",(1,0,1,0,2)))
        with self.assertRaises(ContractError):
            self.chunks(path,ArrayHeader(None,(5,),"|b1",False,5))

    def test_header_order_dtype_and_budgets_refused(self):
        path = self.root / "values.npy"
        path.write_bytes(npy_bytes((4,),"<i8",range(4)))
        h = ArrayHeader(None,(4,),"<i8",False,32)
        for change in ({"fortran_order":True},{"dtype":"=i8"},{"shape":(2,2)},{"member":"other"},{"dtype":"<f2"}):
            with self.assertRaises(ContractError):
                self.chunks(path,replace(h,**change))
        for change in ({"max_scan_bytes":31},{"max_payload_bytes":31},{"max_chunk_bytes":15},{"chunk_values":True}):
            with self.assertRaises(ContractError):
                self.chunks(path,h,**change)

    def test_duplicate_and_truncated_archives_refused(self):
        path = self.root / "values.npy"
        path.write_bytes(npy_bytes((4,),"<i8",range(4))[:-1])
        with self.assertRaises(ContractError):
            self.chunks(path,ArrayHeader(None,(4,),"<i8",False,32))
        path = self.root / "duplicate.npz"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore",UserWarning)
            with zipfile.ZipFile(path,"w") as archive:
                for _ in range(2):
                    archive.writestr("values.npy",npy_bytes((4,),"<i8",range(4)))
        with self.assertRaises(ContractError):
            self.chunks(path,ArrayHeader("values",(4,),"<i8",False,32))
