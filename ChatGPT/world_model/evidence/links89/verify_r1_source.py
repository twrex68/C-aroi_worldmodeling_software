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
from cearoi_native_geom_v1 import NativeTransform
import math
P=D/'check_r3/out'
for k,v in read(D/'readback_inputs.json').items():assert sha(P/k)==v
src=R/'v3_new_world/modeling/intermediates/rf1/c1/refit_drymatched_20260918/lp/candidate_transform.json'
assert sha(src)=='c1a587a302b455bed745782a77c9c60e351343d1ccc171893a08de6f600ecf7d'
tr=NativeTransform.from_json(src)
weights=[float(tr.cell_area_km2(tr.latlon(int(y),int(x))[0])) for y,x in pos]
def km(bits):return math.fsum(v for j,v in enumerate(weights) if bits&(1<<j))
par=read(P/'parent.json')
data=read(P/'crossings.json')
summ=read(P/'summary.json')
assert len(data)==89
up=0
for j in np.flatnonzero(inside):up|=sets[j]
assert up.bit_count()==8048
assert {str(i):int(res[i]) for i in np.flatnonzero(res)}==par['omitted_input_by_node']
g=np.load(E/'relief50/build_r3/out/SURFACE.npz')
wet=g['wet'];edge=g['edge'];h=g['ground']
assert not (edge&wet).any()
r=route(h).ravel()
fixed=(edge|wet).ravel()
r[fixed]=np.flatnonzero(fixed)
ends=r.copy()
for _ in range(22):ends=ends[ends]
assert fixed[ends].all()
rim=np.argwhere(edge)
dirs=np.array([[i,j] for i in (-1,0,1) for j in (-1,0,1) if i or j])
n=1285
def point(i):return [i//n-2,i%n-2]
def sep(i,a):return math.dist(point(i),a)
in_ids=[i for i,x in enumerate(rows) if x['direction']=='in']
out_ids=sorted(set(range(89))-set(in_ids))
bands=[('half',step.min()/100),('full',step.min()/50)]
for i,item in enumerate(data):
    a=index['crossing_links'][i]['from_index']
    assert int(par['ports'][i]['source_bits_hex'],16)==sets[a]
    assert item['id']==i and len(item['successors'])==rows[i]['subsequent_crossings']
    item['area_km2']=km(sets[a])
    assert item['upstream']==sets[a].bit_count()
    if i not in in_ids:continue
    to=rows[item['successors'][0]]['grid']
    # Enumerate even hypothetical inward steps, independent of the interpolation.
    for name,radius in bands:
        entry=rim[np.linalg.norm(rim-item['grid'],axis=1)<=radius]
        poss=(entry[:,None,:]+dirs).reshape(-1,2)
        poss=np.unique(poss[((poss>0)&(poss<1280)).all(1)],axis=0)
        stop=ends[np.ravel_multi_index(tuple(poss.T),h.shape)]
        pts=np.stack(np.divmod(stop,1281),axis=1)
        dist=np.linalg.norm(pts-to,axis=1)
        near=(dist<=radius+1+np.sqrt(2))&edge.ravel()[stop]
        item[name+'_interior']=dict(starts=len(poss),wet=int(wet.ravel()[stop].sum()),near=int(near.sum()),
            closest_m=float(dist.min()*50),terminals=np.unique(pts,axis=0).tolist())
in_km=math.fsum(data[i]['area_km2'] for i in in_ids)
out_km=math.fsum(data[i]['area_km2'] for i in out_ids)
local_km=math.fsum(weights[j] for j in np.flatnonzero(inside))
assert abs(in_km+local_km-out_km)<1e-7
cases={}
for label in ('cubic','linear'):
    detail=read(P/(label+'.json'))
    paths={int(a):p for a,p in detail['paths'].items()}
    outward={int(a):p for a,p in detail['outward'].items()}
    for p in paths.values():
        coords=np.array([point(j) for j in p])
        assert np.all(np.max(abs(np.diff(coords,axis=0)),axis=1)==1)
        aa=coords[1:-1];bb=coords[2:]
        k=((aa>0)&(aa<1280)).all(1)
        assert np.array_equal(r[aa[k,0]*1281+aa[k,1]],bb[k,0]*1281+bb[k,1])
    for band,rad in bands:
        key=label+'_'+band
        for j in out_ids:
            x=data[j][key]
            feed=[a for a,v in outward.items() if v['dry']>0 and sep(v['edge'],rows[j]['grid'])<=rad+1]
            assert sorted(feed)==sorted(x['domain'])
            x['reentry_pairs']=[]
            if data[j]['successors']:
                nxt=data[j]['successors'][0]
                for a in x['return_in_halo']:
                    e=outward[a]['tail'][-2]
                    if e in data[nxt][key]['domain']:x['reentry_pairs'].append([a,e])
        for j in in_ids:
            x=data[j][key]
            target=data[j]['successors'][0]
            options=[a for a,p in paths.items() if sep(p[1],rows[j]['grid'])<=rad]
            assert options==x['edges']
            compare=[];tips=Counter()
            for a in options:
                p=paths[a]
                tips[tuple(point(p[-1]))]+=1
                if p[-2] in outward and sep(p[-1],rows[target]['grid'])<=rad+1:
                    if any(all(0<c<1280 for c in point(q)) for q in p[2:-1]):compare.append(a)
            assert compare==x['domain']
            x['endpoints']=[[list(k),v] for k,v in tips.items()]
        good=[i for i in in_ids if data[i][key]['domain']]
        fed=[i for i in out_ids if data[i][key]['domain']]
        assert good==summ['cases'][label]['bands'][band]['through']
        assert fed==summ['cases'][label]['bands'][band]['fed']
        groups=detail['bands'][band]['groups']
        for block in groups.values():
            assert not block['cutoff']
            for sol in block['solutions']:
                assert sorted(map(int,sol))==sorted(block['tested'])
                assert len({paths[e][-2] for e in sol.values()})==1
                assert len({paths[e][1] for e in sol.values()})==len(sol)
                for j,e in sol.items():
                    assert e in data[int(j)][key]['domain']
                    def shared(a,b):return len(set(a)&set(b))
                    for v,f in sol.items():
                        for t,l in sol.items():
                            if j==v or j==t:continue
                            a,b,c=[par['ports'][int(z)]['path'] for z in (j,v,t)]
                            assert np.sign(shared(a,b)-shared(a,c))==np.sign(shared(paths[e],paths[f])-shared(paths[e],paths[l]))
        cases[key]=dict(through=good,fed=len(fed),absent=[i for i in out_ids if i not in fed],
            empty_inlets=58-len(good),reentry_pairs=sum(len(data[i][key]['reentry_pairs']) for i in out_ids))
    for k in ('primary','comparison'):assert detail['protected'][k]['delta']==0
for i,it in enumerate(data):
    valid=[k for k in cases if it[k]['domain']]
    it['common_starts']=sorted(set.intersection(*(set(it[k]['domain']) for k in cases)))
    if i in in_ids:
        it['finding']='Through in all four' if len(valid)==4 else ('Conditional through' if valid else 'No local through path')
        if i==summ['main']:it['finding']='Main route stops dry'
    else:
        it['finding']='Fed in all four' if len(valid)==4 else 'Conditional outward support'
        if it['successors']:it['finding']+=' • return unproved'
    it['authority']='C2 observation only'
    if i==summ['retained_exit']:it['authority']='C2 retained branch. Saved wet axis ends inside panel.'
    if i==summ['main']:it['authority']='C2 main inlet. No authored identity inferred.'
main=data[summ['main']]
assert all(main[k]['endpoints']==[[[1280,369],main[k]['inbound']]] for k in cases)
checks=dict(cases=cases,main_probe=main['full_interior'],stop_height=float(h[1280,369]),
    area_km2=dict(gross_in=in_km,local=local_km,gross_out=out_km,unique=km(up),main=main['area_km2']),
    fixed_interior_no_near_or_wet=[i for i in in_ids if not (data[i]['full_interior']['wet'] or data[i]['full_interior']['near'])],
    common_in=[i for i in in_ids if data[i]['common_starts']],common_out=[i for i in out_ids if data[i]['common_starts']],
    global_dry_assignment=False)
for name,val in manifest.items():assert sha(E/name)==val
assert sha(R/parent['path'])==parent['sha256']
save('reconciliation.json',data)
save('readback.json',checks)
assert read(out/'reconciliation.json')==data
