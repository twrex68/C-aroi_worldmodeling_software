"""Read-only crossing and ordered path audit. Indices in saved C2 order, zero based."""
import time
start=time.monotonic()
from pathlib import Path
import argparse, csv, json, os, hashlib, sys, traceback
from collections import Counter, defaultdict
import numpy as np
from scipy.ndimage import map_coordinates
from world_model.obligations import declared
from world_model.evidence.e024rake47.check import route
ap=argparse.ArgumentParser()
for name in ['root','out','work']:
    ap.add_argument('--'+name,type=Path)
args=ap.parse_args()
out=args.out
out.mkdir()
sys.excepthook=lambda *exc:(out/'FAILURE.txt').write_text(''.join(traceback.format_exception(*exc)),encoding='utf8')
D=Path(__file__).resolve().parent
E=D.parent
R=Path(os.environ['CEAROI_ROOT'])
T=E/'tracks15'
F=T/'network_r2/out'
box=[5740,5112,5929,5342]
declared.require_inside('lp',box,root=R)
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,obj):
    (out/p).write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,default=lambda x:x.tolist()),encoding='utf8')
def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest=read(D/'inputs.json')
for name,val in manifest.items():assert sha(E/name)==val,name
for name,val in read(E/'through56/inputs.json').items():
    if name[3:] in manifest:assert val==manifest[name[3:]]
assert manifest['through56/verify_r2/out/differences.npz']=='22374a20fdb74aff1f077e3bb9edc49ba217221c0a155a8265763c0d1a640871'
parent=read(E/'rc21/bind_r1/out/C2.json')['sources']['parent']
assert sha(R/parent['path'])==parent['sha256']
native=np.load(R/parent['path'],mmap_mode='r')
frame=read(E/'plain48/build_r3/out/NATIVE.json')
step=np.array(frame['step'])
assert frame['center']==[5844,5316]
patch=native[5826:5863,5298:5335].astype(float)
index=read(F/'index.json')
rows=read(F/'crossings.json')
graph=np.load(F/'regional.npz')
pos=graph['native_yx']
recv=graph['receiver_index'].astype(int)
area=graph['regional_count'].astype('int64')
inside=graph['inside'].astype(bool)
ocean=index['terminal_index']
ids=np.arange(len(pos))
assert index['closure_box']==box and len(pos)==8502
assert (pos.min(0)==box[:2]).all() and (pos.max(0)+1==box[2:]).all()
assert np.array_equal(native[tuple(pos.T)],graph['ground_m'])
assert np.array_equal(np.flatnonzero(recv==ids),[ocean])
assert np.all(graph['ground_m'][recv[ids!=ocean]]<graph['ground_m'][ids!=ocean])
assert inside.sum()==841 and len(rows)==len(index['crossing_links'])==89
donor={m['from_index']:i for i,m in enumerate(index['crossing_links'])}
assert set(donor)==set(np.where(inside!=inside[recv])[0])
res=area.copy()-1
np.subtract.at(res,recv[ids!=ocean],area[ids!=ocean])
assert res.min()>=0 and not res[graph['upstream'].astype(bool)].any()
join=int(np.where((pos==read(F/'join.json')['position']).all(1))[0][0])
assert sorted(area[recv==join])==[15,523,6878] and area[join]==7417
# Independent, unique source-set reconstruction in downstream order.
sets=[1<<i for i in range(len(pos))]
for i in np.argsort(area,kind='stable'):
    if i!=ocean:
        assert not (sets[i]&sets[recv[i]])
        sets[recv[i]]|=sets[i]
assert sets[ocean].bit_count()==8502 and sets[join].bit_count()==7417
ports=[]
for i,(r,m) in enumerate(zip(rows,index['crossing_links'])):
    a,b=m['from_index'],m['to_index']
    assert recv[a]==b and r['donor']==list(pos[a]) and r['receiver']==list(pos[b])
    assert r['upstream']==area[a]==sets[a].bit_count() and not r['truncated']
    assert (r['direction']=='in')==bool(inside[b])
    seq=[];path=[a]
    while path[-1]!=ocean:
        j=int(recv[path[-1]])
        path.append(j)
        if j in donor:seq.append(donor[j])
    assert seq==m['successors'] and len(seq)==r['subsequent_crossings']
    assert r['end']==list(pos[ocean])
    xy=(pos[[a,b]]-frame['center'])*step/50+640
    u,v=xy if inside[a] else xy[::-1]
    scale=min([(1280-p)/q if q>0 else -p/q for p,q in zip(u,v-u) if q])
    assert np.max(abs(u+scale*(v-u)-r['grid']))<0.001
    ports.append(dict(id=i,**r,successors=seq,path=path,source_bits_hex=hex(sets[a])))
inlet=[r['id'] for r in ports if r['direction']=='in']
exitids=[r['id'] for r in ports if r['direction']=='out']
def total(keys):return sum(rows[i]['upstream'] for i in keys)
assert (len(inlet),len(exitids),total(inlet),total(exitids))==(58,31,7366,8207)
returning=[i for i in exitids if ports[i]['successors']]
assert len(returning)==6
up=0
for i in np.flatnonzero(inside):up|=sets[i]
assert up.bit_count()==8048 and np.array_equal([bool(up&(1<<i)) for i in range(len(pos))],graph['upstream'])
major=max(inlet,key=lambda i:rows[i]['upstream'])
retained=next(i for i in exitids if rows[i]['donor']==read(F/'routes.json')['retained']['donor'])
assert rows[major]['upstream']==6504
save('parent.json',dict(ports=ports,omitted_input_by_node={str(i):int(res[i]) for i in np.flatnonzero(res)},ocean=ocean,join=join,main=major,retained_exit=retained,returning=returning))
# Unmodified C-050 and C-051. Re-derive the full reverse set at each protected outlet.
old=np.load(E/'relief50/build_r3/out/SURFACE.npz')
later=np.load(E/'sides51/build_r2/out/SURFACE.npz')
wet=old['wet'].astype(bool)
edge=old['edge'].astype(bool)
dry=~(wet|edge)
assert wet.shape==(1281,1281) and edge.sum()==5120 and old['spacing_m']==50
original=route(old['ground'])
for key in ['axis','stage','wet','edge','donors','receivers','station']:
    assert np.array_equal(old[key],later[key]),key
assert np.array_equal(original[dry],route(later['ground'])[dry])
assert np.array_equal(original.ravel()[old['donors']],old['receivers'])
diff=np.load(E/'through56/verify_r2/out/differences.npz')
assert np.array_equal(original,diff['old_receivers'])
dest=diff['new_receivers']
yy,xx=np.indices(original.shape)
assert np.array_equal(dry&(((original//1281+120)*1521+original%1281+120)!=dest),diff['changed'])
assert diff['changed'].sum()==272700
masks=np.load(T/'basin_r1/out/masks.npz')
controls=read(T/'basin_r1/out/basins.json')['selected']
axis=old['axis'].astype(int)
assert wet[tuple(axis.T)].all() and np.all(np.max(abs(np.diff(axis,axis=0)),axis=1)==1)
assert np.all(np.diff(old['stage'])<=0)
n=1285
grid=np.arange(n*n,dtype=np.int32).reshape(n,n)
inner=grid[2:-2,2:-2]
inside50=np.zeros((n,n),bool)
inside50[2:-2,2:-2]=True
ocean50=np.zeros_like(inside50)
ocean50[2:-2,2:-2]=wet
rim=inner[edge]
ring=np.concatenate((grid[1,1:-1],grid[-2,1:-1],grid[2:-2,1],grid[2:-2,-2]))
def yx(i):return np.column_stack(np.divmod(i,n))-2
def point(i):return [int(i//n)-2,int(i%n)-2]
def closure(r):
    t=r.copy()
    for _ in range(r.size.bit_length()):
        u=t[t]
        if np.array_equal(t,u):break
        t=u
    assert np.array_equal(r[t],t)
    return t
def trace(i,r,limit=None):
    path=[int(i)]
    while r[i]!=i and (limit is None or limit[i]):
        i=int(r[i]);path.append(i)
        assert len(path)<=len(r)
    return path
def oracle(z,src):
    # Independent 3x3 max over slices in the original tie order, including self last as a zero floor.
    v=z.ravel()
    best=np.zeros(len(src),dtype=z.dtype);win=src.copy()
    for off in (-n-1,-n,-n+1,-1,1,n-1,n,n+1):
        s=(v[src]-v[src+off])/np.float64(1 if abs(off) in (1,n) else np.sqrt(2))
        keep=s>best
        win[keep]=src[keep]+off
        best[keep]=s[keep]
    return win
def distances(key,arr):
    return np.linalg.norm(yx(arr)-rows[key]['grid'],axis=1)
def nearest(arr,center):
    return float(np.min(np.linalg.norm(yx(arr)-center,axis=1))*50) if len(arr) else None
radii={'half':step.min()/100,'full':step.min()/50}
summary={}
report=[dict(id=i,direction=r['direction'],upstream=r['upstream'],donor=r['donor'],receiver=r['receiver'],grid=r['grid'],successors=r['successors']) for i,r in enumerate(ports)]

def audit(label,degree):
    z=np.pad(old['ground'],2,mode='edge')
    outside=np.flatnonzero(~inside50)
    z.ravel()[outside]=map_coordinates(patch,18+(yx(outside).T-640)*50/step[:,None],order=degree)
    r=route(z).ravel()
    # Recheck every link using a separate flattened stencil.
    assert np.array_equal(r[grid[1:-1,1:-1].ravel()],oracle(z,grid[1:-1,1:-1].ravel()))
    assert np.array_equal(r[inner[dry]],inner.ravel()[original[dry]])
    r[ocean50.ravel()]=np.flatnonzero(ocean50)
    # End at first crossing. Do not connect two fragments outside measured support.
    cut=r.copy();cut[outside]=outside
    term=closure(cut)
    ab=inside50.ravel()
    incoming=ring[ab[r[ring]]]
    entries=r[incoming]
    outnodes=rim[~ab[r[rim]]]
    exits=r[outnodes]
    assert np.all(~ab[exits]) and np.isin(exits,ring).all()
    terminal=term[entries]
    at_exit=cut.copy();at_exit[outnodes]=outnodes
    count=np.bincount(closure(at_exit)[inner[dry]],minlength=r.size)
    support=outnodes[count[outnodes]>0]
    protected={}
    for name,meta in controls.items():
        outlet=inner[tuple(meta['outlet'])]
        tr=r.copy();tr[outlet]=outlet
        reverse=closure(tr)==outlet
        assert np.array_equal(reverse[inner],masks[name])
        assert not reverse[ring].any() and not reverse[rim].any()
        assert r[outlet]==inner[tuple(meta['receiver'])]
        protected[name]=dict(original=meta['cells'],new=int(reverse.sum()),delta=int(reverse.sum())-meta['cells'])
    paths={str(int(a)):[int(a)]+trace(int(r[a]),cut) for a in incoming}
    reach=read(T/'transfer_r1/out/transfer.json')
    parts={}
    for band,rad in radii.items():
        assert abs(rad*50-reach[band]['radius_m'])<1e-6
        key=label+'_'+band
        domains={}
        for i in exitids:
            options=outnodes[distances(i,exits)<=rad+1]
            fed=options[np.isin(options,support)]
            domains[i]=list(map(int,fed))
            after=ports[i]['successors']
            reentry=[]
            if after:
                for a in fed:
                    p=trace(int(r[a]),r,~ab)
                    if ab[p[-1]] and distances(after[0],[p[-1]])[0]<=rad:reentry.append(int(a))
            report[i][key]=dict(outward=len(options),fed=len(fed),domain=domains[i],return_in_halo=reentry,
                 dry_contributors=int(count[fed].sum()),
                 nearest_fed_m=nearest(r[support],rows[i]['grid']))
        for i in inlet:
            goal=ports[i]['successors'][0]
            opts=np.flatnonzero(distances(i,entries)<=rad)
            tally=Counter()
            valid=[];dryends=[];permitted=[]
            for j in opts:
                a=int(incoming[j]);p=paths[str(a)];u=p[-1]
                goes_in=any(z in interior for z in p[2:])
                if ocean50.flat[u]:kind='wet'
                elif ab[u]:kind='dry_stop'
                elif not goes_in:kind='rim_only'
                else:
                    dryends.append(u)
                    if p[-2] in domains[goal]:
                        kind='through';valid.append(a)
                    else:kind='other_exit'
                tally[kind]+=1
                if goes_in:permitted.append(a)
            domains[i]=valid
            report[i][key]=dict(inbound=len(opts),interior=len(permitted),**{k:tally[k] for k in ['through','wet','dry_stop','rim_only','other_exit']},
               edges=incoming[opts].tolist(),domain=valid,nearest_exit_error_m=nearest(dryends,rows[goal]['grid']))
        # Certify failure of a joint dry assignment by empty domains first.
        # Groups with a locally feasible in-panel assignment get explicit joint witnesses.
        empty=[i for i in range(89) if not domains[i]]
        groups={}
        for goal in exitids:
            members=[i for i in inlet if ports[i]['successors'][0]==goal]
            available=[i for i in members if domains[i]]
            solutions=[]
            # All inlets with this goal must join by the same donor. For triples,
            # the order of pairwise mergers must match before this exit.
            def meet(path,other):
                return next(j for j in path if j in other)
            def tree(choice,coarse):
                seq={i:(ports[i]['path'] if coarse else paths[str(a)]) for i,a in choice.items()}
                line={i:set(v) for i,v in seq.items()}
                signature={}
                for i,v in seq.items():
                    rank={j:k for k,j in enumerate(v)}
                    merge={j:rank[meet(v,line[j])] for j in seq if i!=j}
                    signature[i]=sorted([sorted(j for j in merge if merge[j]==k) for k in sorted(set(merge.values()))],key=lambda l:merge[l[0]])
                return signature
            def search(chosen,left):
                if time.monotonic()-start>140:raise TimeoutError
                if not left:
                    solutions.append(chosen);return
                i=left[0]
                for a in domains[i]:
                    if any(paths[str(b)][-2]!=paths[str(a)][-2] or paths[str(b)][1]==paths[str(a)][1] for b in chosen.values()):continue
                    nxt={**chosen,i:a}
                    if tree(nxt,False)==tree(nxt,True):search(nxt,left[1:])
                    if len(solutions)==2:return
            complete=True
            if available:
                try:search({},sorted(available,key=lambda i:(len(domains[i]),i)))
                except TimeoutError:complete=False
            groups[goal]=dict(members=members,tested=available,solutions=solutions,cutoff=not complete)
        parts[band]=dict(empty=empty,groups=groups,through=[i for i in inlet if domains[i]],
            fed=[i for i in exitids if domains[i]],has_inbound=sum(report[i][key]['inbound']>0 for i in inlet),
            direct_reentry=[i for i in returning if report[i][key]['return_in_halo']])
        # No complete dry assignment is claimed from the reduced graph.
        assert any(not domains[i] for i in inlet)
    # Save all entrance paths, actual outward edges and outside continuation up to the halo.
    save(label+'.json',dict(paths=paths,outward={str(a):dict(edge=int(r[a]),tail=trace(int(r[a]),r,~ab),dry=int(count[a])) for a in outnodes},
        protected=protected,bands=parts))
    replay=read(out/(label+'.json'))
    for a,p in replay['paths'].items():
        assert int(a)==p[0] and p[-1]==term[p[1]] and np.array_equal(r[p[:-1]],p[1:])
        assert np.all(ab[p[1:-1]])
    for s in replay['outward'].values():
        tail=s['tail']
        assert tail[0]==s['edge'] and np.array_equal(r[tail[:-1]],tail[1:])
    return dict(protected=protected,all_inbound=len(entries),all_outbound=len(exits),
        interior_supported_edges=len(support),wet_rim=int((wet&edge).sum()),bands={k:{a:v for a,v in b.items() if a not in ('groups','empty')} for k,b in parts.items()})
interior=set(inner[dry].tolist())
for name,order in [('cubic',3),('linear',1)]:summary[name]=audit(name,order)
# P15 source transform. Retain only observations in declared box, never infer identity.
from scipy.spatial import cKDTree
A=E/'atlas14/ink_r1/out'
M=np.array(read(A/'registration.json')['map_xy1_to_source_xy'])
ink={}
with np.load(A/'observations.npz') as obs:
    for name in ('source_mask','source_unfiltered'):
        y,x=np.where(obs[name])
        p=np.linalg.solve(M[:,:2],np.array([x,y])-M[:,2,None])[::-1].T*2
        p=p[((p>=box[:2])&(p<box[2:])).all(1)]
        crosses=(np.array([r['grid'] for r in rows])-640)*50/step+frame['center']
        ink[name]=dict(points=len(p),panel=int((np.max(abs((p-frame['center'])*step/50),axis=1)<=640).sum()))
        if len(p):
            tree=cKDTree(p)
            dist,idx=tree.query(crosses)
            dy,ix=tree.query(pos)
            a=int(np.argmin(dy))
            ink[name].update(closest_node=pos[a],native_distance=float(dy[a]),nearest_ink=p[ix[a]],nodes_within_one=int((dy<=1).sum()))
            for r,b in zip(report,dist):r[name+'_distance_px']=round(float(b),3)
save('ink.json',ink)
save('crossings.json',report)
saved=read(out/'crossings.json')
assert len(saved)==89
for label in summary:
    detail=read(out/(label+'.json'))
    for band in radii:
        k=label+'_'+band
        for i in inlet:
            x=saved[i][k];goal=saved[i]['successors'][0]
            assert sum(x[f] for f in ['through','wet','dry_stop','other_exit','rim_only'])==x['inbound']
            for a in x['domain']:
                p=detail['paths'][str(a)]
                assert p[-2] in saved[goal][k]['domain'] and distances(goal,[p[-1]])[0]<=radii[band]+1
save('summary.json',dict(cases=summary,main=major,main_exit=ports[major]['successors'][0],retained_exit=retained,returning=returning,
  axis_start=axis[0],axis_end=axis[-1],axis_samples=len(axis),residual_nodes=int(np.count_nonzero(res)),residual_total=int(res.sum()),
  parent_end_count=area[ocean],unit_m=50,padded_width=n,offset=2,elapsed=time.monotonic()-start))
