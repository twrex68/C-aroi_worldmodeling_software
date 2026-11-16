"""Evidence-only tree closure with binding-source tracking.

Independent traversal (children lists from the receiver array, breadth-first from roots).
Only the float32 inward rounding primitives are reused from drainage_contracts, so results
can be compared bit for bit with dc._close_witness_intervals.
"""
import numpy as np
from numba import njit
from world_model.drainage_contracts import _inward_up,_inward_down

@njit(cache=True)
def closure(lower,upper,receiver,drops):
    n=len(lower);cnt=np.zeros(n+1,np.int64)
    for i in range(n):
        if receiver[i]>=0:cnt[receiver[i]+1]+=1
    start=np.cumsum(cnt);fill=start[:-1].copy();kids=np.empty(max(1,start[n]),np.int64)
    for i in range(n):
        q=receiver[i]
        if q>=0:
            kids[fill[q]]=i;fill[q]+=1
    order=np.empty(n,np.int64);m=0
    for i in range(n):
        if receiver[i]<0:
            order[m]=i;m+=1
    k=0
    while k<m:
        q=order[k];k+=1
        for j in range(start[q],start[q+1]):
            order[m]=kids[j];m+=1
    lo=lower.copy();hi=upper.copy();slo=np.arange(n);shi=np.arange(n);dlo=np.zeros(n,np.int64);dhi=np.zeros(n,np.int64)
    if m!=n:return False,lo,hi,slo,shi,dlo,dhi,order
    for k in range(n):                      # roots first: lower bounds propagate upstream
        node=order[k];q=receiver[node]
        if q>=0:
            v=_inward_up(lo[q],drops[node])
            if v>lo[node]:
                lo[node]=v;slo[node]=slo[q];dlo[node]=dlo[q]+1
    for k in range(n-1,-1,-1):              # leaves first: upper bounds propagate downstream
        node=order[k];q=receiver[node]
        if q>=0:
            v=_inward_down(hi[node],drops[node])
            if v<hi[q]:
                hi[q]=v;shi[q]=shi[node];dhi[q]=dhi[node]+1
    return True,lo,hi,slo,shi,dlo,dhi,order
