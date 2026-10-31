"""Extend existing independent saved checks with physical raw-route gates.
REUSE CHECK: v2 owns saved terrain/source/provenance checks; E4 and sheet_geom
own the physical receivers. Trace saved before/after independently of producer
route reports. No second checker framework or replacement terrain capability.
"""
import ast,hashlib,os
from pathlib import Path
ROUTES='''    # Source cells must retain their actual receiving-water identity, not only height.
    import cearoi_erosion_v4 as ROUTING
    water=wet|np.isin(cls,(0,1,2))|(lake>0)
    sources=np.flatnonzero((masks['source_valley_active']|masks['outlets'])&~water)
    geometry=SG.sheet_geom(a.slug,*z.shape);H,W=z.shape
    geom=geometry.geom_grid(np.arange(H),np.arange(W))
    metric=[np.ascontiguousarray(geom[k],np.float32).ravel() for k in ('gyy','gxy','gyx','gxx')];del geom
    edge=np.zeros(z.shape,bool);edge[[0,-1]]=True;edge[:,[0,-1]]=True
    endpoints=[];dependency=None
    for name,height in [('before',before),('after',z)]:
        receiver,distance=ROUTING.steepest_receivers(np.asarray(height,float).ravel(),water|edge,*metric,H,W,False);del distance
        current=sources.copy();active=np.ones(len(sources),bool)
        for _ in range(H*W):
            if not active.any():break
            indices=np.flatnonzero(active);nxt=receiver[current[indices]]
            move=nxt>=0;current[indices[move]]=nxt[move];active[indices[~move]]=False
        else:raise AssertionError('Raw source route failed to terminate')
        endpoints.append(current)
        if name=='before' and '--preserve-source-routes' in contract['producer_command']:
            dependency=np.zeros(H*W,bool);front=sources[water.ravel()[current]]
            for _ in range(H*W):
                if not len(front):break
                dependency[front]=True;nxt=receiver[front];nxt=np.unique(nxt[nxt>=0]);front=nxt[~dependency[nxt]]
            else:raise AssertionError('Source dependency trace failed')
            dependency=nd.binary_dilation(dependency.reshape(z.shape),np.ones((3,3),bool))
        del receiver
    del metric,edge
    with np.load(Path(a.field)/f'{a.slug}_uplift_field.npz') as source:
        body=source['source_water_body_code'].ravel();feature=source['source_water_feature_id'].ravel()
    e0,e1=endpoints;connected=water.ravel()[e0]
    same=water.ravel()[e1]&(body[e0]==body[e1])&(feature[e0]==feature[e1])
    gates['prescribed_receiving_water_preserved']=bool(np.all(same[connected]))
    route_readback=dict(initially_connected=int(connected.sum()),regressions=int(np.count_nonzero(connected&~same)),
        changed_sources_yx=[list(map(int,divmod(int(v),W))) for v in sources[connected&~same]])
    if dependency is not None:
        hard|=dependency
        gates['receiver_dependency_exact']=bool(np.array_equal(z[dependency],before[dependency]))
        route_readback['dependency_cells']=int(dependency.sum())
    del body,feature
'''
def main():
 here=Path(__file__).resolve().parents[1];p=here/'_scratch/bed_full_contacts_20261030_v2.py'
 assert hashlib.sha256(p.read_bytes()).hexdigest()=='4d351bfa2a9b77369f0eeb55443a9b7deaeaf81e89c3b54b59583090cc3fdf5c'
 parent=p.read_text(encoding='utf8');body=parent
 old="    if stage=='fit_floor':"
 assert body.count(old)==1;body=body.replace(old,ROUTES+old)
 old="    gates['local_repair_survives']=all(r['closure_m']<.01 for r in local)"
 new=old+'''
    if '--preserve-spill' in contract['producer_command']:
        # Existing natural closure is retained; raised exits may not deepen it.
        spill_regressions=[]
        for pad in (48,96,128):
            ss=np.s_[y0-pad:y1+pad,x0-pad:x1+pad];q=np.asarray(z[ss],float);old=np.asarray(before[ss],float)
            dep=D._fill_from_edge(q,np.ones(q.shape,bool))-q;olddep=D._fill_from_edge(old,np.ones(old.shape,bool))-old
            bad=(olddep>.5)&((dep-olddep)>.5)&((q+dep-old-olddep)>.5)
            spill_regressions.append(int(bad.sum()))
        gates['local_existing_spills_preserved']=not any(spill_regressions)
'''
 assert body.count(old)==1;body=body.replace(old,new)
 old="    with receipt.open('x',encoding='utf8') as stream:"
 # Locate the downstream result's first matching durable publication only.
 start=body.index("if '--downstream-check' in sys.argv:")
 at=body.index(old,start)
 body=body[:at]+"    result['raw_prescribed_routes']=route_readback\n"+body[at:]
 ast.parse(body);out=here/'_scratch/bed_full_contacts_20261031_v3.py';assert not out.exists()
 with out.open('x',encoding='utf8',newline='\n') as f:f.write(body);f.flush();os.fsync(f.fileno())
 print('checker parent',hashlib.sha256(p.read_bytes()).hexdigest())
if __name__=='__main__':main()
