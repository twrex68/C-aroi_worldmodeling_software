"""Render northern terrain at native pitch with the approved lighting and colours."""
import argparse
import json
import os
import traceback
from pathlib import Path

import numpy as np
import rasterio
from PIL import Image
from scipy import ndimage
from world_model.obligations import declared
from world_model.safe_io import file_identity, load_json

HERE = Path(__file__).resolve().parent
EV = HERE.parent


def render(out, plan, name):
    store = Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    release = load_json(store/plan['release'])
    path = store/plan['terrain']
    assert file_identity(path) == release['files'][plan['terrain']]
    with rasterio.open(path) as src:
        bed, stage = src.read()
        assert src.transform.a == 50. and src.transform.e == -50.
        wet = (stage != src.nodata) & np.isfinite(stage)
        dry = (bed != src.nodata) & np.isfinite(bed) & ~wet
        assert dry.any() or wet.any()
    rgb = np.zeros((*bed.shape,4),dtype=np.uint8)
    land = [[190,188,154],[169,170,138],[146,153,125],[143,143,124],[160,154,138],[187,179,160],[218,211,191]]
    sea = [[177,215,202],[133,196,191],[89,164,174],[58,133,153],[39,106,132],[28,83,114],[21,65,94]]
    for mask,heights,stops,colours in [(wet,-bed,[0,10,30,55,80,105,130],sea),(dry,bed,[0,80,200,330,500,675,900],land)]:
        if not mask.any():continue
        fill = bed[tuple(ndimage.distance_transform_edt(~mask,return_distances=False,return_indices=True))]
        dy,dx = np.gradient(fill,50.,50.)
        light = (.42*dx+.57*dy+.70)/np.sqrt(1+dx*dx+dy*dy)
        brightness = np.clip(1+.64*(light-.70),.58,1.27)
        for k in range(3):
            colour=np.interp(heights[mask],stops,np.asarray(colours)[:,k])*brightness[mask]
            rgb[:,:,k][mask]=np.clip(colour,0,255).astype(np.uint8)
        rgb[:,:,3][mask]=255
    Image.fromarray(rgb).save(out/name)
    with Image.open(out/name) as reopened:
        np.testing.assert_array_equal(np.asarray(reopened),rgb)
    report=dict(source=plan,identity=file_identity(path),pixels=[src.width,src.height],
                dry=int(dry.sum()),wet=int(wet.sum()),unsupported=int((~(dry|wet)).sum()),
                native_metres_per_pixel=50,shaded_relief=name,rendered=file_identity(out/name))
    return report



def main():
    import sys
    sys.path.insert(0,str(HERE.parent/'fa33'))
    from sites import dispatch,save
    def run(a):
        declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
        sources=sorted(HERE.glob('join_r*/out/BUILT.json'),key=lambda f:int(f.parents[1].name.split('_r')[-1]),reverse=True)
        by_tile={}
        for f in sources:
            for rec in load_json(f)['products']:
                if rec['dry_valley_795'] or rec.get('registered_shore'):by_tile.setdefault(tuple(rec['tile']),rec)
        reports={}
        for rc,rec in by_tile.items():
            name='D121-valley-and-uplands.png' if rc==(-98,67) else 'R13-'+str(rc[0])+'-'+str(rc[1])+'.png'
            reports[str(rc)]=render(a.out,dict(**rec,release=rec['staged_release']),name)
        save(a.out/'VIEW.json',reports[str((-98,67))]);save(a.out/'VIEWS.json',reports)
    dispatch(run)
if __name__=='__main__':
    main()
