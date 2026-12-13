"""Connect the entire signed P9 hill footprint, with the lower valley held at its installed terrain."""
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import cli,HERE,save
from outer_relief import extend,fixtures

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    proofs=fixtures()
    policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json');store=Path(policy['destination'])
    replay=load_json(HERE/'verify_r2/out/RESTART.json');assert replay['status']=='PASS'
    receipt=load_json(store/replay['source']);idx=load_json(store/receipt['summary']['catalog'])
    src=HERE/'outercensus_r1/out/GEOGRAPHY.json';p=load_json(src);blob=src.parent/'CONTROLS.npz'
    assert p['controls']==file_identity(blob) and p['eligible_original_source_cells']==274
    declared.require_inside('lp',p['native_bbox'],root=root)
    b0=load_json(store/'restart/P9/east-shore/build.json')
    original=store/idx['journal'];assert file_identity(original)==b0['terrain']
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(blob) as z,np.load(original) as inner:
        fields,meta=extend(z,p,tr,inner,b0)
    output=out/'HILLS.npz'
    np.savez_compressed(output,**fields)
    save(out/'OUTER.json',dict(status='BUILT',**meta,fixtures=proofs,source_controls=file_identity(src),
        lower_valley_journal=file_identity(original),source_native_release=replay['source'],result=file_identity(output),
        implementation={q:file_identity(HERE/q) for q in ('outer.py','outer_relief.py','outer_census.py','census.py')}))

if __name__=='__main__':cli(run)
