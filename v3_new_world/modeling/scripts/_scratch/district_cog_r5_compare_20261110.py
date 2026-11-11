"""Compare real retained Scottish grids before adopting the bounded warp."""
from pathlib import Path
import json,hashlib
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_cog_r5_compare_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir()
paths=[B/(name+'/out/cairngorm_plateau.tif') for name in ['district_scotland_cog_p0_20261110','district_cog_r5_proof_20261110']]
with rasterio.open(paths[0]) as a,rasterio.open(paths[1]) as b:
    assert a.crs==b.crs and a.transform==b.transform and a.shape==b.shape
    x=a.read(1);y=b.read(1);xm=x!=a.nodata;ym=y!=b.nodata;common=xm&ym;delta=np.abs(x[common].astype('float64')-y[common].astype('float64'))
    j=dict(common_cells=int(common.sum()),old_valid=int(xm.sum()),new_valid=int(ym.sum()),mask_equal=bool(np.array_equal(xm,ym)),bit_exact=bool(np.array_equal(x,y)),max_difference_m=float(delta.max()),median_difference_m=float(np.median(delta)),p99_difference_m=float(np.percentile(delta,99)),inputs=[dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths],layouts=0,terrain_attempts=0)
    j['passed']=j['mask_equal'] and j['max_difference_m']<=0.001
(OUT/'REPORT.json').write_text(json.dumps(j,indent=2),encoding='utf-8');print(json.dumps(j));assert j['passed'],'Cropped native warp requires investigation'
