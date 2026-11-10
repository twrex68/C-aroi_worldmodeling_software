"""Locate source NoData against a fixed acquisition/view, without filling it.
REUSE CHECK: source_subset_readback_20261110 geometry and rasterio window reads.
This diagnoses that recipe's finite-source refusal; it does not change sampling,
source eligibility, exclusion masks or the author's fixed candidate centre.
"""
from pathlib import Path
import contextlib, hashlib, json, os, sys, traceback
import numpy as np
import rasterio
from rasterio.windows import from_bounds, Window
from pyproj import CRS, Transformer
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(Path(p).read_text(encoding='utf-8-sig'))
cfg=read(sys.argv[1]);campaign=root/cfg['campaign'];out=campaign/'out';work=campaign/'work'
out.mkdir();work.mkdir()
def fail(k,v,t):
    with (work/'FAILURE.log').open('x') as f:traceback.print_exception(k,v,t,file=f)
sys.excepthook=fail
with (work/'check.log').open('x',buffering=1) as log,contextlib.redirect_stdout(log),contextlib.redirect_stderr(log):
    source=root/cfg['acquisition'];m=read(source/'manifest.json');archive=source/'raw_gis_assets.zip'
    with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==m['archive_sha256']
    row=next(r for r in m['assets'] if r['id']==cfg['asset_id'])
    local=CRS.from_proj4(f"+proj=aeqd +lat_0={cfg['centre'][0]} +lon_0={cfg['centre'][1]} +datum=WGS84 +units=m +no_defs")
    records=[]
    with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as ds:
        to_source=Transformer.from_crs(local,ds.crs,always_xy=True)
        to_local=Transformer.from_crs(ds.crs,local,always_xy=True)
        for km in [54,53,50]:
            half=km*500;xy=[to_source.transform(x,y) for q in np.linspace(-half,half,101)
                for x,y in [(q,-half),(q,half),(-half,q),(half,q)]]
            # Include 50 m sampling support for the 53 km/50 km target bounds.
            pad=0 if km==54 else 50
            bbox=[min(p[0] for p in xy)-pad,min(p[1] for p in xy)-pad,max(p[0] for p in xy)+pad,max(p[1] for p in xy)+pad]
            w=from_bounds(*bbox,ds.transform)
            left,top=int(np.floor(w.col_off)),int(np.floor(w.row_off))
            right,bottom=int(np.ceil(w.col_off+w.width)),int(np.ceil(w.row_off+w.height))
            win=Window(left,top,right-left,bottom-top);z=ds.read(1,window=win,masked=True)
            bad=np.ma.getmaskarray(z)|~np.isfinite(z.data);rr,cc=np.nonzero(bad)
            note=dict(view_km=km,native_rectangle_pad_m=pad,cells=int(z.size),invalid_native_cells=int(bad.sum()))
            if rr.size:
                transform=ds.window_transform(win)
                x,y=transform*(cc+0.5,rr+0.5);east,north=to_local.transform(x,y)
                inside=(abs(east)<=half)&(abs(north)<=half)
                note.update(invalid_cell_centres_inside_actual_square=int(inside.sum()),
                    invalid_centres_local_bounds_m=[float(east.min()),float(north.min()),float(east.max()),float(north.max())])
            records.append(note)
    result=dict(status='SOURCE_COVERAGE_DIAGNOSIS_ONLY',centre_wgs84=cfg['centre'],original_archive_sha256=m['archive_sha256'],
        source_member_sha256=row['sha256'],windows=records,filled_cells=0,footprint_moved=False,mask_round_held=True,eligible=False)
    with (out/'COVERAGE.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
    print(json.dumps(result),flush=True)
