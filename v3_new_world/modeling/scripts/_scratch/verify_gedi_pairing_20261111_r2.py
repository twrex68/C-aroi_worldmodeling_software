"""Verify paired source/cover samples independently of the diagnostic producer.

REUSE CHECK: verify_gedi_pairing_20261111 and verify_gedi_20261111 establish
source hashes and independent sampling. This successor checks the configured
USGS bank with rasterio cell sampling and direct bilinear arithmetic instead
of the producer's scipy interpolation; no datum correction is inferred.
"""
from pathlib import Path
import argparse, hashlib, json, sys
ap=argparse.ArgumentParser(); ap.add_argument('--input',required=True); ap.add_argument('--out',required=True); a=ap.parse_args()
I=Path(a.input); O=Path(a.out); O.with_name('work').mkdir(); O.mkdir(); sys.stderr=(O.with_name('work')/'failure.log').open('x',buffering=1)
import numpy as np
import rasterio
from rasterio.io import MemoryFile
from rasterio.transform import Affine
from pyproj import Transformer
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):
    with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
report=read(I/'REPORT.json'); results=[]
for row in report['results']:
    assert row['status']=='PAIRED_DIAGNOSTIC_DATUM_UNRESOLVED' and not row['correction_applied']
    spec=row['source']; sources=[(spec['grid'],spec['grid_sha256']),(row['source_mask_path'],row['source_mask_sha256']),(row['intake_path'],row['intake_sha256']),(row['landcover']['path'],row['landcover']['sha256']),(row['output'],row['output_sha256'])]
    for path,digest in sources:assert sha(path)==digest
    with np.load(row['intake_path']) as f:d={k:f[k] for k in f.files}
    with np.load(row['output']) as f:v={k:f[k] for k in f.files}
    with np.load(spec['grid']) as f:z=f['height_m']
    with np.load(row['source_mask_path']) as f:mask=f[spec['id']+'_proposed']
    assert np.array_equal(v['shot_number'],d['shot_number']) and v['shot_number'].dtype==np.uint64
    t=Affine(*spec['transform'][:6]); x,y=Transformer.from_crs(4326,spec['crs_wkt'],always_xy=True).transform(d['lon_lowestmode'],d['lat_lowestmode'])
    with MemoryFile() as memory:
        with memory.open(driver='GTiff',height=z.shape[0],width=z.shape[1],count=1,dtype=z.dtype,crs=spec['crs_wkt'],transform=t) as ds:
            ds.write(z,1); cell=np.array([q[0] for q in ds.sample(zip(x,y))]); rr,cc=rasterio.transform.rowcol(ds.transform,x,y)
    rr=np.asarray(rr); cc=np.asarray(cc); assert np.array_equal(rr,v['row']) and np.array_equal(cc,v['col']) and np.array_equal(cell,v['dem_cell_navd88'])
    col=(x-t.c)/t.a-.5; r=(y-t.f)/t.e-.5; c0=np.floor(col).astype(int); r0=np.floor(r).astype(int); fx=col-c0; fy=r-r0
    direct=(1-fy)*((1-fx)*z[r0,c0]+fx*z[r0,c0+1])+fy*((1-fx)*z[r0+1,c0]+fx*z[r0+1,c0+1])
    assert np.allclose(direct,v['dem_bilinear_navd88'],rtol=0,atol=1e-9)
    sourceok=np.ones(len(rr),bool)
    for dy in (-1,0,1):
        for dx in (-1,0,1):sourceok &= mask[rr+dy,cc+dx]
    with rasterio.open(row['landcover']['path']) as ds:
        cover=ds.read(1); lr,lc=rasterio.transform.rowcol(ds.transform,d['lon_lowestmode'],d['lat_lowestmode']); lr=np.asarray(lr); lc=np.asarray(lc)
        assert ((lr>0)&(lr<ds.height-1)&(lc>0)&(lc<ds.width-1)).all()
        assert np.array_equal(lr,v['landcover_row']) and np.array_equal(lc,v['landcover_col'])
        classes=cover[lr,lc]; land=np.ones(len(lr),bool); homogeneous=land.copy()
        for dy in (-1,0,1):
            for dx in (-1,0,1):
                neighbor=cover[lr+dy,lc+dx]; land &= ~np.isin(neighbor,[0,50,80,90,95]); homogeneous &= neighbor==classes
    assert np.array_equal(sourceok,v['source_accepted_3x3']) and np.array_equal(land,v['mapped_land_3x3'])
    assert np.array_equal(classes,v['landcover']) and np.array_equal(homogeneous,v['homogeneous_cover_3x3'])
    kept=d['quality_screen']&sourceok&land; strict=d['conservative_screen']&sourceok&land
    assert np.array_equal(kept,v['paired']) and np.array_equal(strict,v['conservative_paired'])
    assert np.array_equal(v['holdout'],d['holdout']) and np.array_equal(v['orbit'],d['orbit'])
    assert not (kept&~d['elevation_bias_flag_present']).any()
    delta=direct-d['ground_egm2008_tidefree']; assert np.allclose(delta,v['raw_cross_datum_delta'],rtol=0,atol=1e-9)
    for tier,m in [('paired',kept),('conservative_paired',strict)]:
        for split,sel in [('all',np.ones(len(m),bool)),('development',~d['holdout']),('holdout',d['holdout'])]:
            selected=m&sel; r=row[tier][split]; assert r['shots']==int(selected.sum()) and r['orbits']==len(np.unique(d['orbit'][selected]))
            if selected.any():assert abs(float(np.median(delta[selected]))-r['raw_cross_datum_median_m'])<1e-9
    results.append(dict(slug=row['slug'],all_shots_checked=len(kept),paired_shots=int(kept.sum()),conservative_shots=int(strict.sum()),max_interpolation_difference_m=float(np.max(abs(direct-v['dem_bilinear_navd88']))),passed=True))
(O/'REPORT.json').write_text(json.dumps(dict(passed=True,results=results,producer_report_sha256=sha(I/'REPORT.json'),checks=['original source hashes','accepted masks unchanged','rasterio cell samples','direct bilinear arithmetic','WorldCover native indices and complete neighborhoods','quality missingness exclusions','fixed orbit roles','raw cross-datum differences only'],datum_qualified=False,applied_weights=False),indent=2)+'\n',encoding='utf-8')
