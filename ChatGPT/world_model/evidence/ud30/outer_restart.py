"""Rebuild the outer hills from production input and compare the physical drainage and relief."""
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import cli,HERE,EV,save
from outer_relief import extend

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    result=load_json(sorted(HERE.glob('outerexport_r*/out/PUBLISHED.json'))[-1])
    release=store/result['receipt']['manifest'];assert file_identity(release)['sha256']==result['receipt']['sha256']
    doc=load_json(release)
    for key,ident in doc['files'].items():assert file_identity(store/key)==ident
    index=load_json(store/doc['summary']['catalog'])
    src=load_json(store/'restart/P9/upper-hills/geography.json');base=load_json(store/'restart/P9/east-shore/build.json')
    declared.require_inside('lp',src['native_bbox'],root=root)
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(store/index['native_controls']) as z,np.load(store/'restart/P9/east-shore/terrain.npz') as parent:
        fields,meta=extend(z,src,tr,parent,base)
    with np.load(store/index['restart']) as original:
        for name,array in fields.items():
            assert np.array_equal(array,original[name],equal_nan=True),name
    assert meta['added_dry']==doc['summary']['dry_samples']
    save(out/'RESTART.json',dict(status='PASS',release=result['receipt']['manifest'],verified_fields=sorted(fields),
        rebuilt_dry_samples=meta['added_dry'],intact_inner_rim=meta['shared_rim'],active_mosaic=index['all_p9_terrain']))
if __name__=='__main__':cli(run)
