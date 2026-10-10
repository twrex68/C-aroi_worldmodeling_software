from dataclasses import replace
import struct
from pathlib import Path
import tempfile
import unittest
import zipfile

from world_model.contracts import ArrayHeader, ContractError
from world_model.payload import read_flat_slice


def npy_bytes(shape,dtype,values,*,order=False):
    header = (repr({"descr":dtype,"fortran_order":order,"shape":tuple(shape)})+"\n").encode("latin1")
    # Independent writer; simple valid 64-byte aligned v1 fixture.
    header = header[:-1]+b" "*((-(10+len(header)))%64)+b"\n"
    formats = {"<f4":"<f",">f8":">d","<f8":"<d","<i8":"<q",">i4":">i","|b1":"<B"}
    return b"\x93NUMPY\x01\x00"+struct.pack("<H",len(header))+header+b"".join(struct.pack(formats[dtype],v) for v in values)


class PayloadTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def read(self,path,header,**overrides):
        kw = dict(start=0,count=6,max_values=6,max_payload_bytes=1024,max_scan_bytes=1024)
        kw.update(overrides)
        return read_flat_slice(path,header,**kw)

    def test_explicit_endian_non_square_slice_and_zero(self):
        for dtype,size,values in (("<f4",4,(0,.25,2,3,4,5)),(">f8",8,(0,.25,2,3,4,5)),(">i4",4,(0,-3,2,3,4,5))):
            p = self.root/(dtype[1:]+".npy")
            p.write_bytes(npy_bytes((2,3),dtype,values))
            h = ArrayHeader(None,(2,3),dtype,False,6*size)
            self.assertEqual(self.read(p,h,start=2,count=3,max_scan_bytes=3*size),values[2:5])
            self.assertEqual(self.read(p,h,start=6,count=0),())

    def test_npz_compressed_member_scanned_with_explicit_budget(self):
        p = self.root/"array.npz"
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_DEFLATED) as z:
            z.writestr("indices.npy",npy_bytes((6,),"<i8",(5,1,4,0,3,2)))
            z.writestr("mask.npy",npy_bytes((6,),"|b1",(1,1,0,1,0,1)))
        h = ArrayHeader("indices",(6,),"<i8",False,48)
        self.assertEqual(self.read(p,h,start=2,count=2,max_scan_bytes=48),(4,0))
        with self.assertRaises(ContractError):
            self.read(p,h,count=1,max_scan_bytes=8)
        self.assertEqual(self.read(p,ArrayHeader("mask",(6,),"|b1",False,6)),(True,True,False,True,False,True))

    def test_bool_payload_rejects_noncanonical_values(self):
        p = self.root/"mask.npy"
        p.write_bytes(npy_bytes((6,),"|b1",(0,1,2,1,0,0)))
        with self.assertRaises(ContractError):
            self.read(p,ArrayHeader(None,(6,),"|b1",False,6))

    def test_bad_shape_order_dtype_budget_and_slice_refused(self):
        p = self.root/"field.npy"
        p.write_bytes(npy_bytes((2,3),"<f4",range(6)))
        h = ArrayHeader(None,(2,3),"<f4",False,24)
        for changes in ({"shape":(3,2)},{"fortran_order":True},{"dtype":"=f4"},{"member":"wrong"}):
            with self.assertRaises(ContractError):
                self.read(p,replace(h,**changes))
        for changes in ({"start":-1},{"count":True},{"count":7},{"max_values":5},{"max_scan_bytes":1},{"max_payload_bytes":20}):
            with self.assertRaises(ContractError):
                self.read(p,h,**changes)

    def test_corrupt_duplicate_and_truncated_payloads_refused(self):
        p = self.root/"bad.npy"
        p.write_bytes(npy_bytes((2,3),"<f4",range(6))[:-1])
        with self.assertRaises(ContractError):
            self.read(p,ArrayHeader(None,(2,3),"<f4",False,24))
        p = self.root/"bad.npz"
        p.write_bytes(b"not a ZIP")
        with self.assertRaises(ContractError):
            self.read(p,ArrayHeader("values",(6,),"<f4",False,24))

    def test_npz_payload_crc_failure_is_not_silent(self):
        p = self.root/"crc.npz"
        member = npy_bytes((6,),"<i8",(0,1,2,3,4,5))
        with zipfile.ZipFile(p,"w",compression=zipfile.ZIP_STORED) as z:
            z.writestr("indices.npy",member)
        raw = bytearray(p.read_bytes())
        offset = raw.index(member)
        raw[offset+len(member)-1] ^= 1  # alter data, leaving the saved CRC/header intact
        p.write_bytes(raw)
        with self.assertRaises(ContractError):
            self.read(p,ArrayHeader("indices",(6,),"<i8",False,48),count=1)
