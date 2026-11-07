"""Repair source basin routing to retain plural immutable receiving ports.
REUSE CHECK: F77 source_guided_drainage_witness / basin-spill MST and F59
prescribed_forest_witness; S21 raw drainage. Extend that same graph algorithm,
not a new terrain model, fitter, runner or source bank. Default path unchanged.
Derived virtual receiving basin; see earth_feature_adaptation_v1.md.
"""
import ast,hashlib
from pathlib import Path
p=Path(__file__).resolve().parents[1];raw=(p/'l3_plains_stage_v77.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='b048b0fbc8f60deee71d57d54a9e2235c1d5b65820dfcb1765d4955231321976'
s=raw.decode();t=s
mark="    if routing_method not in ('excavation_cost','priority_flood','basin_spill'):"
assert t.count(mark)==1
t=t.replace(mark,"""    if routing_method=='basin_spill_multiport':
        if prescribed_edges is not None or receiving_pair is not None:
            raise ValueError('Multiport routing cannot override prescribed branch/port')
        parents,basin_report=_earth_basin_spill_tree(proposal,free,metric,ids,lookup,root,pairs,
            ports=ports,fixed_base=base)
        combined=recv.copy();combined.ravel()[ids]=parents
        witness,edges,drops,report=prescribed_forest_witness(base,proposal,valid,free,combined)
        if witness is None:raise ValueError('Multiport forest incompatible with fixed heights: '+str(report))
        report.update(routing_method='source_descent_multiport_basin_spill',basin_connections=basin_report,
            immutable_receiving_pairs=len(ports),excluded_reentry_pairs=reentry,
            changed_free_receivers=int(np.sum(parents!=rf[ids])))
        return witness,edges,drops,report
"""+mark)
t=t.replace('def _earth_basin_spill_tree(proposal, free, metric, ids, lookup, root, pairs):',
'''def _earth_basin_spill_tree(proposal, free, metric, ids, lookup, root, pairs, *, ports=None, fixed_base=None):''')
start=t.index('def _earth_basin_spill_tree(');end=t.index('\n\n\n\nfrom numba',start);b=t[start:end]
old="""    linked=receiver>=0;parent[linked]=lookup[receiver[linked]];parent[root]=-1
    original=parent.copy();ends=np.arange(len(ids),dtype=np.int64)"""
new="""    linked=receiver>=0;parent[linked]=lookup[receiver[linked]]
    multi=ports is not None;exits=None;virtual=len(ids);elevation=proposal.ravel()[ids]
    if multi:
        # ALL terrain families still require 6-12 qualified GIS/image references.
        # The virtual node means the SAME verified immutable destination, not
        # an invented outlet elevation. Each real port retains its held height.
        ports=np.asarray(ports);fixed=np.asarray(fixed_base)
        if ports.ndim!=2 or ports.shape[1]!=2 or not len(ports) or fixed.shape!=proposal.shape:
            raise ValueError('Multiport registration')
        if not free.ravel()[ports[:,0]].all() or free.ravel()[ports[:,1]].any():raise ValueError('Multiport ownership')
        w=proposal.shape[1];exits=np.full(virtual,-1,np.int64)
        def slopes(a,z_to,q):
            dy=q//w-a//w;dx=q%w-a%w
            distance=1000*np.hypot(dy*np.asarray(metric['gyy']).ravel()[a]+dx*np.asarray(metric['gyx']).ravel()[a],
                dy*np.asarray(metric['gxy']).ravel()[a]+dx*np.asarray(metric['gxx']).ravel()[a])
            return (proposal.ravel()[a]-z_to)/distance
        best=np.zeros(virtual);best[linked]=slopes(ids[linked],proposal.ravel()[receiver[linked]],receiver[linked])
        pp=ports[:,0];qq=ports[:,1];ps=slopes(pp,fixed.ravel()[qq],qq)
        # Exact maximum source-descent per node; deterministic height/id ties.
        rank=np.lexsort((qq,-ps,pp));sp=pp[rank];take=rank[np.r_[True,sp[1:]!=sp[:-1]]]
        ix=lookup[pp[take]];better=ps[take]>best[ix];ix=ix[better];chosen=take[better]
        parent[ix]=virtual;exits[ix]=qq[chosen]
        parent=np.r_[parent,-1];root=virtual
    else:parent[root]=-1
    original=parent.copy();ends=np.arange(len(parent),dtype=np.int64)"""
assert b.count(old)==1;b=b.replace(old,new)
b=b.replace('if count==1:return parent,dict(source_basins=1,changed_raw_receivers=0,spill_links=0)',"""    # Shared final conversion keeps fixed-port IDs separate from basin IDs.
    def finish(report):
        if not multi:return parent,report
        dest=parent[:virtual];to_fixed=dest==virtual
        if np.any(dest<0) or np.any(dest>virtual) or np.any(exits[to_fixed]<0):raise ValueError('Unresolved multiport forest')
        result=np.empty(virtual,np.int64);result[~to_fixed]=ids[dest[~to_fixed]];result[to_fixed]=exits[to_fixed]
        report.update(selected_exit_edges=int(to_fixed.sum()),eligible_exit_edges=len(ports))
        return result,report
    if count==1:return finish(dict(source_basins=1,changed_raw_receivers=0,spill_links=0))""".lstrip())
# Preserve normal edge ordering exactly when optional mode is disabled.
b=b.replace("p=lookup[pp];q=lookup[qq];a=basins[p];b=basins[q];different=a!=b", """p=lookup[pp];q=lookup[qq];fixed_ids=np.full(len(p),-1,np.int64)
    level=np.maximum(elevation[p],elevation[q])
    if multi:
        p=np.r_[p,lookup[ports[:,0]]];q=np.r_[q,np.full(len(ports),virtual)]
        fixed_ids=np.r_[fixed_ids,ports[:,1]]
        level=np.r_[level,np.maximum(proposal.ravel()[ports[:,0]],fixed.ravel()[ports[:,1]])]
    a=basins[p];b=basins[q];different=a!=b""")
b=b.replace('p=p[different];q=q[different];a=a[different];b=b[different]', 'p=p[different];q=q[different];a=a[different];b=b[different];level=level[different];fixed_ids=fixed_ids[different]')
b=b.replace('    elevation=proposal.ravel()[ids];level=np.maximum(elevation[p],elevation[q])\n','')
b=b.replace('level=level[order]\n','level=level[order];fixed_ids=fixed_ids[order]\n')
b=b.replace('level=level[first]\n','level=level[first];fixed_ids=fixed_ids[first]\n')
b=b.replace('passes={(int(i),int(j)):(int(x),int(y)) for i,j,x,y in zip(a,b,p,q)}','passes={(int(i),int(j)):(int(x),int(y),int(f)) for i,j,x,y,f in zip(a,b,p,q,fixed_ids)}')
b=b.replace('x,y=passes[key];inside,outside=', 'x,y,fixed_id=passes[key];inside,outside=')
b=b.replace('old=int(parent[node]);parent[node]=next_receiver;next_receiver=node;node=old;steps+=1', '''old=int(parent[node]);parent[node]=next_receiver
            if multi and next_receiver==virtual:exits[node]=fixed_id
            next_receiver=node;node=old;steps+=1''')
b=b.replace('return parent,dict(source_basins=count,changed_raw_receivers=changed,spill_links=count-1,','return finish(dict(source_basins=count,changed_raw_receivers=changed,spill_links=count-1,')
b=b.replace('maximum_spill_m=float(level.max()))','maximum_spill_m=float(level.max())))')
t=t[:start]+b+t[end:]
funcs=lambda z:{n.name:ast.dump(n) for n in ast.parse(z).body if isinstance(n,ast.FunctionDef)}
a,c=funcs(s),funcs(t);assert {k for k in a if a[k]!=c[k]}=={'source_guided_drainage_witness','_earth_basin_spill_tree'}
dest=p/'l3_plains_stage_v78.py';assert not dest.exists();dest.write_text(t,encoding='utf-8',newline='\n')
print('F78: optional plural-port basin-spill forest; fitter and production entry unchanged')
