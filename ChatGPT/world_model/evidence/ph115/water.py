"""Finite-volume fill/spill/merge on raw drainage basins, without changing bed.

Runoff and retained water are volumes in m3. This is not a DEM conditioner.
Local basins can remain dry or partly wet. Connected full basins merge at
their actual saddle; only volume above saddle capacity spills downstream.
"""
import heapq
import numpy as np

def fill_spill(grid,volume):
    z=grid.at_node['topographic__elevation'];r=grid.at_node['flow__receiver_node']
    if r.ndim>1:
        p=grid.at_node['flow__receiver_proportions'];r=r[np.arange(len(r)),np.argmax(p,axis=1)]
    area=grid.cell_area_at_node;core=grid.core_nodes
    ports=np.flatnonzero(grid.status_at_node==1)
    if not len(ports):raise ValueError('Finite fixture needs an external reservoir port')
    labels=np.full(len(z),-2,dtype=int);labels[ports]=0
    sinks=core[r[core]==core];labels[sinks]=np.arange(1,len(sinks)+1)
    for n in grid.at_node['flow__upstream_node_order']:
        if area[n] and r[n]!=n:labels[n]=labels[r[n]]
    if (labels[core]<0).any():raise ValueError('Unassigned water basin')
    groups={i:np.flatnonzero((labels==i)&(area>0)) for i in range(1,len(sinks)+1)}
    groups[0]=np.array([],dtype=int)
    parent=np.arange(len(sinks)+1);vol=np.bincount(labels[core],weights=np.asarray(volume)[core],minlength=len(parent))
    exported=float(vol[0]);vol[0]=0
    t,h=grid.node_at_link_tail,grid.node_at_link_head
    valid=(labels[t]>=0)&(labels[h]>=0)&(labels[t]!=labels[h])
    edges=np.column_stack((labels[t[valid]],labels[h[valid]]))
    saddles=np.maximum(z[t[valid]],z[h[valid]])
    order=np.argsort(saddles,kind='stable');edges=edges[order];saddles=saddles[order]
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]];i=parent[i]
        return i
    def capacity(i,stage):
        n=groups[i]
        return float(np.sum(area[n]*np.maximum(0.,stage-z[n])))
    def spill(i):
        for (a,b),level in zip(edges,saddles):
            a,b=root(a),root(b)
            if a==b:continue
            if a==i:return b,float(level)
            if b==i:return a,float(level)
        return None,np.inf
    queue=[(spill(i)[1],i) for i in range(1,len(parent))]
    heapq.heapify(queue);queued=set(range(1,len(parent)))
    events=0;spill_records=[]
    while queue:
        saved_level,i=heapq.heappop(queue);queued.discard(i)
        if root(i)!=i:continue
        j,level=spill(i)
        if j is None:continue
        if level<saved_level-1e-12:
            heapq.heappush(queue,(level,i));queued.add(i);continue
        c=capacity(i,level);excess=vol[i]-c
        if excess<=max(1e-8,abs(vol[i])*1e-13):continue
        if j==0:
            vol[i]=c;exported+=excess
            spill_records.append(dict(from_basin=int(i),to_basin=0,volume_m3=excess,sill_m=level))
        elif vol[j]>=capacity(j,level)-1e-8:
            lower,lower_level=spill(j)
            if lower_level<level-1e-12 and vol[j]>capacity(j,lower_level)+1e-8:
                heapq.heappush(queue,(level,i));queued.add(i)
                if j not in queued:heapq.heappush(queue,(lower_level,j));queued.add(j)
                continue
            # Both components reach this saddle, so the common stage is solved
            # on their union. This also handles backfilling a nested basin.
            parent[j]=i;groups[i]=np.concatenate((groups[i],groups.pop(j)))
            vol[i]+=vol[j];vol[j]=0
            if i not in queued:heapq.heappush(queue,(spill(i)[1],i));queued.add(i)
        else:
            vol[i]=c;vol[j]+=excess
            spill_records.append(dict(from_basin=int(i),to_basin=int(j),volume_m3=excess,sill_m=level))
            if j not in queued:heapq.heappush(queue,(spill(j)[1],j));queued.add(j)
        events+=1
        if events>max(10000,len(parent)**2*4):raise RuntimeError('Water hierarchy did not settle')
    retained=np.zeros(len(z));stage=np.full(len(z),np.nan)
    for i,n in groups.items():
        if i==0 or not len(n) or vol[i]<=0:continue
        order=np.argsort(z[n],kind='stable');nn=n[order]
        za=z[nn];aa=area[nn];ca=np.cumsum(aa);cz=np.cumsum(aa*za)
        heights=(vol[i]+cz)/ca
        index=np.flatnonzero(np.r_[heights[:-1]<=za[1:],True])[0]
        level=float(heights[index]);wet=n[z[n]<level]
        retained[wet]=area[wet]*(level-z[wet]);stage[wet]=level
    residual=float(retained.sum()+exported-np.asarray(volume)[core].sum())
    if abs(residual)>max(1e-5,np.asarray(volume)[core].sum()*1e-11):raise AssertionError(('Water volume',residual))
    return retained,stage,dict(exported_m3=exported,residual_m3=residual,
        retained_m3=float(retained.sum()),basins=len(sinks),events=events,spills=spill_records)
