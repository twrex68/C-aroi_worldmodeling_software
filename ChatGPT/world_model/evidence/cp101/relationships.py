"""Compile native wall descent, bank and actual crest-normal relationships."""
import numpy as np
from scipy import sparse
from world_model.coupled_landform import Controls,solve
from world_model.district_descriptors import _d8_receivers


def compile_relations(domain,controls,floor,material,*,minimum_drop_m=.001):
    # This guide coordinate defines the wall ordering, not world receiver
    # authority. Ridge toes are graded support paths, not new dividing crests.
    guide=Controls(domain.shape)
    guide.add(floor,0.,role='coordinate',owner='valley')
    receiving=controls.role=='receiving'
    if receiving.any():guide.add(receiving,0.,role='coordinate',owner='receiving')
    crest=(controls.role=='ridge')|(controls.role=='crest')
    guide.add(crest,1.,role='coordinate',owner='divide')
    cap=controls.role=='cap'
    if cap.any():guide.add(cap,1.,role='coordinate',owner='plateau')
    phi=solve(domain,guide)['height_m']
    receivers,_=_d8_receivers(phi,domain,50.)
    free=domain&~controls.fixed
    donors=np.flatnonzero(free.ravel())
    if np.any(receivers[donors]<0):raise ValueError('Wall guide coordinate has an unconnected free minimum')
    edges=np.column_stack((donors,receivers[donors]))
    # Convert the numerical height guard conservatively through any material
    # segment. This is not a calibrated river or universal hillslope grade.
    slopes=np.diff(material.height_m)/np.diff(material.potential)
    drop=float(minimum_drop_m/np.min(slopes))
    row=[];col=[];data=[];upper=[];kinds=[]
    def add(indices,coefficients,bound,kind):
        r=len(upper);row.extend([r]*len(indices));col.extend(indices);data.extend(coefficients)
        upper.append(bound);kinds.append(kind)
    for donor,receiver in edges:add([int(donor),int(receiver)],[-1.,1.],-drop,'wall-descent')
    # A crest's supporting toe is a free surface, not a guessed sequence of
    # fixed heights. Its outgoing ordering joins the same wall guide DAG.
    for donor in np.flatnonzero(crest.ravel()):
        receiver=int(receivers[donor])
        if receiver<0:raise ValueError('Crest guide has no exposed descending face')
        add([int(donor),receiver],[-1.,1.],-drop,'crest-descent')
    ny,nx=domain.shape
    # Every dry wall bank is above all neighboring floor samples. This also
    # prevents a diagonal raw route from stepping out through an undercut.
    fy,fx=np.nonzero(floor)
    for dy,dx in ((-1,0),(0,-1),(0,1),(1,0),(-1,-1),(-1,1),(1,-1),(1,1)):
        yy,xx=fy+dy,fx+dx
        valid=(yy>=0)&(xx>=0)&(yy<ny)&(xx<nx)
        for y,x,y2,x2 in zip(fy[valid],fx[valid],yy[valid],xx[valid]):
            if domain[y2,x2] and not floor[y2,x2]:
                add([int(y*nx+x),int(y2*nx+x2)],[1.,-1.],-drop,'floor-bank')
    profiles=[]
    for owner in np.unique(controls.owner[crest]):
        selected=crest&(controls.owner==owner)
        rows=np.flatnonzero(selected.any(axis=1))
        for y in rows[2:-2]:
            columns=np.flatnonzero(selected[y]);x=int(columns[len(columns)//2]);centre=float(columns.mean())
            nearby=rows[np.abs(rows-y)<=4]
            if len(nearby)<4:continue
            centres=np.array([np.flatnonzero(selected[r]).mean() for r in nearby])
            tangent=float(np.polyfit(nearby-y,centres,1)[0])
            normal=np.array([-tangent,1.])/np.hypot(tangent,1.) # y,x
            donor=int(y*nx+x)
            for side in (-1.,1.):
                for distance in range(50,401,50):
                    point=np.array([y,centre])+side*distance/50.*normal
                    y0,x0=np.floor(point).astype(int)
                    if y0<0 or x0<0 or y0+1>=ny or x0+1>=nx:break
                    by,bx=point-[y0,x0]
                    indices=[int(y0*nx+x0),int(y0*nx+x0+1),int((y0+1)*nx+x0),int((y0+1)*nx+x0+1)]
                    weights=[(1-by)*(1-bx),(1-by)*bx,by*(1-bx),by*bx]
                    support=np.array(indices)
                    if np.any(floor.ravel()[support]) or np.any(receiving.ravel()[support]):break
                    other_crest=crest.ravel()[support]&(controls.owner.ravel()[support]!=owner)
                    if other_crest.any():break # a separate landform, not this face
                    if np.all(selected.ravel()[support]):continue
                    # Hill material mapping is concave; Jensen's inequality
                    # preserves the interpolated physical crest cap. Alpine
                    # is affine. Other mappings need separate qualification.
                    if np.any(np.diff(slopes)>1e-12):
                        raise ValueError('Crest profile ordering needs affine or concave material mapping')
                    add(indices+[donor],weights+[-1.],-drop,'crest-normal')
                    profiles.append(dict(owner=str(owner),donor_yx=[int(y),int(x)],
                        point_yx=point.tolist(),distance_m=int(distance),side=int(side)))
    matrix=sparse.coo_matrix((data,(row,col)),shape=(len(upper),domain.size)).tocsr()
    matrix.sum_duplicates();matrix.eliminate_zeros()
    return matrix,np.array(upper),dict(auxiliary_potential=phi,
        wall_edges=edges,profiles=profiles,counts={kind:kinds.count(kind) for kind in set(kinds)},
        minimum_numerical_drop_m=minimum_drop_m,no_authored_receiver_inference=True)
