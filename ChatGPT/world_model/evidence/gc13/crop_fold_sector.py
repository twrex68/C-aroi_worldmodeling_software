"""Inspect the second mapped fold sector using retained raw pixels only."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np,rasterio
from rasterio.windows import from_bounds,Window
from rasterio.warp import transform_bounds
from PIL import Image
ap=argparse.ArgumentParser()
for k in ('root','work','out'):ap.add_argument('--'+k,type=Path,required=True)
a=ap.parse_args();a.work.mkdir();a.out.mkdir();R=a.root
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
rp=R/'ChatGPT/world_model/evidence/gc13/canterbury_r3/out/REPORT.json';r=read(rp)
rr=[v for v in r['windows'] if v['component']==232];assert len(rr)==3
b=[min(v['bounds'][0] for v in rr)-1000,min(v['bounds'][1] for v in rr)-1000,max(v['bounds'][2] for v in rr)+1000,max(v['bounds'][3] for v in rr)+1000]
src=next(x for x in r['inputs'] if x['path'].endswith('canterbury_linz_2024.tif'));p=R/src['path'];assert sha(p)==src['sha256']
with rasterio.open(p) as ds:
    b=transform_bounds(r['crs'],ds.crs,*b,densify_pts=21);w=from_bounds(*b,ds.transform).round_offsets().round_lengths().intersection(Window(0,0,ds.width,ds.height))
    rgb=ds.read([1,2,3],window=w);out=a.out/'component_232_raw.png';Image.fromarray(np.moveaxis(rgb,0,-1)).save(out)
    info=dict(source=src,structure_report_sha256=sha(rp),component=232,windows=3,fold_crossing_windows=2,image_crs=ds.crs.to_string(),
        window=[w.col_off,w.row_off,w.width,w.height],transform=list(ds.window_transform(w))[:6],shape=list(rgb.shape),
        path=out.relative_to(R).as_posix(),sha256=sha(out),raw_pixel_sha256=hashlib.sha256(rgb.tobytes()).hexdigest(),qualified=False)
(a.out/'REPORT.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
