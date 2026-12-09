"""Descriptive same-resolution relief statistics. F3 and the canyon have different footprints."""
import sys
import json
from pathlib import Path
import numpy as np
import rasterio
from world_model.safe_io import file_identity


def measure(z,valid):
    c=z[1:-1,1:-1]
    neighbours=[z[:-2,1:-1],z[2:,1:-1],z[1:-1,:-2],z[1:-1,2:]]
    keep=valid[1:-1,1:-1]&valid[:-2,1:-1]&valid[2:,1:-1]&valid[1:-1,:-2]&valid[1:-1,2:]
    n,s,w,e=neighbours
    grade=np.hypot((n-s)/100.,(e-w)/100.)[keep]
    relief=np.abs(c-(n+s+w+e)/4.)[keep]
    assert np.isfinite(grade).all() and np.isfinite(relief).all()
    return dict(samples=int(keep.sum()),grade_p90=float(np.percentile(grade,90)),
                local_relief_residual_p90_m=float(np.percentile(relief,90)))


def main(root,out):
    cat=json.loads((root/'ChatGPT/world_model/approved_constructions/lp_f3_v5.json').read_bytes())
    ref=Path('F:/LP-terrain')/cat['approval']['path']
    assert file_identity(ref)==cat['approval']['identity']
    with rasterio.open(ref) as ds:
        assert ds.transform.a==50 and ds.transform.e==-50
        z=ds.read(1).astype('float64')
        valid=(ds.read_masks(1)>0)&np.isfinite(z)&(ds.read(2)<=-9999.)
        rows={'F3':measure(z,valid)}
    for name,p in [('C-003','c00309/finish_r4'),('C-004','c00409/candidate_r2')]:
        with np.load(root/'ChatGPT/world_model/evidence'/p/'out/LATEST-COMPLETE-50m.npz') as f:
            c=np.s_[64:-64,64:-64]
            z=(f['bedrock_m']+f['cover_m'])[c]
            valid=~np.isfinite(f['water_stage_m'][c])
            rows[name]=measure(z,valid)
    (out/'REFERENCE.json').write_text(json.dumps(dict(dry_five_cell_stencils=rows,
        limitation='Whole-window dry interiors at 50 m. Different landform mixes and footprints preclude a numerical acceptance target.'),indent=2),encoding='utf-8')

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
