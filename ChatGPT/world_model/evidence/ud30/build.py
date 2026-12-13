"""Construct the full fine P9 river and valley with original summit and coast inputs."""
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from terrain import make
from census import cli,HERE,save

def run(work,out):
    import sys
    root=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=root)
    folder=HERE/'census_r1/out';p=load_json(folder/'GEOGRAPHY.json')
    declared.require_inside('lp',p['native_bbox'],root=root)
    blob=folder/'CONTROLS.npz';assert p['controls']==file_identity(blob)
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(blob) as z:
        # Separate coarser fixtures exercise the complete stream and drainage before fine construction.
        trials=[]
        for resolution in (180.,100.):
            _,result=make(z,p,tr,resolution,half_width=2400.)
            trials.append(result)
        fields,result=make(z,p,tr)
    journal=out/'TERRAIN.npz'
    np.savez_compressed(journal,**fields)
    save(out/'BUILD.json',dict(status='BUILT',**result,inputs=p,fixtures=trials,terrain=file_identity(journal),
        implementation={f:file_identity(HERE/f) for f in ('terrain.py','census.py','build.py')}))

if __name__=='__main__':cli(run)
