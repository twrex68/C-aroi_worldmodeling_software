"""Reconstruct the installed P9 surface from the production restart and check tile joins."""
import os
from pathlib import Path
import numpy as np
from cearoi_native_geom_v1 import NativeTransform
from world_model.lp_river_meanders import TRANSFORM
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import cli,HERE,save
from terrain import make
from world_model.lp_plain_catchment import OFFSETS
MOVES=np.array([*OFFSETS,(0,0)],np.int32)

def run(work,out):
    root=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=root)
    receipt=load_json(HERE/'export_r1/out/PUBLISHED.json');policy=load_json(HERE.parent/'rg28/EXTERNAL_RETENTION.json')
    store=Path(policy['destination']);target=store/receipt['receipt']['manifest']
    assert file_identity(target)['sha256']==receipt['receipt']['sha256']
    release=load_json(target);index=load_json(store/receipt['summary']['catalog'])
    for rel,identity in release['files'].items():assert file_identity(store/rel)==identity
    decl=load_json(store/index['resolved_rulings']);declared.require_inside('lp',decl['native_bbox'],root=root)
    tr=NativeTransform.from_json(root/TRANSFORM)
    with np.load(store/index['source_controls']) as inputs:fields,metrics=make(inputs,decl,tr)
    seams={}
    with np.load(store/index['journal']) as expected:
        for key,value in fields.items():assert np.array_equal(value,expected[key],equal_nan=True),key
        code=expected['receiver_code']
        for size in (256,640):
            h,w=code.shape
            r,c=np.where(code<8)
            dr,dc=MOVES[code[r,c]].T
            shared=(r//size!=(r+dr)//size)|(c//size!=(c+dc)//size)
            assert shared.any()
            stage=expected['water_surface_m'];dem=expected['terrain_m']
            surface=np.where(np.isfinite(stage),stage,dem)
            drop=surface[r,c]-surface[r+dr,c+dc]
            assert (drop[shared]>0).all()
            rebuilt=np.full((h,w),np.nan)
            for y in reversed(range(0,h,size)):
                for x in reversed(range(0,w,size)):
                    window=np.s_[y:y+size,x:x+size]
                    rebuilt[window]=np.where(np.isfinite(fields['water_surface_m'][window]),
                                              fields['water_surface_m'][window],fields['terrain_m'][window])
            assert np.array_equal(rebuilt,surface,equal_nan=True)
            seams[str(size)]=dict(cross_boundary_drains=int(shared.sum()),smallest_downstream_drop_m=float(drop[shared].min()),
                                  reverse_assembly_identical=True)
    save(out/'RESTART.json',dict(status='PASS',source=receipt['receipt']['manifest'],terrain_cells=metrics['dry_cells'],
        water_cells=metrics['wet_cells'],zero_lifts=metrics['grade_lifts']==0,reproduced_fields=sorted(fields),
        exercised_tile_sizes=seams,build_from_installed_native_controls=True))

if __name__=='__main__':cli(run)
