"""Test equality of complete basin solutions before enabling the per-solve cache."""
import importlib.util, sys
from dataclasses import fields
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from finish_verified import frozen_solver
from world_model import terrain_basins as original, terrain_water_partition as partition
from repair import LocalPartition
from spill_cache import CachedPartition

def load_cached():
    spec=importlib.util.spec_from_file_location('world_model.cached_candidate_basins',Path(__file__).with_name('cached_basins.py'))
    mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod;spec.loader.exec_module(mod)
    return mod

def main(a):
    assert declared.record()['declaration']['no_world_region']
    mod=load_cached()
    results=[]
    for seed in [17,23]:
        z=np.random.default_rng(seed).normal(size=(57,71))
        outlets=np.zeros(z.shape,bool);outlets[:,0]=True
        args=dict(spacing_m=50.,flow_partition='mfd')
        supply=np.full(z.shape,2500.)
        partition.WaterPartition=LocalPartition
        ref=original.fill_spill(z,outlets,supply,**args)
        partition.WaterPartition=CachedPartition
        new=mod.fill_spill(z,outlets,supply,**args)
        for f in fields(ref):
            x,y=getattr(ref,f.name),getattr(new,f.name)
            if isinstance(x,np.ndarray):np.testing.assert_array_equal(x,y)
            elif f.name=='spills':assert x==list(y)
            elif isinstance(x,dict):
                assert x.keys()==y.keys()
                for k in x:np.testing.assert_array_equal(x[k],y[k])
            else:assert x==y
        results.append(dict(seed=seed,spills=len(ref.spills),shape=list(z.shape)))
    assert CachedPartition.verified==12 and all(r['spills']>0 for r in results)
    write(a.out/'VERIFY.json',dict(passed=True,cases=results,packet_checks=CachedPartition.verified))
if __name__=='__main__':dispatch(main)
