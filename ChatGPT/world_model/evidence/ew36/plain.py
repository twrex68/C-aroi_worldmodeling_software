"""Apply the accepted level-plain terrain on the precise parcel in the numeric environment."""
import json,sys,os
from pathlib import Path
import numpy as np
from world_model.evidence.la33.location import EV
from world_model.safe_io import load_json,file_identity
from world_model.obligations import declared
from world_model.evidence.le34.east import construct
from world_model.evidence.la33.alluvium import deposits
from world_model.lp_district_window import INPUTS,grid_window
from world_model.lp_river_meanders import TRANSFORM,TRANSFORM_SHA
from cearoi_native_geom_v1 import NativeTransform

if __name__=='__main__':
    folder=Path(sys.argv[1]);site=load_json(folder/'site.json')
    declared.require_inside('lp',site['owner'],root=Path(os.environ['CEAROI_ROOT']))
    source=site['source'];packet=Path('F:/LP-terrain')/source['blob'];assert file_identity(packet)==source['identity']
    with np.load(packet) as f:z,fr,dx,dy,metrics,scale=construct(site,f['land_height_m'],f['latitude'])
    np.save(folder/'ordinary.npy',z);(folder/'plain.json').write_text(json.dumps(dict(windows=metrics,scale=scale,frame=fr),indent=2))
    root=Path(os.environ['CEAROI_ROOT']);tr=NativeTransform.from_json(root/TRANSFORM);pp,sha=INPUTS['partition'];assert file_identity(root/pp)['sha256']==sha and file_identity(root/TRANSFORM)['sha256']==TRANSFORM_SHA
    bbox=[2318,7115,2344,7145];declared.require_inside('lp',bbox,root=root)
    np.savez_compressed(folder/'region.npz',cls=grid_window(root/pp,'cls',bbox),lid=grid_window(root/pp,'lake_id',bbox),bbox=bbox,origin=tr.latlon(0,0),step=np.array(tr.latlon(1,1))-tr.latlon(0,0))
