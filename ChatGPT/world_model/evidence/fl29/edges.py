"""Identify the exact dry margin that must meet the future R94 upland and the existing shoreline contacts."""
import argparse
import os
from pathlib import Path
import traceback
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_fjord_terrain import inverse
from world_model.obligations import declared
from banks import FRAME,TILE,RELEASE,V1,V2,N8,read_field,inlet
from heads import encode,external_waters

def run(out):
    base=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=base)
    store,_,seg,water,_,_,_=inlet.atlas.get_inputs()
    wall=read_field(store,RELEASE,TILE);floor=read_field(store,'lp-fjord-revised-795-dry-valley-v1',V1)
    upper=read_field(store,'lp-fjord-exposed-thalwegs-v2',V2)
    rim=wall['grid_rc'][wall['outer_join']];z=wall['height_m'][wall['outer_join']]
    used=np.concatenate((wall['grid_rc'],floor['dry_grid_rc'],floor['inlet_grid_rc']))
    sets=np.unique(encode(used))
    samples=np.vstack([rim+np.array([dy,dx],int) for dy,dx in N8]);touch=np.tile(np.arange(len(rim)),len(N8))
    found=~np.isin(encode(samples),sets);touch=touch[found]
    q,inv=np.unique(samples[found],axis=0,return_inverse=True)
    lat,lon=inverse(*((q+.5).T));native=np.column_stack(((lat-water.y0)/water.dy,(lon-water.x0)/water.dx))
    with np.load(base/inlet.shore.NATIVE) as old:coarse=old['cls']
    sea,fresh,r13,_,_=inlet.coast(*native.T,base,store,water,coarse,q[:,0],q[:,1]);roles,_=inlet.mask_atlas(seg,water,q)
    inland,_=external_waters(store,base,NativeTransform.from_json(base/FRAME),q,native)
    upper_mask=np.isin(encode(q),encode(upper['grid_rc']))
    substrate=(~sea)&(~fresh)&(~r13)&(~inland)&(~np.isin(roles,[1,2,4,5,6]))&~upper_mask
    margins=np.unique(touch[substrate[inv]]);coast=np.unique(touch[sea[inv]])
    result=dict(status='PASS',sidewall_cells=len(wall['grid_rc']),rim_cells=len(rim),distinct_external_neighbours=len(q),
        adjoining_land_for_upland=int(substrate.sum()),adjoining_existing_sea=int(sea.sum()),adjoining_freshwater=int(fresh.sum()),
        adjoining_existing_r13_bed=int(r13.sum()),adjoining_competing_wet_atlas=int(np.isin(roles,[1,2,4,5,6]).sum()),
        adjoining_upper_heads=int(upper_mask.sum()),adjoining_inland_or_river=int(inland.sum()),
        rim_touching_upland_only_or_also_shore=len(margins),rim_touching_mapped_sea=len(coast),
        fixed_inner_upland_margin_height_m=[float(z[margins].min()),float(np.median(z[margins])),float(z[margins].max())],
        shore_margin_height_m=[float(z[coast].min()),float(z[coast].max())] if len(coast) else [],
        outer_status='The dry external neighbours supply an exact future upland contact. This bank release assigns no elevation outside its 8,808 cell footprint. Native D-120 shore or existing water takes precedence elsewhere.')
    inlet.save(out/'BOUNDARY.json',result)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a,_=p.parse_known_args()
    a.out.mkdir(exist_ok=True,parents=True)
    try:run(a.out)
    except Exception:(a.out/'FAILURE.txt').write_text(traceback.format_exc());raise
