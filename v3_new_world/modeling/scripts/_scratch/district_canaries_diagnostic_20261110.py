"""Explain failed Canary readback from immutable WCS responses."""
from pathlib import Path
import json,hashlib
import numpy as np
import rasterio
ROOT=Path(__file__).resolve().parents[4];B=ROOT/'ChatGPT/world_model/evidence/LP_R04_20261025';OUT=B/'district_canaries_diagnostic_20261110/out';OUT.mkdir();OUT.with_name('work').mkdir();results=[]
for ident in ['tenerife','la_palma','gran_canaria']:
    j=json.loads((B/f'district_spain_samples_20261110/out/{ident}.READBACK.json').read_text(encoding='utf-8'));tiles=[]
    for t in j['tiles']:
        p=B/'district_spain_samples_20261110/out'/t['id']/'response.bin'
        if not p.exists():continue
        try:
            with rasterio.open(p) as ds:
                a=ds.read(1);invalid=a[(a<-1000)|(a>9000)];values,counts=np.unique(invalid,return_counts=True)
                tiles.append(dict(id=t['id'],dtype=ds.dtypes[0],epsg=ds.crs.to_epsg(),shape=list(ds.shape),bounds=list(ds.bounds),requested=t['requested_bounds'],max_bounds_error_m=float(np.max(np.abs(np.array(ds.bounds)-t['requested_bounds']))),invalid_count=invalid.size,invalid_unique=len(values),invalid_values_head=values[:16].tolist(),invalid_values_tail=values[-16:].tolist(),sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
        except Exception as exc:tiles.append(dict(id=t['id'],failure=str(exc)))
    results.append(dict(id=ident,tiles=tiles))
(OUT/'REPORT.json').write_text(json.dumps(dict(results=results,layouts=0,terrain_attempts=0),indent=2),encoding='utf-8')
