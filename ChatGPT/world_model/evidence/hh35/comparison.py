"""Measure the two visibly level broad patches in the central hill window across the actual terrain trials."""
import os
from pathlib import Path
import numpy as np
from world_model.evidence.wa33.common import dispatch,write
from world_model.obligations import declared
from world_model.safe_io import load_json,file_identity

HERE=Path(__file__).resolve().parent

def main(args):
    declared.require_inside('lp',[0,0,7572,8192],root=Path(os.environ['CEAROI_ROOT']))
    rec=load_json(HERE/'preview_r3/out/RELIEF.json')['native_windows'][1]
    center=np.array(rec['native_yx']);rows,cols=rec['source_shape']
    reports={}
    trials=['refine_r4','refine_r5','refine_r6']
    if (HERE/'refine_r8/out/TERRAIN.npz').exists():trials.append('refine_r8')
    for index in trials:
        terrain=HERE/index/'out/TERRAIN.npz'
        with np.load(terrain) as f:
            h,w=f['subdivision'];positions=f['coords'];sea=f['marine'];z=f['height']
            lat,dy,dx=map(float,(f['lat'],f['dy'],f['dx']))
        i={tuple(c):k for k,c in enumerate(positions)}
        oy,ox=center*[h,w]+[h//2-rows//2,w//2-cols//2]
        y,x=np.indices((rows,cols));y+=oy;x+=ox
        heights=np.empty((rows,cols))
        for ry in range(y.min()//h,y.max()//h+1):
            for rx in range(x.min()//w,x.max()//w+1):
                k=i[ry,rx];valid=(ry==y//h)&(rx==x//w)
                assert not sea[k]
                heights[valid]=z[k,y[valid]%h,x[valid]%w]
        ns=10512070.*np.radians(dy);ew=10512070.*np.radians(dx)*np.cos(np.radians(lat-center[0]*h*dy))
        sl=np.degrees(np.arctan(np.hypot(*np.gradient(heights,ns,ew))))
        sites={}
        for name,yy,xx in [('upper-left valley',68,88),('upper-right valley',61,313),('central upland',157,211)]:
            region=np.s_[yy-10:yy+11,xx-10:xx+11]
            vv=heights[region]
            sites[name]=dict(center_pixel_yx=[yy,xx],dry=True,elevation_min_max_m=[float(vv.min()),float(vv.max())],
                        relief_21_by_21_samples_m=float(vv.max()-vv.min()),slope_median_degrees=float(np.median(sl[region])),
                        near_flat_area_subslope_0_02_deg=float(np.mean(sl[region]<.02)))
        reports[index]=dict(packed=file_identity(terrain),sites=sites,flat_share_of_full_window=float(np.mean(sl<.02)))
    write(args.out/'COMPARE.json',dict(status='PASS',native_center_yx=center.tolist(),same_geo_window=rec['source_extent'],observations=reports))
if __name__=='__main__':dispatch(main)
