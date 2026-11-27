"""Measure the edited shore footprints against the earlier registered images and native partition."""
import argparse
import json
import os
from pathlib import Path
import sys
import numpy as np
from scipy import ndimage as nd
HERE=Path(__file__).resolve().parent
FR=HERE.parent/'fr28'
sys.path.insert(0,str(FR))
from locate import NATIVE, sample, signed, water_image
from world_model.obligations import declared
from world_model.safe_io import load_json

def main(out):
    declared.require_inside('lp',[0,4750,1950,8120],root=Path(os.environ['CEAROI_ROOT']))
    with np.load(Path(os.environ['CEAROI_ROOT'])/NATIVE) as z:
        cls=z['cls']
    reg=load_json(FR/'locate_r1/out/REGISTRATION.json')
    old,red=water_image(FR/'CIRCLED.png')
    new,_=water_image(FR/'REVISED.png')
    reports=[]
    for i,m in enumerate(reg['mouths'],1):
        face=np.array(m['native_face'])
        y,x=np.mgrid[-115:116,-145:146]+face.astype(int)[:,None,None]
        points=np.column_stack((y.ravel(),x.ravel()))
        def grid(a,k):
            data=reg[k]
            pos=(points-data['native_yx_at_image_origin'])/data['native_yx_per_pixel']
            return sample(a.astype(float),pos).reshape(y.shape)
        new_d=grid(signed(new),'revised')
        old_d=grid(signed(old),'circled')
        blocked=cls[y,x]>=4
        changed=(new_d>2)&(grid(red,'circled')<.1)&(old_d< -1.3)
        label,n=nd.label(changed)
        patches=[]
        for j,sl in enumerate(nd.find_objects(label),1):
            if (label[sl]==j).sum()<9:continue
            s,t=sl
            patches.append([int(y[s.start,t.start]),int(x[s.start,t.start]),int(y[s.stop-1,t.stop-1]),int(x[s.stop-1,t.stop-1]),int((label[sl]==j).sum())])
        rec=dict(body=i,significant_water_gains=sorted(patches,key=lambda a:-a[-1])[:15],native_dry_now_water=int((blocked&(new_d>0)).sum()),
                 face_wet_margin_revised_image_px=float(new_d[115,145]),local_native_cell_face=cls[tuple(face.astype(int))].item())
        reports.append(rec)
    (out/'PROBE.json').write_text(json.dumps(reports,indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--out',type=Path,required=True)
    args,_=p.parse_known_args()
    args.out.mkdir(exist_ok=True,parents=True)
    main(args.out)
