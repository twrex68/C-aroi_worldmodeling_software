"""Independently verify sampled coordinates and preserve public index metadata.
REUSE CHECK: the original comparison and owner receipts remain immutable. This
checks source geometry with rasterio's coordinate API and scalar native windows.
"""
from pathlib import Path
import hashlib, json, os, sys, zipfile, xml.etree.ElementTree as E
import numpy as np
import rasterio
from rasterio.windows import Window
root=Path(__file__).resolve().parents[4]; read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1])); campaign=root/cfg['campaign']; out=campaign/'out'
out.mkdir(); (campaign/'work').mkdir(); sys.stderr=(campaign/'work/stderr.log').open('x',encoding='utf-8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
report=read(root/cfg['comparison']); native=root/cfg['native']; rows=[]
with zipfile.ZipFile(native) as z:
    member='native_306571.raw'
    with z.open(member) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==report['original_files'][0]['sha256']
with rasterio.open('/vsizip/'+native.as_posix()+'/'+member) as d:
    for row in report['point_comparisons']:
        x,y=row['xy_m']; r,c=d.index(x,y); assert d.xy(r,c)==(x,y)
        centre=float(d.read(1,window=Window(c,r,1,1))[0,0]); assert centre==row['native_centre_m']
        a=d.read(1,window=Window(c-4,r-4,9,9),masked=True); assert not np.ma.getmaskarray(a).any() and (a>0).all()
        # Independent 9x9 cell sum: half-width outer samples around an integer-centred 8 m window.
        weighted=0.0
        for iy in range(9):
            for ix in range(9):weighted+=float(a[iy,ix])*(.5 if iy in (0,8) else 1)*(.5 if ix in (0,8) else 1)
        expected=weighted/64; assert abs(expected-row['native_area_mean_m'])<1e-10
        assert abs(expected-row['gdal_average_m'])<1e-10
        rows.append(dict(xy_m=[x,y],native_height_m=centre,independent_mean_m=expected))
copies=[]; observed_guard=None
for folder in cfg['indices']:
    p=root/folder; m=read(p/'manifest.json'); archive=p/'raw_gis_assets.zip'; assert sha(archive)==m['archive_sha256']
    with zipfile.ZipFile(archive) as z:raw=z.read('source_footprints.raw')
    assert hashlib.sha256(raw).hexdigest()==m['assets'][0]['sha256']
    tree=E.fromstring(raw); features=[n for n in tree.iter() if n.tag.startswith('{http://www.gugik.gov.pl}Skorowidz')]
    assert len(features)==int(tree.attrib['numberMatched'])==int(tree.attrib['numberReturned'])
    if observed_guard is None:
        envelope=next(n for n in tree.iter() if n.tag.endswith('}Envelope'))
        try:assert envelope.attrib['srsName'].endswith('4326')
        except AssertionError:observed_guard='AssertionError: the returned GML declares EPSG:2180, not the query bbox EPSG:4326'
        assert observed_guard
    name=p.parent.name+'.gml'; dest=out/name
    with dest.open('xb') as f:f.write(raw);f.flush();os.fsync(f.fileno())
    assert sha(dest)==m['assets'][0]['sha256']
    copies.append(dict(path=name,sha256=sha(dest),source_url=m['assets'][0]['url'],matched=len(features)))
japan=read(root/cfg['japan']); assert len(japan['missing_cells'])==31
result=dict(status='NATIVE_DIAGNOSTIC_INDEPENDENT_CHECK_PASSED',points=rows,public_copies=copies,
    initial_axis_guard_reproduction=observed_guard,initial_failure_stderr_retained=False,
    japan_missing_cells=31,japan_native_access_pending=True,eligible=False)
p=out/'VERIFICATION.json'
with p.open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(p)==result
print(json.dumps(result))
