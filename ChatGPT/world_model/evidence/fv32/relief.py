"""Replace grid-locked wall incision and pixel-centre shore distance at native terrain resolution."""
import heapq
import numpy as np
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve_triangular
from scipy.spatial import cKDTree

PITCH=50.
DIRECTIONS=((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1))

def ease(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)

def contributing_area(surface,wet):
    """Route one unit per land cell in proportion to each positive downslope gradient."""
    rows,cols=surface.shape
    ids=np.arange(surface.size,dtype=np.int32).reshape(surface.shape)
    order=np.argsort(-surface.ravel(),kind='stable')
    rank=np.empty_like(ids.ravel());rank[order]=np.arange(len(order))
    donors=[];receivers=[];weights=[]
    for dy,dx in DIRECTIONS:
        a=np.s_[max(0,-dy):min(rows,rows-dy),max(0,-dx):min(cols,cols-dx)]
        b=np.s_[max(0,dy):min(rows,rows+dy),max(0,dx):min(cols,cols+dx)]
        fall=(surface[a]-surface[b])/np.hypot(dy,dx)
        use=(fall>0.)&~wet[a]
        donors.append(ids[a][use]);receivers.append(ids[b][use]);weights.append(fall[use]**1.1)
    send=np.concatenate(donors);receive=np.concatenate(receivers);raw=np.concatenate(weights)
    totals=np.bincount(send,weights=raw,minlength=surface.size)
    fractions=raw/totals[send]
    # The graph is acyclic, strictly downhill. Solve all upstream contributions
    # together in elevation order. Ocean receivers have zero local runoff.
    transfer=coo_matrix((-fractions,(rank[receive],rank[send])),shape=(surface.size,surface.size)).tocsr()
    supplied=(~wet).ravel().astype(float)
    routed=spsolve_triangular(transfer,supplied[order],lower=True,unit_diagonal=True)
    area=routed[rank].reshape(surface.shape)
    terminal=totals.reshape(surface.shape)==0.
    np.testing.assert_allclose(area[terminal].sum(),supplied.sum(),atol=2.e-6,rtol=1.e-10)
    return area

def drain_new_depressions(candidate,baseline,wet,collar):
    """Lift only new trapped hollows to a descending path to a v4 outlet or depression."""
    z=candidate.copy()
    footprint=np.ones((3,3),bool);footprint[1,1]=False
    old_min=ndimage.minimum_filter(baseline,footprint=footprint,mode='nearest')
    fixed=wet|collar|(baseline<=old_min)
    seen=fixed.copy()
    boundary=fixed & ndimage.maximum_filter((~fixed).astype('uint8'),size=3).astype(bool)
    queue=[(float(z[r,c]),int(r),int(c)) for r,c in np.argwhere(boundary)]
    heapq.heapify(queue)
    h,w=z.shape
    while queue:
        level,r,c=heapq.heappop(queue)
        for dy,dx in DIRECTIONS:
            y,x=r+dy,c+dx
            if not (0<=y<h and 0<=x<w) or seen[y,x]:continue
            seen[y,x]=True
            if z[y,x]<=level:
                z[y,x]=np.nextafter(np.float32(level),np.float32(np.inf))
            heapq.heappush(queue,(float(z[y,x]),y,x))
    assert np.all(seen)
    # The old shallow terminals are legitimate outlets for this repair. Keep
    # their local floor-to-spill depth from increasing during the new erosion.
    local_min=(baseline<=old_min)&~wet&~collar
    current_spill=ndimage.minimum_filter(z,footprint=footprint,mode='nearest')
    permitted_floor=current_spill-(old_min-baseline)
    z[local_min]=np.maximum(z[local_min],permitted_floor[local_min])
    return z

def shore_distance(plane,wet):
    """Return distance in metres to the interpolated zero crossing of the actual marine bank."""
    samples=[]
    for axis in (0,1):
        a,b=(plane[:-1],plane[1:]) if axis==0 else (plane[:,:-1],plane[:,1:])
        r,c=np.nonzero((a>0)!=(b>0))
        f=a[r,c]/(a[r,c]-b[r,c])
        samples.append(np.column_stack([r+f,c]) if axis==0 else np.column_stack([r,c+f]))
    points=np.concatenate(samples)
    if not len(points):raise ValueError('The terrain window needs a represented shore')
    # The nearest fine crossing is interpolated from real elevations of the
    # implicit bank. A slight isotropic average suppresses its 50 m sampling step.
    flat=np.indices(wet.shape,dtype=float).reshape(2,-1).T
    metres=cKDTree(points).query(flat,workers=1)[0].reshape(wet.shape)*PITCH
    return ndimage.gaussian_filter(np.where(wet,-metres,metres),1.25,mode='nearest')

def land_mean(a,dry,sigma):
    weight=ndimage.gaussian_filter(dry.astype(float),sigma,mode='nearest')
    return ndimage.gaussian_filter(np.where(dry,a,0.),sigma,mode='nearest')/np.maximum(weight,1.e-8)

def incision(area):
    logarea=np.log1p(area/8.)
    return (11.*ndimage.gaussian_filter(logarea,1.7,mode='reflect')+
            6.5*ndimage.gaussian_filter(logarea,5.1,mode='reflect'))

def grade_adjustment(inland,upland,rock):
    """Average local resistance over a wall shoulder before extending its grade inland."""
    belt,ribs,slabs,edges=rock
    grade=np.clip(.255+.15*belt+.093*ribs+.040*slabs,.13,.54)
    broad=ndimage.gaussian_filter(grade,4.6,mode='nearest')
    texture=ease(inland/850.)*(139*belt+53*ribs+25*slabs+9*edges)
    def height(slope):
        wall=upland*(1.-np.exp(-inland*slope/upland))
        return wall*(1.+.8*np.tanh(texture/np.maximum(30.,.8*wall)))
    # Near the bank a local rock band can set the wall grade. Farther in,
    # extending its angle across kilometres turned narrow bands into parallel ribs.
    shift=height(grade+.78*ease(inland/900.)*(broad-grade))-height(grade)
    return shift-ndimage.gaussian_filter(shift,22.,mode='nearest')

def recut(bed,wet,plane,old_area,upland,rock):
    dry=~wet
    raw=(ndimage.distance_transform_edt(dry)-ndimage.distance_transform_edt(wet))*PITCH
    inland=np.maximum(0.,.75*ndimage.gaussian_filter(raw,3.,mode='nearest')+.25*raw)
    wall=ease(inland/300.)
    # Recover the actual construction input where the wall is free to move.
    # v4's shore factor is exactly one outside its first 185 m of dry bank.
    old_cut=incision(old_area)*wall
    before=np.where(wet,bed,bed+old_cut)
    real_distance=shore_distance(plane,wet)
    dist_delta=np.where(dry,real_distance-inland,0.)
    distance_detail=dist_delta-land_mean(dist_delta,dry,17.)
    gy,gx=np.gradient(land_mean(before,dry,4.),PITCH)
    ny,nx=np.gradient(real_distance,PITCH)
    normal_slope=np.clip((gx*nx+gy*ny)/np.maximum(.1,np.hypot(nx,ny)),-.7,.85)
    bank_change=distance_detail*normal_slope
    protected_shore=ease((inland-150.)/320.)*ease((bed-.1)/45.)
    grade_change=grade_adjustment(inland,upland,rock)
    source=before+protected_shore*(bank_change+grade_change)
    area=contributing_area(source,wet)
    # On a planar or outward-curving rock face, runoff spreads as sheet flow.
    # Concentrate incision where the natural cross-slope shape actually converges.
    surface=land_mean(source,dry,3.6)
    along_y,along_x=np.gradient(surface,PITCH)
    slope=np.maximum(.015,np.hypot(along_x,along_y))
    tx,ty=-along_y/slope,along_x/slope
    gxy,gxx=np.gradient(along_x,PITCH)
    gyy,gyx=np.gradient(along_y,PITCH)
    sag=(tx*tx*gxx+tx*ty*(gxy+gyx)+ty*ty*gyy)*200.**2
    focus=ndimage.gaussian_filter(ease((sag+1.)/8.),2.1)
    new_cut=incision(area)*(.19+.65*focus)*wall
    # Suppress only the narrow surface corrugation that runs down an otherwise
    # spreading face. Broad rock spurs and convergent thalwegs keep their relief.
    fine=source-land_mean(source,dry,3.3)
    fy,fx=np.gradient(fine)
    cross_power=ndimage.gaussian_filter((fx*tx+fy*ty)**2,4.)
    down_power=ndimage.gaussian_filter((fy*tx-fx*ty)**2,4.)
    raking=ease((cross_power/(cross_power+down_power+1.e-6)-.49)/.38)
    rake_change=-.78*(1.-.72*focus)*raking*fine
    cut_delta=old_cut-new_cut
    # Keep the background height of the wall. The change is to individual
    # grooves and the shoulders between them at sub-kilometre scales.
    cut_detail=cut_delta-land_mean(cut_delta,dry,19.)
    delta=protected_shore*(bank_change+grade_change+cut_detail+rake_change)
    delta=np.where(dry,24.*np.tanh(delta/24.),0.)
    return delta,area,dict(old_cut=old_cut,new_cut=new_cut,subcell_distance_m=real_distance,
                           old_distance_m=inland,bank_change_m=bank_change,cut_detail_m=cut_detail,
                           raking_change_m=rake_change,grade_change_m=grade_change)
