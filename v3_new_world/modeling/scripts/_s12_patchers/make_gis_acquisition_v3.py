"""REUSE CHECK: extend c1_etopo_windows_v2's retained ZIP acquisition line.

The filename is historical. Author 31 October removes ETOPO expectations and
requires fine GIS from varied sources. The new CLI has no ETOPO default path.
Add explicit provider/service metadata and bounded float-elevation downloads;
acquisition success is never subclass qualification or terrain acceptance.
"""
from pathlib import Path
import ast
import hashlib

HERE=Path(__file__).resolve().parents[1]
PARENT='2aed2f37259767290e4256103d0d9227eee251540dc5e8bd1e36a66e05838580'

EXTENSION=r'''


def acquire_fine_gis_catalog():
    """Fine GIS sources, no prescribed legacy dataset or single-vendor bank.

    ALL terrain subclasses need their own 6–12 varied qualified examples, actual
    independent acquisition lineages, imagery and process context before use as
    adapted seeds and final comparators. Never exact-copy Earth features.
    This method only preserves raw discovery assets and explicit limitations.
    """
    import io, os, sys, zipfile
    from PIL import Image
    from urllib.parse import urlparse
    ap=argparse.ArgumentParser()
    ap.add_argument('--fine-gis-catalog',required=True);ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.fine_gis_catalog);cfg=json.loads(catalog.read_text(encoding='utf-8'))
    out=Path(a.out)
    if out.exists() or cfg.get('purpose')!='fine-gis-discovery-not-terrain':raise ValueError('fresh discovery output required')
    samples=cfg['assets']
    if not 1<=len(samples)<=40:raise ValueError('bounded discovery asset list required')
    ids=[r['id'] for r in samples]
    if len(set(ids))!=len(ids) or any(not all(c.isalnum() or c=='_' for c in key) for key in ids):
        raise ValueError('unsafe or duplicate archive member identity')
    for row in samples:
        if not all(row.get(k) for k in ('provider','lineage_id','source_documentation','license','service_url','export_url','catalog_query_url')):
            raise ValueError('missing independent source provenance')
        if 'etopo' in json.dumps(row).lower():raise ValueError('ETOPO is historical only, not the fine-GIS fidelity source')
    limit=int(cfg['max_download_bytes'])
    if not 0<limit<=512*2**20:raise ValueError('unsupported acquisition cap')
    out.mkdir();total=0;report={'schema':'fine-gis-discovery-v1','producer_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'catalog_sha256':hashlib.sha256(catalog.read_bytes()).hexdigest(),'assets':[],'qualified_bank':False,
        'policy':'fine GIS from multiple independent source lineages; no ETOPO seed/comparator requirement',
        'limitations':['A service export grid is not evidence of source native/effective resolution.',
                       'Check local source catalogue, datum, artifacts, landform and scientific imagery before seed use.']}
    archive=out/'fine_gis_raw.zip';seen={}
    def fetch(url,max_bytes):
        nonlocal total
        if urlparse(url).scheme!='https':raise ValueError('HTTPS source required')
        with urllib.request.urlopen(url,timeout=45) as response:
            data=response.read(min(max_bytes,limit-total)+1)
        total+=len(data)
        if not data or len(data)>max_bytes or total>limit:raise ValueError('source download cap')
        return data
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for row in samples:
                record=dict(row);report['assets'].append(record);started=time.monotonic()
                for key in ('service_url','catalog_query_url'):
                    url=row[key]
                    if url not in seen:
                        data=fetch(url,8*2**20);name=row['id']+'_'+key+'.json';bundle.writestr(name,data)
                        parsed=json.loads(data)
                        if 'error' in parsed:raise ValueError('source metadata service error: '+str(parsed['error']))
                        seen[url]={'member':name,'sha256':hashlib.sha256(data).hexdigest()}
                    record[key+'_evidence']=seen[url]
                response=fetch(row['export_url'],8*2**20)
                bundle.writestr(row['id']+'_export.json',response)
                export=json.loads(response)
                if 'href' not in export:raise ValueError('elevation export failed: '+str(export))
                if urlparse(export['href']).hostname!=urlparse(row['export_url']).hostname:
                    raise ValueError('unexpected export host')
                data=fetch(export['href'],160*2**20);name=row['id']+'.tif'
                bundle.writestr(name,data)  # retain even if subsequent decoding fails
                record.update(member=name,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),export=export)
                with Image.open(io.BytesIO(data)) as im:
                    z=np.asarray(im)
                    if im.format!='TIFF' or z.ndim!=2 or z.dtype.kind!='f' or not np.isfinite(z).all():
                        raise ValueError('not finite single-band floating-point GIS elevation')
                    tags=im.tag_v2
                    if not all(k in tags for k in (33550,33922,34735)):raise ValueError('missing GIS georeferencing')
                    keys=list(tags[34735]);decoded={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
                    if decoded.get(1025) not in (1,2) or decoded.get(2048)!=4326:
                        raise ValueError('export needs explicit WGS84 point/area registration')
                    scale=list(tags[33550]);tie=list(tags[33922]);nodata=str(tags.get(42113,'')).strip('\x00')
                    valid=np.ones(z.shape,bool)
                    if nodata:valid&=z!=float(nodata)
                    if not valid.any():raise ValueError('all nodata')
                    record.update(shape=list(z.shape),dtype=str(z.dtype),model_pixel_scale=scale,model_tiepoint=tie,
                        geo_keys=decoded,nodata=nodata,valid_fraction=float(valid.mean()),
                        height_quantiles_m=np.percentile(z[valid],[0,1,50,99,100]).tolist(),
                        export_spacing_m_at_centre=[scale[1]*111195,scale[0]*111195*np.cos(np.radians(row['centre_wgs84'][0]))],
                        native_source_resolution='requires local source-catalogue qualification; export spacing is not native accuracy')
                record['seconds']=time.monotonic()-started
                print(row['id'],record['shape'],record['export_spacing_m_at_centre'],flush=True)
        report['download_complete']=len(report['assets'])==len(samples) and all('shape' in r for r in report['assets'])
    finally:
        report['download_bytes']=total
        report['archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest() if archive.exists() else None
        with (out/'manifest.json').open('x',encoding='utf-8') as f:
            json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())
'''


def render():
    raw=(HERE/'c1_etopo_windows_v2.py').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=PARENT:raise ValueError('changed parent')
    source=raw.decode('utf-8').replace('\r\n','\n')
    old='if __name__ == "__main__":\n    import sys\n    if "--reference-catalog" in sys.argv: acquire_reference_catalog()\n    else: main()'
    if source.count(old)!=1:raise ValueError('CLI anchor changed')
    new='''if __name__ == "__main__":
    import sys
    if "--fine-gis-catalog" in sys.argv: acquire_fine_gis_catalog()
    elif "--reference-catalog" in sys.argv: acquire_reference_catalog()
    else: raise SystemExit("Fine-GIS catalogue required; no ETOPO default or fidelity expectation")'''
    result=source.replace(old,EXTENSION+'\n\n'+new);ast.parse(result)
    return result.encode('utf-8')


if __name__=='__main__':
    data=render();dest=HERE/'c1_etopo_windows_v3.py'
    if dest.exists():
        if dest.read_bytes()!=data:raise SystemExit('refuse different installed acquisition version')
    else:
        with dest.open('xb') as f:f.write(data)
    print(hashlib.sha256(data).hexdigest())
