"""Compare each revised-shore mixed footprint against the authored map and existing numerical contacts."""
import os
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'fa33'))
import numpy as np
import rasterio
from rasterio.transform import from_origin
from build import SIZE,HALO,NO,STORE,MASTER,previous,HERE
from fine import FineGeography
from sites import save,dispatch,signed_profiles
from shore import RevisedShore
from world_model.obligations import declared
from world_model.safe_io import load_json

def run(a):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    geo=FineGeography(root,signed_profiles());shore=RevisedShore(geo)
    source=load_json(Path(__file__).resolve().parent/'audit_r2/out/DOMAINS.json')
    records=[]
    with rasterio.open(STORE/MASTER) as ds:
        for site in source['records']:
            controls=site['native_halo_core']
            if not (controls['opening_1'][0] or controls['opening_2'][0]):continue
            by,bx=site['tile'];aff=from_origin((bx*SIZE-HALO)*50.,-(by*SIZE-HALO)*50.,50.,50.)
            shape=(SIZE+2*HALO,)*2
            data=previous(ds,aff,shape);land,detail=geo.d110.window(aff,shape)
            cover,mapped,weight=shore.classify(aff,shape);wet=data[1]!=NO;known=data[0]!=NO
            core=np.zeros(shape,bool);core[HALO:-HALO,HALO:-HALO]=True
            fields={}
            for name,t in [('halo',cover),('core',cover&core),('drawn_core',core&(weight>=1.))]:
                fields[name]=dict(covered=int(t.sum()),prior_dry_now_drawn_wet=int((t&known&~wet&mapped).sum()),
                    prior_wet_now_drawn_dry=int((t&wet&~mapped).sum()),required_wet_without_bed=int((t&~known&mapped).sum()),
                    drawn_dry_without_elevation=int((t&~known&~mapped).sum()),
                    drawn_wet_outside_native_district_on_land=int((t&mapped&land&~detail).sum()))
            records.append(dict(tile=site['tile'],**fields))
    save(a.out/'SHORE.json',dict(status='PASS',records=records,registry=declared.record()['registry_sha256']))
if __name__=='__main__':
    dispatch(run)
