"""Evolve C-003 tributaries with stratigraphic cliffs and benches in their initial walls."""
from pathlib import Path
from bedding import shelf_width,band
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
    from last_two import NativeLandscape
    from scipy.ndimage import distance_transform_edt
    first=PARENT/'candidate_r1/out'
    latest='LATEST-COMPLETE-50m.npz'
    reference=read(PARENT/'finish_r4/out/STEPS.json')
    rng=np.random.default_rng(17)
    x,y=np.meshgrid(*(2*[np.arange(769)*50.-3200.]))
    raw=structure.construct('canyon_mesa',x,y,seed=17)
    p=raw['parameters']
    with np.load(first/'INITIAL-FULL.npz') as f, np.load(first/'JUNCTION.npz') as j:
        original=f['bedrock']
        fixed=f['fixed']
        outlets=f['outlets']
        soil=f['cover']
        channel=j['corridor']|(j['area_km2']>=.30)
        # Preserve exact tributary floors. Activate bedding away from protected
        # lines and only where the original plateau has been dissected.
        def taper(v):
            t=np.clip(v,0,1)
            return t*t*(3-2*t)
        weight=taper(distance_transform_edt(~(fixed|channel))/4)*taper((j['cap']-original-8)/60)
        coord=original-raw['displacement']-raw['strata_datum']
        # Each 155 m package combines a gentle shelf and a steep riser.
        # Continuous, increasing height transform aligned to the solver beds.
        spacing=p['layer_spacing_m']
        q=np.mod(coord,spacing)/spacing
        # Half-width in material-coordinate units is 0.14 x 155 m.
        width=shelf_width(raw['strength'])
        h=band(q,width)
        active=weight>.5
        write(a.out/'WIDTH.json',dict(active_cells=int(active.sum()),pinched=int((active&(width==0)).sum()),broad=int((active&(width>.79)).sum())))
        bed=original+weight*spacing*(h-q)
        np.testing.assert_array_equal(bed[channel|fixed],original[channel|fixed])
        assert np.max(original-bed)>50
        write(a.out/'BANDS.json',dict(layer_spacing_m=spacing,unchanged_channel_samples=int(channel.sum()),
              max_initial_lowering_m=float(np.max(original-bed)),changed_over_5m=int(np.sum(original-bed>5))))
    model=NativeLandscape(bed,soil,spacing_m=50.,datum_m=raw['strata_datum'],
        displacement_m=raw['displacement'],strength=raw['strength'],fixed=fixed,outlets=outlets,
        layer_spacing_m=spacing,cap_thickness_m=22.,cap_strength=p['cap_strength'],
        cap_contact_m=raw['cap_contact'],flow_partition='mfd')
    target=(original+soil)[fixed]
    crop=np.s_[64:-64,64:-64]
    baseline=model.surface_m[crop].copy()
    np.savez_compressed(a.out/'INITIAL.npz',bed=bed)
    steps=[]
    def progress(n):
        path=str(a.root/'ChatGPT/world_model/loop/CANDIDATES.json')
        with loop.writer(path):
            data=loop.load(path)
            c=loop.find(data,'C-007')
            assert c['parent']=='C-006' and c['state']=='open'
            c['progress']=min(98,int(100*n/24))
            loop.save(path,data)
    progress(0)
    for n in range(1,25):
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


