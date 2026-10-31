"""REUSE CHECK: scientific imagery in the existing retained-GIS acquisition.
Searched c1_etopo_windows_v3, audit source register and NASA GIBS documentation.
v3 retains bounded data/metadata archives; extend it for explicit WMS imagery
instead of a separate downloader. The historical filename implies no ETOPO use.
GIBS imagery is scientific context, not raw elevation or reflectance analysis.
All terrain subclasses still require 6-12 varied qualified examples and actual
pre/post comparisons. Discovery downloads do not imply qualification.
"""
from pathlib import Path
import ast,hashlib
HERE=Path(__file__).resolve().parents[1]
PARENT='aa976eefbe0b51da2273cfe0733317e5b9f86b9648d8d9600454a1f74163081f'
EXTENSION=r'''


def acquire_scientific_imagery():
    """Bounded explicit scientific-context assets, all raw responses retained."""
    import io,os,zipfile
    import xml.etree.ElementTree as ET
    from PIL import Image
    from urllib.parse import urlencode,urlparse
    ap=argparse.ArgumentParser();ap.add_argument('--imagery-catalog',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.imagery_catalog);cfg=json.loads(catalog.read_text(encoding='utf-8'));out=Path(a.out)
    if out.exists() or cfg['purpose']!='scientific-imagery-discovery':raise ValueError('fresh discovery required')
    if not 1<=len(cfg['examples'])<=40:raise ValueError('bounded imagery list required')
    ids=[r['id'] for r in cfg['examples']]
    if len(set(ids))!=len(ids) or any(not k.replace('_','').isalnum() for k in ids):raise ValueError('invalid image identities')
    limit=cfg['max_download_bytes']
    if not 0<limit<=512*2**20:raise ValueError('download ceiling')
    out.mkdir();archive=out/'scientific_imagery_raw.zip';total=0;seen={}
    report={'schema':'scientific-imagery-discovery-v1','assets':[],'qualified_bank':False,
        'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),
        'producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    def fetch(url,maximum):
        nonlocal total
        if urlparse(url).scheme!='https':raise ValueError('HTTPS required')
        with urllib.request.urlopen(url,timeout=35) as response:raw=response.read(min(maximum,limit-total)+1)
        total+=len(raw)
        if not raw or len(raw)>maximum or total>limit:raise ValueError('bounded response exceeded')
        return raw
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for row in cfg['examples']:
                started=time.monotonic();record=dict(row);report['assets'].append(record)
                for kind in ('metadata_url','capabilities_url'):
                    url=row[kind]
                    if url not in seen:
                        raw=fetch(url,16*2**20);name=row['id']+'_'+kind+'.raw';bundle.writestr(name,raw)
                        seen[url]={'member':name,'sha256':hashlib.sha256(raw).hexdigest(),'raw':raw}
                    record[kind+'_evidence']={k:v for k,v in seen[url].items() if k!='raw'}
                root=ET.fromstring(seen[row['capabilities_url']]['raw'])
                local=lambda node:node.tag.rsplit('}',1)[-1]
                layers=[e for e in root.iter() if local(e)=='Layer' and any(local(c)=='Name' and c.text==row['layer'] for c in e)]
                if len(layers)!=1:raise ValueError('requested imagery layer absent or ambiguous')
                layer=layers[0]
                record['layer_metadata']={local(c):c.text for c in layer if local(c) in ('Name','Title','Abstract','Dimension','Extent')}
                time_rows=[c for c in layer if local(c) in ('Dimension','Extent') and c.get('name')=='time' and c.text]
                if not time_rows:raise ValueError('imagery time domain missing')
                times=','.join(c.text for c in time_rows)
                if row['time'] not in times:raise ValueError('requested epoch absent from declared time domain')
                west,south,east,north=row['bbox_wgs84'];width,height=row['size']
                if not (-180<=west<east<=180 and -90<=south<north<=90 and 1<=width<=2048 and 1<=height<=2048):raise ValueError('invalid imagery request extent/size')
                params={'SERVICE':'WMS','VERSION':'1.1.1','REQUEST':'GetMap','SRS':'EPSG:4326','BBOX':','.join(map(str,row['bbox_wgs84'])),
                        'WIDTH':width,'HEIGHT':height,'LAYERS':row['layer'],'STYLES':'','FORMAT':'image/png','TRANSPARENT':'TRUE','TIME':row['time']}
                url=row['service_url']+'?'+urlencode(params);raw=fetch(url,32*2**20)
                member=row['id']+'.png';bundle.writestr(member,raw)
                record.update(url=url,member=member,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw))
                with Image.open(io.BytesIO(raw)) as im:
                    if im.format!='PNG' or im.size!=(width,height):raise ValueError('wrong imagery response')
                    rgba=np.asarray(im.convert('RGBA'));alpha=rgba[:,:,3]
                    record.update(mode=im.mode,shape=list(rgba.shape),valid_fraction=float((alpha>0).mean()),
                        pixel_rgb_std=rgba[:,:,:3].reshape(-1,3).std(axis=0).tolist())
                    if not np.any(alpha>0):raise ValueError('empty imagery')
                record['seconds']=time.monotonic()-started;print(row['id'],record['valid_fraction'],flush=True)
        report['download_complete']=len(report['assets'])==len(cfg['examples']) and all('shape' in r for r in report['assets'])
    finally:
        report.update(download_bytes=total,archive_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())
        with (out/'manifest.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
'''


def render():
    raw=(HERE/'c1_etopo_windows_v3.py').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('changed acquisition parent')
    s=raw.decode('utf-8');marker='if __name__ == "__main__":'
    before,after=s.rsplit(marker,1)
    s=before+EXTENSION+'\n\n'+marker+after
    s=s.replace('    if "--fine-gis-catalog" in sys.argv:', '    if "--imagery-catalog" in sys.argv: acquire_scientific_imagery()\n    elif "--fine-gis-catalog" in sys.argv:',1)
    ast.parse(s);return s.encode('utf-8')


if __name__=='__main__':
    raw=render();target=HERE/'c1_etopo_windows_v4.py'
    if target.exists():
        if target.read_bytes()!=raw:raise ValueError('preserve installed acquisition')
    else:
        with target.open('xb') as f:f.write(raw)
    print(target.name,hashlib.sha256(raw).hexdigest())
