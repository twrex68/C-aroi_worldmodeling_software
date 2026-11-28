"""Measure exact artificial priority-spill gradients on the reopened geographic island charts."""
import os
from pathlib import Path
import numpy as np
import rasterio
from scipy import ndimage
from world_model.evidence.wa33.common import dispatch,POLICY,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

EV=Path(__file__).resolve().parents[1]
R=10512070.
def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    store=Path(load_json(POLICY)['destination'])
    base=load_json(EV/'is35/catalogue_r1/out/ISLANDS.json')['selected']
    cases={r['island']:r for r in base}
    checks=sorted((EV/'ir35').glob('check_r*/out/CHECK.json'))
    for receipt in checks:
        for r in load_json(receipt)['sites']:
            if r['status']=='PHYSICAL_PASS':cases[r['island']]=r
    result=[]
    for code,r in sorted(cases.items()):
        mf=load_json(store/'releases'/r['manifest'])
        with rasterio.open(store/r['terrain']) as ds:
            z=ds.read(1);aff=ds.transform
        counts=np.isfinite(z)
        with np.load(store/r['drainage']) as p:
            directions=p['directions'];flow=p['receiver']
        h,w=z.shape
        lat=aff.f+(np.arange(h)+.5)*aff.e
        hy=R*np.deg2rad(-aff.e);hx=R*np.deg2rad(aff.a)*np.cos(np.deg2rad(lat))
        cut=np.zeros_like(counts)
        for i,(dy,dx) in enumerate(directions,1):
            y,x=np.nonzero(flow==i)
            if not len(y):continue
            here=z[y,x];down=np.nan_to_num(z[y+dy,x+dx],nan=0.);dz=here-down
            distance=np.hypot(float(dy)*hy,dx*hx[y])
            # Producer grades use the midpoint pitch. Include latitude variation
            # and single-precision rounding in the reconstructed comparison.
            minfall=.00006*np.hypot(float(dy)*hy,float(dx)*np.mean(hx))
            close=np.abs(dz-minfall)<=1.05*np.spacing(here)+2.e-6
            cut[y,x]=(dz>0.)&close
        labels,num=ndimage.label(cut,np.ones((3,3),int))
        size=np.bincount(labels.ravel())[1:]
        largest=int(np.max(size)) if num else 0
        cell=r['km2']/r['samples']
        result.append(dict(island=code,release=r['manifest'],dry_area_km2=r['km2'],
            matching_spill_grade_percent=100*float(cut.sum())/int(counts.sum()),
            largest_connected_matching_area_km2=largest*cell,qualifying_components_over_1km2=int((size*cell>1.).sum()),
            source_identity=file_identity(store/r['terrain'])))
    write(args.out/'QUALITY.json',dict(status='MEASURED',sites=result,registered_referee=False,
        definition='Connected positions whose physical receiver step reproduces the constructor spill increment. A diagnostic for locating level filled floors. Native relief and the signed landform decide the treatment.'))
if __name__=='__main__':dispatch(main)
