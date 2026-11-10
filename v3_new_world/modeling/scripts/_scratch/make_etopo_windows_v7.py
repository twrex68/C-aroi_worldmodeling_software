"""Add opt-in pacing and HTTP response evidence to the existing raw-GIS path.
REUSE CHECK: v6 supplies bounded reads, verified recovery and failure manifests.
EA's observed 429 lacks Retry-After evidence; no retry or guard relaxation added.
All options off retains v6 behavior; tests compare archived bytes and reports.
"""
from pathlib import Path
import hashlib
scripts=Path(__file__).resolve().parents[1]
source=scripts/'c1_etopo_windows_v6.py';dest=scripts/'c1_etopo_windows_v7.py'
raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()=='71554fff7f1689ed91b6d43dcde11c2a0079071e61932bec9e24a90574b99676'
nl=b'\r\n' if b'\r\n' in raw else b'\n'
def replace(old,new):
    global raw
    a=old.encode().replace(b'\n',nl);b=new.encode().replace(b'\n',nl)
    assert raw.count(a)==1,old
    raw=raw.replace(a,b)
replace('    """Recover verified raw assets, preserve failures, never qualify a bank."""\n    import os, zipfile',
'''    """Recover verified assets with optional pacing and HTTP evidence; never qualify."""
    import math, os, urllib.error, zipfile''')
replace("    ap.add_argument('--budget-seconds', type=float, default=300)\n    a = ap.parse_args(); catalog = Path(a.raw_gis_catalog)",
'''    ap.add_argument('--budget-seconds', type=float, default=300)
    ap.add_argument('--raw-pause-seconds', type=float, default=0,
                    help='Minimum pause after a download before the next request (0..120); no retries')
    ap.add_argument('--raw-response-evidence', action='store_true',
                    help='Retain HTTP status and selected public response headers, including Retry-After')
    a = ap.parse_args(); catalog = Path(a.raw_gis_catalog)
    if not math.isfinite(a.raw_pause_seconds) or not 0 <= a.raw_pause_seconds <= 120:
        raise ValueError('Invalid raw request pause')''')
replace("    rows = {v['id']+'.raw': v for v in items}\n",'''    rows = {v['id']+'.raw': v for v in items}
    have_download = False
    if a.raw_pause_seconds: report['request_pause_seconds'] = a.raw_pause_seconds
    def http_evidence(response):
        headers = response.headers or {}
        names = ('Date', 'Content-Type', 'Retry-After', 'RateLimit-Limit',
                 'RateLimit-Remaining', 'RateLimit-Reset', 'X-RateLimit-Limit',
                 'X-RateLimit-Remaining', 'X-RateLimit-Reset')
        return dict(http_status=response.code,
                    response_headers={k:headers.get(k) for k in names if headers.get(k) is not None})
''')
replace("            if time.monotonic() + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached')",
'''            pause = a.raw_pause_seconds if have_download else 0
            if time.monotonic() + pause + 36 >= deadline: raise TimeoutError('Cooperative acquisition budget reached')
            if pause: time.sleep(pause)''')
replace("                metadata = dict(response_url=response.url, content_type=response.headers.get('Content-Type'))\n",
'''                metadata = dict(response_url=response.url, content_type=response.headers.get('Content-Type'))
                if a.raw_response_evidence: metadata.update(http_evidence(response))
''')
replace("            retain(name, b''.join(chunks), 'downloaded', seconds=time.monotonic()-started, **metadata)\n",
'''            retain(name, b''.join(chunks), 'downloaded', seconds=time.monotonic()-started, **metadata)
            have_download = True
''')
replace("        report['failure'] = dict(type=type(exc).__name__, message=str(exc))\n        raise\n",
'''        report['failure'] = dict(type=type(exc).__name__, message=str(exc))
        if a.raw_response_evidence and isinstance(exc, urllib.error.HTTPError):
            report['failure'].update(http_evidence(exc))
            exc.close()
        raise
''')
compile(raw,str(dest),'exec')
with dest.open('xb') as f:f.write(raw)
assert dest.read_bytes()==raw
print(hashlib.sha256(raw).hexdigest())
