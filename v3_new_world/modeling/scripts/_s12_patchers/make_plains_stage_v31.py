"""Preserve source descent branches while repairing basin connections.
REUSE CHECK: v30 exact-boundary witness, source-support v19 raw D8,
SciPy MST already used by fjord-districts v1 (that code connects drawn fjord
fragments, not DEM basins). Integrity v9's locked hybrid flood cannot certify
these incoming bounds. This extends the existing witness, not a second model.
Cordonnier et al. 2019, doi:10.5194/esurf-7-549-2019, sections 2.1-2.3.1:
lowest interbasin passes, basin MST, reversal of only pass-to-pit paths.
"""
from pathlib import Path
import hashlib,ast
here=Path(__file__).resolve().parents[1];raw=(here/'l3_plains_stage_v30.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='aeea2a3acc47eae5cae66ede08cb4fa2a1dca3276a26694ee83a8e49bdec30cd'
body=raw.decode()
body=body.replace("routing_method not in ('excavation_cost','priority_flood')","routing_method not in ('excavation_cost','priority_flood','basin_spill')")
mark="    if routing_method=='priority_flood':\n        # The existing"
assert body.count(mark)==1
body=body.replace(mark,"""    if routing_method=='basin_spill':
        parent,basin_report=_earth_basin_spill_tree(proposal,free,metric,ids,lookup,root,pairs)
    elif routing_method=='priority_flood':
        # The existing""")
mark='    return witness,edges,drops,report';assert body.count(mark)==1
body=body.replace(mark,"""    if routing_method=='basin_spill':
        report['routing_method']='source_descent_with_basin_spill_path_reversal'
        report['cost_units']=None;report['basin_connections']=basin_report
        report['limitations'][0]='Only numerical basin-spill connectivity is inferred; no lake removal, erosion history or terrain acceptance is established.'
    return witness,edges,drops,report""")
body+='''

def _earth_basin_spill_tree(proposal, free, metric, ids, lookup, root, pairs):
    """Cordonnier 2019 basin MST + path reversal; keep other source branches.

    ALL terrain families require 6-12 fine GIS/image references before and
    after shaping. This numerical graph is neither prescribed hydrology nor
    a licence to drain real lakes; caller must qualify geography and source.
    """
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import minimum_spanning_tree, breadth_first_order
    import l3_source_support_v19 as support
    graph=support.raw_drainage_transfer(proposal,free,metric)
    receiver=graph['receivers'].ravel()[ids];parent=np.full(len(ids),-1,np.int64)
    linked=receiver>=0;parent[linked]=lookup[receiver[linked]];parent[root]=-1
    original=parent.copy();ends=np.arange(len(ids),dtype=np.int64)
    linked=parent>=0;ends[linked]=parent[linked]
    for _ in range(len(ids).bit_length()+1):
        nxt=ends[ends]
        if np.array_equal(nxt,ends):break
        ends=nxt
    else:raise ValueError('Cyclic raw source descent')
    sinks,basins=np.unique(ends,return_inverse=True);count=len(sinks);root_basin=int(basins[root])
    if count==1:return parent,dict(source_basins=1,changed_raw_receivers=0,spill_links=0)
    pp=np.concatenate([p for p,q,dy,dx in pairs]);qq=np.concatenate([q for p,q,dy,dx in pairs])
    p=lookup[pp];q=lookup[qq];a=basins[p];b=basins[q];different=a!=b
    p=p[different];q=q[different];a=a[different];b=b[different]
    swap=a>b;p,q=np.where(swap,q,p),np.where(swap,p,q);a,b=np.minimum(a,b),np.maximum(a,b)
    elevation=proposal.ravel()[ids];level=np.maximum(elevation[p],elevation[q])
    order=np.lexsort((q,p,level,b,a));p=p[order];q=q[order];a=a[order];b=b[order];level=level[order]
    first=np.r_[True,(a[1:]!=a[:-1])|(b[1:]!=b[:-1])]
    p=p[first];q=q[first];a=a[first];b=b[first];level=level[first]
    # Every spanning tree has count-1 edges. A constant positive offset leaves
    # its minimum unchanged and prevents sparse zero edges disappearing.
    weight=level-level.min()+1.
    adjacency=coo_matrix((np.r_[weight,weight],(np.r_[a,b],np.r_[b,a])),shape=(count,count)).tocsr()
    tree=minimum_spanning_tree(adjacency);tree=(tree+tree.T).tocsr()
    order,predecessor=breadth_first_order(tree,root_basin,directed=False,return_predecessors=True)
    if len(order)!=count:raise ValueError('Disconnected source-guided editable domain')
    passes={(int(i),int(j)):(int(x),int(y)) for i,j,x,y in zip(a,b,p,q)}
    for basin in order[1:]:
        downstream=int(predecessor[basin]);key=(min(int(basin),downstream),max(int(basin),downstream))
        x,y=passes[key];inside,outside=(x,y) if basin==key[0] else (y,x)
        node=inside;next_receiver=outside;steps=0
        while node>=0:
            old=int(parent[node]);parent[node]=next_receiver;next_receiver=node;node=old;steps+=1
            if steps>len(ids):raise ValueError('Cycle during source branch reversal')
    # The caller's complete tree walk independently refuses cycles/disconnection.
    changed=int(np.sum(parent!=original))
    return parent,dict(source_basins=count,changed_raw_receivers=changed,spill_links=count-1,
        preserved_raw_receivers=len(ids)-changed,minimum_spill_m=float(level.min()),maximum_spill_m=float(level.max()))
'''
old={n.name:ast.dump(n) for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef)}
new={n.name:ast.dump(n) for n in ast.parse(body).body if isinstance(n,ast.FunctionDef)}
assert all(new[k]==v for k,v in old.items() if k!='source_guided_drainage_witness')
data=('# REUSE CHECK v31: retain source branches with basin spill path reversal; see patcher.\n'+body).encode();p=here/'l3_plains_stage_v31.py'
if p.exists():assert p.read_bytes()==data
else:p.write_bytes(data)
print(p.name,hashlib.sha256(data).hexdigest())
