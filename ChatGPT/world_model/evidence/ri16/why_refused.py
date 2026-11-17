"""ri16 diagnosis of the refused attempt 21: why has the registered anchor no route to lower fixed support?

Read-only on the registered controls. No constructor call, no heights produced. Three questions:
1. What does the coarse surface look like around the anchor (window of heights, and the anchor against its neighbours)?
2. Ignoring cost, what is the lowest level at which each of the anchor's eight neighbours can be reached from a
   fixed cell lower than the anchor, climbing only (a bottleneck search over the coarse surface, fixed cells not crossed)?
3. What does the constructor's rule allow there: a floor may stand above the coarse surface by at most
   min(channel share x design relief, raise limit x taper), and the taper falls to zero at every fixed cell,
   the anchor included.
If every neighbour's lowest reachable level exceeds its allowance, no route exists whatever the routing cost.
"""
import argparse,heapq,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent
read=lambda q:json.loads(q.read_text(encoding='utf-8-sig'))
try:
    import numpy as np
    from numba import njit
    import l3_plains_stage_v150 as producer
    request=read(D/'REQUEST.json');pre=read(D/'preflight_r1/out/PREFLIGHT.json');frame=request['metric_frame']
    with np.load(a.root/request['terrain']['path'],allow_pickle=False) as f:z,authored,context=(f[k] for k in ('height_m','authored_fixed','context_fixed'))
    h,w=z.shape;ay,ax=1573,1156;anchor=float(z[ay,ax]);fixed=authored|context;relief=pre['targets']['relief_1km_mw_m']
    form=producer.NETWORK_FIRST_PLAINS_FORMS['plains_feathered_graded_follow_v1'];design=form['design_over_relief_target']*relief;limit=pre['raise_limit_m']
    distance=producer.district_control_distance(authored&~context,context,frame);taper=producer.smoothstep(np.clip(distance/1000.,0,1))
    room=np.minimum(form['channel_relief_share']*design,limit*taper)
    distance_collar=producer.district_control_distance(np.zeros_like(authored),context,frame);room_without_anchor=np.minimum(form['channel_relief_share']*design,limit*producer.smoothstep(np.clip(distance_collar/1000.,0,1)))
    @njit(cache=True)
    def bottleneck(surface,start,blocked,h,w):
        n=surface.size;best=np.full(n,np.inf);done=np.zeros(n,np.uint8)
        hz=np.empty(9*n,np.float64);hi=np.empty(9*n,np.int64);size=0
        def push(v,i,size):
            k=size;hz[k]=v;hi[k]=i;size+=1
            while k>0:
                q=(k-1)//2
                if hz[q]<=hz[k]:break
                hz[q],hz[k]=hz[k],hz[q];hi[q],hi[k]=hi[k],hi[q];k=q
            return size
        def pop(size):
            v=hz[0];i=hi[0];size-=1;hz[0]=hz[size];hi[0]=hi[size];k=0
            while True:
                l=2*k+1;r=l+1;m=k
                if l<size and hz[l]<hz[m]:m=l
                if r<size and hz[r]<hz[m]:m=r
                if m==k:break
                hz[m],hz[k]=hz[k],hz[m];hi[m],hi[k]=hi[k],hi[m];k=m
            return v,i,size
        for i in range(n):
            if start[i]:
                best[i]=surface[i];size=push(surface[i],i,size)
        while size:
            v,i,size=pop(size)
            if done[i]:continue
            done[i]=1;y=i//w;x=i%w
            for dy in range(-1,2):
                for dx in range(-1,2):
                    yy=y+dy;xx=x+dx
                    if (dy==0 and dx==0) or yy<0 or yy>=h or xx<0 or xx>=w:continue
                    j=yy*w+xx
                    if done[j] or blocked[j]:continue
                    t=v if v>surface[j] else surface[j]
                    if t<best[j]:
                        best[j]=t;size=push(t,j,size)
        return best
    s=z.astype(np.float64).ravel();start=(fixed&(z<anchor)).ravel();blocked=fixed.ravel().copy()
    level=bottleneck(s,start,blocked,h,w).reshape(h,w)
    around=[]
    for dy in (-1,0,1):
        for dx in (-1,0,1):
            if dy or dx:
                y,x=ay+dy,ax+dx;around.append(dict(offset=[dy,dx],coarse_m=float(z[y,x]),minus_anchor_m=float(z[y,x])-anchor,lowest_reachable_level_m=float(level[y,x]),
                    allowance_above_coarse_m=float(room[y,x]),allowed=bool(level[y,x]<=float(z[y,x])+room[y,x]),allowance_if_anchor_did_not_close_the_taper_m=float(room_without_anchor[y,x]),
                    allowed_without_anchor_taper=bool(level[y,x]<=float(z[y,x])+room_without_anchor[y,x]),level_minus_anchor_m=float(level[y,x])-anchor))
    win=z[ay-20:ay+21,ax-20:ax+21].astype(float)-anchor
    ring=lambda r:[float(z[ay-r:ay+r+1,ax-r:ax+r+1].min())-anchor,float(z[ay-r:ay+r+1,ax-r:ax+r+1].max())-anchor]
    lower=(z<anchor)&~fixed;yy,xx=np.nonzero(lower);near=float(np.sqrt(((yy-ay)**2+(xx-ax)**2).min()))*50. if len(yy) else None
    free_reach=np.isfinite(level)&~fixed;ok_all=free_reach&(level<=z.astype(float)+room)
    report=dict(passed=True,anchor=dict(row=ay,col=ax,height_m=anchor),neighbours=around,any_neighbour_allowed=any(v['allowed'] for v in around),
        any_neighbour_allowed_without_anchor_taper=any(v['allowed_without_anchor_taper'] for v in around),
        coarse_minus_anchor_m=dict(within_1_cell=ring(1),within_5_cells=ring(5),within_20_cells=ring(20),within_100_cells=ring(100)),
        anchor_is_local_minimum=bool(all(v['minus_anchor_m']>0 for v in around)),anchor_is_local_maximum=bool(all(v['minus_anchor_m']<0 for v in around)),
        nearest_lower_editable_cell_m=near,window_41_by_41_minus_anchor_every_4th=[[round(float(v),2) for v in row[::4]] for row in win[::4]],
        lowest_level_reaching_any_neighbour_minus_anchor_m=min(v['level_minus_anchor_m'] for v in around),
        editable_cells_reachable_by_climbing=int(free_reach.sum()),editable_cells=int((~fixed).sum()),
        settings=dict(floor_room_m=float(form['channel_relief_share']*design),raise_limit_m=limit,taper_m=1000.),
        note='Bottleneck levels ignore routing cost, so "not allowed" here is a property of the controls and the rule, not of the seed.',
        constructor_called=False,terrain_generated=False)
    (a.out/'REPORT.json').write_text(json.dumps(report,indent=1)+'\n',encoding='utf-8')
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
