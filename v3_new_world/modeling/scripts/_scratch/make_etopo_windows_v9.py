"""Add opt-in verified Windows HTTPS to the established raw-GIS importer.
REUSE CHECK: probe_native_https_20261110 proved Schannel resolves PGC's issuer
failure. Keep v8 frozen, its byte limits, archive/recovery and default transport.
"""
from pathlib import Path
import hashlib
scripts=Path(__file__).resolve().parents[1]
source=scripts/'c1_etopo_windows_v8.py';dest=scripts/'c1_etopo_windows_v9.py'
raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='59ca087031a638eeadf824ccde2a91e447c588668b10b375c4355b7e990869af'
nl=b'\r\n' if b'\r\n' in raw else b'\n'
helper='''def verified_windows_response(url, per, evidence):
    """Use Windows' verified HTTPS client, retaining its response diagnostics.

    Payload byte/time bounds are also enforced by the existing raw importer.
    No retry, insecure switch, credentials or non-HTTPS redirect is enabled.
    """
    import contextlib
    import io
    import shutil
    import subprocess
    from email.message import Message
    exe = shutil.which('curl.exe')
    if not exe: raise RuntimeError('Installed Windows curl.exe required')
    evidence.mkdir()
    version = subprocess.run([exe, '--version'], capture_output=True, timeout=5)
    if version.returncode or b'Schannel' not in version.stdout:
        raise RuntimeError('Windows Schannel TLS backend required')
    body = evidence/'response.bin'
    command = [exe, '--silent', '--show-error', '--fail-with-body', '--location',
               '--proto', '=https', '--proto-redir', '=https', '--connect-timeout', '10',
               '--max-time', '30', '--max-filesize', str(per),
               '--output', str(body), '--write-out', '%{json}', url]
    result = subprocess.run(command, capture_output=True, timeout=35)
    for name, data in [('curl_stats.json', result.stdout), ('curl_stderr.txt', result.stderr)]:
        with (evidence/name).open('xb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
    stats = json.loads(result.stdout)
    status = int(stats['http_code']); headers = Message()
    if stats.get('content_type'): headers['Content-Type'] = stats['content_type']
    if int(stats.get('ssl_verify_result', -1)) != 0:
        raise RuntimeError('Windows HTTPS certificate verification failed')
    if result.returncode or not 200 <= status < 300:
        raise urllib.error.HTTPError(url, status, 'Verified Windows HTTPS request failed: '+str(result.returncode), headers, None)
    if not body.exists() or body.stat().st_size > per:
        raise ValueError('Windows response exceeded declared bound')
    with body.open('r+b') as f: f.flush(); os.fsync(f.fileno())
    class Response:
        def __init__(self):
            self.url=stats['url_effective']; self.code=status; self.headers=headers
            self.stream=body.open('rb')
        def read(self, n): return self.stream.read(n)
        def __enter__(self): return self
        def __exit__(self, *exc): self.stream.close()
    return Response()


'''
marker=b'def acquire_raw_gis():'
assert raw.count(marker)==1;raw=raw.replace(marker,helper.encode().replace(b'\n',nl)+marker)
old=b"    a = ap.parse_args(); catalog = Path(a.raw_gis_catalog)"
new="    ap.add_argument('--raw-windows-https', action='store_true', help='Use installed certificate-verifying Windows Schannel client')\n"+old.decode()
assert raw.count(old)==1;raw=raw.replace(old,new.encode().replace(b'\n',nl))
old=b"            with urllib.request.urlopen(row['url'], timeout=30) as response:"
new="""            response_context = (verified_windows_response(row['url'], per, out/(row['id']+'_https'))
                                if a.raw_windows_https else urllib.request.urlopen(row['url'], timeout=30))
            with response_context as response:""".encode().replace(b'\n',nl)
assert raw.count(old)==1;raw=raw.replace(old,new)
compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
assert dest.read_bytes()==raw
print(hashlib.sha256(raw).hexdigest())
