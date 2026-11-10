"""Bounded protocol diagnosis retaining HTTP error bodies and headers.
REUSE CHECK: c1_etopo_windows_v6 retains error type/message but no response body.
This diagnostic adds that missing observation, not a source acquisition path.
"""
from pathlib import Path
import json, sys, time, urllib.error, urllib.request
root=Path(__file__).resolve().parents[4]
cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
rows=[]
for i,row in enumerate(cfg['requests']):
    if i:time.sleep(1.1)
    assert row['url'].startswith('https://')
    request=urllib.request.Request(row['url'],headers=row.get('headers',{}))
    try:
        response=urllib.request.urlopen(request,timeout=30)
    except urllib.error.HTTPError as exc:
        response=exc
    with response:
        raw=response.read(8193)
        record=dict(request=row,status=response.code,headers=dict(response.headers),
                    final_url=response.geturl(),body_truncated=len(raw)>8192)
    (out/f'response_{i}.bin').write_bytes(raw[:8192]);rows.append(record)
with (out/'RESPONSES.json').open('x',encoding='utf-8') as f:json.dump(rows,f,indent=2)
print(json.dumps([dict(status=r['status'],request=r['request']) for r in rows]),flush=True)
