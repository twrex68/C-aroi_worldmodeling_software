"""Bind complete source tributaries without imposing crop-edge outlets.

REUSE CHECK: source-support v18 raw metric D8 and route-v3 graph order already
own the routing primitives. The saved scratch structure inventory uses forced
edge seeds and only 75 m views; extend the existing support producer for actual
fine-source feature masks and outlet correspondences. No new solver/runner.
Parent functions remain AST-identical. See earth_feature_adaptation_v1.md.
"""
from pathlib import Path
import ast,hashlib
here=Path(__file__).resolve().parents[1];raw=(here/'l3_source_support_v18.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='3e1f4890f40cc4f7012ed10020336c547c6d6a0784da5413a49254fd16f618c6'
addition=r'''


_FEATURE_KERNELS = None


def complete_source_features(height, valid, eligible, metric, area_km2, minimum_area_km2):
    """Disjoint maximal complete upstream D8 trees inside source eligibility.

    Crop-edge cells remain possible inflows, not forced outlets. A feature is
    complete only if every upstream cell is eligible and none touches the valid
    frame edge. The outlet is a cut SECTION of a descending source tributary,
    not a water body or a certified perennial stream. No filling is performed.
    minimum_area_km2 is a declared inventory screen, not a naturalness gate.
    ALL terrain families still need 6-12 varied fine GIS/imagery examples before
    shaping and saved-output comparisons; a graph does not certify fidelity.
    """
    global _FEATURE_KERNELS
    from scipy.ndimage import find_objects
    from numba import njit
    if eligible.shape!=height.shape or eligible.dtype.kind!='b' or np.any(eligible&~valid):
        raise ValueError('Source feature eligibility registration')
    area=np.asarray(area_km2,dtype=np.float64)
    if area.shape!=height.shape or not np.isfinite(area[valid]).all() or np.any(area[valid]<=0):
        raise ValueError('Source feature physical areas')
    if not np.isfinite(minimum_area_km2) or minimum_area_km2<=0:
        raise ValueError('Explicit positive inventory area required')
    graph=raw_drainage_transfer(height,valid,metric)
    recv=graph['receivers'].ravel();order,ok=_TRANSFER_KERNELS[1](recv,valid.ravel())
    if not ok:raise ValueError('Source graph not acyclic')
    if _FEATURE_KERNELS is None:
        @njit(cache=False)
        def aggregate(order,recv,own,area):
            complete=own.copy();total=area.copy();degree=np.zeros(len(recv),np.int32)
            for i in order:
                j=recv[i]
                if j>=0:
                    complete[j]=complete[j] and complete[i]
                    total[j]+=total[i];degree[j]+=1
            return complete,total,degree
        @njit(cache=False)
        def partition(order,recv,candidates):
            labels=np.zeros(len(recv),np.int32);roots=np.empty(len(recv),np.int64);n=0
            for k in range(len(order)-1,-1,-1):
                i=order[k];j=recv[i]
                if j>=0 and labels[j]>0:labels[i]=labels[j]
                elif candidates[i]:
                    n+=1;labels[i]=n;roots[n-1]=i
            return labels,roots[:n]
        _FEATURE_KERNELS=(aggregate,partition)
    own=(eligible&~graph['edge']).ravel()
    complete,total,degree=_FEATURE_KERNELS[0](order,recv,own,np.where(valid,area,0).ravel())
    candidates=complete&(total>=minimum_area_km2)&(degree>=2)&(recv>=0)
    labels,roots=_FEATURE_KERNELS[1](order,recv,candidates)
    labelled=labels>0
    if not np.all(own[labelled]):raise ValueError('Incomplete source feature')
    counts=np.bincount(labels,minlength=len(roots)+1)
    areas=np.bincount(labels,weights=np.where(valid,area,0).ravel(),minlength=len(roots)+1)
    maxima=np.full(len(roots)+1,-np.inf);np.maximum.at(maxima,labels,height.ravel())
    boxes=find_objects(labels.reshape(height.shape));features=[];w=height.shape[1]
    for label_id,root in enumerate(roots,1):
        root=int(root);down=int(recv[root]);y,x=divmod(root,w);ys,xs=boxes[label_id-1]
        if not height.ravel()[down]<height.ravel()[root]:raise ValueError('Non-descending source exit')
        if labels[down]==label_id:raise ValueError('Feature exit remains internal')
        features.append(dict(label=label_id,outlet_yx=[y,x],receiver_yx=list(map(int,divmod(down,w))),
            cells=int(counts[label_id]),area_km2=float(areas[label_id]),bbox_yxyx=[ys.start,ys.stop,xs.start,xs.stop],
            outlet_height_m=float(height[y,x]),exit_drop_m=float(height.ravel()[root]-height.ravel()[down]),
            relief_above_outlet_m=float(maxima[label_id]-height[y,x]),
            complete_upstream_eligible=True,frame_inflow_ancestors=0))
    result=dict(status='COMPLETE_DISCRETE_SOURCE_FEATURES_NOT_NATURAL_CHANNEL_CERTIFICATION',
        minimum_area_km2=float(minimum_area_km2),eligible_cells=int(eligible.sum()),covered_cells=int(labelled.sum()),
        raw_eligible_pits=int(np.sum(eligible.ravel()&(recv<0))),features=features,
        edge_policy='unforced possible inflows; reject any edge ancestor',
        limitations=['D8 quantizes direction; source resolution affects topology.',
        'All physical source features and human-work contamination still require imagery/landform review.',
        'Complete in this raw sampled graph, not a surveyed watershed or water-body ruling.'])
    return labels.reshape(height.shape),graph,result
'''
body='# REUSE CHECK v19: extend v18 raw routing and the saved source-tree inventory; see make_source_support_v19.py.\n'+raw.decode('utf-8')+addition
before={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
after={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(after[k]==v for k,v in before.items())
p=here/'l3_source_support_v19.py';data=body.encode('utf-8')
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
