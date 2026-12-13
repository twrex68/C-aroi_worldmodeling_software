"""Inspect the middle of three installed 50 m plain strips under the same raking light."""
import argparse
import json
import os
from pathlib import Path
import traceback

import numpy as np
from PIL import Image
import rasterio

from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def main(out):
    data=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')['destination'])
    boxes=load_json(HERE/'QUALITY_SOURCES.json')['plain_batches']
    manifest=load_json(store/boxes[next(reversed(boxes))])
    index=manifest['summary']['catalog']
    assert file_identity(store/index)==manifest['files'][index]
    sites=load_json(store/index)
    chosen={}
    for s in sites:
        chosen.setdefault(s['block'],s)
    results=[]
    for name,s in chosen.items():
        path=store/s['terrain']
        assert file_identity(path)==manifest['files'][s['terrain']]
        with rasterio.open(path) as source:
            z=source.read(1)
            assert np.isfinite(z).all()
            h,w=z.shape
            width=min(600,w-2)
            left=(w-width)//2
            clip=z[:,left-1:left+width+1]
            lat=source.transform.f+source.transform.e*(.5+np.arange(h))
            dx=10512070*np.deg2rad(source.transform.a)*np.cos(np.radians(lat))[:,None]
            dy=10512070*np.deg2rad(-source.transform.e)
            gx=np.gradient(clip,axis=1)/dx
            gy=np.gradient(clip,axis=0)/dy
            # At a real 1:1 scale these metre-relief plains have very soft contrast.
            # This lighting deliberately amplifies slopes so numerical banding is visible.
            illumination=(.579228*gx*15.-.579228*gy*15.+.573576)/np.sqrt(1.+(15*gx)**2+(15*gy)**2)
            light=1.+2.3*(illumination[:,1:-1]-.573576)
            color=np.clip(light[:,:,None]*np.array([173,175,147]),0,255).astype('uint8')
            png=out/('plain-'+name.replace('/','-')+'.png')
            Image.fromarray(color).save(png)
            with Image.open(png) as saved:np.testing.assert_array_equal(np.asarray(saved),color)
            results.append(dict(block=name,physical=s['terrain'],source=file_identity(path),pixels_yx=list(color.shape[:2]),
                           range_m=[float(clip.min()),float(clip.max())],fine_m=[float(dy),float(dx.mean())],png=png.name))
    (out/'PLAIN.json').write_text(json.dumps(dict(status='PASS',vertical_exaggeration=15.,sites=results),indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:main(a.out)
    except Exception:
        (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
