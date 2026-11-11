"""Verify recovered/downloaded WCS members against the original fixed geometry.
REUSE CHECK: verify_partial_source_20261110 supplies archive/raster checks.
This continuation also handles a complete archive without asserting eligibility.
"""
from pathlib import Path
import hashlib,json,os,sys,zipfile
import numpy as np
import rasterio
from pyproj import CRS,Transformer
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
acq=root/cfg['acquisition'];m=read(acq/'manifest.json');archive=acq/'raw_gis_assets.zip'
assert m['download_complete'] and sha(archive)==m['archive_sha256']
plan=read(root/cfg['preflight']);expected={e['id']:e for e in plan['strips']};checks=[]
lat,lon=plan['centre_wgs84'];local=CRS.from_proj4(f'+proj=aeqd +lat_0={lat} +lon_0={lon} +datum=WGS84 +units=m +no_defs')
transform=Transformer.from_crs(27700,local,always_xy=True)
with zipfile.ZipFile(archive) as z:
    assert set(z.namelist())=={r['member'] for r in m['assets']}
    for row in m['assets']:
        e=expected[row['id']]
        with z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
        with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as d:
            a=d.read(1,masked=True);invalid=int((np.ma.getmaskarray(a)|~np.isfinite(a.data)).sum())
            assert list(d.bounds)==e['bounds'] and list(d.shape)==e['shape']
            assert d.res==(8,8) and d.count==1 and d.dtypes==('float32',) and d.crs.to_epsg()==27700
            assert d.tags().get('AREA_OR_POINT')=='Area'
            iy,ix=np.nonzero(np.ma.getmaskarray(a)|~np.isfinite(a.data))
            x,y=transform.transform(d.transform.c+(ix+0.5)*8,d.transform.f-(iy+0.5)*8)
            gaps={str(km):int(((abs(x)<=km*500)&(abs(y)<=km*500)).sum()) for km in (50,53,54)}
            checks.append(dict(id=row['id'],sha256=row['sha256'],bounds=list(d.bounds),shape=list(d.shape),
                invalid_cells=invalid,invalid_centres_in_aeqd_square_km=gaps,min_m=float(a.min()),max_m=float(a.max()),
                below_zero_cells=int(((a.data<0)&~np.ma.getmaskarray(a)).sum())))
missing=sorted(set(expected)-{r['id'] for r in checks})
invalid=sum(r['invalid_cells'] for r in checks)
result=dict(status='SOURCE_DELIVERY_COVERAGE_GAP' if invalid else 'SOURCE_DELIVERY_READBACK_NOT_ELIGIBILITY',archive_sha256=m['archive_sha256'],
    rasters=checks,completed_tiles=len(checks),missing_tiles=missing,full_fixed_envelope=not missing,
    invalid_cells=invalid,eligible=False,mask_round_held=True,source_limitations=cfg['limitations'])
p=out/'READBACK.json'
with p.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(p)==result
print(json.dumps(dict(tiles=len(checks),missing=len(missing),invalid_cells=invalid)))
if cfg['require_full']:assert not missing
if invalid:raise ValueError(f'Source delivery contains {invalid} invalid cells; saved spatial coverage counts require review')
