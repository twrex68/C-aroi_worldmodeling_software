"""Exercise verified transport failures and retained original payload bytes."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest import mock
import urllib.error
import c1_etopo_windows_v10 as current


class WindowsHttpsTests(unittest.TestCase):
    def invoke(self, *, status=200, verify=0, payload=b'II*\x00native', backend=b'Schannel'):
        calls=[]
        def run(command, **kwargs):
            calls.append(command)
            if command[-1]=='--version':
                return subprocess.CompletedProcess(command,0,backend,b'')
            Path(command[command.index('--output')+1]).write_bytes(payload)
            stats=dict(http_code=status,ssl_verify_result=verify,content_type='image/tiff',url_effective='https://example.test/dem')
            return subprocess.CompletedProcess(command,0 if status==200 and verify==0 else 22,json.dumps(stats).encode(),b'')
        temp=tempfile.TemporaryDirectory();self.addCleanup(temp.cleanup)
        evidence=Path(temp.name)/'evidence'
        with mock.patch('shutil.which',return_value='curl.exe'),mock.patch('subprocess.run',side_effect=run):
            response=current.verified_windows_response('https://example.test/dem',100,evidence)
        return response,calls,evidence

    def test_native_bytes_and_safe_request_bounds(self):
        response,calls,evidence=self.invoke()
        with response as f:self.assertEqual(f.read(100),b'II*\x00native')
        command=calls[-1]
        self.assertEqual(command[command.index('--proto')+1],'=https')
        self.assertEqual(command[command.index('--proto-redir')+1],'=https')
        self.assertEqual(command[command.index('--max-filesize')+1],'100')
        self.assertEqual(command[command.index('--max-time')+1],'30')
        self.assertNotIn('--insecure',command);self.assertNotIn('--retry',command)
        self.assertTrue((evidence/'curl_stats.json').exists())

    def test_tls_failure_cannot_return_a_payload(self):
        with self.assertRaisesRegex(RuntimeError,'certificate verification failed'):
            self.invoke(verify=60)

    def test_http_failure_cannot_return_a_successful_sample(self):
        with self.assertRaises(urllib.error.HTTPError):self.invoke(status=403)

    def test_non_windows_tls_backend_is_refused(self):
        with self.assertRaisesRegex(RuntimeError,'Schannel'):
            self.invoke(backend=b'OpenSSL')

    def test_oversized_payload_is_refused_even_if_client_says_success(self):
        with self.assertRaisesRegex(ValueError,'declared bound'):
            self.invoke(payload=b'x'*101)
