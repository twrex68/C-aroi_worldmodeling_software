"""Run a late-stage material-dependent slope adjustment on the shared C-003 history."""
from pathlib import Path
import sys
import importlib.util
import json
import gc
import subprocess
import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'c00309'
sys.path.insert(0,str(PARENT))
from last_two import (read_checkpoint, wall_step, focus_field, reconcile, publish,
                      hydraulic_witnesses, structure, partition, declared, write,
                      dispatch, file_identity, loop, require)
from spill_cache import CachedPartition
from world_model import terrain_basins


def read(p):
    return json.loads(p.read_bytes())


def main(a):
    assert declared.record()['declaration']['no_world_region']
    settings=read(HERE/'PLAN2.json')
    frozen=read(PARENT/'LAST-TWO.json')
    for group in ('sources','rulings'):
        for name, ident in frozen[group].items():
            require(a.root/name,ident)
    for name,ident in settings['inputs'].items():
        require(a.root/name,ident)
    spec=importlib.util.spec_from_file_location('world_model.cached_candidate_basins',PARENT/'cached_basins.py')
    mod=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=mod
    spec.loader.exec_module(mod)
    partition.WaterPartition=CachedPartition
    terrain_basins.fill_spill=mod.fill_spill
    start=PARENT/'candidate_r2/out'
    latest='LATEST-COMPLETE-50m.npz'
    model, meta=read_checkpoint(start/latest)
    steps=read(start/'STEPS.json')
    reference=read(PARENT/'finish_r4/out/STEPS.json')
    assert steps==reference[:20] and steps[-1]['checkpoint']['identity']==file_identity(start/latest)
    assert meta['completed_updates']==20 and model.time_years==90000
    assert meta['inputs_identity']==file_identity(PARENT/'RESUME-INPUTS.json')
    rng=np.random.default_rng(17)
    assert [int(rng.integers(0,2**31-1)) for _ in steps]==[s['wall']['seed'] for s in steps]
    assert rng.bit_generator.state==meta['wall_rng_state']
    with np.load(PARENT/'candidate_r1/out/INITIAL-FULL.npz') as initial:
        target=(initial['bedrock']+initial['cover'])[model.fixed]
        np.testing.assert_array_equal(model.fixed,initial['fixed'])
        np.testing.assert_array_equal(model.outlets,initial['outlets'])
    crop=np.s_[64:-64,64:-64]
    baseline=model.surface_m[crop].copy()
    x,y=np.meshgrid(*(2*[np.arange(769)*50.-3200.]))
    raw=structure.construct('canyon_mesa',x,y,seed=17)
    p=raw['parameters']
    def progress(n):
        path=str(a.root/'ChatGPT/world_model/loop/CANDIDATES.json')
        with loop.writer(path):
            data=loop.load(path)
            c=loop.find(data,'C-004')
            assert c['parent']=='C-003' and c['state']=='open'
            c['progress']=min(98,int(100*(n-20)/4))
            loop.save(path,data)
    progress(20)
    for n in range(21,25):
        focus=focus_field(model.surface_m,50.)
        gy,gx=np.gradient(model.surface_m,50.)
        steep=np.clip((np.hypot(gx,gy)-0.35)/0.65,0.,1.)
        weak=np.clip(-np.log(model.resistance()),-1.,1.)
        multiplier=np.exp(settings['contrast']*steep*weak)
        model.evolve(4500.,uplift_m_per_year=raw['uplift_rate']*.25,
            erodibility=p['erodibility']*(.19+.65*focus)*multiplier,diffusivity=p['diffusivity'],
            weathering_m_per_year=p['weathering'],settling_velocity_m_per_year=p['settling_velocity'],
            runoff_m_per_year=1.,threshold_cells=16.)
        bounds=[float(multiplier.min()),float(multiplier.max())]
        assert bounds[0]<1<bounds[1]
        seed=int(rng.integers(0,2**31-1))
        assert seed==reference[n-1]['wall']['seed']
        wall=wall_step(model,4500.,seed=seed)
        correction=reconcile(model.pending_solid_m3)
        residual=model.check()
        np.testing.assert_array_equal(model.surface_m[model.fixed],target)
        gc.collect()
        check=publish(model,a.out/latest,completed_updates=n,rng_state=rng.bit_generator.state,
                      inputs_identity=file_identity(HERE/'PLAN2.json'))
        steps.append(dict(update=n,time_years=model.time_years,wall=wall,solid_residual_m3=residual,
                          erodibility_multiplier_range=bounds,roundoff=correction,checkpoint=check))
        write(a.out/'STEPS.json',steps)
        progress(n)
    routes=hydraulic_witnesses(model)
    write(a.out/'CONNECTIONS.json',dict(candidate=routes))
    assert all(r['reaches_west_receiver'] for r in routes)
    candidate=model.surface_m[crop].copy()
    np.savez_compressed(a.out/'SURFACES.npz',baseline=baseline,candidate=candidate)
    subprocess.run([frozen['gis_python'],'-B',str(a.root/'ChatGPT/world_model/evidence/fn02/render.py'),
                    '--root',str(a.root),'--work',str(a.work),'--out',str(a.out)],check=True)
    write(a.out/'COMPLETE.json',dict(steps=24,age=model.time_years,passed=True,production_enabled=False))

if __name__=='__main__':
    dispatch(main)

