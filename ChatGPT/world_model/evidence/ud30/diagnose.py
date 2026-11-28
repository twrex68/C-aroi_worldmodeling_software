"""Locate why the local cap interrupted the first crest-limited side-valley solve."""
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import load_json
from census import cli,HERE,EV,save
from outer_relief import extend
def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    source=load_json(HERE/'outercensus_r1/out/GEOGRAPHY.json');old=load_json(store/'restart/P9/east-shore/build.json')
    with np.load(HERE/'outercensus_r1/out/CONTROLS.npz') as inp,np.load(store/'restart/P9/east-shore/terrain.npz') as inner:
        result=extend(inp,source,NativeTransform.from_json(root/TRANSFORM),inner,old,diagnostic=True)
    save(out/'DIAGNOSIS.json',result)
if __name__=='__main__':cli(run)
