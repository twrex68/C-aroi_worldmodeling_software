"""Independently reopen every selected saved grid at collection close.
Check custody, actual retained spacing and valid-cell accounting in block reads.
This is numerical storage validation, not scientific source qualification.
"""
from pathlib import Path
import hashlib,json,time
import numpy as np
import rasterio
R=Path(__file__).resolve().parents[4];B=R/'ChatGPT/world_model/evidence/LP_R04_20261025'
O=B/'district_final_readback_20261110/out';O.mkdir();O.with_name('work').mkdir()
snap=B/'district_snapshot_r3_20261110/out/SNAPSHOT.json';s=json.loads(snap.read_text());checks=[];deadline=time.monotonic()+330
entries=[dict(id=x['id'],readback=x['best_readback']) for x in s['sources'] if x['best_readback']]+s['additional_reads']
for x in entries:
    assert time.monotonic()<deadline,'Readback deadline exceeded'
    q=x['readback'];r=dict(id=x['id'],grid=q.get('grid'))
    try:
        p=R/q['grid']
        with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
        assert h==q['grid_sha256'],('grid hash mismatch',h,q['grid_sha256'])
        with rasterio.open(p) as ds:
            assert ds.count==1 and ds.crs and ds.res==(25,25),(ds.count,ds.crs,ds.res)
            total=ds.width*ds.height;assert total==q['total_cells'],(total,q['total_cells'])
            valid=0
            for _,window in ds.block_windows(1):
                a=ds.read(1,window=window,masked=True);valid+=int((~np.ma.getmaskarray(a)&np.isfinite(a.data)).sum())
            assert valid==q['valid_cells'],(valid,q['valid_cells'])
            r.update(status='PASS',sha256=h,valid_cells=valid,total_cells=total,crs=ds.crs.to_string(),spacing_m=list(ds.res),bytes=p.stat().st_size)
    except Exception as e:r.update(status='FAIL',failure=repr(e))
    checks.append(r)
report=dict(passed=all(r['status']=='PASS' for r in checks),checked=len(checks),snapshot=str(snap.relative_to(R)),snapshot_sha256=hashlib.sha256(snap.read_bytes()).hexdigest(),checks=checks,scientific_qualification=False,layouts=0,terrain_attempts=0)
(O/'REPORT.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(dict(passed=report['passed'],checked=report['checked'],failures=[r for r in checks if r['status']=='FAIL']),indent=2))
assert report['passed']
