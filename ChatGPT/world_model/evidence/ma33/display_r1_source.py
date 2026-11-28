"""Package the native F2 relief beside verified numerical terrain for ArcGIS inspection."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile
import traceback

import numpy as np
import rasterio
from rasterio.enums import ColorInterp
from PIL import Image
from render_relief import render
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def prepare(work,out):
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    plan=load_json(HERE/'INSPECTION_COMPARAND.json')
    source=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])/plan['terrain']
    terrain_id=file_identity(source)
    folder=root/'LP-review-data/ArcGIS'/('LP-F2-fjord-and-bay-'+terrain_id['sha256'][:10])
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=work) as temp:
        local=Path(temp)
        png=local/'LP-F2 shaded relief.png'
        result=render(local,plan,png.name)
        assert result['unsupported']==0 and result['identity']==terrain_id,result
        rgb=local/'LP-F2 shaded relief.tif'
        with Image.open(png) as img:
            colors=np.asarray(img)[:,:,:3].transpose(2,0,1)
        with rasterio.open(source) as src:
            profile=src.profile
            profile.update(count=3,dtype='uint8',nodata=None,predictor=2,photometric='RGB')
            with rasterio.open(rgb,'w',**profile) as dst:
                dst.write(colors)
                dst.colorinterp=(ColorInterp.red,ColorInterp.green,ColorInterp.blue)
            h=src.read(1).astype(float)
            assert np.isfinite(h).all() and np.all(h!=src.nodata)
            stats=dict(min=float(h.min()),max=float(h.max()),mean=float(h.mean()),stddev=float(h.std()),nsamples=int(h.size))
        with rasterio.open(rgb) as saved:
            np.testing.assert_equal(saved.read(),colors)
        outputs=[(png,png.name),(rgb,rgb.name),(source,'LP-F2 terrain and stage.tif')]
        for infile,name in outputs:
            dest=folder/name
            if not dest.exists():
                with tempfile.TemporaryDirectory(dir=folder) as d:
                    candidate=Path(d)/name
                    shutil.copyfile(infile,candidate)
                    assert file_identity(candidate)==file_identity(infile)
                    os.replace(candidate,dest)
            assert file_identity(dest)==file_identity(infile)
    (out/'LAYERS.json').write_text(json.dumps(dict(status='PASS',folder=str(folder),terrain=outputs[-1][1],
          png=str(folder/png.name),rgb=rgb.name,source=plan,statistics=stats,native=terrain_id,
          dry=result['dry'],wet=result['wet']),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('work','out'):p.add_argument('--'+key,type=Path,required=True)
    a,_=p.parse_known_args()
    a.work.mkdir(exist_ok=True,parents=True)
    a.out.mkdir(exist_ok=True,parents=True)
    try:prepare(a.work,a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
