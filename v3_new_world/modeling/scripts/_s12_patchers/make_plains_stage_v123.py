"""Reuse the connected sampler and gradient fitter with censored edges.
REUSE CHECK: F122 exact retained samples; F120 pair-gradient objective;
7 November saved coverage shows measured centres but eight unknown edges.
Unknown Earth observations stay unknown. Only Cëaroi's fitted field may
infer slopes from its connected measured neighbourhood and authored controls.
"""
from pathlib import Path
import ast
p=Path(__file__).resolve().parents[1];old=(p/'l3_plains_stage_v122.py').read_text(encoding='utf-8')
start=old.index('def join_earth_gradients(');end=old.index('\ndef _downhill_gradient_fit',start);part=old[start:end]
def change(a,b):
 global part
 assert part.count(a)==1,a
 part=part.replace(a,b,1)
change('rectangular_bounded=False, bounded_constraints=False):','rectangular_bounded=False, bounded_constraints=False, observed_edges_only=False):')
change("    base=np.asarray(base_m);v=np.asarray(valid);fixed=np.asarray(held)","""    if type(observed_edges_only) is not bool:raise ValueError('Explicit observed-edge policy required')
    if observed_edges_only and (bounded_constraints or rectangular_direct or rectangular_bounded):raise ValueError('Observed edges require ordinary graph assembly')
    base=np.asarray(base_m);v=np.asarray(valid);fixed=np.asarray(held)""")
change('        use=vf[p]&vf[q]\n        if not np.isfinite(g[use])', '''        use=vf[p]&vf[q]
        if observed_edges_only:
            # ALL terrain subclasses require6-12 varied fine GIS/image
            # references and final fidelity/no-copy checks. Zero means an
            # absent observation, never an observed flat slope. Do not alter
            # source data or drop target cells to hide missing support.
            if not np.isfinite(c[use]).all() or np.any(c[use]<0):raise ValueError('Invalid observed-edge weights')
            use &= c>0
        if not np.isfinite(g[use])''')
change('    m=int(free.sum())', '''    if observed_edges_only:
        from scipy.sparse.csgraph import connected_components
        graph=coo_matrix((np.ones(2*len(p)),(np.r_[p,q],np.r_[q,p])),shape=(n,n)).tocsr()
        _,labels=connected_components(graph,directed=False)
        anchors=np.unique(labels[np.flatnonzero(v&fixed)])
        if not np.isin(labels[np.flatnonzero(free)],anchors).all():raise ValueError('Unanchored observed-gradient component')
    m=int(free.sum())''')
text=old[:start]+part+old[end:]
helper='''
def complete_connected_observations(guidance, samples, known, units):
    """Complete actual-target support using retained measured pairs only.

    ALL subclasses start/finish against6-12 varied qualified fine GIS/image
    examples. Unknown Earth values remain NaN. Missing slope observations get
    zero weight; they are not zero-slope constraints or source reconstruction.
    Cëaroi fitting must prove connectivity and all physical/fidelity gates.
    """
    a=np.asarray(samples,float);k=np.asarray(known);units=list(units)
    if a.shape!=k.shape or a.ndim!=3 or k.dtype.kind!='b' or len(units)!=len(a) or not 6<=len(units)<=12:raise ValueError('Observed source registration')
    if len({u['reference_id'] for u in units})!=len(units) or not np.isfinite(a[k]).all():raise ValueError('Reference identity/finite observations')
    out={key:np.array(value,copy=True) for key,value in guidance.items()};required=out['required'];owner=out['owner'];seed=out['seed']
    if required.shape!=a.shape[1:] or required.dtype.kind!='b':raise ValueError('Target observation domain')
    missing=required&~out['valid'];preference=out['preferred_owner']
    # Preserve all accepted sampled ownership. Newly supported centres prefer
    # the same accepted owner, then the existing deterministic bank order.
    for preferred in (True,False):
        for i,u in enumerate(units):
            take=missing&k[i]&((preference==u['unit_id']) if preferred else True)
            owner[take]=u['unit_id'];seed[take]=a[i][take]+u['datum_shift_m'];missing[take]=False
    if missing.any():raise ValueError('Unobserved target centre; no reconstruction permitted')
    out['valid']=required.copy();summary=[]
    for axis,key,weight_key in ((1,'east_difference_m','east_conductance'),(0,'south_difference_m','south_conductance')):
        left=(slice(None),slice(None,-1)) if axis==1 else (slice(None,-1),slice(None))
        right=(slice(None),slice(1,None)) if axis==1 else (slice(1,None),slice(None))
        wanted=required[left]&required[right];g=out[key];absent=wanted&~np.isfinite(g);count=np.zeros(g.shape,np.int16);total=np.zeros(g.shape)
        pairs=[v[left]&v[right] for v in k]
        # Use the same adjacent-donor mean as the existing sampler wherever
        # those donors have both measured endpoints. Fallback is an observed
        # complete pair from another already placed source, never a height mix.
        for i,u in enumerate(units):
            take=absent&pairs[i]&((owner[left]==u['unit_id'])|(owner[right]==u['unit_id']))
            total[take]+=(a[i][right]-a[i][left])[take];count[take]+=1
        for i,u in enumerate(units):
            take=absent&(count==0)&pairs[i];total[take]=(a[i][right]-a[i][left])[take];count[take]=1
        take=absent&(count>0);g[take]=total[take]/count[take];weight=(wanted&np.isfinite(g)).astype(float);out[weight_key]=weight
        summary.append(dict(axis=axis,new_measured_edges=int(take.sum()),unobserved_edges=int((wanted&(weight==0)).sum())))
    return out,dict(status='MEASURED_CONNECTED_OBSERVATIONS_NOT_TERRAIN',new_measured_centres=int((required&~np.asarray(guidance['valid'])).sum()),edges=summary,earth_values_reconstructed=0,terrain_attempts=0,limitations=['Zero-weight edges have no source slope observation; actual target inference requires the connected fitting graph.','Complete banks, physical drainage, morphological fidelity and regional novelty remain separate gates.'])

'''
pos=text.index('def prepare_earth_branch_field(');text=text[:pos]+helper+text[pos:];ast.parse(text)
fa=lambda t:{n.name:ast.dump(n) for n in ast.parse(t).body if isinstance(n,ast.FunctionDef)}
aa,bb=fa(old),fa(text);assert all(v==bb[key] for key,v in aa.items() if key!='join_earth_gradients')
dest=p/'l3_plains_stage_v123.py';assert not dest.exists();dest.write_text(text,encoding='utf-8');print(dest)
