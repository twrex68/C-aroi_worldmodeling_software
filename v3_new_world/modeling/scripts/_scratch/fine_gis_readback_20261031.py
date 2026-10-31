"""Independent retained-byte check of fine-GIS acquisition; no terrain changes.
Reuse: acquisition v3 owns download/manifest; Pillow inspects saved TIFF bytes.
This is readback only, not a replacement downloader or qualified reference bank.
"""
import hashlib, io, json, subprocess, sys, time, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

started=time.perf_counter()
source,report=map(Path,sys.argv[1:])
m=json.loads((source/'manifest.json').read_text(encoding='utf-8'))
archive=source/'fine_gis_raw.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==m['archive_sha256']
records=[]
with zipfile.ZipFile(archive) as bundle:
    for row in m['assets']:
        raw=bundle.read(row['member'])
        assert hashlib.sha256(raw).hexdigest()==row['sha256']
        with Image.open(io.BytesIO(raw)) as image:
            z=np.asarray(image);tags=image.tag_v2
            scale=np.array(tags[33550]);tie=np.array(tags[33922]);keys=list(tags[34735])
            decoded={keys[i]:keys[i+3] for i in range(4,len(keys),4) if keys[i+1]==0 and keys[i+2]==1}
            assert image.format=='TIFF' and z.dtype==np.float32 and list(z.shape)==row['shape']
            assert decoded[2048]==4326 and decoded[1025]==1 and np.isfinite(z).all()
            extent=row['export']['extent'];h,w=z.shape
            assert np.allclose(tie[3:5],[extent['xmin'],extent['ymax']],rtol=0,atol=1e-10)
            assert np.allclose(scale[:2],[(extent['xmax']-extent['xmin'])/w,(extent['ymax']-extent['ymin'])/h],rtol=0,atol=1e-12)
            assert np.allclose(np.percentile(z,[0,1,50,99,100]),row['height_quantiles_m'],rtol=0,atol=1e-8)
            sample_bounds=[float(tie[3]+.5*scale[0]),float(tie[4]-(h-.5)*scale[1]),
                           float(tie[3]+(w-.5)*scale[0]),float(tie[4]-.5*scale[1])]
        query_asset=row['catalog_query_url_evidence'];query_raw=bundle.read(query_asset['member'])
        assert hashlib.sha256(query_raw).hexdigest()==query_asset['sha256']
        query=json.loads(query_raw)
        assert query['features'] and not query.get('exceededTransferLimit',False)
        low=sorted({float(f['attributes']['LowPS']) for f in query['features']})
        records.append({'id':row['id'],'member_sha256':row['sha256'],'shape':row['shape'],
            'point_or_area':'PixelIsArea; cell centres offset from corner by half a cell',
            'sample_centre_bounds_wgs84':sample_bounds,'cell_footprint_bounds_wgs84':row['bbox_wgs84'],
            'export_spacing_m':row['export_spacing_m_at_centre'],'source_catalogue_items':len(query['features']),
            'catalogue_LowPS_values':low,'native_accuracy_qualified':False,
            'note':'Catalogue intersection lists available sources; it does not prove per-pixel mosaic selection or vertical accuracy.'})
script=Path(__file__).resolve().parents[1]/'c1_etopo_windows_v3.py'
sentinel=source/'MUST_NOT_CREATE_ETOPO'
r=subprocess.run([sys.executable,'-B',str(script),'--out',str(sentinel)],capture_output=True,text=True,timeout=15)
assert r.returncode and 'no ETOPO default' in r.stderr and not sentinel.exists()
result={'status':'FINE_GIS_BYTES_AND_REGISTRATION_VERIFIED_DISCOVERY_ONLY','records':records,
        'manifest_sha256':hashlib.sha256((source/'manifest.json').read_bytes()).hexdigest(),
        'archive_sha256':m['archive_sha256'],'legacy_etopo_default_refused':True,
        'source_lineage':'USGS_3DEP_bare_earth','existing_other_lineage':'Copernicus DEM DSM',
        'qualified_subclass_bank':False,'seconds':time.perf_counter()-started,
        'code_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
with report.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
print(json.dumps(result,indent=2))
