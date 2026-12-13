"""Candidate-local numerical repairs. The material and drainage laws are unchanged."""
import numpy as np
from numba import njit
from world_model import terrain_water_partition as partition


def reconcile(stock):
    """Pay tiny signed stock residuals out of positive pending stock; never discard debt."""
    debt=stock<0
    if not debt.any():return dict(cells=0,debt_m3=0.)
    total=-float(stock[debt].sum())
    if total>1.e-7 or -stock.min()>1.e-8:raise ValueError('Stock debt exceeds roundoff allowance')
    # Use the smallest parcel capable of paying to retain sub-nanolitre precision.
    candidates=np.flatnonzero(stock.ravel()>=total)
    if not len(candidates):raise ValueError('No stock to cover roundoff')
    idx=candidates[np.argmin(stock.ravel()[candidates])]
    before=stock.flat[idx];stock.flat[idx]-=total
    assert abs((before-stock.flat[idx])-total)<=np.spacing(before)
    count=int(debt.sum());stock[debt]=0
    return dict(cells=count,debt_m3=total,donor=int(idx),donor_roundoff_m3=float(before-stock.flat[idx]-total))


@njit
def subtree(receivers,fractions,rank,start,tag,seen,work,amount):
    seen[start]=tag;work[0]=start;n=1;i=0
    while i<n:
        v=work[i];i+=1
        for j in range(8):
            u=receivers[v,j]
            if u>=0 and seen[u]!=tag:
                seen[u]=tag;work[n]=u;n+=1
    nodes=work[:n].copy()
    amount[nodes]=0.;amount[start]=1.
    for k in np.argsort(rank[nodes])[::-1]:
        v=nodes[k]
        for j in range(8):
            u=receivers[v,j]
            if u>=0:amount[u]+=amount[v]*fractions[v,j]
    nodes=np.sort(nodes)
    return nodes,amount[nodes]


class LocalPartition(partition.WaterPartition):
    checks=0
    def spill(self,group,sill,inside,outside,excess,root):
        if self.spill_ports:return super().spill(group,sill,inside,outside,excess,root)
        if not hasattr(self,'seen'):
            self.seen=np.zeros(self.z.size,np.int64);self.work=np.empty_like(self.seen)
            self.values=np.empty(self.z.size);self.rank=np.empty_like(self.seen)
            self.rank[self.order]=np.arange(self.z.size);self.tag=0
        assert root(int(self.labels[outside]))!=group and max(self.z[inside],self.z[outside])==sill
        self.tag+=1
        nodes,flux=subtree(self.receivers,self.fractions,self.rank,outside,self.tag,self.seen,self.work,self.values)
        if LocalPartition.checks<10:
            seed=np.zeros(self.z.size);seed[outside]=1
            full=partition._push(self.receivers,self.fractions,self.order,seed)
            np.testing.assert_array_equal(full[nodes],flux)
            assert np.count_nonzero(full)==np.count_nonzero(flux)
            LocalPartition.checks+=1
        t=self.terminals[nodes]
        delivery=np.bincount(self.labels[nodes[t]],weights=flux[t],minlength=self.count+1)
        assert abs(delivery.sum()-1)<=2.e-12
        roots=np.array([root(i) for i in range(self.count+1)])
        returned=float(delivery[roots==group].sum())
        if returned>=1.-1.e-12:raise ValueError('No represented net external receiver')
        amount=excess/(1.-returned)
        self.dry_flux_m3[nodes]+=amount*flux
        out=self.outlets[nodes];self.port_export_m3[nodes[out]]+=amount*flux[out]
        result=np.bincount(roots,weights=delivery*amount,minlength=self.count+1)
        return [(i,float(result[i])) for i in np.flatnonzero(result>0)]
