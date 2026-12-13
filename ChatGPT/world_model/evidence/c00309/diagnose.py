from pathlib import Path
import json
import numpy as np
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared

def main(a):
    assert declared.record()['declaration']['no_world_region']
    d=Path(__file__).parent/'candidate_r1/out'
    with np.load(d/'LATEST-COMPLETE-50m.npz') as f:
        record={}
        for k in ('pending_solid_m3','cover_m','bedrock_m','water_storage_m3','water_stage_m'):
            v=f[k]; record[k]=dict(nonfinite=int((~np.isfinite(v)).sum()),minimum=float(np.nanmin(v)),negative=int((v<0).sum()),negative_total=float(v[v<0].sum()))
        write(a.out/'DIAGNOSIS.json',record)
if __name__=='__main__': dispatch(main)
