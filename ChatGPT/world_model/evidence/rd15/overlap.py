"""rd15 overlap statement for option B. Read-only measurement; generates no terrain and changes no control.

Question: if declared exit cells of the fixture collar could sit below the coarse boundary height,
which cells, how far, and what would the outer edge (the join) see? Uses the retained original requests
(cg14) and a plain zero-drop priority flood, which is optimistic: it ignores the minimum-grade drops.
Depths listed are descriptive (measured deficits and the existing cut limit), not a proposal or a sweep.
"""
import argparse,hashlib,json,traceback
from pathlib import Path
p=argparse.ArgumentParser()
for k in ('root','work','out'):p.add_argument('--'+k,type=Path,required=True)
a=p.parse_args();a.work.mkdir();a.out.mkdir();D=Path(__file__).resolve().parent;E=D.parent
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
save=lambda p,v:p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')
try:
    import heapq
    import numpy as np
    def load(p):
        with np.load(p,allow_pickle=False) as f:return {k:f[k] for k in f.files}
    cfg=read(E/'bf14/baseline_r1/out/CONFIG.json');inp=load(E/'bf14/baseline_r1/out/INPUTS.npz');old=load(E/'cg14/probe_r3/out/FIELDS.npz')
    base=inp['height_m'].astype(float);ports=inp['outlets'];authored=inp['authored_fixed'];context=inp['context_fixed'];fixed=authored|context
    mask=old['measurement_mask'];h,w=base.shape;K=cfg['collar_cells'];assert K==21
    iref=base+old['requested_initial_delta_m'];fref=old['requested_carved_m'].astype(float)
    cut_limit=min(.55*cfg['targets']['relief_1km_mw_m'],cfg['construction']['max_cut_m'])
    def fill(z,outlets):
        level=np.full(z.shape,np.inf);done=np.zeros(z.shape,bool);heap=[]
        for y,x in zip(*np.nonzero(outlets)):level[y,x]=z[y,x];heapq.heappush(heap,(z[y,x],y,x))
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
        assert done.all();return level
    def ponded(ref,collar_height):
        z=ref.copy();z[fixed]=collar_height[fixed];f=fill(z,ports);d=(f-z)[mask]
        return dict(measured_share_ponded=float((d>1e-3).mean()),mean_pond_depth_m=float(d[d>1e-3].mean()) if (d>1e-3).any() else 0.,max_pond_depth_m=float(d.max()))
    y,x=np.mgrid[:h,:w];south=y>=h-K;east=x>=w-K;strip=(south|east)&context
    rows={}
    # Scenario 0: collar as it is. Scenario S: the whole south and east strips uniformly lower by d.
    depths=dict(none=0.,mean_deficit=5.2546,max_deficit=16.5364,cut_limit=cut_limit)
    for name,d in depths.items():
        ch=base.copy();ch[strip]-=d
        rows['strips_'+name]=dict(depth_m=d,cells_lowered=int(strip.sum()) if d else 0,port_cells_lowered=int((ports&strip).sum()) if d else 0,
            final_request=ponded(fref,ch),initial_request=ponded(iref,ch))
    # Scenario C: corridors only, at the places where the original final request already wants to leave.
    # One exit per contiguous run of the inner ring (south and east) where the request is below the baseline;
    # 3 cells wide, straight out to the edge, at the request's own depth there, limited by the cut limit.
    ch=base.copy();exits=[];corridor=np.zeros((h,w),bool)
    def runs(values,below):
        out=[];start=None
        for i,b in enumerate(list(below)+[False]):
            if b and start is None:start=i
            if not b and start is not None:out.append((start,i));start=None
        return [(s,e,s+int(np.argmin(values[s:e]))) for s,e in out]
    ys=h-K-1;xs=np.arange(K,w-K);line=fref[ys,xs];bl=base[ys,xs]
    for s,e,m in runs(line-bl,line<bl):
        xc=int(xs[m]);depth=float(min(bl[m]-line[m],cut_limit));sel=np.zeros((h,w),bool);sel[h-K:,max(xc-1,K):xc+2]=True
        ch[sel]=np.minimum(ch[sel],base[sel]-depth);corridor|=sel;exits.append(dict(side='south',column=xc,run_cells=e-s,depth_m=depth))
    xe=w-K-1;yv=np.arange(K,h-K);line=fref[yv,xe];bl=base[yv,xe]
    for s,e,m in runs(line-bl,line<bl):
        yc=int(yv[m]);depth=float(min(bl[m]-line[m],cut_limit));sel=np.zeros((h,w),bool);sel[max(yc-1,K):yc+2,w-K:]=True
        ch[sel]=np.minimum(ch[sel],base[sel]-depth);corridor|=sel;exits.append(dict(side='east',row=yc,run_cells=e-s,depth_m=depth))
    edge=corridor&ports;step=(base-ch)[edge]
    dz=[e['depth_m'] for e in exits]
    rows['corridors_at_requested_exits']=dict(exits=len(exits),south=sum(e['side']=='south' for e in exits),east=sum(e['side']=='east' for e in exits),
        collar_cells_lowered=int(corridor.sum()),share_of_collar=float(corridor.sum()/context.sum()),port_cells_lowered=int(edge.sum()),share_of_ports=float(edge.sum()/ports.sum()),
        depth_m=dict(median=float(np.median(dz)),p90=float(np.quantile(dz,.9)),maximum=float(max(dz)),at_cut_limit=int(sum(v>=cut_limit-1e-9 for v in dz))),
        outer_edge_step_m=dict(mean=float(step.mean()),maximum=float(step.max())),final_request=ponded(fref,ch),initial_request=ponded(iref,ch),exit_list=exits)
    inner_s=fref[h-K-1,K:w-K]-base[h-K-1,K:w-K];inner_e=fref[K:h-K,w-K-1]-base[K:h-K,w-K-1]
    facts=dict(collar_cells=int(context.sum()),ports=int(ports.sum()),authored_anchor_yx=cfg['anchor_yx'],authored_anchor_in_any_lowered_cell=bool((authored&(strip|corridor)).any()),
        north_west_collar_unchanged=True,cut_limit_m=cut_limit,
        inner_ring_request_minus_base_m=dict(south=dict(minimum=float(inner_s.min()),share_below=float((inner_s<0).mean())),east=dict(minimum=float(inner_e.min()),share_below=float((inner_e<0).mean()))),
        note='Inner-ring requests are tapered toward the collar, so requested depths at the ring are small by construction.')
    save(a.out/'REPORT.json',dict(passed=True,facts=facts,scenarios=rows,method='zero-drop priority flood of the retained original requests; optimistic',
        script_sha256=sha(D/'overlap.py'),terrain_generated=False,control_changed=False,production_adoption=False))
except BaseException:
    (a.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8');raise
