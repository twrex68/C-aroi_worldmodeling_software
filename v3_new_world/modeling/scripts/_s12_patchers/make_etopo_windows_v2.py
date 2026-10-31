"""Extend the existing Earth-window acquisition line with a bounded high-resolution catalogue.
REUSE CHECK: c1_etopo_windows_v1 already fetches/hashes Earth calibration windows;
c1_dem_anchors_v1 measures them. Preserve v1's NOAA path, add explicit Copernicus
GLO-30 discovery samples using its published COG layout. No terrain synthesis.
Raw donor files are retained inside one ZIP, avoiding hundreds of filesystem paths.
"""
from pathlib import Path
import ast,hashlib,os

ADDITION=r'''

def acquire_reference_catalog():
    import io, os, sys, zipfile
    from PIL import Image
    ap=argparse.ArgumentParser()
    ap.add_argument('--reference-catalog',required=True)
    ap.add_argument('--out',required=True)
    a=ap.parse_args();catalog=Path(a.reference_catalog).resolve()
    cfg=json.loads(catalog.read_text(encoding='utf-8-sig'));out=Path(a.out)
    assert not out.exists() and cfg['purpose']=='reference-discovery-not-terrain'
    assert 6<=len(cfg['examples'])<=12
    out.mkdir();report=dict(schema='earth-reference-discovery-v1',catalog_sha256=hashlib.sha256(catalog.read_bytes()).hexdigest(),
        producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),examples=[],qualified_reference_bank=False,
        source='https://registry.opendata.aws/copernicus-dem/',native_resolution='1 arc second, nominal 30 m',
        limitation='DSM includes vegetation/buildings. Discovery crops require landform, artifact and scale qualification before seed use.')
    archive=out/'earth_reference_raw.zip'
    total=0
    try:
        with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_STORED) as bundle:
            for sample in cfg['examples']:
                lat,lon=sample['south'],sample['west']
                assert isinstance(lat,int) and isinstance(lon,int) and -60<=lat<60 and -180<=lon<180
                tile=f"Copernicus_DSM_COG_10_{'N' if lat>=0 else 'S'}{abs(lat):02d}_00_{'E' if lon>=0 else 'W'}{abs(lon):03d}_00_DEM"
                url=f'https://copernicus-dem-30m.s3.amazonaws.com/{tile}/{tile}.tif'
                started=time.monotonic()
                with urllib.request.urlopen(url,timeout=35) as response:
                    data=response.read(80*1024*1024+1)
                assert 0<len(data)<=80*1024*1024
                total+=len(data);assert total<=700*1024*1024
                # Preserve bytes before decode: a reader failure must not discard acquired data.
                bundle.writestr(sample['id']+'.tif',data)
                record=dict(sample,url=url,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),seconds=time.monotonic()-started)
                report['examples'].append(record)
                with Image.open(io.BytesIO(data)) as im:
                    z=np.asarray(im)
                    expected_width=3600 if abs(lat+0.5)<50 else 2400
                    assert z.shape==(3600,expected_width) and z.dtype.kind=='f' and np.isfinite(z).all()
                    record.update(shape=list(z.shape),dtype=str(z.dtype),height_quantiles_m=np.percentile(z,[0,1,50,99,100]).tolist(),
                        model_pixel_scale=list(im.tag_v2.get(33550,())),model_tiepoint=list(im.tag_v2.get(33922,())))
                print(sample['id'],record['height_quantiles_m'],flush=True)
        report['download_complete']=len(report['examples'])==len(cfg['examples'])
    finally:
        report['archive_sha256']=hashlib.sha256(archive.read_bytes()).hexdigest() if archive.exists() else None
        with (out/'manifest.json').open('x',encoding='utf8') as f:
            json.dump(report,f,indent=2);f.flush();os.fsync(f.fileno())

'''
here=Path(__file__).resolve().parents[1]
p=here/'c1_etopo_windows_v1.py'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='65019af3b8e33858eb94a72fc437f5036e5111ae07f45822b3fc4655c9432dd4'
body=p.read_text(encoding='utf8');tail='if __name__ == "__main__":\n    main()'
assert body.count(tail)==1
body=body.replace(tail,ADDITION+'if __name__ == "__main__":\n    import sys\n    if "--reference-catalog" in sys.argv: acquire_reference_catalog()\n    else: main()')
ast.parse(body);out=here/'c1_etopo_windows_v2.py';assert not out.exists()
with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
