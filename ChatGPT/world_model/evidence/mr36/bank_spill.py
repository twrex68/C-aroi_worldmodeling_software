"""Open mapped hillside spillways while retaining regional ties and every water level."""
import heapq
import numpy as np
from numba import njit
from scipy import ndimage
from world_model.evidence.nr34.channel import grade

@njit
def route(raw,filled,wet,fixed,center,limit,dy,dx):
    h,w=raw.shape;distance=np.full(h*w,np.inf);parent=np.full(h*w,-1,np.int32)
    first=center[0]*w+center[1];distance[first]=0.
    queue=[(0.,first)];finish=-1
    while queue:
        effort,p=heapq.heappop(queue)
        if effort!=distance[p]:continue
        row,col=divmod(p,w)
        if filled[row,col]<limit-2.:
            finish=p;break
        for a,b in ((0,-1),(0,1),(-1,0),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
            r=row+a;c=col+b
            if r<0 or c<0 or r>=h or c>=w or not np.isfinite(raw[r,c]):continue
            if a and b and (not np.isfinite(raw[row,c]) or not np.isfinite(raw[r,col])):continue
            if wet[r,c] and raw[r,c]>=limit-2.:continue
            if fixed[r,c] and raw[r,c]>limit-.8:continue
            rise=max(0.,raw[r,c]-limit)
            newer=effort+np.hypot(dy*a,dx*b)*(1.+(rise/18.)**2)
            q=r*w+c
            if newer<distance[q]:
                distance[q]=newer;parent[q]=p;heapq.heappush(queue,(newer,q))
    if finish<0:return np.empty(0,np.int32)
    count=1;p=finish
    while p!=first:
        p=parent[p];count+=1
    result=np.empty(count,np.int32);p=finish
    for k in range(count-1,-1,-1):
        result[k]=p;p=parent[p]
    return result

def open_saddles(z,w,adj,coords,locked,initial,scale):
    wet=np.isfinite(w);dry=np.isfinite(z)&~wet
    filled=initial
    n,h,width=z.shape;dims=np.array([h,width]);lookup={tuple(p):k for k,p in enumerate(coords)}
    ns,ew=scale/dims
    steps=[]
    for iteration in range(12):
        residual=np.where(dry,filled-z,0.)
        k,r,c=np.unravel_index(np.argmax(residual),residual.shape)
        maximum=float(residual[k,r,c])
        if maximum<3.:break
        p=coords[k].copy()
        worked=False
        for radius in (5,10,17):
            lo=p-radius;size=(2*radius+1)*dims
            ss=np.full(size,np.nan);gg=np.full(size,np.nan)
            fixed=np.zeros(size,bool);water=np.zeros(size,bool);slices=[]
            for row in range(lo[0],p[0]+radius+1):
                for col in range(lo[1],p[1]+radius+1):
                    i=lookup.get((row,col))
                    if i is None:continue
                    y,x=(np.array([row,col])-lo)*dims;sl=np.s_[y:y+h,x:x+width]
                    ss[sl]=np.where(wet[i],w[i],z[i]);gg[sl]=filled[i];water[sl]=wet[i]
                    fixed[sl]=locked[i] & (np.abs(filled[i]-z[i])<1.e-8)
                    slices.append((i,sl))
            center=(p-lo)*dims+[r,c];target=z[k,r,c]+min(1.25,.10*maximum)
            path=route(ss,gg,water,fixed,center,target,ns,ew)
            if not len(path):continue
            y,x=np.unravel_index(path,ss.shape)
            travel=np.r_[0.,np.cumsum(np.hypot(np.diff(y)*ns,np.diff(x)*ew))]
            invert=target-.00004*travel
            # The route terminates in already lower connected terrain. Never trench
            # across a fixed water level, a retained regional tie, or unsupported land.
            if gg[y[-1],x[-1]]>=invert[-1] or travel[-1]>45000.:continue
            mark=np.zeros(ss.shape,np.float32);mark[y,x]=np.maximum(0.,ss[y,x]-invert)
            if not mark.any():continue
            limit=float(mark.max());cut=np.zeros(ss.shape,np.float32)
            cuts=np.unique(np.r_[0.,np.geomspace(.15,max(limit,.16),22),limit]);cuts=cuts[cuts<=limit]
            for bottom,top in zip(cuts,cuts[1:]):
                level=bottom+.22*(top-bottom);active=mark>level
                if not active.any():continue
                dist=ndimage.distance_transform_edt(~active,sampling=(ns,ew))
                breadth=min(1250.,115.+14.*level)
                cut+=(top-bottom)*np.exp(-(dist/breadth)**2)
            cut=np.maximum(mark,ndimage.gaussian_filter(cut,1.15))
            room=np.maximum(0.,ss-invert[-1])
            cut=np.maximum(mark,np.minimum(room,cut)*np.clip(room/np.maximum(.01,1.7*cut),0.,1.))
            cut[fixed|water|~np.isfinite(ss)]=0.
            cut[cut<.003]=0.
            for i,sl in slices:z[i]-=cut[sl]
            steps.append(dict(basin_native_yx=p.tolist(),local_source_fine_yx=[int(r),int(c)],original_fill_m=maximum,
                 outlet_length_m=float(travel[-1]),deepest_saddle_cut_m=limit,affected_samples=int((cut>0).sum())))
            worked=True;break
        if not worked:break
        filled=grade(np.where(wet,w,z),wet,adj,1.e-7)
        assert np.isfinite(filled[dry]).all()
    final=np.where(dry,filled-z,0.)
    reconstruction=[]
    if 0<int((final>3.).sum())<400:
        # A few coarse mountain-edge samples can be isolated between the actual
        # cliff and a new spill. Reconstruct only their connected fine bank face
        # from the surrounding measured surface. The discrete harmonic solution
        # has no internal extremum and respects every shore and existing tie.
        from scipy.sparse import csr_matrix
        from scipy.sparse.linalg import spsolve
        bad=np.argwhere(final>3.)
        seeds=[tuple(item) for item in bad]
        def nearby(k,r,c,di,dj):
            yy=r+di;xx=c+dj;j=adj[k,yy//h+1,xx//width+1]
            return (int(j),int(yy%h),int(xx%width))
        directions=[(i,j) for i in (-1,0,1) for j in (-1,0,1) if i or j]
        finished=set()
        for seed in seeds:
            if seed in finished:continue
            queue=[seed];members={seed}
            for cell in queue:
                for dy,dx in directions:
                    q=nearby(*cell,dy,dx)
                    if q[0]<0 or q in members or not dry[q] or final[q]<=.025:continue
                    members.add(q);queue.append(q)
            finished.update(members)
            if len(members)>2500:continue
            cells=sorted(members);idx={q:i for i,q in enumerate(cells)}
            rows=[];cols=[];coeff=[];rhs=np.zeros(len(cells))
            for row,cell in enumerate(cells):
                total=0.
                for dy,dx in directions:
                    q=nearby(*cell,dy,dx)
                    if q[0]<0 or not (wet[q] or dry[q]):continue
                    if dy and dx:
                        aa=nearby(*cell,dy,0);bb=nearby(*cell,0,dx)
                        if aa[0]<0 or bb[0]<0 or not np.isfinite(z[aa]) or not np.isfinite(z[bb]):continue
                    weight=1./((ns*dy)**2+(ew*dx)**2)
                    total+=weight
                    if q in idx:
                        rows.append(row);cols.append(idx[q]);coeff.append(-weight)
                    else:
                        rhs[row]+=weight*(w[q] if wet[q] else z[q])
                rows.append(row);cols.append(row);coeff.append(total)
            new=spsolve(csr_matrix((coeff,(rows,cols)),shape=(len(cells),len(cells))),rhs)
            keys=tuple(np.array(cells).T);old=z[keys].copy();assert np.isfinite(new).all()
            z[keys]=new
            reconstruction.append(dict(cells=len(old),native_yx=coords[seed[0]].tolist(),
                  high_resolution_face_change_m=np.percentile(new-old,[0,50,100]).tolist()))
        filled=grade(np.where(wet,w,z),wet,adj,1.e-7)
        final=np.where(dry,filled-z,0.)
    return filled,dict(passes=steps,small_margin_faces=reconstruction,
               maximum_remaining_fill_m=float(np.max(final)),remaining_over_3m=int((final>3.).sum()))
