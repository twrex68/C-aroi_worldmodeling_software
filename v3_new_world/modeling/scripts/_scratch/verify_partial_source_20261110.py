"""Read back a partial WCS delivery without admitting or filling its missing area.
REUSE CHECK: source_coverage_diagnostic_20261110 and source_subset_readback_20261110
provide raster and identity checks. This preserves partial acquisitions and the
native sample after the service rate limit stopped the bounded retry.
"""
from pathlib import Path
import hashlib,json,sys,zipfile
import numpy as np
import rasterio
from pyproj import Transformer
root=Path(__file__).resolve().parents[4];cfg=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
acq=root/cfg['acquisition'];m=read(acq/'out/manifest.json');archive=acq/'out/raw_gis_assets.zip'
assert not m['download_complete'] and sha(archive)==m['archive_sha256'];plan=read(acq/'PREFLIGHT.json');checks=[]
with zipfile.ZipFile(archive) as z:
 assert set(z.namelist())=={a['member'] for a in m['assets']}
 for row in m['assets']:
    expected=next(e for e in plan['strips'] if e['id']==row['id'])
    with z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
    with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as d:
        a=d.read(1,masked=True);invalid=int((np.ma.getmaskarray(a)|~np.isfinite(a.data)).sum())
        assert list(d.bounds)==expected['bounds'] and list(d.shape)==expected['shape']
        assert d.res==(8,8) and d.count==1 and d.dtypes==('float32',) and d.crs.to_epsg()==27700 and invalid==0
        checks.append(dict(id=row['id'],sha256=row['sha256'],bounds=list(d.bounds),shape=list(d.shape),
            crs=d.crs.to_string(),resolution_m=list(d.res),registration=d.tags().get('AREA_OR_POINT'),
            invalid_cells=invalid,min_m=float(a.min()),max_m=float(a.max()),below_zero_cells=int((a.data<0).sum())))
probe=root/cfg['probe'];pm=read(probe/'manifest.json');pa=probe/'raw_gis_assets.zip';assert sha(pa)==pm['archive_sha256'];arrays=[];bounds=[]
with zipfile.ZipFile(pa) as z:
 for row in pm['assets']:
    with z.open(row['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==row['sha256']
for member,step in [('native_1m.raw',1),('delivery_8m.raw',8)]:
 with rasterio.open('/vsizip/'+pa.as_posix()+'/'+member) as d:
    assert d.res==(step,step);arrays.append(d.read(1));bounds.append(list(d.bounds))
native,delivery=arrays;assert native.shape==(512,512) and delivery.shape==(64,64) and bounds[0]==bounds[1]
delta=delivery-native.reshape(64,8,64,8).mean(axis=(1,3))
t=Transformer.from_crs(4326,27700,always_xy=True);t.transform(cfg['centre'][1],cfg['centre'][0]);op=t.get_last_used_operation()
result=dict(status='PARTIAL_SOURCE_VERIFIED_NOT_ELIGIBLE',original_archive_sha256=m['archive_sha256'],
    completed_tiles=len(checks),requested_tiles=len(plan['strips']),missing_members=m['missing_members'],rasters=checks,
    sample=dict(archive_sha256=pm['archive_sha256'],cells=4096,bounds=bounds[0],
      comparison='8 m delivery minus independent 8x8 native 1 m block average',rms_m=float(np.sqrt(np.mean(delta**2))),
      p95_abs_m=float(np.percentile(abs(delta),95)),max_abs_m=float(abs(delta).max())),
    local_crs_operation=dict(description=op.description,accuracy_m=op.accuracy),
    limitations=['WCS band unit label conflicts with provider metre/Newlyn metadata; qualification pending.',
      'Server ImagePyramid filtering is not fully characterized by one small native comparison.',
      'Incomplete fixed footprint; no 25 m bank grids, filling, exclusions, layouts or terrain generated.'],
    mask_round_held=True,eligible=False,footprint_moved=False)
path=out/'READBACK.json'
with path.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
assert read(path)==result
print(json.dumps(dict(completed_tiles=len(checks),rms_m=result['sample']['rms_m'],local_crs_operation=result['local_crs_operation'])))
