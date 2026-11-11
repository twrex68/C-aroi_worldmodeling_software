"""Exercise real raw-GIS serialization with a controlled HTTP boundary and clock."""
import contextlib
from email.message import Message
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock
import urllib.error
import zipfile

import c1_etopo_windows_v8 as previous
import c1_etopo_windows_v10 as current


class Response(io.BytesIO):
    def __init__(self, url, payload):
        super().__init__(payload)
        self.url=url;self.code=200;self.headers=Message()
        self.headers['Content-Type']='image/tiff'


class RawGisPacingTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name);self.now=0;self.calls=[];self.sleeps=[]
        self.catalog=self.root/'catalog.json'
        self.catalog.write_text(json.dumps(dict(purpose='raw-gis-discovery',max_download_bytes=1000,
            max_asset_bytes=100,assets=[dict(id=n,url='https://example.test/'+n) for n in ('a','b','c')])),encoding='utf-8')

    def sleep(self, seconds):
        self.sleeps.append(seconds);self.now+=seconds

    def fetch(self, url, timeout):
        self.calls.append((url,self.now));self.assertEqual(timeout,30)
        return Response(url,url.rsplit('/',1)[1].encode()*7)

    def invoke(self, module, name, flags=(), fetch=None):
        out=self.root/name
        argv=['raw-gis','--raw-gis-catalog',str(self.catalog),'--out',str(out),*flags]
        with mock.patch.object(sys,'argv',argv), \
                mock.patch.object(module.urllib.request,'urlopen',side_effect=fetch or self.fetch), \
                mock.patch.object(module.time,'monotonic',side_effect=lambda:self.now), \
                mock.patch.object(module.time,'sleep',side_effect=self.sleep), \
                mock.patch.object(module.time,'time',return_value=1700000000), \
                contextlib.redirect_stdout(io.StringIO()):
            module.acquire_raw_gis()
        return out

    def report(self,name):
        return json.loads((self.root/name/'manifest.json').read_text(encoding='utf-8'))

    def test_default_path_archive_is_bit_exact_with_v8(self):
        a=self.invoke(previous,'old');b=self.invoke(current,'new')
        self.assertEqual((a/'raw_gis_assets.zip').read_bytes(),(b/'raw_gis_assets.zip').read_bytes())
        old=self.report('old');new=self.report('new')
        self.assertNotEqual(old.pop('producer_sha256'),new.pop('producer_sha256'))
        self.assertEqual(old,new);self.assertEqual(self.sleeps,[])

    def test_pause_separates_requests_and_saved_assets_reopen(self):
        out=self.invoke(current,'paced',['--raw-pause-seconds','60','--raw-response-evidence'])
        self.assertEqual([t for _,t in self.calls],[0,60,120])
        self.assertEqual(self.sleeps,[60,60])
        with zipfile.ZipFile(out/'raw_gis_assets.zip') as z:
            self.assertEqual([z.read(n+'.raw') for n in ('a','b','c')],[b'a'*7,b'b'*7,b'c'*7])
        self.assertTrue(self.report('paced')['download_complete'])
        self.assertEqual(self.report('paced')['assets'][0]['http_status'],200)

    def test_http_429_records_retry_after_and_never_retries(self):
        headers=Message();headers['Retry-After']='120';headers['Set-Cookie']='do-not-record'
        def fail(url,timeout):
            self.calls.append((url,self.now))
            if url.endswith('/b'):
                raise urllib.error.HTTPError(url,429,'Too Many Requests',headers,io.BytesIO(b'limited'))
            return Response(url,b'accepted')
        with self.assertRaises(urllib.error.HTTPError):
            self.invoke(previous,'old-error',fetch=fail)
        self.assertNotIn('http_status',self.report('old-error')['failure'])
        self.calls=[]
        with self.assertRaises(urllib.error.HTTPError):
            self.invoke(current,'new-error',['--raw-response-evidence'],fetch=fail)
        report=self.report('new-error')
        self.assertEqual(len(self.calls),2)
        self.assertEqual(report['failure']['http_status'],429)
        self.assertEqual(report['failure']['response_headers'],{'Retry-After':'120'})
        self.assertFalse(report['download_complete']);self.assertEqual(report['missing_members'],['b.raw','c.raw'])
        with zipfile.ZipFile(self.root/'new-error/raw_gis_assets.zip') as z:self.assertEqual(z.read('a.raw'),b'accepted')

    def test_pause_cannot_consume_request_budget_reserve(self):
        with self.assertRaises(TimeoutError):
            self.invoke(current,'short',['--budget-seconds','40','--raw-pause-seconds','60'])
        self.assertEqual(len(self.calls),1);self.assertEqual(self.sleeps,[])
        self.assertEqual(self.report('short')['missing_members'],['b.raw','c.raw'])

    def test_invalid_pause_refuses_before_network_or_output(self):
        for i,value in enumerate(('-1','120.1','nan','inf')):
            with self.subTest(value=value),self.assertRaisesRegex(ValueError,'Invalid raw request pause'):
                self.invoke(current,'invalid'+str(i),['--raw-pause-seconds',value])
            self.assertFalse((self.root/('invalid'+str(i))).exists())
        self.assertEqual(self.calls,[])

    def test_oversleep_cannot_start_request_after_budget(self):
        with mock.patch.object(self,'sleep',side_effect=lambda seconds:setattr(self,'now',self.now+seconds+100)):
            with self.assertRaises(TimeoutError):
                self.invoke(current,'overslept',['--budget-seconds','100','--raw-pause-seconds','60'])
        self.assertEqual(len(self.calls),1)
        self.assertEqual(self.report('overslept')['missing_members'],['b.raw','c.raw'])

    def test_recovery_does_not_refetch_or_pause_before_first_missing_asset(self):
        archive=self.root/'partial.zip'
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as z:z.writestr('a.raw',b'a'*7)
        self.invoke(current,'recovered',['--recover-raw-archive',str(archive),'--recover-sha256',
            hashlib.sha256(archive.read_bytes()).hexdigest(),'--raw-pause-seconds','120','--budget-seconds','300'])
        self.assertEqual(self.calls,[('https://example.test/b',0),('https://example.test/c',120)])
        self.assertEqual(self.report('recovered')['assets'][0]['origin'],'recovered_crc_verified')
