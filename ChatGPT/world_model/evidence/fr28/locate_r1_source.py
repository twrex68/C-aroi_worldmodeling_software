"""Register both maps by their coastlines. Measure local edits at the two independent R13 faces."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import least_squares
from world_model.obligations import declared
from world_model.safe_io import file_identity

HERE = Path(__file__).resolve().parent
BOX = [0, 4750, 1950, 8120]
NATIVE = 'v3_new_world/modeling/intermediates/rf1/partition_20260924_v17d_lp/lp_partition.npz'

def water_image(path):
    rgb = np.array(Image.open(path).convert('RGB')).astype('int16')
    r, g, b = rgb.transpose(2, 0, 1)
    return (b-r>70) & (b-g>24) & (r<160), (r>200) & (g<85) & (b<85)

def coords(points, fit):
    return points * fit[:2] + fit[2:]

def sample(grid, points, order=1):
    return nd.map_coordinates(grid, points.T, order=order, mode='nearest')

def signed(water):
    return nd.distance_transform_edt(water) - nd.distance_transform_edt(~water)

def register(path, water, native_signed, start):
    # Use points from the coastline throughout the image. Hold out alternating spatial tiles.
    edge = water ^ nd.binary_erosion(water)
    y, x = np.nonzero(edge)
    valid = (y>12) & (x>25) & (y<water.shape[0]-9) & (x<water.shape[1]-9)
    points = np.column_stack((y[valid],x[valid]))[::3]
    train = ((points[:,0]//100+points[:,1]//100)%2)==0
    def residual(params):
        return sample(native_signed,coords(points[train],params)-BOX[:2])
    fit=least_squares(residual,start,x_scale=[.5,.5,500,1000],loss='soft_l1',f_scale=2,max_nfev=150).x
    hold = abs(sample(native_signed,coords(points[~train],fit)-BOX[:2]))
    yy,xx=np.mgrid[20:water.shape[0]-10:8,30:water.shape[1]-10:8]
    pos=np.column_stack((yy.ravel(),xx.ravel()))
    test=(pos[:,0]//100+pos[:,1]//100)%2==1
    p=pos[test]
    agreement=np.mean((sample(native_signed,coords(p,fit)-BOX[:2])>0)==water[tuple(p.T)])
    return fit,dict(sha256=file_identity(path)['sha256'],native_yx_per_pixel=fit[:2].tolist(),
        native_yx_at_image_origin=fit[2:].tolist(),validation_points=len(p),water_land_agreement=float(agreement),
        heldout_coast_median_error_native=float(np.median(hold)),heldout_coast_p90_error_native=float(np.percentile(hold,90)))

def main(out):
    declared.require_inside('lp',BOX,root=Path(os.environ['CEAROI_ROOT']))
    with np.load(Path(os.environ['CEAROI_ROOT'])/NATIVE) as z:
        cls=z['cls'][BOX[0]:BOX[2],BOX[1]:BOX[3]]
    nat=signed(cls<4)
    maps=[]
    for name,start in [('CIRCLED',[1.68,1.7,132,5070]),('REVISED',[1.49,1.49,150,5110])]:
        path=HERE/(name+'.png')
        water,red=water_image(path)
        fit,report=register(path,water,nat,start)
        maps.append((water,red,fit,report))
    old,red,fo,ro=maps[0]
    new,_,fn,rn=maps[1]
    lbl,n=nd.label(red)
    components=sorted(nd.find_objects(lbl),key=lambda s:-((s[0].stop-s[0].start)*(s[1].stop-s[1].start)))[:2]
    rects=sorted([(s[0].start,s[1].start,s[0].stop,s[1].stop) for s in components])
    mouths=json.loads((HERE.parent/'ss28/build_r2/out/BUILD.json').read_bytes())['mouths']
    result=[]
    for m,rect in zip(mouths,rects,strict=True):
        face=np.array(m['outlet_face_yx'])
        oldpoint=(face-fo[2:])/fo[:2]
        newpoint=(face-fn[2:])/fn[:2]
        rec=dict(body=m['body'],native_face=face.tolist(),circled_face_image_yx=oldpoint.tolist(),
            circle_bounds_yxyx=rect,revised_face_image_yx=newpoint.tolist(),face_inside_circle_bounds=bool(
                np.all(oldpoint>=rect[:2]) and np.all(oldpoint<rect[2:])))
        result.append(rec)
    out.mkdir(exist_ok=True,parents=True)
    (out/'REGISTRATION.json').write_text(json.dumps(dict(circled=ro,revised=rn,mouths=result),indent=2)+'\n')
    assert min(ro['water_land_agreement'],rn['water_land_agreement'])>.97,(ro,rn)
    assert all(r['face_inside_circle_bounds'] for r in result),result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    main(args.out)
