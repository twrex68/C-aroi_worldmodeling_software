"""Independently audit the stored graph using indegrees, not sorted heights."""
import numpy as np
from numba import njit
from PIL import Image


@njit
def count(rec,basin,wet):
    deg=np.zeros(rec.size,np.int32)
    totals=basin.astype(np.int64)
    q=np.empty(rec.size,np.int64)
    for i in range(rec.size):
        if basin[i] and not wet[i]:
            deg[rec[i]]+=1
    n=0
    for i in range(rec.size):
        if basin[i] and deg[i]==0:
            q[n]=i
            n+=1
    head=0
    while head<n:
        i=q[head]
        head+=1
        if wet[i]:continue
        j=rec[i]
        totals[j]+=totals[i]
        deg[j]-=1
        if deg[j]==0:
            q[n]=j
            n+=1
    return totals,n


def verify_graph(d,base,rec,model,region,w,m,checks,name,above,out,prefix):
    def test(key,value):
        checks[name+'_'+key]=bool(value)
    basin=d['watershed'].ravel()
    flat=rec.ravel()
    wet=np.zeros_like(model,bool)
    wet[region]=w
    wet=wet.ravel()
    other=base.ravel().copy()
    y,x=d['origin']+d['axis'][-1]
    tip=y*model.shape[1]+x
    other[tip]=tip
    for _ in range(other.size.bit_length()):other=other[other]
    test('same_contributors',np.array_equal(basin,other==tip))
    take=basin&~wet
    test('confinement',basin[flat[take]].all() and basin[wet].all())
    area,n=count(flat,basin,wet)
    test('all_reach_water',n==basin.sum() and area[wet].sum()==n)
    src=np.flatnonzero(take&(area>=400))
    dst=flat[src]
    test('graph_exact',np.array_equal(src,d['donors']) and np.array_equal(dst,d['receivers'])
         and np.array_equal(area[src],d['counts']))
    fall=model.flat[src]-model.flat[dst]
    test('downhill',len(src)>0 and (fall>0).all())
    test('continuous',np.all(wet[dst]|(area[dst]>area[src])))
    mouth=np.unique(dst[wet[dst]])
    test('tributaries_present',len(mouth)>1 and d['incised']>0)
    colour=above.copy()
    network=np.zeros(model.size,bool)
    network[src]=True
    drawn=network.reshape(model.shape)[region]
    colour[drawn]=[32,95,134]
    marker=np.zeros(model.size,bool)
    marker[mouth]=True
    colour[marker.reshape(model.shape)[region]]=[222,103,38]
    Image.fromarray(colour).save(out/(prefix+'_Network.png'))
    count_in=np.bincount(dst,minlength=model.size)
    m['network']=dict(watershed=int(n),cells=len(src),mouths=len(mouth),visible=int(drawn.sum()),
          sources=int((count_in[src]==0).sum()),junctions=int((count_in[src]>=2).sum()),
          min_fall_m=float(fall.min()),visible_incision_cells=int(d['incised']),
          pregrade_lifts=int(d['repaired_reference']),backed_up=int(d['backed_up']),
          visible_mouths=int(marker.reshape(model.shape)[region].sum()))
    m['course']=dict(unique=len(np.unique(d['axis'],axis=0)),samples=len(d['axis']),
                     max_displacement_m=float(np.max(np.linalg.norm(d['axis']-np.column_stack(
                     [np.interp(d['control_m'],np.r_[0.,np.cumsum(np.linalg.norm(np.diff(d['guide'],axis=0),axis=1))*50],v)
                     for v in d['guide'].T]),axis=1))*50))
    test('simple_course',m['course']['unique']==len(d['axis']))
