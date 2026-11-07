"""Retain explicit GIS assets in the existing bounded acquisition line.
Reuse v4's archive/manifest contract; no new downloader or projection framework.
Native projected interpretation belongs to the already installed GIS libraries.
"""
from pathlib import Path
import ast,hashlib
root=Path(__file__).resolve().parents[1]
raw=(root/'c1_etopo_windows_v4.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='e21dcdbadae405679bccb153605448d1dadad1dc98560c32b178dc5d81168739'
extension=r'''


def acquire_raw_gis():
    """Retain explicitly catalogued raw assets; never declare them qualified."""
    import os,zipfile
    from urllib.parse import urlparse
    ap=argparse.ArgumentParser();ap.add_argument('--raw-gis-catalog',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.raw_gis_catalog);cfg=json.loads(catalog.read_text(encoding='utf-8'));out=Path(a.out)
    if out.exists() or cfg['purpose']!='raw-gis-discovery':raise ValueError('Fresh raw discovery required')
    items=cfg['assets'];limit=int(cfg['max_download_bytes']);per=int(cfg['max_asset_bytes'])
    if not 1<=len(items)<=40 or not 0<per<=limit<=700*2**20:raise ValueError('Bounded acquisition required')
    ids=[v['id'] for v in items]
    if len(ids)!=len(set(ids)) or any(not s.replace('_','').isalnum() for s in ids):raise ValueError('Invalid identities')
    out.mkdir();archive=out/'raw_gis_assets.zip';total=0
    report=dict(schema='raw-gis-discovery-v1',qualified_bank=False,assets=[],
                catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
                producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for row in items:
                if urlparse(row['url']).scheme!='https':raise ValueError('HTTPS required')
                r=dict(row);report['assets'].append(r);start=time.monotonic()
                with urllib.request.urlopen(row['url'],timeout=35) as response:
                    raw=response.read(min(per,limit-total)+1)
                    r.update(response_url=response.url,content_type=response.headers.get('Content-Type'))
                total+=len(raw)
                member=row['id']+'.raw';bundle.writestr(member,raw)
                r.update(member=member,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),seconds=time.monotonic()-start)
                if not raw or len(raw)>per or total>limit:raise ValueError('Response exceeded declared bound')
        report['download_complete']=True
    finally:
        report.update(download_bytes=total,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        with archive.open('r+b') as stream:os.fsync(stream.fileno())
        with (out/'manifest.json').open('x',encoding='utf-8') as stream:json.dump(report,stream,indent=2);stream.flush();os.fsync(stream.fileno())
'''
s=raw.decode('utf-8');marker='if __name__ == "__main__":'
before,after=s.rsplit(marker,1);s=before+extension+'\n'+marker+after
needle='    if "--imagery-catalog" in sys.argv:'
assert s.count(needle)==1
s=s.replace(needle,'    if "--raw-gis-catalog" in sys.argv: acquire_raw_gis()\n    elif "--imagery-catalog" in sys.argv:',1)
ast.parse(s);out=root/'c1_etopo_windows_v5.py';data=s.encode('utf-8')
assert not out.exists();out.write_bytes(data)
print(hashlib.sha256(data).hexdigest())
