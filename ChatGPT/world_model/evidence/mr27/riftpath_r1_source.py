"""Find a dry-side native route at the southern Riftlands without moving the marked ends."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import traceback

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.csgraph import dijkstra
from scipy.spatial import cKDTree

from current_inputs import verify_inputs
from verify_network import raster_cells
from world_model.lp_district_window import INPUTS, RIFT_BOX
from world_model.lp_mega_rivers import REFERENCE
from world_model.obligations import declared


def dense(line,step=.20):
    parts=[]
    for a,b in zip(line[:-1],line[1:]):
        n=max(1,int(np.ceil(np.linalg.norm(b-a)/step)))
        parts.append(a+(b-a)*(np.arange(n)/n)[:,None])
    return np.vstack([*parts,line[-1:]])


def shortest(inside,distance,start,end):
    """Choose a simple face-connected path and prefer cells close to the supplied course."""
    coords=np.argwhere(inside)
    codes=np.full(inside.shape,-1,np.int32)
    codes[tuple(coords.T)]=np.arange(len(coords),dtype=np.int32)
    rows,cols,weights=[],[],[]
    for sy,sx in ((0,1),(1,0),(1,1),(1,-1)):
        y,x=coords.T
        yy,xx=y+sy,x+sx
        q=(yy>=0)&(xx>=0)&(yy<inside.shape[0])&(xx<inside.shape[1])
        y,x,yy,xx=y[q],x[q],yy[q],xx[q]
        legal=inside[yy,xx]
        if sx and sy:
            legal &= inside[yy,x] & inside[y,xx]
        a,b=(y[legal],x[legal]),(yy[legal],xx[legal])
        rows.extend((codes[a],codes[b]))
        cols.extend((codes[b],codes[a]))
        loss=np.hypot(sy,sx)*(1.+(distance[a]+distance[b])**2/4.)
        weights.extend((loss,loss))
    graph=sparse.csr_matrix((np.concatenate(weights),(np.concatenate(rows),np.concatenate(cols))),
                            shape=(len(coords),len(coords)))
    bounds,parents=dijkstra(graph,indices=int(codes[start]),return_predecessors=True)
    last=int(codes[end])
    if not np.isfinite(bounds[last]):
        return None
    reverse=[last]
    while last!=codes[start]:
        last=int(parents[last])
        reverse.append(last)
    return coords[reverse[::-1]]


def run(args):
    native=Path(os.environ['CEAROI_ROOT'])
    declared.require_inside('lp',[0,0,7572,8192],root=native)
    verify_inputs()
    source=args.root/REFERENCE['path']
    assert sha256(source.read_bytes()).hexdigest()==REFERENCE['sha256']
    doc=json.loads(source.read_bytes())
    edge=next(e for e in doc['edges'] if e['id']=='ink-04-e01')
    line=np.array(edge['native_yx'])
    margin=doc['map_registration']['locator_margin_native_px']
    # Wide read box supports an explicit diagnostic if the 26 px screen cannot connect.
    pad=margin*3+6
    origin=np.floor(line.min(axis=0)).astype(int)-pad
    end=np.ceil(line.max(axis=0)).astype(int)+pad
    assert (origin>=0).all() and (end<np.array(doc['native_shape'])).all()
    sl=tuple(slice(int(l),int(r)) for l,r in zip(origin,end))
    def signed(name):
        rel,expected=INPUTS[name]
        path=native/rel
        assert sha256(path.read_bytes()).hexdigest()==expected
        return path
    with np.load(signed('partition')) as part:
        classes=part['cls'][sl]
        lakes=part['lake_id'][sl]
    y0,x0,y1,x1=RIFT_BOX
    mask=np.unpackbits(np.load(signed('rift_floor')),count=(y1-y0)*(x1-x0)).reshape(y1-y0,x1-x0)
    floor=np.zeros(classes.shape,bool)
    lo=np.maximum(origin,[y0,x0]); hi=np.minimum(end,[y1,x1])
    floor[lo[0]-origin[0]:hi[0]-origin[0],lo[1]-origin[1]:hi[1]-origin[1]]=mask[lo[0]-y0:hi[0]-y0,lo[1]-x0:hi[1]-x0]
    protected=ndimage.binary_dilation(floor|(classes==10),structure=np.ones((5,5),bool))
    legal=~protected & (classes>=3) & (lakes==0)
    local=line-origin
    affected=[i for i,(a,b) in enumerate(zip(local[:-1],local[1:]))
              if any(protected[p] for p in raster_cells([a,b]))]
    assert affected
    chain=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(local,axis=0),axis=1))]
    first=max(0,int(np.searchsorted(chain,chain[min(affected)]-2*margin))-1)
    last=min(len(line)-1,int(np.searchsorted(chain,chain[max(affected)+1]+2*margin)))
    old=local[first:last+1]
    tree=cKDTree(dense(old))
    centres=np.zeros_like(legal)
    idx=np.array(sorted(raster_cells(old)))
    centres[tuple(idx.T)]=True
    band=ndimage.distance_transform_edt(~centres)<=margin*3+2.
    search=np.argwhere(legal&band)
    distance=np.full(legal.shape,np.inf)
    distance[tuple(search.T)]=tree.query(search)[0]
    start,finish=[tuple(np.floor(v+.5).astype(int)) for v in (old[0],old[-1])]
    assert legal[start] and legal[finish]
    report=dict(source=REFERENCE,edge_id=edge['id'],source_vertex_indexes_replaced=[first,last],
        nominal_r78_r80_wall_segments=len(affected),lookup_margin_native_px=margin,
        protected='Exact R78 floor and R80 class 10, each with a two-cell Chebyshev rim guard; excludes named and other lake and marine cells on the fitted section.',
        status='NO_CANDIDATE',anchor_yx=[line[first].tolist(),line[last].tolist()],tests=[])
    for radius in (margin,margin*2,margin*3):
        inside=distance<=radius
        route=shortest(inside,distance,start,finish)
        report['tests'].append(dict(radius_native_px=radius,connected=route is not None))
        if route is None:
            continue
        stitched=np.vstack([local[:first+1],route,local[last:]])
        actual=(stitched+origin).tolist()
        assert actual[0]==line[0].tolist() and actual[-1]==line[-1].tolist()
        # Keep any untouched input coordinates bitwise, including both splice anchors.
        actual[:first+1]=line[:first+1].tolist()
        actual[first+1+len(route):]=line[last:].tolist()
        fitted_vec=np.vstack([old[0],route,old[-1]])
        fit_cells=np.array(sorted(raster_cells(fitted_vec)))
        assert legal[tuple(fit_cells.T)].all()
        all_cells=np.array(sorted(raster_cells(np.asarray(actual)-origin)))
        assert not protected[tuple(all_cells.T)].any()
        old_samples,new_samples=dense(old),dense(fitted_vec)
        # A 0.20 px sample gap contributes at most 0.10 px to either continuous bound.
        both=[float(cKDTree(v).query(u)[0].max()+.101) for u,v in ((old_samples,new_samples),(new_samples,old_samples))]
        report.update(status='WITHIN_LOOKUP_MARGIN' if max(both)<=margin else 'WIDER_CANDIDATE',
            original_to_fitted_upper_native_px=both[0],fitted_to_original_upper_native_px=both[1],
            rift_floor_hits=0,rift_rim_guard_hits=0,fitted_guide_cells=len(fit_cells),edge_endpoints_exact=True,
            full_edge_native_yx=actual,untouched_native_vertices=first+1+len(line)-last,
            scope='A coarse route option on the outer dry side. Riverbed elevations, detailed meanders and raw drainage must be solved on the terrain.')
        break
    (args.out/'RIFT_CORRIDOR.json').write_text(json.dumps(report,indent=1,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ('root','work','out'):
        parser.add_argument('--'+key,required=True,type=Path)
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    try:
        run(args)
    except Exception:
        (args.out/'FAILURE.txt').write_text(traceback.format_exc(),encoding='utf-8')
        raise
