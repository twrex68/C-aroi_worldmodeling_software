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
    parent=HERE.parent/'c00509/candidate_r1/out'
    latest='LATEST-COMPLETE-50m.npz'
    plan=read(HERE/'PLAN.json')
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
    guard=model.fixed.copy()|model.outlets|np.isfinite(model.water_stage_m)
    guard[515:561,384]=True
    for path in witness.values():guard.flat[path]=True
    guard=binary_dilation(guard,structure=np.ones((3,3),bool),iterations=2)
    with np.load(LEGACY/'candidate_r1/out/JUNCTION.npz') as j:
        wall=(j['cap']-j['source_bed']>8)&~model.fixed&~j['corridor']
    core=np.s_[64:-64,64:-64]
    interior=np.zeros_like(wall);interior[core]=True;wall &= interior
    editable=wall&~guard
    w=np.clip(distance_transform_edt(editable)/4,0,1)
    # Band-limited, mean-free redistribution. Keep the residual at wavelengths
    # shorter than the inner Gaussian. A single amplitude respects the detail floor.
    shift=gaussian_filter(z,6.)-gaussian_filter(z,1.7)
    shift=w*(shift-np.sum(w*shift)/np.sum(w))
    def measures(surface):
        return dict(wall_curvature_m=float(np.mean(abs(laplace(gaussian_filter(surface,1.2)))[wall])),
                    fine_detail_p90_m=float(np.percentile(abs(surface-gaussian_filter(surface,.75))[wall],90)),
                    longest_gentle_m=350.)
    before=measures(z)
    for factor in [1.,.9,.8,.7,.6,.5,.4,.3,.2,.1]:
        after=measures(z+factor*shift)
        if after['fine_detail_p90_m']>=before['fine_detail_p90_m']*.9:break
    assert after['wall_curvature_m']<before['wall_curvature_m']
    model.bedrock_m+=factor*shift
    np.testing.assert_array_equal(model.surface_m[guard],z[guard])
    model.refresh_water()
    new=model.surface_m
    paths_after={h:trace(model.hydraulic_receiver.ravel(),model.outlets,h) for h in witness}
    changed=[h for h in witness if not np.array_equal(witness[h],paths_after[h])]
    routes=hydraulic_witnesses(model)
    bench=lambda v:max([0]+[len(seg)*50 for seg in ''.join('1' if abs(d)<=10 else ' ' for d in np.diff(v[515:561,384])).split()])
    assert bench(z)==bench(new)==350 and all(r['reaches_west_receiver'] for r in routes)
    after=measures(new)
    write(a.out/'BUILD.json',dict(factor=factor,changed_cells=int(np.count_nonzero(z!=new)),protected_cells=int(guard.sum()),
          before=before,after=after,changed_witness_paths=changed,routes=routes,solid_residual_m3=model.check(),
          zero_time_refinement=True,age=model.time_years,source=identity))
    receipt=publish(model,a.out/latest,completed_updates=state['completed_updates'],rng_state=state['wall_rng_state'],inputs_identity=file_identity(HERE/'PLAN.json'))
    steps[-1]['parent_evolution_checkpoint']=steps[-1]['checkpoint']
    steps[-1]['checkpoint']=receipt
    steps[-1]['post_update_refinement']='C-008 same-age mass-balanced wall rounding; new zero-rain hydraulic solve.'
    write(a.out/'STEPS.json',steps)
    np.savez_compressed(a.out/'SURFACES.npz',baseline=z[core],candidate=new[core])
    write(a.out/'CLAIMS.json',dict(candidate='C-008',changed=plan['change'],expect_visible=[{'where':'Native canyon walls along both principal branches','what':plan['visible']}],
          expect_measured=[dict(measure=k,parent=v,candidate=after[k]) for k,v in before.items()],protected_kept=plan['protected'],
          not_claimed='Final canyon quality, new elapsed age, or renewed last-interval discharge.'))
    subprocess.run([read(LEGACY/'LAST-TWO.json')['gis_python'],'-B',str(HERE/'render.py'),str(a.out)],check=True)
if __name__=='__main__':dispatch(main)

