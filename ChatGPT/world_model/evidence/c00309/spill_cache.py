"""Reuse unchanged per-saddle dry routing and store the original spill event sequence compactly."""
from array import array
import numpy as np
from numba import njit
from repair import LocalPartition, subtree

class Events:
    def __init__(self):
        self.a=array('i');self.b=array('i');self.vol=array('d');self.level=array('d')
    def append(self,v):
        self.a.append(v['from_basin']);self.b.append(v['to_basin']);self.vol.append(v['volume_m3']);self.level.append(v['sill_m'])
    def __len__(self):
        return len(self.a)
    def __iter__(self):
        for a,b,v,h in zip(self.a,self.b,self.vol,self.level):
            yield dict(from_basin=a,to_basin=b,volume_m3=v,sill_m=h)

@njit
def apply_packet(nodes,flux,out,amount,dry,ports,labels,weights,n):
    for k in range(len(nodes)):
        node=nodes[k];v=amount*flux[k]
        dry[node]+=v
        if out[node]:ports[node]+=v
    deliveries=np.zeros(n)
    for k in range(len(weights)):deliveries[labels[k]]+=weights[k]*amount
    return deliveries

class CachedPartition(LocalPartition):
    verified=0
    def invalidate(self):
        self.plans={}
        self.roots=None
        self.bytes_used=0

    def spill(self,group,sill,inside,outside,excess,root):
        if self.spill_ports:return super().spill(group,sill,inside,outside,excess,root)
        if not hasattr(self,'plans'):self.invalidate()
        if not hasattr(self,'seen'):
            self.seen=np.zeros(self.z.size,np.int64);self.work=np.empty_like(self.seen)
            self.values=np.empty(self.z.size);self.rank=np.empty_like(self.seen)
            self.rank[self.order]=np.arange(self.z.size);self.tag=0
        assert root(int(self.labels[outside]))!=group and max(self.z[inside],self.z[outside])==sill
        key=(group,outside)
        if key not in self.plans:
            if self.bytes_used>64*1024**2:self.invalidate()
            self.tag+=1
            nodes,flux=subtree(self.receivers,self.fractions,self.rank,outside,self.tag,self.seen,self.work,self.values)
            t=self.terminals[nodes]
            delivery=np.bincount(self.labels[nodes[t]],weights=flux[t],minlength=self.count+1)
            assert abs(delivery.sum()-1)<=2.e-12
            if self.roots is None:self.roots=np.array([root(i) for i in range(self.count+1)])
            returned=float(delivery[self.roots==group].sum())
            if returned>=1.-1.e-12:raise ValueError('No represented net external receiver')
            ids=np.flatnonzero(delivery)
            targets,inverse=np.unique(self.roots[ids],return_inverse=True)
            self.plans[key]=(nodes,flux,returned,targets,inverse.ravel(),delivery[ids])
            self.bytes_used+=nodes.nbytes+flux.nbytes+3*ids.nbytes+128
        nodes,flux,returned,targets,inverse,weights=self.plans[key]
        test=CachedPartition.verified<12
        if test:
            prior=self.dry_flux_m3.copy();ports=self.port_export_m3.copy()
            ref=super().spill(group,sill,inside,outside,excess,root)
            expected=self.dry_flux_m3;expected_ports=self.port_export_m3
            self.dry_flux_m3=prior;self.port_export_m3=ports
        amounts=apply_packet(nodes,flux,self.outlets,excess/(1.-returned),self.dry_flux_m3,self.port_export_m3,inverse,weights,len(targets))
        result=[(int(i),float(a)) for i,a in zip(targets,amounts) if a>0.]
        if test:
            assert ref==result
            np.testing.assert_array_equal(expected,self.dry_flux_m3)
            np.testing.assert_array_equal(expected_ports,self.port_export_m3)
            CachedPartition.verified+=1
        return result
