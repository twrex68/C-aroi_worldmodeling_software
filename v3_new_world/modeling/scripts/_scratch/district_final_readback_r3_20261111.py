"""Independently validate both saved GeoTIFF and archived-tile storage forms.
The first checker rejected the archived-tile representation as a missing grid.
This version validates original archive/member hashes and non-overlap as well.
"""
from pathlib import Path
import hashlib,json,time,zipfile,sys
import numpy as np
import rasterio
from rasterio.io import MemoryFile
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_final_readback_r3_20261111/out';O.mkdir();O.with_name('work').mkdir()
snap=B/(sys.argv[1] if len(sys.argv)>1 else 'district_snapshot_r5_20261111/out/SNAPSHOT.json');s=json.loads(snap.read_text());checks=[];deadline=time.monotonic()+330
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def check(ds,expected):
    assert ds.count==1 and ds.crs and np.allclose(ds.res,(25,25),rtol=0,atol=1e-6),(ds.count,ds.crs,ds.res)
    total=ds.width*ds.height;assert total==expected['total_cells'],(total,expected['total_cells'])
    valid=0
    for _,window in ds.block_windows(1):
        a=ds.read(1,window=window,masked=True);valid+=int((~np.ma.getmaskarray(a)&np.isfinite(a.data)).sum())
    assert valid==expected['valid_cells'],(valid,expected['valid_cells'])
    return dict(valid_cells=valid,total_cells=total,crs=ds.crs.to_string(),spacing_m=list(ds.res),bounds=list(ds.bounds))
entries=[dict(id=x['id'],readback=x['best_readback']) for x in s['sources'] if x['best_readback']]+s['additional_reads']
for x in entries:
    assert time.monotonic()<deadline,'Readback deadline exceeded'
    q=x['readback'];r=dict(id=x['id'],grid=q.get('grid'))
    try:
        readback=R/q['path'];assert sha(readback)==q['sha256']
        if q.get('grid'):
            p=R/q['grid'];h=sha(p);assert h==q['grid_sha256'],('grid hash mismatch',h,q['grid_sha256'])
            with rasterio.open(p) as ds:r.update(check(ds,q))
            r.update(sha256=h,bytes=p.stat().st_size,storage='saved_geotiff')
        else:
            raw=json.loads(readback.read_text());tiles=raw['tiles'];assert tiles
            checked=[];bounds=[]
            for tile in tiles:
                p=R/tile['archive'];assert sha(p)==tile['archive_sha256']
                with zipfile.ZipFile(p) as z:
                    i=z.getinfo(tile['member']);assert i.file_size<=96*2**20;data=z.read(i)
                assert hashlib.sha256(data).hexdigest()==tile['sha256']
                with MemoryFile(data) as mem,mem.open() as ds:
                    item=check(ds,tile);assert np.allclose(ds.bounds,tile['bounds'],rtol=0,atol=.01);bounds.append(list(ds.bounds));item.update(archive=tile['archive'],archive_sha256=tile['archive_sha256'],member=tile['member'],sha256=tile['sha256']);checked.append(item)
            for i,a in enumerate(bounds):
                for b in bounds[:i]:assert min(a[2],b[2])-max(a[0],b[0])<.01 or min(a[3],b[3])-max(a[1],b[1])<.01,'Overlapping archived tiles'
            assert sum(c['valid_cells'] for c in checked)==q['valid_cells']
            assert sum(c['total_cells'] for c in checked)==q['total_cells']
            r.update(storage='archived_geotiff_tiles',tiles=checked,valid_cells=q['valid_cells'],total_cells=q['total_cells'])
        r['status']='PASS'
    except Exception as e:r.update(status='FAIL',failure=repr(e))
    checks.append(r)
report=dict(passed=all(r['status']=='PASS' for r in checks),checked=len(checks),snapshot=str(snap.relative_to(R)),snapshot_sha256=sha(snap),checks=checks,scientific_qualification=False,layouts=0,terrain_attempts=0)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(dict(passed=report['passed'],checked=report['checked'],failures=[r for r in checks if r['status']=='FAIL']),indent=2));assert report['passed']
