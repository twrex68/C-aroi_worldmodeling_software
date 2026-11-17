"""ri16 diagnosis, part 2. probe_r1 showed a climbing-only route to the anchor exists and the ground round it is a smooth plane.

Hypothesis: the trunk search settles each cell once, by least routing cost, and keeps the level of that one route.
Least-cost routes into the anchor's district have crossed slightly higher ground somewhere, so they carry a level
above the local surface. Far from fixed cells that is allowed (up to 30 m). Within 1 km of the anchor the allowance
closes to zero with the taper, so those cells cannot be joined from any settled neighbour, and the anchor is never reached.
Test: run the same search with the same inputs (registered controls, seed noise, form settings) and read the levels.
No heights are built. This calls one internal search of the constructor for diagnosis only.
"""
import argparse,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
try:
    import numpy as np
    import l3_plains_stage_v150 as producer
    from world_model import network_first as nf
    request=read(D/'REQUEST.json');pre=read(D/'preflight_r1/out/PREFLIGHT.json');frame=request['metric_frame'];scope=pre['scope'];t=pre['targets']
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:z,authored,context=(f[k] for k in ('height_m','authored_fixed','context_fixed'))
    h,w=z.shape;n=z.size;ay,ax=1573,1156;cell=ay*w+ax;anchor=float(z[ay,ax]);fixed=(authored|context)
    form=producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'];design=form['design_over_relief_target']*t['relief_1km_mw_m'];limit=pre['raise_limit_m']
    _,metric=producer.district_latlon_geometry(frame,z.shape);noise,_=producer.district_metric_noise(frame,request['recipe']['seed'],t['structure_hurst'],execution_scope=scope)
    field=np.asarray(noise,float)                 # used as given, as network_first.construct does
    distance=producer.district_control_distance(authored&~context,context,frame);taper=producer.smoothstep(np.clip(distance/1000.,0,1))
    room=np.ascontiguousarray(np.minimum(form['channel_relief_share']*design,limit*taper).ravel());room[cell]=np.inf
    vectors=[np.ascontiguousarray(np.asarray(metric[k],float).ravel()) for k in ('gyy','gxy','gyx','gxx')]
    zf=z.ravel().astype(float);is_root=fixed.ravel().copy();eligible=is_root&(zf<anchor);eligible[cell]=False
    usable=(~fixed).ravel().copy();usable[cell]=True
    def search(costs):
        receiver,order,step,best=nf._grow_surface(np.ascontiguousarray(costs),np.ascontiguousarray(eligible),np.ascontiguousarray(usable),*vectors,h,w,np.ascontiguousarray(zf),np.where(eligible,zf,0.),room)
        level=np.full(n,np.nan);settled=np.zeros(n,bool);settled[order]=True
        for node in order:                                                   # recover each settled cell's carried level
            level[node]=zf[node] if receiver[node]<0 else max(level[receiver[node]],zf[node])
        yy,xx=np.mgrid[:h,:w];d=np.hypot(yy-ay,xx-ax).ravel()*50.;free=usable&~is_root;free[cell]=False;out={}
        for name,lo,hi in (('within_100m',0,100),('100_to_250m',100,250),('250_to_500m',250,500),('500m_to_1km',500,1000),('1_to_2km',1000,2000),('2_to_10km',2000,10000)):
            sel=free&(d>lo)&(d<=hi);s=sel&settled;over=(level-zf)[s]
            out[name]=dict(cells=int(sel.sum()),settled=int(s.sum()),carried_level_above_surface_m=dict(min=float(over.min()),median=float(np.median(over)),max=float(over.max())) if s.any() else None,
                allowance_m=dict(min=float(room[sel].min()),max=float(room[sel].max())))
        return dict(anchor_reached=bool(receiver[cell]>=0),settled_editable_cells=int((settled&free).sum()),editable_cells=int(free.sum()),unsettled_editable_cells=int((free&~settled).sum()),rings=out)
    cost=np.exp(form['cost_contrast']*field).ravel()
    report=dict(passed=True,with_the_seed_routing_cost=search(cost),with_uniform_routing_cost=search(np.ones(n)),
        settings=dict(cost_contrast=form['cost_contrast'],floor_room_m=float(form['channel_relief_share']*design),raise_limit_m=limit,taper_m=1000.),
        heights_built=False,terrain_generated=False)
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
