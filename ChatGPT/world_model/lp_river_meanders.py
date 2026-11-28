"""Fine R25-4 planforms constrained by the drawn branch and native LP terrain classes."""
import hashlib
import io
from pathlib import Path

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

from . import lp_mega_rivers
from .checkpoint import CheckpointStore
from .completion import canonical_bytes
from .contracts import ContractError, exact_keys
from .lp_district_window import INPUTS, grid_window, rift_window
from .lp_terrain_bindings import MODEL, NATIVE_SHAPE, checked_sha
from .obligations import declared
from .refinement_feedback import _writer_lock
from .safe_io import file_identity, load_json, resolve_asset


SCHEMA = 'district-carver-lp-river-course-v1'
STEP_M = 50.
TRANSFORM = 'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
TRANSFORM_SHA = 'c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'


def require(condition, message):
    if not condition:
        raise ContractError(message)


def chain(points, transform):
    from cearoi_metric_v1 import gc_km
    lat,lon = transform.latlon(*points.T)
    return np.r_[0., np.cumsum(1000.*gc_km(lat[:-1],lon[:-1],lat[1:],lon[1:]))]


def stations(points, transform):
    distance = chain(points,transform)
    require(np.all(np.diff(distance)>0), 'River course contains duplicate adjacent vertices')
    s = np.r_[np.arange(0.,distance[-1],STEP_M),distance[-1]]
    if len(s)>1 and s[-1]-s[-2]<1e-6:
        s = np.r_[s[:-2],s[-1]]
    return s,np.column_stack([np.interp(s,distance,points[:,k]) for k in range(2)])


def crossed_cells(points):
    centres = np.floor(points+.5).astype(int)
    changes = np.flatnonzero(np.any(np.diff(centres,axis=0),axis=1))
    cells = [centres]
    for i in changes:
        crossing,_,_ = lp_mega_rivers._segment_cells(points[i],points[i+1])
        cells.append(crossing)
    return np.unique(np.vstack(cells),axis=0)


def crosses(a,b,c,d):
    def side(vec,other):
        return vec[...,0]*other[...,1]-vec[...,1]*other[...,0]
    hit = (np.maximum(a,b)>=np.minimum(c,d)).all(axis=-1) & (np.maximum(c,d)>=np.minimum(a,b)).all(axis=-1)
    return hit & (side(b-a,c-a)*side(b-a,d-a)<=0) & (side(d-c,a-c)*side(d-c,b-c)<=0)


def crossing_pairs(line):
    a,b = line[:-1],line[1:]
    mids = (a+b)*.5
    pairs = cKDTree(mids).query_pairs(np.linalg.norm(b-a,axis=1).max(),output_type='ndarray')
    pairs = pairs[pairs[:,1]>pairs[:,0]+1]
    i,j = pairs.T
    return pairs[crosses(a[i],b[i],a[j],b[j])]


def self_crosses(line):
    return bool(len(crossing_pairs(line)))


def fit_inside_tight_turns(guide, proposed, bend_m):
    """Taper offsets back onto the guide only around intersecting meander arms."""
    pairs = crossing_pairs(proposed)
    if not len(pairs):
        return proposed
    # Stations are regularly spaced along the guide. Leave one bend amplitude
    # on each side of the conflict, then ease back into the original curve.
    span = max(2, int(np.ceil(bend_m/STEP_M)))
    weights = np.ones(len(proposed))
    for k in np.unique(pairs):
        lo,hi = max(0,k-3*span), min(len(weights),k+2+3*span)
        distance = np.minimum(abs(np.arange(lo,hi)-k),abs(np.arange(lo,hi)-(k+1)))
        t = np.clip((distance-span)/(2.*span),0.,1.)
        weights[lo:hi] = np.minimum(weights[lo:hi],t*t*(3.-2.*t))
    return guide+(proposed-guide)*weights[:,None]


def terrain_context(root, box, *, protect_rift_rim=False):
    paths,sources = {},{}
    for name,(rel,expected) in INPUTS.items():
        path=resolve_asset(root,rel)
        sources[name]=checked_sha(path,expected)
        paths[name]=path
    cls=grid_window(paths['partition'],'cls',box)
    floor=rift_window(paths['rift_floor'],box)
    if protect_rift_rim:
        floor=ndimage.binary_dilation(floor|(cls==10),structure=np.ones((3,3),bool),iterations=2)
    valid=(np.isin(cls,[8,12]) & (grid_window(paths['partition'],'lake_id',box)==0)
           & (grid_window(paths['fjord_district'],'lp',box)==0) & ~floor)
    # Use mapped mountain, hill and structural ground as high-ground cues. This
    # field is a relative preference only. No previous elevation is adopted.
    high=np.isin(cls,[4,5,6,7,9,10,11])
    return valid,high,sources


def fit(edge, graph, transform, valid, high, origin, bend_m, seed, *, fit_tight_turns=False):
    from cearoi_channels_v1 import meander_course
    guide=np.asarray(edge['native_yx'],dtype=float)
    guide_s, base=stations(guide,transform)
    require(5<=len(base)<=125000,'Reach outside the bounded R25-4 station range')
    # Ease the pixel corners at local scale and keep the support transitions at both pins.
    sm=ndimage.gaussian_filter1d(base, sigma=4., axis=0, mode='nearest')
    taper=np.minimum(1.,np.minimum(guide_s,guide_s[-1]-guide_s)/500.)[:,None]
    base=base+taper*(sm-base)
    lat,_=transform.latlon(*base.T)
    dy,dx=transform.step_km(lat)
    scale=np.column_stack((np.broadcast_to(dy,lat.shape),np.broadcast_to(dx,lat.shape)))*1000.
    tangent=np.gradient(base,axis=0)*scale
    unit=tangent/np.linalg.norm(tangent,axis=1)[:,None]
    normal=np.column_stack((-unit[:,1],unit[:,0]))/scale
    radius=int(np.ceil(bend_m/STEP_M))+2
    offsets=np.arange(-radius,radius+1)*STEP_M
    chart=base[None,:,:]+normal[None,:,:]*offsets[:,None,None]
    local=(chart-origin).transpose(2,0,1)
    require(np.all(local>=0) and np.all(local[0]<valid.shape[0]-1) and np.all(local[1]<valid.shape[1]-1),
            'Incomplete river terrain context')
    allowed=ndimage.map_coordinates(valid.astype(np.uint8),local,order=0).astype(bool)
    if high.any():
        distance=ndimage.distance_transform_edt(~high,sampling=scale[len(scale)//2])
        cost=ndimage.map_coordinates(-distance,local,order=1)
    else:
        cost=None
    datum=np.array([[radius,0.],[radius,float(len(base)-1)]])
    # The inherited width parameter selects wavelengths; it does not set a river width.
    proposed=meander_course(datum,seed,('D112',edge['id']),bend_m/STEP_M,2.,
                            terrain=cost,valid=allowed,h=1.,terrain_gain=.25,terrain_iters=1)
    cross=(proposed[:,0]-radius)*STEP_M
    candidate=base+cross[:,None]*normal
    candidate[[0,-1]]=guide[[0,-1]]
    if fit_tight_turns:
        candidate=fit_inside_tight_turns(base,candidate,bend_m)
        cross=np.sum(((candidate-base)*scale)*(normal*scale),axis=1)
    s, line=stations(candidate,transform)
    cells=crossed_cells(line)
    local_cells=cells-origin
    require(valid[tuple(local_cells.T)].all(),'Course would enter protected ground or water')
    require(not self_crosses(line),'Proposed river crosses its own course')
    for other in graph['edges']:
        if other['id']==edge['id']:
            continue
        coarse=np.asarray(other['native_yx'])
        for a,b in zip(coarse[:-1],coarse[1:]):
            ix=np.flatnonzero(crosses(a,b,line[:-1],line[1:]))
            for i in ix:
                at_pin = ((i==0 and (np.array_equal(line[0],a) or np.array_equal(line[0],b))) or
                          (i==len(line)-2 and (np.array_equal(line[-1],a) or np.array_equal(line[-1],b))))
                require(at_pin,'Proposed river crosses a different authored branch')
    arrays=dict(chainage_m=s,native_yx=line)
    return arrays,dict(guide_length_m=float(guide_s[-1]),realized_length_m=float(s[-1]),
                       construction_offset_range_m=[float(cross.min()),float(cross.max())],
                       crossed_native_cells=len(cells),high_ground_cues=bool(high.any()),
                       maximum_station_chord_m=float(np.diff(chain(line,transform)).max()))


def execute_course(p,root,out,*,resume=False,on_phase=None):
    from cearoi_native_geom_v1 import NativeTransform
    import cearoi_channels_v1, cearoi_metric_v1, cearoi_seeds_v1
    exact_keys(p,{'schema','edge_id','stations','bend_limit_m','seed'},'Authored river reach request')
    bend=p['bend_limit_m']
    require(type(bend) in (int,float) and 50<=bend<=1500 and type(p['seed']) is int,'Invalid bend fit')
    declared.require_inside('lp',[0,0,*NATIVE_SHAPE],root=root)
    ref=lp_mega_rivers.REFERENCE
    path=resolve_asset(MODEL.parents[1],ref['path'])
    checked_sha(path,ref['sha256'])
    graph=load_json(path)
    edges={e['id']:e for e in graph['edges']}
    require(p['edge_id'] in edges,'Unknown LP river edge')
    edge, approach=lp_mega_rivers.fitting_edge(MODEL.parents[1],edges[p['edge_id']])
    guide=np.asarray(edge['native_yx'])
    origin=np.maximum(0,np.floor(guide.min(axis=0)).astype(int)-32)
    end=np.minimum(NATIVE_SHAPE,np.ceil(guide.max(axis=0)).astype(int)+33)
    box=[*map(int,origin),*map(int,end)]
    valid,high,sources=terrain_context(root,box,protect_rift_rim=approach is not None)
    if approach:
        sources['rift_approach'] = approach
    transform_path=resolve_asset(root,TRANSFORM)
    sources['transform']=checked_sha(transform_path,TRANSFORM_SHA)
    transform=NativeTransform.from_json(transform_path)
    require(not transform.reflect and transform.t['rotation_deg']==0,'Orthogonal LP metric required')
    values,measures=fit(edge,graph,transform,valid,high,origin,bend,p['seed'])
    total=len(values['chainage_m'])
    a,b=(0,total) if p['stations'] is None else p['stations']
    require(type(a) is int and type(b) is int and 0<=a<b<=total,'Invalid station slice')
    code={name:file_identity(MODEL/name)['sha256'] for name in
          ('district_carver.py','lp_river_meanders.py','lp_mega_rivers.py','lp_district_window.py')}
    for module in (cearoi_channels_v1,cearoi_metric_v1,cearoi_seeds_v1):
        code[module.__name__]=file_identity(Path(module.__file__))['sha256']
    state=dict(schema=SCHEMA,request=p,code=code,geography=sources,guide=ref,terrain_bbox=box,
               total_stations=total,station_slice=[a,b],controls=measures,
               placement='R25-4 course between fixed pins; mapped high ground guides the bends. Fine bed and flow pending.',
               adopted=False)
    signature=hashlib.sha256(canonical_bytes(state)).hexdigest()
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    with _writer_lock(out/'carver.lock'):
        store=CheckpointStore(out/'journal',signature,max_blob_bytes=(b-a)*50+16384,max_entries=1)
        existing=store.recover()
        if existing:
            require(resume,'Existing river course needs explicit resume')
        else:
            with io.BytesIO() as buffer:
                np.savez_compressed(buffer,**{k:v[a:b] for k,v in values.items()})
                store.commit(buffer.getvalue(),state,on_phase=on_phase)
    return state
