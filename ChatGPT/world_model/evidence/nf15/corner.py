"""nf15: what is the remaining 8.8 m jump near the south-west corner of the collar zone (probe_r42)?
Builds the candidate form once (seed 20261112) and prints the cells either side of the largest jumps
with the constructor quantities that could explain them. Numbers only.
"""
import argparse,json,sys,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
sys.path.insert(0,str(E/'bf14'))
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
try:
    import numpy as np
    import l3_plains_stage_v147 as producer
    from world_model import network_first as nf
    S=E/'bf14/baseline_r1/out';cfg=read(S/'CONFIG.json')
    with np.load(S/'INPUTS.npz') as f:base,authored,context,ports=(f[k] for k in ('height_m','authored_fixed','context_fixed','outlets'))
    t=cfg['targets'];c=cfg['construction'];frame=cfg['frame'];R=float(c['max_initial_adjustment_m']);design=float(t['relief_1km_mw_m'])
    _,geometry=producer.district_latlon_geometry(frame,base.shape);distance=producer.district_control_distance(authored,context,frame)
    lower_limit=R+min(.55*t['relief_1km_mw_m'],c['max_cut_m']);noise,_=producer.district_metric_noise(frame,cfg['seed'],t['structure_hurst'])
    z,st,rep=nf.construct(base,authored,context,ports,geometry,noise,distance,targets=t,max_raise_m=2*R,max_lower_m=lower_limit,taper_m=cfg['taper_m'],
        design_relief_m=1.5*design,channel_relief_share=.6667,channel_profile='saturating',upland_ratio=.65,hillslope_form='envelope',cost_contrast=2.)
    H,W=base.shape;dz=z.astype(float)-base;up=st['upper_m'].astype(float)-base;out=dict(passed=True,whole_frame={},worst=[])
    # Jumps over the whole frame, by axis, and whether the higher cell of each jump sits on the upper limit.
    for axis,name in ((1,'east_west'),(0,'north_south')):
        j=np.diff(dz,axis=axis);hi=np.where(j>0,(dz[:,1:] if axis else dz[1:]),(dz[:,:-1] if axis else dz[:-1]));cap=np.where(j>0,(up[:,1:] if axis else up[1:]),(up[:,:-1] if axis else up[:-1]))
        big=np.abs(j)>5.;out['whole_frame'][name]=dict(jumps_over_5m=int(big.sum()),largest_m=float(np.abs(j).max()),
            higher_cell_on_upper_limit_share=float((np.abs(hi-cap)[big]<1e-3).mean()) if big.any() else None,
            within_taper_zone_share=float(((distance[:,1:] if axis else distance[1:])[big]<cfg['taper_m']).mean()) if big.any() else None)
    j=np.abs(np.diff(dz,axis=1));idx=np.argsort(j,axis=None)[::-1][:8]
    for r,cc in zip(*np.unravel_index(idx,j.shape)):
        cells=[]
        for col in (cc,cc+1):
            cells.append(dict(row=int(r),col=int(col),height_above_base=float(dz[r,col]),upper_above_base=float(up[r,col]),control_distance_m=float(distance[r,col]),
                channel=bool(st['channel'][r,col]),root=bool(st['root'][r,col]),fixed=bool((authored|context)[r,col]),capped=bool(st['capped'][r,col]),
                channel_rise=float(st['channel_rise_m'][r,col]),root_level_above_base=float(st['root_level_m'][r,col]-base[r,col]),receiver=int(st['receiver'][r,col]),own=int(r*W+col)))
        out['worst'].append(cells)
    (a.out/'REPORT.json').write_text(json.dumps(out,indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
