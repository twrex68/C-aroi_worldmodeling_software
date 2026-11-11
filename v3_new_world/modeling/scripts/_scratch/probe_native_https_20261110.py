"""Discriminate a Python issuer failure using installed Windows Schannel.
REUSE CHECK: probe_http_response_20261110 uses the same Python TLS stack that
failed. No existing scratch curl/Schannel probe found. One verified request,
no insecure flags, no retries, no new downloader or dependency installation.
"""
from pathlib import Path
import hashlib,json,os,shutil,subprocess,sys
root=Path(__file__).resolve().parents[4]
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
assert cfg['url'].startswith('https://')
exe=shutil.which('curl.exe');assert exe
command=[exe,'--silent','--show-error','--fail-with-body','--location','--proto','=https',
    '--proto-redir','=https','--connect-timeout','10','--max-time','30','--max-filesize','2097152',
    '--dump-header',str(out/'headers.txt'),'--output',str(out/'response.txt'),
    '--write-out','%{json}',cfg['url']]
r=subprocess.run(command,capture_output=True,timeout=40)
for name,raw in [('curl_stats.json',r.stdout),('curl_stderr.txt',r.stderr)]:
    with (out/name).open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
result=dict(command=command,returncode=r.returncode,certificate_verification=True,
    bytes=(out/'response.txt').stat().st_size if (out/'response.txt').exists() else 0)
if (out/'response.txt').exists():result['sha256']=hashlib.sha256((out/'response.txt').read_bytes()).hexdigest()
with (out/'RESULT.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert json.loads((out/'RESULT.json').read_text(encoding='utf-8'))==result
print(json.dumps(result))
raise SystemExit(r.returncode)
