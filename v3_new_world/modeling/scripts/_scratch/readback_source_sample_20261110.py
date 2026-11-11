"""Check source sample identity, averaging and the complete returned index.
REUSE CHECK: verify_partial_source_20261110 supplies independent block averaging;
verify_wcs_delivery_20261110 supplies raster checks. No terrain or admission.
"""
from pathlib import Path
import collections,hashlib,json,os,sys,zipfile,xml.etree.ElementTree as E
import numpy as np
import rasterio
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
source=root/cfg['acquisition'];m=read(source/'manifest.json');archive=source/'raw_gis_assets.zip'
assert m['download_complete'] and sha(archive)==m['archive_sha256'];arrays=[];rasters=[]
with zipfile.ZipFile(archive) as z:
    for a in m['assets']:
        with z.open(a['member']) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==a['sha256']
    index=E.fromstring(z.read('source_footprints.raw'))
    features=[n for n in index.iter() if n.tag.startswith('{http://www.gugik.gov.pl}Skorowidz')]
    rows=[{c.tag.rsplit('}',1)[-1]:c.text for c in n if c.tag.startswith('{http://www.gugik.gov.pl}')} for n in features]
    assert len(rows)==int(index.attrib['numberMatched'])==int(index.attrib['numberReturned'])
for name,step,size in [('native_1m',1,512),('delivery_8m',8,64)]:
    with rasterio.open('/vsizip/'+archive.as_posix()+'/'+name+'.raw') as d:
        a=d.read(1,masked=True)
        assert d.shape==(size,size) and d.res==(step,step) and d.crs.to_epsg()==2180
        assert d.count==1 and d.dtypes==('float32',) and d.tags().get('AREA_OR_POINT')=='Area'
        assert not np.ma.getmaskarray(a).any() and np.isfinite(a).all()
        arrays.append(a.data);rasters.append(dict(id=name,bounds=list(d.bounds),shape=list(d.shape),step_m=step,
            crs=d.crs.to_string(),nodata=d.nodata,min_m=float(a.min()),max_m=float(a.max())))
assert rasters[0]['bounds']==rasters[1]['bounds']==cfg['expected_bounds']
delta=arrays[1].astype('float64')-arrays[0].astype('float64').reshape(64,8,64,8).mean(axis=(1,3))
counts=collections.Counter((r.get('akt_rok'),r.get('char_przestrz'),r.get('format'),r.get('zrodlo_danych')) for r in rows)
result=dict(status='SAMPLE_AND_CATALOGUE_READBACK_NOT_ELIGIBILITY',archive_sha256=m['archive_sha256'],rasters=rasters,
    independent_native_average=dict(cells=4096,rms_m=float(np.sqrt(np.mean(delta**2))),max_abs_m=float(abs(delta).max())),
    source_index=dict(number_matched=len(rows),number_returned=len(rows),groups=[dict(year=k[0],resolution=k[1],format=k[2],lineage=k[3],count=v) for k,v in sorted(counts.items(),key=str)]),
    eligible=False,mask_round_held=True,limitations=cfg['limitations'])
p=out/'READBACK.json'
with p.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2,ensure_ascii=False);f.flush();os.fsync(f.fileno())
assert read(p)==result
print(json.dumps(dict(rms_m=result['independent_native_average']['rms_m'],index_features=len(rows))))
