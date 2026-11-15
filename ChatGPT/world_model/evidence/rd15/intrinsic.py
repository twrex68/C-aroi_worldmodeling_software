"""rd15 follow-up to overlap_r1. Read-only. How much of the request's ponding is intrinsic closed basins,
independent of any boundary height? Outlets are every cell outside the measurement mask (collar and the
whole 1 km taper zone), each at minus infinity, so no boundary or rim level can hold water back.
Zero-drop priority flood; optimistic."""
import argparse,hashlib,heapq,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
try:
    import numpy as np
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    inp=load(E/'bf14/baseline_r1/out/INPUTS.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz');hg=load(E/'hg14/probe_r1/out/FIELDS.npz')
    base=inp['height_m'].astype(float);mask=old['measurement_mask'];h,w=base.shape
    def ponded(ref):
        z=np.where(mask,ref,-np.inf);level=np.full(z.shape,np.inf);done=np.zeros(z.shape,bool);heap=[]
        for y,x in zip(*np.nonzero(~mask)):level[y,x]=z[y,x];heapq.heappush(heap,(z[y,x],y,x))
        while heap:
            v,y,x=heapq.heappop(heap)
            if done[y,x]:continue
            done[y,x]=True
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    yy,xx=y+dy,x+dx
                    if (dy or dx) and 0<=yy<h and 0<=xx<w and not done[yy,xx]:
                        nv=max(z[yy,xx],v)
                        if nv<level[yy,xx]:level[yy,xx]=nv;heapq.heappush(heap,(nv,yy,xx))
        d=(level-z)[mask];return dict(measured_share_ponded=float((d>1e-3).mean()),mean_pond_depth_m=float(d[d>1e-3].mean()) if (d>1e-3).any() else 0.,max_pond_depth_m=float(d.max()),ponded_volume_m_cells=float(d.sum()))
    rows=dict(original_initial_request=ponded(base+old['requested_initial_delta_m']),original_final_request=ponded(old['requested_carved_m'].astype(float)),
        hg14_final_request=ponded(hg['requested_carved_m'].astype(float)),hg14_final=ponded(hg['height_m'].astype(float)))
    (a.out/'REPORT.json').write_text(json.dumps(dict(passed=True,rows=rows,measured_cells=int(mask.sum()),script_sha256=hashlib.sha256((D/'intrinsic.py').read_bytes()).hexdigest(),
        terrain_generated=False,control_changed=False),indent=2)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
