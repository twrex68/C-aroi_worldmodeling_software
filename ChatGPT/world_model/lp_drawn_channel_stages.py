"""Fit a lake-to-sea stage across a mapped channel using a measured along-course grade."""
import numpy as np
from pathlib import Path
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.sparse.linalg import spsolve

from .contracts import ContractError
from .lake_plain_ring import measure_stage
from .safe_io import file_identity, load_json


SOURCE_RING = Path(__file__).resolve().parent/'evidence/lk28/ring_r1/out/RING.npz'
SOURCE_RING_SHA256 = 'c863699505f0aca038eddfc6137c2a61a2892376b1fade19095772eebc7f6d15'
NETWORK = Path(__file__).resolve().parent/'evidence/cg27/stages_r2/out/NETWORK.npz'
NETWORK_SHA256 = '41b6a43b8ee2406a4c26d2304016d3af09c159feb701ae362856d2fe158aaf16'
NETWORK_BOX = (2278,6651,2369,7131)
REGIONAL_DATUM = Path(__file__).resolve().parent/'evidence/ro28/region_r1/out/REGIONAL_STAGE.json'
DATUM_SHA256 = 'd4cc08181eedfa9d92a8fff0e02912e4ef5800020388e640ddd972c06f3506c8'
BANK_TARGETS = REGIONAL_DATUM.parents[2]/'check_r2/out/BANK_CONTROLS.json'
BANK_SHA256 = '1753bf859a6edb37ce4141851cbb5fefeeaf4c3300160753760ed4363f7d27b4'


def require(condition, message):
    if not condition:
        raise ContractError(message)


def water_levels_from_ring(stage_fraction, native_yx, rebuilt_mean_height_m):
    """Fit physical water heights to the complete spatial support around LP freshwater lake 2.

    Each height must represent the area mean of the rebuilt plain in that native cell.
    Arbitrary row order is supported. An incomplete or repeated geographic support fails.
    """
    require(file_identity(SOURCE_RING)['sha256']==SOURCE_RING_SHA256,'Changed R12-2 lake shore ring')
    with np.load(SOURCE_RING,allow_pickle=False) as ring:
        expected,area=ring['native_yx'],ring['area_km2']
    yx=np.asarray(native_yx)
    heights=np.asarray(rebuilt_mean_height_m,dtype=np.float64)
    require(yx.shape==expected.shape and yx.dtype.kind in 'iu' and heights.shape==area.shape,
            'Complete coordinate and elevation arrays required for the registered lake ring')
    order=np.lexsort((yx[:,1],yx[:,0]))
    grid_order=np.lexsort((expected[:,1],expected[:,0]))
    require(np.array_equal(yx[order],expected[grid_order]),'Lake-ring coordinates differ from the registered footprint')
    fraction=np.asarray(stage_fraction,dtype=np.float64)
    require(np.isfinite(fraction).all() and (fraction>=0).all() and (fraction<=1).all(),'Invalid channel stage fractions')
    values=heights[order][None,:]
    measure=measure_stage(np.ones(values.shape,bool),values,area[grid_order][None,:])
    lake_stage=measure['lake_stage_m']
    require(lake_stage is not None and lake_stage>0,'Complete rebuilt lake-ring heights must place the lake above sea')
    return lake_stage*fraction


def regional_lake_head_m():
    """Use the measured R12-2 datum for LP lake 2 on the current regional build."""
    require(file_identity(REGIONAL_DATUM)['sha256']==DATUM_SHA256, 'Regional lake datum changed')
    report=load_json(REGIONAL_DATUM)
    head=report['lake_stage_m']
    require(report['status']=='PASS' and report['ring_sha256']==SOURCE_RING_SHA256 and
            head==report['regional_plain_mean_m']-35 and head>0, 'Invalid regional R12-2 datum')
    return head


def dry_bank_targets(box):
    """Dry-centre minimums at banks that the local regional grade would submerge."""
    require(file_identity(BANK_TARGETS)['sha256']==BANK_SHA256, 'Changed dry-bank controls')
    controls=load_json(BANK_TARGETS)
    require(controls['regional_stage_sha256']==DATUM_SHA256, 'Dry-bank datum mismatch')
    y,x,bottom,right=box
    targets=np.full((bottom-y,right-x),np.nan)
    for entry in controls['affected_dry_native_cells']:
        r,c=entry['dry_native_yx']
        if y<=r<bottom and x<=c<right:
            targets[r-y,c-x]=entry['native_dry_centre_target_m']
    return targets


def stage_window(box):
    """Return the scale of the lake head or a fixed boundary on the documented drawn drain.

    NaN excludes ground, unrelated water and points outside this local carrier.
    A freshwater-boundary value of one represents the adjoining body's common stage.
    """
    y,x,bottom,right=box
    fraction=np.full((bottom-y,right-x),np.nan,np.float64)
    if bottom<=NETWORK_BOX[0] or right<=NETWORK_BOX[1] or y>=NETWORK_BOX[2] or x>=NETWORK_BOX[3]:
        return fraction
    require(file_identity(NETWORK)['sha256']==NETWORK_SHA256,'Changed drawn-channel grade network')
    with np.load(NETWORK,allow_pickle=False) as net:
        for field,values in [('native_yx',net['stage_fraction']),('lake_contacts_yx',1.),('marine_contacts_yx',0.)]:
            coords=net[field]
            keep=(coords[:,0]>=y)&(coords[:,0]<bottom)&(coords[:,1]>=x)&(coords[:,1]<right)
            local=coords[keep]-[y,x]
            fraction[tuple(local.T)] = values[keep] if isinstance(values,np.ndarray) else values
    return fraction


def stage_network(channel, lake, sea, origin, distance, grade):
    """Return a dimensionless water stage per metre of lake head above the fixed sea.

    The native channel supplies the planform. A bank-clearance-weighted shortest path
    gives its centre course. Transfer the reference profile by fractional physical
    chainage on that course and interpolate across the channel with fixed lake and
    marine boundaries. No mapped dry cell enters the graph.
    """
    channel, lake, sea = [np.asarray(mask, dtype=bool) for mask in (channel,lake,sea)]
    require(channel.shape==lake.shape==sea.shape and not np.any((channel&lake)|(channel&sea)|(lake&sea)),
            'Channel and water boundaries must be disjoint on one native window')
    require(ndimage.label(channel)[1]==1 and lake.any() and sea.any(), 'One connected channel with both endpoints required')
    points=np.argwhere(channel|lake|sea)
    ids=np.full(channel.shape,-1,np.int32)
    ids[tuple(points.T)]=np.arange(len(points))
    inside=channel[tuple(points.T)]
    ocean=sea[tuple(points.T)]
    fresh=lake[tuple(points.T)]
    pairs=[]; lengths=[]
    ny,nx=channel.shape
    for dy,dx in ((1,0),(0,1),(1,1),(1,-1)):
        a=points
        b=a+[dy,dx]
        valid=(b[:,0]<ny)&(b[:,1]>=0)&(b[:,1]<nx)
        a,b=a[valid],b[valid]
        u=ids[tuple(a.T)];v=ids[tuple(b.T)]
        valid=(v>=0) & (inside[u] | inside[np.maximum(v,0)])
        if dy and dx:
            # Diagonal travel must stay wholly within the draw and cannot skip a dry corner.
            valid &= inside[u] & inside[np.maximum(v,0)] & channel[a[:,0],b[:,1]] & channel[b[:,0],a[:,1]]
        u,v=u[valid],v[valid]
        pairs.extend((np.column_stack((u,v)),np.column_stack((v,u))))
        segment=np.asarray(distance(points[u]+origin,points[v]+origin))
        lengths.extend((segment,segment))
    arcs=np.vstack(pairs)
    ds=np.concatenate(lengths)
    require(np.isfinite(ds).all() and (ds>0).all(),'Invalid native distances')
    u,v=arcs.T
    clearance=ndimage.distance_transform_edt(channel)[tuple(points.T)]
    middle_score=ds*(1+2/np.maximum((clearance[u]+clearance[v])/2,.5))
    def middle_endpoint(mask):
        coords=points[mask];centre=coords.mean(axis=0)
        return int(np.flatnonzero(mask)[np.argmin(np.sum((coords-centre)**2,axis=1))])
    head, mouth=middle_endpoint(fresh),middle_endpoint(ocean)
    allowed=(inside[u]|(u==head)) & (inside[v]|(v==mouth))
    graph=sparse.csr_matrix((middle_score[allowed],(u[allowed],v[allowed])),shape=(len(points),len(points)))
    cost,back=dijkstra(graph,indices=head,return_predecessors=True)
    require(np.isfinite(cost[mouth]),'Disconnected centre course')
    route=[mouth]
    while route[-1]!=head:
        route.append(int(back[route[-1]]))
    route=np.asarray(route[::-1])
    xy=points[route]+origin
    chain=np.r_[0.,np.cumsum(distance(xy[:-1],xy[1:]))]
    grade=np.asarray(grade,float)
    require(grade.ndim==2 and grade.shape[1]==2 and np.isfinite(grade).all() and
            np.all(np.diff(grade[:,0])>0) and np.all(np.diff(grade[:,1])<0) and
            np.array_equal(grade[[0,-1]],[[0.,1.],[1.,0.]]),'A normalized descending reference grade is required')
    surface=np.full(len(points),np.nan)
    surface[fresh]=1.;surface[ocean]=0.
    surface[route]=np.interp(chain/chain[-1],grade[:,0],grade[:,1])
    fixed=np.isfinite(surface)
    # At off-course stations use the discrete weighted mean of adjacent wet stages.
    # Inverse squared physical length accounts for unequal horizontal cell spacing.
    weights=(np.median(ds)/ds)**2
    conductance=sparse.csr_matrix((weights,(u,v)),shape=graph.shape)
    laplacian=sparse.diags(np.asarray(conductance.sum(axis=1)).ravel())-conductance
    if (~fixed).any():
        surface[~fixed]=spsolve(laplacian[~fixed][:,~fixed],-laplacian[~fixed][:,fixed]@surface[fixed])
    require(np.isfinite(surface).all() and ((surface[inside]>0)&(surface[inside]<1)).all(),
            'Interior stage must lie strictly between lake and sea')
    slope=(surface[u]-surface[v])/ds
    order=np.lexsort((v,-slope,u))
    chosen=order[np.r_[True,u[order][1:]!=u[order][:-1]]]
    receiver=np.full(len(points),-1,np.int32)
    receiver[u[chosen]]=v[chosen]
    chosen=chosen[inside[u[chosen]]]
    require(len(chosen)==inside.sum() and np.all(slope[chosen]>0),'Channel has a cell without a descending wet receiver')
    downstream_length=np.zeros(len(points))
    terminus=np.full(len(points),-1,np.int32)
    terminus[ocean]=np.flatnonzero(ocean)
    step_length=np.zeros(len(points));step_length[u[chosen]]=ds[chosen]
    for i in np.flatnonzero(inside)[np.argsort(surface[inside],kind='stable')]:
        j=receiver[i]
        require(terminus[j]>=0,'Channel receiver must reach the marine boundary')
        downstream_length[i]=downstream_length[j]+step_length[i]
        terminus[i]=terminus[j]
    return dict(native_yx=points[inside]+origin,stage_fraction=surface[inside],receiver_yx=points[receiver[inside]]+origin,
                terminal_ocean_yx=points[terminus[inside]]+origin,distance_to_sea_m=downstream_length[inside],
                centre_course_yx=xy,centre_chainage_m=chain,centre_fraction=surface[route],
                lake_contacts_yx=points[fresh]+origin,marine_contacts_yx=points[ocean]+origin)
