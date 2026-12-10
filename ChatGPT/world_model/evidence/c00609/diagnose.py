"""Evolve C-003 tributaries with stratigraphic cliffs and benches in their initial walls."""
from pathlib import Path
from bedding import rounded_phase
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
    settings=read(HERE/'PLAN.json')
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
    first=PARENT/'candidate_r1/out'
    latest='LATEST-COMPLETE-50m.npz'
    previous=HERE/'candidate_r1/out'
    steps=read(previous/'STEPS.json')
    reference=read(PARENT/'finish_r4/out/STEPS.json')
    assert len(steps)==23 and steps[-1]['checkpoint']['identity']==file_identity(previous/latest)
    model,meta=read_checkpoint(previous/latest)
    assert model.time_years==103500 and meta['inputs_identity']==file_identity(HERE/'PLAN.json')
    rng=np.random.default_rng(17)
    assert [int(rng.integers(0,2**31-1)) for _ in steps]==[s['wall']['seed'] for s in steps]
    assert rng.bit_generator.state==meta['wall_rng_state']
    x,y=np.meshgrid(*(2*[np.arange(769)*50.-3200.]))
    raw=structure.construct('canyon_mesa',x,y,seed=17)
    p=raw['parameters']
    crop=np.s_[64:-64,64:-64]
    with np.load(previous/'INITIAL.npz') as init,np.load(first/'INITIAL-FULL.npz') as old:
        start=init['bed']+old['cover']
        baseline=start[crop].copy()
        target=start[old['fixed']]
    np.testing.assert_array_equal(model.surface_m[model.fixed],target)
    base_fill=mod.fill_spill
    def inspect_failure(*args,**kwargs):
        try:
            return base_fill(*args,**kwargs)
        except RuntimeError as exc:
            tb=exc.__traceback__
            while tb.tb_next: tb=tb.tb_next
            v=tb.tb_frame.f_locals
            tail=v['spills']; n=len(tail)
            write(a.out/'DIAG.json',dict(events=v['events'],count=v['count'],i=v['i'],j=v['j'],
                capacity=v['cap'],excess=v['excess'],tolerance=v['tolerance'],queue_size=len(v['queue']),
                packets=n,tail=[[int(tail.a[k]),int(tail.b[k]),float(tail.vol[k])] for k in range(max(0,n-40),n)]))
            raise
    terrain_basins.fill_spill=inspect_failure
    def progress(n):
        path=str(a.root/'ChatGPT/world_model/loop/CANDIDATES.json')
        with loop.writer(path):
            data=loop.load(path)
            c=loop.find(data,'C-006')
            assert c['parent']=='C-005' and c['state']=='open'
            c['progress']=min(98,int(100*n/24))
            loop.save(path,data)
    progress(23)
    for n in range(24,25):
        focus=focus_field(model.surface_m,50.)
        model.evolve(4500.,uplift_m_per_year=raw['uplift_rate']*.25,
            erodibility=p['erodibility']*(.19+.65*focus),diffusivity=p['diffusivity'],
            weathering_m_per_year=p['weathering'],settling_velocity_m_per_year=p['settling_velocity'],
            runoff_m_per_year=1.,threshold_cells=16.)
        seed=int(rng.integers(0,2**31-1))
        assert seed==reference[n-1]['wall']['seed']
        wall=wall_step(model,4500.,seed=seed)
        correction=reconcile(model.pending_solid_m3)
        residual=model.check()
        np.testing.assert_array_equal(model.surface_m[model.fixed],target)
        gc.collect()
        check=publish(model,a.out/latest,completed_updates=n,rng_state=rng.bit_generator.state,
                      inputs_identity=file_identity(HERE/'PLAN.json'))
        steps.append(dict(update=n,time_years=model.time_years,wall=wall,solid_residual_m3=residual,
                          roundoff=correction,checkpoint=check))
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


