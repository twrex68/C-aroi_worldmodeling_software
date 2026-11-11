"""Locate exact zeros in saved source and sampled grids; never mask or fill them.
REUSE CHECK: existing readback verifies finite values, which cannot distinguish
valid zero heights from undeclared missing data. This is a descriptive check.
"""
from pathlib import Path
import hashlib,json,os,sys,zipfile
import numpy as np
import rasterio
from scipy.ndimage import label
root=Path(__file__).resolve().parents[4]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cfg=read(Path(sys.argv[1]));campaign=root/cfg['campaign'];out=campaign/'out';out.mkdir();(campaign/'work').mkdir()
source=root/cfg['source'];manifest=read(source/'manifest.json');archive=source/'raw_gis_assets.zip'
assert hashlib.sha256(archive.read_bytes()).hexdigest()==manifest['archive_sha256']
tiles=[]
for row in manifest['assets']:
    with rasterio.open('/vsizip/'+archive.as_posix()+'/'+row['member']) as d:
        a=d.read(1,masked=True);valid=~np.ma.getmaskarray(a)&np.isfinite(a.data)
        tiles.append(dict(id=row['id'],nodata=d.nodata,zero_cells=int(((a.data==0)&valid).sum()),valid_cells=int(valid.sum())))
sampled=root/cfg['sampled'];report=read(sampled/'READBACK.json');grids={}
for name in ['view','support']:
    p=sampled/(name+'.npz');assert hashlib.sha256(p.read_bytes()).hexdigest()==report['grids'][name]['sha256']
    with np.load(p) as f:a=f['height_m']
    zeros=a==0;labels,n=label(zeros);counts=np.bincount(labels.ravel());counts[0]=0
    k=int(counts.argmax());iy,ix=np.nonzero(labels==k) if counts[k] else (np.array([],dtype=int),np.array([],dtype=int))
    grids[name]=dict(zero_cells=int(zeros.sum()),cells=int(a.size),zero_fraction=float(zeros.mean()),zero_components=int(n),
        largest_zero_component_cells=int(counts[k]),largest_zero_component_km2=float(counts[k])*25**2/1e6,
        largest_component_bounds_yx=[int(iy.min()),int(iy.max())+1,int(ix.min()),int(ix.max())+1] if iy.size else None)
result=dict(status='ZERO_VALUE_SEMANTICS_UNQUALIFIED',tiles=tiles,grids=grids,eligible=False,
    interpretation='Exact source zeros are finite under delivered metadata; origin and land/water meaning require independent qualification. No automatic zero mask, fill or threshold adopted.')
with (out/'READBACK.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2);f.flush();os.fsync(f.fileno())
assert read(out/'READBACK.json')==result
print(json.dumps(grids))
