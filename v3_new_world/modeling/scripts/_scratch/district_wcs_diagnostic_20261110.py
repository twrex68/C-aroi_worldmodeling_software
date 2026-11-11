"""Read retained WCS headers and numeric distributions without fetching or rewriting."""
from pathlib import Path
import json,hashlib
import rasterio
import numpy as np
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_wcs_diagnostic_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir();results=[]
for campaign,ident in [('district_spain_samples_20261110','tierra_de_campos'),('district_spain_samples_20261110','tenerife'),('district_estonia_samples_20261110','saaremaa')]:
    p=B/f'{campaign}/out/{ident}_0_0/response.bin'
    with rasterio.open(p) as ds:
        a=ds.read(1);valid=np.isfinite(a)&(a!=ds.nodata)
        results.append(dict(id=ident,path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(p.read_bytes()).hexdigest(),crs=ds.crs.to_wkt(),epsg=ds.crs.to_epsg(),res=list(ds.res),transform=list(ds.transform),shape=list(ds.shape),dtype=ds.dtypes[0],nodata=ds.nodata,valid=int(valid.sum()),min=float(a[valid].min()),max=float(a[valid].max()),unique=len(np.unique(a[valid])),non_integer=int(np.count_nonzero(a[valid]!=np.round(a[valid]))),tags=ds.tags()))
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8');print(json.dumps([{k:r[k] for k in ['id','epsg','res','dtype','nodata','min','max','unique','non_integer']} for r in results]))
