"""Copy verified pilot products and prepare cross-reader expectations for ArcGIS."""
import json
from pathlib import Path
import shutil
import hashlib
import numpy as np
import rasterio

ROOT=Path(__file__).resolve().parent
SOURCE=ROOT/'outputs_v2'
OUT=ROOT/'arcgis_pro_20261003_v1'
if OUT.exists():
    raise FileExistsError(OUT)
OUT.mkdir()
shutil.copytree(SOURCE,OUT/'data')
(OUT/'expected').mkdir()
manifest=json.loads((SOURCE/'PRODUCT_MANIFEST.json').read_text(encoding='utf-8'))
records=[]
for item in manifest['products']:
    old=Path(item['path'])
    relative=old.relative_to(SOURCE)
    path=OUT/'data'/relative
    if hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:
        raise ValueError('Copy hash mismatch')
    with rasterio.open(path) as ds:
        a=ds.read(1)
        mask=ds.read_masks(1)>0
        expected=OUT/'expected'/(path.stem+'.npz')
        np.savez_compressed(expected,values=a,mask=mask)
        points=set((int(y),int(x)) for y in np.linspace(16,ds.height-17,3)
                   for x in np.linspace(16,ds.width-17,3))
        for condition in [mask,~mask,mask&(a==0),mask&(a<0),mask&(a==254),mask&(a==255)]:
            candidates=np.argwhere(condition)
            if len(candidates):
                points.add(tuple(map(int,candidates[len(candidates)//2])))
        controls=[]
        for y,x in sorted(points):
            wx,wy=ds.transform*(x+.5,y+.5)
            controls.append({'row':y,'col':x,'x':wx,'y':wy,
                             'expected':float(a[y,x]) if mask[y,x] else None,
                             'valid':bool(mask[y,x])})
        records.append({'relative':relative.as_posix(),'path':str(path),'sha256':item['sha256'],
                        'expected':str(expected),'shape':list(a.shape),'dtype':str(a.dtype),
                        'bounds':list(ds.bounds),'rotated':ds.transform.b!=0 or ds.transform.d!=0,
                        'controls':controls})
(OUT/'INPUTS.json').write_text(json.dumps({'source':str(SOURCE),'rasters':records},indent=2),encoding='utf-8')
print(f'Prepared {len(records)} ArcGIS test copies in {OUT}')
