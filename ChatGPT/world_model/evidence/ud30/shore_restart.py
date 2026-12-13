"""Recompute the installed coastal corrections from the ordinary P9 checkpoints and compare all fields."""
import os
from pathlib import Path
import numpy as np
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json
from census import cli,HERE,EV,save
from shore import revised

def run(work,out):
    data=Path(os.environ['CEAROI_ROOT']);declared.require_inside('lp',[0,0,7572,8192],root=data)
    store=Path(load_json(EV/'rg28/EXTERNAL_RETENTION.json')['destination'])
    published=load_json(sorted(HERE.glob('shoreexport_r*/out/PUBLISHED.json'))[-1])
    receipt=load_json(store/published['receipt']['manifest'])
    for name,identity in receipt['files'].items():assert file_identity(store/name)==identity
    raw=load_json(store/'restart/P9/upper-hills/build.json');declared.require_inside('lp',raw['native_bbox'],root=data)
    changes,metrics=revised(store,raw,store/'restart/P9/upper-hills/hills.npz',store/'restart/P9/upper-hills/native-inputs.npz')
    with np.load(store/'restart/P9/coastal-joins/shore.npz') as old:
        for k,v in changes.items():assert np.array_equal(v,old[k],equal_nan=True),k
    baseline=load_json(store/'restart/P9/coastal-joins/geometry.json')
    assert all(metrics[k]==baseline[k] for k in metrics)
    save(out/'RESTART.json',dict(status='PASS',release=published['receipt']['manifest'],recovered_fields=sorted(changes),
        marine_joins=metrics['additional_native_sea_destinations']+1,covered_source_cells=metrics['fine_source_cells'],
        fresh_water_cells=metrics['freshwater_starts_to_original_mouth'],corrected_elevations=metrics['changed_dry']))
if __name__=='__main__':cli(run)
