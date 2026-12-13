"""Count abrupt adjacent-elevation changes against the trend on each side in the same signed hill views."""
import os
from pathlib import Path
import numpy as np
from scipy import ndimage
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import file_identity,load_json

HERE=Path(__file__).resolve().parent


def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    reviewed=load_json(HERE/'preview_r5/out/RELIEF.json')['native_windows'][:3];records={}
    for trial in ('refine_r7','refine_r8','refine_r9','refine_r10'):
        file=HERE/trial/'out/TERRAIN.npz'
        with np.load(file) as ds:
            p=ds['coords'];heights=ds['height'];h,w=ds['subdivision']
        index={tuple(c):i for i,c in enumerate(p)}
        result=[]
        for rec in reviewed:
            center=np.array(rec['native_yx']);H,W=rec['source_shape']
            oy,ox=center*[h,w]+[h//2-H//2,w//2-W//2]
            gy,gx=np.indices((H,W));gy+=oy;gx+=ox
            z=np.empty((H,W))
            for a in range(gy.min()//h,gy.max()//h+1):
                for b in range(gx.min()//w,gx.max()//w+1):
                    sel=(a==gy//h)&(b==gx//w)
                    k=index[a,b];z[sel]=heights[k,gy[sel]%h,gx[sel]%w]
            residual=[]
            for direction in (0,1):
                d=np.diff(z,axis=direction)
                if direction:d=d.T
                residual.extend(abs(d[1:-1]-.5*(d[:-2]+d[2:])).ravel())
            rr=np.asarray(residual)
            result.append(dict(native_center=center.tolist(),edge_tests=len(rr),
                local_change_excess_p95_p99_p999_max_m=np.percentile(rr,[95,99,99.9,100]).tolist(),
                local_change_excess_over_2m=int((rr>2).sum()),local_change_excess_over_5m=int((rr>5).sum())))
        records[trial]=dict(packed=file_identity(file),windows=result)
    write(args.out/'EDGES.json',dict(status='PASS',method='Absolute difference between each 50 m edge change and the mean change on the two immediately surrounding same-direction edges. Both axes.',trials=records))
if __name__=='__main__':dispatch(main)
