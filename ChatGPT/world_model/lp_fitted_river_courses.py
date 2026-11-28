"""Clip checked 50 m controls to an LP district request, retaining crossings and river chainage."""
from pathlib import Path

import numpy as np

from .contracts import ContractError
from .safe_io import file_identity, load_json

RELEASE = 'releases/lp-drawn-plain-river-courses-9c360b7a47a1.json'
RELEASE_SHA256 = 'c516b7cd44cb58b4af720be33d6e3315c57be01e3d72ac318dbebd13c4151dce'
POLICY = Path(__file__).parent/'evidence/rg28/EXTERNAL_RETENTION.json'


def clip_course(line, chainage, box):
    """Yield ordered fragments inside the half-open rectangle of native cell footprints."""
    low=np.asarray(box[:2],float)-.5
    high=np.asarray(box[2:],float)-.5
    a=line[:-1]
    delta=np.diff(line,axis=0)
    enter=np.zeros(len(a))
    leave=np.ones(len(a))
    for axis in range(2):
        moving=delta[:,axis]!=0.
        parallel_out=~moving & ((a[:,axis]<low[axis]) | (a[:,axis]>=high[axis]))
        leave[parallel_out]=-1.
        t0=(low[axis]-a[moving,axis])/delta[moving,axis]
        t1=(high[axis]-a[moving,axis])/delta[moving,axis]
        enter[moving]=np.maximum(enter[moving],np.minimum(t0,t1))
        leave[moving]=np.minimum(leave[moving],np.maximum(t0,t1))
    ix=np.flatnonzero(enter<leave)
    if not len(ix):
        return
    split=(np.diff(ix)!=1) | (leave[ix[:-1]]<1.) | (enter[ix[1:]]>0.)
    for run in np.split(ix, np.flatnonzero(split)+1):
        first,last=int(run[0]),int(run[-1])
        # Preserve exact source vertices at full-segment endpoints to keep adjacent jobs identical.
        start=a[first] if enter[first]==0. else a[first]+enter[first]*delta[first]
        end=line[last+1] if leave[last]==1. else a[last]+leave[last]*delta[last]
        before=chainage[first]+enter[first]*(chainage[first+1]-chainage[first])
        after=chainage[last+1] if leave[last]==1. else chainage[last]+leave[last]*(chainage[last+1]-chainage[last])
        yield np.vstack((start,line[first+1:last+1],end)),np.r_[before,chainage[first+1:last+1],after]


def window(box, store=None):
    root=Path(store) if store is not None else Path(load_json(POLICY)['destination'])
    receipt=root/RELEASE
    if not receipt.is_file() or file_identity(receipt)['sha256']!=RELEASE_SHA256:
        raise ContractError('The verified 50 m LP river course release is required')
    release=load_json(receipt)
    paths={}
    for rel,identity in release['files'].items():
        path=root/rel
        if file_identity(path)!=identity:
            raise ContractError('Changed LP river course input '+rel)
        paths[path.suffix]=path
    doc=load_json(paths['.json'])
    points,distances,ids,pieces=[],[],[],[]
    with np.load(paths['.npz'],allow_pickle=False) as f:
        lines,chain,offsets=f['native_yx'],f['chainage_m'],f['offsets']
    for edge in doc['edges']:
        for reach in edge['intervals']:
            k=reach['part']
            sl=slice(offsets[k],offsets[k+1])
            for x,s in clip_course(lines[sl],chain[sl],box):
                points.append(x)
                distances.append(s)
                ids.append(k)
                pieces.append(dict(edge=edge['edge'],system=edge['system'],part=k,flow=edge['direction']))
    fields=dict(fitted_river_native_yx=np.vstack(points) if points else np.empty((0,2)),
                fitted_river_chainage_m=np.concatenate(distances) if distances else np.empty(0),
                fitted_river_offsets=np.r_[0,np.cumsum([len(x) for x in points],dtype=np.int64)],
                fitted_river_part=np.asarray(ids,dtype=np.int32))
    return fields,dict(release=RELEASE,sha256=RELEASE_SHA256,pieces=pieces,units='metres along each fitted part')
