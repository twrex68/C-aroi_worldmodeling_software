"""Refine the saved valley walls at the inherited age and refresh finite-water storage."""
import importlib.util
import json
import sys
import subprocess
from pathlib import Path
import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, gaussian_filter, laplace
HERE=Path(__file__).resolve().parent
LEGACY=HERE.parent/'c00309'
sys.path.insert(0,str(LEGACY))
from last_two import read_checkpoint,publish,partition,declared,write,dispatch,file_identity,hydraulic_witnesses
from spill_cache import CachedPartition
from world_model import terrain_basins
L=HERE.parent.parent/'loop'
sys.path.insert(0,str(L/'canyon_references'))
def read(p):return json.loads(p.read_bytes())
def trace(rec,ports,head):
    result=[];seen=set();n=int(head)
    while n not in seen:
        result.append(n);seen.add(n)
        if ports.flat[n] or rec[n]==n:break
        n=int(rec[n])
    return np.array(result)
def main(a):
    assert declared.record()['declaration']['no_world_region']
    parent=HERE.parent/'c00810/candidate_r2/out'
    latest='LATEST-COMPLETE-50m.npz'
    plan=read(HERE/'FIX.json')
    identity=file_identity(parent/latest)
    steps=read(parent/'STEPS.json')
    assert identity==steps[-1]['checkpoint']['identity'] and identity['sha256']==plan['parent_sha']
    spec=importlib.util.spec_from_file_location('world_model.cached_candidate_basins',LEGACY/'cached_basins.py')
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    partition.WaterPartition=CachedPartition
    terrain_basins.fill_spill=mod.fill_spill
    model,state=read_checkpoint(parent/latest)
    assert model.time_years==108000 and state['completed_updates']==24
    z=model.surface_m.copy()
    rec=model.hydraulic_receiver.ravel().copy()
    heads=read(L/'shadow_replay/C-006/CONTROLS.json')['heads']
    principals=[int((y+3200)//50*z.shape[1]+(32900+3200)//50) for y in (18100,23700)]
    witness={h:trace(rec,model.outlets,h) for h in heads+principals}
    # A repeat unsupplied fill/spill pass on the unedited C-005 parent changes
    # eight registered routes. At constant age keep its actual pond/spill state.
    # Protect every spill path through its terminal, including its dry outlet reach.
    raw_parent=mod._raw_basins(z,model.outlets)[0]
    special=(raw_parent!=rec)
    locked=special.copy()
    for donor in mod._downstream_order(rec):
        if locked[donor]:locked[rec[donor]]=True
    guard=model.fixed.copy()|model.outlets|np.isfinite(model.water_stage_m)|locked.reshape(z.shape)
    guard[515:561,384]=True
    for path in witness.values():guard.flat[path]=True
    guard=binary_dilation(guard,structure=np.ones((3,3),bool),iterations=2)
    with np.load(LEGACY/'candidate_r1/out/JUNCTION.npz') as j:
        wall=(j['cap']-j['source_bed']>8)&~model.fixed&~j['corridor']
    core=np.s_[64:-64,64:-64]
    interior=np.zeros_like(wall);interior[core]=True;wall &= interior
    editable=wall&~guard
    w=np.clip(distance_transform_edt(editable)/4,0,1)
    from world_model.canyon_gullies import contributing_cells, gully_redistribution
    order=mod._downstream_order(rec)
    area=contributing_cells(rec,order).reshape(z.shape)
    principal=np.zeros(rec.size,dtype=bool)
    for h in principals:
        principal[witness[h]]=True
    for n in order[::-1]:
        principal[n] |= principal[rec[n]]
    cases=[]
    for floor in [1,2,3,4,6,8,12,16,24]:
        eligible=(wall & (w>0) & (area>=floor)).ravel()
        length=np.zeros(rec.size,dtype=np.int32)
        for n in order[::-1]:
            if eligible[n]:
                length[n]=1+(length[rec[n]] if rec[n]!=n else 0)
        cases.append(dict(area_floor=floor,cells=int(eligible.sum()),longest=int(length.max()),feeding=int((eligible&principal).sum()),dry_samples=int((wall & ~np.isfinite(model.water_stage_m) & (area>=floor)).sum())))
    write(a.out/'NATIVE.json',cases)
if __name__=='__main__':dispatch(main)
