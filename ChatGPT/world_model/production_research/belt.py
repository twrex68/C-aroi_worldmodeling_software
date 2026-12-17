"""Continuous alluvial surfaces and least-squares fitting to fixed D8 drainage."""
import clarabel
import numpy as np
from scipy import sparse
from scipy.ndimage import binary_dilation, gaussian_filter
from .floodplain import ease


def landforms(height, stage, offset, radius, depth, side, bend, fabric, weight):
    """Grade a connected bank, low inner bar and inherited terrace surface.

    Curvature and fabric are spatially averaged fields. The low bench expands
    into the inside of a bend while higher surviving ground meets the cut bank.
    """
    inside = np.tanh(side/radius*2)*bend
    rock = np.tanh(fabric)
    u = np.maximum(offset,0.)/radius
    outer = ease(.56-.65*inside+.32*rock)
    # Retain the pre-river surface where the valley has not been swept.
    # Smooth occupancy over a broader strip on the inside of a bend.
    terrace = 4.8 + 1.43*fabric + .00076*(offset+radius)
    reach = np.exp(.43*inside-.29*rock)*3.3
    active = np.exp(-.5*(u/reach)**2)
    bar = depth*(.18+.58*(1-np.exp(-u/2.6))+.085*u+.10*rock)
    lip = depth*outer*(1.52+.18*rock)*np.exp(-u/2.6)
    relative = (1-active)*terrace + active*(bar+lip)
    target = stage+np.maximum(.2,relative)
    fraction = weight*(1-ease((u-5.)/6.))
    return np.where((offset>=0)&(fraction>0),height+fraction*(target-height),height)


def smooth_support(y,x,field,sigma):
    ij=y-y.min(),x-x.min()
    mask=np.zeros((ij[0].max()+1,ij[1].max()+1))
    mask[ij]=1.
    v=np.zeros_like(mask)
    v[ij]=field
    return gaussian_filter(v,sigma)[ij]/gaussian_filter(mask,sigma)[ij]


def fit(base,target,editable,valid,wet):
    """Solve for all height offsets together, with no pointwise fallbacks.

    Parent receiver j must beat each neighbour k at i. With r the ratio
    length(i,j)/length(i,k), the constraint is
        dz[j] - (1-r)*dz[i] - r*dz[k] <= old drop advantage.
    The self competitor enforces actual descent. Protect numerical ties.
    """
    h,w=base.shape
    move=editable & valid & ~wet
    move[:2]=move[-2:]=False
    move[:,:2]=move[:,-2:]=False
    z=base.ravel()
    cells=np.flatnonzero(binary_dilation(move,np.ones((3,3)))&valid&~wet)
    steps=np.array([-w-1,-w,-w+1,-1,1,w-1,w,w+1,0])
    length=np.sqrt([2.,1.,2.,1.,1.,2.,1.,2.,1.])
    near=cells[:,None]+steps
    good=valid.ravel()[near]
    grades=np.where(good,(z[cells,None]-z[near])/(50*length),-np.inf)
    best=grades.argmax(axis=1)
    assert (grades.max(axis=1)>0).all()
    row,col=np.nonzero(good & (np.arange(9)!=best[:,None]))
    i=cells[row]
    j=i+steps[best[row]]
    k=i+steps[col]
    r=np.where(col==8,0.,length[best[row]]/length[col])
    slack=(z[i]-z[j])-r*(z[i]-z[k])
    tied=slack<1.e-7
    for keys in (i,j,k):
        move.flat[keys[tied]]=False
    ids=np.flatnonzero(move)
    n=len(ids)
    if not n:
        return base.copy()
    index=np.full(base.size,-1,np.int32)
    index[ids]=np.arange(n)
    def operator(keys,values):
        loc=index[np.column_stack(keys)]
        rows,cols=np.nonzero(loc>=0)
        mat=sparse.csc_matrix((np.column_stack(values)[rows,cols],
                               (rows,loc[rows,cols])),shape=(len(loc),n))
        mat.eliminate_zeros()
        return mat
    A=operator((i,j,k),(r-1,np.ones_like(r),-r))
    use=np.asarray(A.getnnz(axis=1)>0)
    A=A[use]
    b=slack[use]-np.minimum(.00001,.25*slack[use])
    # A graph Laplacian on dry offsets. Do not smooth across water.
    a=np.repeat(cells,2)
    c=a+np.tile([1,w],len(cells))
    keep=valid.ravel()[c]&~wet.ravel()[c]
    ones=np.ones(keep.sum())
    G=operator((a[keep],c[keep]),(ones,-ones))
    L=G.T@G
    P=sparse.triu(sparse.eye(n)+10.*L+130.*(L@L),format='csc')
    q=(base-target).ravel()[ids]
    opts=clarabel.DefaultSettings()
    opts.max_threads=1
    opts.verbose=False
    opts.direct_solve_method='qdldl'
    opts.tol_feas=1.e-10
    opts.max_iter=120
    sol=clarabel.DefaultSolver(P,q,A,b,[clarabel.NonnegativeConeT(len(b))],opts).solve()
    dz=np.asarray(sol.x)
    assert np.isfinite(dz).all() and np.max(A@dz-b)<1.e-8, str(sol.status)
    result=base.copy()
    result.flat[ids]+=dz
    return result
